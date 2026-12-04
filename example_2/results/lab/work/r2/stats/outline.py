"""Commitment C9: a closed outline of any convex-like shape, found by dynamic programming, at the candidates of V.

fields_outline(rgb, lwir, P) -> {'V', 'Th', 'C'}  (use with groups=[["V","C"],["Th"]])
outlines_at(t1, t2, cy, cx, r, P) -> per-centre fitted outline (curve, statistic, r_eq, elongation, visible fraction)

Grid (conformal log-polar, cells of 1 x 1 px at the candidate's ring radius r):
  n = round(2 pi r) angles (arc step 1 px at rho = r: the visible resolution, sigma_v = 1 px);
  levels rho_k = rho_min exp(k kappa), kappa = 2 pi / n (radial step = angular step: square cells, so that one radial
  step per angular step is |d ln rho / d phi| = 1, i.e. the curve's normal within 45 deg of the radius);
  rho_min = max(0.6 r, 2 px), rho_max = 1.6 r (2 px = smallest ring radius of the family, the resolution limit).
Curve: one level per angle node, |L[j+1] - L[j]| <= smax (smax = P['outline_step'], default 1), closed (L[n] = L[0]).
Vote of segment j -> j+1 with step s: evaluated at the segment midpoint (angle phi_j + dphi/2, level (L[j]+L[j+1])/2),
  t(p).(cos 2nu, sin 2nu), nu = phi_mid - atan(s)   (normal of the log-spiral segment d ln rho/d phi = s);
  t = the visible orientation field of operators/round1/model.py:statistics (first + second-order votes), bilinear.
  A midpoint outside the frame votes 0 and is not counted (no reflection).
DP: for every start level k0 at phi = 0 (all of them: exact on the cylinder), max-sum path over the n segments back
  to k0; best over k0. Ties (arcs outside the frame) are broken towards the smaller |s| (penalty 1e-6 |s|).
Statistic: S = (sum of votes over visible segments) / sqrt(n * n_vis) = mean over the visible arc * sqrt(visible
  fraction); then mapped by the same per-scale tail transform that turns the ring statistic A(., r) into V (q_tail).
"""
import os, sys, importlib.util
import numpy as np
from scipy import ndimage as ndi

_HERE = os.path.dirname(os.path.abspath(__file__))
def _load(path, name):
    if name in sys.modules: return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m; spec.loader.exec_module(m); return m
B = _load(os.path.join(_HERE, '..', '..', '..', 'operators', 'round1', 'model.py'), 'r1_model_outline')


def visible_field(rgb, P):
    """(t1, t2) exactly as in model.statistics (the field the ring statistic V is computed from)"""
    Y = B.whiten(rgb); ch = [Y[..., c] for c in range(3)]; t1 = 0; t2 = 0
    for sg in P.get('sigmas_v', [P['sigma_v']]):
        e1, e2 = B.orientation_field(ch, sg, P['w_cap']); t1 = t1 + e1; t2 = t2 + e2
        if P.get('line_v', False):
            l1, l2 = B.line_field(ch, sg, P['w_cap']); t1 = t1 + l1; t2 = t2 + l2
    return t1, t2


def tail_map(z, q0, q1, nb=4096):
    """the transform of model.tail_logp(z, q0, q1) as a function applicable to other values (same code)"""
    a = z.ravel()[::3]; lo, hi = np.percentile(a, [0.01, 99.99]); hi = max(hi, lo + 1e-6)
    h, e = np.histogram(a, bins=nb, range=(lo, hi)); cdf = np.concatenate([[0], np.cumsum(h)]) / len(a)
    z0 = np.interp(q0, cdf, e); z1 = np.interp(q1, cdf, e); beta = max((z1 - z0) / np.log((1 - q0) / (1 - q1)), 1e-9)
    def f(v):
        v = np.asarray(v, float); F = np.interp(v, e, cdf)
        return np.where(v > z0, -np.log(1 - q0) + (v - z0) / beta, -np.log(np.maximum(1 - F, 1 - q0)))
    return f


