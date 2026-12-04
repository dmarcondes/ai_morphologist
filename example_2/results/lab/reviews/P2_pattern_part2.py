"""Part 2: operator's own anchors -> /tmp/p2/pattern/part2.pkl (per-object arrays per applied frame)"""
import sys; sys.dont_write_bytecode = True
sys.path.insert(0, '/lab/reviews')
from P2_pattern_lib import *
import importlib.util, pickle
from multiprocessing import Pool
spec = importlib.util.spec_from_file_location('labmodel', ROOT + '/operators/final/model.py')
M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
LP = M.PARAMS['layout']
SS = (0.15, 0.20)
F, Lb = load_lab()
def one(fid):
    f = F[fid]; y = f['y'].astype(float); x = f['x'].astype(float); Ls = f['L_sensor']; L = f['L']
    d0 = f['d0']
    if d0 is None or not np.isfinite(d0) or d0 <= 0: return fid, None
    A = np.nonzero(Ls >= 0)[0]; P = np.column_stack([y, x]); PA = P[A]
    d0chk = M._spacing_unit(PA, LP)
    sensor = Ls >= 0
    e1 = M._spacing_evidence(y, x, A, d0, (H, W), LP, sensor)
    n = len(y); out = dict(d0=d0, d0chk=d0chk, nA=len(A), e_sp=L - Ls, e_ring1=e1, anchor=sensor,
                           hull=np.full(n, np.nan), perp=np.full(n, np.nan), rho=np.full(n, np.nan))
    for s in SS: out[f'e_lat{s:.2f}'] = np.full(n, np.nan)
    non = np.nonzero(~sensor)[0]
    Fr = Frame(PA, d0)
    for s in SS:
        Lt = Fr.lat_setup(s); out[f'e_lat{s:.2f}'][non] = Fr.ln_lat(Lt, P[non])
    out['hull'][non] = hull_dist(PA, P[non]) / d0; out['perp'][non] = perp(PA, P[non]) / d0
    out['rho'][non] = Fr.rho(P[non])
    for jj, i in enumerate(A):
        B = np.delete(PA, jj, 0); Fb = Frame(B, d0)
        for s in SS:
            Lt = Fb.lat_setup(s); out[f'e_lat{s:.2f}'][i] = Fb.ln_lat(Lt, P[i:i + 1])[0]
        out['hull'][i] = hull_dist(B, P[i:i + 1])[0] / d0; out['perp'][i] = perp(B, P[i:i + 1])[0] / d0
        out['rho'][i] = Fb.rho(P[i:i + 1])[0]
    return fid, out
if __name__ == '__main__':
    with Pool(4) as pool: res = dict(pool.map(one, sorted(F)))
    pickle.dump(res, open('/tmp/p2/pattern/part2.pkl', 'wb'))
    print(sum(v is not None for v in res.values()), 'applied frames')
