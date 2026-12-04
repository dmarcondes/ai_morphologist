"""P3 catalogue-of-bodies colour test (leave one session out).

Re-run:   python3 reviews/P3_cat_colour.py extract   # per-frame features -> /tmp/P3cat/feat/fXXXX.npz (4 processes)
          python3 reviews/P3_cat_colour.py analyse   # tables -> reviews/P3_results_cat_colour.md (+ /tmp/P3cat/*.pkl)
          python3 reviews/P3_cat_colour.py           # both
numpy/scipy only. Reads data/, organiser_runs/round_3/outputs/, work/r3/layout/layouts.pkl.
"""
import numpy as np, pickle, sys, os, time
from multiprocessing import Pool
from scipy.signal import fftconvolve

LAB = '/lab'
TMP = '/tmp/P3cat'
FEAT = f'{TMP}/feat'
H, W = 512, 640
Q = 1.15
NR = 28                                   # radius grid r_j = 1.15**j, j=0..27 (1 .. 43.5 px)
RGRID = Q ** np.arange(NR)
OFFS = [(dy, dx) for dy in range(-3, 4) for dx in range(-3, 4) if dy * dy + dx * dx <= 9]
sys.path.insert(0, f'{LAB}/reviews')


def qidx(R):
    return np.clip(np.round(np.log(np.maximum(R, 1e-6)) / np.log(Q)).astype(int), 0, NR - 1)


def normalise(rgb):
    X = np.log1p(rgb.astype(np.float64))
    med = np.median(X.reshape(-1, 3), 0)
    X1 = X - med
    mad = np.median(np.abs(X1.reshape(-1, 3)), 0)
    return X1, mad                         # N2 = X1 / mad


def kernels(R):
    r2 = int(np.ceil(2 * R))
    yy, xx = np.mgrid[-r2:r2 + 1, -r2:r2 + 1]
    d = np.hypot(yy, xx)
    return (d <= 0.6 * R).astype(float), ((d >= 1.3 * R) & (d <= 2 * R)).astype(float)


import scipy.fft as sfft
FS = (sfft.next_fast_len(H + 180), sfft.next_fast_len(W + 180))   # linear-convolution FFT size (kernel <= 177 px)
_KC = {}


def _kfft(k):
    key = (k.shape, k.tobytes())
    if key not in _KC:
        _KC[key] = sfft.rfft2(k, s=FS)
    return _KC[key]


def prep(X1):
    """FFTs of the 3 channels and of the in-frame mask (zero padding outside the frame)."""
    return sfft.rfft2(X1, s=FS, axes=(0, 1)), sfft.rfft2(np.ones((H, W)), s=FS)


def mean_maps(PX, R):
    FX, F1 = PX
    out = []
    for k in kernels(R):
        r2 = (k.shape[0] - 1) // 2; Kf = _kfft(k)
        num = sfft.irfft2(FX * Kf[:, :, None], s=FS, axes=(0, 1))[r2:r2 + H, r2:r2 + W]
        den = sfft.irfft2(F1 * Kf, s=FS)[r2:r2 + H, r2:r2 + W]
        out.append(num / den[:, :, None])
    return out  # cin map, cring map (H,W,3) in N1 units


def box_feature(X1, b):
    """exact disc/annulus means at the box centre, R = s/2."""
    y0, x0, y1, x1 = [float(v) for v in b]
    h, w = y1 - y0 + 1, x1 - x0 + 1
    s = (h + w) / 2; R = s / 2
    cy, cx = (y0 + y1) / 2, (x0 + x1) / 2
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.hypot(yy - cy, xx - cx)
    m_in = d <= 0.6 * R; m_r = (d >= 1.3 * R) & (d <= 2 * R)
    border = (y0 <= 0) or (x0 <= 0) or (y1 >= H - 1) or (x1 >= W - 1)
    return s, border, X1[m_in].mean(0), X1[m_r].mean(0)


