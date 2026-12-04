"""Round-3 test instruments: on-the-fly transformed versions of the dev frames (same interface as the r2 harness).

    make(setname, fid) -> (rgb, lwir, boxes, classes, info)   deterministic, seeded by the frame number
    SETS, FAMILIES      -> set names, set name -> family ('implants', 'cover', 'cam')
    frames(setname)     -> frame ids the set is defined on (all 217; the runner thins them with --every)

The r2 module work/r2/tests/testsets.py is imported BY PATH (read only): load, t_image, grey, thermal('therm_arclen'),
_rect/_clip (box enlargement used for the exclusion zones), session_of.

1. IMPLANTS (referee P, REVIEW_P_2 s2.3/D5, REVIEW_P_2_reply1 s2 D1). Adapted from reviews/P2_thermal_run.py
   (frame_params, dist_to_box, place_random, place_pattern, implant) and reviews/P2_implant_evidence.py (the q_V read
   out of model.detect(return_all=True)); changes: R from the layout's frame AT size, clutter s measured with the
   disc-minus-annulus statistic, placement away from layout sites, K = 4, visible-image variant.
   Sets  imp_th_<size>_<c>[_slot]   thermal: therm_arclen grey + K=4 discs radius R, Gaussian blur 2 px, amplitude c*s
         imp_vis_<size>_<c>[_slot]  visible: lightness step c*s_v on all three channels, edge blurred by 1 px
         imp_th_0                   therm_arclen grey, nothing added (c = 0 control; info carries the implant lists
                                    of all four thermal families so that c = 0 can be scored for each)
   size 'at': R = max((frame_at_size - 4)/2, 3); 'ap': max(0.4 R, 2).
   s (resp. s_v): 1.4826 MAD of  mean(disc radius r) - mean(annulus 1.3r..2r)  of the grey (resp. mean of the three
   visible channels), r = the implant's radius, at NS=3000 uniform random centres >= 2r from the border and >= 2r
   from every box (rng 510000 + n), measured on the unmodified image.
   Placement (one per frame, same for every c and both sizes; distances in units of the AT R):
     random (rng 500000 + n): uniform centres, >= 3R from every box rectangle, from every layout site in view
       (layout_tools.sites_in_view, if the frame is registered), from the border and from each other; 20000 draws.
     slot (rng 600000 + n): candidates at one median nearest-neighbour box spacing d0 from a box, in the 4 directions
       of the laying pattern (towards/away from its nearest neighbour box, and the two perpendiculars); kept if
       >= 3R from the border and from each other, >= 3R from every layout site in view, and >= min(3R, 0.7 d0)
       from every box rectangle (3R alone would forbid almost every slot when d0 is a few box sizes). Frames
       with < 2 boxes have no slot. Candidates shuffled; first 4 valid kept.
   Fewer than 4 valid places -> what exists; none -> skipped.
   info['implants'] = [(y, x, r)], plus s, R_at, n_implants.
2. PARTIAL COVER (referee P, reply1 s2): sets cover_<p>, p in 25, 50, 75, 100. VISIBLE image only.
   Per box (rng 800000 + n, one stream for all p, so that the strips of p=25 are the first strips of p=50 ...):
   a sequence of straight strips, width 2 or 3 px (uniform), orientation uniform in [0, pi), through a uniform random
   point of the box, confined to the box rectangle [y0..y1, x0..x1]; each strip filled by copying the pixels of the
   same strip shape shifted by a random offset (dy, dx) such that the shifted box enlarged as r2 'small' (half-size
   + 6 px) lies inside the image and overlaps no box's 'small' rectangle (texture from outside all boxes; up to
   2000 tries, a new offset per strip). Strips are laid until the covered share of the box pixels reaches p%;
   the last strip is cut (its pixels taken in order along the strip) so that the share is exact to one pixel. No
   feathering (blades are sharp). Strips of a box do not touch other boxes. Thermal untouched.
3. CAMERA RENDERING (referee S, REVIEW_S_2 s2 "the camera's display", s4 change 5): sets cam_<area>_<lin%>:
   t = r2 t_image(lwir) in [0,1]; warm bare-soil mask: white noise (rng 700000 + n) Gaussian low-passed (sigma 32
   px), thresholded at its (1 - area) quantile (the 20% mask lies inside the 40% one); t += delta * w with w the mask
   blurred by 2 px (thermal resolution; w = 1 inside), delta = q90(t) - median(t[mask]) (clamped at >= 0); render:
   histogram of t over [min, max] in 4096 bins, clipped at P = 4 x mean bin count, g_eq = cumulative of the clipped
   histogram at bin centres / total; D = lin * (t - min)/(max - min) + (1 - lin) * g_eq(t); img = 255 D;
   detail filter img += 0.5 (img - Gaussian(img, 3 px)); round, clip to 0..255, 3 equal channels.
   cam_0_100 = no blob, lin = 1 (linear map + detail filter, the control).
"""
import os, sys, importlib.util
import numpy as np
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))

