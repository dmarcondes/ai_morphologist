"""Reproduce the organiser's region matching (round_2) and write the case list to reviews/S_results/r2_cases.json (adapted from match.py)."""
import sys, json, os
sys.dont_write_bytecode = True
import numpy as np
from scipy import ndimage as ndi

LAB = '/lab'
OUT = LAB+'/reviews/S_results'


def match_image(w, view):
    t = np.load(f'{LAB}/data/{w}/{view}_recent_target.npz')
    o = np.load(f'{LAB}/organiser_runs/round_2/outputs/{w}/{view}_recent.npz')
    px = json.load(open(f'{LAB}/data/{w}/{view}_recent.json'))['pixel_size_mm']
    tl, nt = ndi.label(t['region_mask'])
    lab = o['region_labels']; sc = o['region_scores']; thr = float(o['region_threshold'])
    ks = [k for k in range(1, len(sc)+1) if sc[k-1] >= thr]
    tcent = ndi.center_of_mass(np.ones_like(tl), tl, range(1, nt+1)) if nt else []
    acent = ndi.center_of_mass(np.ones_like(lab), lab, ks) if ks else []
    # distance (mm) from each answer centroid to each target component
    dists = []
    if nt:
        edts = [ndi.distance_transform_edt(tl != j) for j in range(1, nt+1)]
    for c in acent:
        iy, ix = int(round(c[0])), int(round(c[1]))
        dists.append([edts[j][iy, ix]*px for j in range(nt)] if nt else [])
    cand = []
    for i, k in enumerate(ks):
        if nt:
            j = int(np.argmin(dists[i]))
            if dists[i][j] <= 2.0: cand.append((sc[k-1], i, j))
    found = {}; used = set()
    for s, i, j in sorted(cand, key=lambda z: -z[0]):
        if j in found: continue
        found[j] = i; used.add(i)
    cases = []
    for j in range(nt):
        kind = 'found' if j in found else 'missed'
        cy, cx = tcent[j]
        cases.append(dict(kind=kind, woman=w, view=view, cy=float(cy), cx=float(cx), target=j+1,
                          answer=int(ks[found[j]]) if j in found else None,
                          score=float(sc[ks[found[j]]-1]) if j in found else None))
    for i, k in enumerate(ks):
        if i not in used:
            cy, cx = acent[i]
            cases.append(dict(kind='false', woman=w, view=view, cy=float(cy), cx=float(cx), target=None,
                              answer=int(k), score=float(sc[k-1])))
    return cases


if __name__ == '__main__':
    women = sorted(d for d in os.listdir(f'{LAB}/data') if d.startswith('w'))
    allc = []
    for w in women:
        for v in ('CC', 'MLO'):
            allc += match_image(w, v)
    # numbering i per (kind, woman, view)
    cnt = {}
    for c in allc:
        key = (c['kind'], c['woman'], c['view']); cnt[key] = cnt.get(key, 0)+1; c['i'] = cnt[key]
    from collections import Counter
    print(Counter(c['kind'] for c in allc))
    for kind in ('missed', 'false'):
        print(kind, [(c['woman'], c['view'], round(c['score'], 2) if c['score'] is not None else None) for c in allc if c['kind'] == kind])
    # compare with organiser csv
    import csv
    rows = list(csv.DictReader(open(f'{LAB}/organiser_runs/round_2/errors_by_woman.csv')))
    bad = 0
    for r in rows:
        w = r['woman']
        nt = sum(1 for c in allc if c['woman'] == w and c['kind'] in ('found', 'missed'))
        nm = sum(1 for c in allc if c['woman'] == w and c['kind'] == 'missed')
        nf = sum(1 for c in allc if c['woman'] == w and c['kind'] == 'false')
        if (nt, nm, nf) != (int(r['target_regions']), int(r['target_regions_not_found']), int(r['false_regions'])):
            bad += 1; print('MISMATCH', w, (nt, nm, nf), r)
    print('mismatching women:', bad)
    os.makedirs(OUT, exist_ok=True)
    json.dump(allc, open(f'{OUT}/r2_cases.json', 'w'), indent=1)
