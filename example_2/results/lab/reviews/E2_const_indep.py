"""E2_const: independent re-estimation (own code, from the definitions in reports/FINAL_REPORT.md sections 4.7, 4.9, 5)
of the kind-E constants of operators/final/model.py. Reads lab files only; writes /tmp/revE2/const/indep.txt.
  (i)   per-frame ML of (a_k, q_k) on the target candidates -> across-frame mean/sd -> Gamma / 'Beta' by the lab rule
  (ii)  mine sites in view per registered frame from layouts.pkl (own projection) -> Gamma by moments
  (iii) candidates per answered object (the 3.4) from the final operator (port.pkl of E2_const_port.py) and pipeline runs
  (iv)  spacing laws (m, sigma, eta) for answered / missed boxes
python3 -B reviews/E2_const_indep.py"""
import os, sys, pickle, numpy as np
from scipy.optimize import minimize
sys.dont_write_bytecode = True
OUT = '/tmp/revE2/const/indep.txt'; lines = []
def pr(s=''): lines.append(s); print(s)
fids = sorted(os.listdir('data'))
TG = {f: np.load('data/%s/frame_target.npz' % f, allow_pickle=True) for f in fids}
def session(f): n = int(f[1:]); return 'morning' if n <= 75 else ('noon' if n <= 158 else 'afternoon')
def inbox(y, x, b): return (y >= b[0] - 2) & (y <= b[2] + 2) & (x >= b[1] - 2) & (x <= b[3] + 2)
runs = {r: pickle.load(open('work/r2/runs/%s/fit.pkl' % r, 'rb'))['res'] for r in ['c8_A', 'c10_P']}
cache = pickle.load(open('work/r2/cache/o3.pkl', 'rb'))['objs']

# ------------------------------------------------------------------ (i) per-frame ML of (a, q)
def umin_of(Uc, band):
    um = np.zeros((4, Uc.shape[1]))
    for b in range(4):
        m = band == b
        if m.any(): um[b] = -np.log(np.maximum((Uc[m] > 0).mean(0), 1e-6))
    return um
def negll(th, u, um):
    a, q = th; e = np.maximum(u - um, 0)
    lr = np.where(u > 0, q * a * np.exp(np.clip((1 - a) * e + um, -60, 60)), 0.0) + (1 - q)   # mine density / background density
    return -np.log(lr).sum()
def ml_direct(u, um):
    best = None
    for a0 in (0.05, 0.2, 0.6):
        for q0 in (0.3, 0.7, 0.95):
            r = minimize(negll, [a0, q0], args=(u, um), bounds=[(1e-3, 1.0), (0.02, 0.999)], method='L-BFGS-B')
            if best is None or r.fun < best.fun: best = r
    return best.x
def targets(f, how):
    """indices + U + band of the target of every box. how: 'c8_A'/'c10_P' = lab rule (objects of that run; each object
    goes to the first box containing it; the target is the object with the largest posterior log-odds L; evidence = its
    founder's), 'fitfree' = among all candidates in the box, the one with the largest U_V + U_Th (no fit used)"""
    B = TG[f]['boxes'].astype(float)
    if how in runs:
        r = runs[how][f]; y, x, key, U, band = r['y'], r['x'], r['L'], r['U'], r['band']
    else:
        pk = cache[f]['pk']; y, x = pk[:, 0], pk[:, 1]; U = runs['c8_A'][f]['cand']['U']; band = pk[:, 4].astype(int); key = U.sum(1)
    owner = -np.ones(len(y), int)
    for i, b in enumerate(B):
        m = inbox(y, x, b) & (owner < 0); owner[m] = i
    sel = [np.nonzero(owner == i)[0][np.argmax(key[owner == i])] for i in np.unique(owner[owner >= 0])]
    return np.array(sel, int), U, band
def summarise(R, w, tag):
    out = {}
    for k, nm in ((0, 'V'), (1, 'Th')):
        for j, par in ((1 + 2 * k, 'a'), (2 + 2 * k, 'q')):
            mu = np.average(R[:, j], weights=w); sd = np.sqrt(np.average((R[:, j] - mu) ** 2, weights=w))
            if par == 'a': out['a_' + nm] = (mu, sd, (mu / sd) ** 2, mu / sd ** 2)
            else:
                kk = max(mu * (1 - mu) / sd ** 2 - 1, 1.0); A_, B_ = 1 + mu * kk, 1 + (1 - mu) * kk
                bm = A_ / (A_ + B_); bsd = np.sqrt(A_ * B_ / ((A_ + B_) ** 2 * (A_ + B_ + 1)))
                out['q_' + nm] = (mu, sd, A_, B_, bm, bsd)
    pr('  %s: frames %d, targets %d' % (tag, len(R), int(w.sum())))
    for nm in ('V', 'Th'):
        m, s, sh, rt = out['a_' + nm]; pr('     a_%-2s mean %.3f sd %.3f -> Gamma(%.2f, %.2f)' % (nm, m, s, sh, rt))
    for nm in ('V', 'Th'):
        m, s, A_, B_, bm, bsd = out['q_' + nm]
        pr('     q_%-2s mean %.3f sd %.3f -> lab rule Beta(1+mu*k, 1+(1-mu)*k) = Beta(%.2f, %.2f): its mode %.3f, its mean %.3f, its sd %.3f' % (nm, m, s, A_, B_, m, bm, bsd))
    return out
