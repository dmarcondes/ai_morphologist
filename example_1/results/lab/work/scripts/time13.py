# time13.py : the constellation rule (operators/final/temporal.py: constellation, old) measured on the cached pipeline -> work/time13.txt.
# (1) SD_S, the spread of the score of one calcification between two exams, from the images alone: triples of individually significant
#     particles (S >= ln 12; a particle and its two nearest such neighbours within 8 mm) of one exam, identified in the other exam of the
#     same view by temporal.constellation (all three matched, NFA_match <= 1); both directions (recent -> prior, prior -> recent) are pooled,
#     so that the differences are symmetric under exchangeability; SD_S = 1.4826 x median |difference| (pairs counted once).
# (2) every recent group (single-view score >= 0): k, matched j, NFA_match, mean score difference dS, z = dS sqrt(k) / SD_S.
# (3) error counts of the full rule (stability by score, constellation rule, singles and pairs) for rho in (0.75, 1, 1.5) and Z_INC in (1, 1.645, 2.33).
import sys, pickle, io, contextlib, numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, 'work/lab'); sys.path.insert(0, 'work/scripts'); sys.path.insert(0, 'operators/final')
sys.argv = sys.argv[:1]
with contextlib.redirect_stdout(io.StringIO()):
    import time11 as T
import temporal
from evalreg import evaluate, targets
tv8 = T.tv8; W = T.W; PT = T.PT; R = T.R; GRID = T.GRID; LN12 = float(np.log(12))

# (1)
diffs = []
for w in W:
    for v in ('CC', 'MLO'):
        for a, b, sgn in ((v+'_recent', v+'_prior', 1), (v+'_prior', v+'_recent', -1)):
            Xa, Sa, _, _ = PT[(w, a)]; Xb, Sb, _, _ = PT[(w, b)]; G, cell = GRID[(w, b)]
            st = np.nonzero(Sa >= LN12)[0]
            if len(st) < 3 or len(Xb) < 3: continue
            tr = cKDTree(Xa[st]); seen = set(); tb = cKDTree(Xb)
            for n, i in enumerate(st):
                d, nb = tr.query(Xa[i], k=3)
                if d[2] > 8.0: continue
                tri = tuple(sorted(st[nb]))
                if tri in seen: continue
                seen.add(tri); P = Xa[list(tri)]; SP = Sa[list(tri)]
                j, nfa, dS = temporal.constellation(P, SP, Xb, Sb, G, cell)
                if j == 3 and nfa <= 1: diffs.append(sgn*dS*np.ones(1)); 
diffs = np.concatenate(diffs) if diffs else np.zeros(0)
sd1 = 1.4826*np.median(np.abs(diffs)); SD = sd1*np.sqrt(3)     # dS is a mean over 3 pairs: sd of one difference = sqrt(3) x sd of the mean
print(f'(1) identified triples: {len(diffs)} | mean score difference of a triple (recent - prior): median {np.median(diffs):.2f} quartiles {np.percentile(diffs, 25):.2f}'
      f' {np.percentile(diffs, 75):.2f} | 1.4826 median|.| = {sd1:.2f} -> SD_S = sqrt(3) x that = {SD:.2f} | operator uses SD_S = {temporal.SD_S}')

# (2)
print('(2) recent groups (single-view score >= 0): constellation in the prior image of the same view')
ROWS = {}
for rho in (0.75, 1.0, 1.5):
    for w in W:
        for v in ('CC', 'MLO'):
            n, dts = targets(w, v+'_recent'); Xr, Sr, _, _ = PT[(w, v+'_recent')]; Xp, Sp, _, _ = PT[(w, v+'_prior')]; G, cell = GRID[(w, v+'_prior')]
            for r in R[(w, v+'_recent')]:
                mem = T.members(w, v+'_recent', r)
                if mem is None:
                    if rho == 1.0: print('   ', w, v, 'members not recovered, score', round(float(r[2]), 2))
                    continue
                k = len(mem); j, nfa, dS = temporal.constellation(Xr[mem], Sr[mem], Xp, Sp, G, cell, rho=rho); z = dS*np.sqrt(k)/temporal.SD_S
                ROWS[(rho, w, v, round(r[0], 1), round(r[1], 1))] = (k, j, nfa, z)
                if rho == 1.0 and (j == k or r[2] >= 0.3):
                    ist = any(dts[i][int(round(r[0])), int(round(r[1]))] <= 2 for i in range(n))
                    print(f'    {w} {v:3s} {"TARGET" if ist else "false "} score {r[2]:5.2f} k {k:2d} s {r[4]:4.1f} | matched {j:2d} | NFA_match {nfa:8.2g} | dS {dS:6.2f} z {z:6.2f}'
                          f' {"| OLD, not increased" if (j == k and nfa <= 1 and z < temporal.Z_INC) else ("| OLD, increased" if (j == k and nfa <= 1) else "")}')


def answers(rho, zinc):
    ans = {}
    for w in W:
        keep = {}
        for v in ('CC', 'MLO'):
            keep[v] = []
            for r in tv8.unstable(w, v, 15):
                row = ROWS.get((rho, w, v, round(r[0], 1), round(r[1], 1))) if rho else None
                if row is not None and row[1] == row[0] and row[2] <= 1 and row[3] < zinc: continue
                keep[v].append(r)
        rec, _ = tv8.select(w, 'recent', 20, 0.5, 0.5, A=keep['CC'], B=keep['MLO'])
        for v in ('CC', 'MLO'): ans[(w, v+'_recent')] = [(r[0], r[1], r[2]) for r in rec[v]]
    return ans


print('(3) full rule')
for rho, zinc in ((None, 0), (1.0, 1.645), (1.0, 1.0), (1.0, 2.33), (1.0, 99), (0.75, 1.645), (1.5, 1.645)):
    e = evaluate(answers(rho, zinc), W)
    print(f'    rho {rho} Z_INC {zinc}: missed {e["regions_missed"]} false {e["regions_false"]} women missed {len(e["women_missed"])} {e["women_missed"]}'
          f' false women {len(e["women_false"])} {e["women_false"]}')
