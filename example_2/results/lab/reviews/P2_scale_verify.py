"""P2_scale_verify.py: independent recomputation (own greedy matcher, own rank code) of
(a) share of morning at_metal boxes missed by the lab whose box holds one of the top-5 F1 maxima at AT scale (R_est);
(b) the lab's count at t = 0.5 (reference 113/77/92)."""
import numpy as np, pickle
F = pickle.load(open('work/r2/runs/final_r2/full.pkl', 'rb'))
def greedy(B, y, x, s, tol=2):
    took = set(); hit = np.zeros(len(B), bool); fa = 0
    for i in np.argsort(-s):
        ok = [j for j in range(len(B)) if not hit[j] and B[j][0]-tol <= y[i] <= B[j][2]+tol and B[j][1]-tol <= x[i] <= B[j][3]+tol]
        if ok: hit[ok[0]] = True
        else: fa += 1
    return hit, fa
n5 = n = 0; tot = np.zeros(3, int)
for k in range(1, 218):
    f = f'f{k:04d}'; o = F[f]; t = np.load(f'data/{f}/frame_target.npz', allow_pickle=True)
    B = t['boxes']; C = [str(c) for c in t['classes']]
    a = o['L'] >= 0.5; hit, fa = greedy(B, o['y'][a], o['x'][a], o['L'][a])
    tot += [sum(~hit[j] and C[j][:2] == 'ap' for j in range(len(B))), sum(~hit[j] and C[j][:2] == 'at' for j in range(len(B))), fa]
    if k > 75: continue
    a = o['L'] >= 0; hit, _ = greedy(B, o['y'][a], o['x'][a], o['L'][a])
    z = np.load(f'/tmp/p2/scale/fr/{f}.npz'); v = z['est_AT_F1_v']; order = np.argsort(-v, kind='stable')[:5]
    ty, tx = z['est_AT_F1_y'][order].astype(int), z['est_AT_F1_x'][order].astype(int)
    for j in range(len(B)):
        if C[j] == 'at_metal' and not hit[j]:
            n += 1; n5 += any(B[j][0]-2 <= yy <= B[j][2]+2 and B[j][1]-2 <= xx <= B[j][3]+2 for yy, xx in zip(ty, tx))
print(f'(a) morning missed at_metal: {n}, in top-5 F1 (R_est): {n5} = {n5/n:.2f}')
print(f'(b) lab L at t=0.5: AP/AT/F = {tot[0]}/{tot[1]}/{tot[2]} total {tot.sum()}')
# (c) L' = L + w (e_F1AT - m), w from a held-out-session plain Newton-IRLS logistic fit [L_sensor, e_F1AT]; minimum total over t
def irls(X, y):
    X = np.c_[np.ones(len(X)), X]; w = np.zeros(X.shape[1])
    for _ in range(50):
        p = 1 / (1 + np.exp(-X @ w)); g = X.T @ (y - p); Hm = (X * (p * (1 - p))[:, None]).T @ X; w += np.linalg.solve(Hm, g)
    return w[1:]
LAB = pickle.load(open('work/r2/runs/final_r2/labels.pkl', 'rb'))
E, Lall, Ls, lab, ses, fr = [], [], [], [], [], []
for k in range(1, 218):
    f = f'f{k:04d}'; o = F[f]; z = np.load(f'/tmp/p2/scale/fr/{f}.npz')
    my, mx = z['est_AT_F1_y'].astype(float), z['est_AT_F1_x'].astype(float); N = len(my); rad = max(2, 0.6 * float(z['est_AT_rho0']))
    e = np.zeros(len(o['y']))
    for i in range(len(e)):
        d = np.hypot(my - o['y'][i], mx - o['x'][i]); w = np.nonzero(d <= rad)[0]
        if len(w): e[i] = -np.log((w.min() + 1) / N)
    E.append(e); Lall.append(o['L']); Ls.append(o['L_sensor']); lab.append(LAB[f]); ses.append(np.full(len(e), 0 if k <= 75 else 1 if k <= 158 else 2)); fr.append(np.full(len(e), k))
E, Lall, Ls, lab, ses, fr = map(np.concatenate, (E, Lall, Ls, lab, ses, fr))
pop = (Ls >= -6) & (Ls <= 3) & np.isin(lab, [0, 1, 2]); y = np.isin(lab, [1, 2])
Lp = Lall.copy()
for s in range(3):
    tr = pop & (ses != s); c = irls(np.c_[Ls[tr], E[tr]], y[tr].astype(float))
    te = ses == s; Lp[te] = Lall[te] + c[1] / c[0] * (E[te] - E[tr].mean())
    print(f'   held-out {s}: w = {c[1]/c[0]:.3f}')
best = None
for t in np.arange(-1, 4.001, 0.25):
    tot = np.zeros(3, int)
    for k in range(1, 218):
        f = f'f{k:04d}'; sel = fr == k; m = Lp[sel] >= t; o = F[f]
        tt = np.load(f'data/{f}/frame_target.npz', allow_pickle=True); B = tt['boxes']; C = [str(c) for c in tt['classes']]
        hit, fa = greedy(B, o['y'][m], o['x'][m], Lp[sel][m])
        tot += [sum(~hit[j] and C[j][:2] == 'ap' for j in range(len(B))), sum(~hit[j] and C[j][:2] == 'at' for j in range(len(B))), fa]
    if best is None or tot.sum() < best[0]: best = (tot.sum(), t, tuple(tot))
print(f"(c) L'(F1AT, R_est), Newton-IRLS weights: minimum total {best[0]} at t={best[1]:.2f} (AP/AT/F {best[2]})")
