"""Anatomy of the errors of a run of s04: for every target, where in the operator it is lost; for every answer point,
what it is. usage: s06_anatomy.py <run dir>. Writes <run dir>/targets.csv, <run dir>/points.csv and prints tables.
Target stages: found_sensor (found, object answered by the sensors, L_sensor >= 0), found_spacing (found, L_sensor < 0),
no_candidate (no candidate within the tolerance of the box), absorbed (candidates there, but none founds an object:
they belong to objects founded outside the box), silent (an object is founded there, L_sensor < 0 and L < 0),
demoted (object there with L_sensor >= 0 and L < 0), taken (object there with L >= 0 but the point was given to another box).
Points (score >= threshold): hit; duplicate (within tolerance of a box found by a better point); near (within 10 px of a box);
far."""
import numpy as np, pickle, csv, sys, os, collections
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'lib')); from common import *
run = sys.argv[1]; TR = []; PR = []
for f in FRAMES:
    d = pickle.load(open(os.path.join(run, f + '.pkl'), 'rb')); b, c = targets(f); tod = json.load(open(os.path.join(DATA, f, 'frame.json')))['time_of_day']
    m = d['mines']; ans = m[m[:, 2] >= 0]; found, used, tgt = match(b, ans); T = d['T']; Lc = d['Lc']; Ls = d['L_sensor']
    for j in range(len(b)):
        size = float(np.sqrt((b[j, 2] - b[j, 0] + 1) * (b[j, 3] - b[j, 1] + 1)))
        dc = box_dist(b[j:j + 1].repeat(len(T), 0), T[:, 0], T[:, 1]) <= 2 if len(T) else np.zeros(0, bool)
        do = box_dist(b[j:j + 1].repeat(len(m), 0), m[:, 0], m[:, 1]) <= 2 if len(m) else np.zeros(0, bool)
        border = float(min(b[j, 0], b[j, 1], 511 - b[j, 2], 639 - b[j, 3]))
        if found[j]:
            i = np.nonzero(tgt == j)[0][0]; stage = 'found_sensor' if Ls[i] >= 0 else 'found_spacing'; L = m[i, 2]; ls = Ls[i]
        elif not dc.any(): stage = 'no_candidate'; L = ls = np.nan
        elif not do.any(): stage = 'absorbed'; L = ls = np.nan
        else:
            i = np.nonzero(do)[0][np.argmax(m[do, 2])]; L = m[i, 2]; ls = Ls[i]
            stage = 'taken' if L >= 0 else ('demoted' if Ls[np.nonzero(do)[0]].max() >= 0 else 'silent')
        bestc = float(Lc[dc].max()) if dc.any() else np.nan
        # readings of the best candidates in the box: max evidence per sensor
        uV = float(d['U'][dc, 0].max()) if dc.any() else np.nan; uT = float(d['U'][dc, 1].max()) if dc.any() else np.nan
        TR.append(dict(frame=f, tod=tod, cls=c[j], size=round(size, 1), border=border, stage=stage, L=L, L_sensor=ls, best_Lc=bestc, uV=uV, uT=uT, n_cand=int(dc.sum())))
    fb = b[found] if found.any() else np.zeros((0, 4))
    for i in range(len(ans)):
        dd = box_dist(b, ans[i, 0], ans[i, 1]) if len(b) else np.array([np.inf])
        kind = 'hit' if used[i] else ('duplicate' if dd.min() <= 2 else ('near' if dd.min() <= 10 else 'far'))
        PR.append(dict(frame=f, tod=tod, y=ans[i, 0], x=ans[i, 1], L=ans[i, 2], L_sensor=Ls[i], r=d['r'][i], kind=kind, dbox=float(dd.min()),
                       border=float(min(ans[i, 0], ans[i, 1], 511 - ans[i, 0], 639 - ans[i, 1]))))
for name, R in (('targets', TR), ('points', PR)):
    w = csv.DictWriter(open(os.path.join(run, name + '.csv'), 'w'), fieldnames=list(R[0])); w.writeheader(); w.writerows(R)
def tab(R, rowkey, colkey):
    rows = sorted(set(rowkey(r) for r in R)); cols = sorted(set(colkey(r) for r in R)); C = collections.Counter((rowkey(r), colkey(r)) for r in R)
    print(' ' * 22 + ''.join('%14s' % c for c in cols) + '%8s' % 'all')
    for r_ in rows: print('%-22s' % str(r_) + ''.join('%14d' % C[(r_, c)] for c in cols) + '%8d' % sum(C[(r_, c)] for c in cols))
print('TARGETS: stage by class'); tab(TR, lambda r: r['stage'], lambda r: r['cls'])
print('TARGETS: stage by time of day'); tab(TR, lambda r: r['stage'], lambda r: r['tod'])
sz = lambda r: ('ap ' if r['cls'].startswith('ap') else 'at ') + ('<10' if r['size'] < 10 else '10-15' if r['size'] < 15 else '15-22' if r['size'] < 22 else '22-32' if r['size'] < 32 else '>=32')
print('TARGETS: size class by stage'); tab(TR, sz, lambda r: r['stage'])
print('TARGETS touching the border (box within 2 px of the frame edge): stage'); tab([r for r in TR if r['border'] <= 2], lambda r: r['stage'], lambda r: r['cls'][:2])
print('POINTS: kind by time of day'); tab(PR, lambda r: r['kind'], lambda r: r['tod'])
print('POINTS: kind by origin'); tab(PR, lambda r: r['kind'], lambda r: 'sensor' if r['L_sensor'] >= 0 else 'spacing')
