"""thermal3: commitment R7 (the thermal sensor), three steps, each a candidate-table function for work/r3/lab.py build.

  cand_reg : (a) UNGATED two-pass registration of the delivered statistic Th.
  cand_wc  : (b) two exclusive thermal states 'Tw' (warm) and 'Tc' (cold, also at the body's extent), on the lab scalar
             tau, registered with the shift of (a).
  cand_pal : (c) as cand_wc with tau replaced by the per-frame palette position t (round 2, thermal2.py part (a)).

Definitions (constants and their origins):
 * Registration (a). Pass 1: candidate table of the visible field 'V' alone (M.peak_table({'V': V})), inferred by
   M.infer with sensors [[["V"]]], object_level 'max', spacing_mode 'none', prior_a ((9.06, 107.24),), prior_q
   ((8.95, 1.02),), q_mono (False,): the round-2 visible priors of model.PARAMS (visible state). Answered objects:
   posterior log-odds >= 0 (the operator's Bayes threshold). Fewer than 3 answered objects (the referee's minimum in
   reviews/S1_D_run.py): t = 0. Otherwise t = argmax over the integer grid |t| <= 10 px (the commitment's bound;
   measured displacement <= 8 px) of E(t) = sum over the answered objects of max over the radii of the object's band
   of the delivered Th field at (object + t); outside the frame counts 0; ties -> smallest |t| (thermal2.register).
   NO gate: the shift is always applied, out(x) = F(x + t) (edge padding), to every thermal field, before peak_table.
   For (b) and (c) the shift is the same t, estimated on the delivered Th, so the three steps differ by one thing each.
 * Two states (b). k1(x, r) = mean of the scalar on the disc r minus mean on the annulus (1.3r, 2r] (model.PARAMS
   annulus); k2(x, r) = the same with the disc 2r against the ring (2.6r, 4r] (extent factor 2: the cold halo reaches
   2r in the referee's profiles, REVIEW_S_1 2.2; as round 2 part (c)). ring(x, r) = tail_logp of the ring alignment
   of the thermal gradient (exactly the delivered ring term). l = M.tail_logp(., *q_tail) per radius.
      Tw = l((k1)+) + ring
      Tc = l(max(l((-k1)+), l((-k2)+))) + ring     (the larger of the two one-sided cold contrasts, re-expressed by
                                                     l per radius so that the max of two readings is commensurable)
 * Palette position (c): thermal2.palette_position (per-frame affine fit of the display onto the noon reference
   curve of work/r2/tests/palette_curves.npz, ICP 10 iterations, 20% trimming, 40 bins x <= 150 colours; grey
   frames t = grey / 255), copied below; contrast and ring terms both on t.
Shift log: if TH3_SHIFT_LOG is set, one line per frame: key dy dx n_answered E(t)-E(0) seconds_registration
(key = md5 of rgb[::7, ::7]; mapped to frame ids by the evaluation script)."""
import os, sys, time, hashlib
import numpy as np
_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(_HERE)); import lab
M = lab.model()
SMAX = 10; MIN_ANS = 3
PV = dict(sensors=[[["V"]]], object_level='max', spacing_mode='none', prior_a=((9.06, 107.24),), prior_q=((8.95, 1.02),), q_mono=(False,))

# ======================================================================= (a) registration
def translate(F, t, ms=SMAX):
    """out(x) = F(x + t), edge padding (thermal2.translate, after reviews/S1_D_run.py)"""
    if tuple(t) == (0, 0): return F
    H, W = F.shape[1:]; src = np.pad(F, ((0, 0), (ms, ms), (ms, ms)), mode='edge')
    return src[:, ms + t[0]:ms + t[0] + H, ms + t[1]:ms + t[1] + W].copy()

def visible_objects(V, P):
    """pass 1: objects answered by the visible image alone -> (points (n, 2) int, bands (n,))"""
    Pv = dict(P); Pv.update(PV)
    Tv = M.peak_table({'V': V}, Pv)
    out, info = M.infer(Tv, ['V'], V.shape[1:], Pv, True)
    sel = out[:, 2] >= 0; band = info['T'][info['decider'], 4].astype(int)
    return np.round(out[sel, :2]).astype(int), band[sel]

