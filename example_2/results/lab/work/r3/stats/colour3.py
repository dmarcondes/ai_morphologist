"""R5: variants of the colour coordinates of the visible statistic V (work/r3/model.py), everything else delivered.

Each cand_X(rgb, lwir, P) -> (T, names) differs from M.candidates ONLY in the colour coordinates fed to the
orientation and line fields (and, for A2, in the weight of the votes of pixels next to a saturated pixel).
'Th' is taken from M.statistics; V is rebuilt here by a copy of the lines of M.statistics that build it (orders='sum',
eta_two=None, the delivered configuration); check_copy() verifies that the copy with the delivered whitening
reproduces the delivered V exactly.

  D   delivered whitening (M.whiten)                                       -- the copy, for the check
  A1  pixels with a channel at 0 or 255 (exact equality, tested on the values the function receives) are left out of
      the mean and covariance of the whitening; nothing else changes
  A2  A1 and the votes (w) of pixels with a saturated pixel within 2 px (5x5 square neighbourhood, Chebyshev
      distance <= 2: the support of the derivative at sigma_v = 1 px, as referee M's m2_saturation.py) set to 0 in
      both orders
  B1  delivered whitening, then Y rescaled to norm min(|Y|, L), L = the 14th largest |Y| of the frame, so that 13
      pixels exceed it = the number of pixels of the disc of radius 2 px (smallest radius of the grid, pi*2^2 ~ 13)
  B2  as B1 with L = the 99.9% quantile of |Y| over the frame (a convention)
  B3  robust covariance: start from the delivered mean/covariance (on the delivered subsample X[::9]); 3 times:
      keep the subsample pixels with Mahalanobis distance below its 99% quantile, recompute mean and covariance;
      whiten with the result; no Winsorisation
Saturation for A1/A2 is tested on the array received: in a float set without clipping nothing is at the rails.
"""
import os, sys
import numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import lab
M = lab.model()
VARIANTS = ['D', 'A1', 'A2', 'B1', 'B2', 'B3']

def saturated(rgb):
    x = np.asarray(rgb); return ((x == 0) | (x == 255)).any(2)

def _whiten_from(rgb, mu, C):
    ev, U = np.linalg.eigh(C + 1e-6 * np.eye(3))
    return ((np.asarray(rgb, np.float64) - mu) @ (U / np.sqrt(ev))).astype(np.float32)

def whiten_excl(rgb, sat):
    """A1: mean and covariance from the delivered subsample [::9] without saturated pixels"""
    X = np.asarray(rgb).reshape(-1, 3).astype(np.float64)[::9]; keep = ~sat.reshape(-1)[::9]
    if keep.sum() < 100: keep[:] = True
    X = X[keep]; return _whiten_from(rgb, X.mean(0), np.cov(X.T))

def winsorise(Y, L):
    d = np.sqrt((Y.astype(np.float64) ** 2).sum(2)); s = np.minimum(1.0, L / np.maximum(d, 1e-12))
    return (Y * s[..., None]).astype(np.float32)

def level_b1(Y, n=13):
    d = np.sqrt((Y.astype(np.float64) ** 2).sum(2)).ravel(); return float(np.partition(d, d.size - n - 1)[d.size - n - 1])

def level_b2(Y, q=99.9):
    d = np.sqrt((Y.astype(np.float64) ** 2).sum(2)).ravel(); return float(np.percentile(d, q))

def whiten_robust(rgb, iters=3, q=99.0):
    X = np.asarray(rgb).reshape(-1, 3).astype(np.float64)[::9]; mu = X.mean(0); C = np.cov(X.T)
    for _ in range(iters):
        Ci = np.linalg.inv(C + 1e-6 * np.eye(3)); Z = X - mu; m2 = np.einsum('ij,jk,ik->i', Z, Ci, Z)
        k = m2 < np.percentile(m2, q); mu = X[k].mean(0); C = np.cov(X[k].T)
    return _whiten_from(rgb, mu, C)

