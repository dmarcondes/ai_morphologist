"""Reviewer E3 (constants), part (b): independent re-estimates of the chain constants, with my own code for the
matching to the targets/layout, the per-frame fits (direct maximum likelihood by scipy, not EM), the across-frame laws,
the main group, the pattern law and the spacing laws.
Inputs:
  * the DELIVERED model operators/final/model.py (loaded by path; never on sys.path), run on a copy of the final
    candidate tables (cache fin2) with its own PARAMS: final answers, candidate evidences U, candidate log-odds Lc,
    object log-odds before the spacing law (L_sensor);
  * /tmp/revE3/const/stash_B.pkl (the run the lab's chain uses for c) and stash_C.pkl (the weak-prior object run the
    lab's chain uses for the object priors: object statistic z), written by reviews/E3_const_chain.py;
  * boxes (data/*/frame_target.npz) and the repaired layout (work/r3/layout/layouts.pkl), projected by my own code.
  python3 -B reviews/E3_const_indep.py"""
import os, sys, pickle, importlib.util, numpy as np
from scipy.optimize import minimize
from scipy.sparse.csgraph import connected_components
LAB = '/lab'; ST = '/tmp/revE3/const'; MR = ST + '/root'
sp = importlib.util.spec_from_file_location('E3_final_model', LAB + '/operators/final/model.py'); FM = importlib.util.module_from_spec(sp); sp.loader.exec_module(FM); PP = FM.PARAMS
ev = importlib.util.spec_from_file_location('E3_evalmines', LAB + '/work/lib/evalmines.py'); EV = importlib.util.module_from_spec(ev); ev.loader.exec_module(EV)
FIDS = ['f%04d' % i for i in range(1, 218)]
def sess(f): n = int(f[1:]); return 0 if n <= 75 else (1 if n <= 158 else 2)
lay = pickle.load(open(LAB + '/work/r3/layout/layouts.pkl', 'rb'))
TG = {f: (lambda t: (t['boxes'].astype(float), np.array([str(c) for c in t['classes']])))(np.load(LAB + '/data/%s/frame_target.npz' % f, allow_pickle=True)) for f in FIDS}
def mines_in_view(f):
    """boxes of the frame + layout sites (any kind) in view and NOT boxed in this frame, with tolerance 0.5 frame AT size"""
    fr = lay['frames'][f]; B = TG[f][0]; out = [('box', b) for b in B]
    if not fr['registered']: return None
    a, c = fr['G']; ids = [q for q, s in lay['sites'].items() if s['sess'] == fr['sess']]
    z = np.array([complex(*lay['sites'][q]['map_xy']) for q in ids]); p = (z - c) / a; y, x = p.imag, p.real
    inv = (x >= -0.5) & (x <= lay['W'] - 0.5) & (y >= -0.5) & (y <= lay['H'] - 0.5); boxed = set(fr['box_sites'][fr['box_sites'] >= 0].tolist())
    for q, yy, xx, i in zip(ids, y, x, inv):
        if i and q not in boxed: out.append(('site', (yy, xx, 0.5 * float(fr['scale']))))
    return out
def pick(kind, g, y, x, score):
    if kind == 'box': m = (y >= g[0] - 2) & (y <= g[2] + 2) & (x >= g[1] - 2) & (x <= g[3] + 2)
    else: m = np.hypot(y - g[0], x - g[1]) <= g[2]
    if not m.any(): return -1
    j = np.nonzero(m)[0]; return int(j[np.argmax(score[j])])
def ml_lehmann(e, pos, off):
    """maximise sum log[(1-q) + q a exp((1-a) e + off) 1{pos}] over a in (0,1], q in (0,1) (direct, L-BFGS-B)"""
    def nll(t):
        a, q = t; s = np.where(pos, q * a * np.exp(np.clip((1 - a) * e + off, -60, 60)), 0.0); return -np.log(s + 1 - q).sum()
    best = None
    for a0, q0 in ((0.2, 0.8), (0.5, 0.5), (0.05, 0.95)):
        o = minimize(nll, [a0, q0], method='L-BFGS-B', bounds=[(1e-3, 1.0), (0.02, 0.999)])
        if best is None or o.fun < best.fun: best = o
    return best.x