def _load(path, name):
    if name in sys.modules: return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); sys.modules[name] = m; spec.loader.exec_module(m); return m

T = _load(os.path.join(ROOT, 'work', 'r2', 'tests', 'testsets.py'), 'r2_testsets')
LT = _load(os.path.join(ROOT, 'work', 'r2', 'layout', 'layout_tools.py'), 'r2_layout_tools')
H, W = 512, 640
K_IMP = 4
NS = 3000

C_TH = [4, 8, 16, 32, -8, -16]
C_VIS = [4, 8, 16]
SIZES = ['at', 'ap']
PLACES = ['', '_slot']
COVER_P = [25, 50, 75, 100]
CAM = [(20, 0), (20, 50), (40, 0), (40, 50), (0, 100)]

def _cs(c): return '%+d' % c

SETS = ['imp_th_0']
FAMILIES = {'imp_th_0': 'implants'}
for sz in SIZES:
    for pl in PLACES:
        for c in C_TH: SETS.append('imp_th_%s_%s%s' % (sz, _cs(c), pl))
        for c in C_VIS: SETS.append('imp_vis_%s_%s%s' % (sz, _cs(c), pl))
SETS += ['cover_%d' % p for p in COVER_P] + ['cam_%d_%d' % a for a in CAM]
for s in SETS:
    FAMILIES[s] = 'implants' if s.startswith('imp_') else ('cover' if s.startswith('cover_') else 'cam')


def parse_imp(setname):
    """'imp_th_at_+8_slot' -> dict(sensor='th', size='at', c=8, place='slot')"""
    p = setname.split('_')
    if setname == 'imp_th_0': return dict(sensor='th', size='at', c=0, place='random')
    return dict(sensor=p[1], size=p[2], c=int(p[3]), place='slot' if len(p) > 4 and p[4] == 'slot' else 'random')


def frames(setname):
    return T.all_fids()


# ----------------------------------------------------------------------------------------------- implants
def radii(fid):
    R = max((LT.frame_at_size(fid) - 4) / 2.0, 3.0)
    return dict(at=R, ap=max(0.4 * R, 2.0))


def dist_to_box(p, boxes):
    """distance of point p to box rectangles (0 inside) -- reviews/P2_thermal_run.py"""
    if len(boxes) == 0: return np.array([np.inf])
    dy = np.maximum(np.maximum(boxes[:, 0] - p[0], p[0] - boxes[:, 2]), 0)
    dx = np.maximum(np.maximum(boxes[:, 1] - p[1], p[1] - boxes[:, 3]), 0)
    return np.hypot(dy, dx)


def _sites(fid):
    if not LT.registered(fid): return np.zeros((0, 2))
    S = LT.sites_in_view(fid)
    return np.array([(d['y'], d['x']) for d in S], float).reshape(-1, 2)


def _ok(q, boxes, sites, P, R, dbox):
    y, x = q
    if not (3 * R <= y <= H - 1 - 3 * R and 3 * R <= x <= W - 1 - 3 * R): return False
    if len(boxes) and dist_to_box(q, boxes).min() < dbox: return False
    if len(sites) and np.hypot(sites[:, 0] - y, sites[:, 1] - x).min() < 3 * R: return False
    if P and np.hypot(*(np.array(P) - q).T).min() < 3 * R: return False
    return True


