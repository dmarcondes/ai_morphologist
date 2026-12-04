"""Part 1: leave-one-box-out predictive densities from the boxes alone -> /tmp/p2/pattern/part1.pkl"""
import sys; sys.path.insert(0, '/lab/reviews')
from P2_pattern_lib import *
import glob, pickle
from multiprocessing import Pool
SS = (0.10, 0.15, 0.20, 0.30); RINGS = {'ringA': (0.0, 0.12), 'ringB': (-0.15, 0.27)}
NC = 20
def one(fid):
    rng = np.random.default_rng(int(fid[1:]))
    b, c = load_target(fid)
    if len(b) < 6: return []
    C = np.column_stack([(b[:, 0] + b[:, 2]) / 2, (b[:, 1] + b[:, 3]) / 2])
    rows = []
    for j in range(len(C)):
        A = np.delete(C, j, 0)
        d0 = float(np.median(nn_dist_self(A)))
        Fr = Frame(A, d0)
        Rs = {k: Fr.ring_setup(*v) for k, v in RINGS.items()}
        Ls = {f'lat{s:.2f}': Fr.lat_setup(s) for s in SS}
        Ls.update({f'lat2_{s:.2f}': Fr.lat_setup(s, weighted=True) for s in SS})
        # query points: truth, uniform controls (outside core), p_ring(A) controls
        U = []
        while len(U) < NC:
            p = rng.uniform([0, 0], [H, W], size=(4 * NC, 2)); p = p[Fr.rho(p) >= Fr.core]; U.extend(p.tolist())
        U = np.array(U[:NC])
        w = Rs['ringA']['w']; k = rng.choice(len(w), NC, p=w / w.sum())
        Q = np.column_stack([GY[k], GX[k]]) + rng.uniform(-G / 2, G / 2, (NC, 2))
        w = Rs['ringB']['w']; k = rng.choice(len(w), NC, p=w / w.sum())
        Q2 = np.column_stack([GY[k], GX[k]]) + rng.uniform(-G / 2, G / 2, (NC, 2))
        P = np.vstack([C[j:j + 1], U, Q, Q2]); kind = np.array(['true'] + ['unif'] * NC + ['ringA'] * NC + ['ringB'] * NC)
        res = {kk: Fr.ln_ring(R, P) for kk, R in Rs.items()}
        res.update({kk: Fr.ln_lat(Lt, P) for kk, Lt in Ls.items()})
        rows.append(dict(fid=fid, j=j, sess=session(fid), cls=c[j][:2], d0=d0, n=len(A), kind=kind,
                         rho=Fr.rho(P), nsites=len(Ls['lat0.15']['S']) if Ls['lat0.15'] else 0, **res))
    return rows
def nn_dist_self(A):
    d = np.sqrt(((A[:, None] - A[None]) ** 2).sum(-1)); np.fill_diagonal(d, np.inf); return d.min(1)
if __name__ == '__main__':
    fids = sorted(os.path.basename(os.path.dirname(p)) for p in glob.glob(ROOT + '/data/f*/frame_target.npz'))
    with Pool(5) as pool: out = pool.map(one, fids)
    rows = [r for o in out for r in o]
    pickle.dump(rows, open('/tmp/p2/pattern/part1.pkl', 'wb')); print(len(rows))
