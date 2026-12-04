# LOSO copy of writer/scripts/s10_eval.py: lib path made absolute and Pool(10) -> Pool(4) (process limit); nothing else changed.
"""Run an operator's model on the 217 training frames and count the three errors of PROBLEM.md.
usage: s10_eval.py <operator dir> <out dir> ['<json of PARAMS overrides>'] [transform]
Writes <out>/<id>.npz (mines = all objects with their scores, threshold), <out>/errors.csv, and prints the totals.
Overrides are merged into PARAMS (nested dictionaries merged key by key). transform: optional name of an input transformation
defined in lib/transforms.py (applied to the frame before the operator)."""
import os, sys, json
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[v] = '1'
import numpy as np, csv, time
sys.path.insert(0, '/lab_writer/writer/scripts/lib'); from common import *
from multiprocessing import Pool
opdir, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]); OV = json.loads(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3] else {}
TR = sys.argv[4] if len(sys.argv) > 4 else None

def merge(P, ov):
    P = dict(P)
    for k, v in ov.items(): P[k] = merge(P[k], v) if isinstance(v, dict) and isinstance(P.get(k), dict) else v
    return P

def one(f):
    M = load_model(opdir); P = merge(M.PARAMS, OV); u = load(f); rgb, lw = u['rgb'], u['lwir']
    if TR:
        import transforms; rgb, lw = getattr(transforms, TR)(rgb, lw)
    t0 = time.time()
    try: res = M.detect(rgb, lw, P)
    except Exception as e: res = np.zeros((0, 3)); print(f, 'EXCEPTION', repr(e), flush=True)
    if TR and hasattr(transforms, TR + '_back') and len(res): res = getattr(transforms, TR + '_back')(res)
    dt = time.time() - t0; thr = float(P['threshold']); np.savez(os.path.join(out, f + '.npz'), mines=res, threshold=thr)
    return (f, u['meta']['time_of_day']) + errors(u['boxes'], u['classes'], res, thr) + (int((res[:, 2] >= thr).sum()), round(dt, 2))

if __name__ == '__main__':
    os.makedirs(out, exist_ok=True)
    with Pool(4) as p: R = p.map(one, FRAMES, chunksize=1)
    with open(os.path.join(out, 'errors.csv'), 'w') as fh:
        w = csv.writer(fh); w.writerow(['frame', 'tod', 'ap_missed', 'at_missed', 'false', 'answers', 'time_s']); w.writerows(R)
    E = np.array([r[2:5] for r in R]); tod = np.array([r[1] for r in R])
    print('AP not found %d | AT not found %d | answer points that found no mine %d | frames without an answer %d' % (*E.sum(0), sum(r[5] == 0 for r in R)))
    for s in ('morning', 'noon', 'afternoon'): print('   %-9s %3d | %3d | %3d' % (s, *E[tod == s].sum(0)))
