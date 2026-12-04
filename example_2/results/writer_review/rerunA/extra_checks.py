"""Extra arithmetic checks for the review (not a writer script): errors by session from the s04 summaries; false points
by distance to the border from points.csv (s06); share of pixels in the 8 px border strip; median AT size of f0194/f0195."""
import csv, collections, sys, os, json
import numpy as np
sys.path.insert(0, 'writer/scripts/lib'); from common import targets, FRAMES, DATA
tod = {f: json.load(open(os.path.join(DATA, f, 'frame.json')))['time_of_day'] for f in FRAMES}
for run in ('run_lab_final', 'run_w2'):
    E = collections.defaultdict(lambda: np.zeros(3, int))
    for r in csv.DictReader(open('writer/work/%s/summary.csv' % run)):
        e = np.array([int(r['ap_missed']), int(r['at_missed']), int(r['false'])]); E[tod[r['frame']]] += e; E['all'] += e
    print(run, {k: tuple(v) for k, v in E.items()})
P = [r for r in csv.DictReader(open('writer/work/run_w2/points.csv')) if r['kind'] != 'hit']
b = np.array([float(r['border']) for r in P])
print('false points', len(P), 'border < 8:', (b < 8).sum(), '<= 8:', (b <= 8).sum(), '< 9:', (b < 9).sum())
H, W = 512, 640
print('share of pixels with border distance < 8: %.4f ; <= 8: %.4f' % (1 - (H - 16) * (W - 16) / (H * W), 1 - (H - 18) * (W - 18) / (H * W)))
for f in ('f0194', 'f0195'):
    bx, c = targets(f); sz = np.sqrt((bx[:, 2] - bx[:, 0] + 1) * (bx[:, 3] - bx[:, 1] + 1)); at = np.array([x.startswith('at') for x in c])
    print(f, 'boxes', len(bx), 'AT', at.sum(), 'median AT size %.1f' % np.median(sz[at]))
at_med = []
for f in FRAMES:
    bx, c = targets(f); sz = np.sqrt((bx[:, 2] - bx[:, 0] + 1) * (bx[:, 3] - bx[:, 1] + 1)); at = np.array([x.startswith('at') for x in c])
    if at.any(): at_med.append((np.median(sz[at]), f))
print('15 frames with the smallest median AT size:', [(f, round(s, 1)) for s, f in sorted(at_med)[:15]])
# AT boxes by session (for F2 denominators 579/483/302)
n = collections.Counter()
for f in FRAMES:
    bx, c = targets(f); n[tod[f]] += sum(x.startswith('at') for x in c)
print('AT boxes by session', dict(n))
