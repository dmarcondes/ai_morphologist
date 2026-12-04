"""Reviewer's check of the event B of the registered rule on w38 (both views).

Runs the reviewer's md5-identical copy of the writer's operator (writer_review/own/op) on w38 and, at every call of
temporal.Pair.group, prints for each member of the group the distance to the nearest prior body centre, the radius sigma
of that body, and whether the member is within sigma (event B), within sigma + RES, and `matched` (n_old).
Nothing of the operator is changed: Pair.group is wrapped and its result returned as it is.

    python3 -B writer_review/own/w38_B.py > writer_review/own/w38_B.txt
"""
import os, sys, json
import numpy as np, numba                                           # before the operator's directory is on the path
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.append(os.path.join(HERE, 'op'))
import importlib.util
spec = importlib.util.spec_from_file_location('op_under_test', os.path.join(HERE, 'op', 'operator.py'))
op = importlib.util.module_from_spec(spec); spec.loader.exec_module(op)
temporal = sys.modules['temporal']

W = sys.argv[1] if len(sys.argv) > 1 else 'w38'
d = os.path.join(ROOT, 'data', W); images = {}; meta = {}
for n in ('CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior'):
    images[n] = np.load(os.path.join(d, n+'.npy')); meta[n] = json.load(open(os.path.join(d, n+'.json')))

orig = temporal.Pair.group


def group(self, c, r, s):
    g = orig(self, c, r, s)
    R, Q = self.R, self.Q
    dR = np.hypot(R['P'][:, 0]-c[0], R['P'][:, 1]-c[1]) <= r
    mem = dR & (R['S'] >= s) & self.inR; tq = Q['S'] >= temporal.S_TRACE
    Pt = self.Pq[tq]; rt = Q['rad'][tq]; Pm = R['P'][mem]; rm = R['rad'][mem]
    near = np.hypot(Pt[:, 0]-c[0], Pt[:, 1]-c[1]) <= temporal.R_LOC
    cq = temporal._rot(np.asarray(c, float).reshape(1, 2)-self.reg['t'], -self.reg['alpha'])[0]
    a_loc = self.cellQ*(np.hypot(self.GQ[:, 0]-cq[0], self.GQ[:, 1]-cq[1]) <= temporal.R_LOC).sum()
    print(f'GROUP c=({c[0]:.1f},{c[1]:.1f}) r={r:.2f} s={s:.2f} k={g["k"]} nu={g["nu"]} P_A={g["pa"]:.4g} P_B={g["pb"]:.4g} '
          f'P_e={g["pe"]:.4g} n_old={g["n_old"]} n_new={g["n_new"]} P_c={g["pc"]:.3g}')
    print(f'  area of prior breast {self.areaQ:.0f} mm2, local area {a_loc:.0f} mm2; prior traces {len(Pt)}, with a body (sigma>0) '
          f'{int((rt > 0).sum())}, of them within R_LOC {int(((rt > 0) & near).sum())}')
    if len(Pt) and (rt > 0).any():
        glob = np.pi*(rt**2).sum()/self.areaQ; loc = np.pi*(rt[near]**2).sum()/a_loc if a_loc > 0 else 0.0
        print(f'  value P_B would take if B held: global {glob:.4g}, local {loc:.4g}, max {max(glob, loc):.4g}; '
              f'sum of pi sigma^2 within R_LOC {np.pi*(rt[near]**2).sum():.2f} mm2')
        b = np.where(rt > 0)[0]
        for i in range(len(Pm)):
            D = np.hypot(Pm[i, 0]-Pt[b, 0], Pm[i, 1]-Pt[b, 1]); j = int(np.argmin(D-rt[b]))
            ok = temporal.matched(Pm[i:i+1], rm[i:i+1], Pt, rt)[0]
            print(f'  member {i}: radius rho={rm[i]:.2f} mm; nearest prior body (by distance - sigma): distance to its centre '
                  f'{D[j]:.2f} mm, sigma={rt[b][j]:.2f} mm, excess {D[j]-rt[b][j]:+.2f} mm; in extent (B): {bool(D[j] <= rt[b][j])}; '
                  f'within sigma+RES: {bool(D[j] <= rt[b][j]+temporal.RES)}; matched (n_old): {bool(ok)}')
    return g


temporal.Pair.group = group
res = op.run(dict(id='unit', images=images, meta=meta))
for n, r in res.items():
    print(n, 'region scores', np.round(r['region_scores'], 3))
