"""Rebuild the lab's composite sets 'minefree' and 'fewmine' by calling the lab's own deterministic builder
lab/work/r2/tests/testsets.py make(set, fid) (loaded by path, read-only; it writes nothing when make() is called).
Output: writer_review/minefree/composites/{minefree,fewmine}/<fid>.npz (rgb, lwir, boxes kept, classes kept,
original boxes/classes, info json).
  python3 -B build.py"""
import os
for k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[k] = '1'
import sys, json, importlib.util, numpy as np
from multiprocessing import Pool
R = '/lab_writer'; HERE = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location('lab_testsets', os.path.join(R, 'lab/work/r2/tests/testsets.py'))
TS = importlib.util.module_from_spec(sp); sp.loader.exec_module(TS)
assert TS.DATA == os.path.join(R, 'lab/data'), TS.DATA   # lab's own copy; verified identical to $R/data with diff -rq

def job(a):
    st, f = a
    rgb, lw, B, cl, info = TS.make(st, f)
    if rgb is None: return f, st, info.get('skipped')
    _, _, B0, C0, _ = TS.load(f)
    inf = {k: v for k, v in info.items() if k != 'meta'}
    np.savez_compressed(os.path.join(HERE, 'composites', st, f + '.npz'), rgb=rgb, lwir=lw, boxes=np.asarray(B, float).reshape(-1, 4),
                        classes=np.array([str(c) for c in cl]), boxes0=np.asarray(B0, float).reshape(-1, 4), classes0=C0,
                        info=json.dumps(inf), meta=json.dumps(info['meta']))
    return f, st, None

if __name__ == '__main__':
    jobs = [(st, f) for st in ('minefree', 'fewmine') for f in TS.all_fids()]
    with Pool(3) as p: res = p.map(job, jobs, chunksize=2)
    for st in ('minefree', 'fewmine'):
        ok = [r for r in res if r[1] == st and r[2] is None]; sk = [r for r in res if r[1] == st and r[2] is not None]
        print(st, 'built', len(ok), 'skipped', len(sk)); from collections import Counter; print('   skip reasons', Counter(r[2] if 'no source' not in str(r[2]) else 'no source rectangle' for r in sk))
