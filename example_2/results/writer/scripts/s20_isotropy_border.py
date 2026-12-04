"""Assumptions on the background of the ring statistic, measured on every third training frame with the operator's own code:
(a) isotropy: the ring alignment A(x, r) has mean zero away from the boxes; orientation histogram of the visible field;
(b) stationarity up to the border: standard deviation of A for centres near the border against the interior (the reflected
    padding counts half of the ring twice for a centre on the border: predicted ratio sqrt(2));
(c) the rim: A at the centre of the target boxes, at the radius nearest to the box half-size, against the background quantiles;
(d) accuracy of the 4096-bin rank used for the weights.
usage: s20_isotropy_border.py <operator dir> [arc|reflect] ; writes writer/work/isotropy_border_<mode>.txt"""
import os, sys
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[v] = '1'
import numpy as np
_ra = lambda a: a[0] if isinstance(a, tuple) else a   # ring_alignment returns (A, share inside) in the writer's operator
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'lib')); from common import *
from multiprocessing import Pool
from scipy import ndimage as ndi
opdir = sys.argv[1]; KS = [2, 5, 8, 11]; ARC = len(sys.argv) > 2 and sys.argv[2] == 'arc'; PM = 'constant' if ARC else 'reflect'

def one(f):
    M = load_model(opdir); P = M.PARAMS; u = load(f); rgb = u['rgb']; H, W = rgb.shape[:2]; radii = P['radii']
    cv = M.Conv((H, W), int(2.5 * radii.max()) + 4); Y = M.whiten(rgb); ch = [Y[..., c] for c in range(3)]
    e1, e2 = M.orientation_field(ch, P['sigma_v'], P['w_cap']); l1, l2 = M.line_field(ch, P['sigma_v'], P['w_cap'])
    FV = (cv.fft(e1 + l1, PM), cv.fft(e2 + l2, PM)); yy, xx = np.mgrid[0:H, 0:W]; db = np.minimum(np.minimum(yy, H - 1 - yy), np.minimum(xx, W - 1 - xx))
    inbox = np.zeros((H, W), bool)
    for b in u['boxes'].astype(int): inbox[max(b[0] - 30, 0):b[2] + 31, max(b[1] - 30, 0):b[3] + 31] = True
    out = {}
    for k in KS:
        r = radii[k]; A = _ra(M.ring_alignment(cv, FV[0], FV[1], r, P['ring_hw'], ARC)); bg = ~inbox
        inner = bg & (db >= 2 * r + 2); edge = bg & (db <= 1); strip = bg & (db > 1) & (db <= r / 2)
        out[k] = (A[inner].mean(), A[inner].std(), A[edge].std() if edge.any() else np.nan, A[strip].std() if strip.any() else np.nan, np.median(A[inner]))
    # orientation histogram (first-order field): weight by w, 8 bins of theta in [0, pi)
    w = np.hypot(e1, e2); th = 0.5 * np.arctan2(e2, e1) % np.pi; hist = np.histogram(th[~inbox], bins=8, range=(0, np.pi), weights=w[~inbox])[0]; hist = hist / hist.sum()
    # rim at the boxes: (i) A at the centre pixel of the box at the radius nearest to its half-size, in background sd;
    # (ii) the maximum of A over three radii and a 7x7 window (a search statistic), with the same statistic at random
    # background positions as its reference
    rim = []; rim1 = []; ctl = []; rng = np.random.default_rng(int(f[1:])); sds = {}
    def Ak(kk):
        if kk not in sds:
            A = _ra(M.ring_alignment(cv, FV[0], FV[1], radii[kk], P['ring_hw'], ARC)); sds[kk] = (A, A[~inbox].std())
        return sds[kk]
    def search(cy, cx, k): return max(Ak(kk)[0][max(cy - 3, 0):cy + 4, max(cx - 3, 0):cx + 4].max() / Ak(kk)[1] for kk in (max(k - 1, 0), k, min(k + 1, len(radii) - 1)))
    for b in u['boxes']:
        cy, cx = int(round((b[0] + b[2]) / 2)), int(round((b[1] + b[3]) / 2)); hs = 0.25 * ((b[2] - b[0] + 1) + (b[3] - b[1] + 1)); k = int(np.argmin(np.abs(radii - hs)))
        if min(cy, cx, H - 1 - cy, W - 1 - cx) < 2 * radii[k]: continue
        rim.append(search(cy, cx, k)); rim1.append(Ak(k)[0][cy, cx] / Ak(k)[1])
        for _ in range(3):
            py, px = int(rng.integers(60, H - 60)), int(rng.integers(60, W - 60))
            if not inbox[py, px]: ctl.append(search(py, px, k))
    rim = (rim, rim1, ctl)
    # rank accuracy
    J = sum(ndi.gaussian_filter(c, 1.0, order=(1, 0)) ** 2 + ndi.gaussian_filter(c, 1.0, order=(0, 1)) ** 2 for c in ch)
    exact = (np.argsort(np.argsort(J.ravel())) + 0.5) / J.size; appr = M.rank01(J).ravel(); wex = np.minimum(-np.log(1 - exact + 1e-6), 5); wap = np.minimum(-np.log(1 - appr + 1e-6), 5)
    h0 = np.histogram(J, bins=4096)[0][0] / J.size
    return out, hist, rim, (np.abs(wex - wap).max(), np.abs(wex - wap).mean(), h0)

