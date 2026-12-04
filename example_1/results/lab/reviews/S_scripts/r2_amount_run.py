"""r2_amount_run.py: contour-free amount of calcium at a place, recent vs prior (round 2 organiser outputs).
Per (woman, view): J = detect.anamorphosis at octave 0 (as detect.grains builds it), T = J - opening(J, flat disc of
diameter 3.0 mm), A_k(c, r) = sum_D max(T-k, 0) * px^2 over breast pixels; recent->prior pairing by the nipple frame
(r2_figs.from_frame/to_frame) then masked NCC of max(T-4,0) in a disc r+1 mm within 15 mm; A_max = max disc sum within
15 mm. Places S1..S4 (see r2_amount.md). Writes /tmp/r2_amount/<w>_<view>.pkl. Lab is read-only."""
import sys, os, json, csv, pickle, re
sys.dont_write_bytecode = True
os.environ.setdefault('OMP_NUM_THREADS', '1'); os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import numpy as np
from scipy import ndimage as ndi
from scipy.signal import fftconvolve
sys.path.append('/lab/operators/final')
sys.path.append('/lab/reviews/S_scripts')
import detect
import r2_figs as F

LAB = F.LAB
TMP = '/tmp/r2_amount'
SE_MM = 3.0           # diameter of the opening disc
KS = (4.0, 8.0, 20.0)   # 4, 8 as specified; 20 supplementary (pooled 99th percentile of T in calcium-free tissue = 20.8)
SEARCH_MM = 15.0
NCC_MIN = 0.3
RADII_S1 = (1.5, 3.0, 5.0)
FIGWIN_MM = 12.0
E = {4.0: 6*np.pi*0.1**2, 8.0: 2*np.pi*0.1**2, 20.0: 6*np.pi*0.1**2}   # one 0.2 mm speck at T = 10 (k=4, 8); at T = 26 for k = 20


def eps(k): return E[k]


# ------------------------------------------------------------------ images
def open_disc(J, R):
    """flat opening by the exact disc {dy^2+dx^2 <= R^2} (pixels), as a union of horizontal segments (exact). Outside the
    array: +inf for the erosion, -inf for the dilation (the border does not erode)."""
    h = int(np.floor(R))
    groups = {}
    for dy in range(-h, h+1):
        L = 2*int(np.floor(np.sqrt(max(R*R-dy*dy, 0))))+1; groups.setdefault(L, []).append(dy)

    def morph(X, f1d, op, pad):
        out = np.full_like(X, pad); n = X.shape[0]
        for L, dys in groups.items():
            Y = f1d(X, size=L, axis=1, mode='constant', cval=pad)
            for dy in dys:                      # out[y] = op(out[y], Y[y+dy])
                if dy >= 0: op(out[:n-dy], Y[dy:], out=out[:n-dy])
                else: op(out[-dy:], Y[:n+dy], out=out[-dy:])
            del Y
        return out
    er = morph(J, ndi.minimum_filter1d, np.minimum, np.float32(1e9))
    return morph(er, ndi.maximum_filter1d, np.maximum, np.float32(-1e9))


