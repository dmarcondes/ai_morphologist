"""The event B of the registered rule "it was there" (every member inside the extent of a prior body), member by member.

    python3 -B scripts/event_B.py [operator_dir] [runs_dir] [out_txt] [women ...]
    defaults: operator  work/runs/final  work/event_B.txt  (all women)

Replays the back end of the operator on the saved tables of the run (scripts/replay.py) with temporal.Pair.group wrapped: the
result of the operator is returned unchanged, and for every group that reaches the rule the script prints the operator's
values (k, nu, P_A, P_B, P_e, n_old), the prior bodies within R_LOC of the group (radius sigma, area pi sigma^2), the value
P_B takes or would take if B held (global and local share), the value it would take with every radius enlarged by RES, and for
each member the distance to the centre of the nearest prior body against sigma: inside the extent (B, no tolerance), within
sigma + RES, and counted as old by temporal.matched (the count n_old allows RES). Nothing is written but the text file; the
replayed answers go to a temporary directory. Deterministic."""
import sys, os, tempfile, importlib.util
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); WR = os.path.dirname(HERE)
a = sys.argv[1:]
OPD = os.path.abspath(a[0]) if len(a) > 0 else os.path.join(WR, 'operator')
RUNS = os.path.abspath(a[1]) if len(a) > 1 else os.path.join(WR, 'work', 'runs', 'final')
OUT = os.path.abspath(a[2]) if len(a) > 2 else os.path.join(WR, 'work', 'event_B.txt')
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location('replay_mod', os.path.join(HERE, 'replay.py'))
rp = importlib.util.module_from_spec(spec); spec.loader.exec_module(rp)
import glob, pickle
women = a[3:] or sorted(os.path.basename(d) for d in glob.glob(os.path.join(RUNS, 'w*')))
op = rp.load_operator(OPD); T = sys.modules['temporal']
lines = []; CUR = ['']; SUM = []
def P(*x):
    s = ' '.join(str(v) for v in x); print(s); lines.append(s)
orig = T.Pair.group

def group(self, c, r, s):
    g = orig(self, c, r, s)
    R, Q = self.R, self.Q
    mem = (np.hypot(R['P'][:, 0]-c[0], R['P'][:, 1]-c[1]) <= r) & (R['S'] >= s) & self.inR; tq = Q['S'] >= T.S_TRACE
    Pt = self.Pq[tq]; rt = Q['rad'][tq]; Pm = R['P'][mem]; rm = R['rad'][mem]
    near = np.hypot(Pt[:, 0]-c[0], Pt[:, 1]-c[1]) <= T.R_LOC
    cq = T._rot(np.asarray(c, float).reshape(1, 2)-self.reg['t'], -self.reg['alpha'])[0]
    a_loc = self.cellQ*(np.hypot(self.GQ[:, 0]-cq[0], self.GQ[:, 1]-cq[1]) <= T.R_LOC).sum()
    P(f'{CUR[0]} group at ({c[0]:.1f},{c[1]:.1f}) mm r={r:.2f} s={s:.2f}: k={g["k"]} nu={g["nu"]} P_A={g["pa"]:.4g} P_B={g["pb"]:.4g} '
      f'P_e={g["pe"]:.4g} n_old={g["n_old"]} n_new={g["n_new"]} P_c={g["pc"]:.3g}')
    b = np.where(rt > 0)[0]; nb = np.where((rt > 0) & near)[0]
    P(f'    prior breast {self.areaQ:.0f} mm2, within R_LOC {a_loc:.0f} mm2; prior traces {len(Pt)}, bodies (sigma > 0) {len(b)}, within R_LOC {len(nb)}: '
      + '; '.join(f'sigma {rt[j]:.2f} mm (diameter {2*rt[j]:.2f}, area {np.pi*rt[j]**2:.2f} mm2)' for j in nb))
    inB = within = old = 0; pbv = pbt = float('nan')
    if g['k'] and len(b):
        def pb_of(rr): return float(min(1.0, np.pi*max((rr**2).sum()/self.areaQ, (rr[near]**2).sum()/a_loc if a_loc > 0 else 0.0)))
        pbv = pb_of(rt); pbt = pb_of(np.where(rt > 0, rt+T.RES, 0.0))
        P(f'    P_B if B holds: {pbv:.4g} (global {np.pi*(rt**2).sum()/self.areaQ:.4g}, local {np.pi*(rt[near]**2).sum()/a_loc if a_loc > 0 else 0:.4g}; '
          f'sum of areas within R_LOC {np.pi*(rt[near]**2).sum():.2f} mm2); with radii sigma + RES it would be {pbt:.4g}')
        for i in range(len(Pm)):
            D = np.hypot(Pm[i, 0]-Pt[b, 0], Pm[i, 1]-Pt[b, 1]); j = int(np.argmin(D-rt[b]))
            ok = bool(T.matched(Pm[i:i+1], rm[i:i+1], Pt, rt)[0]); i1 = bool(D[j] <= rt[b][j]); i2 = bool(D[j] <= rt[b][j]+T.RES)
            inB += i1; within += i2; old += ok
            if g['k'] <= 6 or i2:
                P(f'    member {i}: radius {rm[i]:.2f} mm; nearest prior body: centre at {D[j]:.2f} mm, sigma {rt[b][j]:.2f} mm, excess {D[j]-rt[b][j]:+.2f} mm; '
                  f'in extent (B) {i1}; within sigma + RES {i2}; old (matched) {ok}')
    SUM.append(dict(w=CUR[0], k=g['k'], inB=inB, within=within, old=g['n_old'], pb=g['pb'], pbv=pbv, pbt=pbt, pe=g['pe'], pa=g['pa']))
    return g

T.Pair.group = group
P(f'event_B: operator = {OPD}; runs = {RUNS}; RES = {T.RES} mm, R_LOC = {T.R_LOC} mm, ALPHA_E = {T.ALPHA_E}')
with tempfile.TemporaryDirectory() as tmp:
    for w in women:
        CUR[0] = w; z = pickle.load(open(os.path.join(RUNS, w, 'internals.pkl'), 'rb')); rp.replay(op, z, w, tmp)
P(f'\ngroups at the rule: {len(SUM)}')
P(f'  B holds (every member in an extent, no tolerance): {sum(r["k"] > 0 and r["inB"] == r["k"] for r in SUM)}: '
  + '; '.join(f'{r["w"]} k={r["k"]} P_B={r["pb"]:.4g} P_e={r["pe"]:.4g}' for r in SUM if r['k'] > 0 and r['inB'] == r['k']))
P(f'  B fails but every member is within sigma + RES of a prior body: {sum(r["k"] > 0 and r["inB"] < r["k"] and r["within"] == r["k"] for r in SUM)}: '
  + '; '.join(f'{r["w"]} k={r["k"]} in extent {r["inB"]}, P_B would be {r["pbv"]:.4g} (with sigma + RES {r["pbt"]:.4g}), P_A={r["pa"]:.4g}' for r in SUM if r['k'] > 0 and r['inB'] < r['k'] and r['within'] == r['k']))
P(f'  every member old by the count (n_old = k): {sum(r["k"] > 0 and r["old"] == r["k"] for r in SUM)}: ' + '; '.join(f'{r["w"]} k={r["k"]} P_e={r["pe"]:.4g}' for r in SUM if r['k'] > 0 and r['old'] == r['k']))
open(OUT, 'w').write('\n'.join(lines)+'\n')