if __name__ == '__main__':
    fr = FRAMES[::3]
    with Pool(10) as p: R = p.map(one, fr, chunksize=1)
    L = ['frames: %d (every third); operator: %s; border of the ring: %s' % (len(fr), opdir, PM), '(a,b) ring alignment A on background (centres > 30 px from every box); units of the weight (nats)',
         'radius   mean(A)  median(A)  sd interior   sd on the border / sd interior   sd in the strip (1, r/2] / sd interior']
    for k in KS:
        v = np.array([r[0][k] for r in R]); L.append('%6.1f  %+.4f   %+.4f     %.4f        %.3f                           %.3f' % (load_model(opdir).PARAMS['radii'][k], v[:, 0].mean(), v[:, 4].mean(), v[:, 1].mean(), np.nanmean(v[:, 2] / v[:, 1]), np.nanmean(v[:, 3] / v[:, 1])))
    h = np.array([r[1] for r in R]).mean(0); L.append('orientation of the visible gradient on background, weighted share in 8 bins of [0, pi) (uniform = 0.125): ' + ' '.join('%.3f' % x for x in h))
    rim = np.concatenate([r[2][0] for r in R]); rim1 = np.concatenate([r[2][1] for r in R]); ctl = np.concatenate([r[2][2] for r in R])
    L.append('(c) boxes away from the border: %d. A at the centre pixel, nearest radius, in background sd: median %.1f, 10%% %.1f, share above 3: %.2f' % (len(rim1), np.median(rim1), np.percentile(rim1, 10), (rim1 > 3).mean()))
    L.append('    search statistic (max over 3 radii and a 7x7 window): boxes median %.1f, 10%% %.1f, share above 3: %.3f; random background positions (%d): median %.1f, 90%% %.1f, share above 3: %.3f, share above the 10%% point of the boxes: %.3f' % (np.median(rim), np.percentile(rim, 10), (rim > 3).mean(), len(ctl), np.median(ctl), np.percentile(ctl, 90), (ctl > 3).mean(), (ctl > np.percentile(rim, 10)).mean()))
    q = np.array([r[3] for r in R]); L.append('(d) weight from the 4096-bin rank against the exact rank: max abs difference %.3f nats (worst frame), mean %.4f; share of pixels in the first bin: median %.3f, max %.3f' % (q[:, 0].max(), q[:, 1].mean(), np.median(q[:, 2]), q[:, 2].max()))
    open(os.path.join(ROOT, 'writer/work/isotropy_border_%s.txt' % ('arc' if ARC else 'reflect')), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
