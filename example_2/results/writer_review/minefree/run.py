"""Run operator variants on the rebuilt composites / original frames.
  python3 -B run.py SET VARIANT [VARIANT ...]     SET in minefree | fewmine | orig (orig = the original frames with <= 3 boxes)
Variants: V0 lab final operator (lab/operators/final/model.py, its PARAMS); V1 writer as delivered; V2 writer mu_integrated=False;
V3 writer ring_border='reflect'; V4 both. Output: out/<SET>_<VARIANT>/<fid>.npz (all rows of detect(), threshold)."""
import os
for k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[k] = '1'
import sys, json, time, numpy as np
from multiprocessing import Pool
R = '/lab_writer'; HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(R, 'writer/scripts/lib')); import common
VAR = {'V0': (os.path.join(R, 'lab/operators/final'), {}),
       'V1': (os.path.join(R, 'writer/operator'), {}),
       'V2': (os.path.join(R, 'writer/operator'), {'mu_integrated': False}),
       'V3': (os.path.join(R, 'writer/operator'), {'ring_border': 'reflect'}),
       'V4': (os.path.join(R, 'writer/operator'), {'mu_integrated': False, 'ring_border': 'reflect'})}

def merge(P, ov):   # as writer/scripts/s10_eval.py
    P = dict(P)
    for k, v in ov.items(): P[k] = merge(P[k], v) if isinstance(v, dict) and isinstance(P.get(k), dict) else v
    return P

def frames(st):
    if st == 'orig': return [f for f in common.FRAMES if len(common.targets(f)[0]) <= 3]
    d = os.path.join(HERE, 'composites', st); return sorted(x[:-4] for x in os.listdir(d))

def job(a):
    st, v, f = a; od = os.path.join(HERE, 'out', '%s_%s' % (st, v)); fn = os.path.join(od, f + '.npz')
    if os.path.exists(fn): return f, 0.0
    opdir, ov = VAR[v]; M = common.load_model(opdir); P = merge(M.PARAMS, ov)
    if st == 'orig': u = common.load(f); rgb, lw = u['rgb'], u['lwir']
    else: z = np.load(os.path.join(HERE, 'composites', st, f + '.npz')); rgb, lw = z['rgb'], z['lwir']
    t0 = time.time()
    try: res = np.asarray(M.detect(rgb, lw, P))
    except Exception as e: res = np.zeros((0, 3)); print(st, v, f, 'EXCEPTION', repr(e), flush=True)
    np.savez(fn, mines=res, threshold=float(P['threshold'])); return f, time.time() - t0

if __name__ == '__main__':
    st = sys.argv[1]; jobs = []
    for v in sys.argv[2:]:
        os.makedirs(os.path.join(HERE, 'out', '%s_%s' % (st, v)), exist_ok=True); jobs += [(st, v, f) for f in frames(st)]
    t = time.time()
    with Pool(3) as p: r = p.map(job, jobs, chunksize=1)
    print(st, sys.argv[2:], len(jobs), 'jobs, %.0f s wall, %.1f s per frame' % (time.time() - t, np.mean([x[1] for x in r])))
