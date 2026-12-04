"""P2_scale_analyse.py -> /tmp/p2/scale/RESULTS_tables.md, /tmp/p2/scale/sheet.png, /tmp/p2/scale/boxrank.pkl
Analyses 0-5 of the frame-scale measurement (fields from reviews/P2_scale_fields.py). Read-only on the lab."""
import sys, os, pickle, json
import numpy as np
from scipy.spatial import cKDTree
from scipy.stats import rankdata
from scipy.optimize import minimize
sys.path.insert(0, 'reviews')
from P2_panel import match
from P2_scale_common import r_est, r_true, sess_of, FULLP

FULL = pickle.load(open(FULLP, 'rb'))
LAB = pickle.load(open('work/r2/runs/final_r2/labels.pkl', 'rb'))
FR = '/tmp/p2/scale/fr'
FIDS = [f for f in sorted(FULL) if os.path.exists(f'{FR}/{f}.npz')]
FIELDS = ['F1', 'F2', 'F3', 'F4', 'F5', 'F6']
FNAME = {'F1': 'dome', 'F2': 'blob', 'F3': 'disc', 'F4': 'rim', 'F5': 'therm', 'F6': 'F1+F2'}
MODES = ['est', 'true']; SN = ['morning', 'noon', 'afternoon']
out = []
def P(*a):
    s = ' '.join(str(x) for x in a); out.append(s); print(s, flush=True)
def tol_of(Fn): return 6 if Fn == 'F5' else 2

Z = {f: dict(np.load(f'{FR}/{f}.npz')) for f in FIDS}
BOX = {}
for f in FIDS:
    t = np.load(f'data/{f}/frame_target.npz', allow_pickle=True); BOX[f] = (np.asarray(t['boxes']), [str(c) for c in t['classes']])

# ---------- 0. baseline and scale ----------
FOUND = {}
tot = np.zeros(3, int)
for f in FIDS:
    o = FULL[f]; a = o['L'] >= 0; B, C = BOX[f]
    tf, pu = match(B, np.c_[o['y'][a], o['x'][a], o['L'][a]]); FOUND[f] = tf >= 0
    tot += [sum(1 for j in range(len(B)) if tf[j] < 0 and C[j].startswith('ap')), sum(1 for j in range(len(B)) if tf[j] < 0 and C[j].startswith('at')), (pu < 0).sum()]
P(f'## 0. Baseline: {len(FIDS)} frames; L >= 0 gives AP missed {tot[0]}, AT missed {tot[1]}, answers on no box {tot[2]} (target 91/62/138)')
P()
P('### Scale ratio R_est / R_true by session')
P('| session | frames | skipped (no L>=0 object) | q10 | q25 | median | q75 | q90 | share in [1/1.25, 1.25] | frames with <3 answered objects (median used) |'); P('|---|---|---|---|---|---|---|---|---|---|')
rat = {s: [] for s in range(3)}; nsk = {s: 0 for s in range(3)}; nmed = {s: 0 for s in range(3)}; nfr = {s: 0 for s in range(3)}
for f in FIDS:
    s = sess_of(f); nfr[s] += 1; e = Z[f]['R_est']; t = Z[f]['R_true']
    if e < 0: nsk[s] += 1; continue
    if (FULL[f]['L'] >= 0).sum() < 3: nmed[s] += 1
    rat[s].append(e / t)
allr = np.concatenate([rat[s] for s in range(3)])
for s, nm in list(enumerate(SN)) + [(None, 'all')]:
    r = np.array(rat[s]) if s is not None else allr
    q = np.percentile(r, [10, 25, 50, 75, 90])
    P(f'| {nm} | {nfr[s] if s is not None else len(FIDS)} | {nsk[s] if s is not None else sum(nsk.values())} | ' + ' | '.join(f'{v:.2f}' for v in q) +
      f' | {np.mean((r >= 0.8) & (r <= 1.25)):.2f} | {nmed[s] if s is not None else sum(nmed.values())} |')