pr('(i) prior of a and q: per-frame ML on the targets of frames with >= 4 targets; mean/sd weighted by targets per frame')
for how in ('c8_A', 'c10_P', 'fitfree'):
    for meth in ('direct', 'lab_em200'):
        rows = []; sess = []
        for f in fids:
            sel, U, band = targets(f, how)
            if len(sel) < 4: continue
            Uc = runs['c8_A'][f]['cand']['U']; bc = cache[f]['pk'][:, 4].astype(int); um = umin_of(Uc, bc)
            row = [len(sel)]
            for k in range(2):
                u = U[sel, k]; umk = um[band[sel], k]
                if meth == 'direct': row += list(ml_direct(u, umk))
                else:   # the lab's fixed 200-step EM from (0.2, 0.8), re-written
                    a, q = 0.2, 0.8; e = np.maximum(u - umk, 0)
                    for _ in range(200):
                        sh = np.where(u > 0, q * a * np.exp((1 - a) * e + umk), 0.0); t = sh / (sh + 1 - q)
                        a = min(max(t.sum() / max((t * e).sum(), 1e-9), 1e-3), 1.0); q = min(max(t.mean(), 0.02), 0.999)
                    row += [a, q]
            rows.append(row); sess.append(session(f))
        R = np.array(rows, float); w = R[:, 0]
        summarise(R, w, 'targets=%s, ML=%s' % (how, meth))
        if how == 'c8_A' and meth == 'direct':
            S = np.array(sess)
            pr('     unweighted: ' + '  '.join('%s mean %.3f sd %.3f' % (n, R[:, j].mean(), R[:, j].std()) for j, n in ((1, 'a_V'), (2, 'q_V'), (3, 'a_Th'), (4, 'q_Th'))))
            pr('     q_V at the clip 0.999 in %d of %d frames; a_Th at the clip 1 in %d' % ((R[:, 2] > 0.998).sum(), len(R), (R[:, 3] > 0.999).sum()))
            for s in ('morning', 'noon', 'afternoon'):
                m = S == s; pr('     %-9s frames %3d  a_V %.3f  a_Th %.3f  q_Th %.3f (weighted means)' % (s, m.sum(), np.average(R[m, 1], weights=w[m]), np.average(R[m, 3], weights=w[m]), np.average(R[m, 4], weights=w[m])))

# ------------------------------------------------------------------ (ii) sites in view
pr(); pr('(ii) mine sites in view per registered frame (own projection z = (z_map - c)/a of every session site)')
L = pickle.load(open('work/r2/layout/layouts.pkl', 'rb')); H, W = L['H'], L['W']
def in_view(f, margin=0.0, min_boxed=0):
    fr = L['frames'][f]; a, c = fr['G']; n = 0
    for sid, s in L['sites'].items():
        if s['sess'] != fr['sess'] or int(s['n_boxed']) < min_boxed: continue
        z = (complex(*s['map_xy']) - c) / a; x, y = z.real, z.imag
        n += (-0.5 + margin <= x <= W - 0.5 - margin) and (-0.5 + margin <= y <= H - 0.5 - margin)
    return n
reg = [f for f in fids if L['frames'][f]['registered']]
sys.path.insert(0, 'work/r2/layout'); import layout_tools as lt
nv = np.array([in_view(f) for f in reg], float); nlt = np.array([len(lt.sites_in_view(f)) for f in reg], float)
pr('  registered frames %d; own count == layout_tools.sites_in_view in %d frames' % (len(reg), (nv == nlt).sum()))
def gam(v, tag):
    m, s0, s1 = v.mean(), v.std(), v.std(ddof=1)
    pr('  %-48s mean %.2f sd %.2f (ddof 1: %.2f) -> Gamma by moments shape %.2f rate %.3f (ddof 1: %.2f, %.3f)' % (tag, m, s0, s1, (m / s0) ** 2, m / s0 ** 2, (m / s1) ** 2, m / s1 ** 2))
gam(nv, 'all sites, centre in frame')
for s in ('morning', 'noon', 'afternoon'): gam(nv[np.array([session(f) == s for f in reg])], '  %s' % s)
gam(np.array([in_view(f, min_boxed=2) for f in reg], float), 'sites boxed in >= 2 frames')
gam(np.array([len(TG[f]['boxes']) for f in fids], float), 'boxes per frame (all 217 frames)')
gam(np.array([len(TG[f]['boxes']) for f in reg], float), 'boxes per registered frame')

