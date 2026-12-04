"""E2: organiser outputs vs the lab's own runs (work/r2/runs/{final_r2,stage1}/dev.npz and full.pkl), and the lab's
evaluator (work/lib/evalmines.py, square tolerance) vs E2's (Euclidean) across thresholds.
python3 -I reviews/E2_repro_compare.py (from the lab root) -> /tmp/revE2/compare.txt"""
import os, sys, glob, pickle, importlib.util
import numpy as np
sys.path.insert(0, os.path.join(os.getcwd(), 'reviews'))
from E2_repro_eval import load_frame, triple, OUT

sp = importlib.util.spec_from_file_location('lab_evalmines', 'work/lib/evalmines.py'); EV = importlib.util.module_from_spec(sp); sp.loader.exec_module(EV)
fids = sorted(os.path.basename(f)[:-4] for f in glob.glob(os.path.join(OUT, '*.npz')))
L = []
for run in ['final_r2', 'stage1']:
    dev = np.load('work/r2/runs/%s/dev.npz' % run); full = pickle.load(open('work/r2/runs/%s/full.pkl' % run, 'rb'))
    n_same_rows = n_same_ans = n_same_thr = n_full = 0; bad = []
    maxdiff = 0.0
    for f in fids:
        o = np.load(os.path.join(OUT, f + '.npz')); m = o['mines']; thr = float(o['threshold'])
        d = dev[f]; t = float(dev[f + '_thr'])
        same = m.shape == d.shape and np.array_equal(m, d)
        if m.shape == d.shape: maxdiff = max(maxdiff, float(np.abs(m - d).max()) if len(m) else 0.0)
        n_same_rows += same; n_same_thr += (thr == t)
        a1 = m[m[:, 2] >= thr]; a2 = d[d[:, 2] >= t]
        n_same_ans += a1.shape == a2.shape and np.array_equal(a1, a2)
        fr = full[f]; fm = np.column_stack([fr['y'], fr['x'], fr['L']])
        n_full += fm.shape == m.shape and np.array_equal(fm, m)
        if not same: bad.append(f)
    L.append('%s: frames with bit-identical full row lists %d/217, identical answers %d/217, identical threshold %d/217, '
             'full.pkl rows identical %d/217, max |diff| where shapes agree %.3g, differing: %s' % (run, n_same_rows, n_same_ans, n_same_thr, n_full, maxdiff, bad[:10]))
L.append('lab evaluator (square tol) vs E2 (Euclidean), organiser outputs, all frames: thr  lab AP/AT/false   E2 AP/AT/false')
for th in [-2, -1, -0.5, 0, 0.5, 1, 2]:
    a = np.zeros(3, int); b = np.zeros(3, int)
    for f in fids:
        mines, thr, boxes, cls, tod = load_frame(f)
        c = EV.count(mines, th, boxes, cls); a += (c['ap_miss'], c['at_miss'], c['fa'])
        b += triple(mines, th, boxes, cls)[:3]
    L.append('  %5.1f  %s  %s' % (th, a, b))
txt = '\n'.join(L); open('/tmp/revE2/compare.txt', 'w').write(txt + '\n'); print(txt)
