"""Pass 1 (per image, 4 workers): strokes, regions, organiser answers, breast edge, nipple, clusters.
Writes per-image pickles to /tmp/revS/stats/cache/. Read-only on the lab."""
import os, sys
os.environ.setdefault('OMP_NUM_THREADS', '1'); os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
sys.dont_write_bytecode = True
LAB = '/lab'
import json, pickle, operator, collections
import numpy as np
from scipy import ndimage as ndi
from scipy.sparse.csgraph import connected_components
from multiprocessing import Pool
sys.path.append(os.path.join(LAB, 'operators', 'final'))   # appended: the lab's operator.py must not shadow stdlib
from detect import field, breast_mask, _fit, GRID
from temporal import nipple

OUT = '/tmp/revS/stats/cache'
S8 = np.ones((3, 3), bool)
IMAGES = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']


def geometry(a, px):
    """breast mask (full image), distance to breast edge (mm, lab convention: EDT of the mask on the image field,
    edge-padded so image-field borders are not edges), nipple (pixel y, x) via temporal.nipple on the lab's geo grid."""
    r0, r1, c0, c1 = field(a)
    crop = a[r0:r1, c0:c1].astype(np.float32)
    m = breast_mask(crop)
    full = np.zeros(a.shape, bool); full[r0:r1, c0:c1] = m
    dist = np.zeros(a.shape, np.float32)
    dist[r0:r1, c0:c1] = ndi.distance_transform_edt(np.pad(m, 1, mode='edge'))[1:-1, 1:-1]*px
    ys, xs = np.nonzero(m)
    nip_px = (np.nan, np.nan)
    if len(ys):
        q = 2**4
        y0, y1 = _fit(ys.min(), ys.max()+1, crop.shape[0], q); x0, x1 = _fit(xs.min(), xs.max()+1, crop.shape[1], q)
        mm = m[y0:y1, x0:x1]
        dsk = ndi.distance_transform_edt(np.pad(mm, 1, mode='edge'))[1:-1, 1:-1]*px
        d = dsk[GRID//2::GRID, GRID//2::GRID]
        M = d > 0
        if M.any():
            nip, side = nipple(M, GRID*px)
            off = np.array([r0+y0, c0+x0], float)
            nip_px = tuple(nip/px+off-0.5)
    return full, dist, nip_px


def descriptors(cen, area, d, px, nip, dist_at):
    """group descriptors of strokes (centroids px (n,2), area px, d mm)."""
    n = len(cen); out = dict(n=n)
    out['med_d'] = float(np.median(d)) if n else np.nan
    out['max_d'] = float(np.max(d)) if n else np.nan
    out['cv_area'] = float(np.std(area, ddof=1)/np.mean(area)) if n >= 2 else np.nan
    if n >= 2:
        D = np.hypot(*(cen[:, None, :]-cen[None, :, :]).transpose(2, 0, 1))
        out['extent_mm'] = float(D.max()*px)
    else:
        out['extent_mm'] = 0.0 if n == 1 else np.nan
    g = cen.mean(0) if n else np.array([np.nan, np.nan])
    out['gy'], out['gx'] = float(g[0]), float(g[1])
    out['elong'] = np.nan; out['angle_nip'] = np.nan
    if n >= 4:
        ev, evec = np.linalg.eigh(np.cov((cen-g).T))
        out['elong'] = float(np.sqrt(ev[1]/max(ev[0], 1e-12)))
        v = evec[:, 1]; u = np.array(nip)-g
        if np.all(np.isfinite(u)) and np.hypot(*u) > 0:
            out['angle_nip'] = float(np.degrees(np.arccos(min(1.0, abs(v @ u)/np.hypot(*u)))))
    out['nip_dist_mm'] = float(np.hypot(*(np.array(nip)-g))*px) if n else np.nan
    return out


def process(job):
    w, im = job
    dd = os.path.join(LAB, 'data', w)
    meta = json.load(open(os.path.join(dd, im+'.json')))
    px = float(meta['pixel_size_mm'])
    a = np.load(os.path.join(dd, im+'.npy'))
    t = np.load(os.path.join(dd, im+'_target.npz'))
    mcm = t['mc_mask'].astype(bool); reg = t['region_mask'].astype(bool) if 'region_mask' in t else np.zeros(a.shape, bool)
    res = dict(w=w, im=im, px=px, shape=a.shape, meta=meta, n_target_mc_rows=int(len(t['mc'])) if 'mc' in t else -1)
    full, dist, nip = geometry(a, px)
    res['nipple'] = nip
    res['breast_area_mm2'] = float(full.sum())*px*px
    # strokes
    lab, ns = ndi.label(mcm, structure=S8)
    rlab4, nr4 = ndi.label(reg); rlab, nr = ndi.label(reg, structure=S8)
    res['n_regions_4'] = nr4; res['n_regions_8'] = nr
    sl = ndi.find_objects(lab)
    I = a.astype(np.float32)
    HP = I-ndi.gaussian_filter(I, 2.0)
    big_d = []
    strokes = []
    for k, s in enumerate(sl, 1):
        sub = lab[s] == k; yy, xx = np.nonzero(sub); yy = yy+s[0].start; xx = xx+s[1].start
        area = len(yy); dmm = 2*np.sqrt(area*px*px/np.pi)
        cy, cx = yy.mean(), xx.mean()
        rl = rlab[yy, xx]; inreg = rl > 0
        if inreg.any():
            vals, cnt = np.unique(rl[inreg], return_counts=True); rmaj = int(vals[np.argmax(cnt)])
        else:
            rmaj = 0
        icy, icx = int(round(cy)), int(round(cx))
        strokes.append(dict(k=k, area=area, d=dmm, cy=cy, cx=cx, n_in_reg=int(inreg.sum()), frac_in_reg=float(inreg.mean()),
                            reg_major=rmaj, reg_at_centroid=int(rlab[icy, icx]), dist_edge_mm=float(dist[icy, icx]),
                            in_breast=bool(full[icy, icx])))
    res['strokes'] = strokes
    dvec = np.array([s['d'] for s in strokes])
    bigmask_lab = np.isin(lab, np.nonzero(dvec >= 0.2)[0]+1) if ns else np.zeros(a.shape, bool)
    H, W = a.shape
    for s_, st in zip(sl, strokes):
        k = st['k']
        # edge-to-edge distance (min pixel-centre distance) to nearest OTHER stroke with d >= 0.2 mm, capped at 32
        m = 32
        y0, y1 = max(s_[0].start-m, 0), min(s_[0].stop+m, H); x0, x1 = max(s_[1].start-m, 0), min(s_[1].stop+m, W)
        L = lab[y0:y1, x0:x1]; self_ = L == k
        other = bigmask_lab[y0:y1, x0:x1] & ~self_
        if other.any():
            e = ndi.distance_transform_edt(~other)
            st['nn_big_edge_px'] = float(e[self_].min())
        else:
            st['nn_big_edge_px'] = np.inf
        # contrast (strokes >= 0.3 mm)
        st['contrast'] = np.nan; st['ring_n'] = 0
        if st['d'] >= 0.3:
            m = 12
            y0, y1 = max(s_[0].start-m, 0), min(s_[0].stop+m, H); x0, x1 = max(s_[1].start-m, 0), min(s_[1].stop+m, W)
            self_ = lab[y0:y1, x0:x1] == k
            e = ndi.distance_transform_edt(~self_)
            ring = (e > 5) & (e <= 10) & ~mcm[y0:y1, x0:x1]
            st['ring_n'] = int(ring.sum())
            if ring.sum() >= 20:
                Iw = I[y0:y1, x0:x1]; h = HP[y0:y1, x0:x1][ring]
                sig = 1.4826*np.median(np.abs(h-np.median(h)))
                st['contrast_raw'] = float(Iw[self_].max()-np.median(Iw[ring]))
                st['noise'] = float(sig)
                st['contrast'] = float(st['contrast_raw']/sig) if sig > 0 else np.nan
    # organiser outputs
    o = np.load(os.path.join(LAB, 'organiser_runs', 'round_1', 'outputs', w, im+'.npz'))
    mc = o['mc'].reshape(-1, 3); thr = float(o['mc_threshold'])
    ans = mc[mc[:, 2] >= thr]
    res['mc_threshold'] = thr; res['n_mc_rows'] = len(mc)
    answered = set(); ans_rows = []
    yy0, xx0 = np.mgrid[-4:5, -4:5]; disc4 = yy0**2+xx0**2 <= 16
    for y, x, sc in ans:
        iy, ix = int(round(y)), int(round(x))
        iy = min(max(iy, 0), H-1); ix = min(max(ix, 0), W-1)
        y0, y1 = iy-4, iy+5; x0, x1 = ix-4, ix+5
        Lw = np.zeros((9, 9), np.int32)
        ya, yb = max(y0, 0), min(y1, H); xa, xb = max(x0, 0), min(x1, W)
        Lw[ya-y0:yb-y0, xa-x0:xb-x0] = lab[ya:yb, xa:xb]
        ks = set(np.unique(Lw[disc4 & (Lw > 0)]).tolist())
        answered |= ks
        ans_rows.append(dict(y=float(y), x=float(x), score=float(sc), dist_edge_mm=float(dist[iy, ix]),
                             near_paint=bool(len(ks) > 0)))
    res['answers'] = ans_rows
    for st in strokes: st['answered'] = st['k'] in answered
    # organiser regions
    rl_o = o['region_labels']; rs = np.asarray(o['region_scores']).ravel(); rthr = float(o['region_threshold'])
    aregs = []
    if rl_o.max() > 0:
        objs = ndi.find_objects(rl_o)
        for j, s_ in enumerate(objs, 1):
            if s_ is None: continue
            yy, xx = np.nonzero(rl_o[s_] == j)
            if len(yy) == 0: continue
            sc = float(rs[j-1]) if j-1 < len(rs) else -np.inf
            aregs.append(dict(j=j, cy=float(yy.mean()+s_[0].start), cx=float(xx.mean()+s_[1].start), score=sc,
                              answer=sc >= rthr))
    res['answer_regions'] = aregs
    # target regions (8-connected) and their descriptors
    regions = []
    rsl = ndi.find_objects(rlab)
    tco = []
    for r, s_ in enumerate(rsl, 1):
        yy, xx = np.nonzero(rlab[s_] == r); yy = yy+s_[0].start; xx = xx+s_[1].start
        tco.append(np.c_[yy, xx])
        cy, cx = yy.mean(), xx.mean()
        ins = [st for st in strokes if st['reg_major'] == r]
        big = [st for st in ins if st['d'] >= 0.2]
        cen = np.array([[st['cy'], st['cx']] for st in big]).reshape(-1, 2)
        desc = descriptors(cen, np.array([st['area'] for st in big]), np.array([st['d'] for st in big]), px, nip, None)
        regions.append(dict(r=r, area_px=len(yy), eqd_mm=2*np.sqrt(len(yy)*px*px/np.pi), cy=cy, cx=cx,
                            n_big=len(big), n_tiny=len(ins)-len(big),
                            region_dist_edge_mm=float(dist[int(round(cy)), int(round(cx))]), **desc))
    # matching (PROBLEM.md rule): answer -> nearest target (dist <= 2 mm, 0 if inside); per target highest score wins
    for rg in regions: rg['found'] = False; rg['found_score'] = np.nan
    if regions:
        cand = []
        for ar in aregs:
            if not ar['answer']: continue
            dists = [np.hypot(c[:, 0]-ar['cy'], c[:, 1]-ar['cx']).min()*px for c in tco]
            iy, ix = int(round(ar['cy'])), int(round(ar['cx']))
            r_in = rlab[iy, ix]
            if r_in > 0: dists[r_in-1] = 0.0
            j = int(np.argmin(dists))
            if dists[j] <= 2.0: cand.append((ar['score'], j))
        for sc, j in sorted(cand, reverse=True):
            if not regions[j]['found']:
                regions[j]['found'] = True; regions[j]['found_score'] = sc
    res['regions'] = regions
    # clusters outside regions (recent): strokes d >= 0.2 with reg_major == 0, single linkage 5 mm
    clusters = []
    if im.endswith('recent'):
        out = [st for st in strokes if st['d'] >= 0.2 and st['reg_major'] == 0]
        if len(out) >= 3:
            P = np.array([[st['cy'], st['cx']] for st in out])
            D = np.hypot(*(P[:, None, :]-P[None, :, :]).transpose(2, 0, 1))*px
            nc, cl = connected_components(D <= 5.0, directed=False)
            for c in range(nc):
                idx = np.nonzero(cl == c)[0]
                if len(idx) < 3: continue
                mem = [out[i] for i in idx]
                desc = descriptors(P[idx], np.array([st['area'] for st in mem]), np.array([st['d'] for st in mem]), px, nip, None)
                desc['dist_edge_mm'] = float(dist[int(round(desc['gy'])), int(round(desc['gx']))])
                desc['n_answered'] = int(sum(st['answered'] for st in mem))
                clusters.append(desc)
    res['clusters'] = clusters
    pickle.dump(res, open(os.path.join(OUT, f'{w}_{im}.pkl'), 'wb'))
    return w, im, ns, len(regions)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    women = sorted(d for d in os.listdir(os.path.join(LAB, 'data')) if d.startswith('w'))
    jobs = [(w, im) for w in women for im in IMAGES]
    if len(sys.argv) > 1: jobs = [j for j in jobs if j[0] in sys.argv[1:]]
    with Pool(4) as p:
        for r in p.imap_unordered(process, jobs):
            print(*r, flush=True)