def best_shift(F, pts, bands, P, smax=SMAX):
    """argmax_t sum_k max_{r in band_k} F(r, pts_k + t), |t| <= smax; ties: smallest |t|. returns t, gain E(t) - E(0)"""
    H, W = F.shape[1:]
    Mb = [np.pad(F[a:b].max(0), smax, mode='constant', constant_values=0) for a, b in P['bands']]
    E = np.zeros((2 * smax + 1, 2 * smax + 1))
    for (cy, cx), b in zip(pts, bands):
        cy = min(max(cy, 0), H - 1); cx = min(max(cx, 0), W - 1); E += Mb[b][cy:cy + 2 * smax + 1, cx:cx + 2 * smax + 1]
    S = np.arange(-smax, smax + 1); dy, dx = np.meshgrid(S, S, indexing='ij'); d = np.hypot(dy, dx); E = np.where(d <= smax, E, -np.inf)
    o = np.lexsort((d.ravel(), -E.ravel()))[0]; ia, ib = np.unravel_index(o, E.shape)
    return (int(S[ia]), int(S[ib])), float(E[ia, ib] - E[smax, smax])

def register(f, P, rgb):
    """shift t of the frame (from the delivered Th) and log it"""
    t0 = time.time(); pts, bb = visible_objects(f['V'], P)
    if len(pts) < MIN_ANS: t, g = (0, 0), 0.0
    else: t, g = best_shift(f['Th'], pts, bb, P)
    sec = time.time() - t0; lg = os.environ.get('TH3_SHIFT_LOG')
    if lg:
        with open(lg, 'a') as fh: fh.write('%s %d %d %d %.3f %.2f\n' % (hashlib.md5(np.ascontiguousarray(rgb[::7, ::7]).tobytes()).hexdigest()[:12], t[0], t[1], len(pts), g, sec))
    return t

# ======================================================================= (c) palette position (copied from work/r2/stats/thermal2.py)
_PAL = np.load(os.path.join(lab.ROOT, 'work', 'r2', 'tests', 'palette_curves.npz')); REF = _PAL['noon'].astype(np.float32)
def project(Pt, C):
    Pt = np.asarray(Pt, np.float32).reshape(-1, 3); C = np.asarray(C, np.float32)
    seg = C[1:] - C[:-1]; L = np.linalg.norm(seg, axis=1); cum = np.concatenate([[0], np.cumsum(L)])
    best = np.full(len(Pt), np.inf, np.float32); tb = np.zeros(len(Pt), np.float32)
    for i in range(len(seg)):
        if L[i] < 1e-9: continue
        a = np.clip(((Pt - C[i]) @ seg[i]) / L[i] ** 2, 0, 1); d = np.sum((Pt - (C[i] + a[:, None] * seg[i])) ** 2, axis=1)
        m = d < best; best[m] = d[m]; tb[m] = cum[i] + a[m] * L[i]
    return tb / cum[-1], np.sqrt(best)
def curve_at(C, t):
    seg = np.linalg.norm(np.diff(C, axis=0), axis=1); cum = np.concatenate([[0], np.cumsum(seg)]) / seg.sum()
    return np.array([np.interp(t, cum, C[:, k]) for k in range(3)]).T
def is_grey(lw):
    lw = lw.astype(np.float32); R, G, B = lw[..., 0], lw[..., 1], lw[..., 2]
    return bool(np.mean(np.abs(R - B)) < 4 and np.mean(np.abs(R - G)) < 4)
def _sample(U, n, s, nb=40, per=150):
    e = np.linspace(s.min(), s.max() + 1e-3, nb + 1); bi = np.clip(np.digitize(s, e) - 1, 0, nb - 1); idx = []
    for b in range(nb):
        m = np.nonzero(bi == b)[0]
        if len(m): idx.append(m[np.argsort(-n[m])][:per])
    return np.concatenate(idx)
