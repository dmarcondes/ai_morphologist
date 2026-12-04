"""P1_h2 part A: which coordinate of a target is preserved between CC and MLO: Euclidean nipple distance e, column
distance to the nipple d, or column distance to the chest-side field border c. Writes /tmp/rp/h2/partA.md and
/tmp/rp/h2/pairs.json (the target pairs, used by parts B/C). Usage: python reviews/P1_h2_partA.py (from the lab root)."""
import os, json, itertools
import numpy as np
from P1_h2_common import *

OUT = '/tmp/rp/h2'


def women():
    ws = []
    for w in sorted(os.listdir(D)):
        n = [target(w, im)[2] for im in VIEWS]
        if n[0] > 0 and n[1] > 0: ws.append(w)
        elif n[0] + n[1] > 0: print('skip (one view only):', w, n)
    return ws


def pairs_for(w):
    pc = region_positions(w, 'CC_recent'); pm = region_positions(w, 'MLO_recent')
    if len(pc) == 1 and len(pm) == 1: return [(1, 1)], None
    gc, gm = geo(w, 'CC_recent'), geo(w, 'MLO_recent'); res = []
    for perm in itertools.permutations(range(len(pm)), len(pc)):
        cost = {}
        for key in ['e', 'd']:
            cost[key] = max(abs(float(coords(gc, *pc[i][0])[key]-coords(gm, *pm[j][0])[key])) for i, j in enumerate(perm))
        res.append((perm, cost))
    note = '; '.join(f'pairing CC{[i+1 for i in range(len(pc))]}<->MLO{[j+1 for j in p]}: max|De|={c["e"]:.1f}, max|Dd|={c["d"]:.1f} mm'
                     for p, c in res)
    best = min(res, key=lambda r: r[1]['e']+r[1]['d'])[0]
    return [(i+1, j+1) for i, j in enumerate(best)], note


def summ(x):
    a = np.abs(np.asarray(x))
    return f'{np.median(a):.1f} | {np.percentile(a, 75):.1f} | {np.percentile(a, 90):.1f} | {a.max():.1f}'


if __name__ == '__main__':
    ws = women(); rows = []; pairs = []; notes = []
    for w in ws:
        pr, note = pairs_for(w)
        if note: notes.append(f'{w}: {note}; chosen: ' + ', '.join(f'CC{a}<->MLO{b}' for a, b in pr))
        gc, gm = geo(w, 'CC_recent'), geo(w, 'MLO_recent')
        pc = region_positions(w, 'CC_recent'); pm = region_positions(w, 'MLO_recent')
        for a, b in pr:
            pairs.append(dict(w=w, cc=a, mlo=b))
            for kind, idx in [('region', 0), ('paint', 1)]:
                C = coords(gc, *pc[a-1][idx]); M = coords(gm, *pm[b-1][idx])
                rows.append(dict(w=w, pair=f'{a}-{b}', kind=kind, nC=pc[a-1][2], nM=pm[b-1][2],
                                 **{f'{k}C': float(C[k]) for k in 'edcv'}, **{f'{k}M': float(M[k]) for k in 'edcv'}))
    json.dump(pairs, open(f'{OUT}/pairs.json', 'w'), indent=1)
    L = ['# Part A: which coordinate is preserved between CC and MLO (recent exam)', '',
         'Nipple: operators/final/temporal.nipple on the breast grid of detect.grains (imitated in reviews/P1_h2_geo.py; '
         'grid 16 px, chest side = border with more breast). e = Euclidean distance to the nipple, d = |column - nipple column|, '
         'c = |column - chest-side border of the image field (detect.field)|, all in mm. D = MLO - CC.', '',
         f'Women with target regions in both recent views: {len(ws)}; target pairs: {len(pairs)}. w34 (MLO only) skipped.', '']
    L += ['Pairing of multi-region women: ' + n for n in notes] + ['']
    for kind, title in [('region', '(i) region centroid'), ('paint', '(ii) area-weighted centroid of paint strokes >= 0.2 mm (fallback region centroid; n = strokes used)')]:
        R = [r for r in rows if r['kind'] == kind]
        L += [f'## Position {title}', '',
              '| woman | pair | nCC | nMLO | e CC | e MLO | De | d CC | d MLO | Dd | c CC | c MLO | Dc |',
              '|---|---|---|---|---|---|---|---|---|---|---|---|---|']
        for r in R:
            L.append(f"| {r['w']} | {r['pair']} | {r['nC']} | {r['nM']} | " + ' | '.join(
                f"{r[k+'C']:.1f} | {r[k+'M']:.1f} | {r[k+'M']-r[k+'C']:+.1f}" for k in 'edc') + ' |')
        L += ['']
    L += ['## Summary of |D| (mm): median | 75th pct | 90th pct | max', '']
    for excl, lab in [((), 'all pairs'), (('w19',), 'without w19 (MLO nipple estimate fails, see caveat)')]:
        L += [f'### {lab}', '', '| position | n | e med | e p75 | e p90 | e max | d med | d p75 | d p90 | d max | c med | c p75 | c p90 | c max | signed median De, Dd, Dc |', '|' + '---|'*15]
        for kind in ['region', 'paint']:
            R = [r for r in rows if r['kind'] == kind and r['w'] not in excl]
            dd = {k: np.array([r[k+'M']-r[k+'C'] for r in R]) for k in 'edc'}
            L.append(f'| {kind} | {len(R)} | ' + ' | '.join(summ(dd[k]) for k in 'edc') + ' | ' +
                     ', '.join(f'{np.median(dd[k]):+.1f}' for k in 'edc') + ' |')
            if kind == 'paint' and not excl:
                n_better = sum(abs(r['dM']-r['dC']) < abs(r['eM']-r['eC']) for r in R)
                within = {k: int((np.abs(dd[k]) <= 20).sum()) for k in 'edc'}
        L += ['']
    # counts per pair: is |Dd| < |De|?
    for kind in ['region', 'paint']:
        R = [r for r in rows if r['kind'] == kind]
        nb = sum(abs(r['dM']-r['dC']) < abs(r['eM']-r['eC']) for r in R)
        w20 = {k: sum(abs(r[k+'M']-r[k+'C']) <= 20 for r in R) for k in 'edc'}
        w10 = {k: sum(abs(r[k+'M']-r[k+'C']) <= 10 for r in R) for k in 'edc'}
        from scipy.stats import wilcoxon
        de = np.array([abs(r['eM']-r['eC']) for r in R]); dd_ = np.array([abs(r['dM']-r['dC']) for r in R])
        p = wilcoxon(dd_, de).pvalue
        L.append(f'- {kind}: |Dd| < |De| in {nb}/{len(R)} pairs (Wilcoxon signed-rank on |Dd| vs |De|, two-sided p = {p:.3f}); '
                 f'within 10 mm: e {w10["e"]}, d {w10["d"]}, c {w10["c"]}; within 20 mm: e {w20["e"]}, d {w20["d"]}, c {w20["c"]} (of {len(R)}).')
    open(f'{OUT}/partA.md', 'w').write('\n'.join(L)+'\n')
    print('\n'.join(L))
