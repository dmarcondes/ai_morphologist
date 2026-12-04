# E2_const_t_bounds.py : review E2. T_MAX = 15 mm (per coordinate) and A_MAX = 20 deg against the measured displacements.
# (1) registrations of the lab: k10_reg_x1.pkl (final cache), k10_reg_b3.pkl, and the b3 runs with T_MAX 20 / 30 (k10_reg_b3_T20/T30.pkl);
# (2) own pairs of cache x1 re-registered with a wider search (T_MAX 30 mm, A_MAX 40 deg; same NFA formula, N_T grows) to see whether the
#     optimum of any registered pair lies beyond the adopted bounds. Run from the lab root. Writes nothing.
import sys, math, pickle, numpy as np
sys.path.insert(0, 'work/scripts'); sys.path.insert(0, 'reviews')
from objlib import *


def show(tag, eps=1.0):
    R = pickle.load(open(f'work/r2/k10_reg_{tag}.pkl', 'rb'))
    rows = [(k, r) for k, r in R.items() if r.get('m', 0) and r['nfa'] <= eps]
    t = np.array([np.abs(r['t']) for _, r in rows]); a = np.array([abs(math.degrees(r['alpha'])) for _, r in rows])
    mx = t.max(1)
    print(f'{tag}: pairs with NFA <= {eps:g}: {len(rows)} | max |t| per coordinate: >= 15: {(mx >= 15).sum()}, >= 14: {(mx >= 14).sum()}, >= 12: {(mx >= 12).sum()}'
          f' | |alpha| >= 20: {(a >= 20).sum()}, >= 15: {(a >= 15).sum()}, >= 10: {(a >= 10).sum()} | max |t| {mx.max():.1f}, max norm {np.hypot(*t.T).max():.1f}, max |alpha| {a.max():.0f}')
    for (k, r), m_, a_ in sorted(zip(rows, mx, a), key=lambda z: -z[1])[:6]:
        print(f'    {k[0]} {k[1]:3s} NFA {r["nfa"]:.2e} t ({r["t"][0]:+.1f}, {r["t"][1]:+.1f}) alpha {math.degrees(r["alpha"]):+.0f}')
    return R


if __name__ == '__main__':
    for tag in ('x1', 'b3', 'b3_T20', 'b3_T30'):
        for eps in (1.0, 0.01): show(tag, eps)
    # (2) wider search on x1
    import E2_const_t_res as M
    temporal.T_MAX = 30.0; temporal.A_MAX = 40
    REG = pickle.load(open('work/r2/k10_reg_x1.pkl', 'rb'))
    print('\nx1, own pairs re-registered with T_MAX 30, A_MAX 40 (RES 2): pairs whose optimum lies beyond 15 mm or 20 deg')
    n1 = 0; out = 0
    for w in WOMEN:
        for v in ('CC', 'MLO'):
            r = M.reg_exams(M.DATA[w], v, 2.0)
            if r is None: continue
            # NFA re-expressed with the adopted N_T (so that eps keeps its meaning): divide by the ratio of N_T
            nfa15 = r['nfa']/((60/2)**2*81/((30/2)**2*41))
            beyond = (np.abs(r['t']).max() > 15) or (abs(math.degrees(r['alpha'])) > 20)
            if nfa15 <= 1 or REG[(w, v)]['nfa'] <= 1:
                n1 += 1; out += beyond
                if beyond or nfa15 <= 1 and REG[(w, v)]['nfa'] > 1:
                    print(f'  {w} {v:3s} wide: m {r["m"]} NFA(wide) {r["nfa"]:.2e} NFA(at adopted N_T) {nfa15:.2e} t ({r["t"][0]:+.1f}, {r["t"][1]:+.1f}) alpha {math.degrees(r["alpha"]):+.0f}'
                          f' | adopted: m {REG[(w, v)]["m"]} NFA {REG[(w, v)]["nfa"]:.2e} t ({REG[(w, v)]["t"][0]:+.1f}, {REG[(w, v)]["t"][1]:+.1f}) alpha {math.degrees(REG[(w, v)]["alpha"]):+.0f}')
    print(f'  pairs registered (either search, eps 1 at the adopted N_T): {n1}; of them optimum beyond the bounds in the wide search: {out}')
