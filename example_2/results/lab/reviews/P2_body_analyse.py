"""P2_body_analyse.py -> /tmp/p2/body/RESULTS_tables.md, /tmp/p2/body/whatif.pkl, sheets.
Analyses 1-5 of the body-cue measurement on the lab's final_r2 objects. Read-only on the lab."""
import sys, pickle, numpy as np
from scipy.stats import rankdata, spearmanr
from scipy.optimize import minimize
sys.path.insert(0, 'reviews')
from P2_panel import match

FULL = pickle.load(open('work/r2/runs/final_r2/full.pkl', 'rb'))
LAB = pickle.load(open('work/r2/runs/final_r2/labels.pkl', 'rb'))
CUE = '/tmp/p2/body/cues'
import os
FIDS = [f for f in sorted(FULL) if os.path.exists(f'{CUE}/{f}.npz')]
CUES = ['c1', 'c2', 'c3', 'c4', 'c5', 'c5y', 'c6', 'c7', 'c8', 'c8b', 'c8y', 'c8yb', 'c9', 'c9warm', 'c9cold']
out = []
def P(*a):
    s = ' '.join(str(x) for x in a); out.append(s); print(s, flush=True)

def sess_of(fid):
    n = int(fid[1:])
    if os.environ.get('P2TEST'):
        return n % 3
    return 0 if n <= 75 else (1 if n <= 158 else 2)
SN = ['morning', 'noon', 'afternoon']

def in_frame_evidence(v, band):
    e = np.zeros(len(v))
    for b in np.unique(band):
        m = band == b; n = m.sum()
        rk = rankdata(-v[m], method='average')  # 1 = largest
        e[m] = -np.log(rk / n)
    return e

# ---------- load ----------
rows = {k: [] for k in ['fid', 'sess', 'y', 'x', 'r', 'band', 'L', 'Ls', 'vV', 'vTh', 'lab', 'obj'] + ['e_' + c for c in CUES] + ['raw_' + c for c in CUES]}
for f in FIDS:
    o = FULL[f]; z = np.load(f'{CUE}/{f}.npz'); N = len(o['r'])
    raw = {c: z[c] for c in ['c1', 'c2', 'c3', 'c4', 'c5', 'c5y', 'c6', 'c7', 'c8', 'c8b', 'c8y', 'c8yb', 'c9']}
    raw['c9warm'] = z['c9s']; raw['c9cold'] = -z['c9s']
    for c in CUES:
        rows['raw_' + c].append(raw[c]); rows['e_' + c].append(in_frame_evidence(raw[c], o['band']))
    rows['fid'].append(np.array([f] * N)); rows['sess'].append(np.full(N, sess_of(f)))
    for k, s in [('y', 'y'), ('x', 'x'), ('r', 'r'), ('band', 'band'), ('L', 'L'), ('Ls', 'L_sensor')]:
        rows[k].append(o[s])
    rows['vV'].append(o['U'][:, 0]); rows['vTh'].append(o['U'][:, 1]); rows['lab'].append(LAB[f]); rows['obj'].append(np.arange(N))
D = {k: np.concatenate(v) for k, v in rows.items()}
NT = len(D['L'])

# ---------- verify baseline ----------
BOX = {}
for f in FIDS:
    t = np.load(f'data/{f}/frame_target.npz', allow_pickle=True); BOX[f] = (t['boxes'], [str(c) for c in t['classes']])
FSL = {}
st = 0
for f in FIDS:
    n = len(FULL[f]['r']); FSL[f] = slice(st, st + n); st += n

