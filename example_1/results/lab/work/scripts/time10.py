# time10.py [tag=KsigD] : the stability rule measured on the cached pipeline.
# Rule: a recent region is stable (not an answer) when the prior image of the same view holds, within tol mm of its centroid carried in the
# nipple-relative frame, a region scoring at least (recent score - margin). Prints the four error counts for tol in (10, 15, 20, 30) and
# margin in (0, 1), at the operating threshold log10(2) and along the curve; and the list of vetoed regions at tol 15, margin 0.
import sys, pickle, numpy as np
sys.path.insert(0, 'work/lab')
from evalreg import evaluate, targets; from geom import nipple
tag = sys.argv[1] if len(sys.argv) > 1 else 'KsigD'
R = pickle.load(open(f'work/grp7_{tag}.pkl', 'rb'))
W = [f'w{i:02d}' for i in range(1, 39)]
F = {}
for w in W:
    for im in ('CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior'):
        z = np.load(f'work/gr7/{w}_{im}.npz'); nip, side = nipple(z['d'] > 0, float(z['q']))
        F[(w, im)] = (nip, side, float(z['px']), z['off'].astype(float))


def rel(w, im, cy, cx):
    nip, side, px, off = F[(w, im)]
    return ((np.array([cy, cx])-off+0.5)*px-nip)*np.array([1, side])


def stable(w, v, r, tol, margin):
    p = rel(w, v+'_recent', r[0], r[1])
    return [q for q in R[(w, v+'_prior')] if q[2] >= r[2]-margin and np.hypot(*(p-rel(w, v+'_prior', q[0], q[1]))) <= tol]


def answers(eps, tol, margin):
    return {(w, v+'_recent'): [(r[0], r[1], r[2]) for r in R[(w, v+'_recent')] if r[2] >= eps and (tol is None or not stable(w, v, r, tol, margin))]
            for w in W for v in ('CC', 'MLO')}


thr = float(np.log10(2))
for tol, margin in ((None, 0), (10, 0), (15, 0), (20, 0), (30, 0), (15, 1), (15, 2)):
    for eps in (thr, 1.0, 1.5, 2.0):
        e = evaluate(answers(eps, tol, margin), W)
        print(f'tol {tol} margin {margin} eps {eps:.2f}: missed {e["regions_missed"]} false {e["regions_false"]} women missed {len(e["women_missed"])}'
              f' {e["women_missed"]} false women {len(e["women_false"])} {e["women_false"]}')
print('vetoed at tol 15, margin 0, eps log10(2):')
for w in W:
    for v in ('CC', 'MLO'):
        n, dts = targets(w, v+'_recent')
        for r in R[(w, v+'_recent')]:
            if r[2] < thr: continue
            st = stable(w, v, r, 15, 0)
            if st:
                ist = any(dts[j][int(round(r[0])), int(round(r[1]))] <= 2 for j in range(n))
                print(' ', w, v, 'TARGET' if ist else 'false ', f'recent {r[2]:.2f} k {r[5]:.0f} | prior', ' '.join(f'{q[2]:.2f} (k {q[5]:.0f})' for q in st))
# D = recent score - best prior score within 15 mm, for every recent region (score >= log10 2) that has a prior region (score >= 0) nearby.
# Under stability D is symmetric about 0; new or increasing groups have D > 0: the negative side shows the spread of D for stable groups.
print('D = recent - prior score, recent regions with a prior region within 15 mm:')
Ds = {True: [], False: []}
for w in W:
    for v in ('CC', 'MLO'):
        n, dts = targets(w, v+'_recent')
        for r in R[(w, v+'_recent')]:
            if r[2] < thr: continue
            st = stable(w, v, r, 15, 1e9)
            if st:
                ist = any(dts[j][int(round(r[0])), int(round(r[1]))] <= 2 for j in range(n)); Ds[ist].append(r[2]-max(q[2] for q in st))
print('  target regions:', np.round(sorted(Ds[True]), 2)); print('  false regions :', np.round(sorted(Ds[False]), 2))
neg = np.array([d for d in Ds[True]+Ds[False] if d < 0]); print('  negative side: n %d, root mean square %.2f' % (len(neg), np.sqrt((neg**2).mean())))