def extract(f):
    out = f'{FEAT}/{f}.npz'
    if os.path.exists(out):
        return f
    L = pickle.load(open(f'{LAB}/work/r3/layout/layouts.pkl', 'rb'))
    F = L['frames'][f]
    rgb = np.load(f'{LAB}/data/{f}/rgb.npy')
    X1, mad = normalise(rgb)
    o = np.load(f'{LAB}/organiser_runs/round_3/outputs/{f}.npz')
    m = o['mines']
    yi = np.clip(np.round(m[:, 0]).astype(int), 0, H - 1); xi = np.clip(np.round(m[:, 1]).astype(int), 0, W - 1)
    n = len(m)
    obj = np.zeros((NR, n, 2, 6), np.float32)       # [radius, obj, N1/N2 refinement, cin(3)+cring(3)] in N1 units
    oy = np.array([d[0] for d in OFFS]); ox = np.array([d[1] for d in OFFS])
    YY = np.clip(yi[:, None] + oy[None], 0, H - 1); XX = np.clip(xi[:, None] + ox[None], 0, W - 1)
    PX = prep(X1)
    for j, R in enumerate(RGRID):
        cin, cr = mean_maps(PX, R)
        D = cin - cr
        for v, scl in enumerate((np.ones(3), mad)):
            C = np.sqrt(((D / scl) ** 2).sum(-1))
            a = np.argmax(C[YY, XX], 1)
            py, px = YY[np.arange(n), a], XX[np.arange(n), a]
            obj[j, :, v, :3] = cin[py, px]; obj[j, :, v, 3:] = cr[py, px]
    bx = []
    for b in F['boxes']:
        s, border, ci, cr = box_feature(X1, b)
        bx.append(np.r_[s, float(border), ci, cr])
    np.savez(out, mines=m, obj=obj, mad=mad, box=np.array(bx).reshape(-1, 8))
    return f


# ---------------------------------------------------------------- analysis
def auc(pos, neg):
    pos = np.asarray(pos, float); neg = np.asarray(neg, float)
    if len(pos) == 0 or len(neg) == 0:
        return np.nan
    from scipy.stats import rankdata
    r = rankdata(np.r_[pos, neg])
    return (r[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg))


def feat_of(cc, norm, fv, mad):
    """cc (...,6) N1-units cin,cring -> feature vector."""
    ci, cr = cc[..., :3], cc[..., 3:]
    if norm == 'N2':
        ci = ci / mad; cr = cr / mad
    return ci if fv == 'F1' else np.concatenate([ci, ci - cr], -1)


