"""List of units to measure (Reviewer P round 2, vessel construction): every answered operator
region on the 152 images and every target region component on the recent images, with the
matching rule of PROBLEM.md (centroid inside or within 2 mm; nearest target; one-to-one,
highest score first).  Writes /tmp/p2/vessel/units.json"""
import numpy as np, json
from scipy import ndimage as ndi
D = 'data'; O = 'organiser_runs/round_2/outputs'
VESSEL = [('w12', 'CC_recent', 3320, 2846), ('w12', 'CC_recent', 1332, 2607), ('w12', 'MLO_recent', 2566, 2646),
          ('w28', 'CC_recent', 2184, 128), ('w23', 'CC_recent', 2466, 1165), ('w23', 'MLO_recent', 2616, 951),
          ('w02', 'MLO_recent', 225, 481)]
units = []
for i in range(1, 39):
    w = f'w{i:02d}'
    for im in ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']:
        t = np.load(f'{D}/{w}/{im}_target.npz'); o = np.load(f'{O}/{w}/{im}.npz')
        px = json.load(open(f'{D}/{w}/{im}.json'))['pixel_size_mm']
        rm = t['region_mask']; lab, n = ndi.label(rm)
        rl = o['region_labels']; rs = o['region_scores']; rthr = float(o['region_threshold'])
        dist = ndi.distance_transform_edt(~rm) * px if n else None
        ops = []
        for k in range(1, len(rs) + 1):
            if rs[k - 1] < rthr: continue
            ys, xs = np.nonzero(rl == k)
            if len(ys) == 0: continue
            cy, cx = ys.mean(), xs.mean()
            R = float(np.sqrt(((ys - cy) ** 2 + (xs - cx) ** 2).max()) * px)
            cand = None
            if n:
                d = dist[int(round(cy)), int(round(cx))]
                if d <= 2.0:
                    # nearest target to the centroid
                    best = None
                    for j in range(1, n + 1):
                        dj = ndi.distance_transform_edt(lab != j)[int(round(cy)), int(round(cx))] * px if d > 0 else (0 if lab[int(round(cy)), int(round(cx))] == j else np.inf)
                        if best is None or dj < best[0]: best = (dj, j)
                    cand = best[1]
            ops.append(dict(w=w, im=im, unit='op', label=k, cy=float(cy), cx=float(cx), R_mm=R, score=float(rs[k - 1]),
                            area_mm2=float(len(ys) * px * px), cand=cand))
        # one-to-one, highest score first
        taken = {}
        for u in sorted(ops, key=lambda u: -u['score']):
            if u['cand'] is not None and u['cand'] not in taken:
                taken[u['cand']] = u; u['target'] = int(u['cand'])
            else:
                u['target'] = None
        for u in ops:
            if 'prior' in im: u['kind'] = 'prior'
            else: u['kind'] = 'op_hit' if u['target'] is not None else 'false'
            u['vessel_site'] = None
            for (vw, vim, vy, vx) in VESSEL:
                if vw == w and vim == im and np.hypot(u['cy'] - vy, u['cx'] - vx) * px < 4: u['vessel_site'] = f'{vw} {vim[:-7]} ({vy},{vx})'
            del u['cand']; units.append(u)
        for j in range(1, n + 1):
            ys, xs = np.nonzero(lab == j); cy, cx = ys.mean(), xs.mean()
            R = float(np.sqrt(((ys - cy) ** 2 + (xs - cx) ** 2).max()) * px)
            found = j in taken
            units.append(dict(w=w, im=im, unit='target', label=j, cy=float(cy), cx=float(cx), R_mm=R,
                              score=float(taken[j]['score']) if found else float('nan'),
                              area_mm2=float(len(ys) * px * px), kind='target_found' if found else 'target_missed',
                              target=j, vessel_site=None))
json.dump(units, open('/tmp/p2/vessel/units.json', 'w'), indent=0)
import collections
print(collections.Counter(u['kind'] for u in units))
for u in units:
    if u['vessel_site']: print(u['vessel_site'], round(u['cy']), round(u['cx']), u['score'], u['kind'])
