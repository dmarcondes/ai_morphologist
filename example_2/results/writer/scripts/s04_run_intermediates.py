"""Run an operator's model on the 217 training frames keeping every intermediate.
usage: s04_run_intermediates.py <operator dir> <out dir> [nproc] ['<json of PARAMS overrides>']
Per frame, <out>/<id>.pkl: offset t, candidate table T (ordered), U, Lc, mixture parameters, objects (y, x, L, L_sensor, r),
d0, P1, the answer and the errors. <out>/summary.csv: errors per frame. Each frame runs in one thread."""
import os, sys
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[v] = '1'
import numpy as np, pickle, csv, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'lib')); from common import *
from multiprocessing import Pool
import json
opdir, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]); nproc = int(sys.argv[3]) if len(sys.argv) > 3 else 10; OV = json.loads(sys.argv[4]) if len(sys.argv) > 4 else {}

def one(f):
    M = load_model(opdir); P = dict(M.PARAMS, **OV); u = load(f); t0 = time.time()
    fields = M.statistics(u['rgb'], u['lwir'], P); t = M.registration(fields, P)
    fields['Th'] = M._translate(fields['Th'], t, int(P['register']['smax'])); T = M.peak_table(fields, P); names = list(fields)
    res, d = M.infer(T, names, u['rgb'].shape[:2], P, return_all=True); dt = time.time() - t0
    e = errors(u['boxes'], u['classes'], res, float(P['threshold']))
    d = dict(d, t=t, mines=res, err=e, time=dt, names=names)
    pickle.dump(d, open(os.path.join(out, f + '.pkl'), 'wb'))
    return f, e, t, dt, int((res[:, 2] >= P['threshold']).sum()), d.get('d0'), d.get('p_pattern')

if __name__ == '__main__':
    os.makedirs(out, exist_ok=True)
    with Pool(nproc) as p: R = p.map(one, FRAMES, chunksize=1)
    with open(os.path.join(out, 'summary.csv'), 'w') as fh:
        w = csv.writer(fh); w.writerow(['frame', 'ap_missed', 'at_missed', 'false', 'ty', 'tx', 'time_s', 'answers', 'd0', 'p_pattern'])
        for f, e, t, dt, na, d0, p1 in R: w.writerow([f, *e, t[0], t[1], round(dt, 2), na, '' if d0 is None else round(d0, 2), '' if p1 is None else round(p1, 4)])
    tot = np.sum([r[1] for r in R], 0); print('AP missed, AT missed, false:', tot, 'max time', max(r[3] for r in R))