def colour(rgb, v):
    """(list of colour channels, vote mask or None, info) of variant v"""
    if v == 'D': Y = M.whiten(rgb); return [Y[..., c] for c in range(3)], None, {}
    if v in ('A1', 'A2'):
        sat = saturated(rgb); Y = whiten_excl(rgb, sat); info = dict(sat_share=float(sat.mean()))
        mask = None
        if v == 'A2': mask = (ndi.maximum_filter(sat.astype(np.uint8), 5) == 0).astype(np.float32); info['zero_w_share'] = float(1 - mask.mean())
        return [Y[..., c] for c in range(3)], mask, info
    if v in ('B1', 'B2'):
        Y = M.whiten(rgb); L = level_b1(Y) if v == 'B1' else level_b2(Y); Yw = winsorise(Y, L)
        return [Yw[..., c] for c in range(3)], None, dict(L=L, dmax=float(np.sqrt((Y.astype(np.float64) ** 2).sum(2)).max()))
    if v == 'B3': Y = whiten_robust(rgb); return [Y[..., c] for c in range(3)], None, {}
    raise KeyError(v)

def V_field(rgb, P, v, cv=None):
    """copy of the lines of M.statistics that build V (orders 'sum'), with the colour coordinates of variant v"""
    radii = P['radii']; H, W = rgb.shape[:2]; cv = cv or M.Conv((H, W), int(2.5 * radii.max()) + 4); q0, q1 = P['q_tail']
    ch, mask, info = colour(rgb, v)
    e1, e2 = M.orientation_field(ch, P['sigma_v'], P['w_cap']); l1, l2 = M.line_field(ch, P['sigma_v'], P['w_cap'])
    if mask is not None: e1, e2, l1, l2 = e1 * mask, e2 * mask, l1 * mask, l2 * mask   # w = 0 (both orders)
    FV = (cv.fft(e1 + l1), cv.fft(e2 + l2))
    return np.stack([M.tail_logp(M.ring_alignment(cv, FV[0], FV[1], r, P['ring_hw']), q0, q1) for r in radii]), info

def cand_all(rgb, lwir, P, variants=('D', 'A1', 'A2', 'B1', 'B2', 'B3')):
    """{variant: (T, names, info)}; 'D' = M.candidates (delivered fields from M.statistics). Th computed once."""
    assert P.get('orders', 'sum') == 'sum' and not P.get('eta_two')
    f = M.statistics(rgb, lwir, P); out = {}
    cv = M.Conv(rgb.shape[:2], int(2.5 * P['radii'].max()) + 4)
    for v in variants:
        if v == 'D': out[v] = (M.peak_table(f, P), list(f), {}); continue
        V, info = V_field(rgb, P, v, cv); g = {'V': V, 'Th': f['Th']}; out[v] = (M.peak_table(g, P), list(g), info)
    return out

def _one(v):
    def cand(rgb, lwir, P):
        T, names, _ = cand_all(rgb, lwir, P, (v,)); return T, names
    cand.__name__ = 'cand_' + v.lower(); return cand
cand_a1 = _one('A1'); cand_a2 = _one('A2'); cand_b1 = _one('B1'); cand_b2 = _one('B2'); cand_b3 = _one('B3')

def check_copy(fids, out_path):
    """the copy with the delivered whitening reproduces M.statistics' V exactly (max |difference|)"""
    P = lab.params(); lines = []
    for fid in fids:
        d = os.path.join(lab.ROOT, 'data', fid); rgb = np.load(d + '/rgb.npy'); lw = np.load(d + '/lwir.npy')
        f = M.statistics(rgb, lw, P); V, _ = V_field(rgb, P, 'D')
        T0 = M.peak_table(f, P); T1 = M.peak_table({'V': V, 'Th': f['Th']}, P)
        lines.append('%s: max |V_copy - V_delivered| = %.3g ; identical arrays: %s ; candidate tables identical: %s' % (fid, float(np.abs(V - f['V']).max()), bool(np.array_equal(V, f['V'])), bool(T0.shape == T1.shape and np.array_equal(T0, T1))))
        print(lines[-1], flush=True)
    open(out_path, 'w').write('\n'.join(lines) + '\n')

if __name__ == '__main__':
    check_copy(sys.argv[1].split(',') if len(sys.argv) > 1 else ['f0001', 'f0050', 'f0100', 'f0200'], os.path.join(lab.ROOT, 'work/r3/tables/colour3_copycheck.txt'))