def count(score):
    """answers = objects with score >= 0; returns per-session (AP missed, AT missed, false) and false split by label"""
    res = np.zeros((3, 3), int); fl = {(s, l): 0 for s in range(3) for l in (-1, 0, 1, 2, 3)}
    missed = {}
    for f in FIDS:
        sl = FSL[f]; sc = score[sl]; a = sc >= 0
        B, C = BOX[f]
        pts = np.c_[D['y'][sl][a], D['x'][sl][a], sc[a]]
        tf, pu = match(B, pts)
        s = sess_of(f)
        for j in range(len(B)):
            if tf[j] < 0:
                res[s, 0 if C[j].startswith('ap') else 1] += 1
        res[s, 2] += (pu < 0).sum()
        lab = D['lab'][sl][a]
        for i in np.nonzero(pu < 0)[0]:
            fl[(s, int(lab[i]))] += 1
        missed[f] = tf < 0
    return res, fl, missed

base, basefl, basemissed = count(D['L'])
P('## 0. Baseline check (answer = objects with L >= 0, rule of reviews/P2_panel.match)')
P(f'AP missed {base[:,0].sum()}, AT missed {base[:,1].sum()}, answers on no box {base[:,2].sum()} (target 91/62/138)')
for s in range(3):
    P(f'- {SN[s]}: AP {base[s,0]} AT {base[s,1]} false {base[s,2]}; false by label: ' + ', '.join(f'{l}:{basefl[(s,l)]}' for l in (1, 0, -1, 3, 2)))
P()

# ---------- population ----------
inP = (D['Ls'] >= -6) & (D['Ls'] <= 3)
POP = {'A (mine = label 2 or 1)': (inP & np.isin(D['lab'], [0, 1, 2]), np.isin(D['lab'], [1, 2])),
       'B (mine = label 2)': (inP & np.isin(D['lab'], [0, 2]), D['lab'] == 2)}

def auc(s, y):
    rk = rankdata(s); n1 = y.sum(); n0 = len(y) - n1
    return (rk[y].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)

def auc_check(s, y):
    """independent: for each mine, count non-mines below (+0.5 ties) by searchsorted"""
    neg = np.sort(s[~y]); pos = s[y]
    lo = np.searchsorted(neg, pos, 'left'); hi = np.searchsorted(neg, pos, 'right')
    return (lo + 0.5 * (hi - lo)).sum() / (len(pos) * len(neg))

P('## 1. Population and AUC (mine vs non-mine) in P: L_sensor in [-6, 3]')
for name, (m, y) in POP.items():
    P(f'- {name}: n mine {int((m & y).sum())}, n non-mine {int((m & ~y).sum())}; by session (mine/non): ' +
      ', '.join(f'{SN[s]} {int((m&y&(D["sess"]==s)).sum())}/{int((m&~y&(D["sess"]==s)).sum())}' for s in range(3)))
P()
rcls = np.where(D['r'] <= 4, 0, np.where(D['r'] <= 8, 1, 2)); RN = ['r<=4', '4<r<=8', 'r>8']
feats = [('e_' + c, c) for c in CUES] + [('vV', 'ref v_V'), ('vTh', 'ref v_Th'), ('Ls', 'ref L_sensor'), ('L', 'ref L')]
for name, (m, y) in POP.items():
    P(f'### AUC, population {name}')
    P('| cue | all | ' + ' | '.join(SN) + ' | ' + ' | '.join(RN) + ' |')
    P('|' + '---|' * 8)
    for k, lab in feats:
        cells = [auc(D[k][m], y[m])]
        for s in range(3):
            mm = m & (D['sess'] == s); cells.append(auc(D[k][mm], y[mm]))
        for c in range(3):
            mm = m & (rcls == c); cells.append(auc(D[k][mm], y[mm]) if (y[mm].sum() > 5 and (~y[mm]).sum() > 5) else np.nan)
        P(f'| {lab} | ' + ' | '.join(f'{v:.3f}' for v in cells) + ' |')
    P('n mine/non-mine by radius class: ' + ', '.join(f'{RN[c]} {int((m&y&(rcls==c)).sum())}/{int((m&~y&(rcls==c)).sum())}' for c in range(3)))
    P()
