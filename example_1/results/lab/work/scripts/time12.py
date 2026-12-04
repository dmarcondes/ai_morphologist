# time12.py [rho=1.0] : has a matched constellation increased? -> stdout (work/time12.txt).
# For every recent group (single-view score >= 0) whose members are all matched in the prior by one shift (time11: j = k, NFA_match <= 1):
# the pairs (score of the member in the recent exam, score of its matched particle in the prior exam), their mean difference dS, and
# z = dS sqrt(k) / sd, sd = spread of the score difference of matched particles between the exams, estimated on ALL the images
# (robust: 1.4826 MAD of S_recent - S_prior over the matched pairs of time11 part (1) geometry: strong particles matched after a shift
# confirmed by at least one other particle within 1 mm). Under stability (exchangeable exams) dS is symmetric about 0.
import sys, pickle, numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, 'work/lab'); sys.path.insert(0, 'work/scripts'); sys.path.insert(0, 'operators/final')
rho = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
sys.argv = sys.argv[:1]
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import time11 as T
from evalreg import targets
tv8 = T.tv8; W = T.W; PT = T.PT; R = T.R; TOL = 15.0

# spread of the score difference between exams: pairs of particles (S >= 0 both) matched by a shift confirmed by >= 2 other particles
diffs = []
for w in W:
    for v in ('CC', 'MLO'):
        Xr, Sr, _, _ = PT[(w, v+'_recent')]; Xp, Sp, _, _ = PT[(w, v+'_prior')]
        if len(Xr) < 3 or len(Xp) < 3: continue
        tp = cKDTree(Xp); tr = cKDTree(Xr); used = set()
        for i, qs in enumerate(tp.query_ball_point(Xr, TOL)):
            nb = [j for j in tr.query_ball_point(Xr[i], 8.0) if j != i]
            if len(nb) < 2: continue
            for q in qs:
                t = Xp[q]-Xr[i]; d, idx = tp.query(Xr[nb]+t, k=2); dd = np.where(idx[:, 0] == q, d[:, 1], d[:, 0]); ii = np.where(idx[:, 0] == q, idx[:, 1], idx[:, 0])
                if (dd <= rho).sum() >= 2:
                    for a, b in [(i, q)]+[(nb[n], ii[n]) for n in np.nonzero(dd <= rho)[0]]:
                        if (a, b) not in used: used.add((a, b)); diffs.append(Sr[a]-Sp[b])
diffs = np.array(diffs); sd = 1.4826*np.median(np.abs(diffs-np.median(diffs)))
print(f'matched particle pairs between the exams (shift confirmed by >= 2 others within {rho} mm): n {len(diffs)} | S_recent - S_prior: median {np.median(diffs):.2f}'
      f' quartiles {np.percentile(diffs, 25):.2f} {np.percentile(diffs, 75):.2f} | robust sd {sd:.2f}')
print('fully matched recent groups:')
for w in W:
    for v in ('CC', 'MLO'):
        n, dts = targets(w, v+'_recent')
        for r in R[(w, v+'_recent')]:
            mem = T.members(w, v+'_recent', r)
            if mem is None: continue
            mt = T.match(w, v, r, rho)
            if not (mt[1] == mt[0] and mt[2] <= 1): continue
            Xr, Sr, _, _ = PT[(w, v+'_recent')]; Xp, Sp, _, _ = PT[(w, v+'_prior')]; P = Xr[mem]; k = len(P); tq = cKDTree(Xp); best = None
            for i in range(k):
                for q in tq.query_ball_point(P[i], TOL):
                    t = Xp[q]-P[i]; d, idx = tq.query(P+t, k=1)
                    if (d <= rho).sum() == k:
                        e = d.sum()
                        if best is None or e < best[0]: best = (e, idx, np.hypot(*t))
            if best is None: continue
            a = Sr[mem]; b = Sp[best[1]]; dS = float((a-b).mean()); z = dS*np.sqrt(k)/sd
            ist = any(dts[i][int(round(r[0])), int(round(r[1]))] <= 2 for i in range(n))
            print(f'  {w} {v:3s} {"TARGET" if ist else "false "} score {r[2]:5.2f} k {k} shift {best[2]:4.1f} mm | recent S {np.round(a, 1)} | prior S {np.round(b, 1)} | mean diff {dS:5.2f} | z {z:5.2f}')
