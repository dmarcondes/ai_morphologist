"""Is the rebuild the lab's composite set? (1) frame sets and kept boxes against the lab's caches
lab/work/r3/cache/base_{minefree,fewmine}.pkl (read-only); (2) candidate tables: the lab's staging candidates()
(lab/work/r3/model.py, its PARAMS, meta passed as in lab.build_set) on the rebuilt composites of a few frames vs the cached tables.
  python3 -B check_exact.py [n_frames]"""
import os
for k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[k] = '1'
import sys, json, pickle, importlib.util, numpy as np
from multiprocessing import Pool
R = '/lab_writer'; HERE = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location('lab_r3_model', os.path.join(R, 'lab/work/r3/model.py')); M = importlib.util.module_from_spec(sp); sp.loader.exec_module(M)
C = {st: pickle.load(open(os.path.join(R, 'lab/work/r3/cache/base_%s.pkl' % st), 'rb')) for st in ('minefree', 'fewmine')}
def comp(a):
    st, f = a; z = np.load(os.path.join(HERE, 'composites', st, f + '.npz')); T, names = M.candidates(z['rgb'], z['lwir'], dict(M.PARAMS), json.loads(str(z['meta'])))
    Tc = C[st]['T'][f]; same = T.shape == Tc.shape and np.allclose(T, Tc, rtol=0, atol=1e-9)
    return st, f, T.shape, Tc.shape, bool(same), float(np.abs(T - Tc).max()) if T.shape == Tc.shape else np.nan
if __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    for st in ('minefree', 'fewmine'):
        mine = sorted(x[:-4] for x in os.listdir(os.path.join(HERE, 'composites', st))); lab = sorted(C[st]['T'])
        print(st, 'rebuilt %d frames, lab cache %d, same set: %s' % (len(mine), len(lab), mine == lab))
        bad = 0
        for f in mine:
            z = np.load(os.path.join(HERE, 'composites', st, f + '.npz')); B, cl = C[st]['boxes'][f]
            ok = z['boxes'].shape == B.shape and np.array_equal(z['boxes'], B) and list(z['classes']) == list(cl)
            if st == 'fewmine': ok = ok and json.loads(str(z['info']))['kept'] == C[st]['info'][f]['kept']
            bad += not ok
        print('   frames whose kept boxes/classes differ from the lab cache: %d' % bad)
    idx = np.linspace(0, 1, n)
    jobs = [(st, sorted(C[st]['T'])[int(round(q * (len(C[st]['T']) - 1)))]) for st in ('minefree', 'fewmine') for q in idx]
    with Pool(3) as p:
        for r in p.map(comp, jobs): print('   candidates %s %s: rebuilt %s lab %s identical %s max|diff| %s' % r)
