"""H4 analysis of the rows saved by m_time_lab.py (<out>.rows.pkl). Deterministic, arithmetic only.
    python3 -B analyse.py <final rows.pkl> <lab rows.pkl> <runs/final> <runs/lab>"""
import sys, os, glob, pickle
import numpy as np

F = pickle.load(open(sys.argv[1], 'rb')); L = pickle.load(open(sys.argv[2], 'rb'))
ED = [1.0, 0.1, 0.01, 0.005, 0.001, 1e-4, 1e-5, 0]

def hist(x, nm):
    x = np.asarray(x, float)
    return f'{nm}=1: {int((x >= 1).sum())}; ' + '; '.join(f'[{ED[i+1]:g},{ED[i]:g}): {int(((x < ED[i]) & (x >= ED[i+1])).sum())}' for i in range(len(ED)-1))

def case(r, extra=''):
    return (f'    {r["w"]} {r["n"]:10s} centre ({r["cy"]:.0f},{r["cx"]:.0f}) k {r["k"]} n_old {r["n_old"]} pe {r["pe"]:.4g} pc {r["pc"]:.3f} '
            f'<- {r["w2"]} NFA_reg {r["nfa"]:.4g} dism {r["un"]}{extra}')

print('=== (b) LAB operator on runs/lab: foreign tests (section d) ===')
for nm, sub in (('all foreign tests', L['d']), ('foreign tests with NFA_reg <= 1', [r for r in L['d'] if r['nfa'] <= 1])):
    pe = np.array([r['pe'] for r in sub])
    s1 = [r for r in sub if r['pe'] <= 0.01]; s2 = [r for r in s1 if r['pc'] > 0.5]
    print(f'{nm}: n = {len(sub)}; pe <= 0.01: {len(s1)}; dismissed (pe <= 0.01 and pc > 0.5): {len(s2)}; un flag true: {sum(r["un"] for r in sub)}')
    for r in sorted(s1, key=lambda r: r['pe']): print(case(r))
    print('  histogram of lab pe: ' + hist(pe, 'pe'))

print('\n=== (c) LAB operator own pairs ===')
for r in L['c']:
    print(f'  {r["w"]} {r["n"]:10s} centre ({r["cy"]:.0f},{r["cx"]:.0f}) NFA_reg {r["nfa"]:.4g} k {r["k"]} n_old {r["n_old"]} pe {r["pe"]:.4g} pc {r["pc"]:.3f} dism {r["un"]}')
print(f'  groups {len(L["c"])}; dismissed {sum(r["un"] for r in L["c"])}')

print('\n=== 5. FINAL operator: P_A and P_B separately ===')
def crit(r): return min(10*r['pa'], r['pb']/0.9)
for tab, rows in (('own pairs (c)', F['c']), ('foreign all (d)', F['d']), ('foreign NFA_reg <= 1 (d)', [r for r in F['d'] if r['nfa'] <= 1])):
    a = [r for r in rows if r['pa'] <= 0.01]; b = [r for r in rows if r['pb'] <= 0.01]; c = [r for r in rows if crit(r) <= 0.01]
    print(f'{tab}: n = {len(rows)}; P_A <= 0.01: {len(a)}; P_B <= 0.01: {len(b)}; min(10 P_A, P_B/0.9) <= 0.01: {len(c)}')
    for lab, s in (('P_A <= 0.01', a), ('P_B <= 0.01', b), ('min(10 P_A, P_B/0.9) <= 0.01', c)):
        for r in s:
            w2 = r.get('w2', '(own)')
            print(f'    [{lab}] {r["w"]} {r["n"]:10s} centre ({r["cy"]:.0f},{r["cx"]:.0f}) <- {w2} NFA_reg {r["nfa"]:.4g} k {r["k"]} nu {r["nu"]} '
                  f'n_old {r["n_old"]} P_A {r["pa"]:.4g} P_B {r["pb"]:.4g} P_e {r["pe"]:.4g} pc {r["pc"]:.3f} crit {crit(r):.4g} dism {r["un"]}')

print('\n=== recent groups submitted: runs/final vs runs/lab ===')
RF, RL = sys.argv[3], sys.argv[4]
nf = nl = 0; same = 0; diffs = []
for d in sorted(glob.glob(os.path.join(RF, 'w*'))):
    w = os.path.basename(d)
    A = pickle.load(open(os.path.join(RF, w, 'internals.pkl'), 'rb')); B = pickle.load(open(os.path.join(RL, w, 'internals.pkl'), 'rb'))
    for n in ('CC_recent', 'MLO_recent'):
        ga = A[n]['regions'] if A.get(n) is not None else []; gb = B[n]['regions'] if B.get(n) is not None else []
        nf += len(ga); nl += len(gb)
        ka = [(round(g['cy'], 6), round(g['cx'], 6), tuple(sorted(np.asarray(g['mem']).tolist())), round(g['score'], 9)) for g in ga]
        kb = [(round(g['cy'], 6), round(g['cx'], 6), tuple(sorted(np.asarray(g['mem']).tolist())), round(g['score'], 9)) for g in gb]
        if ka == kb: same += len(ka)
        else: diffs.append((w, n, ka, kb))
    for n in ('CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior'):
        if (A.get(n) is None) != (B.get(n) is None): diffs.append((w, n, 'presence differs')); continue
        if A.get(n) is None: continue
        if not np.array_equal(A[n]['S'], B[n]['S']): diffs.append((w, n, 'S differs'))
        for m in ('c', 'P', 'rad', 'A', 'S'):
            if not np.array_equal(A[n]['pl'][m], B[n]['pl'][m]): diffs.append((w, n, f'pl.{m} differs'))
        if not np.array_equal(A[n]['geo']['d'], B[n]['geo']['d']): diffs.append((w, n, 'geo.d differs'))
print(f'groups final {nf}, lab {nl}, identical (cy, cx, members, score): {same}; differences: {len(diffs)}')
for x in diffs[:20]: print('  ', x)
