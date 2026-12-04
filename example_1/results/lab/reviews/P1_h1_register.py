"""Step 1: local registration of each ROI of /tmp/rp/rois.csv from <view>_recent to <view>_prior.
python reviews/P1_h1_register.py  -> /tmp/rp/h1/reg.csv, /tmp/rp/h1/reg_cache.json"""
import os
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[v] = '1'
import sys, json, csv
import numpy as np
from scipy import ndimage as ndi
from skimage.feature import match_template
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from P1_h1_common import *   # noqa

SIZES = (14, 24, 36); ANGLES = (0, -4, 4, -8, 8); SEARCH_MM = 20.0; ROT_MARGIN = 0.03


def ncc(sub, T):
    """normalised cross-correlation (valid positions), float64; positions whose image window has a std below 10 % of
    the template std (air / padding) are set to -1 so that they cannot win."""
    sub = sub.astype(np.float64); T = T.astype(np.float64)
    N = np.clip(match_template(sub, T), -1, 1)
    mh, mw = T.shape
    # window mean over [k, k+m) via cumulative sums (exact for any template shape)
    def boxmean(a):
        c = np.pad(a, ((1, 0), (1, 0))).cumsum(0).cumsum(1)
        return (c[mh:, mw:]-c[:-mh, mw:]-c[mh:, :-mw]+c[:-mh, :-mw])/(mh*mw)
    mu = boxmean(sub); mu2 = boxmean(sub*sub)
    sd = np.sqrt(np.maximum(mu2-mu*mu, 0))
    N[sd < 0.1*T.std()] = -1.0
    return N


def trim(V):
    """largest-ish axis-aligned rectangle of True in V by greedily dropping the border row/column with most False."""
    r0, r1, c0, c1 = 0, V.shape[0], 0, V.shape[1]
    while r1 > r0 and c1 > c0:
        W = V[r0:r1, c0:c1]
        if W.all(): break
        bad = [(~W[0]).sum(), (~W[-1]).sum(), (~W[:, 0]).sum(), (~W[:, -1]).sum()]
        j = int(np.argmax(bad))
        if j == 0: r0 += 1
        elif j == 1: r1 -= 1
        elif j == 2: c0 += 1
        else: c1 -= 1
    return r0, r1, c0, c1


def peaks(N, px):
    """best peak and highest other local max farther than 3 mm."""
    k = np.unravel_index(np.argmax(N), N.shape); best = float(N[k])
    lm = (N == ndi.maximum_filter(N, size=5))
    yy, xx = np.indices(N.shape); far = np.hypot(yy-k[0], xx-k[1])*px > 3.0
    c = N[lm & far]
    return best, k, (float(c.max()) if c.size else np.nan)


