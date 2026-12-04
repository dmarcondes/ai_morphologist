"""thermal2: commitments C3 (thermal statistic) and C4 (registration) of round 2, built as separate parts.

Every fields_* function returns {'V': V, <thermal fields>} where V is the visible statistic of
operators/round1/model.py:statistics, unchanged (the model file is loaded by path with importlib; the operator
directory is never put on sys.path).

Parts (each switchable, see _fields):
 (a) scalar = 'pal': palette position t. Display model: colour_c = a_c * ref_c(t) + b_c (per-channel gain and black
     level, then clipping to 0..255), ONE reference curve ref (the noon session curve of
     work/r2/tests/palette_curves.npz, the least clipped of the three; see work/r2/stats/th2_palette_check.py for the
     check that the three session curves agree after a per-channel affine map). In each frame the 6 numbers (a, b)
     are fitted from that frame's colours only (ICP: project, refit per channel, trimmed least squares), then t is the
     normalised arc length of the nearest point of ref. Grey frame (thermal_scalar's own test): t = grey level / 255.
     scalar = 'lab': model.thermal_scalar (R + G + B clip((G-160)/60, 0, 1)).
 (b) one-sided: 'Th' = tail_logp((disc - surround)+) + ring term, 'Tc' = tail_logp((surround - disc)+) + ring term
     (group of alternatives ["Th","Tc"]). Two-sided (as the delivered operator): 'Th' = tail_logp(|disc - surround|) + ring.
 (c) extent: 'Th2','Tc2' = the same one-sided contrasts for the disc of radius 2r against the ring 2.6r..4r (the
     delivered geometry disc r / annulus 1.3r..2r scaled by 2: the cold halo reaches 2r, referee S profiles,
     REVIEW_S_1 2.2), plus the same ring term at r (the rim of the visible body).
 (d) registration (C4): two-pass estimate, method of the referee's reviews/S1_D_run.py (best_shift and translate are
     re-implemented from it): pass 1 = visible-only fit of the pipeline (m3.fit_cand on {'V'} alone, no prior); the
     places = its objects with posterior >= 1/2 (log-odds >= 0, the Bayes threshold of the operator); at least 3
     needed (the referee's minimum). E(t) = sum over places of max over the place's band radii of the thermal group
     field (max over the group's members) at place + t, |t| <= 10 px (the commitment's bound; observed displacement
     up to 8 px). Gate ("stands out"): G = E(t*) - E(0) is compared with the same quantity for NNULL = 100 sets of
     random places (same number and bands, uniform in the frame); shift kept if G exceeds the 95% quantile of the
     null (a 5% test, convention), else t = 0. Thermal fields are returned translated: out(x) = T(x + t).
Constants and their origins: annulus (1.3, 2.0), sigma_t, ring_hw_t, q_tail from model.PARAMS; extent factor 2
(halo out to 2r, referee profiles); max shift 10 px (commitment; measured displacement <= 8 px); gate 5% with 100
null sets (convention); palette ICP: 10 iterations, 20% trimming, sample 40 bins x <= 150 colours (the referee's
flat-pixel sampling in m_palette_fit.py), fixed gain for a channel whose reference range over the frame's locus is
under 2 grey levels per sample spread (see _fit_affine).

Shift log: if the environment variable TH2_SHIFT_LOG is set, one line per frame is appended:
  key dy dx gain null95 nplaces   (key = content hash of the visible image, mapped to frame ids afterwards).
"""
import os, sys, hashlib, importlib.util
import numpy as np
from scipy import ndimage as ndi

_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
def _load(path, name):
    if name in sys.modules: return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m; spec.loader.exec_module(m); return m
FM = _load(os.path.join(_ROOT, 'operators', 'round1', 'model.py'), 'th2_final_model')
_M3 = None
def _m3():
    global _M3
    if _M3 is None: _M3 = _load(os.path.join(_ROOT, 'work', 'r2', 'pipe', 'm3.py'), 'th2_m3')
    return _M3

_PAL = np.load(os.path.join(_ROOT, 'work', 'r2', 'tests', 'palette_curves.npz'))
REF = _PAL['noon'].astype(np.float32)          # reference palette curve (black ... white)