def across(R, w, label):
    mu = np.average(R[:, 0], weights=w); sd = np.sqrt(np.average((R[:, 0] - mu) ** 2, weights=w))
    mq = np.average(R[:, 1], weights=w); sq = np.sqrt(np.average((R[:, 1] - mq) ** 2, weights=w)); k = mq * (1 - mq) / sq ** 2 - 1
    ga = ((mu / sd) ** 2, mu / sd ** 2); be_lab = (1 + mq * max(k, 1.0), 1 + (1 - mq) * max(k, 1.0)); be_mom = (mq * k, (1 - mq) * k)
    print('  %s: frames %d ; a mean %.4f sd %.4f -> Gamma by moments (%.4f, %.4f) ; q mean %.4f sd %.4f -> Beta with mode = mean (lab form) (%.4f, %.4f) [its mean %.3f] ; Beta by moments (%.4f, %.4f)' % (
        label, len(R), mu, sd, *ga, mq, sq, *be_lab, be_lab[0] / sum(be_lab), *be_mom))
    A_, B_ = be_lab; print('     lab Beta (%.4f, %.4f): mean %.4f sd %.4f mode %.4f ; Gamma mode (shape-1)/rate = %.4f' % (A_, B_, A_ / (A_ + B_), np.sqrt(A_ * B_ / ((A_ + B_) ** 2 * (A_ + B_ + 1))), (A_ - 1) / (A_ + B_ - 2), (ga[0] - 1) / ga[1]))
    # unweighted, for reference
    print('     unweighted: a mean %.4f sd %.4f ; q mean %.4f sd %.4f' % (R[:, 0].mean(), R[:, 0].std(), R[:, 1].mean(), R[:, 1].std()))
# ======================= the delivered model on the final candidate tables
C = pickle.load(open(MR + '/work/r3/cache/fin2.pkl', 'rb')); names = C['names']
cache_f = ST + '/indep_delivered.pkl'
if os.path.exists(cache_f): D = pickle.load(open(cache_f, 'rb'))
else:
    D = {}
    for f in FIDS:
        out, info = FM.infer(C['T'][f], names, (512, 640), PP, True)
        T = info['T']; D[f] = dict(out=out, Lc=info['Lc'], U=info['U'], y=T[:, 0], x=T[:, 1], band=T[:, 4].astype(int), Ls=info['L_sensor'], oy=out[:, 0], ox=out[:, 1], r=info['r'])
    pickle.dump(D, open(cache_f, 'wb'))
E = np.zeros(3, int)
for f in FIDS: c = EV.count(D[f]['out'], 0.0, *TG[f]); E += [c['ap_miss'], c['at_miss'], c['fa']]
print('delivered model.py with its PARAMS on the copy of fin2: %d / %d / %d (sum %d)' % (*E, E.sum()))
# ======================= candidate priors (prior_a, prior_q)
print('\n=== candidate priors: per-frame direct ML of (a, q) on the mines in view (boxes + unboxed layout sites), delivered evidences U ===')
rows = {0: [], 1: []}; W_ = []; zv = []; nc = []
for f in FIDS:
    pts = mines_in_view(f)
    if pts is None or len(pts) < 4: continue
    d = D[f]; U = d['U']; band = d['band']; sc = U.sum(1); um = np.zeros((4, 2))
    for b in range(4): um[b] = -np.log(np.maximum((U[band == b] > 0).mean(0), 1e-6))
    Ui = np.zeros((len(pts), 2)); UMi = np.zeros((len(pts), 2))
    for i, (kind, g) in enumerate(pts):
        j = pick(kind, g, d['y'], d['x'], sc)
        if j >= 0: Ui[i] = U[j]; UMi[i] = um[band[j]]
        nc.append(j < 0)
    zv += list(Ui[:, 0] == 0); W_.append(len(pts))
    for g in range(2): rows[g].append(ml_lehmann(np.maximum(Ui[:, g] - UMi[:, g], 0), Ui[:, g] > 0, UMi[:, g]))
