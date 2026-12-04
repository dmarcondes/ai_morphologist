#!/usr/bin/env python3
"""At the test: score GMIC (women) and HDoGReg (§3 clusters as regions) on the 60 sealed women with regions.py.
Every kind of error is reported separately, never summed. Usage: score_networks_test.py gmic|hdogreg"""
import os, sys, json, csv, importlib.util
import numpy as np
from scipy import ndimage
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
from skimage.morphology import convex_hull_image
D = '/home/user/medical_data/cyprus/prepared/test'; N = '/home/user/medical_data/networks/runs'
s = importlib.util.spec_from_file_location('regions', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'scoring', 'regions.py'))
RG = importlib.util.module_from_spec(s); s.loader.exec_module(RG)
women = sorted(os.listdir(D)); truth = {}
for w in women:
    truth[w] = any(np.load(f'{D}/{w}/{v}_recent_target.npz')['region_mask'].any() for v in ('CC', 'MLO'))
pos = sum(truth.values()); neg = len(women) - pos
def clusters(mc, shape, ps):                      # a cluster: 3 or more calcifications linked within the radius of a 1 cm² disc
    lab = np.zeros(shape, np.int32); scores = []
    if len(mc) < 3: return lab, np.zeros(0)
    r = np.sqrt(100.0 / np.pi) / ps; tree = cKDTree(mc[:, :2]); pairs = tree.query_pairs(r, output_type='ndarray')
    n = len(mc); A = np.zeros((n, n), bool)
    if len(pairs): A[pairs[:, 0], pairs[:, 1]] = True
    k, comp = connected_components(A, directed=False)
    for c in range(k):
        idx = np.where(comp == c)[0]
        if len(idx) < 3: continue
        m = np.zeros(shape, bool); yy = np.clip(mc[idx, 0].round().astype(int), 0, shape[0]-1); xx = np.clip(mc[idx, 1].round().astype(int), 0, shape[1]-1)
        m[yy, xx] = True; m = convex_hull_image(m); m = ndimage.binary_dilation(m, iterations=max(1, int(round(1.0 / ps))))
        lab[m & (lab == 0)] = len(scores) + 1; scores.append(float(mc[idx, 2].mean()))
    return lab, np.array(scores)
which = sys.argv[1]
if which == 'gmic':
    sc = {}
    for r in csv.DictReader(open(f'{N}/gmic_test/out/predictions.csv')):
        w = r['image_index'].split('_')[0]; sc[w] = max(sc.get(w, 0.0), float(r['malignant_pred']))
    assert set(sc) == set(women), (len(sc), len(women))
    W = {w: {'truth': truth[w], 'score': sc[w]} for w in women}
    out = {'network': 'GMIC (5 models averaged)', 'women_auc': RG.auc(W),
           'women_missed_at_0.5': sum(1 for w in women if truth[w] and sc[w] < 0.5), 'of_women_with_region': pos,
           'women_false_at_0.5': sum(1 for w in women if not truth[w] and sc[w] >= 0.5), 'of_women_without': neg,
           'scores (truth, score)': sorted([(truth[w], round(sc[w], 4)) for w in women], key=lambda t: -t[1])}
else:
    recs = []
    for w in women:
        for v in ('CC', 'MLO'):
            meta = json.load(open(f'{D}/{w}/{v}_recent.json')); shape = (meta['rows'], meta['cols']); ps = meta['pixel_size_mm']
            mc = np.load(f'{N}/hdogreg_test/{w}/{v}_recent.npz')['mc']; lab, sc = clusters(mc, shape, ps)
            ref = np.load(f'{D}/{w}/{v}_recent_target.npz')['region_mask'].astype(bool)
            regs, rn = RG.match(lab, sc, ref, ps); recs.append({'woman': w, 'view': v, 'n_target': int(rn), 'regions': regs})
    e, W = RG.errors(recs, -np.inf)
    for d in W.values(): d['score'] = -1e9
    for r in recs:
        for s_, h in r['regions']: W[r['woman']]['score'] = max(W[r['woman']]['score'], s_)
    ts, sens, fpi = RG.froc(recs, len(recs))
    out = {'network': 'HDoGReg (INbreast weights), §3 clusters', 'target_regions_missed': e['regions_not_found'], 'of_target_regions': e['n_target_regions'],
           'false_regions': e['false_regions'], 'false_regions_per_recent_image': e['false_regions'] / len(recs),
           'women_missed': e['women_missed'], 'women_false': e['women_false'], 'women_auc': RG.auc(W),
           'froc_sensitivity_at (sensitivity, curve reaches rate)': {str(x): RG.sens_at(sens, fpi, x) for x in (0.05, 0.1, 0.1667, 0.25, 0.5, 1.0)}}
os.makedirs(f'{N}/score_test', exist_ok=True); json.dump(out, open(f'{N}/score_test/{which}.json', 'w'), indent=1, default=float)
print(json.dumps({k: v for k, v in out.items() if not k.startswith('scores')}, indent=1, default=float))