def _fit_affine(X, C, iters=10, trim=0.2):
    X = np.asarray(X, np.float32); a = np.ones(3, np.float32); b = np.zeros(3, np.float32); w = np.ones(len(X))
    for it in range(iters):
        t, _ = project((X - b) / a, C); Q = curve_at(C, t).astype(np.float32)
        res = np.linalg.norm(X - (a * Q + b), axis=1); keep = res <= np.quantile(res, 1 - trim)
        for c in range(3):
            m = keep & (X[:, c] > 0) & (X[:, c] < 255)
            if m.sum() < 10: continue
            q = Q[m, c]; x = X[m, c]; ww = w[m]; qm = np.average(q, weights=ww); xm = np.average(x, weights=ww); vq = np.average((q - qm) ** 2, weights=ww)
            if np.sqrt(vq) < 2.0: a[c] = 1.0; b[c] = xm - qm; continue
            a[c] = max(np.average((q - qm) * (x - xm), weights=ww) / vq, 0.05); b[c] = xm - a[c] * qm
    return a, b
def palette_position(lw, C=REF):
    if is_grey(lw): return lw.astype(np.float32).mean(2) / 255.0
    X = lw.reshape(-1, 3).astype(np.int32); key = (X[:, 0] << 16) | (X[:, 1] << 8) | X[:, 2]
    uk, inv, cnt = np.unique(key, return_inverse=True, return_counts=True)
    U = np.column_stack([uk >> 16, (uk >> 8) & 255, uk & 255]).astype(np.float32)
    s = M.thermal_scalar(U[None]).ravel(); a, b = _fit_affine(U[_sample(U, cnt, s)], C)
    tU, _ = project((U - b) / a, C)
    return tU[inv.ravel()].reshape(lw.shape[:2]).astype(np.float32)

# ======================================================================= (b) two exclusive states
def thermal_states(tau, P):
    """{'Tw': warm, 'Tc': cold (at r and at the extent 2r)} stacks (radius, y, x) on the scalar tau"""
    radii = P['radii']; H, W = tau.shape; q0, q1 = P['q_tail']; a0, a1 = P['annulus']; l = lambda z: M.tail_logp(z, q0, q1)
    cv = M.Conv((H, W), max(int(2.5 * radii.max()) + 4, int(np.ceil(a1 * 2.0 * radii.max())) + 4))
    tau = np.asarray(tau, np.float32); FT = cv.fft(tau)
    t1, t2 = M.orientation_field([tau], P['sigma_t'], P['w_cap']); FA = (cv.fft(t1), cv.fft(t2)); hw0, hw1 = P['ring_hw_t']
    def k(r, f):
        R = f * r
        return cv.corr(FT, ('d', R), lambda y, x, rr: rr <= R, True) - cv.corr(FT, ('a3', R, a0, a1), lambda y, x, rr: (rr > a0 * R) & (rr <= a1 * R), True)
    Tw = []; Tc = []
    for r in radii:
        ring = l(M.ring_alignment(cv, FA[0], FA[1], r, max(hw0, hw1 * r))); k1 = k(r, 1.0); k2 = k(r, 2.0)
        Tw.append(l(np.maximum(k1, 0)) + ring)
        Tc.append(l(np.maximum(l(np.maximum(-k1, 0)), l(np.maximum(-k2, 0)))) + ring)
    return {'Tw': np.stack(Tw).astype(np.float32), 'Tc': np.stack(Tc).astype(np.float32)}

# ======================================================================= candidate tables
def cand_reg(rgb, lwir, P):
    f = M.statistics(rgb, lwir, P); t = register(f, P, rgb); f['Th'] = translate(f['Th'], t)
    return M.peak_table(f, P), list(f)