P()

# ---------- 1. ranks of the boxes ----------
def inbox(ys, xs, b, tol):
    return (ys >= b[0] - tol) & (ys <= b[2] + tol) & (xs >= b[1] - tol) & (xs <= b[3] + tol)

ROWS = []  # (mode, Fn, fid, sess, j, cls, group, found, rank, N, k)
for mode in MODES:
    for f in FIDS:
        z = Z[f]
        if z[f'R_{mode}'] < 0: continue
        B, C = BOX[f]; grp = np.array(['AT' if c.startswith('at') else 'AP' for c in C])
        for Fn in FIELDS:
            for g in ('AT', 'AP'):
                key = f'{mode}_{g}_{Fn}'; ys, xs = z[key + '_y'].astype(int), z[key + '_x'].astype(int); N = len(ys); k = int((grp == g).sum())
                for j in np.nonzero(grp == g)[0]:
                    m = inbox(ys, xs, B[j], tol_of(Fn))
                    rank = int(np.argmax(m)) + 1 if m.any() else 10 ** 6
                    ROWS.append((mode, Fn, f, sess_of(f), j, C[j], g, bool(FOUND[f][j]), rank, N, k))
import pandas as pd
DF = pd.DataFrame(ROWS, columns=['mode', 'F', 'fid', 'sess', 'j', 'cls', 'grp', 'found', 'rank', 'N', 'k'])
DF.to_pickle('/tmp/p2/scale/boxrank.pkl')

def shares(d):
    if len(d) == 0: return '-'
    r = d['rank'].values; k = d['k'].values
    return f'{len(d)}: {np.mean(r<=k):.2f} / {np.mean(r<=2*k):.2f} / {np.mean(r<=10):.2f} / {int(np.median(r)) if np.median(r)<1e6 else "none"}'

for g in ('AT', 'AP'):
    for mode in MODES:
        P(f'### 1.{g} ({"AT boxes at AT scale" if g=="AT" else "AP boxes at AP scale"}), scale R_{mode}. Cell: n: share top-k / top-2k / top-10 / median rank (k = number of {g} boxes in the frame)')
        P('| field | ' + ' | '.join(f'{s} found | {s} MISSED' for s in SN) + ' | all found | all MISSED |'); P('|---|' + '---|' * 8)
        for Fn in FIELDS:
            d = DF[(DF['mode'] == mode) & (DF['F'] == Fn) & (DF['grp'] == g)]
            cells = []
            for s in range(3):
                for fo in (True, False): cells.append(shares(d[(d.sess == s) & (d.found == fo)]))
            for fo in (True, False): cells.append(shares(d[d.found == fo]))
            P(f'| {Fn} {FNAME[Fn]} | ' + ' | '.join(cells) + ' |')
        d = DF[(DF['mode'] == mode) & (DF['F'] == 'F1') & (DF['grp'] == g)]
        P(f'Median number of {g}-scale maxima per frame: ' + ', '.join(f'{Fn} {int(np.median(DF[(DF["mode"]==mode)&(DF["F"]==Fn)&(DF["grp"]==g)].drop_duplicates("fid")["N"]))}' for Fn in FIELDS) +
          '; share of boxes with no maximum in the box: ' + ', '.join(f'{Fn} {np.mean(DF[(DF["mode"]==mode)&(DF["F"]==Fn)&(DF["grp"]==g)]["rank"]>=1e6):.2f}' for Fn in FIELDS))
        P()
