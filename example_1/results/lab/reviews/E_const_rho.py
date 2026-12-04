# E_const_rho.py (evidence referee): rho = 1 mm (report 2.9, time11.py part (1): "half of the excess of matched distances within 1 mm").
# Re-implements part (1) (strong particles S >= smin, shift t = q - i for recent i and prior q within 15 mm, residual of the other strong
# recent particles within 8 mm of i to the nearest other prior particle; chance = area-proportional level fitted on [2, 3) mm) and varies
# smin, the neighbourhood, the chance window and the bin width. Reads only; prints.
import sys, pickle, numpy as np
from scipy.spatial import cKDTree
LAB = '/lab'
sys.path.insert(0, '/tmp/reviewE/constants/run/work/lab')
from geom import nipple
SA = pickle.load(open(f'{LAB}/work/gr7_SA_KsigD.pkl', 'rb')); W = [f'w{i:02d}' for i in range(1, 39)]
PT = {}
for w in W:
    for im in ('CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior'):
        z = np.load(f'{LAB}/work/gr7/{w}_{im}.npz'); o = z['o']; S, al = SA[(w, im)]; q = float(z['q']); px = float(z['px']); off = z['off'].astype(float)
        nip, side = nipple(z['d'] > 0, q); g = al & (S >= -3)
        PT[(w, im)] = (((o[g][:, :2]-off+0.5)*px-nip)*np.array([1, side]), S[g])


def residuals(smin, nbr=8.0, tol=15.0):
    res = []
    for w in W:
        for v in ('CC', 'MLO'):
            Xr, Sr = PT[(w, v+'_recent')]; Xp, Sp = PT[(w, v+'_prior')]; Xr = Xr[Sr >= smin]; Xp = Xp[Sp >= smin]
            if len(Xr) < 2 or len(Xp) < 2: continue
            tp = cKDTree(Xp); tr = cKDTree(Xr)
            for i, qs in enumerate(tp.query_ball_point(Xr, tol)):
                nb = [j for j in tr.query_ball_point(Xr[i], nbr) if j != i]
                if not nb: continue
                for q in qs:
                    t = Xp[q]-Xr[i]; d, idx = tp.query(Xr[nb]+t, k=2); res += list(np.where(idx[:, 0] == q, d[:, 1], d[:, 0]))
    return np.array(res)


def half(res, win=(2.0, 3.0), bw=0.25, top=2.0, level=0.5):
    edges = np.arange(0, max(win[1], top)+1e-9, bw); h = np.histogram(res, edges)[0]; ar = np.pi*(edges[1:]**2-edges[:-1]**2)
    sel = (edges[:-1] >= win[0]-1e-9) & (edges[1:] <= win[1]+1e-9); base = h[sel].sum()/ar[sel].sum(); ex = h-base*ar
    cum = np.cumsum(np.where(edges[1:] <= top+1e-9, ex, 0)); tot = cum[np.searchsorted(edges[1:], top-1e-9)]
    frac = cum/tot; j = int(np.argmax(frac >= level)); return edges[1:][j], frac, edges, tot


R6 = residuals(6.0)
r, frac, edges, tot = half(R6)
print(f'reproduction (smin 6, 8 mm, chance on [2,3), bins 0.25, excess summed to 2 mm): n {len(R6)}, excess total {tot:.1f}')
print('   cumulative fraction', ' '.join(f'{e:.2f}:{f:.2f}' for e, f in zip(edges[1:], frac) if e <= 2.0), '| first bin with >= 0.5:', r)
print('variants: radius at which half (and 80 %, 90 %) of the excess is reached')
for smin in (6.0, float(np.log(12)), 9.0):
    R = R6 if smin == 6.0 else residuals(smin)
    for win, top in (((2.0, 3.0), 2.0), ((2.5, 3.5), 2.5), ((3.0, 4.0), 3.0), ((1.75, 3.0), 1.75)):
        for bw in (0.25, 0.5):
            out = [half(R, win, bw, top, l)[0] for l in (0.5, 0.8, 0.9)]
            print(f'   smin {smin:4.2f} n {len(R):5d} chance {win} excess to {top} bins {bw}: 50 % {out[0]:.2f}  80 % {out[1]:.2f}  90 % {out[2]:.2f} mm')
rng = np.random.default_rng(5)
# bootstrap over residuals is not independent; bootstrap over (woman, view) blocks
blk = []
for w in W:
    b = []
    for v in ('CC', 'MLO'):
        Xr, Sr = PT[(w, v+'_recent')]; Xp, Sp = PT[(w, v+'_prior')]; Xr = Xr[Sr >= 6]; Xp = Xp[Sp >= 6]
        if len(Xr) < 2 or len(Xp) < 2: continue
        tp = cKDTree(Xp); tr = cKDTree(Xr)
        for i, qs in enumerate(tp.query_ball_point(Xr, 15.0)):
            nb = [j for j in tr.query_ball_point(Xr[i], 8.0) if j != i]
            if not nb: continue
            for q in qs:
                t = Xp[q]-Xr[i]; d, idx = tp.query(Xr[nb]+t, k=2); b += list(np.where(idx[:, 0] == q, d[:, 1], d[:, 0]))
    blk.append(np.array(b))
bs = []
for _ in range(2000):
    ws = rng.integers(0, 38, 38); x = np.concatenate([blk[i] for i in ws])
    try: bs.append(half(x)[0])
    except Exception: pass
bs = np.array(bs); print(f'bootstrap over women (2000): half-excess radius median {np.median(bs):.2f}, 90 % interval [{np.percentile(bs, 5):.2f}, {np.percentile(bs, 95):.2f}] mm')
