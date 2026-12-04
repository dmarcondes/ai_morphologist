"""Figure: examples of the errors of the writer's operator on the training frames, one per kind of failure, as crops of the two
images (visible above, thermal below, 72 px, the point or the box centre in the middle). Chosen by fixed rules from
<run>/targets.csv and <run>/points.csv (s06) so that the choice does not depend on taste: for each kind, the first frame in
order that satisfies the rule. usage: s41_failure_crops.py <run dir> ; writes writer/figs/failures.pdf and failures.txt"""
import numpy as np, csv, sys, os, pickle
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'lib')); from common import *; from labels import label
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
run = sys.argv[1]; T = list(csv.DictReader(open(os.path.join(run, 'targets.csv')))); Pt = list(csv.DictReader(open(os.path.join(run, 'points.csv'))))
fl = lambda r, k: float(r[k]) if r[k] not in ('', 'nan') else np.nan
def box_of(r):
    b, c = targets(r['frame']); sz = np.sqrt((b[:, 2] - b[:, 0] + 1) * (b[:, 3] - b[:, 1] + 1)); j = [i for i in range(len(b)) if c[i] == r['cls'] and abs(sz[i] - fl(r, 'size')) < 0.06 and abs(min(b[i, 0], b[i, 1], 511 - b[i, 2], 639 - b[i, 3]) - fl(r, 'border')) < 0.5][0]
    return (b[j, 0] + b[j, 2]) / 2, (b[j, 1] + b[j, 3]) / 2
cases = []
def first(name, rows, pos):
    for r in rows:
        try: y, x = pos(r)
        except Exception: continue
        cases.append((name, r['frame'], y, x, r)); return
missed = [r for r in T if r['stage'] in ('silent', 'demoted', 'absorbed', 'no_candidate')]
first('(a) AP below 10 px,\nthermal evidence 0', [r for r in missed if r['cls'].startswith('ap') and fl(r, 'size') < 10 and fl(r, 'uT') == 0 and fl(r, 'border') > 30], box_of)
first('(b) AT metal, morning,\nboth sensors weak', [r for r in missed if r['frame'] not in ('f0014', 'f0044', 'f0048') and r['cls'] == 'at_metal' and r['tod'] == 'morning' and fl(r, 'border') > 30 and fl(r, 'size') > 15], box_of)
first('(c) mine cut by\nthe frame', [r for r in missed if fl(r, 'border') <= 0 and fl(r, 'size') > 15], box_of)
first('(d) AT below 10 px\n(high flight)', [r for r in missed if r['cls'].startswith('at') and fl(r, 'size') < 10 and fl(r, 'border') > 30], box_of)
first('(e) answered by the sensors,\nremoved by the spacing law', [r for r in missed if r['stage'] == 'demoted' and fl(r, 'border') > 30], box_of)
fp = [r for r in Pt if r['kind'] != 'hit' and fl(r, 'border') > 36]
lab = {id(r): int(label(r['frame'], targets(r['frame'])[0], fl(r, 'y'), fl(r, 'x'))[0]) for r in fp}
pos = lambda r: (fl(r, 'y'), fl(r, 'x'))
first('(f) point on a mine of the\nlayout that has no box', [r for r in fp if lab[id(r)] == 2 and fl(r, 'L_sensor') >= 0], pos)
first('(g) point on no mine,\nanswered by the sensors', sorted([r for r in fp if lab[id(r)] == 0 and fl(r, 'L_sensor') >= 0], key=lambda r: -fl(r, 'L')), pos)
first('(h) point on no mine,\nadmitted by the spacing law', [r for r in fp if lab[id(r)] == 0 and fl(r, 'L_sensor') < 0 and r['tod'] == 'noon'], pos)
h = 36; fig, ax = plt.subplots(2, len(cases), figsize=(7.2, 2.35)); out = []
for i, (name, f, y, x, r) in enumerate(cases):
    u = load(f); yi, xi = int(round(y)), int(round(x))
    for j, im in enumerate((u['rgb'], u['lwir'])):
        pad = np.pad(im, ((h, h), (h, h), (0, 0)), constant_values=128); a = ax[j, i]; a.imshow(pad[yi:yi + 2 * h, xi:xi + 2 * h], interpolation='nearest'); a.axis('off')
        for b in u['boxes']: a.add_patch(plt.Rectangle((b[1] - xi + h - .5, b[0] - yi + h - .5), b[3] - b[1] + 1, b[2] - b[0] + 1, fill=False, ec='white', lw=.6))
        a.set_xlim(-.5, 2 * h - .5); a.set_ylim(2 * h - .5, -.5)
        if name[1] in 'fgh': a.plot([h], [h], '+', c='yellow', ms=6, mew=1)
    ax[0, i].set_title(name[:3] + ' ' + f, fontsize=6); out.append('%s | %s | y %.0f x %.0f | %s' % (name.replace('\n', ' '), f, y, x, {k: r[k] for k in r if k in ('cls', 'size', 'stage', 'L', 'L_sensor', 'uV', 'uT', 'kind')}))
plt.subplots_adjust(left=0.005, right=0.995, top=0.9, bottom=0.01, wspace=0.04, hspace=0.04); plt.savefig(os.path.join(ROOT, 'writer/figs/failures.pdf')); plt.savefig(os.path.join(ROOT, 'writer/work/failures.png'), dpi=130)
open(os.path.join(ROOT, 'writer/figs/failures.txt'), 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
