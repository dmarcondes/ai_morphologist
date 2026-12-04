"""Rod / tram-track / fine-linear measurements per region (round 2), for the external reviewer's question.
Sets: the 53 recent cases of reviews/S_fig/r2/cases/index.csv (joined to reviews/S_results/r2_cases.json for the answer
region / target component) and every answer region on the PRIOR images (kind 'prior').
J = noise-equalised image of operators/final/detect.py (anamorphosis, octave 0, computed exactly as detect.grains does it);
units of J = the lab's noise unit. Definitions: see reviews/S_results/r2_rod.md.
Writes reviews/S_results/r2_rod.csv, r2_rod_objects.csv and figures in reviews/S_fig/r2/rod/.
Run: python -B r2_rod_measure.py [nproc]"""
import sys, os, json, csv
sys.dont_write_bytecode = True
os.environ.setdefault('OMP_NUM_THREADS', '1'); os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import ConvexHull, cKDTree
from scipy.spatial.distance import pdist
from skimage.morphology import skeletonize
from PIL import Image, ImageDraw, ImageFont
sys.path.append('/lab/operators/final')   # appended: operator.py would shadow stdlib
import detect

LAB = '/lab'
RES = LAB+'/reviews/S_results'
FIG = LAB+'/reviews/S_fig/r2/rod'
RUN = 'round_2'
DISC_MM, PEAK_MM, OBJWIN_MM, NEAR_MM = 3.0, 0.3, 6.0, 8.0
ROD_W, ROD_E, ROD_ANG, FINE_W, SAT_MM = 0.5, 2.0, 25.0, 0.35, 0.5
TRAM_E, TRAM_ANG, TRAM_OFF, TRAM_OVL = 2.5, 20.0, (0.6, 3.0), 0.5
LINE_MM, N_ORI, LINE_THR, LINE_MIN, LINE_R = 1.5, 12, 4.0, 1.5, 6.0
EXT_MM, TRACK_TOL, GAP_MM = 15.0, 1.0, 8.0
HH = os.environ.get('R2ROD_HH', 'own')     # 'own' (primary: own-peak half-height) or 'strict' (half-height as written)
SFX = '' if HH == 'own' else '_strictHH'
# figures: (kind, woman, view, i) of the reviewer's list (+ the other named regions of the summary)
FIGS = {('false', 'w23', 'CC', 1), ('false', 'w23', 'MLO', 1), ('false', 'w12', 'CC', 1), ('false', 'w12', 'CC', 2),
        ('false', 'w12', 'MLO', 1), ('found', 'w15', 'MLO', 1), ('found', 'w03', 'CC', 1), ('found', 'w02', 'CC', 1),
        ('false', 'w28', 'CC', 1), ('found', 'w23', 'MLO', 1),
        ('found', 'w15', 'CC', 1), ('found', 'w23', 'CC', 1), ('false', 'w34', 'CC', 1)}


def odd(x):
    n = int(round(x)); return n if n % 2 else (n+1 if x > n else n-1)


# ---------------------------------------------------------------- image
def load(w, view, rnd):
    a = np.load(f'{LAB}/data/{w}/{view}_{rnd}.npy')
    px = float(json.load(open(f'{LAB}/data/{w}/{view}_{rnd}.json'))['pixel_size_mm'])
    t = np.load(f'{LAB}/data/{w}/{view}_{rnd}_target.npz')
    o = np.load(f'{LAB}/organiser_runs/{RUN}/outputs/{w}/{view}_{rnd}.npz')
    mc = o['mc']; thr = float(o['mc_threshold'])
    d = dict(a=a, px=px, tmask=t['region_mask'], lab=o['region_labels'], rsc=o['region_scores'],
             rthr=float(o['region_threshold']), mthr=thr, ans=mc[mc[:, 2] >= thr][:, :2].astype(float))
    # J exactly as detect.grains (octave 0): field -> breast mask -> grid-aligned box -> anamorphosis
    r0, r1, c0, c1 = detect.field(a)
    ac = a[r0:r1, c0:c1].astype(np.float32)
    m = detect.breast_mask(ac, px); ys, xs = np.nonzero(m); q = 2**detect.N_OCT
    y0, y1 = detect._fit(ys.min(), ys.max()+1, ac.shape[0], q); x0, x1 = detect._fit(xs.min(), xs.max()+1, ac.shape[1], q)
    J, S, _ = detect.anamorphosis(ac[y0:y1, x0:x1], m[y0:y1, x0:x1], erode=30)
    Jf = np.full(a.shape, float(J.min()), np.float32); Jf[r0+y0:r0+y1, c0+x0:c0+x1] = J
    br = np.zeros(a.shape, bool); br[r0:r1, c0:c1] = m
    d.update(J=Jf, breast=br)
    return d


