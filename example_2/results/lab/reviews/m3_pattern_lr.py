"""Reviewer M r3: two ways of asking "were the anchors laid in a pattern?".
 (a) the operator's: the law of ln cv (4 dev-estimated numbers) against simulated random points -> P1;
 (b) the model's own: the likelihood ratio of the anchors' positions under the spacing law it already has,
     S = sum over the anchors of ln f_ans(rho_i)/f_bg(rho_i) (composite: each anchor against the others).
Dev frames (pattern present) against the same number of anchors thrown at random without overlap in the same frame.
-> /tmp/revM3/pattern_lr.txt"""
import sys, pickle, numpy as np
sys.path.insert(0, '/lab/reviews'); import m3_lib as L
M = L.M; lp = M.PARAMS['spacing']; shape = (512, 640)
preds, infos = pickle.load(open(L.OUT + '/base_full.pkl', 'rb'))
def stats(pts, h):
    mg = M._main_group(pts, lp)
    if mg is None: return None
    P = pts[mg]; n = len(P); nn = M._nn(P); d0 = float(np.median(nn)); cv = float(nn.std() / max(nn.mean(), 1e-9))
    P1 = M.pattern_probability(n, cv, h, shape, lp['pattern'])
    e = M._spacing_evidence(P[:, 0], P[:, 1], np.arange(n), d0, shape, lp, np.ones(n, bool))
    return n, cv, P1, float(e.sum()), float(e.mean())
def auc(a, b):
    a = np.asarray(a); b = np.asarray(b); return float((a[:, None] > b[None]).mean() + 0.5 * (a[:, None] == b[None]).mean())
rng = np.random.default_rng(7); dev = []; rnd = []
for f in L.FIDS:
    i = infos[f]; p = preds[f]; Ls = i['L_sensor']; A0 = np.nonzero(Ls >= 0)[0]
    if len(A0) < lp['min_anchors']: continue
    pts = np.column_stack([p[A0, 0], p[A0, 1]]); h = 2.0 * float(np.median(i['r'][A0])); s = stats(pts, h)
    if s is None: continue
    dev.append((L.SE.index(L.session(f)),) + s)
    for _ in range(3):
        Q = []
        while len(Q) < len(A0):
            c = rng.random(2) * [512, 640]
            if all(np.hypot(*(c - q)) >= h for q in Q): Q.append(c)
        s2 = stats(np.array(Q), h)
        if s2 is not None: rnd.append((L.SE.index(L.session(f)),) + s2)
D = np.array(dev); R = np.array(rnd); out = []
out.append('dev frames with a main group %d ; random sets with a main group %d' % (len(D), len(R)))
lg = lambda p: np.log(np.clip(p, 1e-6, 1 - 1e-6) / (1 - np.clip(p, 1e-6, 1 - 1e-6)))
out.append('AUC dev against random:  operator P1 (law of ln cv) %.3f | S = sum of the anchors'' own spacing evidences %.3f | S / n %.3f' % (auc(D[:, 3], R[:, 3]), auc(D[:, 4], R[:, 4]), auc(D[:, 5], R[:, 5])))
for lo, hi in ((4, 6), (6, 10), (10, 99)):
    d = D[(D[:, 1] >= lo) & (D[:, 1] < hi)]; r = R[(R[:, 1] >= lo) & (R[:, 1] < hi)]
    out.append('  main group of %d-%d anchors: dev %d, random %d | AUC P1 %.3f, S %.3f, S/n %.3f | median S: dev %.1f, random %.1f | median P1: dev %.2f, random %.2f' % (lo, hi - 1, len(d), len(r), auc(d[:, 3], r[:, 3]), auc(d[:, 4], r[:, 4]), auc(d[:, 5], r[:, 5]), np.median(d[:, 4]), np.median(r[:, 4]), np.median(d[:, 3]), np.median(r[:, 3])))
for s in range(3):
    d = D[D[:, 0] == s]; r = R[R[:, 0] == s]; out.append('  %s: AUC P1 %.3f, S %.3f ; dev frames with P1 < 1/2: %d of %d ; with S < 0: %d' % (L.SE[s], auc(d[:, 3], r[:, 3]), auc(d[:, 4], r[:, 4]), (d[:, 3] < 0.5).sum(), len(d), (d[:, 4] < 0).sum()))
q = np.percentile(R[:, 4], [50, 90, 95, 99]); out.append('S on random sets: 50/90/95/99%% = %s ; share of dev frames above the 95%% point of random: S %.2f ; P1 %.2f' % (np.round(q, 1), (D[:, 4] > q[2]).mean(), (D[:, 3] > np.percentile(R[:, 3], 95)).mean()))
out.append('mean of exp(S) on random sets (1 if S were a true log-likelihood ratio): %.3g ; mean exp(S/n) %.3f ; share of random sets with S > 0: %.2f' % (np.exp(np.clip(R[:, 4], -50, 50)).mean(), np.exp(R[:, 5]).mean(), (R[:, 4] > 0).mean()))
open(L.OUT + '/pattern_lr.txt', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