# ------------------------------------------------------------------ (iii) candidates per answered object
pr(); pr('(iii) candidates per answered object (uses no boxes: only candidate and object log-odds of a fit)')
def cbar(items, tag):
    a = np.array(items, float)
    pr('  %-34s frames %d: answered candidates / answered objects pooled %.3f (per-frame median %.2f); sum of candidate posteriors / answered objects pooled %.3f' %
       (tag, len(a), a[:, 0].sum() / a[:, 2].sum(), np.median(a[a[:, 2] > 0, 0] / a[a[:, 2] > 0, 2]), a[:, 1].sum() / a[:, 2].sum()))
sig = lambda v: 1 / (1 + np.exp(-np.clip(v, -50, 50)))
for r in ('c8_A', 'c10_P'):
    cbar([((x['cand']['L'] >= 0).sum(), sig(x['cand']['L']).sum(), (x['L'] >= 0).sum()) for x in runs[r].values()], 'pipeline run ' + r)
PORT = '/tmp/revE2/const/port.pkl'; Pf = pickle.load(open(PORT, 'rb')) if os.path.exists(PORT) else None
if Pf:
    cbar([((x['Lc'] >= 0).sum(), sig(x['Lc']).sum(), (x['Ls'] >= 0).sum()) for x in Pf.values()], 'final operator (PARAMS)')
    # mines (boxes) answered: answered candidates per answered box (uses boxes; for comparison only)
    nc = no = 0
    for f, x in Pf.items():
        T = x['T']; ob = x['ob']
        for b in TG[f]['boxes'].astype(float):
            mo = inbox(ob[:, 0], ob[:, 1], b) & (ob[:, 2] >= 0)
            if mo.any(): no += 1; nc += int((inbox(T[:, 0], T[:, 1], b) & (x['Lc'] >= 0)).sum())
    pr('  final operator, boxes answered by an object: %d; answered candidates inside them (box +-2 px): %.3f per box (uses boxes)' % (no, nc / max(no, 1)))

# ------------------------------------------------------------------ (iv) spacing laws
pr(); pr('(iv) spacing laws: anchors = objects with sensor log-odds >= 0; d0 = median NN distance of anchors (>= 4, cv < 0.5)')
def laws(get, tag):
    rows = []; rows2 = []
    for f in fids:
        y, x, Ls = get(f); A = np.nonzero(Ls >= 0)[0]
        if len(A) < 4: continue
        P_ = np.column_stack([y[A], x[A]]); D = np.hypot(P_[:, 0][:, None] - P_[:, 0][None], P_[:, 1][:, None] - P_[:, 1][None]); np.fill_diagonal(D, np.inf)
        nn = D.min(1); d0 = np.median(nn)
        if nn.std() / nn.mean() >= 0.5: continue
        for b in TG[f]['boxes'].astype(float):
            ib = inbox(P_[:, 0], P_[:, 1], b); cy, cx = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
            d = np.hypot(P_[:, 0] - cy, P_[:, 1] - cx); d[ib] = np.inf; rows.append((ib.any(), d.min() / d0))
            if ib.any():   # as the operator applies it: from the answering anchor (nearest to the box centre) to the nearest OTHER anchor
                j = np.nonzero(ib)[0][np.argmin(np.hypot(P_[ib, 0] - cy, P_[ib, 1] - cx))]; dd = D[j].copy(); dd[ib] = np.inf; rows2.append(dd.min() / d0)
    R = np.array(rows, float)
    def fitlaw(r):
        lr = np.log(r); m = np.median(lr); s = 1.4826 * np.median(np.abs(lr - m)); return m, s, (np.abs(lr - m) > 3 * s).mean(), len(r)
    pr('  %s' % tag)
    for nm, sel in (('missed (not answered)', R[:, 0] == 0), ('answered', R[:, 0] == 1)):
        pr('     %-22s n %4d  m %.3f  sigma %.3f  eta %.3f' % ((nm,) + (fitlaw(R[sel, 1])[3],) + fitlaw(R[sel, 1])[:3]))
    pr('     %-22s n %4d  m %.3f  sigma %.3f  eta %.3f   (rho from the answering anchor, other anchors of the box excluded)' % (('answered, anchor-based', fitlaw(np.array(rows2))[3]) + fitlaw(np.array(rows2))[:3]))
laws(lambda f: (runs['c10_P'][f]['y'], runs['c10_P'][f]['x'], runs['c10_P'][f]['L']), 'objects of pipeline run c10_P (the lab\'s source)')
if Pf: laws(lambda f: (Pf[f]['ob'][:, 0], Pf[f]['ob'][:, 1], Pf[f]['Ls']), 'sensor-only objects of the final operator (PARAMS)')
open(OUT, 'w').write('\n'.join(lines) + '\n')
