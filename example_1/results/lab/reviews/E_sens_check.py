"""Reviewer E, sensitivity study: baseline check.
(a) region_labels / region_scores of E's cached-grains baseline (/tmp/reviewE/sens/out/<run>) vs the organiser's outputs;
(b) E's scoring (same function as E_sens_run.py) applied to the organiser's outputs vs errors_by_woman.csv;
(c) E's baseline result json vs errors_by_woman.csv.
Usage: python E_sens_check.py [RUN=baseline]"""
import os, sys, json, glob, csv
import numpy as np
from scipy import ndimage as ndi

LAB = '/lab'; ORG = f'{LAB}/organiser_runs/round_1'
run = 'baseline'
for a in sys.argv[1:]:
    k, v = a.split('='); run = v if k == 'RUN' else run


def targets(w, im):
    t = np.load(f'{LAB}/data/{w}/{im}_target.npz')['region_mask']
    lab, n = ndi.label(t, structure=np.ones((3, 3)))
    return [np.argwhere(lab == i+1) for i in range(n)]


def score_image(lab, scores, thr, comps, px):          # identical to E_sens_run.py
    ks = [k for k in range(len(scores)) if scores[k] >= thr]
    assign = {}; false = []
    for k in ks:
        yx = np.argwhere(lab == k+1)
        if len(yx) == 0: false.append((k, None, None)); continue
        c = yx.mean(0)
        if comps:
            ds = [float(np.sqrt(((cp-c)**2).sum(1)).min())*px for cp in comps]
            j = int(np.argmin(ds))
            if ds[j] <= 2.0: assign.setdefault(j, []).append(k); continue
        false.append((k, float(c[0]), float(c[1])))
    found = [False]*len(comps)
    for j, lst in assign.items():
        lst = sorted(lst, key=lambda k: -scores[k]); found[j] = True
        false += [(k, None, None) for k in lst[1:]]
    return found, false, len(ks)


org = {r['woman']: r for r in csv.DictReader(open(f'{ORG}/errors_by_woman.csv'))}
mine = json.load(open(f'/tmp/reviewE/sens/res/{run}.json'))['women']
lab_diff = 0; max_sd = 0.0; nimg = 0; bad = []
tot = dict(missed=0, false=0, wm=0, wf=0); okw = 0
for w in sorted(org):
    nm = nf = 0; diag = False; has = False
    for f in sorted(glob.glob(f'{ORG}/outputs/{w}/*.npz')):
        im = os.path.basename(f)[:-4]; meta = json.load(open(f'{LAB}/data/{w}/{im}.json'))
        z = np.load(f); zm = np.load(f'/tmp/reviewE/sens/out/{run}/{w}_{im}.npz'); nimg += 1
        if not np.array_equal(z['region_labels'], zm['region_labels']): lab_diff += 1; bad.append(f'{w} {im} labels')
        if len(z['region_scores']) != len(zm['region_scores']): bad.append(f'{w} {im} nscores'); continue
        if len(z['region_scores']): max_sd = max(max_sd, float(np.abs(z['region_scores']-zm['region_scores']).max()))
        if meta['round'] != 'recent': continue
        comps = targets(w, im); has |= bool(comps)
        found, false, nans = score_image(z['region_labels'], np.asarray(z['region_scores']), float(z['region_threshold']), comps, meta['pixel_size_mm'])
        nm += sum(not x for x in found); nf += len(false); diag |= nans > 0
    r = org[w]
    e_org = (int(r['target_regions_not_found']), int(r['false_regions']), r['woman_missed'] == 'True', r['woman_false'] == 'True')
    e_my_on_org = (nm, nf, has and not diag, (not has) and diag)
    m = mine[w]; e_mine = (len(m['missed']), len(m['false']), m['woman_missed'], m['woman_false'])
    if e_org == e_my_on_org == e_mine: okw += 1
    else: bad.append(f'{w} organiser {e_org} my-scoring-of-organiser {e_my_on_org} my-baseline {e_mine}')
    tot['missed'] += nm; tot['false'] += nf; tot['wm'] += has and not diag; tot['wf'] += (not has) and diag
print(f'images compared: {nimg}; region_labels differing: {lab_diff}; max |score diff|: {max_sd:.3g}')
print(f'women with identical errors (organiser csv = my scoring of organiser outputs = my baseline): {okw}/{len(org)}')
print('my scoring of the organiser outputs, totals:', tot)
for b in bad: print('DIFF', b)