def grid(r, P):
    n = max(8, int(round(2 * np.pi * r))); kap = 2 * np.pi / n
    rmin = max(P.get('outline_lo', 0.6) * r, P.get('outline_min', 2.0)); rmax = P.get('outline_hi', 1.6) * r
    K = int(np.floor(np.log(max(rmax, rmin) / rmin) / kap + 1e-9)) + 1
    return n, kap, rmin, K


def outlines_at(t1, t2, cy, cx, r, P, chunk=48):
    """fitted outline at centres (cy, cx) (arrays) for one ring radius r. returns dict of arrays"""
    smax = int(P.get('outline_step', 1)); H, W = t1.shape
    n, kap, rmin, K = grid(r, P); cy = np.asarray(cy, float); cx = np.asarray(cx, float); N = len(cy)
    phm = (np.arange(n) + 0.5) * kap                       # segment midpoints
    rh = rmin * np.exp(np.arange(2 * K - 1) * kap / 2)     # half-levels (midpoint level k + k')
    out = dict(S=np.zeros(N), sum=np.zeros(N), nvis=np.zeros(N, int), lev=np.zeros((N, n + 1), int),
               n=n, K=K, rmin=rmin, kap=kap)
    steps = np.arange(-smax, smax + 1)
    for c0 in range(0, N, chunk):
        sl = slice(c0, min(N, c0 + chunk)); m = sl.stop - sl.start
        py = cy[sl, None, None] + rh[None, None, :] * np.sin(phm)[None, :, None]
        px = cx[sl, None, None] + rh[None, None, :] * np.cos(phm)[None, :, None]
        vis = (py >= 0) & (py <= H - 1) & (px >= 0) & (px <= W - 1)
        co = np.stack([np.clip(py, 0, H - 1).ravel(), np.clip(px, 0, W - 1).ravel()])
        a1 = ndi.map_coordinates(t1, co, order=1).reshape(py.shape); a2 = ndi.map_coordinates(t2, co, order=1).reshape(py.shape)
        a1 = np.where(vis, a1, 0.0); a2 = np.where(vis, a2, 0.0)
        # vote of a segment with step s (m, n, 2K-1)
        VS = {}
        for s in steps:
            nu = phm - np.arctan(s)
            VS[s] = a1 * np.cos(2 * nu)[None, :, None] + a2 * np.sin(2 * nu)[None, :, None]
        # DP over start level k0: D (m, K0, K)
        NEG = -1e18; k = np.arange(K)
        D = np.full((m, K, K), NEG); D[:, k, k] = 0.0
        arg = np.zeros((n, m, K, K), np.int8)
        for j in range(n):
            best = np.full((m, K, K), NEG); bs = np.zeros((m, K, K), np.int8)
            for s in steps:
                # arrive at k' from k = k' - s ; vote at half-level k + k' = 2k' - s
                kp = k[(k - s >= 0) & (k - s < K)]
                if len(kp) == 0: continue
                cand = D[:, :, kp - s] + (VS[s][:, j, 2 * kp - s] - 1e-6 * abs(s))[:, None, :]
                upd = cand > best[:, :, kp]
                best[:, :, kp] = np.where(upd, cand, best[:, :, kp]); bs[:, :, kp] = np.where(upd, s, bs[:, :, kp])
            D = best; arg[j] = bs
        fin = D[:, k, k]                                   # closed: end level = start level
        k0 = np.argmax(fin, 1)
        lev = np.zeros((m, n + 1), int); lev[:, n] = k0; ii = np.arange(m)
        for j in range(n - 1, -1, -1):
            s = arg[j, ii, k0, lev[:, j + 1]]; lev[:, j] = lev[:, j + 1] - s
        # votes along the path (without the tie-break penalty) and visible count
        hh = lev[:, :-1] + lev[:, 1:]; ss = lev[:, 1:] - lev[:, :-1]; jj = np.arange(n)[None, :]
        v = np.zeros((m, n))
        for s in steps:
            q = ss == s
            v = np.where(q, VS[s][ii[:, None], jj, hh], v)
        vv = vis[ii[:, None], jj, hh]
        tot = (v * vv).sum(1); nv = vv.sum(1)
        out['sum'][sl] = tot; out['nvis'][sl] = nv; out['lev'][sl] = lev
        out['S'][sl] = np.where(nv > 0, tot / np.sqrt(n * np.maximum(nv, 1)), 0.0)
    return out