def prepare(w, view, rnd):
    d = F.load(w, view, rnd)
    a = d['a']; px = d['px']
    r0, r1, c0, c1 = detect.field(a)
    af = a[r0:r1, c0:c1].astype(np.float32)
    m = detect.breast_mask(af, px); ys, xs = np.nonzero(m); q = 2**detect.N_OCT
    y0, y1 = detect._fit(ys.min(), ys.max()+1, af.shape[0], q); x0, x1 = detect._fit(xs.min(), xs.max()+1, af.shape[1], q)
    c = af[y0:y1, x0:x1]; mm = m[y0:y1, x0:x1]
    J, S, _ = detect.anamorphosis(c, mm, erode=30)          # octave 0, exactly as detect.grains (k = 0)
    T = J-open_disc(J, SE_MM/2/px)
    oy, ox = r0+y0, c0+x0
    H, W = a.shape
    Tf = np.zeros((H, W), np.float32); Tf[oy:oy+T.shape[0], ox:ox+T.shape[1]] = T
    Mf = np.zeros((H, W), bool); Mf[oy:oy+T.shape[0], ox:ox+T.shape[1]] = mm
    Vf = np.zeros((H, W), bool); Vf[oy:oy+T.shape[0], ox:ox+T.shape[1]] = True     # where J exists (crop of detect)
    Tf[~Mf] = 0.0
    d['T'] = Tf; d['M'] = Mf; d['V'] = Vf
    # breast pixels on the edge of the image field (where the breast is cut by the image border)
    ed = np.zeros((H, W), bool); ed[r0, c0:c1] = True; ed[r1-1, c0:c1] = True; ed[r0:r1, c0] = True; ed[r0:r1, c1-1] = True
    ed &= ndi.binary_dilation(Mf, iterations=3)
    d['edge_px'] = np.argwhere(ed).astype(np.float64)
    d['P'] = {k: np.maximum(Tf-k, 0).astype(np.float32) for k in KS}
    mc = d['mc']; ans = mc[mc[:, 2] >= d['mthr']] if len(mc) else np.zeros((0, 3))
    d['ans'] = ans
    d['seedimg'] = np.zeros((H, W), bool)
    if len(ans):
        iy = np.clip(np.round(ans[:, 0]).astype(int), 0, H-1); ix = np.clip(np.round(ans[:, 1]).astype(int), 0, W-1)
        d['seedimg'][iy, ix] = True
    for k in ('a4', 'a', 'paint', 'amask', 'breast'): del d[k]
    return d


# ------------------------------------------------------------------ measurements
def disc_off(rp):
    h = int(np.floor(rp)); y, x = np.mgrid[-h:h+1, -h:h+1]
    return (y*y+x*x) <= rp*rp


def crop(img, cy, cx, h, fill=0):
    """img[cy-h:cy+h+1, cx-h:cx+h+1] with fill outside; cy, cx integers."""
    H, W = img.shape
    out = np.full((2*h+1, 2*h+1), fill, dtype=img.dtype)
    ya, yb, xa, xb = cy-h, cy+h+1, cx-h, cx+h+1
    sy0, sy1, sx0, sx1 = max(ya, 0), min(yb, H), max(xa, 0), min(xb, W)
    if sy1 > sy0 and sx1 > sx0: out[sy0-ya:sy1-ya, sx0-xa:sx1-xa] = img[sy0:sy1, sx0:sx1]
    return out


def amount(d, c, r):
    """A_4, A_8 (noise sd x mm2), A_seed (k=4) in D(c, r), fraction of D inside the breast, inside the image."""
    px = d['px']; rp = r/px; h = int(np.floor(rp)); cy, cx = int(round(c[0])), int(round(c[1]))
    D = disc_off(rp)
    out = {}
    for k in KS:
        out[f'A{int(k)}'] = float((crop(d['P'][k], cy, cx, h)*D).sum()*px*px)
    T = crop(d['T'], cy, cx, h); B = (T > 4) & D
    lab, n = ndi.label(B, structure=np.ones((3, 3)))
    sd = crop(d['seedimg'], cy, cx, h) & D
    keep = np.unique(lab[sd & (lab > 0)])
    P4 = crop(d['P'][4.0], cy, cx, h)
    out['Aseed'] = float((P4*np.isin(lab, keep)).sum()*px*px) if len(keep) else 0.0
    out['nseed'] = int(sd.sum())
    out['fbreast'] = float((crop(d['M'], cy, cx, h) & D).sum()/D.sum())
    return out