P('### AUC check by an independent computation (searchsorted pair count), population A')
m, y = POP['A (mine = label 2 or 1)']
for c in ['c1', 'c6', 'c9', 'c8']:
    P(f'- e_{c}: rank formula {auc(D["e_"+c][m], y[m]):.4f}, pair count {auc_check(D["e_"+c][m], y[m]):.4f}, '
      f'pair count on raw cue {auc_check(D["raw_"+c][m], y[m]):.4f} (raw cue, not in-frame rank)')
P()

# ---------- 2. Spearman ----------
P('## 2. Spearman correlation of e_k with v_V and v_Th in P (population A labels)')
P('| cue | non-mines: v_V | non-mines: v_Th | mines: v_V | mines: v_Th |'); P('|---|---|---|---|---|')
for c in CUES:
    k = 'e_' + c; cells = []
    for sel in (m & ~y, m & y):
        cells += [spearmanr(D[k][sel], D['vV'][sel])[0], spearmanr(D[k][sel], D['vTh'][sel])[0]]
    P(f'| {c} | ' + ' | '.join(f'{v:+.3f}' for v in cells) + ' |')
P()

# ---------- 3. logistic regression ----------
def fit(X, yy, lam=1e-4):
    mu = X.mean(0); sd = X.std(0) + 1e-9; Z = (X - mu) / sd; Z = np.c_[np.ones(len(Z)), Z]
    def f(w):
        t = Z @ w; ll = np.logaddexp(0, t) - yy * t
        g = Z.T @ (1 / (1 + np.exp(-t)) - yy)
        return ll.sum() / len(yy) + lam * (w[1:] ** 2).sum(), g / len(yy) + 2 * lam * np.r_[0, w[1:]]
    w = minimize(f, np.zeros(Z.shape[1]), jac=True, method='L-BFGS-B').x
    beta = w[1:] / sd; b0 = w[0] - (beta * mu).sum()
    return b0, beta

def predict(b0, beta, X):
    return b0 + X @ beta

def logloss(t, yy):
    return np.mean(np.logaddexp(0, t) - yy * t)

def cv(keys, m, y):
    """held-out over sessions: returns mean log-loss over the three held-out sessions (object-weighted pooled), pooled AUC, per-session ll"""
    T = np.zeros(m.sum()); idx = np.nonzero(m)[0]; S = D['sess'][idx]; yy = y[idx].astype(float)
    X = np.c_[[D[k][idx] for k in keys]].T
    fits = {}
    for s in range(3):
        tr = S != s; b0, beta = fit(X[tr], yy[tr]); T[~tr] = predict(b0, beta, X[~tr]); fits[s] = (b0, beta, X[tr].mean(0))
    per = [logloss(T[S == s], yy[S == s]) for s in range(3)]
    return logloss(T, yy), auc(T, yy > 0), per, fits

def inner_score(keys, m, y, train_sessions):
    idx = np.nonzero(m & np.isin(D['sess'], train_sessions))[0]; S = D['sess'][idx]; yy = y[idx].astype(float)
    X = np.c_[[D[k][idx] for k in keys]].T; tot = 0
    for s in train_sessions:
        tr = S != s; b0, beta = fit(X[tr], yy[tr]); tot += logloss(predict(b0, beta, X[~tr]), yy[~tr]) * (~tr).sum()
    return tot / len(idx)

