"""Reviewer P, round 2 -- axis invariance study, step 1 (prep).
For every woman / recent view: lab geometry (breast mask, nipple, chest side; copied read-only from
operators/final/detect.py and temporal.py so that nothing is imported from (or cached into) the lab),
calcium image (I), paint (P), target-region components, operator answers. Writes sparse caches to
/tmp/p2/axis/cache/<w>_<view>.npz. Run from the lab root:  python3 -B reviews/P2_axis_prep.py w01 w02 ...
"""
import sys, os, json, time
import numpy as np
from scipy import ndimage as ndi
from numba import njit

OUT = '/tmp/p2/axis/cache'
os.makedirs(OUT, exist_ok=True)

# ------------------------------------------------------------------ copied from operators/final/detect.py (FINE_MASK, SAT_BORDER)
L_SAT = 4000; BODY_MAX_MM = 5.0; HOLE_MM2 = 1.0; GRID = 16; N_OCT = 4


def field(a):
    hist = np.bincount(a[::8, ::8].ravel().astype(np.int64), minlength=4096)
    bgv = int(np.argmax(hist[:1000])); sat = 4090
    t = (a > bgv+40) & (a < sat); b = a >= sat

    def span(tc, bc, n):
        live = np.nonzero((tc >= 0.005*n) & (tc > bc))[0]
        return (int(live[0]), int(live[-1])+1) if len(live) else (0, len(tc))
    r0, r1 = span(t.sum(1), b.sum(1), a.shape[1])
    c0, c1 = span(t[r0:r1].sum(0), b[r0:r1].sum(0), r1-r0)
    return r0, r1, c0, c1


def breast_mask(a, px=0.07):
    hist = np.bincount(a[::8, ::8].ravel().astype(np.int64), minlength=4096)
    bgv = int(np.argmax(hist[:1000]))
    m = ndi.uniform_filter(a.astype(np.float32), 5) > bgv+40
    lab, n = ndi.label(a >= L_SAT)
    if n:
        edge = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])); L = BODY_MAX_MM/px
        objs = ndi.find_objects(lab)
        kill = np.zeros(n+1, bool)
        for i in edge[edge > 0]:
            sl = objs[i-1]
            if max(sl[0].stop-sl[0].start, sl[1].stop-sl[1].start) >= L: kill[i] = True
        m &= ~kill[lab]
    lab, n = ndi.label(m[::2, ::2])
    if n == 0: return m
    sizes = np.bincount(lab.ravel()); sizes[0] = 0
    big = lab == np.argmax(sizes)
    inv, ni = ndi.label(~big)
    hs = np.bincount(inv.ravel()); small = hs < HOLE_MM2/(4*px*px); small[0] = False
    big |= small[inv]
    return np.kron(big, np.ones((2, 2), bool))[:a.shape[0], :a.shape[1]] & (m | np.kron(small[inv], np.ones((2, 2), bool))[:a.shape[0], :a.shape[1]])


