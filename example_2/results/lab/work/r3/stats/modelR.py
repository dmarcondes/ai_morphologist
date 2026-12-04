"""R4, part 2: the visible statistic with the weights of model R (contaminated rim).

V_R(x, r) = tail_logp_r( ring mean over | |y-x| - r | <= 0.75 of  sum_{k=1,2} c1_k(w_k(y)) cos 2(theta_k(y) - phi) )
  k = 1: structure tensor, k = 2: squared Hessian (as model.py, sigma_v = 1 px, colour_coordinates of the frame);
  w_k = -ln((N-k+1)/N) from the exact ascending rank of the energy (no cap);
  c1_k = first Fourier coefficient of the model-R pixel log-likelihood ratio, tabulated at w = 0, 0.5, ..., 12 in
  work/r3/cache/modelR.pkl (work/r3/stats/modelR_fit.py), linear interpolation, constant beyond 12.
Variants:
  cand          V := V_R with table P.get('modelR_table', 'all'); Th from model.statistics (unchanged).
  cand_energy   (RE) V := V_R + tail_logp_r(En), En(x, r) = ring mean of sum_k [e_k + c0_k](w_k): the law of a ring's
                mean energy is the frame's own law of ring means at that radius (tail_logp), not a product over pixels.
  cand_lo       as cand with the table estimated without the frame's own session (meta['time_of_day']).
Ring geometry (Conv, ring_alignment, tail_logp, q_tail) is model.py's. Ring-pixel parametrisation after referee M,
reviews/m2_ringlr_model.py (visible_derived)."""
import os, sys, pickle, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import lab
_TAB = {}
def table():
    if 'T' not in _TAB: _TAB['T'] = pickle.load(open(os.path.join(lab.ROOT, 'work/r3/cache/modelR.pkl'), 'rb'))
    return _TAB['T']

def w_exact(tr):
    a = tr.ravel(); N = a.size; k = np.empty(N, np.float64); k[np.argsort(a, kind='stable')] = np.arange(1, N + 1)
    return (-np.log((N - k + 1) / N)).reshape(tr.shape).astype(np.float32)

def unit_fields(M, rgb, P, rank='exact'):
    """[(cos 2theta, sin 2theta, w)] per order; rank 'exact' (no cap) or 'bin4096' (model.py: rank01, -ln(1-rank+1e-6), no cap here)"""
    from scipy import ndimage as ndi
    chans = M.colour_coordinates(rgb, P); s = P['sigma_v']
    Jxx = Jyy = Jxy = 0; Sxx = Syy = Sxy = 0
    for c in chans:
        gy = ndi.gaussian_filter(c, s, order=(1, 0)); gx = ndi.gaussian_filter(c, s, order=(0, 1))
        Jxx = Jxx + gx * gx; Jyy = Jyy + gy * gy; Jxy = Jxy + gx * gy
        hxx = ndi.gaussian_filter(c, s, order=(0, 2)); hyy = ndi.gaussian_filter(c, s, order=(2, 0)); hxy = ndi.gaussian_filter(c, s, order=(1, 1))
        Sxx = Sxx + hxx * hxx + hxy * hxy; Syy = Syy + hyy * hyy + hxy * hxy; Sxy = Sxy + hxy * (hxx + hyy)
    out = []
    for a, b, c in ((Jxx, Jyy, Jxy), (Sxx, Syy, Sxy)):
        nrm = np.sqrt((a - b) ** 2 + 4 * c ** 2) + 1e-12; tr = a + b
        w = w_exact(tr) if rank == 'exact' else (-np.log(1 - M.rank01(tr) + 1e-6)).astype(np.float32)
        out.append(((a - b) / nrm, 2 * c / nrm, w))
    return out

def visible(M, rgb, P, c1fns, ec0fns=None, rank='exact'):
    """returns (V_A stack: tail_logp of the c1-weighted ring alignment, En stack: tail_logp of the ring mean energy or None)"""
    radii = P['radii']; hw = P['ring_hw']; q0, q1 = P['q_tail']; H, W = rgb.shape[:2]
    cv = M.Conv((H, W), int(2.5 * radii.max()) + 4); U = unit_fields(M, rgb, P, rank)
    A1 = A2 = G = 0
    for k, (c2, s2, w) in enumerate(U):
        a = c1fns[k](w).astype(np.float32); A1 = A1 + a * c2; A2 = A2 + a * s2
        if ec0fns is not None: G = G + ec0fns[k](w).astype(np.float32)
    FA = (cv.fft(A1), cv.fft(A2)); FG = cv.fft(G) if ec0fns is not None else None
    VA = []; EN = []
    for r in radii:
        VA.append(M.tail_logp(M.ring_alignment(cv, FA[0], FA[1], r, hw), q0, q1))
        if FG is not None:
            n = cv.kc[('n', r, hw)]
            EN.append(M.tail_logp(cv.corr(FG, ('rm', r, hw), lambda y, x, rr, r=r: (np.abs(rr - r) <= hw).astype(np.float64)) / n, q0, q1))
    return np.stack(VA), (np.stack(EN) if EN else None)

def _fns(key, name):
    T = table(); wg = T['w']; return [lambda w, t=T[key][name][k]: np.interp(w, wg, t) for k in (0, 1)]

def cand(rgb, lwir, P):
    M = lab.model(); f = M.statistics(rgb, lwir, P)
    f['V'] = visible(M, rgb, P, _fns('c1', P.get('modelR_table', 'all')))[0]
    return M.peak_table(f, P), list(f)

def cand_energy(rgb, lwir, P):
    M = lab.model(); f = M.statistics(rgb, lwir, P); name = P.get('modelR_table', 'all')
    VA, EN = visible(M, rgb, P, _fns('c1', name), _fns('ec0', name)); f['V'] = (VA + EN).astype(np.float32)
    return M.peak_table(f, P), list(f)

def cand_lo(rgb, lwir, P, meta):
    P = dict(P); P['modelR_table'] = 'excl_' + meta['time_of_day']
    return cand(rgb, lwir, P)