def _wc(rgb, lwir, P, scalar):
    f = M.statistics(rgb, lwir, P); t = register(f, P, rgb)
    tau = M.thermal_scalar(lwir) if scalar == 'lab' else palette_position(lwir)
    S = thermal_states(tau, P); g = {'V': f['V'], 'Tw': translate(S['Tw'], t), 'Tc': translate(S['Tc'], t)}
    return M.peak_table(g, P), list(g)

def cand_wc(rgb, lwir, P): return _wc(rgb, lwir, P, 'lab')
def cand_pal(rgb, lwir, P): return _wc(rgb, lwir, P, 'pal')


# ======================================================================= diagnostic (b'): states with a SIGNED ring term
# Not part of the commitment's letter; built after (b) to test why the cold state is not empty where every mine is
# warm. The delivered ring term is axial (cos 2(theta - phi)): it is the same for a warm and a cold body, so with it
# in both states every rimmed warm mine also "shows" cold. The signed term uses the direction of the gradient:
# A_s(x, r) = mean over the ring of w(y) (g(y)/|g(y)|) . (y - x)/|y - x|, w = the delivered gradient surprise.
# A cold body (temperature rising outward) gives A_s > 0, a warm body A_s < 0.
#    Tw_s = l((k1)+) + l((-A_s)+),   Tc_s = l(max(l((-k1)+), l((-k2)+))) + l((A_s)+)
from scipy import ndimage as _ndi
def thermal_states_signed(tau, P):
    radii = P['radii']; H, W = tau.shape; q0, q1 = P['q_tail']; a0, a1 = P['annulus']; l = lambda z: M.tail_logp(z, q0, q1)
    cv = M.Conv((H, W), max(int(2.5 * radii.max()) + 4, int(np.ceil(a1 * 2.0 * radii.max())) + 4))
    tau = np.asarray(tau, np.float32); FT = cv.fft(tau)
    gy = _ndi.gaussian_filter(tau, P['sigma_t'], order=(1, 0)); gx = _ndi.gaussian_filter(tau, P['sigma_t'], order=(0, 1))
    tr = gx * gx + gy * gy; nrm = np.sqrt(tr) + 1e-12; w = np.minimum(-np.log(1 - M.rank01(tr) + 1e-6), P['w_cap'])
    FX = cv.fft((gx / nrm * w).astype(np.float32)); FY = cv.fft((gy / nrm * w).astype(np.float32)); hw0, hw1 = P['ring_hw_t']
    def k(r, f):
        R = f * r
        return cv.corr(FT, ('d', R), lambda y, x, rr: rr <= R, True) - cv.corr(FT, ('a3', R, a0, a1), lambda y, x, rr: (rr > a0 * R) & (rr <= a1 * R), True)
    def signed_ring(r, hw):
        kx = lambda y, x, rr: np.where(np.abs(rr - r) <= hw, x / np.maximum(rr, 1e-9), 0.0)
        ky = lambda y, x, rr: np.where(np.abs(rr - r) <= hw, y / np.maximum(rr, 1e-9), 0.0)
        n = float((np.abs(cv.rr - r) <= hw).sum())
        return (cv.corr(FX, ('sx', r, hw), kx) + cv.corr(FY, ('sy', r, hw), ky)) / n
    Tw = []; Tc = []
    for r in radii:
        A = signed_ring(r, max(hw0, hw1 * r)); k1 = k(r, 1.0); k2 = k(r, 2.0)
        Tw.append(l(np.maximum(k1, 0)) + l(np.maximum(-A, 0)))
        Tc.append(l(np.maximum(l(np.maximum(-k1, 0)), l(np.maximum(-k2, 0)))) + l(np.maximum(A, 0)))
    return {'Tw': np.stack(Tw).astype(np.float32), 'Tc': np.stack(Tc).astype(np.float32)}

def cand_wcs(rgb, lwir, P):
    f = M.statistics(rgb, lwir, P); t = register(f, P, rgb)
    S = thermal_states_signed(M.thermal_scalar(lwir), P); g = {'V': f['V'], 'Tw': translate(S['Tw'], t), 'Tc': translate(S['Tc'], t)}
    return M.peak_table(g, P), list(g)