P('### 1.M at_metal boxes in morning frames missed by the lab (AT scale): share in top-5 / top-10 (n)')
P('| field | R_est top-5 | R_est top-10 | R_true top-5 | R_true top-10 | found at_metal morning, R_true top-5 / top-10 |'); P('|---|---|---|---|---|---|')
AMBEST = {}
for Fn in FIELDS:
    cells = []
    for mode in MODES:
        d = DF[(DF['mode'] == mode) & (DF.F == Fn) & (DF.cls == 'at_metal') & (DF.sess == 0) & (~DF.found)]
        cells += [f'{np.mean(d["rank"]<=5):.2f} ({len(d)})', f'{np.mean(d["rank"]<=10):.2f}']
        if mode == 'est': AMBEST[Fn] = np.mean(d['rank'] <= 10) + 1e-3 * np.mean(d['rank'] <= 5)
    d = DF[(DF['mode'] == 'true') & (DF.F == Fn) & (DF.cls == 'at_metal') & (DF.sess == 0) & (DF.found)]
    cells.append(f'{np.mean(d["rank"]<=5):.2f} / {np.mean(d["rank"]<=10):.2f} ({len(d)})')
    P(f'| {Fn} {FNAME[Fn]} | ' + ' | '.join(cells) + ' |')
P()

# ---------- 2. rivals ----------
P('## 2. Rivals: per frame (and class group) with missed boxes, number of maxima not within tol of any box that rank above the median rank of the missed boxes of that frame; median (mean) over frames')
P('| field | scale | AT: frames | AT rivals median (mean) | AP: frames | AP rivals median (mean) |'); P('|---|---|---|---|---|---|')
for Fn in FIELDS:
    for mode in MODES:
        cells = []
        for g in ('AT', 'AP'):
            vals = []
            for f in FIDS:
                z = Z[f]
                if z[f'R_{mode}'] < 0: continue
                d = DF[(DF['mode'] == mode) & (DF.F == Fn) & (DF.fid == f) & (DF.grp == g) & (~DF.found)]
                if len(d) == 0: continue
                key = f'{mode}_{g}_{Fn}'; ys, xs = z[key + '_y'].astype(int), z[key + '_x'].astype(int)
                med = np.median(np.minimum(d['rank'].values, len(ys) + 1))
                B, _ = BOX[f]; inany = np.zeros(len(ys), bool)
                for b in B: inany |= inbox(ys, xs, b, tol_of(Fn))
                vals.append(int((~inany[:int(np.ceil(med)) - 1]).sum()))
            cells += [str(len(vals)), f'{np.median(vals):.1f} ({np.mean(vals):.1f})']
        P(f'| {Fn} {FNAME[Fn]} | R_{mode} | ' + ' | '.join(cells) + ' |')
P()
# speed: precompute DF groups above is slow but fine

# ---------- 3. conditional value for the lab's objects ----------
rows = {k: [] for k in ['fid', 'sess', 'y', 'x', 'L', 'Ls', 'lab', 'ok_est', 'ok_true']}
EV = {}
for f in FIDS:
    o = FULL[f]; z = Z[f]; N = len(o['L'])
    rows['fid'].append(np.array([f] * N)); rows['sess'].append(np.full(N, sess_of(f)))
    rows['y'].append(o['y']); rows['x'].append(o['x']); rows['L'].append(o['L']); rows['Ls'].append(o['L_sensor']); rows['lab'].append(LAB[f])
    pts = np.c_[o['y'], o['x']]
    for mode in MODES:
        rows['ok_' + mode].append(np.full(N, z[f'R_{mode}'] >= 0))
        for Fn in FIELDS:
            es = {}
            for g in ('AT', 'AP'):
                key = f'{mode}_{g}_{Fn}'; e = np.zeros(N)
                if z[f'R_{mode}'] >= 0:
                    ys, xs = z[key + '_y'].astype(float), z[key + '_x'].astype(float); n = len(ys)
                    r0 = float(z[f'{mode}_{g}_rho0']); rad = max(6.0, 0.6 * r0) if Fn == 'F5' else max(2.0, 0.6 * r0)
                    tr = cKDTree(np.c_[ys, xs]); nb = tr.query_ball_point(pts, rad)
                    for i, lst in enumerate(nb):
                        if lst: e[i] = -np.log((min(lst) + 1) / n)
                es[g] = e
                EV.setdefault(f'{mode}_{Fn}{g}', []).append(e)
            EV.setdefault(f'{mode}_{Fn}max', []).append(np.maximum(es['AT'], es['AP']))