def _fit(lo, hi, n, q):   # ABS_GRID = True
    a = (lo//q)*q
    return a, max(min(-(-hi//q)*q, (n//q)*q), a)


# ------------------------------------------------------------------ copied from operators/final/temporal.py (OLD_NIPPLE = False)
def nipple(M, q):
    left = M[:, :3].sum() >= M[:, -3:].sum()
    xs = np.arange(M.shape[1]); depth = (xs+1) if left else (M.shape[1]-xs)
    d = np.where(M, depth[None, :], 0).max(1).astype(float)*q
    rows = np.nonzero(d > 0)[0]
    if len(rows) == 0: return np.zeros(2), 1
    y0, y1 = rows[0], rows[-1]+1; dd = d[y0:y1]
    R = np.maximum(np.minimum.accumulate(dd), np.minimum.accumulate(dd[::-1])[::-1])
    p = dd-R; ya = int(np.argmax(p)); prom = float(p[ya])
    if prom <= 0:
        ya = int(np.argmax(dd)); lo = hi = ya
    else:
        lo = ya
        while lo > 0 and dd[lo-1] > R[ya]: lo -= 1
        hi = ya
        while hi < len(dd)-1 and dd[hi+1] > R[ya]: hi += 1
    seg = np.arange(lo, hi+1); top = seg[dd[seg] >= dd[seg].max()-1.0]
    yn = top.mean()+y0; dn = dd[top].mean()
    xn = (dn-q/2) if left else (M.shape[1]*q-dn+q/2)
    return np.array([(yn+0.5)*q, xn]), (1 if left else -1)


def geometry(a, px):
    """lab geometry: full-res breast mask (image coords), distance to breast edge (mm), nipple (pixel row, col), side."""
    r0, r1, c0, c1 = field(a)
    af = a[r0:r1, c0:c1].astype(np.float32)
    m = breast_mask(af, px); ys, xs = np.nonzero(m)
    q = 2**N_OCT
    y0, y1 = _fit(ys.min(), ys.max()+1, af.shape[0], q); x0, x1 = _fit(xs.min(), xs.max()+1, af.shape[1], q)
    mm = m[y0:y1, x0:x1]
    dsk = ndi.distance_transform_edt(np.pad(mm, 1, mode='edge'))[1:-1, 1:-1]*px
    d = dsk[GRID//2::GRID, GRID//2::GRID]
    nip, side = nipple(d > 0, GRID*px)
    off = np.array([r0+y0, c0+x0], float)
    nip_px = nip/px - 0.5 + off                      # inverse of temporal.points()
    M = np.zeros(a.shape, bool); M[r0:r1, c0:c1] = m
    D = np.zeros(a.shape, np.float32); D[r0+y0:r0+y1, c0+x0:c0+x1] = dsk     # as the operator: crop borders not an edge
    return M, D, nip_px, side, (r0, r1, c0, c1)


# ------------------------------------------------------------------ morphology
def disc_open(L, r):
    """flat opening by the disc {dy^2+dx^2 <= r^2}, by horizontal chords (exact)."""
    def op(X, f1):
        out = None
        for dy in range(-r, r+1):
            w = int(np.floor(np.sqrt(r*r - dy*dy)))
            H = f1(X, 2*w+1, axis=1, mode='nearest')
            Hs = np.empty_like(H)
            if dy > 0: Hs[:-dy] = H[dy:]; Hs[-dy:] = H[-1:]
            elif dy < 0: Hs[-dy:] = H[:dy]; Hs[:-dy] = H[:1]
            else: Hs[:] = H
            out = Hs if out is None else (np.minimum(out, Hs) if f1 is ndi.minimum_filter1d else np.maximum(out, Hs))
        return out
    return op(op(L, ndi.minimum_filter1d), ndi.maximum_filter1d)


@njit(cache=False)
def _line_op(X, dys, dxs, is_min):
    H, W = X.shape; out = np.empty_like(X); n = len(dys)
    for y in range(H):
        for x in range(W):
            v = X[y, x]
            for k in range(n):
                yy = min(max(y+dys[k], 0), H-1); xx = min(max(x+dxs[k], 0), W-1)
                u = X[yy, xx]
                if is_min:
                    if u < v: v = u
                else:
                    if u > v: v = u
            out[y, x] = v
    return out


def line_offsets(h, th):
    t = np.arange(-h, h+1)
    o = np.unique(np.stack([np.rint(t*np.sin(th)), np.rint(t*np.cos(th))], 1).astype(np.int64), axis=0)
    return o[:, 0].copy(), o[:, 1].copy()


def calcium_image(a, M, Dsk, px):
    """I = D = [T - sup_k gamma_line_k(T)] kept where > median + 4 robust sigma (local, 10 mm tiles, inner breast = >= 2 mm from edge), else 0.
    T = white top-hat of G_1(log a) by a disc of diameter 2*floor(0.75/px)+1 px; line segments 2*round(1/px)+1 px, 12 dirs."""
    ys, xs = np.nonzero(M)
    pad = 40
    ya, yb = max(ys.min()-pad, 0), min(ys.max()+1+pad, a.shape[0]); xa, xb = max(xs.min()-pad, 0), min(xs.max()+1+pad, a.shape[1])
    A = a[ya:yb, xa:xb].astype(np.float32); Mb = M[ya:yb, xa:xb]; inner = Dsk[ya:yb, xa:xb] >= 2.0
    L = ndi.gaussian_filter(np.log(A+1.0), 1.0)
    # outside the breast: replace by the nearest breast value so the air step does not create a top-hat
    idx = ndi.distance_transform_edt(~Mb, return_distances=False, return_indices=True)
    L = L[idx[0], idx[1]]; del idx
    r = int(np.floor(0.75/px))
    T = L - disc_open(L, r); del L
    h = int(round(1.0/px))
    S = np.zeros_like(T)
    for k in range(12):
        dy, dx = line_offsets(h, np.deg2rad(15*k))
        G = _line_op(_line_op(T, dy, dx, True), dy, dx, False)
        np.maximum(S, G, out=S)
    Dm = T - S; del S
    # local robust statistics on the inner breast, 10 mm tiles.
    # literal rule (lit): median + 4 * 1.4826 MAD  -> fails (D has ~45 % zeros, MAD is the scale of the lower half; keeps ~20 % of the breast)
    # used rule (I):      median + 4 * (q84.13 - q50)  (upper-half robust sigma; equals sigma for Gaussian noise)
    tl = int(round(10.0/px)); ny, nx = -(-Dm.shape[0]//tl), -(-Dm.shape[1]//tl)
    med = np.full((ny, nx), np.nan); sg = np.full((ny, nx), np.nan); su = np.full((ny, nx), np.nan)
    for i in range(ny):
        for j in range(nx):
            sl = (slice(i*tl, (i+1)*tl), slice(j*tl, (j+1)*tl))
            v = Dm[sl][inner[sl]]
            if v.size >= 0.25*tl*tl:
                md, q84 = np.percentile(v, [50, 84.13]); med[i, j] = md; sg[i, j] = 1.4826*np.median(np.abs(v-md)); su[i, j] = q84-md
    ok = np.isfinite(med)
    if not ok.any(): raise RuntimeError('no tile')
    ii = ndi.distance_transform_edt(~ok, return_distances=False, return_indices=True)
    zf = (Dm.shape[0]/ny, Dm.shape[1]/nx)
    up = lambda g: ndi.zoom(g[ii[0], ii[1]], zf, order=1, mode='nearest', grid_mode=True)[:Dm.shape[0], :Dm.shape[1]]
    medf, sgf, suf = up(med), up(sg), up(su)
    keep_lit = inner & (Dm > medf + 4.0*sgf)
    keep_up = inner & (Dm > medf + 4.0*suf)
    keep = keep_lit | keep_up
    yy, xx = np.nonzero(keep)
    flag = keep_up[keep]
    ni = max(inner.sum(), 1)
    stats = dict(r_disc=r, d_disc_mm=(2*r+1)*px, line_px=2*h+1, line_mm=(2*h+1)*px, tile_mm=tl*px,
                 thr_lit_med=float(np.median((med+4*sg)[ok])), thr_up_med=float(np.median((med+4*su)[ok])),
                 frac_keep_lit=float(keep_lit.sum()/ni), frac_keep_up=float(keep_up.sum()/ni), frac_zero_D=float((Dm[inner] <= 0).mean()))
    return (yy+ya).astype(np.int16), (xx+xa).astype(np.int16), Dm[keep].astype(np.float32), flag, stats


def components(R, px):
    lab, n = ndi.label(R, np.ones((3, 3)))
    out = []
    rr = int(np.ceil(2.0/px))+2
    for i, sl in enumerate(ndi.find_objects(lab)):
        y0, y1 = max(sl[0].start-rr, 0), min(sl[0].stop+rr, R.shape[0]); x0, x1 = max(sl[1].start-rr, 0), min(sl[1].stop+rr, R.shape[1])
        c = lab[y0:y1, x0:x1] == i+1
        dil = ndi.distance_transform_edt(~c)*px <= 2.0
        yy, xx = np.nonzero(c)
        out.append(dict(box=np.array([y0, y1, x0, x1]), comp=c, dil=dil, area=int(c.sum()),
                        cy=float(yy.mean()+y0), cx=float(xx.mean()+x0)))
    return out


def main():
    for w in sys.argv[1:]:
        for v in ['CC_recent', 'MLO_recent']:
            t0 = time.time()
            fn = f'{OUT}/{w}_{v}.npz'
            if os.path.exists(fn): continue
            px = json.load(open(f'data/{w}/{v}.json'))['pixel_size_mm']
            a = np.load(f'data/{w}/{v}.npy')
            M, Dsk, nip, side, fld = geometry(a, px)
            iy, ix, iv, iflag, st = calcium_image(a, M, Dsk, px)
            del a
            tg = np.load(f'data/{w}/{v}_target.npz')
            py, pxx = np.nonzero(tg['mc_mask']); strokes = tg['mc']
            comps = components(tg['region_mask'], px)
            o = np.load(f'organiser_runs/round_2/outputs/{w}/{v}.npz')
            ans = o['mc'][o['mc'][:, 2] >= float(o['mc_threshold'])] if len(o['mc']) else np.zeros((0, 3))
            rlab = o['region_labels']; rsc = o['region_scores']; rth = float(o['region_threshold'])
            # which operator regions are answered, and do they touch each target component
            answered = [k+1 for k in range(len(rsc)) if rsc[k] >= rth]
            for c in comps:
                y0, y1, x0, x1 = c['box']; sub = rlab[y0:y1, x0:x1][c['comp']]
                c['op_hit'] = bool(np.isin(sub, answered).any())
            rows = np.nonzero(M.any(1))[0]
            H, W = M.shape
            # chest-frame column coordinate of pixel centre: x = (col+0.5)*px (side +1) or (W-col-0.5)*px (side -1)
            xch = lambda col: (col+0.5)*px if side == 1 else (W-col-0.5)*px
            save = dict(px=px, shape=np.array([H, W]), side=side, nip=nip, xnip=xch(nip[1]), field=np.array(fld),
                        rows=np.array([rows[0], rows[-1]+1]), iy=iy, ix=ix, iv=iv, iflag=iflag, py=py.astype(np.int16), pxx=pxx.astype(np.int16),
                        strokes=strokes, ans=ans, stats=json.dumps(st), ncomp=len(comps),
                        breast_cols=np.stack([np.where(M.any(1), M.argmax(1), -1), np.where(M.any(1), W-1-M[:, ::-1].argmax(1), -1)], 1).astype(np.int16))
            for k, c in enumerate(comps):
                for kk in ['box', 'comp', 'dil', 'area', 'cy', 'cx', 'op_hit']: save[f'c{k}_{kk}'] = c[kk]
            np.savez_compressed(fn, **save)
            print(w, v, f'px={px} side={side} nip=({nip[0]:.0f},{nip[1]:.0f}) comps={len(comps)} nI={int(iflag.sum())} ',
                  json.dumps(st), f'{time.time()-t0:.0f}s', flush=True)


if __name__ == '__main__':
    main()