def do_group(args):
    w, view, rois = args
    R = np.load(f'{D}/{w}/{view}_recent.npy').astype(np.float32); px = px_of(w, f'{view}_recent')
    nip_r, side_r = nipple_frame(R, px)
    Pn = np.load(f'{D}/{w}/{view}_prior.npy'); px_p = px_of(w, f'{view}_prior')
    _, side_pn = nipple_frame(Pn, px_p)
    pr = Prior(w, view, px, flip=(side_pn != side_r)); P = pr.work_image()
    nip_p, side_p = nipple_frame(P, px)
    S = int(round(SEARCH_MM/px)); dogm = int(np.ceil(3*2.5/px))+5
    out = []
    for r in rois:
        cy, cx = int(r['cy']), int(r['cx'])
        u = np.array([(cy+0.5)*px-nip_r[0], ((cx+0.5)*px-nip_r[1])*side_r])
        coarse = np.array([(nip_p[0]+u[0])/px-0.5, (nip_p[1]+u[1]*side_p)/px-0.5])
        ky, kx = int(round(coarse[0])), int(round(coarse[1]))
        htmax = int(round(max(SIZES)/2/px))
        hr = int(np.ceil(htmax*1.45))+dogm
        Rb = tissue_band(window(R, cy, cx, hr, 0, reflect=True), px)
        hp = S+htmax+dogm
        Pb = tissue_band(window(P, ky, kx, hp, 0, reflect=True), px)
        res = {}
        for sz in SIZES:
            ht = int(round(sz/2/px)); e = np.arange(-ht, ht+1, dtype=np.float32)
            EY, EX = np.meshgrid(e, e, indexing='ij')
            sub = Pb[hp-S-ht:hp+S+ht+1, hp-S-ht:hp+S+ht+1]
            per = {}
            for a in ANGLES:
                Mi = rot(-a)
                Y = hr+Mi[0, 0]*EY+Mi[0, 1]*EX; X = hr+Mi[1, 0]*EY+Mi[1, 1]*EX
                T = ndi.map_coordinates(Rb, [Y, X], order=1) if a else Rb[hr-ht:hr+ht+1, hr-ht:hr+ht+1]
                # keep only the part of the template that lies inside the recent image
                Vt = (cy+Y-hr >= 0) & (cy+Y-hr <= R.shape[0]-1) & (cx+X-hr >= 0) & (cx+X-hr <= R.shape[1]-1)
                r0, r1, c0, c1 = trim(Vt); frac = (r1-r0)*(c1-c0)/Vt.size
                if frac < 0.25:
                    per[a] = dict(ncc=-1.0, ncc2=np.nan, dy=0.0, dx=0.0, edge=False, frac=frac); continue
                Tc = T[r0:r1, c0:c1]; hh, ww = Tc.shape
                N = ncc(sub[r0:r0+2*S+hh, c0:c0+2*S+ww], Tc)
                # the template footprint must lie inside the prior image
                kk = np.arange(2*S+1)
                vy = (ky-S-ht+kk+r0 >= 0) & (ky-S-ht+kk+r1 <= P.shape[0])
                vx = (kx-S-ht+kk+c0 >= 0) & (kx-S-ht+kk+c1 <= P.shape[1])
                N[~(vy[:, None] & vx[None, :])] = -1.0
                best, k, sec = peaks(N, px)
                per[a] = dict(ncc=best, ncc2=sec, dy=(k[0]-S)*px, dx=(k[1]-S)*px,
                              edge=bool(k[0] in (0, 2*S) or k[1] in (0, 2*S)), frac=frac)
            ab = max(per, key=lambda a: per[a]['ncc'])
            ach = ab if per[ab]['ncc']-per[0]['ncc'] >= ROT_MARGIN else 0
            res[sz] = dict(per[ach], angle=ach, ncc_a0=per[0]['ncc'], all={str(a): per[a] for a in ANGLES})
        loc = {sz: np.array([res[sz]['dy'], res[sz]['dx']]) for sz in SIZES}
        agree = set()
        for i, a in enumerate(SIZES):
            for b in SIZES[i+1:]:
                if np.hypot(*(loc[a]-loc[b])) <= 2.0: agree |= {a, b}
        if 24 in agree: ch = 24
        elif agree: ch = max(agree, key=lambda s: res[s]['ncc'])
        else: ch = max(SIZES, key=lambda s: res[s]['ncc'])
        mw = np.array([ky, kx])+np.round(loc[ch]/px)   # matched point, working frame
        mn = pr.to_native(mw); cn = pr.to_native(coarse)
        out.append(dict(r, px=px, flip=bool(pr.flip), side_r=int(side_r), side_p=int(side_p), coarse_w=[ky, kx],
                        match_w=mw.tolist(), prior_cy=float(mn[0]), prior_cx=float(mn[1]),
                        coarse_cy=float(cn[0]), coarse_cx=float(cn[1]), res=res, chosen=ch,
                        agree=sorted(agree), consistent=bool(agree), angle=res[ch]['angle']))
        print(w, view, r['id'], {s: round(res[s]['ncc'], 3) for s in SIZES}, ch, sorted(agree), flush=True)
    return out


if __name__ == '__main__':
    rois = list(csv.DictReader(open('/tmp/rp/rois.csv')))
    groups = {}
    for r in rois: groups.setdefault((r['woman'], r['view']), []).append(r)
    jobs = [(w, v, rs) for (w, v), rs in groups.items()]
    with Pool(3) as pool: allres = sum(pool.map(do_group, jobs, chunksize=1), [])
    order = {r['id']: i for i, r in enumerate(rois)}; allres.sort(key=lambda d: order[d['id']])
    json.dump(allres, open(f'{OUT}/reg_cache.json', 'w'), indent=1)
    cols = ['id', 'woman', 'view', 'kind', 'cy', 'cx', 'prior_cy', 'prior_cx', 'coarse_cy', 'coarse_cx', 'mirrored']
    for s in SIZES: cols += [f'ncc_{s}', f'ncc2_{s}', f'dy_{s}_mm', f'dx_{s}_mm', f'angle_{s}', f'edge_{s}', f'tmpl_frac_{s}']
    cols += ['chosen_size', 'angle', 'agreeing_sizes', 'consistent']
    with open(f'{OUT}/reg.csv', 'w', newline='') as f:
        wr = csv.writer(f); wr.writerow(cols)
        for d in allres:
            row = [d['id'], d['woman'], d['view'], d['kind'], d['cy'], d['cx'], round(d['prior_cy'], 1),
                   round(d['prior_cx'], 1), round(d['coarse_cy'], 1), round(d['coarse_cx'], 1), int(d['flip'])]
            for s in SIZES:
                q = d['res'][s]
                row += [round(q['ncc'], 4), round(q['ncc2'], 4), round(q['dy'], 2), round(q['dx'], 2), q['angle'], int(q['edge']), round(q['frac'], 2)]
            row += [d['chosen'], d['angle'], '/'.join(map(str, d['agree'])), int(d['consistent'])]
            wr.writerow(row)
