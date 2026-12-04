"""P2_body_check.py: independent re-computation (a) of the AUC of two cues (own in-frame rank code, brute pair counting),
(b) of c1, c3, c4-free cues c1/c3 for random objects with explicit pixel masks (no FFT), (c) of c9 by ndimage Gaussians."""
import pickle, numpy as np, sys
from scipy import ndimage as ndi
sys.path.insert(0, 'operators/final')
from model import whiten, thermal_scalar
F = pickle.load(open('work/r2/runs/final_r2/full.pkl', 'rb')); Lb = pickle.load(open('work/r2/runs/final_r2/labels.pkl', 'rb'))
for cue in ['c6', 'c8y', 'c2']:
    pos, neg = [], []
    for f in sorted(F):
        z = np.load(f'/tmp/p2/body/cues/{f}.npz'); v = z[cue]; b = F[f]['band']; e = np.empty(len(v))
        for bb in set(b.tolist()):
            ii = np.nonzero(b == bb)[0]; vv = v[ii]
            # rank descending with average ties, written differently: count greater + (count equal + 1)/2
            gt = (vv[None, :] > vv[:, None]).sum(1); eq = (vv[None, :] == vv[:, None]).sum(1)
            e[ii] = -np.log((gt + (eq + 1) / 2.0) / len(ii))
        Ls = F[f]['L_sensor']; l = Lb[f]; m = (Ls >= -6) & (Ls <= 3)
        pos += list(e[m & ((l == 1) | (l == 2))]); neg += list(e[m & (l == 0)])
    pos = np.array(pos); neg = np.array(neg); s = 0.0
    for p in pos:
        s += (neg < p).sum() + 0.5 * (neg == p).sum()
    print(f'AUC e_{cue} (mine = 1|2) brute pairs: {s / len(pos) / len(neg):.4f}  n={len(pos)}/{len(neg)}')
rng = np.random.default_rng(0); H, W = 512, 640
err1 = []; err3 = []; err9 = []
for f in rng.choice(sorted(F), 6, replace=False):
    o = F[f]; z = np.load(f'/tmp/p2/body/cues/{f}.npz'); rgb = np.load(f'data/{f}/rgb.npy'); Y = whiten(rgb).astype(np.float64)
    tau = thermal_scalar(np.load(f'data/{f}/lwir.npy')).astype(np.float64)
    yy, xx = np.mgrid[0:H, 0:W]
    for i in rng.choice(len(o['r']), 5, replace=False):
        cy, cx, r = int(round(o['y'][i])), int(round(o['x'][i])), o['r'][i]
        d = np.hypot(yy - cy, xx - cx); best = 0
        for rho in (max(0.7 * r, 1.5), max(r, 1.5)):
            dm = d <= rho; am = (d > 1.3 * rho) & (d <= 2 * rho)
            best = max(best, np.linalg.norm(Y[dm].mean(0) - Y[am].mean(0)))
            if rho == max(r, 1.5):
                c3 = np.trace(np.cov(Y[am].T, bias=True)) / (np.trace(np.cov(Y[dm].T, bias=True)) + 0.05)
        err1.append((best, z['c1'][i])); err3.append((c3, z['c3'][i]))
        b9 = 0
        for s in (r, 1.5 * r):
            Dg = ndi.gaussian_filter(tau, s / 1.6, mode='reflect') - ndi.gaussian_filter(tau, s, mode='reflect')
            b9 = max(b9, np.abs(Dg[d <= 8]).max())
        err9.append((b9, z['c9'][i]))
for nm, e in (('c1', err1), ('c3', err3), ('c9', err9)):
    e = np.array(e); print(nm, 'max |direct - stored| / direct:', np.max(np.abs(e[:, 0] - e[:, 1]) / np.maximum(np.abs(e[:, 0]), 1e-9)).round(5))