def place_random(fid, boxes, R):
    rng = np.random.default_rng(500000 + int(fid[1:])); sites = _sites(fid); P = []
    lo = 3 * R
    if lo >= (H - 1) / 2: return np.zeros((0, 2))
    for _ in range(20000):
        q = (rng.uniform(lo, H - 1 - lo), rng.uniform(lo, W - 1 - lo))
        if _ok(q, boxes, sites, P, R, 3 * R): P.append(q)
        if len(P) == K_IMP: break
    return np.array(P, float).reshape(-1, 2)


def place_slot(fid, boxes, R):
    """after reviews/P2_thermal_run.py place_pattern, with the 4 directions of the pattern"""
    if len(boxes) < 2: return np.zeros((0, 2)), np.nan
    ctr = np.c_[(boxes[:, 0] + boxes[:, 2]) / 2.0, (boxes[:, 1] + boxes[:, 3]) / 2.0]
    D = np.hypot(*(ctr[:, None] - ctr[None]).transpose(2, 0, 1)); np.fill_diagonal(D, np.inf)
    nn = D.argmin(1); d0 = float(np.median(D.min(1)))
    cand = []
    for j in range(len(ctr)):
        u = ctr[nn[j]] - ctr[j]; u = u / np.linalg.norm(u); pv = np.array([-u[1], u[0]])
        for v in (u, -u, pv, -pv): cand.append(ctr[j] + d0 * v)
    rng = np.random.default_rng(600000 + int(fid[1:])); order = rng.permutation(len(cand))
    sites = _sites(fid); P = []
    for i in order:
        q = tuple(cand[i])
        if _ok(q, boxes, sites, P, R, min(3 * R, 0.7 * d0)): P.append(q)
        if len(P) == K_IMP: break
    return np.array(P, float).reshape(-1, 2), d0


def _kernel_fft(r, shape):
    """FFT of the 'disc mean minus annulus mean' kernel, centred at the origin (circular)"""
    n = int(np.ceil(2 * r)) + 1
    yy, xx = np.mgrid[-n:n + 1, -n:n + 1]; d = np.hypot(yy, xx)
    disc = (d <= r).astype(float); ann = ((d > 1.3 * r) & (d <= 2 * r)).astype(float)
    k = disc / disc.sum() - ann / max(ann.sum(), 1)
    K = np.zeros(shape); K[yy % shape[0], xx % shape[1]] = k
    return np.fft.rfft2(K)


def disc_contrast(img, r):
    """field of mean(disc r) - mean(annulus 1.3r..2r); edges reflected by padding"""
    pad = int(np.ceil(2 * r)) + 2
    g = np.pad(img.astype(float), pad, mode='reflect')
    out = np.fft.irfft2(np.fft.rfft2(g) * _kernel_fft(r, g.shape), s=g.shape)
    return out[pad:pad + img.shape[0], pad:pad + img.shape[1]]


def clutter_sd(img, r, boxes, fid, salt):
    """1.4826 MAD of the disc-minus-annulus statistic at NS random centres >= 2r from border and boxes"""
    rng = np.random.default_rng(510000 + 1000 * salt + int(fid[1:]))
    f = disc_contrast(img, r); v = []
    m = 2 * r
    for _ in range(50 * NS):
        y, x = rng.uniform(m, H - 1 - m), rng.uniform(m, W - 1 - m)
        if len(boxes) and dist_to_box((y, x), boxes).min() < 2 * r: continue
        v.append(f[int(round(y)), int(round(x))])
        if len(v) == NS: break
    v = np.array(v)
    return float(1.4826 * np.median(np.abs(v - np.median(v)))), len(v)


def disc_mask(P, r, blur):
    yy, xx = np.mgrid[0:H, 0:W]; D = np.zeros((H, W))
    for y, x in P: D[(yy - y) ** 2 + (xx - x) ** 2 <= r * r] = 1.0
    return ndi.gaussian_filter(D, blur)


