"""Reviewer E2 sensitivity, FIELD_EDGE extra (asked by Reviewer E): answers within 6 mm of the array border, base vs FIELD_EDGE.

python3 -P -B E2_sens_fieldedge.py  -> /tmp/reviewE2/sens/FIELD_EDGE/border.json (+ printed summary)
For every woman and image (4 per woman): calcification answers (mc rows with score >= mc_threshold) and answer regions
(label score >= region_threshold, centroid) of base lying within 6 mm of the array border (min(y, x, H-1-y, W-1-x) * px <= 6).
Removed = absent from FIELD_EDGE (calcification: no FIELD_EDGE answer within 1 px; region: no FIELD_EDGE answer centroid within
1 mm). Added = the converse. 'On paint' = the target mc_mask has a painted pixel within 6 px (Chebyshev box) of the point.
Also: does the w13 CC_recent false region at (3089, 56) disappear."""
import json, sys, numpy as np
sys.path.insert(0, '/lab/reviews')
import importlib.util
sp = importlib.util.spec_from_file_location('E2score', '/lab/reviews/E2_sens_score.py')
S = importlib.util.module_from_spec(sp); sp.loader.exec_module(S)
L = '/lab'; ROOT = '/tmp/reviewE2/sens'
IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']; W = ['w%02d' % i for i in range(1, 39)]


def calcs(f):
    o = np.load(f); mc = np.asarray(o['mc'], float)
    return mc[mc[:, 2] >= float(o['mc_threshold'])] if mc.size else np.zeros((0, 3))


out = dict(calc_removed=[], calc_added=[], region_removed=[], region_added=[], n_base_calc_border=0, n_base_region_border=0)
for w in W:
    for im in IM:
        px = json.load(open(f'{L}/data/{w}/{im}.json'))['pixel_size_mm']
        t = np.load(f'{L}/data/{w}/{im}_target.npz'); paint = t['mc_mask']; H, Wd = paint.shape
        edge = lambda y, x: min(y, x, H-1-y, Wd-1-x)*px
        def onpaint(y, x):
            y, x = int(round(y)), int(round(x))
            return bool(paint[max(y-6, 0):y+7, max(x-6, 0):x+7].any())
        A = {v: calcs(f'{ROOT}/{v}/outputs/{w}/{im}.npz') for v in ('base', 'FIELD_EDGE')}
        R = {v: (S.regions(f'{ROOT}/{v}/outputs/{w}/{im}.npz') or []) for v in ('base', 'FIELD_EDGE')}
        for a, b, key in (('base', 'FIELD_EDGE', 'removed'), ('FIELD_EDGE', 'base', 'added')):
            for y, x, s in A[a]:
                if edge(y, x) > 6: continue
                if a == 'base': out['n_base_calc_border'] += 1
                if not len(A[b]) or np.hypot(A[b][:, 0]-y, A[b][:, 1]-x).min() > 1.0:
                    out['calc_' + key].append(dict(woman=w, image=im, y=round(y, 1), x=round(x, 1), score=round(s, 2), edge_mm=round(edge(y, x), 2), on_paint=onpaint(y, x)))
            for r in R[a]:
                if edge(r['cy'], r['cx']) > 6: continue
                if a == 'base': out['n_base_region_border'] += 1
                if not any(np.hypot(q['cy']-r['cy'], q['cx']-r['cx'])*px <= 1.0 for q in R[b]):
                    out['region_' + key].append(dict(woman=w, image=im, cy=round(r['cy'], 1), cx=round(r['cx'], 1), score=round(r['score'], 3),
                                                     edge_mm=round(edge(r['cy'], r['cx']), 2), on_paint=onpaint(r['cy'], r['cx'])))
w13 = lambda v: [r for r in (S.regions(f'{ROOT}/{v}/outputs/w13/CC_recent.npz') or []) if np.hypot(r['cy']-3089, r['cx']-56)*0.07 <= 2.0]
out['w13_CC_recent_near_3089_56'] = dict(base=w13('base'), FIELD_EDGE=w13('FIELD_EDGE'))
summ = {k: (len(v) if isinstance(v, list) else v) for k, v in out.items() if k != 'w13_CC_recent_near_3089_56'}
for k in ('calc_removed', 'calc_added', 'region_removed', 'region_added'):
    summ[k + '_on_paint'] = sum(d['on_paint'] for d in out[k])
out['summary'] = summ
json.dump(out, open(f'{ROOT}/FIELD_EDGE/border.json', 'w'), indent=1, default=float)
print(json.dumps(summ)); print('w13:', out['w13_CC_recent_near_3089_56'])
print('regions removed:', out['region_removed']); print('regions added:', out['region_added'])
