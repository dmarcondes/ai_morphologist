"""Reviewer P, round 2, 'time' task: recent site -> same place in the prior image of the same view.
python -B reviews/P2_time_match.py <part> <nparts>   (run from the lab root; writes only under /tmp/p2/time/)
(1) first guess: the lab's nipple-frame transfer (functions copied from operators/final/{detect,temporal}.py, no import:
    importing would write __pycache__ into the lab);
(2) calcium matching: C = white top-hat (disc of diameter 1.5 mm) of the Gaussian-smoothed (sigma 1 px) log image, kept where
    > median + 4 * 1.4826 MAD over the breast (eroded 2 mm) of the crop; recent template = 16 x 16 mm window of G_0.3mm(C);
    prior search: rotations -20..20 deg step 5, translations |dy|,|dx| <= 30 mm (prior image axes) from the first guess,
    NCC (skimage match_template), top 3 distinct candidates >= 5 mm apart;
(3) prior paint strokes within 30 mm of the first guess, clustered (single linkage, 3 mm).
Geometry: recent offset d = (dy, dx) (recent px) from the site <-> prior native point c + k * S R(a) d, k = px_r/px_p,
R(a) = [[cos, -sin], [sin, cos]] acting on (row, col), S = diag(1, -1) if the chest sides differ else identity."""
import os
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[v] = '1'
import sys, json
import numpy as np
from scipy import ndimage as ndi
from scipy.cluster.hierarchy import fcluster, linkage
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

D = 'data'; O = 'organiser_runs/round_2/outputs'; OUT = '/tmp/p2/time'
WIN = 16.0; SEARCH = 30.0; ANGLES = list(range(-20, 21, 5)); SEP = 5.0; DISC_D = 1.5; KSIG = 4.0; BLUR = 0.3
ERODE = 2.0; PAINT_R = 30.0; CLUST = 3.0
CROP = 65.0      # half side (mm) of the crops on which the calcium images are computed
BLOCK = 4.5      # mm: side of the blocks in which the robust median / sigma of the top-hat are measured (local threshold)

SITES = [  # (group, woman, view, row, col)  None = target-region centroid
    ('missed', 'w08', 'CC', 2801, 1233), ('missed', 'w09', 'CC', 888, 233), ('missed', 'w01', 'MLO', 1447, 2738),
    ('missed', 'w11', 'MLO', 2024, 972), ('missed', 'w03', 'MLO', 1826, 1086),
    ('partner', 'w08', 'MLO', 2658, 1385), ('partner', 'w09', 'MLO', None, None), ('partner', 'w01', 'CC', 2135, 2956),
    ('partner', 'w11', 'CC', None, None), ('partner', 'w03', 'CC', 1223, 296),
    ('other', 'w34', 'CC', 1767, 1648), ('other', 'w34', 'CC', 2069, 1566), ('other', 'w31', 'CC', None, None),
    ('other', 'w31', 'MLO', None, None), ('other', 'w18', 'CC', None, None), ('other', 'w23', 'CC', 2466, 1165),
    ('other', 'w23', 'MLO', 2616, 951), ('other', 'w12', 'CC', 3320, 2846), ('other', 'w12', 'CC', 1332, 2607),
    ('other', 'w12', 'MLO', 2566, 2646), ('other', 'w28', 'CC', 2184, 128), ('other', 'w14', 'MLO', 2759, 1058),
    ('other', 'w13', 'CC', 3089, 56), ('other', 'w17', 'MLO', 1501, 1854), ('other', 'w02', 'MLO', 225, 481),
    ('other', 'w09', 'CC', 1812, 1464), ('other', 'w25', 'MLO', 2599, 1100)]

