"""E2_const: which prior did run c8_A use, and does c10_P reproduce from cache o3 + prior_c8_A + its flags?
Re-fits frames of cache o3 with m3.fit_cand (read-only import; run with python3 -B) and compares the stored L.
python3 -B reviews/E2_const_prior_id.py [every] -> /tmp/revE2/const/prior_id.txt"""
import os, sys, pickle, numpy as np
for k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[k] = '1'
sys.dont_write_bytecode = True
sys.path.insert(0, 'work/r2/pipe'); import m3
every = int(sys.argv[1]) if len(sys.argv) > 1 else 12
C = pickle.load(open('work/r2/cache/o3.pkl', 'rb')); objs = C['objs']; fids = sorted(objs)[::every]
pri = {'none': None}
for nm in ['c4_A1L2', 'c6_A', 'c8_A', 'c1_wb', 'c1_pk']:
    pri[nm] = pickle.load(open('work/r2/cache/prior_%s.pkl' % nm, 'rb'))
out = []
for run in ['c8_A', 'c8_P', 'c10_P']:
    D = pickle.load(open('work/r2/runs/%s/fit.pkl' % run, 'rb')); P = D['P']; res = D['res']
    for nm, pr in pri.items():
        mx = 0.0; ncnt = 0
        for f in fids:
            r = m3.fit_cand(objs[f], P, pr, None, 1, True)
            if len(r['L']) != len(res[f]['L']): ncnt += 1; mx = np.inf; continue
            mx = max(mx, float(np.abs(r['L'] - res[f]['L']).max()), float(np.abs(r['cand']['U'] - res[f]['cand']['U']).max()))
        out.append('%s refit with prior %-8s on %d frames: max |dL|,|dU| = %.3g  (frames with different object count: %d)' % (run, nm, len(fids), mx, ncnt))
        print(out[-1], flush=True)
open('/tmp/revE2/const/prior_id.txt', 'w').write('\n'.join(out) + '\n')
