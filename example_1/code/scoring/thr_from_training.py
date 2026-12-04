#!/usr/bin/env python3
"""GMIC and HDoGReg thresholds set on the 38 training women (highest threshold missing no training woman
with a lesion), then errors on the 60 sealed women at that threshold, every kind separate. Usage: thr_from_training.py gmic|hdogreg"""
import os, sys, json, csv, importlib.util
import numpy as np
from scipy import ndimage
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
from skimage.morphology import convex_hull_image
N = '/home/user/medical_data/networks/runs'; TR = '/lab/data'; TE = '/home/user/medical_data/cyprus/prepared/test'
s = importlib.util.spec_from_file_location('regions', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'regions.py'))
RG = importlib.util.module_from_spec(s); s.loader.exec_module(RG)
sys.argv_saved = sys.argv; which = sys.argv[1]
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'networks', 'gmic_hdogreg', 'score_networks_test.py')).read()
ns = {}; exec(src[src.index('def clusters'):src.index('which = sys.argv[1]')], {**globals(), 'np': np}, ns); clusters = ns['clusters']
def truth(D, w): return any(np.load(f'{D}/{w}/{v}_recent_target.npz')['region_mask'].any() for v in ('CC', 'MLO'))
def gmic_scores(path):
    sc = {}
    for r in csv.DictReader(open(path)):
        w = r['image_index'].split('_')[0]; sc[w] = max(sc.get(w, 0.0), float(r['malignant_pred']))
    return sc
def hdog_recs(D, R):
    recs = []
    for w in sorted(os.listdir(D)):
        if not all(os.path.exists(f'{R}/{w}/{v}_recent.npz') for v in ('CC', 'MLO')): continue   # not yet run (training negatives)
        for v in ('CC', 'MLO'):
            meta = json.load(open(f'{D}/{w}/{v}_recent.json')); shape = (meta['rows'], meta['cols']); ps = meta['pixel_size_mm']
            mc = np.load(f'{R}/{w}/{v}_recent.npz')['mc']; lab, sc = clusters(mc, shape, ps)
            ref = np.load(f'{D}/{w}/{v}_recent_target.npz')['region_mask'].astype(bool)
            regs, rn = RG.match(lab, sc, ref, ps); recs.append({'woman': w, 'view': v, 'n_target': int(rn), 'regions': regs})
    return recs
def wscore(recs):
    W = {}
    for r in recs:
        d = W.setdefault(r['woman'], {'truth': False, 'score': -np.inf}); d['truth'] |= r['n_target'] > 0
        for s_, h in r['regions']: d['score'] = max(d['score'], s_)
    return W
out = {'rule': 'highest threshold missing no training woman with a lesion'}
if which == 'gmic':
    tr = gmic_scores(f'{N}/gmic_train/out/predictions.csv'); te = gmic_scores(f'{N}/gmic_test/out/predictions.csv')
    trT = {w: truth(TR, w) for w in tr}; teT = {w: truth(TE, w) for w in te}
    t = min(tr[w] for w in tr if trT[w]); out['threshold'] = t
    for name, sc, T in (('training', tr, trT), ('test', te, teT)):
        out[name] = {'women_missed': sum(1 for w in sc if T[w] and sc[w] < t), 'of_with': sum(T.values()),
                     'women_false': sum(1 for w in sc if not T[w] and sc[w] >= t), 'of_without': len(sc) - sum(T.values())}
    out['training_auc'] = RG.auc({w: {'truth': trT[w], 'score': tr[w]} for w in tr})
else:
    rtr = hdog_recs(TR, f'{N}/hdogreg_train'); rte = hdog_recs(TE, f'{N}/hdogreg_test')
    out['training_women_scored'] = len({r['woman'] for r in rtr})
    Wtr = wscore(rtr); catchable = [d['score'] for d in Wtr.values() if d['truth'] and np.isfinite(d['score'])]
    out['training_women_with_lesion_without_any_cluster'] = sorted(w for w, d in Wtr.items() if d['truth'] and not np.isfinite(d['score']))
    t = min(catchable); out['threshold'] = t
    for name, recs in (('training', rtr), ('test', rte)):
        e, _ = RG.errors(recs, t); n_im = len(recs)
        out[name] = {'women_missed': e['women_missed'], 'of_with': e['n_women_with_region'], 'women_false': e['women_false'],
                     'of_without': e['n_women'] - e['n_women_with_region'], 'target_regions_missed': e['regions_not_found'],
                     'of_target_regions': e['n_target_regions'], 'false_regions_per_recent_image': e['false_regions'] / n_im}
    out['training_auc'] = RG.auc({w: {'truth': d['truth'], 'score': d['score'] if np.isfinite(d['score']) else -1e9} for w, d in Wtr.items()})
json.dump(out, open(f'{N}/score_test/{which}_trainthr.json', 'w'), indent=1, default=float); print(json.dumps(out, indent=1, default=float))