# ======================================================================= (a) palette position
def project(P, C):
    """nearest point of polyline C to each row of P -> (normalised arc length, distance). (referee's m_palette_fit.py)"""
    P = np.asarray(P, np.float32).reshape(-1, 3); C = np.asarray(C, np.float32)
    seg = C[1:] - C[:-1]; L = np.linalg.norm(seg, axis=1); cum = np.concatenate([[0], np.cumsum(L)])
    best = np.full(len(P), np.inf, np.float32); tb = np.zeros(len(P), np.float32)
    for i in range(len(seg)):
        if L[i] < 1e-9: continue
        a = np.clip(((P - C[i]) @ seg[i]) / L[i] ** 2, 0, 1)
        d = np.sum((P - (C[i] + a[:, None] * seg[i])) ** 2, axis=1)
        m = d < best; best[m] = d[m]; tb[m] = cum[i] + a[m] * L[i]
    return tb / cum[-1], np.sqrt(best)

def curve_at(C, t):
    seg = np.linalg.norm(np.diff(C, axis=0), axis=1); cum = np.concatenate([[0], np.cumsum(seg)]) / seg.sum()
    return np.array([np.interp(t, cum, C[:, k]) for k in range(3)]).T

def is_grey(lw):
    lw = lw.astype(np.float32); R, G, B = lw[..., 0], lw[..., 1], lw[..., 2]
    return bool(np.mean(np.abs(R - B)) < 4 and np.mean(np.abs(R - G)) < 4)   # the test of model.thermal_scalar

def _sample(U, n, s, nb=40, per=150, seed=0):
    """stratified sample of the frame's unique colours: 40 bins of the lab scalar, <= 150 colours per bin, most
    frequent first (the referee's flat-pixel sampling, m_palette_fit.py, applied to colours)"""
    e = np.linspace(s.min(), s.max() + 1e-3, nb + 1); bi = np.clip(np.digitize(s, e) - 1, 0, nb - 1); idx = []
    for b in range(nb):
        m = np.nonzero(bi == b)[0]
        if len(m): idx.append(m[np.argsort(-n[m])][:per])
    return np.concatenate(idx)

def _fit_affine(X, C, iters=10, trim=0.2, a0=None, b0=None, w=None):
    """X (m,3) colours; fit X_c ~ a_c ref_c(t) + b_c with t the projection of (X - b)/a on C. ICP with trimmed LS;
    pixels at 0 or 255 in a channel are censored for that channel. A channel whose reference values over the matched
    points span less than 2 levels (per-sample spread; then its gain is not identified) keeps a_c = 1 and fits b_c.
    returns a, b, t, residual distance (display units)"""
    X = np.asarray(X, np.float32); a = np.ones(3, np.float32) if a0 is None else np.array(a0, np.float32)
    b = np.zeros(3, np.float32) if b0 is None else np.array(b0, np.float32); w = np.ones(len(X)) if w is None else w
    for it in range(iters):
        t, _ = project((X - b) / a, C); Q = curve_at(C, t).astype(np.float32)
        res = np.linalg.norm(X - (a * Q + b), axis=1); keep = res <= np.quantile(res, 1 - trim)
        for c in range(3):
            m = keep & (X[:, c] > 0) & (X[:, c] < 255)
            if m.sum() < 10: continue
            q = Q[m, c]; x = X[m, c]; ww = w[m]; qm = np.average(q, weights=ww); xm = np.average(x, weights=ww)
            vq = np.average((q - qm) ** 2, weights=ww)
            if np.sqrt(vq) < 2.0: a[c] = 1.0; b[c] = xm - qm; continue
            a[c] = max(np.average((q - qm) * (x - xm), weights=ww) / vq, 0.05); b[c] = xm - a[c] * qm
    t, _ = project((X - b) / a, C); Q = curve_at(C, t)
    return a, b, t, np.linalg.norm(X - np.clip(a * Q + b, 0, 255), axis=1)