D = {k: np.concatenate(v) for k, v in rows.items()}
D.update({k: np.concatenate(v) for k, v in EV.items()})
FEAT = [f'{Fn}{g}' for Fn in FIELDS for g in ('AT', 'AP', 'max')]
inP = (D['Ls'] >= -6) & (D['Ls'] <= 3)
POP = {'A (mine = label 2|1)': (inP & np.isin(D['lab'], [0, 1, 2]), np.isin(D['lab'], [1, 2])),
       'B (mine = label 2)': (inP & np.isin(D['lab'], [0, 2]), D['lab'] == 2)}

def auc(s, y):
    rk = rankdata(s); n1 = y.sum(); n0 = len(y) - n1
    return (rk[y].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)

def fit(X, yy, lam=1e-4):
    mu = X.mean(0); sd = X.std(0) + 1e-9; Zs = (X - mu) / sd; Zs = np.c_[np.ones(len(Zs)), Zs]
    def fn(w):
        t = Zs @ w; ll = np.logaddexp(0, t) - yy * t
        g = Zs.T @ (1 / (1 + np.exp(-t)) - yy)
        return ll.sum() / len(yy) + lam * (w[1:] ** 2).sum(), g / len(yy) + 2 * lam * np.r_[0, w[1:]]
    w = minimize(fn, np.zeros(Zs.shape[1]), jac=True, method='L-BFGS-B').x
    beta = w[1:] / sd; return w[0] - (beta * mu).sum(), beta

def logloss(t, yy): return np.mean(np.logaddexp(0, t) - yy * t)

def cv(keys, m, y, sel=None):
    idx = np.nonzero(m)[0]; S = D['sess'][idx]; yy = y[idx].astype(float); T = np.zeros(len(idx))
    for s in range(3):
        kk = keys if sel is None else ['Ls'] + sel[s]
        X = np.c_[[D[k][idx] for k in kk]].T; tr = S != s
        b0, beta = fit(X[tr], yy[tr]); T[~tr] = b0 + X[~tr] @ beta
    return logloss(T, yy), auc(T, yy > 0), [logloss(T[S == s], yy[S == s]) for s in range(3)]

def inner(keys, m, y, trs):
    idx = np.nonzero(m & np.isin(D['sess'], trs))[0]; S = D['sess'][idx]; yy = y[idx].astype(float)
    X = np.c_[[D[k][idx] for k in keys]].T; tot = 0
    for s in trs:
        tr = S != s; b0, beta = fit(X[tr], yy[tr]); tot += logloss(b0 + X[~tr] @ beta, yy[~tr]) * (~tr).sum()
    return tot / len(idx)

SEL = {}
for mode in MODES:
    for k in FEAT: D[k] = D[f'{mode}_{k}']
    for name, (m, y) in POP.items():
        P(f'## 3. Lab objects, scale R_{mode}, population {name}: n mine {int((m&y).sum())}, non-mine {int((m&~y).sum())}')
        P('dll = held-out-session log-loss gain vs [L_sensor] in milli-nats/object (positive = better); AUC_e = AUC of e alone in P; AUC_ho = held-out AUC of the logistic score.')
        P('| model | AUC_e | ll | dll | AUC_ho | dll morning | dll noon | dll afternoon |'); P('|---|---|---|---|---|---|---|---|')
        ll0, a0, per0 = cv(['Ls'], m, y)
        P(f'| [L_sensor] | {auc(D["Ls"][m], y[m]):.3f} | {ll0:.5f} | 0 | {a0:.4f} | 0 | 0 | 0 |')
        for k in FEAT:
            ll, a, per = cv(['Ls', k], m, y)
            P(f'| + e_{k} | {auc(D[k][m], y[m]):.3f} | {ll:.5f} | {1000*(ll0-ll):+.2f} | {a:.4f} | ' + ' | '.join(f'{1000*(per0[s]-per[s]):+.2f}' for s in range(3)) + ' |')
        sel1, sel2 = {}, {}
        for s in range(3):
            trs = [t for t in range(3) if t != s]
            sc = {k: inner(['Ls', k], m, y, trs) for k in FEAT}; b1 = min(sc, key=sc.get); sel1[s] = [b1]
            b2 = min((k for k in FEAT if k != b1), key=lambda k: inner(['Ls', b1, k], m, y, trs)); sel2[s] = [b1, b2]
        for tag, sel in (('best1 nested', sel1), ('best2 nested', sel2)):
            ll, a, per = cv(None, m, y, sel={s: sel[s] for s in range(3)})
            P(f'| + {tag} {[sel[s] for s in range(3)]} | - | {ll:.5f} | {1000*(ll0-ll):+.2f} | {a:.4f} | ' + ' | '.join(f'{1000*(per0[s]-per[s]):+.2f}' for s in range(3)) + ' |')
        P(f'| L (lab final, reference AUC in P) | {auc(D["L"][m], y[m]):.3f} | | | | | | |')
        P()
        SEL[(mode, name)] = (sel1, sel2)