# ---------------- copied from operators/final/detect.py (field, breast_mask with FINE_MASK=SAT_BORDER=True, _fit with ABS_GRID)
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
        objs = ndi.find_objects(lab); kill = np.zeros(n+1, bool)
        for i in edge[edge > 0]:
            sl = objs[i-1]
            if max(sl[0].stop-sl[0].start, sl[1].stop-sl[1].start) >= L: kill[i] = True
        m &= ~kill[lab]
    del lab
    lab, n = ndi.label(m[::2, ::2])
    if n == 0: return m
    sizes = np.bincount(lab.ravel()); sizes[0] = 0
    big = lab == np.argmax(sizes)
    inv, ni = ndi.label(~big)
    hs = np.bincount(inv.ravel()); small = hs < HOLE_MM2/(4*px*px); small[0] = False
    big |= small[inv]
    return np.kron(big, np.ones((2, 2), bool))[:a.shape[0], :a.shape[1]] & (m | np.kron(small[inv], np.ones((2, 2), bool))[:a.shape[0], :a.shape[1]])


def _fit(lo, hi, n, q):
    a = (lo//q)*q
    return a, max(min(-(-hi//q)*q, (n//q)*q), a)


# ---------------- copied from operators/final/temporal.py (nipple, round-2 version; points)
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


def geo_of(a, px):
    """the operator's geo (off, q, d>0 grid) as in detect.grains, and the full-resolution breast mask."""
    r0, r1, c0, c1 = field(a)
    af = a[r0:r1, c0:c1].astype(np.float32)
    m = breast_mask(af, px); del af
    full = np.zeros(a.shape, bool); full[r0:r1, c0:c1] = m
    ys, xs = np.nonzero(m); q = 2**N_OCT
    y0, y1 = _fit(ys.min(), ys.max()+1, m.shape[0], q); x0, x1 = _fit(xs.min(), xs.max()+1, m.shape[1], q)
    M = m[y0:y1, x0:x1][GRID//2::GRID, GRID//2::GRID]
    nip, side = nipple(M, GRID*px)
    return dict(off=(r0+y0, c0+x0), q=GRID*px, nip=nip, side=side), full


def to_frame(g, px, yx):
    return ((np.asarray(yx, float)-np.array(g['off'], float)+0.5)*px-g['nip'])*np.array([1.0, g['side']])


def from_frame(g, px, P):
    return (np.asarray(P, float)*np.array([1.0, g['side']])+g['nip'])/px+np.array(g['off'], float)-0.5


# ---------------- sampling / calcium
def rotm(a):
    t = np.deg2rad(a); c, s = np.cos(t), np.sin(t)
    return np.array([[c, -s], [s, c]])


def grid(h):
    e = np.arange(-h, h+1, dtype=np.float64); return np.meshgrid(e, e, indexing='ij')


def sample(arr, cn, a, k, flip, h, order=1, cval=np.nan):
    """arr native; returns the (2h+1)^2 crop in the recent orientation: value at offset d = arr(cn + k S R(a) d)."""
    DY, DX = grid(h); M = rotm(a)
    ry = M[0, 0]*DY+M[0, 1]*DX; rx = M[1, 0]*DY+M[1, 1]*DX
    y = cn[0]+k*ry; x = cn[1]+(-k if flip else k)*rx
    return ndi.map_coordinates(arr, [y, x], order=order, mode='constant', cval=cval, output=np.float32)


def disc(r):
    y, x = np.mgrid[-r:r+1, -r:r+1]; return (x*x+y*y) <= r*r+0.25


def calcium(raw, mask, px):
    """raw crop (float, NaN outside the image), breast mask crop -> top-hat TH, thresholded calcium C, threshold."""
    ok = np.isfinite(raw)
    L = np.log(np.where(ok, raw, np.nanmin(raw) if ok.any() else 0)+1.0).astype(np.float32)
    G = ndi.gaussian_filter(L, 1.0)
    r = int(round(DISC_D/2/px)); TH = G-ndi.grey_opening(G, footprint=disc(r))
    me = ndi.distance_transform_edt(np.pad(mask & ok, 1))[1:-1, 1:-1] > ERODE/px
    v = TH[me] if me.sum() >= 1000 else TH[ok]
    gm = float(np.median(v)); gs = 1.4826*float(np.median(np.abs(v-gm)))
    # local robust level: median and 1.4826 MAD of TH over the breast pixels of BLOCK x BLOCK mm blocks (blocks with < 1/4
    # breast take the crop-wide values), bilinearly interpolated; threshold = median + KSIG sigma
    B = int(round(BLOCK/px)); H, W = TH.shape; nb = (-(-H//B), -(-W//B))
    Tb = np.full((nb[0]*B, nb[1]*B), np.nan, np.float32); Tb[:H, :W] = np.where(me, TH, np.nan)
    blk = Tb.reshape(nb[0], B, nb[1], B).transpose(0, 2, 1, 3).reshape(nb[0], nb[1], -1)
    cnt = np.isfinite(blk).sum(-1); bad = cnt < B*B//4
    blk[bad] = 0.0
    med = np.nanmedian(blk, -1); sg = 1.4826*np.nanmedian(np.abs(blk-med[..., None]), -1)
    med[bad] = gm; sg[bad] = gs
    tmap = ndi.zoom((med+KSIG*sg).astype(np.float32), B, order=1, mode='nearest', grid_mode=True)[:H, :W]
    C = np.where(me & (TH > tmap), TH, 0).astype(np.float32)
    thr = float(np.median(tmap[me])) if me.any() else gm+KSIG*gs; sig = float(np.median(sg[~bad])) if (~bad).any() else gs
    return TH, C, thr, sig


def ncc_map(I, T, rel=1e-3):
    """zero-mean normalised cross-correlation of the template T at every position where it fits in I ('valid');
    0 where the image patch has variance below rel * the template variance (empty patches: no numerical blow-up)."""
    from scipy.signal import fftconvolve
    I = I.astype(np.float64); T = T.astype(np.float64); n = T.size
    Tz = T-T.mean(); tn = np.sqrt((Tz*Tz).sum())
    num = fftconvolve(I, Tz[::-1, ::-1], mode='valid')
    ones = np.ones_like(T)
    s1 = fftconvolve(I, ones, mode='valid'); s2 = fftconvolve(I*I, ones, mode='valid')
    var = np.maximum(s2-s1*s1/n, 0)
    ok = var > rel*tn*tn
    out = np.zeros_like(num); out[ok] = num[ok]/(tn*np.sqrt(var[ok]))
    return np.clip(out, -1, 1)


def search(Bp, T, H0, HS, hw, pxr):
    """NCC of T over the prior working crop Bp rotated by each angle about its centre; translations |dy|,|dx| <= SEARCH (mm,
    prior working axes). Returns the top 3 distinct candidates (>= SEP mm apart): v (working offset), ncc, angle; and the
    99th percentile of the max-over-angles NCC map."""
    best = None
    for a in ANGLES:
        Ra = sample(Bp, (H0, H0), a, 1.0, False, HS, 1, 0.0)
        ncc = ncc_map(Ra, T)                           # (2(HS-hw)+1)^2, index i <-> u = i-(HS-hw)
        n0 = HS-hw; UY, UX = grid(n0); M = rotm(a)
        vy = M[0, 0]*UY+M[0, 1]*UX; vx = M[1, 0]*UY+M[1, 1]*UX     # offset in the prior working frame
        ok = (np.abs(vy)*pxr <= SEARCH) & (np.abs(vx)*pxr <= SEARCH)
        ncc = np.where(ok, ncc, -np.inf)
        if best is None: best = ncc.copy(); bang = np.full(ncc.shape, a); VY = vy.copy(); VX = vx.copy()
        else:
            b = ncc > best; best[b] = ncc[b]; bang[b] = a; VY[b] = vy[b]; VX[b] = vx[b]
    fin = np.isfinite(best); p99 = float(np.percentile(best[fin], 99))
    lm = (best == ndi.maximum_filter(best, size=int(round(SEP/2/pxr))*2+1)) & fin & (best > 0)
    iy, ix = np.nonzero(lm); order = np.argsort(-best[iy, ix]); cands = []
    for j in order:
        v = np.array([VY[iy[j], ix[j]], VX[iy[j], ix[j]]])
        if all(np.hypot(*(v-cc['v']))*pxr >= SEP for cc in cands):
            cands.append(dict(v=v, ncc=float(best[iy[j], ix[j]]), a=int(bang[iy[j], ix[j]])))
        if len(cands) == 3: break
    return cands, p99


def part_ratio(C, inwin):
    """effective number of objects of the window: (sum m_i)^2 / sum m_i^2, m_i = calcium mass of object i (centroid inside)."""
    lab, n = ndi.label(C > 0, structure=np.ones((3, 3)))
    if n == 0: return 0.0
    yy, xx = np.nonzero(lab); l = lab[yy, xx]; cnt = np.bincount(l, minlength=n+1)[1:]
    cy = np.round(np.bincount(l, yy, n+1)[1:]/cnt).astype(int); cx = np.round(np.bincount(l, xx, n+1)[1:]/cnt).astype(int)
    m = np.bincount(l, C[yy, xx], n+1)[1:][inwin[cy, cx]]
    return float(m.sum()**2/(m*m).sum()) if len(m) and m.sum() > 0 else 0.0


def win_stats(C, inwin, px):
    """calcium mass (sum of C, log units x mm2) inside the window mask, number of connected objects of C>0 with centroid inside."""
    mass = float(C[inwin].sum())*px*px
    lab, n = ndi.label(C > 0, structure=np.ones((3, 3)))
    if n == 0: return mass, 0
    yy, xx = np.nonzero(lab); l = lab[yy, xx]; cnt = np.bincount(l, minlength=n+1)[1:]
    cy = np.c_[np.bincount(l, yy, n+1)[1:]/cnt, np.bincount(l, xx, n+1)[1:]/cnt]
    cy = np.round(cy).astype(int)
    return mass, int(inwin[cy[:, 0], cy[:, 1]].sum())


def clusters(P, thr_px):
    if len(P) == 0: return []
    if len(P) == 1: return [np.array([0])]
    lab = fcluster(linkage(P, 'single'), thr_px, 'distance')
    return [np.nonzero(lab == i)[0] for i in np.unique(lab)]


def tolist(x): return [float(v) for v in x]


# ---------------- per pair (woman, view)
def run_pair(w, view, sites):
    jr = json.load(open(f'{D}/{w}/{view}_recent.json')); jp = json.load(open(f'{D}/{w}/{view}_prior.json'))
    pxr = float(jr['pixel_size_mm']); pxp = float(jp['pixel_size_mm']); k = pxr/pxp
    R = np.load(f'{D}/{w}/{view}_recent.npy'); gr, mR = geo_of(R, pxr)
    P = np.load(f'{D}/{w}/{view}_prior.npy'); gp, mP = geo_of(P, pxp)
    flip = gr['side'] != gp['side']
    tr = np.load(f'{D}/{w}/{view}_recent_target.npz'); tp = np.load(f'{D}/{w}/{view}_prior_target.npz')
    orr = np.load(f'{O}/{w}/{view}_recent.npz'); op = np.load(f'{O}/{w}/{view}_prior.npz')
    ansr = orr['mc'][orr['mc'][:, 2] >= float(orr['mc_threshold'])][:, :2] if len(orr['mc']) else np.zeros((0, 2))
    ansp = op['mc'][op['mc'][:, 2] >= float(op['mc_threshold'])][:, :2] if len(op['mc']) else np.zeros((0, 2))
    strr = tr['mc'][:, :2] if len(tr['mc']) else np.zeros((0, 2)); strp = tp['mc'][:, :2] if len(tp['mc']) else np.zeros((0, 2))
    rs = np.atleast_1d(orr['region_scores']); rthr = float(orr['region_threshold'])
    hw = int(round(WIN/2/pxr)); H0 = int(round(CROP/pxr)); HS = int(round((SEARCH+WIN/2)/pxr))
    Rf, Pf = R, P
    mRf = mR.view(np.uint8); mPf = mP.view(np.uint8)
    out = []
    for grp, r, c, note in sites:
        rec = dict(group=grp, w=w, view=view, row=int(r), col=int(c), note=note, px_r=pxr, px_p=pxp, flip=bool(flip),
                   nip_r=tolist(gr['nip']), nip_p=tolist(gp['nip']), side_r=gr['side'], side_p=gp['side'])
        f = to_frame(gr, pxr, [r, c]); g0 = from_frame(gp, pxp, f)
        rec['frame_mm'] = tolist(f); rec['guess'] = tolist(g0)
        rec['guess_in_image'] = bool(0 <= g0[0] < Pf.shape[0] and 0 <= g0[1] < Pf.shape[1])
        rec['guess_in_breast'] = bool(rec['guess_in_image'] and mP[int(round(min(g0[0], Pf.shape[0]-1))), int(round(min(g0[1], Pf.shape[1]-1)))])
        # recent calcium (crop H0 around the site, native recent px)
        rawR = sample(Rf, (r, c), 0, 1.0, False, H0); mkR = sample(mRf, (r, c), 0, 1.0, False, H0, 0, 0) > 0.5
        THr, Cr, thr_r, sig_r = calcium(rawR, mkR, pxr)
        Br = ndi.gaussian_filter(Cr, BLUR/pxr)
        T = Br[H0-hw:H0+hw+1, H0-hw:H0+hw+1]
        inr = np.zeros_like(mkR); inr[H0-hw:H0+hw+1, H0-hw:H0+hw+1] = True
        rec['thr_r'] = thr_r; rec['sig_r'] = sig_r
        rec['mass_r'], rec['nobj_r'] = win_stats(Cr, inr, pxr)
        # prior working crop (resampled to the recent px, mirrored if flip), unrotated, centred on the first guess
        rawP = sample(Pf, g0, 0, k, flip, H0); mkP = sample(mPf, g0, 0, k, flip, H0, 0, 0) > 0.5
        THp, Cp, thr_p, sig_p = calcium(rawP, mkP, pxr)
        Bp = ndi.gaussian_filter(Cp, BLUR/pxr)
        rec['thr_p'] = thr_p; rec['sig_p'] = sig_p
        rec['pr_r'] = part_ratio(Cr, inr)
        cands = []; cb = []
        if T.max() <= 0:
            rec['status'] = 'no calcium in the recent window'
        else:
            cands, rec['ncc_p99'] = search(Bp, T, H0, HS, hw, pxr)
            # agreement check: the same search on the binary calcium (C > 0), blurred: every object weighs alike
            Tb = ndi.gaussian_filter((Cr > 0).astype(np.float32), BLUR/pxr)[H0-hw:H0+hw+1, H0-hw:H0+hw+1]
            cb, rec['ncc_p99_bin'] = search(ndi.gaussian_filter((Cp > 0).astype(np.float32), BLUR/pxr), Tb, H0, HS, hw, pxr)
            rec['status'] = 'ok'
        for lst in (cands, cb):
            for cc in lst:
                v = cc['v']; dn = k*np.array([v[0], -v[1] if flip else v[1]])
                cc['prior_rc'] = tolist(g0+dn); cc['shift_mm'] = tolist(dn*pxp); cc['shift_norm'] = float(np.hypot(*dn)*pxp)
                cc['v'] = tolist(v)
        rec['cands_bin'] = cb
        # supplementary: the same search with a 32 x 32 mm template (more calcium, more context)
        cx_ = []
        if T.max() > 0:
            T32 = Br[H0-2*hw:H0+2*hw+1, H0-2*hw:H0+2*hw+1]
            cx_, rec['ncc_p99_ctx'] = search(Bp, T32, H0, int(round((SEARCH+WIN)/pxr)), 2*hw, pxr)
            for cc in cx_:
                v = cc['v']; dn = k*np.array([v[0], -v[1] if flip else v[1]])
                cc['prior_rc'] = tolist(g0+dn); cc['shift_mm'] = tolist(dn*pxp); cc['shift_norm'] = float(np.hypot(*dn)*pxp)
                cc['v'] = tolist(v)
                if cands: cc['d_c1_mm'] = float(np.hypot(*(np.array(cc['prior_rc'])-np.array(cands[0]['prior_rc'])))*pxp)
        rec['cands_ctx'] = cx_
        rec['cands'] = cands
        # prior window statistics at candidate 1 (in the working crop: rotated square)
        DY, DX = np.mgrid[-H0:H0+1, -H0:H0+1]

        def prior_win(v, a):
            M = rotm(a); ey = DY-v[0]; ex = DX-v[1]
            uy = M[0, 0]*ey+M[1, 0]*ex; ux = M[0, 1]*ey+M[1, 1]*ex     # R(a)^T (p - v)
            return (np.abs(uy) <= hw+0.5) & (np.abs(ux) <= hw+0.5)
        if cands:
            c1 = cands[0]; pw = prior_win(c1['v'], c1['a']); rec['mass_p'], rec['nobj_p'] = win_stats(Cp, pw, pxr)
            rec['pr_p'] = part_ratio(Cp, pw)
            if cb: rec['bin_vs_c1_mm'] = float(np.hypot(*(np.array(cb[0]['prior_rc'])-np.array(c1['prior_rc'])))*pxp)
        rec['mass_p0'], rec['nobj_p0'] = win_stats(Cp, prior_win((0, 0), 0), pxr)   # at the first guess, no rotation

        def inwin_native(Pn, cn, a):
            if len(Pn) == 0: return np.zeros(0, bool), np.zeros((0, 2))
            dn = (np.asarray(Pn, float)-np.asarray(cn, float))/k
            if flip: dn[:, 1] = -dn[:, 1]
            d = dn @ rotm(a)           # R(a)^T dn for row vectors
            return (np.abs(d[:, 0]) <= hw+0.5) & (np.abs(d[:, 1]) <= hw+0.5), d
        sr, _ = inwin_native(strr, (r, c), 0); ar_, _ = inwin_native(ansr, (r, c), 0)
        rec['strokes_r'] = int(sr.sum()); rec['answers_r'] = int(ar_.sum())
        if cands:
            sp, _ = inwin_native(strp, cands[0]['prior_rc'], cands[0]['a']); ap, _ = inwin_native(ansp, cands[0]['prior_rc'], cands[0]['a'])
            rec['strokes_p'] = int(sp.sum()); rec['answers_p'] = int(ap.sum())
        sp0, _ = inwin_native(strp, g0, 0); ap0, _ = inwin_native(ansp, g0, 0)
        rec['strokes_p0'] = int(sp0.sum()); rec['answers_p0'] = int(ap0.sum())
        # prior paint strokes within PAINT_R of the first guess, clustered
        cl = []
        if len(strp):
            dd = np.hypot(*(strp-g0).T)*pxp; near = np.nonzero(dd <= PAINT_R)[0]
            for idx in clusters(strp[near], CLUST/pxp):
                ii = near[idx]; cen = strp[ii].mean(0)
                e = dict(centre=tolist(cen), n=int(len(ii)), area_px=float(tp['mc'][ii, 2].sum()),
                         d_guess_mm=float(np.hypot(*(cen-g0))*pxp))
                if cands: e['d_c1_mm'] = float(np.hypot(*(cen-np.array(cands[0]['prior_rc'])))*pxp)
                cl.append(e)
            cl.sort(key=lambda e: e['d_guess_mm'])
        rec['paint_clusters'] = cl
        rec['n_prior_strokes_total'] = int(len(strp))
        # ---------------- sheet
        sheet(rec, Rf, Pf, tr, tp, orr, ansr, ansp, rs, rthr, Br, Bp, H0, hw, k, flip)
        out.append(rec)
        json.dump(rec, open(f'{OUT}/json/{w}_{view}_{r}.json', 'w'), indent=1)
        print(w, view, r, c, rec['status'], [(round(cc['ncc'], 3), cc['a'], round(cc['shift_norm'], 1)) for cc in cands], flush=True)
    return out


def show(ax, img, title, hw, px, lim=None):
    v = img[np.isfinite(img)]
    lo, hi = lim if lim is not None else (np.percentile(v, [1, 99.9]) if v.size else (0, 1))
    cm = plt.get_cmap('gray').copy(); cm.set_bad('black')
    ext = (-(hw+0.5)*px, (hw+0.5)*px, (hw+0.5)*px, -(hw+0.5)*px)
    ax.imshow(img, cmap=cm, vmin=lo, vmax=hi, interpolation='nearest', extent=ext)
    ax.set_title(title, fontsize=9); ax.tick_params(labelsize=7)
    return ext


def cont(ax, m, color, lw, hw, px, ls='solid'):
    if m.any() and not m.all():
        e = np.arange(-hw, hw+1)*px; ax.contour(e, e, m.astype(float), [0.5], colors=color, linewidths=lw, linestyles=ls)


def marks(ax, d, px, color='cyan'):
    if len(d): ax.scatter(d[:, 1]*px, d[:, 0]*px, s=110, facecolors='none', edgecolors=color, linewidths=0.9)


def sheet(rec, Rf, Pf, tr, tp, orr, ansr, ansp, rs, rthr, Br, Bp, H0, hw, k, flip):
    w, view, r, c = rec['w'], rec['view'], rec['row'], rec['col']; px = rec['px_r']
    fig, axs = plt.subplots(2, 4, figsize=(25, 13.6), dpi=100)
    rc = sample(Rf, (r, c), 0, 1.0, False, hw)
    show(axs[0, 0], rc, f'(a) {w} {view}_recent site ({r},{c}), 16x16 mm (axes in mm)', hw, px)
    show(axs[0, 1], rc, '(b) recent: paint red, target yellow, op answers cyan, op region green (dotted: below thr)', hw, px)
    pm = sample(tr['mc_mask'].astype(np.float32), (r, c), 0, 1.0, False, hw, 0, 0) > 0.5
    tm = sample(tr['region_mask'].astype(np.float32), (r, c), 0, 1.0, False, hw, 0, 0) > 0.5
    rl = sample(orr['region_labels'].astype(np.float32), (r, c), 0, 1.0, False, hw, 0, 0).astype(int)
    cont(axs[0, 1], pm, 'red', 0.8, hw, px); cont(axs[0, 1], tm, 'yellow', 1.2, hw, px)
    good = np.isin(rl, np.nonzero(rs >= rthr)[0]+1); bad = (rl > 0) & ~good
    cont(axs[0, 1], good, 'lime', 1.2, hw, px); cont(axs[0, 1], bad, 'lime', 0.8, hw, px, 'dotted')
    marks(axs[0, 1], ansr-np.array([r, c]), px)
    Tr = Br[H0-hw:H0+hw+1, H0-hw:H0+hw+1]; lim = (0.0, max(float(Tr.max()), 1e-6))
    show(axs[0, 2], Tr, f'recent calcium G0.3(C) (template), grey 0..{lim[1]:.3f} (shared with next panel)', hw, px, lim)
    g0 = np.array(rec['guess']); cands = rec['cands']
    if cands:
        c1 = cands[0]; v = np.array(c1['v'])
        Pc = sample(Bp, (H0+v[0], H0+v[1]), c1['a'], 1.0, False, hw, 1, 0.0)
        show(axs[0, 3], Pc, f'prior calcium G0.3(C) at cand 1, SAME grey scale; peak = {Pc.max()/lim[1]:.2f} x recent peak', hw, px, lim)
    else: axs[0, 3].set_axis_off()

    def ptitle(lab, cc):
        p = cc['prior_rc']; s = cc['shift_mm']
        return (f'{lab}: prior ({p[0]:.0f},{p[1]:.0f}) NCC={cc["ncc"]:.3f}\n'
                f'shift from guess ({s[0]:+.1f},{s[1]:+.1f}) mm |{cc["shift_norm"]:.1f}| rot {cc["a"]:+d} deg')
    for j, ax in enumerate(axs[1, :2]):
        if len(cands) > j:
            cc = cands[j]; show(ax, sample(Pf, cc['prior_rc'], cc['a'], k, flip, hw), ptitle(f'cand {j+1}', cc), hw, px)
        else: ax.set_axis_off(); ax.set_title('no candidate' if j else rec['status'], fontsize=9)
    show(axs[1, 2], sample(Pf, g0, 0, k, flip, hw), f'lab nipple-frame guess: prior ({g0[0]:.0f},{g0[1]:.0f}), rot 0', hw, px)
    if cands:
        cc = cands[0]; ax = axs[1, 3]; img = sample(Pf, cc['prior_rc'], cc['a'], k, flip, hw)
        show(ax, img, 'cand 1 with prior paint (red) and prior op answers (cyan)', hw, px)
        pmp = sample(tp['mc_mask'].astype(np.float32), cc['prior_rc'], cc['a'], k, flip, hw, 0, 0) > 0.5
        cont(ax, pmp, 'red', 0.8, hw, px)
        if len(ansp):
            dn = (ansp-np.array(cc['prior_rc']))/k
            if flip: dn[:, 1] = -dn[:, 1]
            d = dn @ rotm(cc['a']); d = d[(np.abs(d) <= hw+3).all(1)]; marks(ax, d, px)
    else: axs[1, 3].set_axis_off()
    for ax in axs.ravel():
        ax.set_xlim(-(hw+0.5)*px, (hw+0.5)*px); ax.set_ylim((hw+0.5)*px, -(hw+0.5)*px)
    cx_ = rec.get('cands_ctx', [])
    ctx = (f'32 mm-template search: c1 prior ({cx_[0]["prior_rc"][0]:.0f},{cx_[0]["prior_rc"][1]:.0f}) NCC {cx_[0]["ncc"]:.3f}, rot {cx_[0]["a"]:+d}, '
           f'{cx_[0].get("d_c1_mm", np.nan):.1f} mm from 16 mm cand 1; c2 NCC {cx_[1]["ncc"]:.3f}' if len(cx_) > 1 else '32 mm-template search: -')
    fig.suptitle(f'{w} {view} recent ({r},{c}) [{rec["group"]}] {rec["note"]} -- bottom row: prior crops of the same 16 mm, '
                 f'resampled/rotated to the recent orientation (k={k:.4f}, mirrored={flip})\n{ctx}', fontsize=11)
    plt.tight_layout(rect=(0, 0, 1, 0.96)); plt.savefig(f'{OUT}/{w}_{view}_{r}.png'); plt.close(fig)


def resolve():
    out = []
    for grp, w, view, r, c in SITES:
        rm = np.load(f'{D}/{w}/{view}_recent_target.npz')['region_mask']; lab, n = ndi.label(rm)
        yy, xx = np.nonzero(lab); l = lab[yy, xx]; sz = np.bincount(l, minlength=n+1)[1:]
        cen = list(zip(np.bincount(l, yy, n+1)[1:]/np.maximum(sz, 1), np.bincount(l, xx, n+1)[1:]/np.maximum(sz, 1)))
        if r is None:
            i = int(np.argmax(sz))
            r, c = int(round(cen[i][0])), int(round(cen[i][1])); note = f'target centroid (component {i+1} of {n})'
        else:
            note = 'given point, inside target' if lab[r, c] else 'given point, NOT inside a target region'
            if grp == 'partner' and w == 'w08' and lab[r, c] == 0:
                dist, ind = ndi.distance_transform_edt(~rm, return_indices=True); li = lab[ind[0][r, c], ind[1][r, c]]
                r, c = int(round(cen[li-1][0])), int(round(cen[li-1][1])); note = 'given point outside target: centroid of nearest component'
        out.append((grp, w, view, r, c, note))
    return out


if __name__ == '__main__':
    part, npart = int(sys.argv[1]), int(sys.argv[2])
    os.makedirs(f'{OUT}/json', exist_ok=True)
    S = resolve(); pairs = {}
    for grp, w, view, r, c, note in S: pairs.setdefault((w, view), []).append((grp, r, c, note))
    keys = list(pairs)
    for i, (w, view) in enumerate(keys):
        if i % npart == part: run_pair(w, view, pairs[(w, view)])
