# Reviewer M, round 1. oct5_one.py <operator_dir> <out.pkl> [--cache] w:image ...
# Loads <operator_dir>/operator.py exactly as harness.py does and runs analyse() on the listed images (grains recomputed with
# <operator_dir>/detect.py, or taken from /tmp/reviewM/cache with --cache, as harness.py without --detect).
# Also records, per grain, why it is not a particle: pre (S >= SMIN), killer of merge_octaves (-1 = none), res (resolution
# criterion), host column / host index of the absorption (-1 = none). Output: pickle dict (w, image) -> dict.
import sys, os, time, pickle, json, importlib.util
import numpy as np
from scipy.spatial import cKDTree
LAB = '/lab'; CACHE = '/tmp/reviewM/cache'
opdir, outp = sys.argv[1], sys.argv[2]; use_cache = '--cache' in sys.argv; items = [a for a in sys.argv[3:] if ':' in a]
sys.path.insert(0, opdir)
spec = importlib.util.spec_from_file_location('op_under_test', os.path.join(opdir, 'operator.py'))
op = importlib.util.module_from_spec(spec); spec.loader.exec_module(op)
import particles as P, detect as D


def why(o, S):
    """replica of particles.particles (same='res', cross='sig') that records the absorbing rule."""
    n = len(o); pre = S >= P.SMIN; killer = np.full(n, -1); idx = np.nonzero(pre)[0]
    y, x, f = o[:, 0], o[:, 1], 2.0**o[:, 2]
    tr = cKDTree(np.c_[y[idx], x[idx]]) if len(idx) else None; rmax = P.RAD_MERGE*f[idx].max() if len(idx) else 0
    for i in idx[np.argsort(-S[pre])]:
        if killer[i] >= 0: continue
        for j in idx[tr.query_ball_point([y[i], x[i]], rmax)]:
            if j != i and killer[j] < 0 and o[j, 2] != o[i, 2] and np.hypot(y[i]-y[j], x[i]-x[j]) <= P.RAD_MERGE*max(f[i], f[j]):
                killer[j] = i
    res = o[:, D.C['dyn']] < o[:, D.C['W']]/2
    hcol = np.full(n, -1); hidx = np.full(n, -1)
    for c in [c for c in D.COLS if c[0] == 'h' and c != 'h0']:
        h = o[:, D.C[c]].astype(int)
        ab = (h >= 0) & (S[h] >= S) & (S[h] >= P.S_OBJ) & (o[h, D.C['leak']] == 0) & (hcol < 0)
        hcol[ab] = int(c[1]); hidx[ab] = h[ab]
    return dict(pre=pre, killer=killer, res=res, hcol=hcol, hidx=hidx, alive=pre & (killer < 0) & ~res & (hcol < 0))


out = {}
for it in items:
    w, im = it.split(':'); c = pickle.load(open(f'{CACHE}/{w}_{im}.pkl', 'rb')); t0 = time.time()
    if use_cache:
        op.grains = lambda a, px=0.07, _c=c: (_c['o'], _c['geo']); r = op.analyse(None, c['px'])
    else:
        r = op.analyse(np.load(f'{LAB}/data/{w}/{im}.npy'), c['px'])
    r['time'] = time.time()-t0; o = r['o']
    S0, fits = P.score(o); r['S0'] = S0; r['fits'] = fits; r['why'] = why(o, S0)
    assert np.array_equal(r['why']['alive'], r['alive']), 'replica of particles() disagrees'
    r['N_OCT'] = D.N_OCT; r['MC_THRESHOLD'] = op.MC_THRESHOLD; r['COLS'] = list(D.COLS)
    out[(w, im)] = r; print(it, f'{r["time"]:.1f}s', len(o), 'grains', flush=True)
pickle.dump(out, open(outp, 'wb'))