W_ = np.array(W_, float)
for g, nm in enumerate(('visible (V)', 'thermal (Th)')): across(np.array(rows[g]), W_, nm)
print('  PARAMS prior_a %s prior_q %s' % (PP['prior_a'], PP['prior_q']))
print('  mines in view (185 frames): %d ; share with zero visible evidence U_V = 0: %.3f ; share with no candidate within reach: %.3f' % (len(zv), np.mean(zv), np.mean(nc)))
# ======================= c
print('\n=== candidates per mine c ===')
B = pickle.load(open(ST + '/stash_B.pkl', 'rb')); sig = lambda v: 1 / (1 + np.exp(-np.clip(v, -50, 50)))
sc_ = sum(sig(B[f]['cand']['L']).sum() for f in FIDS); so_ = sum(sig(B[f]['L_sensor']).sum() for f in FIDS)
print('  lab definition on the run the chain uses (object_level "max", spacing none): sum sigma(Lc) / sum sigma(L_sensor) = %.4f / %.4f = %.4f' % (sc_, so_, sc_ / so_))
sc2 = sum(sig(D[f]['Lc']).sum() for f in FIDS); so2 = sum(sig(D[f]['Ls']).sum() for f in FIDS)
print('  same ratio on the DELIVERED operator (level-3 objects, its PARAMS): %.4f / %.4f = %.4f' % (sc2, so2, sc2 / so2))
nb = []; nbp = []
for f in FIDS:
    d = D[f]; p = sig(d['Lc'])
    for b in TG[f][0]:
        m = (d['y'] >= b[0] - 2) & (d['y'] <= b[2] + 2) & (d['x'] >= b[1] - 2) & (d['x'] <= b[3] + 2); nb.append(m.sum()); nbp.append(p[m].sum())
nb = np.array(nb); nbp = np.array(nbp)
print('  with the targets: candidates inside a box (+-2 px), mean %.2f (median %.1f) ; posterior mass inside a box, mean %.2f ; boxes with no candidate %d of %d' % (nb.mean(), np.median(nb), nbp.mean(), (nb == 0).sum(), len(nb)))
# ======================= object priors
print('\n=== object priors: per-frame direct ML on the object statistic z of the mines in view (lab weak-prior object run, stash_C) ===')
Cs = pickle.load(open(ST + '/stash_C.pkl', 'rb')); R = []; W2 = []
for f in FIDS:
    pts = mines_in_view(f)
    if pts is None or len(pts) < 4: continue
    r = Cs[f]; z = r['obj']['z']; zi = np.zeros(len(pts))
    for i, (kind, g) in enumerate(pts):
        j = pick(kind, g, r['y'], r['x'], z)
        if j >= 0: zi[i] = z[j]
    R.append(ml_lehmann(zi, zi > 0, 0.0)); W2.append(len(pts))
across(np.array(R), np.array(W2, float), 'objects')
print('  PARAMS obj_prior_a %s obj_prior_q %s' % (PP['obj_prior_a'], PP['obj_prior_q']))
# ======================= pattern law and spacing laws from the delivered operator's own answers
print('\n=== pattern law and spacing laws from the delivered operator (anchors = objects with L_sensor >= 0) ===')
def nnd(P): d = np.hypot(P[:, None, 0] - P[None, :, 0], P[:, None, 1] - P[None, :, 1]); np.fill_diagonal(d, np.inf); return d.min(1)
lc = [[], []]; srows = []; ses_of = []
for f in FIDS:
    d = D[f]; o = np.argsort(-d['out'][:, 2]); Ls = d['Ls']; y = d['oy']; x = d['ox']     # out is sorted by final L; Ls, r follow the same order
    A0 = np.nonzero(Ls >= 0)[0]
    if len(A0) < 4: continue
    P = np.column_stack([y[A0], x[A0]]); link = 3.0 * np.median(nnd(P))
    adj = np.hypot(P[:, None, 0] - P[None, :, 0], P[:, None, 1] - P[None, :, 1]) < link
    ncomp, lab_ = connected_components(adj, directed=False); cnt = np.bincount(lab_); k = int(np.argmax(cnt))
    if cnt[k] < 4 or (cnt == cnt[k]).sum() > 1: continue
    A = A0[lab_ == k]; nn = nnd(P[lab_ == k]); d0 = np.median(nn); cv = nn.std() / nn.mean()
    lc[0 if len(A) < 6 else 1].append(np.log(max(cv, 1e-3))); ses_of.append(sess(f))
    for b in TG[f][0]:
        inb = (y >= b[0] - 2) & (y <= b[2] + 2) & (x >= b[1] - 2) & (x <= b[3] + 2); ans = inb & (Ls >= 0)
        if ans.any(): j = np.nonzero(ans)[0][np.argmax(Ls[ans])]; py, px = y[j], x[j]
        elif inb.any(): j = np.nonzero(inb)[0][np.argmax(Ls[inb])]; py, px = y[j], x[j]
        else: py, px = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
        out_ = A[~inb[A]]
        if len(out_) == 0: continue
        rho = np.hypot(y[out_] - py, x[out_] - px).min() / d0; bd = min(py, px, 511 - py, 639 - px) / d0
        srows.append((bool(ans.any()), rho, 0 if bd < 0.5 else (1 if bd < 1.0 else 2), sess(f)))
