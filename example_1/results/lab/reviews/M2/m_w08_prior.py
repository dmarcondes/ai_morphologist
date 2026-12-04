# m_w08_prior.py (Reviewer M, round 2): is the target of w08 CC on the prior? Wide windows of the prior
# at the place the nipple frame gives and at the place the (rejected, NFA 1.5) registration gives.
# Run from the lab root: PYTHONDONTWRITEBYTECODE=1 python reviews/M2/m_w08_prior.py w08 CC 2806 1210 [half_mm]
import sys, os, json, pickle, numpy as np
sys.dont_write_bytecode = True
sys.path.insert(0, 'operators/final')
import temporal
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt

w, v, y, x = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
half = float(sys.argv[5]) if len(sys.argv) > 5 else 20.0
G = pickle.load(open(f'work/r2/gr_x1/{w}.pkl', 'rb'))
REG = pickle.load(open('work/r2/k10_reg_x1.pkl', 'rb'))[(w, v)]
gr, gq = G[f'{v}_recent'][1], G[f'{v}_prior'][1]
pr = json.load(open(f'data/{w}/{v}_recent.json'))['pixel_size_mm']; pq = json.load(open(f'data/{w}/{v}_prior.json'))['pixel_size_mm']


def to_px(P, g, p):
    nip, side = temporal.nipple(g['d'] > 0, g['q'])
    return (P*np.array([1.0, side])+nip)/p+np.array(g['off'], float)-0.5


p0 = temporal.points(gr, pr, np.array([[y, x]], float))
cf = to_px(p0, gq, pq)[0]
places = [('nipple frame', cf)]
if REG is not None:
    cr = to_px(temporal._rot(p0-REG['t'], -REG['alpha']), gq, pq)[0]
    places.append((f"registration NFA {REG['nfa']:.2g}, alpha {np.degrees(REG['alpha']):.0f} deg", cr))
    print('REG keys', {k: (v if np.isscalar(v) else np.asarray(v).shape) for k, v in REG.items()})
I = np.load(f'data/{w}/{v}_prior.npy').astype(float); R = np.load(f'data/{w}/{v}_recent.npy').astype(float)
A = dict(np.load(f'organiser_runs/round_2/outputs/{w}/{v}_prior.npz'))
print('answer keys', list(A.keys()))
fig, ax = plt.subplots(1, len(places)+1, figsize=(6*(len(places)+1), 6.4))


def show(a, J, c, p, h, title):
    hh = int(h/p); y0, y1, x0, x1 = int(max(c[0]-hh, 0)), int(min(c[0]+hh, J.shape[0])), int(max(c[1]-hh, 0)), int(min(c[1]+hh, J.shape[1]))
    S = J[y0:y1, x0:x1]; lo, hi = np.percentile(S[S > 0], [1, 99.8]) if (S > 0).any() else (0, 1)
    a.imshow(S, cmap='gray', vmin=lo, vmax=hi, extent=(x0, x1, y1, y0)); a.plot(c[1], c[0], '+', color='orange', ms=14)
    a.set_title(title, fontsize=9); return y0, y1, x0, x1


show(ax[0], R, (y, x), pr, half, f'{w} {v}_recent ({y:.0f},{x:.0f}) +-{half:.0f} mm')
for a, (nm, c) in zip(ax[1:], places):
    y0, y1, x0, x1 = show(a, I, c, pq, half, f'{v}_prior at ({c[0]:.0f},{c[1]:.0f}) by {nm}')
    for k in A:
        M = np.atleast_2d(A[k])
        if M.ndim == 2 and M.shape[1] == 3 and 'mc' in k:
            m = (M[:, 0] >= y0) & (M[:, 0] < y1) & (M[:, 1] >= x0) & (M[:, 1] < x1)
            a.scatter(M[m, 1], M[m, 0], s=60, facecolors='none', edgecolors='r', lw=0.7)
            print(nm, 'prior mc answers in window:', np.round(M[m], 1).tolist())
plt.tight_layout(); out = f'/tmp/M2/view/prior_{w}_{v}.jpg'; plt.savefig(out, dpi=85); print(out)
