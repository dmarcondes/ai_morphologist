# Reviewer M, round 1. oct5_compare.py base.json variant.json: counts, and the answer regions lost / gained / with final score
# changed by more than 0.05 between the two runs. Regions of the same image are identified when their centroids are within 5 mm
# (greedy, closest first). Classification replicates harness.evaluate / sweep_table.classify: on a recent image a region is a
# FOUND target when it is the highest-final region within 2 mm of that target, else FALSE (a second region on an already found
# target is FALSE, marked 'dup'); every region of a prior image is PRIOR.
import sys, json
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, '/lab/reviews/M1')
from sweep_table import target_cache, WOMEN
IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']; SAME = 5.0; DF = 0.05


def classes(R, T):
    out = {}
    for w in WOMEN:
        for im in IM:
            regs = R[w][im]['regs']
            if im.endswith('prior'):
                out[(w, im)] = [(r, 'prior') for r in regs]; continue
            px, tg = T[(w, im)]; cand = {}; tk = {}
            for ai, r in enumerate(regs):
                if not tg: continue
                p = np.array([int(round(r[0])), int(round(r[1]))]); d = [cKDTree(c).query(p)[0]*px for c in tg]; k = int(np.argmin(d))
                if d[k] <= 2.0: cand.setdefault(k, []).append((r[2], ai)); tk[ai] = k
            used = {max(l)[1]: k for k, l in cand.items()}
            out[(w, im)] = [(r, f'found#{used[ai]+1}' if ai in used else ('false(dup on #%d)' % (tk[ai]+1) if ai in tk else 'false'))
                            for ai, r in enumerate(regs)]
    return out


def main():
    T = target_cache(); B = json.load(open(sys.argv[1])); V = json.load(open(sys.argv[2]))
    for nm, d in (('base', B), ('variant', V)):
        s = d['summary']
        print(f"{nm}: missed {s['regions_missed']} | false {s['regions_false']} | women missed {len(s['women_missed'])} {s['women_missed']} | "
              f"false women {len(s['women_false'])} {s['women_false']} | regions on priors {s['prior_regions']} | mc answers {s['mc_answers']}")
        print('   ', ' '.join(s['details']))
    cb = classes(B['women'], T); cv = classes(V['women'], T)
    for (w, im) in cb:
        px = json.load(open(f'/lab/data/{w}/{im}.json'))['pixel_size_mm']
        a = cb[(w, im)]; b = cv[(w, im)]
        pairs = sorted(((np.hypot(ra[0]-rb[0], ra[1]-rb[1])*px, i, j) for i, (ra, _) in enumerate(a) for j, (rb, _) in enumerate(b)))
        ua = set(); ub = set(); m = []
        for dmm, i, j in pairs:
            if dmm <= SAME and i not in ua and j not in ub: ua.add(i); ub.add(j); m.append((i, j, dmm))
        for i, (r, c) in enumerate(a):
            if i not in ua: print(f'LOST    {w} {im:10s} ({r[0]:.0f},{r[1]:.0f}) final {r[2]:.2f} score {r[3]:.2f} k {r[4]} s {r[5]} r {r[6]}  [{c}]')
        for j, (r, c) in enumerate(b):
            if j not in ub: print(f'GAINED  {w} {im:10s} ({r[0]:.0f},{r[1]:.0f}) final {r[2]:.2f} score {r[3]:.2f} k {r[4]} s {r[5]} r {r[6]}  [{c}]')
        for i, j, dmm in m:
            ra, ca = a[i]; rb, cbb = b[j]
            if abs(ra[2]-rb[2]) > DF or ca != cbb:
                print(f'CHANGED {w} {im:10s} ({ra[0]:.0f},{ra[1]:.0f})->({rb[0]:.0f},{rb[1]:.0f}) [{dmm:.1f} mm] final {ra[2]:.2f}->{rb[2]:.2f} '
                      f'k {ra[4]}->{rb[4]} s {ra[5]}->{rb[5]} r {ra[6]}->{rb[6]}  [{ca}]->[{cbb}]')


if __name__ == '__main__':
    main()