def match(src, dst, c, r):
    """place c (pixels of src) with radius r: p0 (nipple frame), p* (masked NCC of max(T-4,0) in D(c, r+1) within 15 mm of
    p0, candidate centres in the dst breast), A_max (max disc sum within 15 mm of p0). Pixels are never resampled for the
    amounts; for the NCC template only, the src patch is rescaled to the dst pixel size when they differ, and mirrored
    when the chest sides differ."""
    p0 = F.from_frame(dst, F.to_frame(src, c[0], c[1]))
    flip = 1 if src['side'] == dst['side'] else -1
    pxs, pxd = src['px'], dst['px']
    res = dict(p0y=float(p0[0]), p0x=float(p0[1]), flip=flip)
    # template: src max(T-4,0) sampled on the dst pixel grid (order 1; exact copy when the pixel sizes are equal)
    Dm = disc_off((r+1.0)/pxd); hT = Dm.shape[0]//2
    o = np.arange(-hT, hT+1)*pxd/pxs
    cy0, cx0 = int(round(c[0])), int(round(c[1]))
    Yt = cy0+o[:, None]+0*o[None, :]; Xt = cx0+flip*o[None, :]+0*o[:, None]
    hb = int(np.ceil(hT*pxd/pxs))+2
    patch = crop(src['P'][4.0], cy0, cx0, hb).astype(np.float64)
    tpl = ndi.map_coordinates(patch, [Yt-cy0+hb, Xt-cx0+hb], order=1, mode='constant', cval=0.0)
    m = Dm.astype(np.float64); n = m.sum()
    t0 = (tpl-(tpl*m).sum()/n)*m; nT = np.sqrt((t0**2).sum())
    # search window in dst
    Ms = int(np.ceil(SEARCH_MM/pxd)); ry = int(round(p0[0])); rx = int(round(p0[1]))
    Dd = disc_off(r/pxd).astype(np.float64); hd = Dd.shape[0]//2; hw = Ms+max(hT, hd)
    S = crop(dst['P'][4.0], ry, rx, hw).astype(np.float64)
    Vj = crop(dst['V'], ry, rx, hw, fill=False)                          # inside the crop where J exists
    Bm = crop(dst['M'], ry, rx, hw, fill=False)
    sh = np.arange(-Ms, Ms+1); SY, SX = np.meshgrid(sh, sh, indexing='ij'); inz = SY**2+SX**2 <= Ms*Ms
    cen = lambda A: A[hw-Ms:hw+Ms+1, hw-Ms:hw+Ms+1]
    res['search_frac_image'] = float(cen(Vj)[inz].mean())
    res['search_frac_breast'] = float(cen(Bm)[inz].mean())
    # whole support of the discs of the search (centres within 15 mm, plus r) inside the J crop?
    big = disc_off(Ms+hd); res['zone_frac_image'] = float(crop(Vj, hw, hw, Ms+hd, fill=False)[big].mean())
    # NCC (masked, valid correlation; output index (i, j) <-> shift (i-Ms, j-Ms) when the window is hw = Ms + hT)
    off = hw-Ms-hT
    Sw = S[off:S.shape[0]-off, off:S.shape[1]-off] if off > 0 else S
    num = fftconvolve(Sw, t0[::-1, ::-1], mode='valid')
    s1 = fftconvolve(Sw, m[::-1, ::-1], mode='valid'); s2 = fftconvolve(Sw**2, m[::-1, ::-1], mode='valid')
    varS = np.maximum(s2-s1**2/n, 0)
    ok = inz & cen(Bm) & (varS > 1e-6*max(nT**2, 1e-12)) & (nT > 1e-9)
    ncc = np.where(ok, num/np.sqrt(np.maximum(varS, 1e-12))/max(nT, 1e-12), -np.inf)
    if ok.any():
        iy, ix = np.unravel_index(np.argmax(ncc), ncc.shape); best = float(ncc[iy, ix])
        dy, dx = int(iy-Ms), int(ix-Ms)
    else:
        best = float('nan'); dy = dx = 0
    pstar = (ry+dy, rx+dx)
    res.update(ncc=best, psy=float(pstar[0]), psx=float(pstar[1]), shift_mm=float(np.hypot(dy, dx)*pxd),
               ncc_unreliable=int(not (best >= NCC_MIN)))
    a = amount(dst, pstar, r)
    res.update({f'dst_{k}': v for k, v in a.items()})
    # A_max: disc sums over centres within 15 mm of p0
    off2 = hw-Ms-hd
    for k in KS:
        Sk = crop(dst['P'][k], ry, rx, hw).astype(np.float64)
        Sk = Sk[off2:Sk.shape[0]-off2, off2:Sk.shape[1]-off2] if off2 > 0 else Sk
        ds = fftconvolve(Sk, Dd, mode='valid')*pxd*pxd
        ds = np.where(inz, ds, -np.inf)
        iy, ix = np.unravel_index(np.argmax(ds), ds.shape)
        res[f'dst_Amax{int(k)}'] = float(max(ds[iy, ix], 0.0))
        if k == 4.0: res['amax_y'] = float(ry+iy-Ms); res['amax_x'] = float(rx+ix-Ms)
    return res