WHAT = {}
for name, (m, y) in POP.items():
    P(f'## 3. Held-out-session logistic regression, population {name}')
    P('Fitted on two sessions, evaluated on the third (3 rotations). ll = mean held-out log-loss (nats/object, pooled over the 3 held-out sessions); dll = gain vs [L_sensor] alone in milli-nats/object (positive = better); AUC of pooled held-out logits.')
    P('| model | ll | dll (mnats) | AUC | dll morning | dll noon | dll afternoon |'); P('|---|---|---|---|---|---|---|')
    ll0, a0, per0, _ = cv(['Ls'], m, y)
    P(f'| [L_sensor] | {ll0:.5f} | 0 | {a0:.4f} | 0 | 0 | 0 |')
    gains = {}
    for c in CUES:
        ll, a, per, fits = cv(['Ls', 'e_' + c], m, y); gains[c] = ll0 - ll
        P(f'| [L_sensor, e_{c}] | {ll:.5f} | {1000*(ll0-ll):+.2f} | {a:.4f} | ' + ' | '.join(f'{1000*(per0[s]-per[s]):+.2f}' for s in range(3)) + ' |')
    for extra in (['vV', 'vTh'],):
        ll, a, per, _ = cv(['Ls'] + extra, m, y)
        P(f'| [L_sensor, v_V, v_Th] (reference: re-weighting the lab\'s own evidences) | {ll:.5f} | {1000*(ll0-ll):+.2f} | {a:.4f} | ' + ' | '.join(f'{1000*(per0[s]-per[s]):+.2f}' for s in range(3)) + ' |')
    # nested selection of best single and best three, per held-out session, on the two training sessions only
    sel1, sel3 = {}, {}
    for s in range(3):
        trs = [t for t in range(3) if t != s]
        sc = {c: inner_score(['Ls', 'e_' + c], m, y, trs) for c in CUES}
        order = sorted(sc, key=sc.get); sel1[s] = [order[0]]
        chosen = []
        for _ in range(3):
            best = min((c for c in CUES if c not in chosen), key=lambda c: inner_score(['Ls'] + ['e_' + q for q in chosen + [c]], m, y, trs))
            chosen.append(best)
        sel3[s] = chosen
    P()
    P('Nested selection (on the two training sessions, by inner leave-one-session-out log-loss): ' +
      '; '.join(f'held-out {SN[s]}: best1 {sel1[s]}, best3 {sel3[s]}' for s in range(3)))
    glob1 = max(gains, key=gains.get); glob3 = sorted(gains, key=gains.get, reverse=True)[:3]
    P(f'Globally (by the held-out table above, optimistic): best1 {glob1}, best3 by single gains {glob3}')
    # held-out evaluation with nested selection
    for tag, sel in (('best1 nested', sel1), ('best3 nested', sel3)):
        idx = np.nonzero(m)[0]; S = D['sess'][idx]; yy = y[idx].astype(float); T = np.zeros(len(idx))
        for s in range(3):
            keys = ['Ls'] + ['e_' + c for c in sel[s]]
            X = np.c_[[D[k][idx] for k in keys]].T; tr = S != s
            b0, beta = fit(X[tr], yy[tr]); T[~tr] = predict(b0, beta, X[~tr])
        per = [logloss(T[S == s], yy[S == s]) for s in range(3)]; ll = logloss(T, yy)
        P(f'| [L_sensor + {tag}] | {ll:.5f} | {1000*(ll0-ll):+.2f} | {auc(T, yy>0):.4f} | ' + ' | '.join(f'{1000*(per0[s]-per[s]):+.2f}' for s in range(3)) + ' |')
    ll, a, per, _ = cv(['Ls'] + ['e_' + c for c in glob3], m, y)
    P(f'| [L_sensor + global best3 {glob3}] | {ll:.5f} | {1000*(ll0-ll):+.2f} | {a:.4f} | ' + ' | '.join(f'{1000*(per0[s]-per[s]):+.2f}' for s in range(3)) + ' |')
    P()
    WHAT[name] = dict(sel1=sel1, sel3=sel3, glob1=glob1, glob3=glob3, gains=gains)