def palette_position(lw, C=REF, return_info=False):
    """t image in [0,1]: per-frame affine fit of the display onto the reference curve, then arc length."""
    if is_grey(lw):
        t = lw.astype(np.float32).mean(2) / 255.0
        return (t, dict(grey=True)) if return_info else t
    X = lw.reshape(-1, 3).astype(np.int32); key = (X[:, 0] << 16) | (X[:, 1] << 8) | X[:, 2]
    uk, inv, cnt = np.unique(key, return_inverse=True, return_counts=True)
    U = np.column_stack([uk >> 16, (uk >> 8) & 255, uk & 255]).astype(np.float32)
    s = FM.thermal_scalar(U[None]).ravel(); idx = _sample(U, cnt, s)
    a, b, _, res = _fit_affine(U[idx], C)
    tU, dU = project((U - b) / a, C)
    t = tU[inv.ravel()].reshape(lw.shape[:2]).astype(np.float32)
    if not return_info: return t
    dpix = np.linalg.norm(U - np.clip(a * curve_at(C, tU) + b, 0, 255), axis=1)[inv.ravel()]
    return t, dict(grey=False, a=a, b=b, res_sample=np.percentile(res, [50, 90]), res_pix=np.percentile(dpix, [50, 90, 99]))

# ======================================================================= thermal fields
def _contrast_maps(cv, FT, r, f, a0, a1):
    """disc of radius f r minus annulus (a0 f r, a1 f r] (mean values)"""
    R = f * r
    d = cv.corr(FT, ('d', R), lambda y, x, rr: rr <= R, True)
    s = cv.corr(FT, ('a', R, a0, a1), lambda y, x, rr: (rr > a0 * R) & (rr <= a1 * R), True)
    return d - s

def thermal_fields(lwir, P, scalar='lab', onesided=True, extent=False):
    radii = P['radii']; H, W = lwir.shape[:2]; q0, q1 = P['q_tail']; a0, a1 = P['annulus']
    fmax = 2.0 if extent else 1.0
    cv = FM.Conv((H, W), max(int(2.5 * radii.max()) + 4, int(np.ceil(a1 * fmax * radii.max())) + 4))   # model's pad if enough (kernel cache shared)
    T = FM.thermal_scalar(lwir) if scalar == 'lab' else palette_position(lwir)
    T = np.asarray(T, np.float32); FT = cv.fft(T)
    t1, t2 = FM.orientation_field([T], P['sigma_t'], P['w_cap']); FA = (cv.fft(t1), cv.fft(t2)); hw0, hw1 = P['ring_hw_t']
    out = {k: [] for k in (['Th', 'Tc'] if onesided else ['Th']) + (['Th2', 'Tc2'] if extent else [])}
    for r in radii:
        ring = FM.tail_logp(FM.ring_alignment(cv, FA[0], FA[1], r, max(hw0, hw1 * r)), q0, q1)
        k1 = _contrast_maps(cv, FT, r, 1.0, a0, a1)
        if onesided:
            out['Th'].append(FM.tail_logp(np.maximum(k1, 0), q0, q1) + ring)
            out['Tc'].append(FM.tail_logp(np.maximum(-k1, 0), q0, q1) + ring)
        else:
            out['Th'].append(FM.tail_logp(np.abs(k1), q0, q1) + ring)
        if extent:
            k2 = _contrast_maps(cv, FT, r, 2.0, a0, a1)
            out['Th2'].append(FM.tail_logp(np.maximum(k2, 0), q0, q1) + ring)
            out['Tc2'].append(FM.tail_logp(np.maximum(-k2, 0), q0, q1) + ring)
    return {k: np.stack(v).astype(np.float32) for k, v in out.items()}

# ======================================================================= (d) registration
SMAX = 10; NNULL = 100; GATE_Q = 0.95

def translate(F, t, ms=SMAX):
    """out(x) = F(x + t), edge padding (the lab's register mechanics, as in reviews/S1_D_run.py)"""
    if tuple(t) == (0, 0): return F
    H, W = F.shape[1:]; src = np.pad(F, ((0, 0), (ms, ms), (ms, ms)), mode='edge')
    return src[:, ms + t[0]:ms + t[0] + H, ms + t[1]:ms + t[1] + W].copy()

def _E(Mb, pts, bands, smax=SMAX):
    """E[a,b] = sum_k Mb[band_k](y_k + S[a], x_k + S[b]); outside the frame contributes 0 (referee's best_shift)"""
    E = np.zeros((2 * smax + 1, 2 * smax + 1))
    for (cy, cx), b in zip(pts, bands):
        E += Mb[b][cy:cy + 2 * smax + 1, cx:cx + 2 * smax + 1]
    return E