_PLACE = {}
def placements(fid, boxes):
    if fid not in _PLACE:
        R = radii(fid)['at']
        ps, d0 = place_slot(fid, boxes, R)
        _PLACE.clear(); _PLACE[fid] = dict(random=place_random(fid, boxes, R), slot=ps, d0=d0)
    return _PLACE[fid]


def _implants(setname, fid, rgb, lw, boxes, info):
    q = parse_imp(setname); Rs = radii(fid); r = Rs[q['size']]
    pl = placements(fid, boxes)
    g = T.thermal('therm_arclen', lw, fid)[0]
    info.update(R_at=Rs['at'], d0=pl['d0'], c=q['c'], size=q['size'], place=q['place'], sensor=q['sensor'])
    if setname == 'imp_th_0':
        info['implants_all'] = {'%s_%s' % (sz, p): [(float(y), float(x), float(Rs[sz])) for y, x in pl[p]]
                                for sz in SIZES for p in ('random', 'slot')}
        P = pl['random']; info['implants'] = [(float(y), float(x), float(r)) for y, x in P]; info['n_implants'] = len(P)
        return rgb, g
    P = pl[q['place']]
    if len(P) == 0:
        info['skipped'] = 'no valid place for an implant (%s)' % q['place']; return None, None
    info['implants'] = [(float(y), float(x), float(r)) for y, x in P]; info['n_implants'] = len(P)
    if q['sensor'] == 'th':
        g0 = g[..., 0].astype(float)
        s, ns = clutter_sd(g0, r, boxes, fid, 1 if q['size'] == 'at' else 2)
        A = q['c'] * s; info.update(s=s, n_s=ns, amp=A)
        out = np.clip(g0 + A * disc_mask(P, r, 2.0), 0, 255)
        return rgb, np.repeat(np.round(out).astype(np.uint8)[..., None], 3, 2)
    v = rgb.astype(float).mean(2)
    s, ns = clutter_sd(v, r, boxes, fid, 3 if q['size'] == 'at' else 4)
    A = q['c'] * s; info.update(s=s, n_s=ns, amp=A)
    out = np.clip(rgb.astype(float) + A * disc_mask(P, r, 1.0)[..., None], 0, 255)
    return np.round(out).astype(np.uint8), lw


# ----------------------------------------------------------------------------------------------- partial cover
def _strip_plan(fid, rgb, boxes):
    """per box: list of (pixel arrays ys, xs in box order along the strip, dy, dx) until the box is fully covered"""
    rng = np.random.default_rng(800000 + int(fid[1:]))
    small = [T._clip(T._rect(b, 'small')) for b in boxes]
    plans = []
    for j, b in enumerate(boxes):
        y0, x0, y1, x1 = [int(v) for v in b]
        y0, x0 = max(y0, 0), max(x0, 0); y1, x1 = min(y1, H - 1), min(x1, W - 1)
        yy, xx = np.mgrid[y0:y1 + 1, x0:x1 + 1]; yy = yy.ravel(); xx = xx.ravel()
        cov = np.zeros(len(yy), bool); seq = []
        sm = small[j]; eh, ew = sm[2] - sm[0], sm[3] - sm[1]
        for it in range(5000):
            if cov.all(): break
            th = rng.uniform(0, np.pi); w = rng.integers(2, 4)
            cy, cx = rng.uniform(y0, y1 + 1) - 0.5, rng.uniform(x0, x1 + 1) - 0.5
            n = np.array([-np.sin(th), np.cos(th)])          # strip normal; axis = (cos, sin)
            dist = (yy - cy) * n[0] + (xx - cx) * n[1]
            along = (yy - cy) * np.cos(th) + (xx - cx) * np.sin(th)
            m = (np.abs(dist) <= w / 2.0) & ~cov
            if not m.any(): continue
            src = None
            for _ in range(2000):
                oy = rng.integers(0, H - eh); ox = rng.integers(0, W - ew)
                r = np.array([oy, ox, oy + eh, ox + ew])
                if not any(T._overlap(r, s) for s in small): src = (oy - sm[0], ox - sm[1]); break
            if src is None: return None
            idx = np.where(m)[0]; idx = idx[np.argsort(along[idx], kind='stable')]
            seq.append((idx, src)); cov[idx] = True
        if not cov.all():      # leftovers (rare): one last fill with the last offset
            idx = np.where(~cov)[0]; seq.append((idx, seq[-1][1] if seq else (0, 0))); cov[idx] = True
        plans.append((yy, xx, seq))
    return plans