# ---------- 4. what-if ----------
def rescore(m, y, sel, restrict=False):
    """L' = L + sum_k (beta_k / beta_Ls) (e_k - m_k), beta from the fit on the other two sessions (population P), m_k = mean e_k in training P"""
    Lp = D['L'].copy(); W = {}
    for s in range(3):
        keys = ['Ls'] + ['e_' + c for c in sel[s]]
        tr = m & (D['sess'] != s)
        X = np.c_[[D[k][tr] for k in keys]].T
        b0, beta = fit(X, y[tr].astype(float))
        w = beta[1:] / beta[0]; mk = X[:, 1:].mean(0)
        te = D['sess'] == s
        if restrict:
            te = te & inP
        Lp[te] = D['L'][te] + (np.c_[[D['e_' + c][te] for c in sel[s]]].T - mk) @ w
        W[s] = (list(sel[s]), w, mk, beta[0])
    return Lp, W

RES4 = {}
for name, (m, y) in POP.items():
    P(f'## 4. What-if count (diagnostic), weights from population {name}')
    WI = WHAT[name]
    cands = [('best1 nested', WI['sel1']), ('best3 nested', WI['sel3']),
             (f'global best1 {WI["glob1"]}', {s: [WI['glob1']] for s in range(3)}),
             (f'global best3 {WI["glob3"]}', {s: WI['glob3'] for s in range(3)})]
    P('| score | AP missed | AT missed | answers on no box | of which label 1 / 0 / -1 / 3 / 2 | morning AP/AT/F | noon AP/AT/F | afternoon AP/AT/F |'); P('|---|---|---|---|---|---|---|---|')
    def row(tag, res, fl):
        lab = ' / '.join(str(sum(fl[(s, l)] for s in range(3))) for l in (1, 0, -1, 3, 2))
        P(f'| {tag} | {res[:,0].sum()} | {res[:,1].sum()} | {res[:,2].sum()} | {lab} | ' + ' | '.join(f'{res[s,0]}/{res[s,1]}/{res[s,2]}' for s in range(3)) + ' |')
    row('lab L', base, basefl)
    for tag, sel in cands:
        Lp, Wt = rescore(m, y, sel, restrict=True); res, fl, _ = count(Lp); row(tag + ' [applied in window only]', res, fl)
        RES4[(name, tag, 'win')] = Lp
        Lp, Wt = rescore(m, y, sel); res, fl, _ = count(Lp); row(tag + ' [applied to all objects]', res, fl)
        P('|  weights (w per nat of e, m_k) | ' + '; '.join(f'{SN[s]}: ' + ', '.join(f'{c} w={w:.3f} m={mk:.2f}' for c, w, mk in zip(Wt[s][0], Wt[s][1], Wt[s][2])) for s in range(3)) + ' | | | | | | |')
        RES4[(name, tag)] = Lp
    P()

pickle.dump(dict(RES4=RES4, WHAT=WHAT), open('/tmp/p2/body/whatif.pkl', 'wb'))

# ---------- 5. which cases move (best single cue, population A, nested selection) ----------
name = 'A (mine = label 2 or 1)'
WI = WHAT[name]
c_best = WI['glob1']
Lp = RES4[(name, f'global best1 {c_best}')]
P(f'## 5. Cases that move under the best single cue (global best1 = {c_best}, weights fitted on the other two sessions, population A)')
# box of each label-2 object
cand_up = []
for f in FIDS:
    sl = FSL[f]; B, C = BOX[f]; mi = basemissed[f]
    for i in np.nonzero(D['lab'][sl] == 2)[0]:
        yv, xv = D['y'][sl][i], D['x'][sl][i]
        js = [j for j, b in enumerate(B) if b[0] - 2 <= yv <= b[2] + 2 and b[1] - 2 <= xv <= b[3] + 2]
        if not js:
            continue
        j = min(js, key=lambda j: (B[j][2] - B[j][0]) * (B[j][3] - B[j][1]))
        if mi[j]:
            g = sl.start + i; cand_up.append((Lp[g] - D['L'][g], g, C[j]))
