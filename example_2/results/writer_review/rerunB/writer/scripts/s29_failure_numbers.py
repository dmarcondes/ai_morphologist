"""Numbers for the section on failures, from a run of s04 of the writer's operator.
(1) sensors only (score = sensor log-odds, no spacing law); (2) frames with at most 3 boxes; (3) false points by radius of the
object and label; (4) boxes by distance to the border; (5) frames by size of their AT boxes (height); (6) small boxes: evidence;
(7) boxes not found whose score is close to the threshold. usage: s29_failure_numbers.py <run dir>"""
import numpy as np, pickle, sys, os, csv
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'lib')); from common import *; from labels import label
run = sys.argv[1]; S = np.zeros(3, int); few = np.zeros(3, int); nfew = 0; fewb = np.zeros(2, int); FR = []; H = {}
for f in FRAMES:
    d = pickle.load(open(os.path.join(run, f + '.pkl'), 'rb')); b, c = targets(f); m = d['mines']; ap = np.array([x.startswith('ap') for x in c])
    S += errors(b, c, np.column_stack([m[:, :2], d['L_sensor']]), 0.0); e = errors(b, c, m, 0.0)
    if len(b) <= 3: few += e; nfew += 1; fewb += [ap.sum(), (~ap).sum()]
    ans = m[:, 2] >= 0; found, used, _ = match(b, m[ans]); lab = label(f, b, m[ans][:, 0], m[ans][:, 1]); r = d['r'][ans]
    FR += [(r[i], lab[i]) for i in range(len(r)) if not used[i]]
    sz = np.sqrt((b[:, 2] - b[:, 0] + 1) * (b[:, 3] - b[:, 1] + 1)); at = sz[~ap]; cls = 'no AT box' if len(at) == 0 else ('<13' if np.median(at) < 13 else '13-20' if np.median(at) < 20 else '20-32' if np.median(at) < 32 else '>=32')
    h = H.setdefault(cls, np.zeros(6, int)); h += [1, ap.sum(), (~ap).sum(), e[0], e[1], e[2]]
print('(1) sensors only, no spacing law: %d | %d | %d' % tuple(S))
print('(2) frames with at most 3 boxes: %d, with %d AP and %d AT boxes: errors %d | %d | %d' % (nfew, fewb[0], fewb[1], *few))
FR = np.array(FR); big = FR[:, 0] >= 14.9
print('(3) false points: %d; of radius >= 14.9 px (largest band): %d, of which on a site without a box %d; of radius < 3.5 px: %d' % (len(FR), big.sum(), (big & (FR[:, 1] == 2)).sum(), (FR[:, 0] < 3.5).sum()))
print('(5) frames by median size of their AT boxes (px): frames, AP boxes, AT boxes, AP not found, AT not found, false points')
for k in ('<13', '13-20', '20-32', '>=32', 'no AT box'):
    if k in H: print('    %-10s %s' % (k, ' '.join('%5d' % x for x in H[k])))
T = list(csv.DictReader(open(os.path.join(run, 'targets.csv')))); miss = [r for r in T if not r['stage'].startswith('found')]
L = np.array([float(r['L']) if r['L'] not in ('', 'nan') else np.nan for r in miss]); uV = np.array([float(r['uV']) for r in miss]); uT = np.array([float(r['uT']) for r in miss])
print('(7) boxes not found: %d; final log-odds within 1 nat of the threshold: %d; thermal evidence exactly 0: %d; visible evidence >= 7 nats with thermal 0: %d' % (len(miss), (L > -1).sum(), (uT == 0).sum(), ((uV >= 7) & (uT == 0)).sum()))