# ---------------------------------------------------------------- morphology
def disc_op(f, dd, op):
    """exact flat erosion (op=minimum_filter1d) / dilation (maximum_filter1d) by detect.disc(dd), dd odd, as a min/max of
    1D filters along the chords of the disc (checked equal to ndi.grey_erosion/dilation with the disc footprint)."""
    fp = detect.disc(dd); r = (dd-1)//2; H, W = f.shape
    P = np.pad(f, r, mode='edge'); out = None
    comb = np.minimum if op is ndi.minimum_filter1d else np.maximum
    for i in range(r+1):
        s = int(fp[i].sum())
        if s == 0: continue
        h = op(P, s, axis=1, mode='nearest')
        for ii in {i, dd-1-i}:
            sl = h[ii:ii+H, r:r+W]
            out = sl.copy() if out is None else comb(out, sl)
    return out


def line_fp(n, th):
    h = (n-1)/2; k = np.arange(n)-h
    yy = np.rint(-k*np.sin(th)).astype(int); xx = np.rint(k*np.cos(th)).astype(int)
    R = int(np.abs(np.concatenate([yy, xx])).max())
    fp = np.zeros((2*R+1, 2*R+1), bool); fp[yy+R, xx+R] = True
    return fp


def feret(ys, xs):
    """maximum Feret diameter (px) of a pixel set, on the corners of its pixels."""
    c = np.concatenate([np.stack([ys+dy, xs+dx], 1) for dy in (-.5, .5) for dx in (-.5, .5)])
    c = np.unique(c, axis=0)
    if len(c) > 8:
        try: c = c[ConvexHull(c).vertices]
        except Exception: pass
    return float(pdist(c).max()) if len(c) > 1 else 0.0


def pca_axis(P):
    """P (n,2) in (y, x). Returns unit axis (dy, dx) of largest variance and angle (deg, 0 = image +x, counter-clockwise
    on the displayed image, in [0, 180))."""
    Q = P-P.mean(0)
    if len(P) < 2 or np.allclose(Q, 0): return np.array([0.0, 1.0]), np.nan
    w, v = np.linalg.eigh(Q.T@Q/len(P)); a = v[:, -1]
    return a, float(np.degrees(np.arctan2(-a[0], a[1])) % 180)


def angdiff(a, b):
    d = abs(a-b) % 180; return min(d, 180-d)


def skel_length(sk):
    """length (px) of a skeleton: 4-links count 1, diagonal links sqrt(2) unless the two pixels are also joined through a
    common 4-neighbour of the skeleton."""
    s = np.pad(sk, 1)
    L = float((s[:, 1:] & s[:, :-1]).sum()+(s[1:] & s[:-1]).sum())
    for dx in (1, -1):
        a = s[1:, 1:] if dx == 1 else s[1:, :-1]; b = s[:-1, :-1] if dx == 1 else s[:-1, 1:]
        # pixels p=(y,x), q=(y+1,x+dx)
        p = s[:-1, :-1] if dx == 1 else s[:-1, 1:]; q = s[1:, 1:] if dx == 1 else s[1:, :-1]
        c1 = s[1:, :-1] if dx == 1 else s[1:, 1:]          # (y+1, x)
        c2 = s[:-1, 1:] if dx == 1 else s[:-1, :-1]        # (y, x+dx)
        L += np.sqrt(2)*float((p & q & ~c1 & ~c2).sum())
    return L


