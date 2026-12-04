# E2_const_t_res.py : review E2 (constants of the time step). RES re-estimated under varied choices.
# Rebuilds the data of work/scripts/k22_mix.py (distance D from an answer, S >= ln 7, outside target regions, of one exam to the nearest object
# S >= -1.5 of the other, after registration NFA <= eps), fits the same mixture (same likelihood, same starts), and reports
# RES_q = sigma * sqrt(-2 ln(1 - q)) for q = 0.90 / 0.95 / 0.99 with a 90 % bootstrap over women (500 draws, seed 0).
# Variants: population (painted / all / unpainted / any body / body >= 1 mm2 / painted body), eps (1, 0.01), and the RES used by the
# REGISTRATION itself (1.5 / 2 / 3 mm: the registration maximises matches within RES, so D is conditioned on it).
# Run from the lab root. Writes only /tmp/reviewE2/const_t/.
import sys, math, pickle, numpy as np
from scipy.optimize import minimize
sys.path.insert(0, 'work/scripts')
from objlib import *
from scipy.stats import binom
OUT = '/tmp/reviewE2/const_t/'
LV = -1.5; LEVELS = (math.log(7), 0.0, -1.5)
REG = pickle.load(open('work/r2/k10_reg_x1.pkl', 'rb'))
DATA = {w: load('x1', w) for w in WOMEN}


def thin(P, S, d):
    keep = []
    for i in np.argsort(-S, kind='stable'):
        if all((P[i, 0]-P[j, 0])**2+(P[i, 1]-P[j, 1])**2 >= d*d for j in keep): keep.append(i)
    return P[np.array(keep, int)] if keep else P[:0]


def register(Pr, Pq, area, res):
    # temporal.register with res passed explicitly (its N_T also uses res)
    from scipy import ndimage as ndi
    TM, AM = temporal.T_MAX, temporal.A_MAX
    nr, nq = len(Pr), len(Pq)
    if nr == 0 or nq == 0: return None
    best = None; nb_ = int(2*TM)
    for a in range(-AM, AM+1):
        al = np.deg2rad(a); Q = temporal._rot(Pq, al)
        dy = Pr[:, None, 0]-Q[None, :, 0]; dx = Pr[:, None, 1]-Q[None, :, 1]; ok = (np.abs(dy) < TM) & (np.abs(dx) < TM)
        if not ok.any(): continue
        H = np.zeros((nb_, nb_)); np.add.at(H, (np.floor(dy[ok]+TM).astype(int), np.floor(dx[ok]+TM).astype(int)), 1)
        H = ndi.uniform_filter(H, 3, mode='constant'); k = np.unravel_index(np.argmax(H), H.shape)
        t = np.array([k[0]+0.5-TM, k[1]+0.5-TM]); D = np.hypot(dy-t[0], dx-t[1]); i, j = np.nonzero(D <= res)
        if len(i) == 0: continue
        t = t+np.array([np.median(dy[i, j]-t[0]), np.median(dx[i, j]-t[1])])
        d = np.hypot(dy-t[0], dx-t[1]).min(1); m = int((d <= res).sum()); e = float(d[d <= res].sum())
        if best is None or m > best[0] or (m == best[0] and e < best[1]): best = (m, e, a, t)
    if best is None or best[0] == 0: return None
    m, e, a, t = best
    p = 1-np.exp(-nq*np.pi*res*res/max(area, 1.0)); nt = (2*TM/res)**2*(2*AM+1)
    return dict(m=m, nfa=float(nt*binom.sf(m-1, nr, p)), alpha=np.deg2rad(a), t=t)


def reg_exams(L, v, res):
    R = L[v+'_recent']; Q = L[v+'_prior']; area = temporal.breast_area(Q['geo']); best = None
    for lv in LEVELS:
        a = R['S'] >= lv; b = Q['S'] >= lv
        if not a.any() or not b.any(): continue
        r = register(thin(R['P'][a], R['S'][a], 2*res), thin(Q['P'][b], Q['S'][b], 2*res), area, res)
        if r is None: continue
        r['nfa'] *= len(LEVELS)
        if best is None or r['nfa'] < best['nfa']: best = r
    return best


