# k10_measure.py [grtag=b3] : K8/K9/K10, measurement before any rule.
#  A. registration of the two exams of a view on their common objects (temporal.register) at three levels of the objects (S >= ln 7, 0, -1.5);
#     NFA_reg of the same woman against the NFA_reg obtained with the prior of each other woman (the null, measured).
#  B. under the registration (or, without one, the nipple frames as they are): for every object with S >= S_GROUP of one exam, the highest score
#     of an object of the other exam within RES (forward: recent object -> prior exam; reversed: prior object -> recent exam), and whether
#     its place is inside the breast of the other exam at all.
#  -> stdout; work/r2/k10_<tag>.npy rows (woman, view(0 CC, 1 MLO), direction(0 forward, 1 reversed), registered, y, x, S, area mm2, bodies,
#     paint, in a target region, S of the counterpart (-inf: none), inside the other breast, nfa of the registration)
#     work/r2/k10_reg_<tag>.pkl  (w, view) -> dict(level, m, nfa, alpha, t, chance = list of nfa with the other women)
import sys, math, pickle, numpy as np
sys.path.insert(0, 'work/scripts')
from objlib import *
tag = sys.argv[1] if len(sys.argv) > 1 else 'b3'
if len(sys.argv) > 2: temporal.T_MAX = float(sys.argv[2]); tag_out = tag+'_T'+sys.argv[2]
else: tag_out = tag
LEVELS = (math.log(7), 0.0, -1.5); S_GROUP = -3.0; RES = temporal.RES; EPS = 1.0
D = {w: load(tag, w, target=True) for w in WOMEN}
AREA = {(w, im): temporal.breast_area(D[w][im]['geo']) for w in WOMEN for im in IM}


def thin(P, S, d=2*RES):
    """landmarks: by decreasing score, an object is kept when no kept object is within d (a cluster is one landmark)."""
    keep = []
    for i in np.argsort(-S, kind='stable'):
        if all(math.hypot(P[i, 0]-P[j, 0], P[i, 1]-P[j, 1]) >= d for j in keep): keep.append(i)
    return P[np.array(keep, int)] if keep else P[:0]


THIN = {}
def lm(w, im, lv):
    if (w, im, lv) not in THIN:
        d = D[w][im]; a = d['S'] >= lv; THIN[(w, im, lv)] = thin(d['P'][a], d['S'][a])
    return THIN[(w, im, lv)]


def reg_best(w, u, v):
    """recent image of w against the prior of u: the registration of smallest NFA over the levels (NFA multiplied by the number of levels)."""
    best = None
    for lv in LEVELS:
        r = temporal.register(lm(w, v+'_recent', lv), lm(u, v+'_prior', lv), AREA[(u, v+'_prior')])
        if r is None: continue
        r['nfa'] *= len(LEVELS); r['level'] = lv
        if best is None or r['nfa'] < best['nfa']: best = r
    return best


def inside(P, d):
    """nipple-frame points (mm) of image d: inside its breast?"""
    geo = d['geo']; M = geo['d'] > 0; q = geo['q']; nip, side = temporal.nipple(M, q)
    g = np.floor((P*np.array([1.0, side])+nip)/q).astype(int)
    ok = (g[:, 0] >= 0) & (g[:, 0] < M.shape[0]) & (g[:, 1] >= 0) & (g[:, 1] < M.shape[1])
    out = np.zeros(len(P), bool); out[ok] = M[g[ok, 0], g[ok, 1]]
    return out


def counterpart(Pa, ra, Pb, rb, Sb):
    """highest score of an object of b at the place of each object of a (-inf: none): the distance of the places, less the larger of the
    two radii, is within RES."""
    out = np.full(len(Pa), -np.inf)
    if len(Pa) == 0 or len(Pb) == 0: return out
    Dm = np.hypot(Pa[:, None, 0]-Pb[None, :, 0], Pa[:, None, 1]-Pb[None, :, 1])-np.maximum(ra[:, None], rb[None, :])
    return np.where(Dm <= RES, Sb[None, :], -np.inf).max(1)


REG = {}; rows = []
print('A. registration (level = score of the objects used; NFA over 3 levels; chance = NFA with the prior of each of the 37 other women)')
print('  woman view | level | n recent, n prior | m | NFA | alpha deg | shift mm | chance: min NFA, # NFA <= 1, # NFA <= 0.1')
for v in ('CC', 'MLO'):
    for w in WOMEN:
        R = D[w][v+'_recent']; Q = D[w][v+'_prior']; r = reg_best(w, w, v)
        ch = []
        for u in WOMEN:
            if u == w: continue
            c = reg_best(w, u, v); ch.append(c['nfa'] if c is not None else np.inf)
        ch = np.array(ch)
        if r is None: r = dict(m=0, nfa=np.inf, alpha=0.0, t=np.zeros(2), level=np.nan)
        r['chance'] = ch; REG[(w, v)] = r
        nr = len(lm(w, v+'_recent', r['level'])) if r['m'] else 0; nq = len(lm(w, v+'_prior', r['level'])) if r['m'] else 0
        print('  %s %-3s | %5.2f | %3d, %3d | %3d | %9.2e | %5.1f | (%5.1f, %5.1f) | %9.2e, %d, %d' % (w, v, r['level'], nr, nq, r['m'], r['nfa'], math.degrees(r['alpha']), r['t'][0], r['t'][1], ch.min(), (ch <= 1).sum(), (ch <= 0.1).sum()), flush=True)
        ok = r['nfa'] <= EPS
        # B. status of the objects, both directions, in the recent frame
        ar = R['S'] >= S_GROUP; aq = Q['S'] >= S_GROUP
        Pq = temporal.carry(Q['P'], r) if ok else Q['P']
        Pr_in_q = temporal._rot(R['P']-r['t'], -r['alpha']) if ok else R['P']          # recent objects in the frame of the prior
        fr = counterpart(R['P'][ar], R['rad'][ar], Pq, Q['rad'], Q['S']); inq = inside(Pr_in_q[ar], Q)
        rv = counterpart(Pq[aq], Q['rad'][aq], R['P'], R['rad'], R['S']); inr = inside(Pq[aq], R)
        for (dd, a, cp, ins, dr) in ((R, ar, fr, inq, 0), (Q, aq, rv, inr, 1)):
            o = dd['o'][a]
            for i in range(len(o)):
                rows.append((int(w[1:]), v == 'MLO', dr, ok, o[i, 0], o[i, 1], dd['S'][a][i], dd['A'][a][i], dd['nb'][a][i], dd['paint'][a][i], dd['inreg'][a][i], cp[i], ins[i], r['nfa']))