def geometry(o, cy, cx):
    """curve (y, x) of every outline, equivalent radius sqrt(area/pi), elongation sqrt(l1/l2), visible fraction"""
    n = o['n']; ph = np.arange(n + 1) * o['kap']; rho = o['rmin'] * np.exp(o['lev'] * o['kap'])
    ay = rho * np.sin(ph); ax = rho * np.cos(ph)                     # relative to the centre
    a = np.stack([ax[:, :-1], ay[:, :-1]], -1); b = np.stack([ax[:, 1:], ay[:, 1:]], -1)
    At = 0.5 * (a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]); A = At.sum(1)
    mu = (At[..., None] * (a + b) / 3).sum(1) / A[:, None]
    M = (At[..., None, None] / 6 * (a[..., :, None] * a[..., None, :] + b[..., :, None] * b[..., None, :]
         + 0.5 * (a[..., :, None] * b[..., None, :] + b[..., :, None] * a[..., None, :]))).sum(1) / A[:, None, None]
    C = M - mu[:, :, None] * mu[:, None, :]; ev = np.linalg.eigvalsh(C)
    el = np.sqrt(np.maximum(ev[:, 1], 1e-9) / np.maximum(ev[:, 0], 1e-9))
    return dict(cy=np.asarray(cy, float), cx=np.asarray(cx, float), curve_y=np.asarray(cy)[:, None] + ay,
                curve_x=np.asarray(cx)[:, None] + ax, r_eq=np.sqrt(np.maximum(A, 0) / np.pi), elong=el,
                vis=o['nvis'] / n, S=o['S'])


def outlines_for(rgb, cy, cx, r, P, t=None):
    """auxiliary: fitted outline at arbitrary centres with ring radii r (rounded to the radius grid)"""
    t1, t2 = t if t is not None else visible_field(rgb, P)
    radii = np.asarray(P['radii']); ri = np.abs(radii[None, :] - np.asarray(r, float)[:, None]).argmin(1)
    N = len(cy); res = dict(r_eq=np.zeros(N), elong=np.zeros(N), vis=np.zeros(N), S=np.zeros(N), curves=[None] * N)
    for i in np.unique(ri):
        sel = np.nonzero(ri == i)[0]; o = outlines_at(t1, t2, np.asarray(cy)[sel], np.asarray(cx)[sel], radii[i], P)
        g = geometry(o, np.asarray(cy)[sel], np.asarray(cx)[sel])
        for key in ('r_eq', 'elong', 'vis', 'S'): res[key][sel] = g[key]
        for q, s_ in enumerate(sel): res['curves'][s_] = np.column_stack([g['curve_y'][q], g['curve_x'][q]])
    return res


def fields_outline(rgb, lwir, P, return_outlines=False):
    V, Th = B.statistics(rgb, lwir, P)
    radii = np.asarray(P['radii']); t1, t2 = visible_field(rgb, P)
    H, W = V.shape[1:]; cv = B.Conv((H, W), int(2.5 * radii.max()) + 4); FV = (cv.fft(t1), cv.fft(t2)); q0, q1 = P['q_tail']
    C = np.zeros_like(V); nmax = P.get('outline_max', None); kept = []
    for (a, b) in P['bands']:
        p = B.peaks(V[a:b], radii[a:b], P['peak_max'])
        if nmax: p = p[:nmax]                                  # peaks are sorted strongest first
        ri = a + np.abs(radii[a:b][None, :] - p[:, 2:3]).argmin(1)
        for i in np.unique(ri):
            sel = ri == i; yy = p[sel, 0]; xx = p[sel, 1]
            o = outlines_at(t1, t2, yy, xx, radii[i], P)
            f = tail_map(B.ring_alignment(cv, FV[0], FV[1], radii[i], P['ring_hw']), q0, q1)
            C[i, yy.astype(int), xx.astype(int)] = np.maximum(f(o['S']), 1e-3)   # > 0: never tied with the empty map
            if return_outlines: kept.append((i, yy, xx, o))
    out = {'V': V, 'Th': Th, 'C': C}
    if return_outlines: out['_outlines'] = kept
    return out