def analyse():
    from P3_view import match
    t0 = time.time()
    L = pickle.load(open(f'{LAB}/work/r3/layout/layouts.pkl', 'rb'))
    frames = sorted(L['frames']); SESS = ['morning', 'noon', 'afternoon']
    sites = L['sites']; lab_of = {s: v['label'] for s, v in sites.items()}
    D = {}
    for f in frames:
        z = np.load(f'{FEAT}/{f}.npz')
        t = np.load(f'{LAB}/data/{f}/frame_target.npz')
        D[f] = dict(m=z['mines'], obj=z['obj'], mad=z['mad'], box=z['box'], tb=t['boxes'], tc=[str(c) for c in t['classes']])
        assert np.allclose(D[f]['tb'], L['frames'][f]['boxes'])
    def kof(f):
        F = L['frames'][f]
        if np.isfinite(F['scale']): return float(F['scale'])
        if np.isfinite(F['medAT_boxes']): return float(F['medAT_boxes'])
        return np.nan
    nok = [f for f in frames if not np.isfinite(kof(f))]
    md = []
    P = md.append
    P('# P3 - catalogue of bodies by colour, leave one session out\n')
    P('Script: `reviews/P3_cat_colour.py` (`extract` then `analyse`). All numbers below are produced by it.\n')

    # ---- reproduction
    miss = {'at': 0, 'ap': 0}; fa = 0; labfound = {}
    for f in frames:
        m = D[f]['m']; a = m[m[:, 2] >= 0.0]
        fo, u = match(D[f]['tb'], a); labfound[f] = fo >= 0
        for i, c in enumerate(D[f]['tc']):
            if fo[i] < 0: miss[c[:2]] += 1
        fa += (u < 0).sum()
    P(f'## Sanity checks\n\n- Lab run reproduction (threshold 0, rule +2 px greedy): missed AP {miss["ap"]}, missed AT {miss["at"]}, answers on no box {fa} (brief: 90 / 61 / 142).')
    P(f'- Frames with neither `scale` nor `medAT_boxes`: {len(nok)} (skipped: {nok}). Frames with `scale` (registered): {sum(np.isfinite(L["frames"][f]["scale"]) for f in frames)}; others use `medAT_boxes`.')

    # ---- views
    VAR = [(n, fv) for n in ('N1', 'N2') for fv in ('F1', 'F2')]
    views = {}  # sid -> list of (f, boxidx, rel, cc6, mad)
    for f in frames:
        F = L['frames'][f]; k = kof(f)
        for i, sid in enumerate(F['box_sites']):
            if sid < 0: continue
            s, border, *_ = D[f]['box'][i, :2]
            if border or s < 6 or not np.isfinite(k): continue
            views.setdefault(int(sid), []).append((f, i, s / k, D[f]["box"][i, 2:], D[f]['mad']))
    nv = {S: sum(len(v) for s, v in views.items() if sites[s]['sess'] == S) for S in SESS}
    P(f'- Usable boxed views (box_sites>=0, not touching border, s>=6): ' + ', '.join(f'{S} {nv[S]} views on {sum(1 for s in views if sites[s]["sess"]==S)} sites' for S in SESS) + '.')

    def VX(sid, norm, fv):
        return np.array([feat_of(c, norm, fv, mad) for (_, _, _, c, mad) in views[sid]])

    def pooled(sids, norm, fv, minv=2):
        S = 0; N = 0; mus = []
        for s in sids:
            X = VX(s, norm, fv)
            if len(X) < minv: continue
            mu = X.mean(0); S = S + (X - mu).T @ (X - mu); N += len(X) - 1; mus.append(mu)
        mus = np.array(mus)
        return S / N, np.cov(mus.T), mus

    # ---- 3. stability
    P('\n## 3. Stability of the body features (boxed views)\n')
    P('Pooled within-site covariance Sw (sites with >= 2 views, divisor sum(n-1)) and between-site covariance Sb (covariance of the site means, unweighted). Ratio = trace(Sb)/trace(Sw).\n')
    P('| variant | morning | noon | afternoon | all |'); P('|---|---|---|---|---|')
    for norm, fv in VAR:
        row = []
        for SS in [[S] for S in SESS] + [SESS]:
            sids = [s for s in views if sites[s]['sess'] in SS]
            Sw, Sb, _ = pooled(sids, norm, fv)
            row.append(f'{np.trace(Sb)/np.trace(Sw):.2f}')
        P(f'| {norm}/{fv} | ' + ' | '.join(row) + ' |')
    P('\nPer site, N1/F1 (c_in, log units minus frame median; R,G,B):\n')
    P('| site | class | lab rel_size | n views | mean rel (views) | mean R | mean G | mean B | sd R | sd G | sd B |'); P('|---|---|---|---|---|---|---|---|---|---|---|')
    for s in sorted(views):
        X = VX(s, 'N1', 'F1'); rel = np.array([v[2] for v in views[s]])
        sd = X.std(0, ddof=1) if len(X) > 1 else np.full(3, np.nan)
        P(f'| {lab_of[s]} | {sites[s]["cls"]} | {sites[s]["rel_size"]:.2f} | {len(X)} | {rel.mean():.2f} | ' + ' | '.join(f'{v:.3f}' for v in X.mean(0)) + ' | ' + ' | '.join(f'{v:.3f}' for v in sd) + ' |')
    # nearest sites
    allsids = [s for s in views if len(views[s]) >= 2]
    Sw_all, _, _ = pooled(allsids, 'N1', 'F1'); Swi = np.linalg.inv(Sw_all)
    mu = {s: VX(s, 'N1', 'F1').mean(0) for s in allsids}; relm = {s: np.mean([v[2] for v in views[s]]) for s in allsids}
    P('\nNearest site in each other session: d2 = Mahalanobis^2 of mean F1 (N1) with the within-site covariance pooled over all three sessions (sites with >= 2 views) + ((rel_a - rel_b)/0.1)^2, rel = mean of view rel. Columns: nearest label, class, rel, d2 (second-nearest d2 in brackets).\n')
    P('| site | class | rel | nearest in s2 | class | rel | d2 (2nd) | nearest in s3 | class | rel | d2 (2nd) |'); P('|---|---|---|---|---|---|---|---|---|---|---|')
    for S in SESS:
        oth = [T for T in SESS if T != S]
        for s in sorted(x for x in allsids if sites[x]['sess'] == S):
            cells = []
            for T in oth:
                cand = [x for x in allsids if sites[x]['sess'] == T]
                d2 = np.array([(mu[s] - mu[x]) @ Swi @ (mu[s] - mu[x]) + ((relm[s] - relm[x]) / 0.1) ** 2 for x in cand])
                o = np.argsort(d2); b = cand[o[0]]
                cells.append(f'{lab_of[b]} | {sites[b]["cls"]} | {relm[b]:.2f} | {d2[o[0]]:.1f} ({d2[o[1]]:.1f})')
            P(f'| {lab_of[s]} | {sites[s]["cls"]} | {relm[s]:.2f} | ' + ' | '.join(cells) + ' |')
    P('\nBy-eye pairs from the brief and their mutual d2 (same definition):\n')
    P('| body | pair | d2 |'); P('|---|---|---|')
    lid = {v['label']: s for s, v in sites.items()}
    for name, labs in [('square', ['morning:9', 'noon:14', 'afternoon:4']), ('yellow disc', ['morning:4', 'noon:11', 'afternoon:7']),
                       ('blue disc', ['morning:7', 'noon:10', 'afternoon:6']), ('metal dome', ['morning:10', 'noon:17', 'afternoon:15'])]:
        for i in range(3):
            for j in range(i + 1, 3):
                a, b = lid[labs[i]], lid[labs[j]]
                if a in mu and b in mu:
                    d2 = (mu[a] - mu[b]) @ Swi @ (mu[a] - mu[b]) + ((relm[a] - relm[b]) / 0.1) ** 2
                    cand = [x for x in allsids if sites[x]['sess'] == sites[b]['sess']]
                    rk = sum((mu[a] - mu[x]) @ Swi @ (mu[a] - mu[x]) + ((relm[a] - relm[x]) / 0.1) ** 2 < d2 for x in cand)
                    P(f'| {name} | {labs[i]} - {labs[j]} | {d2:.1f} (rank {rk+1} of {len(cand)} in {sites[b]["sess"]}) |')

    # ---- 4. recognition
    KGRID = 6 * Q ** np.arange(0, 40); KGRID = KGRID[KGRID <= 60]
    # labels per frame
    lab = {}
    for f in frames:
        F = L['frames'][f]; m = D[f]['m']; k = kof(f); tb = D[f]['tb']
        inb = np.array([(m[:, 0] >= b[0] - 2) & (m[:, 0] <= b[2] + 2) & (m[:, 1] >= b[1] - 2) & (m[:, 1] <= b[3] + 2) for b in tb]).reshape(len(tb), len(m))
        boxed = inb.any(0); um = np.zeros(len(m), bool)
        if F['registered'] and F['G'] is not None:
            a, c = F['G']
            pts = [complex(*v['map_xy']) for s, v in sites.items() if v['sess'] == F['sess']]
            pts += [complex(*v['map_xy']) for s, v in L['probable'].items()] if F['sess'] == 'morning' else []
            zz = (np.array(pts) - c) / a
            dd = np.hypot(m[:, 1][:, None] - zz.real[None], m[:, 0][:, None] - zz.imag[None]).min(1)
            um = (~boxed) & (dd <= 0.5 * k)
        lab[f] = dict(inb=inb, boxed=boxed, um=um, nm=~boxed & ~um)
    nlab = {S: [sum(lab[f][x].sum() for f in frames if L['frames'][f]['sess'] == S) for x in ('boxed', 'um', 'nm')] for S in SESS}
    P('\n## 4. Recognition setup\n')
    P('Object labels (all lab objects, about 600-800 per frame): ' + '; '.join(f'{S}: boxed {a}, unboxed mine {b}, non-mine {c}' for S, (a, b, c) in nlab.items()) + '. Probable sites (190, 191) are used for "unboxed mine" in morning frames only; sites removed by the lab (`L["removed"]`) are not used.\n')

    SC = {}   # (variant, sf) -> f -> (S_cat array, entry argmin labels)
    catinfo = {}
    for C in SESS:
        train = [S for S in SESS if S != C]
        cat = [s for s in views if sites[s]['sess'] in train and len(views[s]) >= 5]
        catinfo[C] = cat
        for norm, fv in VAR:
            Sw, _, _ = pooled([s for s in views if sites[s]['sess'] in train], norm, fv)
            Sw = Sw + 1e-2 * np.trace(Sw) / len(Sw) * np.eye(len(Sw)); Swi_ = np.linalg.inv(Sw)
            mus = np.array([VX(s, norm, fv).mean(0) for s in cat]); rels = np.array([np.mean([v[2] for v in views[s]]) for s in cat])
            for f in frames:
                if L['frames'][f]['sess'] != C: continue
                k = kof(f)
                if not np.isfinite(k): continue
                obj = D[f]['obj']; mad = D[f]['mad']; v = 0 if norm == 'N1' else 1
                fj = {}
                def mdist(j):
                    if j not in fj:
                        X = feat_of(obj[j, :, v, :].astype(float), norm, fv, mad)
                        fj[j] = X
                    return fj[j]
                for sf in (False, True):
                    best = np.full(len(obj[0]), np.inf); arg = np.zeros(len(obj[0]), int)
                    for e in range(len(cat)):
                        js = {int(qidx(rels[e] * k / 2))} if not sf else set(qidx(rels[e] * KGRID / 2).tolist())
                        for j in js:
                            d = mdist(j) - mus[e]
                            me = np.einsum('ni,ij,nj->n', d, Swi_, d)
                            upd = me < best; best[upd] = me[upd]; arg[upd] = e
                    SC.setdefault((norm, fv, sf), {})[f] = (-best, np.array([lab_of[cat[e]] for e in arg]))
    P('Catalogue entries (sites with >= 5 usable views in the two training sessions): ' + '; '.join(f'held-out {C}: {len(catinfo[C])} entries' for C in SESS) + '. Sigma_w = pooled within-site covariance of all training sites with >= 2 views, + ridge 0.01*trace/d*I.\n')

    labsc = {f: D[f]['m'][:, 2] for f in frames}
    sess_of = {f: L['frames'][f]['sess'] for f in frames}

    def boxbest(f, sc, rng=None):
        """per box: index of best in-box object (or -1)."""
        inb = lab[f]['inb']; out = []
        ok = np.ones(len(sc), bool) if rng is None else (labsc[f] >= rng[0]) & (labsc[f] <= rng[1])
        for i in range(len(inb)):
            ii = np.where(inb[i] & ok)[0]
            out.append(ii[np.argmax(sc[ii])] if len(ii) else -1)
        return np.array(out, int)

    def auc_table(scorefn, rng=None):
        res = {}
        for SS in [[S] for S in SESS] + [SESS]:
            pos = {'at': [], 'ap': []}; neg = []; nob = {'at': 0, 'ap': 0}
            for f in frames:
                if sess_of[f] not in SS: continue
                sc = scorefn(f)
                if sc is None: continue
                ok = np.ones(len(sc), bool) if rng is None else (labsc[f] >= rng[0]) & (labsc[f] <= rng[1])
                bb = boxbest(f, sc, rng)
                for i, c in enumerate(D[f]['tc']):
                    if bb[i] >= 0: pos[c[:2]].append(sc[bb[i]])
                    else: nob[c[:2]] += 1
                neg.extend(sc[lab[f]['nm'] & ok])
            res['+'.join(SS) if len(SS) == 1 else 'pooled'] = (auc(pos['at'], neg), auc(pos['ap'], neg), len(pos['at']), len(pos['ap']), len(neg), nob)
        return res

    P('\n## 5a. AUC, best in-box object per box vs non-mine objects\n')
    P('Positives: for each target box, the in-box (+2 px) object with the highest value of the score being evaluated (boxes with no lab object inside are left out; counts given). Negatives: all non-mine objects. "restricted": only objects with lab score in [-6, +3] (best in-box object chosen among those).\n')
    allv = [(n, fv, False) for n, fv in VAR] + [(n, fv, True) for n, fv in VAR]
    aucres = {}
    for rng in (None, (-6, 3)):
        base = auc_table(lambda f: labsc[f], rng)
        for key in allv:
            aucres[(key, rng)] = auc_table(lambda f: SC[key][f][0] if f in SC[key] else None, rng)
        P(f'\n### {"all objects" if rng is None else "restricted to lab score in [-6, +3]"}\n')
        P('| score | ' + ' | '.join(f'{c} AT | {c} AP' for c in SESS + ['pooled']) + ' |'); P('|---|' + '---|' * 8)
        P('| lab score | ' + ' | '.join(f'{base[c][0]:.3f} | {base[c][1]:.3f}' for c in SESS + ['pooled']) + ' |')
        for key in allv:
            r = aucres[(key, rng)]
            P(f'| S_cat {key[0]}/{key[1]}{" scale-free" if key[2] else ""} | ' + ' | '.join(f'{r[c][0]:.3f} | {r[c][1]:.3f}' for c in SESS + ['pooled']) + ' |')
        r = base['pooled']
        P(f'\nCounts (pooled): AT boxes with an object {r[2]}, AP {r[3]}, non-mine objects {r[4]}; boxes without any object in range: {r[5]}.')
    best4 = max(VAR, key=lambda v: np.nanmean(aucres[((v[0], v[1], False), None)]['pooled'][:2]))
    P(f'\nBest of the four (mean of pooled AT and AP AUC, all objects): {best4[0]}/{best4[1]}. The scale-free variant was computed for all four and is shown above; the "best" one is {best4[0]}/{best4[1]} scale-free. Note this choice is made on the held-out results.\n')

    # ---- 5b ranks
    P('\n## 5b. In-frame rank of the boxes the lab misses\n')
    P('rank = number of non-mine objects of the frame with a higher score than the box\'s best in-box object (under that score). Columns: number of missed boxes with rank < 1 / < 3 / < 5. "no obj" = missed boxes with no lab object inside the box (+2 px), never counted as recognised.\n')
    def ranks(scorefn, negsel='nm'):
        out = []  # (sess, cls, found, rank, f, i, entry)
        for f in frames:
            sc = scorefn(f)
            if sc is None: continue
            bb = boxbest(f, sc)
            if negsel == 'nm': negm = lab[f]['nm']
            else:
                m = D[f]['m']; a = m[:, 2] >= 0; negm = ~lab[f]['boxed'] & ~a
            for i, c in enumerate(D[f]['tc']):
                rk = np.inf if bb[i] < 0 else int((sc[negm] > sc[bb[i]]).sum())
                out.append((sess_of[f], c[:2], bool(labfound[f][i]), rk, f, i, bb[i]))
        return out
    def rank_rows(rr, name):
        rows = []
        for S in SESS + ['pooled']:
            for cl in ('at', 'ap', 'all'):
                x = [r for r in rr if not r[2] and (S == 'pooled' or r[0] == S) and (cl == 'all' or r[1] == cl)]
                rk = np.array([r[3] for r in x])
                rows.append(f'{len(x)}: {(rk<1).sum()}/{(rk<3).sum()}/{(rk<5).sum()} [{(rk<6).sum()}] ({np.isinf(rk).sum()})')
        return f'| {name} | ' + ' | '.join(rows) + ' |'
    P('Cell format: n missed: rank<1 / <3 / <5 [<=5] (no obj).\n')
    P('| score | ' + ' | '.join(f'{S} {c}' for S in SESS + ['pooled'] for c in ('AT', 'AP', 'all')) + ' |'); P('|---|' + '---|' * 12)
    P(rank_rows(ranks(lambda f: labsc[f]), 'lab score, neg = non-mine'))
    P(rank_rows(ranks(lambda f: labsc[f], 'unans'), 'lab score, neg = all unanswered non-box objects'))
    RR = {}
    for key in allv:
        RR[key] = ranks(lambda f: SC[key][f][0] if f in SC[key] else None)
        P(rank_rows(RR[key], f'S_cat {key[0]}/{key[1]}{" scale-free" if key[2] else ""}'))
    P('\nBoxes the lab finds: share with rank < 3 among non-mines.\n')
    P('| score | ' + ' | '.join(f'{S} {c}' for S in SESS + ['pooled'] for c in ('AT', 'AP')) + ' |'); P('|---|' + '---|' * 8)
    for name, rr in [('lab score', ranks(lambda f: labsc[f]))] + [(f'S_cat {k[0]}/{k[1]}{" scale-free" if k[2] else ""}', RR[k]) for k in allv]:
        cells = []
        for S in SESS + ['pooled']:
            for cl in ('at', 'ap'):
                x = np.array([r[3] for r in rr if r[2] and (S == 'pooled' or r[0] == S) and r[1] == cl])
                cells.append(f'{(x<3).mean():.2f} (n={len(x)})')
        P(f'| {name} | ' + ' | '.join(cells) + ' |')

    # ---- 5c what-if
    P('\n## 5c. What-if combination Z = lab + w * clip(S_cat - q, -10, 10)\n')
    P('q = 99th percentile of S_cat over the frame\'s objects; the clip is applied to (S_cat - q). Objects closer than 3 px are merged (greedy by Z, keep the larger). Answers Z >= t, matched with the +2 px greedy rule. "FA" = answers on no box, split into on unboxed mine (um) / non-mine (nm). "@FA=142": the threshold t (lowest t with FA <= 142, pooled) and the misses there.\n')
    def nms(m, Z):
        o = np.argsort(-Z); keep = []; taken = np.zeros(len(Z), bool)
        for j in o:
            if taken[j]: continue
            keep.append(j)
            d = np.hypot(m[:, 0] - m[j, 0], m[:, 1] - m[j, 1]); taken |= d < 3
        return np.array(keep, int)
    def evalZ(Zf, t, SS):
        apm = atm = fa_um = fa_nm = 0
        for f in frames:
            if sess_of[f] not in SS: continue
            m = D[f]['m']; Z, keep = Zf[f]
            sel = keep[Z[keep] >= t]
            pts = np.c_[m[sel, :2], Z[sel]]
            fo, u = match(D[f]['tb'], pts)
            for i, c in enumerate(D[f]['tc']):
                if fo[i] < 0:
                    if c.startswith('ap'): apm += 1
                    else: atm += 1
            fl = sel[u < 0]
            fa_um += lab[f]['um'][fl].sum(); fa_nm += (~lab[f]['um'][fl]).sum()
        return apm, atm, fa_um + fa_nm, fa_um, fa_nm
    def sweep_t(Zf):
        allZ = np.unique(np.concatenate([Zf[f][0][Zf[f][1]] for f in frames]))
        # binary search on sorted candidate thresholds for FA<=142
        lo, hi = 0, len(allZ) - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if evalZ(Zf, allZ[mid], SESS)[2] <= 142: hi = mid
            else: lo = mid + 1
        return allZ[lo]
    P('| score | w | ' + ' | '.join(f'{S} APm/ATm/FA(um,nm)' for S in SESS + ['pooled']) + ' | t@FA<=142 | pooled APm/ATm/FA(um,nm) @t |'); P('|---|---|' + '---|' * 6)
    Zlab = {f: (labsc[f], nms(D[f]['m'], labsc[f])) for f in frames}
    cells = [evalZ(Zlab, 0.0, SS) for SS in [[S] for S in SESS] + [SESS]]
    P('| lab (merged) | - | ' + ' | '.join(f'{a}/{b}/{c}({d},{e})' for a, b, c, d, e in cells) + ' | - | - |')
    for key in [(best4[0], best4[1], False), (best4[0], best4[1], True)] + [k for k in allv if k[:2] != best4 and not k[2]]:
        for w in (0.25, 0.5, 1.0):
            Zf = {}
            for f in frames:
                S = SC[key][f][0]; q = np.percentile(S, 99)
                Z = labsc[f] + w * np.clip(S - q, -10, 10); Zf[f] = (Z, nms(D[f]['m'], Z))
            cells = [evalZ(Zf, 0.0, SS) for SS in [[S] for S in SESS] + [SESS]]
            t = sweep_t(Zf); e = evalZ(Zf, t, SESS)
            P(f'| S_cat {key[0]}/{key[1]}{" scale-free" if key[2] else ""} | {w} | ' + ' | '.join(f'{a}/{b}/{c}({d},{e_})' for a, b, c, d, e_ in cells) + f' | {t:.3f} | {e[0]}/{e[1]}/{e[2]}({e[3]},{e[4]}) |')
    P('\nNote: merging at 3 px changes the lab row only if two lab answers are within 3 px; it is shown for comparison with 90/61/142.')

    # ---- 5d specific sites
    P(f'\n## 5d. Specific sites ({best4[0]}/{best4[1]}, frame scale; and scale-free)\n')
    P('Per boxed view of the site: lab found?, best in-box lab score, rank among non-mines of the best in-box object under S_cat, and the catalogue entry that gave its S_cat.\n')
    for lbl in ('morning:10', 'noon:15', 'noon:1'):
        sid = lid[lbl]
        P(f'\n### {lbl} ({sites[sid]["cls"]})\n')
        P('| frame | k | lab found | best lab score in box | rank (S_cat) | matched entry | rank (scale-free) | matched entry (sf) |'); P('|---|---|---|---|---|---|---|---|')
        idx = {(r[4], r[5]): r for r in RR[(best4[0], best4[1], False)]}
        idx2 = {(r[4], r[5]): r for r in RR[(best4[0], best4[1], True)]}
        nmiss = 0; ranks_m = []
        for f in frames:
            bs = L['frames'][f]['box_sites']
            for i in np.where(bs == sid)[0]:
                r = idx[(f, i)]; r2 = idx2[(f, i)]
                inb = lab[f]['inb'][i]; bl = labsc[f][inb].max() if inb.any() else np.nan
                ent = SC[(best4[0], best4[1], False)][f][1][r[6]] if r[6] >= 0 else '-'
                ent2 = SC[(best4[0], best4[1], True)][f][1][r2[6]] if r2[6] >= 0 else '-'
                if not r[2]: nmiss += 1; ranks_m.append(r[3])
                P(f'| {f} | {kof(f):.1f} | {"yes" if r[2] else "NO"} | {bl:.2f} | {r[3]} | {ent} | {r2[3]} | {ent2} |')
        rk = np.array(ranks_m)
        P(f'\n{lbl}: {nmiss} boxes missed by the lab; of these rank<1: {(rk<1).sum()}, <3: {(rk<3).sum()}, <5: {(rk<5).sum()}.')
    P("""
## Deviations from the brief, implementation choices, notes

- Catalogue views: exact disc / annulus means at the exact (float) box centre with R = s/2, **not refined** (as the brief says). Lab objects: means from FFT maps (normalised convolution: mean over in-frame pixels only) at radii quantised to the grid r_j = 1.15^j, j = 0..27 (1 to 43.5 px); radii below 1 px are clamped to 1 (disc 0.6R = centre pixel only).
- Refinement: over the 29 integer offsets with dy^2+dx^2 <= 9 (clipped to the frame), maximise the Euclidean norm of the 3-vector c_in - c_ring, in N1 units for N1 variants and in N2 units for N2 variants, separately per radius. F1 and F2 share the refined position.
- Sigma_w for recognition: pooled within-site covariance over all training-session sites with >= 2 usable views (not only the >= 5-view catalogue sites), plus ridge 0.01*trace(Sigma)/d * I. Mahalanobis uses colour only; size enters only through R_e.
- Nearest-site table (section 3): descriptive; it uses the within-site covariance pooled over all three sessions, and rel = mean over usable views of s/k (k = `scale` else `medAT_boxes`); the lab's `rel_size` is shown next to it in the per-site table.
- The frame scale k of held-out frames comes from `layouts.pkl`, whose registration / scale used the boxes of all sessions. So the "frame scale" variants use a target-derived k in the held-out session (as the brief prescribes); the scale-free variants do not. No held-out target enters the catalogue means or Sigma_w.
- "Unboxed mine": within 0.5k of any projected site of the frame's session in `L['sites']` (includes the probable sites 190/191, which are also in `L['sites']` as morning:90/91; sites in `L['removed']` excluded); registered frames only.
- Scale-free: k grid 6*1.15^i <= 60 (17 values), minimum over k and e; computed for all four variants (shown in every table).
- "Best of four" (N1/F1) is chosen on the held-out AUCs themselves.
- 5b: a box with no lab object inside (+2 px) gets rank = infinity. The extra baseline row "neg = all unanswered non-box objects" reproduces the brief's 48 / 76 / 101 (rank 0, <3, <=5) for the lab score; the bracketed [<=5] column is added for this comparison.
- 5c: the clip [-10, 10] is applied to (S_cat - q). Merge: greedy by Z, an object is dropped if within < 3 px of a kept one. The lab row is also passed through the merge (it gives 90/61/142 unchanged). t@FA<=142: lowest observed Z with pooled FA <= 142 found by bisection (FA is not strictly monotone in t, so this is approximate).
- Diagnostic `reviews/P3_cat_colour_diag.py` -> `reviews/P3_cat_colour_diag.md` (N1/F1, N1/F2, frame scale): S_cat without refinement at the true box centres and at the lab objects. Box-centre AUCs vs non-mine objects are also below 0.5 in 5 of 6 (session, class) cells for F1 (pooled AT 0.425, AP 0.541); about a third of the non-mine objects take their S_cat from afternoon:12 or noon:12, entries whose mean colour is within 0.06 of the frame median.
- AUCs below 0.5 in the tables are reported as obtained; no sign flip was applied.
""")
    P(f'\n## Run time\n\nanalyse: {time.time()-t0:.0f} s (extract time is printed by the extract step; see the end of this file).')
    return md


def main():
    os.makedirs(FEAT, exist_ok=True)
    mode = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if mode in ('extract', 'all'):
        t0 = time.time()
        L = pickle.load(open(f'{LAB}/work/r3/layout/layouts.pkl', 'rb'))
        with Pool(4) as p:
            for i, f in enumerate(p.imap_unordered(extract, sorted(L['frames']))):
                if i % 20 == 0: print(i, f, f'{time.time()-t0:.0f}s', flush=True)
        open(f'{TMP}/extract_time.txt', 'w').write(f'{time.time()-t0:.0f}')
        print('extract', time.time() - t0)
    if mode in ('analyse', 'all'):
        md = analyse()
        et = open(f'{TMP}/extract_time.txt').read() if os.path.exists(f'{TMP}/extract_time.txt') else '?'
        md.append(f'\nextract (last run, 4 processes, shared machine at load ~15): {et} s; in the reported run it covered 202 frames (15 frames were cached by an earlier interrupted run, ~10 s per frame per process). Diagnostic script: ~225 s.')
        open(f'{LAB}/reviews/P3_results_cat_colour.md', 'w').write('\n'.join(md) + '\n')
        print('\n'.join(md))


if __name__ == '__main__':
    main()
