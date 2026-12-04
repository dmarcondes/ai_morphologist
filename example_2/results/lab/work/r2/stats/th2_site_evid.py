"""th2 diagnostic (evaluation only): thermal group evidence u_T (and visible u_V) of the target object of each box of
selected physical sites, per run (from fit.pkl: res[f]['U'], lab[f] == 2 = best object in a box). Box -> site by
layout_tools.box_sites. usage: python3 work/r2/stats/th2_site_evid.py RUN [RUN ...]"""
import sys, pickle, numpy as np
sys.path.insert(0, 'work/r2/layout'); import layout_tools as lt
SITES = {215: 'noon:15 ap_metal', 112: 'morning:12 ap_plastic', 110: 'morning:10 at_metal', 106: 'morning:6 at_plastic', 207: 'noon:7 at_metal', 217: 'noon:17 at_metal'}
def site_of_targets(f, res, lab):
    t = np.load('data/%s/frame_target.npz' % f, allow_pickle=True); B = t['boxes'].reshape(-1, 4); bs = lt.box_sites(f) if lt.registered(f) else None
    out = []
    if bs is None: return out
    idx = np.nonzero(lab == 2)[0]
    for j in idx:
        y, x = res['y'][j], res['x'][j]
        for i, b in enumerate(B):
            if b[0] - 2 <= y <= b[2] + 2 and b[1] - 2 <= x <= b[3] + 2: out.append((int(bs[i]), j)); break
    return out
print('| run | ' + ' | '.join(SITES.values()) + ' |'); print('|---|' + '---|' * len(SITES))
for run in sys.argv[1:]:
    D = pickle.load(open('work/r2/runs/%s/fit.pkl' % run, 'rb')); res = D['res']; lab = D['lab']; acc = {s: [] for s in SITES}
    for f in sorted(res):
        for s, j in site_of_targets(f, res[f], lab[f]):
            if s in acc: acc[s].append((res[f]['U'][j, 1], res[f]['U'][j, 0], res[f]['L'][j]))
    cells = []
    for s in SITES:
        A = np.array(acc[s]) if acc[s] else np.zeros((0, 3))
        cells.append('n %d: u_T med %.2f, >3: %d, L>=0: %d' % (len(A), np.median(A[:, 0]) if len(A) else np.nan, (A[:, 0] > 3).sum(), (A[:, 2] >= 0).sum()))
    print('| %s | %s |' % (run, ' | '.join(cells)))
