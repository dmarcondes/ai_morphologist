# time7.py [tag=KsigD] [thr=0.30103] [tol=10] : the prior exam at the place of every recent region of the final pipeline.
# For each recent region (score >= thr; disc radius r, particle threshold s, k particles): its centroid is carried to the prior image of
# the same view in nipple-relative coordinates (work/lab/geom.py); k_r, k_p = particles (alive, in the zone, S >= s) within r + tol mm
# of the centroid in the recent image and of the carried centroid in the prior image.
# Null "no change" (same intensity of particles in both exams): given k_r + k_p, k_r ~ Bin(k_r + k_p, 1/2); p_time = P(Bin >= k_r).
# Also the best prior region (score >= 0) within tol + 5 mm. Prints one line per region and the summary for targets and false regions.
import sys, json, pickle, numpy as np
from scipy.stats import binom
sys.path.insert(0, 'work/lab'); sys.path.insert(0, 'operators/final')
from evalreg import targets; from geom import nipple; from detect import C
tag = sys.argv[1] if len(sys.argv) > 1 else 'KsigD'; thr = float(sys.argv[2]) if len(sys.argv) > 2 else np.log10(2)
tol = float(sys.argv[3]) if len(sys.argv) > 3 else 10.0
R = pickle.load(open(f'work/grp7_{tag}.pkl', 'rb')); SA = pickle.load(open(f'work/gr7_SA_{tag}.pkl', 'rb'))


def load(w, im):
    z = np.load(f'work/gr7/{w}_{im}.npz'); o = z['o']; px = float(z['px']); off = z['off'].astype(float); q = float(z['q'])
    S, al = SA[(w, im)]; g = al & (S >= -3) & (o[:, C['dskin']] >= 6)
    nip, side = nipple(z['d'] > 0, q)
    P = (o[g][:, :2]-off+0.5)*px
    return dict(P=P, S=S[g], nip=nip, side=side, px=px, off=off)


rows = []
for wi in range(1, 39):
    w = f'w{wi:02d}'
    for v in ('CC', 'MLO'):
        a = load(w, v+'_recent'); b = load(w, v+'_prior'); n, dts = targets(w, v+'_recent')
        for (cy, cx, sc, r, s, k) in R[(w, v+'_recent')]:
            if sc < thr: continue
            ist = any(dts[j][int(round(cy)), int(round(cx))] <= 2 for j in range(n))
            c = (np.array([cy, cx])-a['off']+0.5)*a['px']
            rel = (c-a['nip'])*np.array([1, a['side']]); cp = b['nip']+rel*np.array([1, b['side']])
            kr = int(((np.hypot(*(a['P']-c).T) <= r+tol) & (a['S'] >= s)).sum())
            kp = int(((np.hypot(*(b['P']-cp).T) <= r+tol) & (b['S'] >= s)).sum())
            pt = float(binom.sf(kr-1, kr+kp, 0.5))
            best = max([q[2] for q in R[(w, v+'_prior')]
                        if np.hypot(*(((np.array(q[:2])-b['off']+0.5)*b['px'])-cp)) <= tol+5], default=np.nan)
            rows.append((w, v, ist, sc, r, s, k, kr, kp, pt, best))
            print(w, v, 'TARGET' if ist else 'false ', f'score {sc:5.2f} r {r:3.1f} s {s:4.1f} k {k:2d} | k_r {kr:3d} k_p {kp:3d} p_time {pt:.3f}'
                  f' | best prior region {best:5.2f}')
for name, sel in (('targets found', True), ('false regions', False)):
    x = [r for r in rows if r[2] == sel]; pt = np.array([r[9] for r in x]); bp = np.array([r[10] for r in x]); sc = np.array([r[3] for r in x])
    print(f'{name}: n {len(x)} | p_time <= 0.05: {(pt <= 0.05).sum()} | <= 0.2: {(pt <= 0.2).sum()} | > 0.5: {(pt > 0.5).sum()}'
          f' | with a prior region (score >= 0) nearby: {np.isfinite(bp).sum()} | prior region scoring >= recent - 1: {(bp >= sc-1).sum()}')