def _cover(setname, fid, rgb, boxes, info):
    p = int(setname.split('_')[1]) / 100.0
    plans = _strip_plan(fid, rgb, boxes)
    if plans is None:
        info['skipped'] = 'no texture source outside the boxes'; return None
    out = rgb.copy(); shares = []; nstrips = []
    for yy, xx, seq in plans:
        need = int(round(p * len(yy))); done = 0; ns = 0
        for idx, (dy, dx) in seq:
            if done >= need: break
            idx = idx[:need - done]
            out[yy[idx], xx[idx]] = rgb[yy[idx] + dy, xx[idx] + dx]; done += len(idx); ns += 1
        shares.append(done / len(yy)); nstrips.append(ns)
    info.update(p=p, share_min=float(min(shares)) if shares else np.nan, share_max=float(max(shares)) if shares else np.nan,
                strips_median=float(np.median(nstrips)) if nstrips else 0)
    return out


# ----------------------------------------------------------------------------------------------- camera rendering
def soil_mask(fid, area):
    rng = np.random.default_rng(700000 + int(fid[1:]))
    low = ndi.gaussian_filter(rng.standard_normal((H, W)), 32, mode='wrap')
    return low > np.quantile(low, 1 - area / 100.0)


def render(t, lin, nb=4096, plateau=4.0, detail=0.5, blur=3.0):
    lo, hi = float(t.min()), float(t.max()); u = (t - lo) / max(hi - lo, 1e-12)
    b = np.minimum((u * nb).astype(int), nb - 1)
    h = np.bincount(b.ravel(), minlength=nb).astype(float)
    hc = np.minimum(h, plateau * h.mean())
    cdf = (np.cumsum(hc) - 0.5 * hc) / hc.sum()
    D = lin * u + (1 - lin) * cdf[b]
    img = 255.0 * D
    img = img + detail * (img - ndi.gaussian_filter(img, blur))
    g = np.clip(np.round(img), 0, 255).astype(np.uint8)
    return np.repeat(g[..., None], 3, 2)


def _cam(setname, fid, lw, info):
    _, area, lin = setname.split('_'); area = int(area); lin = int(lin) / 100.0
    t = T.t_image(lw, fid).astype(np.float64)
    delta = 0.0
    if area > 0:
        m = soil_mask(fid, area)
        delta = float(np.quantile(t, 0.90) - np.median(t[m]))
        info['delta_raw'] = delta; delta = max(delta, 0.0)
        t = t + delta * np.clip(ndi.gaussian_filter(m.astype(float), 2.0), 0, 1)
    info.update(area=area, lin=lin, delta=delta)
    return render(t, lin)


# ----------------------------------------------------------------------------------------------- entry point
def make(setname, fid):
    rgb, lw, boxes, classes, meta = T.load(fid)
    info = dict(set=setname, fid=fid, session=T.session_of(fid), meta=meta)
    if setname.startswith('imp_'):
        a, b = _implants(setname, fid, rgb, lw, boxes, info)
        if a is None: return None, None, None, None, info
        return a, b, boxes, classes, info
    if setname.startswith('cover_'):
        a = _cover(setname, fid, rgb, boxes, info)
        if a is None: return None, None, None, None, info
        return a, lw, boxes, classes, info
    if setname.startswith('cam_'):
        return rgb, _cam(setname, fid, lw, info), boxes, classes, info
    raise KeyError(setname)