def measure(src, dst, c, r, tag=''):
    """forward-type measurement: place c on src, searched on dst. Returns a flat dict."""
    a = amount(src, c, r)
    row = {f'src_{k}': v for k, v in a.items()}
    row.update(match(src, dst, c, r))
    for k in KS:
        e = eps(k); kk = int(k)
        row[f'L_local{kk}'] = float(np.log((row[f'src_A{kk}']+e)/(row[f'dst_A{kk}']+e)))
        row[f'L_max{kk}'] = float(np.log((row[f'src_A{kk}']+e)/(row[f'dst_Amax{kk}']+e)))
    ep = dst['edge_px']; R = (SEARCH_MM+r)/dst['px']
    row['border'] = int(len(ep) > 0 and bool((np.hypot(ep[:, 0]-row['p0y'], ep[:, 1]-row['p0x']) <= R).any()))
    es = src['edge_px']
    row['src_border'] = int(len(es) > 0 and bool((np.hypot(es[:, 0]-c[0], es[:, 1]-c[1]) <= r/src['px']).any()))
    row['edge'] = int(row['search_frac_breast'] < 0.9)
    return row


def figcrops(src, dst, c, ps, flip):
    """12 mm windows of max(T-4,0) at c (src) and at p* (dst), for the figures."""
    out = {}
    for nm, d, p in (('src', src, c), ('dst', dst, ps)):
        h = int(round(FIGWIN_MM/2/d['px']))
        out[nm] = crop(d['P'][4.0], int(round(p[0])), int(round(p[1])), h).astype(np.float32)
        out[nm+'_px'] = d['px']
    out['flip'] = flip
    return out


# ------------------------------------------------------------------ places
def centroid_answered(d, label):
    a = d['ans']
    if not len(a): return None, 0
    iy = np.round(a[:, 0]).astype(int); ix = np.round(a[:, 1]).astype(int)
    s = d['lab'][iy, ix] == label
    if not s.any(): return None, 0
    return (float(a[s, 0].mean()), float(a[s, 1].mean())), int(s.sum())


def greedy(d, smin, sep_mm, outside_target):
    a = d['ans']
    if not len(a): return []
    a = a[a[:, 2] >= smin]
    if outside_target and len(a):
        iy = np.round(a[:, 0]).astype(int); ix = np.round(a[:, 1]).astype(int)
        a = a[~d['tmask'][iy, ix]]
    a = a[np.argsort(-a[:, 2], kind='stable')]
    keep = []
    for y, x, s in a:
        if all(np.hypot(y-k[0], x-k[1])*d['px'] >= sep_mm for k in keep): keep.append((float(y), float(x), float(s)))
    return keep


