"""R4 checks: (1) with c1(w) = min(w, 5) and the 4096-bin ranks of model.py, work/r3/stats/modelR.py reproduces the
delivered V (max abs difference over all radii and pixels); (2) seconds per frame of the delivered statistics, of the
new V (c1 weights, exact ranks) and of V + En; (3) frame.json time_of_day agrees with the lab's sessions.
Frames: every 20th dev frame (11 frames). Output: work/r3/tables/modelR_check.txt"""
import os
for _k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[_k] = '1'
import sys, json, time, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import lab
R = lab.load_module(os.path.join(lab.ROOT, 'work/r3/stats/modelR.py'), 'r3stats_modelR')
M = lab.model(); P = lab.params(); L = []
bad = [f for f in lab.FIDS if json.load(open(os.path.join(lab.ROOT, 'data', f, 'frame.json')))['time_of_day'] != lab.session(f)]
L.append('frames whose frame.json time_of_day differs from the lab session: %d %s' % (len(bad), bad[:10]))
cap = [lambda w: np.minimum(w, 5.0)] * 2; ts = []; tv = []; te = []; dmax = 0.0; rel = 0.0
for f in lab.FIDS[::20]:
    d = os.path.join(lab.ROOT, 'data', f); rgb = np.load(d + '/rgb.npy'); lw = np.load(d + '/lwir.npy')
    M.statistics(rgb, lw, P)   # warm the kernel cache
    t = time.time(); V0 = M.statistics(rgb, lw, P)['V']; ts.append(time.time() - t)
    V1 = R.visible(M, rgb, P, cap, rank='bin4096')[0]; dd = float(np.abs(V1 - V0).max()); dmax = max(dmax, dd); rel = max(rel, dd / float(np.abs(V0).max()))
    t = time.time(); R.visible(M, rgb, P, R._fns('c1', 'all')); tv.append(time.time() - t)
    t = time.time(); R.visible(M, rgb, P, R._fns('c1', 'all'), R._fns('ec0', 'all')); te.append(time.time() - t)
    L.append('%s: max |V(modelR, c1=min(w,5), 4096-bin ranks) - V(model.statistics)| = %.2e' % (f, dd))
L.append('over %d frames: max abs difference %.2e (relative to max |V| %.2e)' % (len(ts), dmax, rel))
L.append('seconds per frame (one process, median): model.statistics (V + Th) %.2f; new V alone (exact ranks, c1) %.2f; new V + En %.2f' % (np.median(ts), np.median(tv), np.median(te)))
open(os.path.join(lab.ROOT, 'work/r3/tables/modelR_check.txt'), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