for i, nm in enumerate(('fewer than 6 anchors', 'at least 6')):
    v = np.array(lc[i]); print('  ln cv, %s: n %d, mean %.4f, sd %.4f (ddof1 %.4f) ; median cv %.3f' % (nm, len(v), v.mean(), v.std(), v.std(ddof=1), np.exp(np.median(v))))
print('  frames with a main group: %d (by session %s) ; PARAMS pattern m %s s %s' % (len(ses_of), np.bincount(ses_of).tolist(), PP['spacing']['pattern']['m'], PP['spacing']['pattern']['s']))
S = np.array([(a, r, c) for a, r, c, s in srows], float)
def fit2(lr, cls):
    """direct ML of (1 - w_c) N(m, s) + w_c N(m2, s2) on ln rho, s2 >= s, one weight per border class"""
    def unpack(t): m, ls, m2, ld = t[:4]; s = np.exp(ls); s2 = s + np.exp(ld); w = 1 / (1 + np.exp(-np.array(t[4:7]))); return m, s, m2, s2, w
    def nll(t):
        m, s, m2, s2, w = unpack(t); wc = w[cls]
        f = (1 - wc) * np.exp(-0.5 * ((lr - m) / s) ** 2) / s + wc * np.exp(-0.5 * ((lr - m2) / s2) ** 2) / s2; return -np.log(f + 1e-300).sum()
    best = None; m0 = np.median(lr); s0 = 1.4826 * np.median(np.abs(lr - m0))
    for st in ([m0, np.log(s0), m0, np.log(2 * s0), 0, 0, 0], [m0, np.log(s0 / 2), m0 - 0.1, np.log(3 * s0), -1, -1, -1], [m0, np.log(s0), m0, -6, -5, -5, -5]):
        o = minimize(nll, st, method='Nelder-Mead', options=dict(maxiter=20000, maxfev=20000, xatol=1e-7, fatol=1e-9))
        if best is None or o.fun < best.fun: best = o
    m, s, m2, s2, w = unpack(best.x); return m, s, m2, s2, w, -best.fun
for flag, nm in ((1, 'answered'), (0, 'unanswered')):
    sel = S[:, 0] == flag; lr = np.log(np.maximum(S[sel, 1], 1e-6)); cls = S[sel, 2].astype(int)
    m, s, m2, s2, w, L2 = fit2(lr, cls); L1 = (-0.5 * ((lr - lr.mean()) / lr.std()) ** 2 - np.log(lr.std())).sum()
    q = PP['spacing']['ans' if flag else 'miss']; wl = np.array(q['w'])[cls]
    Llab = np.log((1 - wl) * np.exp(-0.5 * ((lr - q['m']) / q['s']) ** 2) / q['s'] + wl * np.exp(-0.5 * ((lr - q['m2']) / q['s2']) ** 2) / q['s2'] + 1e-300).sum()
    print('  %s boxes: log-lik (ln rho, up to a constant) at the PARAMS law %.2f ; at my class-weighted ML %.2f ; difference %.2f nats' % (nm, Llab, L2, L2 - Llab))
    print('  %s boxes: n %d (by border class %s) ; rho median %.3f max %.3f ; 2-component ML: core LN(%.4f, %.4f), wide LN(%.4f, %.4f), wide weight by class %s ; one log-normal LN(%.4f, %.4f) ; log-lik gain of 2 components %.2f nats' % (
        nm, sel.sum(), np.bincount(cls, minlength=3).tolist(), np.median(S[sel, 1]), S[sel, 1].max(), m, s, m2, s2, np.round(w, 4).tolist(), lr.mean(), lr.std(), L2 - L1))
print('  PARAMS ans %s ; miss %s' % (PP['spacing']['ans'], PP['spacing']['miss']))