def beads(sk, Tl, m):
    """number of regional maxima of T on the skeleton graph (8-adjacency) with dynamic >= 0.25 m (the highest maximum of
    each connected piece of skeleton counts, its dynamic being infinite)."""
    ys, xs = np.nonzero(sk); n = len(ys)
    if n == 0: return 0
    v = Tl[ys, xs]; idx = -np.ones(sk.shape, int); idx[ys, xs] = np.arange(n)
    par = -np.ones(n, int); peak = np.zeros(n); dyn = []
    def root(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    H, W = sk.shape
    for i in np.argsort(-v, kind='stable'):
        rs = set()
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                y, x = ys[i]+dy, xs[i]+dx
                if (dy or dx) and 0 <= y < H and 0 <= x < W and idx[y, x] >= 0 and par[idx[y, x]] >= 0:
                    rs.add(root(idx[y, x]))
        if not rs: par[i] = i; peak[i] = v[i]; continue
        rs = sorted(rs, key=lambda r: -peak[r]); R = rs[0]
        for r in rs[1:]: dyn.append(peak[r]-v[i]); par[r] = R
        par[i] = R
    nroot = sum(1 for i in range(n) if par[i] == i)
    return nroot+int(np.sum(np.array(dyn) >= 0.25*m)) if dyn else nroot


# ---------------------------------------------------------------- one region
def measure(d, case):
    px = d['px']; a = d['a']; H, W = a.shape
    rmask = case['rmask']; cy, cx = case['rcy'], case['rcx']
    ans = d['ans']
    if len(ans):
        yi = np.clip(np.round(ans[:, 0]).astype(int), 0, H-1); xi = np.clip(np.round(ans[:, 1]).astype(int), 0, W-1)
        dist = np.hypot(ans[:, 0]-cy, ans[:, 1]-cx)*px
        seed = np.nonzero(rmask[yi, xi] | (dist <= NEAR_MM))[0]
    else:
        seed = np.zeros(0, int); dist = np.zeros(0)
    far = float(dist[seed].max()) if len(seed) else 0.0
    half = int(np.ceil((far+OBJWIN_MM/2+EXT_MM+6.0)/px))
    wy0, wy1, wx0, wx1 = max(int(cy)-half, 0), min(int(cy)+half+1, H), max(int(cx)-half, 0), min(int(cx)+half+1, W)
    Jw = d['J'][wy0:wy1, wx0:wx1]; brw = d['breast'][wy0:wy1, wx0:wx1]
    dd = odd(DISC_MM/px)
    T = Jw-disc_op(disc_op(Jw, dd, ndi.minimum_filter1d), dd, ndi.maximum_filter1d)
    T = np.where(brw, T, 0).astype(np.float32)
    sdT = float(1.4826*np.median(np.abs(T[brw]-np.median(T[brw])))) if brw.any() else np.nan
    # ---- objects
    rp = PEAK_MM/px; ow = int(round(OBJWIN_MM/2/px))
    comps = []                       # (member seed idx, peak m, set of window flat indices)
    for s in seed:
        y, x = ans[s, 0]-wy0, ans[s, 1]-wx0
        iy, ix = int(round(y)), int(round(x)); R = int(np.ceil(rp))
        ya, yb, xa, xb = max(iy-R, 0), min(iy+R+1, T.shape[0]), max(ix-R, 0), min(ix+R+1, T.shape[1])
        yy, xx = np.mgrid[ya:yb, xa:xb]; inn = (yy-y)**2+(xx-x)**2 <= rp*rp
        if not inn.any(): inn = (yy == iy) & (xx == ix)
        sub = np.where(inn, T[ya:yb, xa:xb], -np.inf); k = np.argmax(sub)
        my, mx = yy.ravel()[k], xx.ravel()[k]; m = float(T[my, mx])
        if not m > 0: continue
        for _it in range(30):
            if HH == 'own':          # climb to the regional maximum (the 0.3 mm maximum can sit on a brighter flank)
                while True:
                    y0_, y1_, x0_, x1_ = max(my-1, 0), min(my+2, T.shape[0]), max(mx-1, 0), min(mx+2, T.shape[1])
                    nb = T[y0_:y1_, x0_:x1_]; k = np.argmax(nb)
                    if nb.ravel()[k] <= T[my, mx]: break
                    my, mx = y0_+k//nb.shape[1], x0_+k % nb.shape[1]
                m = float(T[my, mx])
            ya, yb, xa, xb = max(my-ow, 0), min(my+ow+1, T.shape[0]), max(mx-ow, 0), min(mx+ow+1, T.shape[1])
            sub = T[ya:yb, xa:xb]; cy_, cx_ = my-ya, mx-xa
            def comp(l):
                lb, _ = ndi.label(sub >= l, structure=np.ones((3, 3))); return lb == lb[cy_, cx_]
            c0 = comp(m/2)
            if HH != 'own' or not (sub[c0] > m).any(): break
            # own-peak rule: saddle = highest level >= m/2 at which the component reaches something brighter than m
            lo, hi = m/2, m
            for _ in range(18):
                mid = (lo+hi)/2
                if (sub[comp(mid)] > m).any(): lo = mid
                else: hi = mid
            if m-lo >= 0.25*m:       # a distinct maximum (dynamic >= 25 % of m): its own set, cut at the saddle
                c0 = comp(hi); break
            # not distinct: the point belongs to the brighter structure across the saddle -> restart from its maximum
            cl = comp(lo); k = np.argmax(np.where(cl, sub, -np.inf))
            my, mx = ya+k//sub.shape[1], xa+k % sub.shape[1]
        cyx = np.nonzero(c0)
        flat = set(((cyx[0]+ya)*T.shape[1]+cyx[1]+xa).tolist())
        comps.append(([int(s)], m, flat))
    # merge components that share pixels (a point whose maximum lies in another's component, or overlapping sets)
    merged = True
    while merged:
        merged = False
        for i in range(len(comps)):
            for j in range(i+1, len(comps)):
                if comps[i][2] & comps[j][2]:
                    comps[i] = (comps[i][0]+comps[j][0], max(comps[i][1], comps[j][1]), comps[i][2] | comps[j][2])
                    del comps[j]; merged = True; break
            if merged: break
    objs = []
    for mem, m, flat in comps:
        f = np.array(sorted(flat)); ys, xs = f//T.shape[1], f % T.shape[1]
        y0, x0 = ys.min()-2, xs.min()-2
        msk = np.zeros((ys.max()-y0+3, xs.max()-x0+3), bool); msk[ys-y0, xs-x0] = True
        Tl = T[max(y0, 0):y0+msk.shape[0], max(x0, 0):x0+msk.shape[1]]
        Tl = np.pad(Tl, ((max(-y0, 0), msk.shape[0]-Tl.shape[0]-max(-y0, 0)), (max(-x0, 0), msk.shape[1]-Tl.shape[1]-max(-x0, 0))))
        edt = ndi.distance_transform_edt(msk); sk = skeletonize(msk)
        if not sk.any(): sk = edt == edt.max()
        L = feret(ys.astype(float), xs.astype(float))*px
        Wd = 2*float(edt.max())*px
        P = np.stack([ys, xs], 1).astype(float)
        ax, ang = pca_axis(P)
        objs.append(dict(members=mem, npts=len(mem), m=m, area=len(ys)*px*px, L=L, W=Wd,
                         W_med=2*float(np.median(edt[sk]))*px, elong=L/Wd, ang=ang,
                         beads=beads(sk, Tl, m), meanT=float(T[ys, xs].mean()),
                         cy=float(ys.mean())+wy0, cx=float(xs.mean())+wx0, ys=ys, xs=xs))
    n = len(objs)
    out = dict(n_seed=int(len(seed)), n=n, sdT=sdT, disc_px=dd)
    C = np.array([[o['cy'], o['cx']] for o in objs])*px if n else np.zeros((0, 2))   # mm, (y, x)
    gc = C.mean(0) if n else np.array([cy, cx])*px
    # ---- group geometry
    track_def = n >= 2
    if n >= 2:
        ax, gang = pca_axis(C); nrm = np.array([-ax[1], ax[0]])
        u = (C-gc)@ax; v = (C-gc)@nrm
        E1, E2 = float(u.max()-u.min()), float(v.max()-v.min())
        lin = E2/E1 if E1 > 0 else np.nan
    elif n == 1:
        o = objs[0]; ax, gang = pca_axis(np.stack([o['ys'], o['xs']], 1).astype(float))
        nrm = np.array([-ax[1], ax[0]]); u = np.zeros(1); v = np.zeros(1); E1 = E2 = 0.0; lin = np.nan
    else:
        ax, gang, nrm = np.array([0.0, 1.0]), np.nan, np.array([-1.0, 0.0]); u = v = np.zeros(0); E1 = E2 = 0.0; lin = np.nan
    out.update(E1=E1, E2=E2, linearity=lin, track_angle=gang, track_defined=int(track_def))
    # ---- rods, coarse, fine, satellites
    wt = np.array([o['area']*o['meanT'] for o in objs]); tot = wt.sum() if n else np.nan
    for i, o in enumerate(objs):
        o['dax'] = float(abs(v[i])) if n >= 2 else np.nan
        o['dang'] = angdiff(o['ang'], gang) if (np.isfinite(o['ang']) and np.isfinite(gang)) else np.nan
        aligned = (o['dang'] <= ROD_ANG) if track_def else True     # n = 1: shape only
        o['rod'] = bool(o['W'] >= ROD_W and o['elong'] >= ROD_E and aligned)
        o['cls'] = 'rod' if o['rod'] else ('coarse' if o['W'] >= ROD_W else 'fine')
    if n:
        isrod = np.array([o['rod'] for o in objs]); Wv = np.array([o['W'] for o in objs])
        out.update(n_rod=int(isrod.sum()), rod_frac=float(wt[isrod].sum()/tot), coarse_frac=float(wt[Wv >= ROD_W].sum()/tot),
                   fine_frac=float(wt[Wv < FINE_W].sum()/tot),
                   satellites=int(sum(1 for o in objs if o['W'] < FINE_W and o['dax'] > SAT_MM)) if n >= 2 else np.nan,
                   W_med_group=float(np.median(Wv)), W_max=float(Wv.max()),
                   L_max=float(max(o['L'] for o in objs)), beads_max=int(max(o['beads'] for o in objs)),
                   peak_max=float(max(o['m'] for o in objs)))
    else:
        out.update(n_rod=0, rod_frac=np.nan, coarse_frac=np.nan, fine_frac=np.nan, satellites=np.nan, W_med_group=np.nan,
                   W_max=np.nan, L_max=np.nan, beads_max=np.nan, peak_max=np.nan)

    # ---- tram pairs
    def pairs(items):
        """items: list of (ang_deg, ys_mm, xs_mm) pixel coordinates; parallel pairs as defined in 5."""
        cnt = 0; pr = []
        for i in range(len(items)):
            for j in range(i+1, len(items)):
                a1, y1, x1 = items[i]; a2, y2, x2 = items[j]
                if not (np.isfinite(a1) and np.isfinite(a2)) or angdiff(a1, a2) > TRAM_ANG: continue
                t1, t2 = np.radians(a1), np.radians(a2)
                vx, vy = np.cos(t1)+np.cos(t2)*np.sign(np.cos(t1-t2)), -(np.sin(t1)+np.sin(t2)*np.sign(np.cos(t1-t2)))
                nn = np.hypot(vx, vy); vx, vy = vx/nn, vy/nn
                # (vx, vy): common direction in image (x, y); normal (-vy, vx)
                off = abs(-(x2.mean()-x1.mean())*vy+(y2.mean()-y1.mean())*vx)
                if not (TRAM_OFF[0] <= off <= TRAM_OFF[1]): continue
                p1 = x1*vx+y1*vy; p2 = x2*vx+y2*vy; e = px/2
                lo1, hi1, lo2, hi2 = p1.min()-e, p1.max()+e, p2.min()-e, p2.max()+e
                ov = min(hi1, hi2)-max(lo1, lo2)
                if ov >= TRAM_OVL*min(hi1-lo1, hi2-lo2): cnt += 1; pr.append((i, j))
        return cnt, pr
    thin = [o for o in objs if o['elong'] >= TRAM_E]
    out['tram_obj'], prs = pairs([(o['ang'], (o['ys']+wy0)*px, (o['xs']+wx0)*px) for o in thin])
    for o in objs: o['tram'] = 0
    for i, j in prs: thin[i]['tram'] += 1; thin[j]['tram'] += 1
    # line map
    nl = odd(LINE_MM/px); Rm = np.zeros_like(T)
    for th in np.arange(N_ORI)*np.pi/N_ORI:
        Rm = np.maximum(Rm, ndi.grey_opening(T, footprint=line_fp(nl, th), mode='nearest'))
    YY, XX = np.ogrid[:T.shape[0], :T.shape[1]]
    gyx = gc/px-np.array([wy0, wx0])                        # group centroid, window px
    disc6 = (YY-gyx[0])**2+(XX-gyx[1])**2 <= (LINE_R/px)**2
    # strict definition (R >= 4 J units = 4 lab noise s.d.): documented only (it saturates on tissue texture)
    sm = (Rm >= LINE_THR) & brw
    out['strict_frac6'] = float(sm[disc6 & brw].mean()) if (disc6 & brw).any() else np.nan
    out['line_thr'] = LINE_THR*sdT                          # adopted: 4 x robust s.d. of T over the window's breast pixels
    lmap = (Rm >= out['line_thr']) & brw
    out['line_frac6'] = float(lmap[disc6 & brw].mean()) if (disc6 & brw).any() else np.nan
    ll, nll = ndi.label(lmap, structure=np.ones((3, 3)))
    sl = ndi.find_objects(ll)
    keep = np.zeros(nll+1, bool)
    for k, s in enumerate(sl, 1):
        hgt, wid = s[0].stop-s[0].start, s[1].stop-s[1].start
        if np.hypot(hgt, wid)*px < LINE_MIN: continue
        ys, xs = np.nonzero(ll[s] == k)
        if feret(ys.astype(float), xs.astype(float))*px >= LINE_MIN: keep[k] = True
    lines = keep[ll] & lmap; llab = np.where(lines, ll, 0)
    near = llab*disc6
    ids = [k for k in np.unique(near) if k > 0]
    items = []; totlen = 0.0
    for k in ids:
        mk = near == k; totlen += skel_length(skeletonize(mk))*px
        ys, xs = np.nonzero(mk); _, ang = pca_axis(np.stack([ys, xs], 1).astype(float))
        items.append((ang, (ys+wy0)*px, (xs+wx0)*px))
    out['tram_line'], _ = pairs(items); out['n_line6'] = len(ids); out['line_len6'] = totlen
    # ---- track continuation
    memb = set(s for o in objs for s in o['members'])
    others = np.array([i for i in range(len(ans)) if i not in memb], int)
    Pm = ans[others]*px if len(others) else np.zeros((0, 2))
    lys, lxs = np.nonzero(lines); LP = (np.stack([lys+wy0, lxs+wx0], 1)*px) if len(lys) else np.zeros((0, 2))
    LK = llab[lys, lxs]
    curves = {}
    if n >= 1 and np.isfinite(gang):
        umin, umax = (float(u.min()), float(u.max()))
        uu = np.arange(umin-EXT_MM, umax+EXT_MM+1e-9, 0.02)
        curves['line'] = (uu, np.zeros_like(uu))
        if n >= 4:
            cf = np.polyfit(u, v, 2); curves['parab'] = (uu, np.polyval(cf, uu))
    for name in ('line', 'parab'):
        if name not in curves:
            out.update({f'cont_pts_{name}': np.nan, f'cont_lines_{name}': np.nan, f'span_pts_{name}': np.nan,
                        f'span_lines_{name}': np.nan}); continue
        uu, vv = curves[name]
        CP = gc+np.outer(uu, ax)+np.outer(vv, nrm); tree = cKDTree(CP)
        def onTrack(Q):
            if len(Q) == 0: return np.zeros(0, bool), np.zeros(0)
            dq, iq = tree.query(Q); un = uu[iq]
            return (dq <= TRACK_TOL) & ((un < umin) | (un > umax)), un
        def span(us):
            lo, hi = umin, umax
            for x in np.sort(us[us > umax]):
                if x-hi <= GAP_MM: hi = x
                else: break
            for x in np.sort(us[us < umin])[::-1]:
                if lo-x <= GAP_MM: lo = x
                else: break
            return hi-lo
        okp, unp = onTrack(Pm); okl, unl = onTrack(LP)
        out[f'cont_pts_{name}'] = int(okp.sum()); out[f'cont_lines_{name}'] = int(len(np.unique(LK[okl])))
        out[f'span_pts_{name}'] = float(span(unp[okp])); out[f'span_lines_{name}'] = float(span(unl[okl]))
        if name == 'line': case['_trackpts'] = Pm[okp]/px
    case['_fig'] = dict(T=T, lines=lines, win=(wy0, wx0), objs=objs, gc=gc, ax=ax, nrm=nrm, curves=curves,
                        u=u) if case['figkey'] in FIGS else None
    return out, objs


# ---------------------------------------------------------------- figure
FONT = ImageFont.load_default(size=17)


def figure(d, case, row):
    F = case['_fig']; px = d['px']; S = 12.0; N = 1200; sc = N/S          # out px per mm
    cy, cx = case['rcy'], case['rcx']
    o = ((np.arange(N)+0.5)/sc-S/2)/px
    Y = cy+o[:, None]+0*o[None, :]; X = cx+o[None, :]+0*o[:, None]
    v = ndi.map_coordinates(d['a'].astype(np.float32), [Y, X], order=1, mode='nearest')
    lo, hi = np.percentile(v, (0.5, 99.95))
    g = np.clip((v-lo)/max(hi-lo, 1e-6)*255, 0, 255).astype(np.uint8)
    clean = np.stack([g]*3, -1); ov = clean.copy()
    wy0, wx0 = F['win']
    iy = np.round(Y).astype(int)-wy0; ix = np.round(X).astype(int)-wx0
    ok = (iy >= 0) & (iy < F['T'].shape[0]) & (ix >= 0) & (ix < F['T'].shape[1])
    iy, ix = np.clip(iy, 0, F['T'].shape[0]-1), np.clip(ix, 0, F['T'].shape[1]-1)
    def outl(m): return m & ~ndi.binary_erosion(m, border_value=1)
    lm = F['lines'][iy, ix] & ok
    ov[outl(lm)] = (0, 255, 255)
    col = dict(rod=(255, 30, 30), coarse=(255, 150, 0), fine=(255, 255, 0))
    for cls in ('fine', 'coarse', 'rod'):
        om = np.zeros(F['T'].shape, bool)
        for ob in F['objs']:
            if ob['cls'] == cls: om[ob['ys'], ob['xs']] = True
        mm = om[iy, ix] & ok
        ov[outl(mm)] = col[cls]
    im = Image.fromarray(ov); dr = ImageDraw.Draw(im)
    def toout(yx_mm):
        p = np.asarray(yx_mm)/px; return (p[..., 1]-cx)*px*sc+N/2-0.5, (p[..., 0]-cy)*px*sc+N/2-0.5
    for name, colr in (('line', (0, 255, 0)), ('parab', (255, 0, 255))):
        if name in F['curves']:
            uu, vv = F['curves'][name]; P = F['gc']+np.outer(uu, F['ax'])+np.outer(vv, F['nrm'])
            xs, ys = toout(P); dr.line(list(zip(xs.tolist(), ys.tolist())), fill=colr, width=1)
    # answered points (all, small white crosses) and object labels
    A = d['ans']
    xs, ys = toout(A*px)
    for x, y in zip(xs, ys):
        if -5 < x < N+5 and -5 < y < N+5:
            dr.line([x-4, y, x+4, y], fill=(255, 255, 255)); dr.line([x, y-4, x, y+4], fill=(255, 255, 255))
    for k, ob in enumerate(F['objs']):
        x, y = toout(np.array([ob['cy'], ob['cx']])*px)
        if -5 < x < N+5 and -5 < y < N+5:
            dr.text((x+8, y-8), str(k), fill=(255, 255, 255), font=ImageFont.load_default(size=13), stroke_width=1,
                    stroke_fill=(0, 0, 0))
    # scale bar 1 mm
    dr.line([20, N-20, 20+sc, N-20], fill=(255, 255, 255), width=3); dr.text((20, N-45), '1 mm', fill=(255, 255, 255), font=FONT)
    W_ = 2*N+10; can = Image.new('RGB', (W_, N+96), (0, 0, 0))
    can.paste(Image.fromarray(clean), (0, 96)); can.paste(im, (N+10, 96))
    dc = ImageDraw.Draw(can)
    f = lambda x, p=2: '-' if x is None or (isinstance(x, float) and not np.isfinite(x)) else (f'{x:.{p}f}' if isinstance(x, float) else str(x))
    t1 = (f"{row['kind']} {row['woman']} {row['view']} {row['round']} ({row['cy']:.0f},{row['cx']:.0f}) score={f(row['score'])} objects:{HH}-HH  "
          f"12 mm, raw p0.5-99.95; left clean, right: rods red, other W>=0.5 orange, W<0.5 yellow, line comps cyan, "
          f"track line green / parabola magenta, answered points white +")
    t2 = (f"n={row['n']} E1={f(row['E1'])}mm lin={f(row['linearity'])} Wmed={f(row['W_med_group'])} Wmax={f(row['W_max'])} "
          f"Lmax={f(row['L_max'])} n_rod={row['n_rod']} rodfrac={f(row['rod_frac'])} coarse={f(row['coarse_frac'])} "
          f"fine={f(row['fine_frac'])} sat={f(row['satellites'])} beads_max={f(row['beads_max'])}")
    t3 = (f"tram(i)={row['tram_obj']} tram(ii)={row['tram_line']} line_len6={f(row['line_len6'],1)}mm (R>={f(row['line_thr'],1)})  "
          f"cont pts/lines={f(row['cont_pts_line'])}/{f(row['cont_lines_line'])} span pts/lines={f(row['span_pts_line'],1)}/"
          f"{f(row['span_lines_line'],1)}mm  (parab: {f(row['cont_pts_parab'])}/{f(row['cont_lines_parab'])}, "
          f"{f(row['span_pts_parab'],1)}/{f(row['span_lines_parab'],1)})  objects numbered as in r2_rod_objects.csv")
    for k, t in enumerate((t1, t2, t3)): dc.text((6, 6+29*k), t, fill=(255, 255, 255), font=FONT)
    fn = f"{FIG}/r2_rod{SFX}_{row['kind']}_{row['woman']}_{row['view']}_{row['i']}.png"
    can.save(fn)
    return fn


# ---------------------------------------------------------------- jobs
def job(key):
    w, view, rnd, cases = key
    d = load(w, view, rnd)
    tl, _ = ndi.label(d['tmask'])
    rows, orows = [], []
    for c in cases:
        if c['kind'] == 'missed': c['rmask'] = tl == c['target']
        else: c['rmask'] = d['lab'] == c['answer']
        c['rcy'], c['rcx'] = ndi.center_of_mass(c['rmask'])
        c['figkey'] = (c['kind'], w, view, c['i'])
        m, objs = measure(d, c)
        row = dict(kind=c['kind'], woman=w, view=view, round=rnd, i=c['i'], cy=round(c['cy'], 1), cx=round(c['cx'], 1),
                   region_cy=round(c['rcy'], 1), region_cx=round(c['rcx'], 1), px=d['px'],
                   score=round(c['score'], 4) if c['score'] is not None else np.nan, **m)
        if c['_fig'] is not None: row['figure'] = os.path.basename(figure(d, c, row))
        else: row['figure'] = ''
        rows.append(row)
        for k, o in enumerate(objs):
            orows.append(dict(kind=c['kind'], woman=w, view=view, round=rnd, i=c['i'], obj=k, cy=round(o['cy'], 1),
                              cx=round(o['cx'], 1), n_points=o['npts'], peak_m=round(o['m'], 2),
                              area_mm2=round(o['area'], 4), L_mm=round(o['L'], 3), W_mm=round(o['W'], 3), W_corr_mm=round(o['W']-d['px'], 3),
                              W_med_mm=round(o['W_med'], 3), elong=round(o['elong'], 2),
                              angle_deg=round(o['ang'], 1) if np.isfinite(o['ang']) else np.nan,
                              dangle_track=round(o['dang'], 1) if np.isfinite(o['dang']) else np.nan,
                              dist_axis_mm=round(o['dax'], 3) if np.isfinite(o['dax']) else np.nan,
                              beads=o['beads'], meanT=round(o['meanT'], 2), cls=o['cls'], tram_partners=o['tram']))
        print(w, view, rnd, c['kind'], c['i'], 'n', m['n'], flush=True)
    return rows, orows


if __name__ == '__main__':
    os.makedirs(FIG, exist_ok=True)
    nproc = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    only = sys.argv[2:]
    cj = json.load(open(f'{RES}/r2_cases.json'))
    idx = list(csv.DictReader(open(f'{LAB}/reviews/S_fig/r2/cases/index.csv')))
    byfile = {f"{c['kind']}_{c['woman']}_{c['view']}_{c['i']}.png": c for c in cj}
    groups = {}
    for r in idx:
        c = dict(byfile[r['file']]); groups.setdefault((c['woman'], c['view'], 'recent'), []).append(c)
    assert sum(len(v) for v in groups.values()) == 53
    for w in sorted(x for x in os.listdir(f'{LAB}/data') if x.startswith('w')):
        for v in ('CC', 'MLO'):
            o = np.load(f'{LAB}/organiser_runs/{RUN}/outputs/{w}/{v}_prior.npz'); thr = float(o['region_threshold'])
            ks = [k for k in range(1, len(o['region_scores'])+1) if o['region_scores'][k-1] >= thr]
            if not ks: continue
            cents = ndi.center_of_mass(np.ones_like(o['region_labels']), o['region_labels'], ks)
            for i, (k, ce) in enumerate(zip(ks, cents), 1):
                groups.setdefault((w, v, 'prior'), []).append(dict(kind='prior', woman=w, view=v, cy=float(ce[0]),
                                                                   cx=float(ce[1]), target=None, answer=k,
                                                                   score=float(o['region_scores'][k-1]), i=i))
    keys = [(w, v, r, cs) for (w, v, r), cs in sorted(groups.items()) if not only or w in only]
    from multiprocessing import Pool
    with Pool(nproc, maxtasksperchild=2) as p: res = p.map(job, keys, chunksize=1)
    rows = [r for rr, _ in res for r in rr]; orows = [o for _, oo in res for o in oo]
    order = {'false': 0, 'missed': 1, 'found': 2, 'prior': 3}
    rows.sort(key=lambda r: (order[r['kind']], r['woman'], r['view'], r['i']))
    orows.sort(key=lambda r: (order[r['kind']], r['woman'], r['view'], r['i'], r['obj']))
    sfx = SFX+('' if not only else '_partial')
    for fn, rr in ((f'{RES}/r2_rod{sfx}.csv', rows), (f'{RES}/r2_rod_objects{sfx}.csv', orows)):
        keys_ = list(rr[0]); [keys_.append(k) for r in rr for k in r if k not in keys_]
        with open(fn, 'w', newline='') as f:
            wr = csv.DictWriter(f, fieldnames=keys_, restval=''); wr.writeheader()
            for r in rr: wr.writerow({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()})
    print(len(rows), 'regions', len(orows), 'objects')
