# time9.py [tag=KsigD] [thr=0.30103] [tol=10] [pi=0.69] : was the recent group already in the prior exam?
# For each recent region (disc r, threshold s, k particles): centroid carried to the prior image (nipple-relative frame);
#   k_p = prior particles (alive, zone, S >= s) within r + tol of the carried centroid, in zone area A;
#   b   = background expected there = (prior particles in the annulus r + tol .. 2 (r + tol)) * A / (zone area of the annulus)
#         (global prior density when the annulus is empty of zone).
# Model of the prior count:  new               : k_p ~ Poisson(b)
#                            new or increasing : k_p ~ Poisson(b + theta k), theta ~ U(0, 1)   (a fraction theta was already there)
#                            stable            : k_p ~ pi Poisson(b + k) + (1 - pi) Poisson(b)  (pi = P(the frame carries it within tol))
# BF = P(k_p | stable) / P(k_p | new or increasing). Prints one line per region and the summary.
import sys, pickle, numpy as np
from scipy.stats import poisson
sys.path.insert(0, 'work/lab'); sys.path.insert(0, 'operators/final')
from evalreg import targets; from geom import nipple; from detect import C
tag = sys.argv[1] if len(sys.argv) > 1 else 'KsigD'; thr = float(sys.argv[2]) if len(sys.argv) > 2 else np.log10(2)
tol = float(sys.argv[3]) if len(sys.argv) > 3 else 10.0; PI = float(sys.argv[4]) if len(sys.argv) > 4 else 0.69
R = pickle.load(open(f'work/grp7_{tag}.pkl', 'rb')); SA = pickle.load(open(f'work/gr7_SA_{tag}.pkl', 'rb'))


def load(w, im):
    z = np.load(f'work/gr7/{w}_{im}.npz'); o = z['o']; px = float(z['px']); off = z['off'].astype(float); q = float(z['q'])
    S, al = SA[(w, im)]; g = al & (S >= -3) & (o[:, C['dskin']] >= 6)
    nip, side = nipple(z['d'] > 0, q)
    return dict(P=(o[g][:, :2]-off+0.5)*px, S=S[g], nip=nip, side=side, px=px, off=off, Z=z['d'] >= 6, q=q)


def zone_area(b, c, r0, r1):
    yy, xx = np.indices(b['Z'].shape); d = np.hypot((yy+0.5)*b['q']-c[0], (xx+0.5)*b['q']-c[1])
    return float((b['Z'] & (d > r0) & (d <= r1)).sum())*b['q']**2


def bf(kp, b, k, pi=PI):
    """P(k_p | stable) / P(k_p | new or increasing)."""
    st = pi*poisson.pmf(kp, b+k)+(1-pi)*poisson.pmf(kp, b)
    # int_0^1 Pois(kp; b + theta k) dtheta = (P(Pois(b+k) >= kp+1) - P(Pois(b) >= kp+1)) / k
    ni = (poisson.sf(kp, b+k)-poisson.sf(kp, b))/k
    return float(st/max(ni, 1e-300))


if __name__ == '__main__':
    rows = []
    for wi in range(1, 39):
        w = f'w{wi:02d}'
        for v in ('CC', 'MLO'):
            a = load(w, v+'_recent'); b = load(w, v+'_prior'); n, dts = targets(w, v+'_recent')
            for (cy, cx, sc, r, s, k) in R[(w, v+'_recent')]:
                if sc < thr: continue
                ist = any(dts[j][int(round(cy)), int(round(cx))] <= 2 for j in range(n))
                c = (np.array([cy, cx])-a['off']+0.5)*a['px']
                cp = b['nip']+(c-a['nip'])*np.array([1, a['side']*b['side']])
                d = np.hypot(*(b['P']-cp).T); ok = b['S'] >= s; rt = r+tol
                kp = int((ok & (d <= rt)).sum()); A = zone_area(b, cp, 0, rt); Aa = zone_area(b, cp, rt, 2*rt)
                if Aa > 50: bg = float((ok & (d > rt) & (d <= 2*rt)).sum())/Aa*A
                else: bg = float(ok.sum())/(b['Z'].sum()*b['q']**2)*A
                bg = max(bg, 0.05)
                B = bf(kp, bg, k)
                rows.append((ist, B, sc))
                print(w, v, 'TARGET' if ist else 'false ', f'score {sc:5.2f} r {r:3.1f} s {s:4.1f} k {k:2d} | k_p {kp:3d} b {bg:5.1f} | BF stable {B:8.2f}',
                      'STABLE' if B > 1 else '')
    for name, sel in (('target regions', True), ('false regions', False)):
        x = np.array([r[1] for r in rows if r[0] == sel])
        print(f'{name}: n {len(x)} | BF > 1: {(x > 1).sum()} | BF > 3: {(x > 3).sum()} | BF > 10: {(x > 10).sum()}')
