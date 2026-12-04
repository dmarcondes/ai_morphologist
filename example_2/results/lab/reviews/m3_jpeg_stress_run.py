"""Reviewer M r3, JPEG task 3 (compute): R4 stress row under vis_jpeg on FIDS[::3] (73 frames).
 (a) lab staging: lab.run(str_vis_jpeg_cap, cfg_g_base) and lab.run(str_vis_jpeg_R, cfg_g_mR) (in memory; caches read only)
     the cfg pairing is the one whose 'as given' row reproduces r4_stress.txt (runs g_base / g_mR on FIDS[::3]: 32/20/47, 33/25/45)
 (b) cache check: staging candidates recomputed on f0001 (and f0103) JPEG-40 with weights cap / R vs the str_ caches
 (c) delivered operator: model.detect(jpeg40(rgb), lwir, PARAMS, True) on the 73 frames (3 processes)
 -> /tmp/revM3/jpeg/stress.pkl"""
import os, sys, pickle, time
for k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[k] = '1'
import numpy as np, multiprocessing as mp
ROOT = '/lab'; OUT = '/tmp/revM3/jpeg'
sys.path.insert(0, ROOT + '/work/r3'); import lab
TS = lab.load_module(ROOT + '/work/r2/tests/testsets.py', 'm3j_testsets')
M = lab.load_module(ROOT + '/operators/final/model.py', 'm3j_final_model')
F3 = lab.FIDS[::3]
def det(f):
    t = time.time(); rgb, lw, B, cl, info = TS.make('vis_jpeg', f)
    out, inf = M.detect(rgb, lw, M.PARAMS, True)
    keep = {k: inf[k] for k in ('T', 'Lc', 'par', 'decider', 'pos', 'r', 'L_sensor')}
    return f, out, keep, time.time() - t
if __name__ == '__main__':
    R = {}
    cfgB = pickle.load(open(ROOT + '/work/r3/cache/cfg_g_base.pkl', 'rb')); cfgR = pickle.load(open(ROOT + '/work/r3/cache/cfg_g_mR.pkl', 'rb'))
    for name, cache, cfg in (('cap', 'str_vis_jpeg_cap', cfgB), ('R', 'str_vis_jpeg_R', cfgR)):
        C = lab.load_cache(cache); res = lab.run(C, cfg, nproc=3, keep=True, fids=sorted(C['T']))
        _, E = lab.errors_set(res, C); print(name, E.sum(0), flush=True); R['lab_' + name] = res
    chk = {}
    for f in ('f0001', 'f0103'):
        rgb, lw, B, cl, info = TS.make('vis_jpeg', f)
        for name, over in (('cap', {}), ('R', {'weights': 'R'})):
            T, _ = lab.model().candidates(rgb, lw, lab.params(over)); C = lab.load_cache('str_vis_jpeg_' + name)
            chk[(f, name)] = (T.shape == C['T'][f].shape and bool(np.allclose(T, C['T'][f], atol=1e-4)), T.shape, C['T'][f].shape)
    print('cache check', chk, flush=True); R['chk'] = chk
    t0 = time.time()
    with mp.get_context('fork').Pool(3) as p: D = p.map(det, F3, chunksize=1)
    R['final'] = {f: dict(out=o, **k, secs=s) for f, o, k, s in D}; print('delivered done %.0f s' % (time.time() - t0), flush=True)
    pickle.dump(R, open(OUT + '/stress.pkl', 'wb'))
