# errors.py : the region errors of the final operator on the 38 women, one by one -> stdout (work/errors.txt).
# Answers = work/final_out (end-to-end run). For every false region: final score, and from the cached pipeline (work/grp7_KsigD.pkl,
# identical regions) its single-view score a, k particles, threshold s, radius r (mm); the nearest prior group of the same view in the
# nipple frame (distance mm, score); whether it is an answer by its pair (final > a - log10 4). For every missed target: the cached groups
# within 2 mm of it (score >= 0) and what became of them. Then the same list for the answered targets (found regions).
import sys, pickle, numpy as np
sys.path.insert(0, 'work/lab'); sys.path.insert(0, 'work/scripts'); sys.argv = sys.argv[:1]
from evalreg import targets
import tv8
W = tv8.W; R = tv8.R


def cached(w, im, cy, cx):
    return min(R[(w, im)], key=lambda r: np.hypot(r[0]-cy, r[1]-cx))


def prior_near(w, v, r):
    p = tv8.rel(w, v+'_recent', r); L = [(float(np.hypot(*(p-tv8.rel(w, v+'_prior', q)))), q[2]) for q in R[(w, v+'_prior')]]
    return min(L) if L else None


false = []; found = []; missed = []
for w in W:
    A = pickle.load(open(f'work/final_out/{w}.pkl', 'rb'))
    for v in ('CC', 'MLO'):
        im = v+'_recent'; n, dts = targets(w, im); regs = A[im]['regs']; got = {}
        for (cy, cx, sc) in regs:
            c = cached(w, im, cy, cx); pn = prior_near(w, v, c)
            d = [dt[int(round(cy)), int(round(cx))] for dt in dts]; k = int(np.argmin(d)) if n else -1
            row = (w, v, sc, c[2], int(c[5]), c[4], c[3], pn, sc > c[2]-np.log10(4)+1e-6)
            if n and d[k] <= 2: got.setdefault(k, []).append(row)
            else: false.append(row)
        for k in range(n):
            if k in got:
                L = sorted(got[k], key=lambda r: -r[2]); found.append(L[0]); false += L[1:]
            else:
                near = [r for r in R[(w, im)] if dts[k][int(round(r[0])), int(round(r[1]))] <= 2]
                missed.append((w, v, [(round(r[2], 2), int(r[5]), prior_near(w, v, r)) for r in near]))


def show(r):
    w, v, sc, a, k, s, rad, pn, pair = r
    return (f'{w} {v:3s} final {sc:5.2f} | single {a:5.2f} k {k:2d} s {s:4.1f} r {rad:3.1f} | ' +
            (f'nearest prior group {pn[0]:5.1f} mm, score {pn[1]:5.2f}' if pn else 'no prior group') + (' | answer by its pair' if pair and a < np.log10(4) else ''))


print('FALSE regions:', len(false))
for r in sorted(false, key=lambda r: -r[2]): print('  '+show(r))
print('MISSED targets:', len(missed))
for w, v, near in missed: print(f'  {w} {v:3s} cached groups within 2 mm (score, k, nearest prior (mm, score)):', near if near else 'none')
print('FOUND targets:', len(found))
for r in found: print('  '+show(r))