cand_up.sort(key=lambda t: -t[0])
fa = np.nonzero((D['lab'] == 0) & (D['L'] >= 0))[0]
down = sorted([(Lp[g] - D['L'][g], g) for g in fa])
P(f'Missed targets (label-2 object of a box the lab misses): {len(cand_up)}; of them L\' >= 0: {sum(1 for t in cand_up if Lp[t[1]] >= 0)}. '
  f'False answers with label 0: {len(fa)}; of them L\' < 0: {int((Lp[fa] < 0).sum())}.')
P('### 30 missed targets most raised')
P('| fid | y | x | r | L | L\' | label | box class | raw cue |'); P('|---|---|---|---|---|---|---|---|---|')
for dlt, g, cl in cand_up[:30]:
    P(f'| {D["fid"][g]} | {D["y"][g]:.0f} | {D["x"][g]:.0f} | {D["r"][g]:.2f} | {D["L"][g]:.2f} | {Lp[g]:.2f} | {D["lab"][g]} | {cl} | {D["raw_"+c_best][g]:.3g} |')
P('### 30 false answers (label 0, L >= 0) most lowered')
P('| fid | y | x | r | L | L\' | label | box class | raw cue |'); P('|---|---|---|---|---|---|---|---|---|')
for dlt, g in down[:30]:
    P(f'| {D["fid"][g]} | {D["y"][g]:.0f} | {D["x"][g]:.0f} | {D["r"][g]:.2f} | {D["L"][g]:.2f} | {Lp[g]:.2f} | 0 | - | {D["raw_"+c_best][g]:.3g} |')
P()

# contact sheets
from PIL import Image, ImageDraw
def sheet(items, path, title):
    tiles = []
    for g in items:
        f = D['fid'][g]; rgb = np.load(f'data/{f}/rgb.npy'); lw = np.load(f'data/{f}/lwir.npy')
        yv, xv, r = int(round(D['y'][g])), int(round(D['x'][g])), D['r'][g]
        h = int(max(6, np.ceil(3 * r))); mag = min(4.0, 220.0 / (2 * h + 1)); sz = int(round((2 * h + 1) * mag))
        crops = []
        for im in (rgb, lw):
            P_ = np.pad(im, ((h, h), (h, h), (0, 0)))
            c = P_[yv:yv + 2 * h + 1, xv:xv + 2 * h + 1]
            I = Image.fromarray(c).resize((sz, sz), Image.NEAREST); d = ImageDraw.Draw(I)
            cc = sz / 2; rr = 2 * r * mag
            d.arc([cc - rr, cc - rr, cc + rr, cc + rr], 0, 360, fill=(255, 0, 255))
            crops.append(I)
        T = Image.new('RGB', (2 * 220 + 4, 220 + 14), (30, 30, 30))
        T.paste(crops[0], (0, 14)); T.paste(crops[1], (224, 14))
        ImageDraw.Draw(T).text((2, 1), f'{f} ({yv},{xv}) r={r:.1f} L={D["L"][g]:.2f} L\'={Lp[g]:.2f} lab={D["lab"][g]}', fill=(255, 255, 255))
        tiles.append(T)
    cols = 4; rows_ = int(np.ceil(len(tiles) / cols))
    S = Image.new('RGB', (cols * 448, rows_ * 238 + 16), (0, 0, 0))
    ImageDraw.Draw(S).text((4, 2), title, fill=(255, 255, 0))
    for i, T in enumerate(tiles):
        S.paste(T, ((i % cols) * 448, 16 + (i // cols) * 238))
    S.save(path)
sheet([g for _, g, _ in cand_up[:24]], '/tmp/p2/body/sheet_raised.png', f'missed targets most raised by e_{c_best}: visible | thermal; magenta circle radius 2r; mag = min(4, 220/(6r+1))')
sheet([g for _, g in down[:24]], '/tmp/p2/body/sheet_lowered.png', f'false answers (label 0) most lowered by e_{c_best}: visible | thermal; magenta circle radius 2r')
open('/tmp/p2/body/RESULTS_tables.md', 'w').write('\n'.join(out) + '\n')