T = np.array(rows, float); np.save(f'work/r2/k10_{tag_out}.npy', T); pickle.dump(REG, open(f'work/r2/k10_reg_{tag_out}.pkl', 'wb'))
nf = np.array([REG[k]['nfa'] for k in REG]); allch = np.concatenate([REG[k]['chance'] for k in REG])
print('\nregistered image pairs (NFA <= eps), same woman, and share of the %d pairs with another woman:' % len(allch))
for e in (10, 1, 0.1, 0.01, 1e-3): print('  eps %g: same woman %d of %d | other women %.4f (%d)' % (e, (nf <= e).sum(), len(nf), (allch <= e).mean(), (allch <= e).sum()))

W, V, DR, OK, Y, X, S, A, NB, PT, INR, CP, INS = (T[:, i] for i in range(13))
ans = S >= math.log(7)
CL = (('fine (no body)', A == 0), ('body < 0.3 mm2', (A > 0) & (A < 0.3)), ('body 0.3-1', (A >= 0.3) & (A < 1)), ('body 1-3', (A >= 1) & (A < 3)), ('body >= 3', A >= 3))


def share(sel, lvl=S_GROUP):
    n = int(sel.sum()); k = int((sel & (CP < lvl)).sum())
    return '%3d/%3d' % (k, n) + (' (%.2f)' % (k/n) if n else '       ')


for okv, name in ((1, 'REGISTERED pairs'), (0, 'pairs NOT registered (nipple frames as they are, RES %.0f mm)' % RES)):
    print(f'\nB. {name}: answers (S >= ln 7) without a counterpart (S >= {S_GROUP:g}) within {RES:g} mm in the other exam; only objects whose place is inside the other breast')
    print('  class | forward, outside target regions | forward, inside target regions | reversed (prior answers not in the recent exam)')
    base = ans & (OK == okv) & (INS == 1)
    for nm, c in CL+(('all', np.ones(len(T), bool)),):
        print('  %-15s | %s | %s | %s' % (nm, share(base & c & (DR == 0) & (INR == 0)), share(base & c & (DR == 0) & (INR == 1)), share(base & c & (DR == 1))))
    out = ans & (OK == okv) & (INS == 0)
    print('  answers whose place is outside the other breast: forward %d, reversed %d' % ((out & (DR == 0)).sum(), (out & (DR == 1)).sum()))
reg = ans & (OK == 1) & (INS == 1) & np.isfinite(CP)
for dr, nm in ((0, 'forward'), (1, 'reversed')):
    d = (S-CP)[reg & (DR == dr)]
    if len(d): print('score difference (object - best counterpart), %s, n %d: median %.2f, 1.4826 MAD %.2f, q05 %.2f, q25 %.2f, q75 %.2f, q95 %.2f' % (nm, len(d), np.median(d), 1.4826*np.median(np.abs(d-np.median(d))), *np.quantile(d, [.05, .25, .75, .95])))
print('\nNEW bodies (registered pairs, forward, answers with a body, no counterpart S >= %g within %g mm), by area:' % (S_GROUP, RES))
new = ans & (OK == 1) & (INS == 1) & (DR == 0) & (A > 0) & (CP < S_GROUP)
for i in np.nonzero(new)[0][np.argsort(-A[new])]:
    print('  w%02d %-3s (%4d,%4d) S %5.1f area %5.2f mm2 bodies %d paint %d in target region %d' % (W[i], 'MLO' if V[i] else 'CC', Y[i], X[i], S[i], A[i], NB[i], PT[i], INR[i]))
print('\nGONE bodies (registered pairs, reversed: prior answers with a body, nothing in the recent exam), by area:')
gone = ans & (OK == 1) & (INS == 1) & (DR == 1) & (A > 0) & (CP < S_GROUP)
for i in np.nonzero(gone)[0][np.argsort(-A[gone])]:
    print('  w%02d %-3s prior (%4d,%4d) S %5.1f area %5.2f mm2 bodies %d paint %d in target region %d' % (W[i], 'MLO' if V[i] else 'CC', Y[i], X[i], S[i], A[i], NB[i], PT[i], INR[i]))