# ---------- 4. threshold scan ----------
FSL = {}; st = 0
for f in FIDS: n = len(FULL[f]['L']); FSL[f] = slice(st, st + n); st += n

def count(score, t):
    res = np.zeros((3, 3), int); fl = {l: 0 for l in (-1, 0, 1, 2, 3)}
    for f in FIDS:
        sl = FSL[f]; sc = score[sl]; a = sc >= t; B, C = BOX[f]; s = sess_of(f)
        tf, pu = match(B, np.c_[D['y'][sl][a], D['x'][sl][a], sc[a]])
        for j in range(len(B)):
            if tf[j] < 0: res[s, 0 if C[j].startswith('ap') else 1] += 1
        res[s, 2] += (pu < 0).sum()
        for l in D['lab'][sl][a][pu < 0]: fl[int(l)] += 1
    return res, fl

def rescore(mode, m, y, sel):
    Lp = D['L'].copy(); W = {}
    for k in FEAT: D[k] = D[f'{mode}_{k}']
    for s in range(3):
        keys = ['Ls'] + sel[s]; tr = m & (D['sess'] != s)
        X = np.c_[[D[k][tr] for k in keys]].T; b0, beta = fit(X, y[tr].astype(float))
        w = beta[1:] / beta[0]; mk = X[:, 1:].mean(0)
        te = (D['sess'] == s) & D['ok_' + mode]
        Lp[te] = D['L'][te] + (np.c_[[D[k][te] for k in sel[s]]].T - mk) @ w
        W[s] = (sel[s], w, mk)
    return Lp, W

TS = np.round(np.arange(-1, 4.0001, 0.25), 2)
SCAN = {}
def scan(tag, score):
    R = [count(score, t) for t in TS]; tots = [r[0].sum() for r in R]
    SCAN[tag] = (R, tots)
    i0 = int(np.where(TS == 0)[0][0]); im = int(np.argmin(tots))
    fa = np.array([r[0][:, 2].sum() for r in R]); mi = np.array([r[0][:, :2].sum() for r in R])
    i90 = int(np.argmin(np.abs(fa - 90))); i138 = int(np.argmin(np.abs(fa - 138)))
    r0, rm = R[i0][0], R[im][0]
    P(f'| {tag} | {r0[:,0].sum()}/{r0[:,1].sum()}/{r0[:,2].sum()} | {tots[im]} at t={TS[im]} ({rm[:,0].sum()}/{rm[:,1].sum()}/{rm[:,2].sum()}) | '
      f'{" / ".join(str(R[im][1][l]) for l in (1, 0, -1))} | {mi[i90]} at {fa[i90]} (t={TS[i90]}) | {mi[i138]} at {fa[i138]} (t={TS[i138]}) | '
      + ' | '.join(f'{r0[s,0]}/{r0[s,1]}/{r0[s,2]} ; {rm[s,0]}/{rm[s,1]}/{rm[s,2]}' for s in range(3)) + ' |')

