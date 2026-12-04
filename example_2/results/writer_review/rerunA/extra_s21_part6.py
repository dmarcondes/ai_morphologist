"""Extra count for the review (not one of the writer's scripts). Re-derives s21 part (6) from a run of s04:
answer points (score >= 0) that found no box, split by label (lib/labels.py), and
 - how many lie in frames with registered == 0 in writer/work/layout_export/frames.csv (no layout),
 - for the points labelled 'on an unboxed site' (label 2): the `kind` (sites.csv) of the site that labels.py matched first,
   and whether any matching site has a kind other than 'boxed'.
usage (cwd = mirror root): python3 -B extra_s21_part6.py writer/work/run_w2"""
import sys, os, csv, pickle, collections
import numpy as np
M = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(M, 'writer', 'scripts', 'lib'))
from common import FRAMES, targets, match, ROOT
from labels import label
run = sys.argv[1]
reg = {r['frame']: int(float(r['registered'])) for r in csv.DictReader(open(os.path.join(ROOT, 'writer/work/layout_export/frames.csv')))}
# the same site filter as labels.py, keeping the kind
S = {}
for r in csv.DictReader(open(os.path.join(ROOT, 'writer/work/layout_export/sites.csv'))):
    if r['kind'] == 'removed_r3' or int(float(r['boxed'])) != 0: continue
    y, x = float(r['y']), float(r['x'])
    if not (0 <= y < 512 and 0 <= x < 640): continue
    try: sz = float(r['exp_half_px'])
    except Exception: sz = 6.0
    S.setdefault(r['frame'], []).append((y, x, sz if np.isfinite(sz) else 6.0, r['kind'], r['site']))
kinds_all = collections.Counter(k for v in S.values() for (_, _, _, k, _) in v)
n = 0; by_lab = collections.Counter(); unreg = collections.Counter(); first_kind = collections.Counter(); any_nonboxed = 0; rows = []
for f in FRAMES:
    d = pickle.load(open(os.path.join(run, f + '.pkl'), 'rb')); b, c = targets(f); m = d['mines']
    ans = m[m[:, 2] >= 0]; found, used, _ = match(b, ans); la = label(f, b, ans[:, 0], ans[:, 1])
    for i in np.nonzero(~used)[0]:
        n += 1; by_lab[int(la[i])] += 1
        if reg.get(f, 0) == 0: unreg[int(la[i])] += 1
        if la[i] == 2:
            hits = [(k, s) for (sy, sx, sz, k, s) in S.get(f, []) if np.hypot(sy - ans[i, 0], sx - ans[i, 1]) <= max(6.0, sz)]
            first_kind[hits[0][0]] += 1; any_nonboxed += int(any(k != 'boxed' for k, _ in hits))
            rows.append((f, round(float(ans[i, 0]), 1), round(float(ans[i, 1]), 1), ';'.join('%s:%s' % (k, s) for k, s in hits)))
print('run', run)
print('kinds of the unboxed site views that labels.py uses (all frames):', dict(kinds_all))
print('answer points that found no box: %d; label 0 (no site) %d, label 1 (on a box: duplicates) %d, label 2 (unboxed site) %d' % (n, by_lab[0], by_lab[1], by_lab[2]))
print('of these, in frames with registered == 0 (no layout): %d (label 0: %d, label 2: %d)' % (sum(unreg.values()), unreg[0], unreg[2]))
print('frames with registered == 0:', sum(1 for v in reg.values() if v == 0))
print('points on an unboxed site (label 2): %d; kind of the first matching site: %s; with any matching site of kind != boxed: %d' % (by_lab[2], dict(first_kind), any_nonboxed))
print('label-2 points whose matching sites are of kind != boxed:')
for r in rows:
    if any(not h.startswith('boxed:') for h in r[3].split(';')): print('  ', r)