def parse_logs():
    rows = []; skipped = []
    cur = None
    for ln in open(f'{LAB}/work/r2/k9_log_X1d.txt'):
        mm = re.match(r'^(w\d+) (CC|MLO)_recent\s+registration NFA (\S+)', ln)
        if mm: cur = (mm.group(1), mm.group(2), float(mm.group(3))); continue
        g = re.match(r'^\s+group \(\s*(\d+),\s*(\d+)\) score\s+(\S+)\s+(TARGET)?\s*\|.*-> (kept|UNCHANGED)', ln)
        if g and cur:
            rows.append(dict(src='k9_log', woman=cur[0], view=cur[1], cy=float(g.group(1)), cx=float(g.group(2)),
                             lab_score=float(g.group(3)), in_target=int(g.group(4) is not None), verdict=g.group(5),
                             reg_nfa=cur[2])); continue
        b = re.match(r'^\s+NEW BODY \(\s*(\d+),\s*(\d+)\) (\S+) mm2 score (\S+)\s*(TARGET)?(.*)$', ln)
        if b and cur:
            v = 'NEW BODY' + (' (no region)' if 'no region' in b.group(6) else '')
            rows.append(dict(src='k9_log', woman=cur[0], view=cur[1], cy=float(b.group(1)), cx=float(b.group(2)),
                             lab_score=float(b.group(4)), in_target=int(b.group(5) is not None), verdict=v, reg_nfa=cur[2]))
            continue
        if ln.strip(): skipped.append(ln.rstrip())
    for ln in open(f'{LAB}/work/r2/k9_frame_X1d.txt'):
        f = re.match(r'^(w\d+) (CC|MLO)_recent\s+\(\s*(\d+),\s*(\d+)\) score\s+(\S+) dismissed by (\w+)\s+(TARGET)?\s*\| registration NFA (\S+)', ln)
        if f:
            rows.append(dict(src='k9_frame', woman=f.group(1), view=f.group(2), cy=float(f.group(3)), cx=float(f.group(4)),
                             lab_score=float(f.group(5)), in_target=int(f.group(7) is not None), verdict=f.group(6),
                             reg_nfa=float(f.group(8)) if f.group(8) != 'none' else float('nan')))
        elif ln.strip(): skipped.append(ln.rstrip())
    return rows, skipped


def reg_accepted():
    K = pickle.load(open(f'{LAB}/work/r2/k9_pairs_b2.pkl', 'rb'))
    return {k: (int(v['m'] > max(v['chance'])), int(v['m']), int(max(v['chance']))) for k, v in K.items()}