def register(V, TF, P, rgb_key=None):
    """two-pass shift. V: visible field; TF: {name: thermal field}. returns translated TF, info"""
    m3 = _m3(); bands = P['bands']
    O = m3.build_objects({'V': V}, P)
    Pv = dict(P); Pv['groups'] = [['V']]
    res = m3.fit_cand(O, Pv, None, (False,), 1, True)
    sel = res['L'] >= 0; pts = np.column_stack([np.round(res['y'][sel]), np.round(res['x'][sel])]).astype(int); bb = res['band'][sel].astype(int)
    info = dict(n=int(sel.sum()), t=(0, 0), gain=0.0, null95=np.nan)
    if sel.sum() < 3: return TF, info
    G = np.max(np.stack(list(TF.values())), 0)                     # group = alternatives: the largest member
    Mb = [np.pad(G[a:b].max(0), SMAX, mode='constant', constant_values=0) for a, b in bands]
    E = _E(Mb, pts, bb); S = np.arange(-SMAX, SMAX + 1); dy, dx = np.meshgrid(S, S, indexing='ij'); d = np.hypot(dy, dx)
    E = np.where(d <= SMAX, E, -np.inf)
    o = np.lexsort((d.ravel(), -E.ravel()))[0]; ia, ib = np.unravel_index(o, E.shape)
    gain = float(E[ia, ib] - E[SMAX, SMAX]); t = (int(S[ia]), int(S[ib]))
    H, W = V.shape[1:]; seed = int(hashlib.md5(np.ascontiguousarray(V[0, ::16, ::16]).tobytes()).hexdigest()[:8], 16)
    rng = np.random.default_rng(seed); null = np.zeros(NNULL)
    for k in range(NNULL):
        rp = np.column_stack([rng.integers(0, H, len(pts)), rng.integers(0, W, len(pts))])
        En = np.where(d <= SMAX, _E(Mb, rp, bb), -np.inf); null[k] = En.max() - En[SMAX, SMAX]
    q = float(np.quantile(null, GATE_Q)); info.update(gain=gain, null95=q, t_raw=t)
    if gain > q and t != (0, 0):
        info['t'] = t; TF = {k: translate(v, t) for k, v in TF.items()}
    return TF, info

# ======================================================================= fields
def _key(rgb):
    return hashlib.md5(np.ascontiguousarray(rgb[::7, ::7]).tobytes()).hexdigest()[:12]

def _fields(rgb, lwir, P, scalar='lab', onesided=True, extent=False, reg=False):
    V, _ = FM.statistics(rgb, lwir, P)
    TF = thermal_fields(lwir, P, scalar, onesided, extent)
    if reg:
        TF, info = register(V, TF, P)
        lg = os.environ.get('TH2_SHIFT_LOG')
        if lg:
            with open(lg, 'a') as f:
                f.write('%s %d %d %.3f %.3f %d %d %d\n' % (_key(rgb), info['t'][0], info['t'][1], info['gain'], info['null95'], info['n'],
                                                         *(info.get('t_raw', (0, 0)))))
    out = {'V': V}; out.update(TF); return out

def fields_V1(rgb, lwir, P): return _fields(rgb, lwir, P, 'lab', True, False, False)    # (b)
def fields_V2(rgb, lwir, P): return _fields(rgb, lwir, P, 'pal', False, False, False)   # (a)
def fields_V3(rgb, lwir, P): return _fields(rgb, lwir, P, 'pal', True, False, False)    # (a)+(b)
def fields_V4(rgb, lwir, P): return _fields(rgb, lwir, P, 'lab', True, True, False)     # (b)+(c)
def fields_V5(rgb, lwir, P): return _fields(rgb, lwir, P, 'lab', True, False, True)     # (b)+(d)
def fields_V6(rgb, lwir, P): return _fields(rgb, lwir, P, 'lab', True, True, True)      # (b)+(c)+(d)
def fields_V7(rgb, lwir, P): return _fields(rgb, lwir, P, 'pal', True, True, True)      # (a)+(b)+(c)+(d)

GROUPS = dict(V1=[['V'], ['Th', 'Tc']], V2=[['V'], ['Th']], V3=[['V'], ['Th', 'Tc']], V4=[['V'], ['Th', 'Tc', 'Th2', 'Tc2']],
              V5=[['V'], ['Th', 'Tc']], V6=[['V'], ['Th', 'Tc', 'Th2', 'Tc2']], V7=[['V'], ['Th', 'Tc', 'Th2', 'Tc2']])
