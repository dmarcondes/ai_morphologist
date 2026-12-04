"""Reviewer S, round 3: how reliable is the box-based t* (th3_shift_oracle.pkl)? Recomputed on the delivered Th field
(copy in /tmp/S3/reg/op) from subsets of the boxes: AT boxes only vs AP boxes only (frames with >= 3 of each), and the
two halves of the boxes (even / odd index, frames with >= 6 boxes); plus the margin of the peak of the oracle surface
(best sum minus the best sum farther than 2 px from it, relative to the best).
python3 reviews/S3_reg_oracle_check.py -> /tmp/S3/reg/oracle_check.pkl and printed summary"""
import os
for k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[k] = '1'
import sys, pickle, importlib.util, numpy as np, multiprocessing as mp
D = '/lab'; SM = 10; FIDS = ['f%04d' % i for i in range(1, 218)]
sp = importlib.util.spec_from_file_location('s3reg_model', '/tmp/S3/reg/op/model.py'); M = importlib.util.module_from_spec(sp); sp.loader.exec_module(M)
S = np.arange(-SM, SM + 1); DD = np.hypot(*np.meshgrid(S, S, indexing='ij'))
def surface(G, B):
    R = M.PARAMS['radii']; cy = np.round((B[:, 0] + B[:, 2]) / 2).astype(int); cx = np.round((B[:, 1] + B[:, 3]) / 2).astype(int)
    hs = 0.5 * np.sqrt((B[:, 2] - B[:, 0] + 1) * (B[:, 3] - B[:, 1] + 1)); E = np.zeros((2 * SM + 1,) * 2)
    for y, x, h in zip(cy, cx, hs):
        rs = np.nonzero((R >= h / 1.6) & (R <= h * 1.6))[0]
        if len(rs) == 0: rs = np.array([np.argmin(np.abs(np.log(R / h)))])
        E += np.pad(G[rs].max(0), SM, mode='constant')[y:y + 2 * SM + 1, x:x + 2 * SM + 1]
    return np.where(DD <= SM, E, -np.inf)
def best(E):
    o = np.lexsort((DD.ravel(), -E.ravel()))[0]; a, b = np.unravel_index(o, E.shape); t = (int(S[a]), int(S[b]))
    far = np.hypot(S[:, None] - t[0], S[None, :] - t[1]) > 2; m = (E.max() - E[far].max()) / max(E.max(), 1e-9); return t, float(m)
def job(f):
    d = f'{D}/data/{f}/'; t = np.load(d + 'frame_target.npz', allow_pickle=True); B = t['boxes'].astype(float).reshape(-1, 4)
    C = np.array([str(c) for c in t['classes']]); ap = np.char.startswith(C, 'ap'); out = dict(n=len(B), nap=int(ap.sum()))
    if len(B) < 3: return f, out
    G = M.statistics(np.load(d + 'rgb.npy'), np.load(d + 'lwir.npy'))['Th']
    out['all'] = best(surface(G, B))
    if ap.sum() >= 3 and (~ap).sum() >= 3: out['ap'] = best(surface(G, B[ap])); out['at'] = best(surface(G, B[~ap]))
    if len(B) >= 6: out['h0'] = best(surface(G, B[0::2])); out['h1'] = best(surface(G, B[1::2]))
    return f, out
if __name__ == '__main__':
    with mp.get_context('fork').Pool(6) as p: R = dict(p.map(job, FIDS, chunksize=2))
    pickle.dump(R, open('/tmp/S3/reg/oracle_check.pkl', 'wb'))
    sys.path.insert(0, D + '/work/r3/layout'); import layout_tools as lt
    O = pickle.load(open(D + '/work/r3/cache/th3_shift_oracle.pkl', 'rb'))
    dist = lambda a, b: float(np.hypot(a[0] - b[0], a[1] - b[1]))
    ok = [f for f in FIDS if 'all' in R[f]]; print('t* reproduced from all boxes:', sum(R[f]['all'][0] == tuple(O[f]) for f in ok), '/', len(ok))
    for s, lo, hi in [('morning', 1, 75), ('noon', 76, 158), ('afternoon', 159, 217), ('all', 1, 217)]:
        ii = [f for f in ok if lo <= int(f[1:]) <= hi]
        a = [dist(R[f]['ap'][0], R[f]['at'][0]) for f in ii if 'ap' in R[f]]; h = [dist(R[f]['h0'][0], R[f]['h1'][0]) for f in ii if 'h0' in R[f]]
        mg = [R[f]['all'][1] for f in ii]
        print('%-9s AP-only vs AT-only t*: within 2 px %d/%d (median dist %.1f) | half vs half: within 2 px %d/%d (median %.1f) | peak margin median %.3f, < 0.02 in %d/%d' % (
            s, sum(np.array(a) <= 2), len(a), np.median(a) if a else np.nan, sum(np.array(h) <= 2), len(h), np.median(h) if h else np.nan, np.median(mg), sum(np.array(mg) < 0.02), len(mg)))
    at = np.array([lt.frame_at_size(f) for f in ok]); hh = [f for f in ok if 'h0' in R[f]]
    for nm, sel in [('AT size < median', lambda f: lt.frame_at_size(f) < np.median(at)), ('AT size >= median', lambda f: lt.frame_at_size(f) >= np.median(at))]:
        h = [dist(R[f]['h0'][0], R[f]['h1'][0]) for f in hh if sel(f)]; a = [dist(R[f]['ap'][0], R[f]['at'][0]) for f in ok if 'ap' in R[f] and sel(f)]
        print('%-18s (median AT %.1f px) half vs half within 2 px %d/%d; AP-only vs AT-only within 2 px %d/%d' % (nm, np.median(at), sum(np.array(h) <= 2), len(h), sum(np.array(a) <= 2), len(a)))