# ------------------------------------------------------------------ job
def job(key):
    w, view = key
    fn = f'{TMP}/{w}_{view}.pkl'
    if os.path.exists(fn): return fn
    R = prepare(w, view, 'recent'); Q = prepare(w, view, 'prior')
    out = dict(S1=[], S2=[], S3f=[], S3r=[], S4=[], check=[], figs={})
    cases = [c for c in json.load(open(f'{LAB}/reviews/S_results/r2_cases.json')) if c['woman'] == w and c['view'] == view]
    idx = {r['file']: r for r in csv.DictReader(open(f'{LAB}/reviews/S_fig/r2/cases/index.csv'))}
    for c in cases:
        name = f"{c['kind']}_{w}_{view}_{c['i']}"; ir = idx[name+'.png']
        if c['kind'] == 'missed':
            ce = (float(ir['zoom_cy']), float(ir['zoom_cx'])); how = 'paint/target (zoom_cy,zoom_cx)'; na = 0
        else:
            ce, na = centroid_answered(R, c['answer']); how = 'answered points in answer region'
            if ce is None: ce = (c['cy'], c['cx']); how = 'region centroid (no answered point inside)'
        base = dict(name=name, kind=c['kind'], woman=w, view=view, cy=ce[0], cx=ce[1], centre=how, n_answered=na,
                    op_score=c['score'] if c['score'] is not None else float('nan'),
                    best_region_score_near=ir['r2_best_any_region_score_near_target'])
        for r in RADII_S1:
            f = measure(R, Q, ce, r)
            rv = measure(Q, R, (f['psy'], f['psx']), r)
            row = dict(base, r=r, **{'f_'+k: v for k, v in f.items()}, **{'r_'+k: v for k, v in rv.items()})
            out['S1'].append(row)
            if r == 3.0: out['figs'][('S1', name)] = dict(figcrops(R, Q, ce, (f['psy'], f['psx']), f['flip']), row=row)
    logs, _ = parse_logs()
    for j, g in enumerate([g for g in logs if g['woman'] == w and g['view'] == view]):
        ce = (g['cy'], g['cx'])
        for r in RADII_S1:
            f = measure(R, Q, ce, r); rv = measure(Q, R, (f['psy'], f['psx']), r)
            out['S2'].append(dict(g, r=r, **{'f_'+k: v for k, v in f.items()}, **{'r_'+k: v for k, v in rv.items()}))
    for y, x, s in greedy(R, 15.0, 6.0, True):
        out['S3f'].append(dict(woman=w, view=view, cy=y, cx=x, mc_score=s, r=1.5, **measure(R, Q, (y, x), 1.5)))
    for y, x, s in greedy(Q, 15.0, 6.0, True):
        out['S3r'].append(dict(woman=w, view=view, cy=y, cx=x, mc_score=s, r=1.5, **measure(Q, R, (y, x), 1.5)))
    for k in range(1, len(Q['rsc'])+1):
        if Q['rsc'][k-1] < Q['rthr']: continue
        ce, na = centroid_answered(Q, k); how = 'answered points in answer region'
        if ce is None:
            ce = tuple(float(v) for v in ndi.center_of_mass(Q['lab'] == k)); how = 'region centroid (no answered point inside)'
        rv = measure(Q, R, ce, 3.0)
        name = f'S4_{w}_{view}_prior_region{k}'
        row = dict(name=name, woman=w, view=view, region=k, cy=ce[0], cx=ce[1], centre=how, n_answered=na,
                   region_score=float(Q['rsc'][k-1]), r=3.0, **rv)
        out['S4'].append(row)
        out['figs'][('S4', name)] = dict(figcrops(Q, R, ce, (rv['psy'], rv['psx']), rv['flip']), row=row)
    # check (i): places without any operator candidate (any score) within 6 mm, >= 5 mm inside the breast
    rng = np.random.default_rng(abs(hash((w, view))) % (2**32))
    for nm, d in (('recent', R), ('prior', Q)):
        dist = ndi.distance_transform_edt(d['M'][::8, ::8])*8*d['px']
        cand = np.zeros_like(dist, bool)
        if len(d['mc']):
            iy = np.clip((d['mc'][:, 0]/8).astype(int), 0, dist.shape[0]-1); ix = np.clip((d['mc'][:, 1]/8).astype(int), 0, dist.shape[1]-1)
            cand[iy, ix] = True
        dc = ndi.distance_transform_edt(~cand)*8*d['px']
        yy, xx = np.nonzero((dist >= 5) & (dc >= 6))
        for i in rng.choice(len(yy), size=min(5, len(yy)), replace=False) if len(yy) else []:
            c = (yy[i]*8.0, xx[i]*8.0); a = amount(d, c, 3.0)
            out['check'].append(dict(woman=w, view=view, image=nm, cy=c[0], cx=c[1], **a))
    out['meta'] = dict(px_recent=R['px'], px_prior=Q['px'], side_recent=R['side'], side_prior=Q['side'])
    pickle.dump(out, open(fn, 'wb'))
    print(w, view, 'S1', len(out['S1']), 'S2', len(out['S2']), 'S3', len(out['S3f']), len(out['S3r']), 'S4', len(out['S4']), flush=True)
    return fn


if __name__ == '__main__':
    os.makedirs(TMP, exist_ok=True)
    women = sorted(d for d in os.listdir(f'{LAB}/data') if d.startswith('w'))
    keys = [(w, v) for w in women for v in ('CC', 'MLO')]
    only = sys.argv[1:]
    if only: keys = [k for k in keys if k[0] in only or f'{k[0]}_{k[1]}' in only]
    if len(keys) == 1:
        job(keys[0])
    else:
        from multiprocessing import Pool
        with Pool(3, maxtasksperchild=2) as p: p.map(job, keys, chunksize=1)
    print('done', len(keys))