P('## 4. Threshold scan (answers = score >= t, t = -1..4 step 0.25). L\' = L + sum w_k (e_k - m_k), w_k = beta_k/beta_Ls from the logistic fit on the other two sessions (population A), applied to all objects of frames with a scale.')
P('| score | t=0 AP/AT/F | min total (AP/AT/F) | F at min by label 1 / 0 / -1 | misses at ~90 F | misses at ~138 F | morning t=0 ; at min | noon t=0 ; at min | afternoon t=0 ; at min |'); P('|---|---|---|---|---|---|---|---|---|')
scan('lab L', D['L'])
WTS = []
for mode in MODES:
    name = 'A (mine = label 2|1)'; m, y = POP[name]; sel1, sel2 = SEL[(mode, name)]
    for tag, sel in (('best1', sel1), ('best2', sel2)):
        Lp, Wt = rescore(mode, m, y, sel); scan(f"L' R_{mode} {tag}", Lp)
        WTS.append(f"R_{mode} {tag}: " + '; '.join(f'{SN[s]}: ' + ', '.join(f'{k} w={w:.3f} m={mk:.2f}' for k, w, mk in zip(*Wt[s])) for s in range(3)))
P('Fixed field choices (not nested: chosen by looking at the tables above, so optimistic; weights still fitted on the other two sessions):')
for mode in MODES:
    name = 'A (mine = label 2|1)'; m, y = POP[name]
    for sel in (['F1AT'], ['F2max'], ['F2max', 'F1AT'], ['F6max'], ['F6AT', 'F2max']):
        Lp, Wt = rescore(mode, m, y, {s: sel for s in range(3)}); scan(f"L' R_{mode} fixed {'+'.join(sel)}", Lp)
        WTS.append(f"R_{mode} fixed {'+'.join(sel)}: " + '; '.join(f'{SN[s]}: ' + ', '.join(f'{k} w={w:.3f}' for k, w, mk in zip(*Wt[s])) for s in range(3)))
        if mode == 'est' and sel == ['F1AT']: LP_F1 = Lp
P(); P('Weights:'); [P('- ' + w) for w in WTS]; P()
# 4b: what happens at the lab's objects of the morning missed at_metal boxes
for k in FEAT: D[k] = D[f'est_{k}']
P('### 4b. Morning at_metal boxes missed by the lab: the lab object in the box (+-2 px) with the highest L, its e_F1AT (R_est) and L\' (fixed F1AT)')
P('| fid | box | F1 rank of box (R_est) | best lab object L | L_sensor | label | e_F1AT | L\' F1AT | dist object - F1 max in box (px) |'); P('|---|---|---|---|---|---|---|---|---|')
cnt = [0, 0, 0]
for f in FIDS:
    if sess_of(f) != 0: continue
    B, C = BOX[f]; sl = FSL[f]; z = Z[f]; ys, xs = z['est_AT_F1_y'].astype(int), z['est_AT_F1_x'].astype(int)
    for j in range(len(B)):
        if C[j] != 'at_metal' or FOUND[f][j]: continue
        mm = inbox(D['y'][sl], D['x'][sl], B[j], 2); rk = DF[(DF['mode'] == 'est') & (DF.F == 'F1') & (DF.fid == f) & (DF.j == j)]['rank'].iloc[0]
        mb = inbox(ys, xs, B[j], 2); iy, ix = (ys[np.argmax(mb)], xs[np.argmax(mb)]) if mb.any() else (np.nan, np.nan)
        if not mm.any():
            P(f'| {f} | {[int(v) for v in B[j]]} | {rk} | no object | | | | | |'); cnt[0] += 1; continue
        i = np.nonzero(mm)[0][np.argmax(D['L'][sl][mm])]; g = sl.start + i
        cnt[1] += 1; cnt[2] += int(LP_F1[g] >= 0)
        P(f'| {f} | {[int(v) for v in B[j]]} | {rk} | {D["L"][g]:.2f} | {D["Ls"][g]:.2f} | {D["lab"][g]} | {D["F1AT"][g]:.2f} | {LP_F1[g]:.2f} | {np.hypot(D["y"][g]-iy, D["x"][g]-ix):.1f} |')