def rows_for(regs, eps):
    rows = []
    for (w, v), r in regs.items():
        if r is None or r['nfa'] > eps: continue
        L = DATA[w]; R = L[v+'_recent']; Q = L[v+'_prior']; Pq = temporal.carry(Q['P'], r)
        for (a, Pa, b, Pb, im) in ((R, R['P'], Q, Pq, v+'_prior'), (Q, Pq, R, R['P'], v+'_recent')):
            sa = (a['S'] >= math.log(7)) & ~a['inreg']; sb = b['S'] >= LV
            if not sa.any() or not sb.any(): continue
            Dm = np.hypot(Pa[sa][:, None, 0]-Pb[sb][None, :, 0], Pa[sa][:, None, 1]-Pb[sb][None, :, 1]).min(1)
            dens = sb.sum()/temporal.breast_area(L[im]['geo'])
            for i, d in enumerate(Dm): rows.append((d, dens, a['paint'][sa][i], a['A'][sa][i], WOMEN.index(w), a is Q))
    return np.array(rows)


def fit(T):
    d = np.maximum(T[:, 0], 0.02); lam = T[:, 1]

    def nll(th):
        p = 1/(1+math.exp(-th[0])); s2 = math.exp(2*th[1]); g = np.exp(-d*d/(2*s2))
        f = p*(d/s2)*g+(1-p+p*g)*2*lam*math.pi*d
        return -np.sum(np.log(f)-lam*math.pi*d*d)
    best = min((minimize(nll, x0, method='Nelder-Mead') for x0 in ((0.0, 0.0), (1.0, 0.5), (-1.0, -0.5))), key=lambda o: o.fun)
    return 1/(1+math.exp(-best.x[0])), math.exp(best.x[1])


QS = (0.90, 0.95, 0.99); K = {q: math.sqrt(-2*math.log(1-q)) for q in QS}


def report(name, X, nb=500, seed=0):
    if len(X) < 10: print(f'  {name}: n {len(X)} too few'); return None
    p, sg = fit(X); ws = np.unique(X[:, 4]); rng = np.random.default_rng(seed); B = []
    for _ in range(nb):
        pick = rng.choice(ws, len(ws)); Y = np.concatenate([X[X[:, 4] == w] for w in pick]); B.append(fit(Y))
    B = np.array(B); lo, hi = np.quantile(B[:, 1], (.05, .95))
    cov2 = 1-math.exp(-4/(2*sg*sg))
    s = (f'  {name:34s} n {len(X):3d} women {len(ws):2d} | p {p:.2f} | sigma {sg:.2f} ({lo:.2f}-{hi:.2f}) | 2 mm covers {cov2:.3f} '
         f'({1-math.exp(-4/(2*hi*hi)):.2f}-{1-math.exp(-4/(2*lo*lo)):.2f}) | RES_0.90 {sg*K[.90]:.2f} ({lo*K[.90]:.2f}-{hi*K[.90]:.2f})'
         f' | RES_0.95 {sg*K[.95]:.2f} ({lo*K[.95]:.2f}-{hi*K[.95]:.2f}) | RES_0.99 {sg*K[.99]:.2f} ({lo*K[.99]:.2f}-{hi*K[.99]:.2f})')
    print(s, flush=True); return p, sg, lo, hi


POPS = lambda T: (('painted, outside targets', T[:, 2] == 1), ('all answers, outside targets', T[:, 0] >= 0),
                  ('unpainted (image painted)', T[:, 2] == 0), ('any body (A > 0)', T[:, 3] > 0), ('body >= 1 mm2', T[:, 3] >= 1),
                  ('painted body (A > 0, paint 1)', (T[:, 3] > 0) & (T[:, 2] == 1)))
if __name__ == '__main__':
    print('A. registrations of the lab (k10_reg_x1.pkl, RES 2 mm)')
    for eps in (1.0, 0.01):
        T = rows_for(REG, eps); np.save(OUT+f'res_rows_eps{eps:g}.npy', T)
        print(f' eps {eps:g}: {len(T)} answers outside target regions')
        for nm, s in POPS(T): report(nm, T[s])
    print('\nB. registration redone with RES_reg = 1.5 / 2 / 3 mm (thinning 2 RES_reg, N_T with RES_reg), eps 1; fit unchanged (300 draws)')
    for rr in (1.5, 2.0, 3.0):
        regs = {(w, v): reg_exams(DATA[w], v, rr) for w in WOMEN for v in ('CC', 'MLO')}
        if rr == 2.0:
            same = sum(1 for k in regs if regs[k] is not None and REG[k]['m'] and abs(regs[k]['nfa']-REG[k]['nfa']) < 1e-9*max(1, REG[k]['nfa']))
            print(f'  (check: RES_reg 2 reproduces the NFA of {same} of 76 lab registrations)')
        T = rows_for(regs, 1.0); npair = sum(1 for k in regs if regs[k] is not None and regs[k]['nfa'] <= 1)
        print(f' RES_reg {rr}: {npair} pairs registered at NFA <= 1, {len(T)} answers')
        for nm, s in POPS(T)[:2]: report(nm, T[s], nb=300)
