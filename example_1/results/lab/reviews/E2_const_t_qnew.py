# E2_const_t_qnew.py : review E2. Q_NEW recounted from the per-body lists of k10_new.py (lab's k10_new_b3.npy, k10_new_x1.npy, and the
# review's re-run of b3 in /tmp/reviewE2/const_t/out), the scenarios for the two w18 ring pieces, and w18's new-body score
# -log10(n Q_NEW / (E_NEW / 2)), n = 8, E_NEW = 0.5. Also the counts by NFA_reg bin and the lucent-centred flag of the ring pieces.
# Run from the lab root. Writes nothing.
import sys, math, pickle, numpy as np
from scipy.stats import beta
sys.path.insert(0, 'work/scripts')
TM = 15.0; N_T, E = 8, 0.5
# columns: w, MLO, dr, nfa, y, x, A, S, inreg, paint, occ, dl, nb, dl2
RING = {(18, 0, 1974, 1781), (18, 1, 2352, 1946)}


def load(path):
    T = np.load(path); return T


def counts(T, e0=0.0, e1=0.01, amin=1.0):
    c = (T[:, 6] >= amin) & (T[:, 3] > e0) & (T[:, 3] <= e1)
    new = (T[:, 10] == 0) & (T[:, 13] > TM)
    f = c & (T[:, 2] == 0) & (T[:, 8] == 0); r = c & (T[:, 2] == 1)
    ring = np.array([(int(t[0]), int(t[1]), int(t[4]), int(t[5])) in RING for t in T])
    return dict(f_n=int(f.sum()), f_new=int((f & new).sum()), f_ring=int((f & ring).sum()), f_ring_new=int((f & ring & new).sum()),
                r_n=int(r.sum()), r_new=int((r & new).sum()), f_new_list=[tuple(int(v) for v in t[[0, 1, 4, 5]]) + (round(float(t[6]), 2), float(t[3])) for t in T[f & new]],
                r_new_list=[tuple(int(v) for v in t[[0, 1, 4, 5]]) + (round(float(t[6]), 2), float(t[3])) for t in T[r & new]])


def q(k, n): return (k+0.5)/(n+1)
def score(Q, n=N_T): return -math.log10(n*Q/(E/2))
def cp(k, n): return (beta.ppf(.05, k, n-k+1) if k else 0.0, beta.ppf(.95, k+1, n-k))


if __name__ == '__main__':
    for nm, path in (('b3 (lab file)', 'work/r2/k10_new_b3.npy'), ('b3 (review re-run, current code)', '/tmp/reviewE2/const_t/out/k10_new_b3.npy'),
                     ('x1 (lab file = re-run)', 'work/r2/k10_new_x1.npy')):
        T = load(path); C = counts(T)
        print(f'{nm}: bodies >= 1 mm2, NFA_reg <= 0.01, NEW\' (one body is not two)')
        print(f'  forward outside targets: {C["f_new"]}/{C["f_n"]} (of which ring pieces {C["f_ring_new"]}/{C["f_ring"]}); reversed {C["r_new"]}/{C["r_n"]}')
        print(f'  forward new: {C["f_new_list"]}; reversed new: {C["r_new_list"]}')
        k0, n0 = C['f_new']-C['f_ring_new']+C['r_new'], C['f_n']-C['f_ring']+C['r_n']
        sc = (('(a) as reported: ring pieces dropped from numerator and denominator', k0, n0),
              ('(b) ring pieces tested, not new (clause iii)', k0, n0+C['f_ring']),
              ('(c) ring pieces counted as false new', k0+C['f_ring_new'], n0+C['f_ring']))
        for lab, k, n in sc:
            Q = q(k, n); lo, hi = cp(k, n)
            print(f'  {lab}: k {k} n {n} Q_NEW {Q:.4f} (CP90 {lo:.4f}-{hi:.4f}) -> w18 score {score(Q):+.3f} (over CP90 {score(hi):+.2f} .. {score(lo) if lo > 0 else float("inf"):+.2f}); '
                  f'largest n_tested answered {int(E/2/Q)}')
        print('  by NFA_reg bin (bodies >= 1 mm2; forward outside targets incl. ring pieces | reversed):')
        for e0, e1 in ((0, 1e-3), (0, 0.01), (0, 0.1), (0, 1.0), (0.01, 1.0)):
            C2 = counts(T, e0, e1); print(f'    ({e0:g}, {e1:g}]: forward {C2["f_new"]}/{C2["f_n"]} (ring {C2["f_ring_new"]}) | reversed {C2["r_new"]}/{C2["r_n"]}')
        print()
    # lucent-centred flag of the ring pieces in the caches
    from objlib import load as oload, B
    for tag in ('b3', 'x1'):
        L = oload(tag, 'w18', target=False)
        for v, (y, x) in (('CC', (1974, 1781)), ('MLO', (2352, 1946))):
            d = L[v+'_recent']; i = int(np.argmin(np.hypot(d['o'][:, 0]-y, d['o'][:, 1]-x)))
            lc = d['T'][d['ib'][i], B['lc']] if d['ib'][i] >= 0 and 'lc' in B else None
            print(f'  cache {tag} w18 {v} recent ({y},{x}): nearest object ({d["o"][i,0]:.0f},{d["o"][i,1]:.0f}) A {d["A"][i]:.2f} S {d["S"][i]:.1f} lucent-centred (lc) {lc}')