P(f'Boxes without any lab object inside: {cnt[0]}; with one: {cnt[1]}, of which L\'(F1AT) >= 0: {cnt[2]}')
P()
pickle.dump(dict(SCAN=SCAN, TS=TS, SEL=SEL), open('/tmp/p2/scale/scan.pkl', 'wb'))

# ---------- 5. contact sheet ----------
from PIL import Image, ImageDraw
best = max(AMBEST, key=AMBEST.get)
fr = []
for f in FIDS:
    if sess_of(f) != 0: continue
    B, C = BOX[f]
    if any((C[j] == 'at_metal') and not FOUND[f][j] for j in range(len(B))): fr.append(f)
fr = fr[::max(1, len(fr) // 8)][:8]
tiles = []
for f in fr:
    rgb = np.load(f'data/{f}/rgb.npy'); B, C = BOX[f]; z = Z[f]
    key = f'est_AT_{best}'; ys, xs = z[key + '_y'][:10].astype(int), z[key + '_x'][:10].astype(int); r0 = float(z['est_AT_rho0'])
    y0 = max(0, int(min(B[:, 0].min(), ys.min()) - 25)); y1 = min(512, int(max(B[:, 2].max(), ys.max()) + 25))
    x0 = max(0, int(min(B[:, 1].min(), xs.min()) - 25)); x1 = min(640, int(max(B[:, 3].max(), xs.max()) + 25))
    crop = rgb[y0:y1, x0:x1]; sc = min(460 / crop.shape[1], 340 / crop.shape[0])
    I = Image.fromarray(crop).resize((int(crop.shape[1] * sc), int(crop.shape[0] * sc)), Image.LANCZOS); d = ImageDraw.Draw(I)
    for j, b in enumerate(B):
        col = (0, 255, 255) if FOUND[f][j] else (255, 0, 0)
        d.rectangle([(b[1] - x0) * sc, (b[0] - y0) * sc, (b[3] - x0 + 1) * sc, (b[2] - y0 + 1) * sc], outline=col, width=2)
    for i, (yy, xx) in enumerate(zip(ys, xs)):
        cy, cx = (yy - y0 + 0.5) * sc, (xx - x0 + 0.5) * sc; rr = r0 * sc
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=(255, 255, 0), width=1); d.text((cx - 3, cy - 5), str(i + 1), fill=(255, 255, 0))
    T = Image.new('RGB', (464, 360), (20, 20, 20)); T.paste(I, (0, 18))
    ImageDraw.Draw(T).text((2, 2), f'{f} R_est={z["R_est"]:.1f} R_true={z["R_true"]:.1f} crop y{y0}-{y1} x{x0}-{x1}', fill=(255, 255, 255))
    tiles.append(T)
S = Image.new('RGB', (4 * 464, 2 * 360 + 20), (0, 0, 0))
ImageDraw.Draw(S).text((4, 4), f'morning frames with a missed at_metal box: top-10 maxima of {best} ({FNAME[best]}) at AT scale R_est (yellow circle radius R_est, rank number); boxes cyan = found by lab, red = missed', fill=(255, 255, 0))
for i, T in enumerate(tiles): S.paste(T, ((i % 4) * 464, 20 + (i // 4) * 360))
S.save('/tmp/p2/scale/sheet.png')
P(f'## 5. Contact sheet /tmp/p2/scale/sheet.png: field {best} ({FNAME[best]}), frames {fr}')
open('/tmp/p2/scale/RESULTS_tables.md', 'w').write('\n'.join(out) + '\n')
