"""P3 catalogue of bodies by colour, likelihood-ratio form (leave one session out).

Re-run:   python3 reviews/P3_cat_lr.py
  needs the per-frame feature cache /tmp/P3cat/feat/fXXXX.npz made by
  `python3 reviews/P3_cat_colour.py extract` (about 16 min, 4 processes) -- re-create it if missing.
  Writes reviews/P3_results_cat_lr.md and /tmp/P3lr/scores.pkl. numpy/scipy only, single process.

Same catalogue, Sigma_w (ridged), frame scale k, labels and cached centre refinement as
reviews/P3_cat_colour.py, variant N1/F1 only. New scores per object of a held-out frame:
  S_lr   = max_e [-0.5 d2(x_e; mu_e, Sw) + 0.5 d2(x_e; m_R, C_R) + 0.5 (logdet C_R - logdet Sw)]
  S_rare = max_{R in radii used by the catalogue} 0.5 d2(x_R; m_R, C_R)
  S_lr_far = S_lr restricted to entries with mu_e' Sw^-1 mu_e >= 9
m_R = per-channel median over the frame's objects at radius index R, C_R = covariance after clipping
each channel to median +- 4*1.4826*MAD, + 1e-4 I.
"""
import numpy as np, pickle, sys, os, time
LAB = '/lab'
sys.path.insert(0, f'{LAB}/reviews')
from P3_cat_colour import qidx, feat_of, auc, FEAT
from P3_view import match

TMP = '/tmp/P3lr'
SESS = ['morning', 'noon', 'afternoon']
SCORES = ['S_lr', 'S_rare', 'S_lr_far']


def nms(m, Z):
    o = np.argsort(-Z); keep = []; taken = np.zeros(len(Z), bool)
    for j in o:
        if taken[j]: continue
        keep.append(j)
        taken |= np.hypot(m[:, 0] - m[j, 0], m[:, 1] - m[j, 1]) < 3
    return np.array(keep, int)


def main():
    t0 = time.time(); os.makedirs(TMP, exist_ok=True)
    L = pickle.load(open(f'{LAB}/work/r3/layout/layouts.pkl', 'rb'))
    frames = sorted(L['frames']); sites = L['sites']; lab_of = {s: v['label'] for s, v in sites.items()}
    lid = {v['label']: s for s, v in sites.items()}
    D = {}
    for f in frames:
        z = np.load(f'{FEAT}/{f}.npz'); t = np.load(f'{LAB}/data/{f}/frame_target.npz')
        D[f] = dict(m=z['mines'], obj=z['obj'], mad=z['mad'], box=z['box'], tb=t['boxes'], tc=[str(c) for c in t['classes']])
        assert np.allclose(D[f]['tb'], L['frames'][f]['boxes'])
    sess_of = {f: L['frames'][f]['sess'] for f in frames}
    labsc = {f: D[f]['m'][:, 2] for f in frames}

    def kof(f):
        F = L['frames'][f]
        if np.isfinite(F['scale']): return float(F['scale'])
        if np.isfinite(F['medAT_boxes']): return float(F['medAT_boxes'])
        return np.nan

    # ---- views (as P3_cat_colour.analyse)
    views = {}
    for f in frames:
        F = L['frames'][f]; k = kof(f)
        for i, sid in enumerate(F['box_sites']):
            if sid < 0: continue
            s, border = D[f]['box'][i, :2]
            if border or s < 6 or not np.isfinite(k): continue
            views.setdefault(int(sid), []).append((f, i, s / k, D[f]['box'][i, 2:], D[f]['mad']))
    VX = lambda sid: np.array([feat_of(c, 'N1', 'F1', mad) for (_, _, _, c, mad) in views[sid]])

    def pooled(sids, minv=2):
        S = 0; N = 0
        for s in sids:
            X = VX(s)
            if len(X) < minv: continue
            mu = X.mean(0); S = S + (X - mu).T @ (X - mu); N += len(X) - 1
        return S / N

    # ---- labels (as P3_cat_colour.analyse)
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

    # ---- scores
    SC = {s: {} for s in SCORES}; ARG = {}; catinfo = {}
    for C in SESS:
        train = [S for S in SESS if S != C]
        cat = [s for s in views if sites[s]['sess'] in train and len(views[s]) >= 5]
        Sw = pooled([s for s in views if sites[s]['sess'] in train])
        Sw = Sw + 1e-2 * np.trace(Sw) / 3 * np.eye(3); Swi = np.linalg.inv(Sw); ldw = np.linalg.slogdet(Sw)[1]
        mus = np.array([VX(s).mean(0) for s in cat]); rels = np.array([np.mean([v[2] for v in views[s]]) for s in cat])
        d0 = np.einsum('ei,ij,ej->e', mus, Swi, mus); far = d0 >= 9
        catinfo[C] = dict(cat=cat, d0=d0, far=far, mus=mus, rels=rels, Sw=Sw)
        for f in frames:
            if sess_of[f] != C: continue
            k = kof(f); obj = D[f]['obj']; n = obj.shape[1]
            js = qidx(rels * k / 2)
            bg = {}
            for j in sorted(set(js.tolist())):
                X = obj[j, :, 0, :3].astype(float)
                med = np.median(X, 0); mad = np.median(np.abs(X - med), 0)
                Xc = np.clip(X, med - 4 * 1.4826 * mad, med + 4 * 1.4826 * mad)
                CR = np.cov(Xc.T) + 1e-4 * np.eye(3)
                d = X - med; dbg = np.einsum('ni,ij,nj->n', d, np.linalg.inv(CR), d)
                bg[j] = (X, dbg, np.linalg.slogdet(CR)[1])
            T = np.empty((len(cat), n))
            for e in range(len(cat)):
                X, dbg, ldc = bg[js[e]]
                d = X - mus[e]; de = np.einsum('ni,ij,nj->n', d, Swi, d)
                T[e] = -0.5 * de + 0.5 * dbg + 0.5 * (ldc - ldw)
            SC['S_lr'][f] = T.max(0); a = T.argmax(0)
            Tf = np.where(far[:, None], T, -np.inf)
            SC['S_lr_far'][f] = Tf.max(0); af = Tf.argmax(0)
            SC['S_rare'][f] = np.max([0.5 * bg[j][1] for j in bg], 0)
            ARG[f] = (np.array([lab_of[cat[e]] for e in a]), np.array([lab_of[cat[e]] for e in af]))
    pickle.dump(dict(SC=SC, ARG=ARG), open(f'{TMP}/scores.pkl', 'wb'))
    print('scores', time.time() - t0, flush=True)

    md = []; P = md.append
    P('# P3 - catalogue of bodies by colour, likelihood-ratio form (leave one session out)\n')
    P('Script: `reviews/P3_cat_lr.py` (reads the feature cache of `reviews/P3_cat_colour.py extract`). All numbers below are produced by it. Variant N1/F1, frame scale k, cached centre refinement (N1 refinement), catalogue and ridged Sigma_w exactly as in `reviews/P3_cat_colour.py`.\n')
    # reproduction
    miss = {'at': 0, 'ap': 0}; fa = 0; labfound = {}
    for f in frames:
        m = D[f]['m']; fo, u = match(D[f]['tb'], m[m[:, 2] >= 0]); labfound[f] = fo >= 0
        for i, c in enumerate(D[f]['tc']):
            if fo[i] < 0: miss[c[:2]] += 1
        fa += (u < 0).sum()
    P(f'## Sanity\n\n- Lab run reproduction: missed AP {miss["ap"]}, AT {miss["at"]}, answers on no box {fa} (brief 90 / 61 / 142).')
    nlab = {S: [sum(lab[f][x].sum() for f in frames if sess_of[f] == S) for x in ('boxed', 'um', 'nm')] for S in SESS}
    P('- Object labels: ' + '; '.join(f'{S}: boxed {a}, unboxed mine {b}, non-mine {c}' for S, (a, b, c) in nlab.items()) + '.')
    P('\n## Catalogue entries and the "far" subset\n')
    P('Far = mu_e\' Sigma_w^-1 mu_e >= 9 (at least 3 Mahalanobis units from 0 = the training frames\' median colour).\n')
    P('| held-out | n entries | n far | far entries (label class, d to 0) | not far (label, d) |'); P('|---|---|---|---|---|')
    for C in SESS:
        ci = catinfo[C]; cat = ci['cat']
        fl = ', '.join(f'{lab_of[s]} {sites[s]["cls"]} {np.sqrt(ci["d0"][e]):.1f}' for e, s in enumerate(cat) if ci['far'][e])
        nfl = ', '.join(f'{lab_of[s]} {np.sqrt(ci["d0"][e]):.1f}' for e, s in enumerate(cat) if not ci['far'][e])
        P(f'| {C} | {len(cat)} | {ci["far"].sum()} | {fl} | {nfl} |')

    # ---------------- a
    def boxbest(f, sc, rng=None):
        inb = lab[f]['inb']; out = []
        ok = np.ones(len(sc), bool) if rng is None else (labsc[f] >= rng[0]) & (labsc[f] <= rng[1])
        for i in range(len(inb)):
            ii = np.where(inb[i] & ok)[0]
            out.append(ii[np.argmax(sc[ii])] if len(ii) else -1)
        return np.array(out, int)

    def auc_table(scf, rng=None):
        res = {}
        for SS in [[S] for S in SESS] + [SESS]:
            pos = {'at': [], 'ap': []}; neg = []
            for f in frames:
                if sess_of[f] not in SS: continue
                sc = scf(f); ok = np.ones(len(sc), bool) if rng is None else (labsc[f] >= rng[0]) & (labsc[f] <= rng[1])
                bb = boxbest(f, sc, rng)
                for i, c in enumerate(D[f]['tc']):
                    if bb[i] >= 0: pos[c[:2]].append(sc[bb[i]])
                neg.extend(sc[lab[f]['nm'] & ok])
            res[SS[0] if len(SS) == 1 else 'pooled'] = (auc(pos['at'], neg), auc(pos['ap'], neg), len(pos['at']), len(pos['ap']), len(neg))
        return res
    allsc = [('lab score', lambda f: labsc[f])] + [(s, (lambda s: lambda f: SC[s][f])(s)) for s in SCORES]
    P('\n## a. AUC, best in-box object per box vs non-mine objects\n')
    P('Positives: per target box the in-box (+2 px) object with the highest value of the score in question; negatives: all non-mine objects. Restricted: only objects with lab score in [-6, +3] (best in-box object chosen among those).\n')
    for rng in (None, (-6, 3)):
        P(f'\n### {"all objects" if rng is None else "restricted to lab score in [-6, +3]"}\n')
        P('| score | ' + ' | '.join(f'{c} AT | {c} AP' for c in SESS + ['pooled']) + ' |'); P('|---|' + '---|' * 8)
        for name, fn in allsc:
            r = auc_table(fn, rng)
            P(f'| {name} | ' + ' | '.join(f'{r[c][0]:.3f} | {r[c][1]:.3f}' for c in SESS + ['pooled']) + ' |')
        P(f'\nCounts (pooled): AT boxes with an object {r["pooled"][2]}, AP {r["pooled"][3]}, non-mine objects {r["pooled"][4]}.')

    P('\n### a2. AUC by site of the held-out session (all objects)\n')
    P('Per site: its target boxes (`box_sites`) in the held-out session; positive = best in-box object under the score; negatives = non-mine objects of the frames where the site is boxed. Entry = most frequent catalogue entry giving S_lr at the positives.\n')
    P('| site | class | n boxes | AUC S_lr | AUC S_rare | AUC S_lr_far | AUC lab | most frequent S_lr entry |'); P('|---|---|---|---|---|---|---|---|')
    for C in SESS:
        for sid in sorted([s for s in sites if sites[s]['sess'] == C], key=lambda s: sites[s]['index']):
            fr = [(f, i) for f in frames if sess_of[f] == C for i in np.where(L['frames'][f]['box_sites'] == sid)[0]]
            if not fr: continue
            cells = []
            for name in ['S_lr', 'S_rare', 'S_lr_far', 'lab']:
                pos = []; neg = []; ents = []
                for f in sorted(set(x[0] for x in fr)):
                    sc = labsc[f] if name == 'lab' else SC[name][f]
                    bb = boxbest(f, sc); neg.extend(sc[lab[f]['nm']])
                    for (g, i) in fr:
                        if g == f and bb[i] >= 0:
                            pos.append(sc[bb[i]])
                            if name == 'S_lr': ents.append(ARG[f][0][bb[i]])
                cells.append(f'{auc(pos, neg):.3f}')
                if name == 'S_lr':
                    u, cn = np.unique(ents, return_counts=True) if ents else (['-'], [0])
                    ent = f'{u[np.argmax(cn)]} ({max(cn)}/{len(ents)})'
            P(f'| {lab_of[sid]} | {sites[sid]["cls"]} | {len(fr)} | ' + ' | '.join(cells) + f' | {ent} |')

    # ---------------- b
    def ranks(scf):
        out = []
        for f in frames:
            sc = scf(f); bb = boxbest(f, sc); negm = lab[f]['nm']
            bs = L['frames'][f]['box_sites']
            for i, c in enumerate(D[f]['tc']):
                rk = np.inf if bb[i] < 0 else int((sc[negm] > sc[bb[i]]).sum())
                out.append((sess_of[f], c[:2], bool(labfound[f][i]), rk, lab_of.get(int(bs[i]), '-')))
        return out
    P('\n## b. In-frame rank of the boxes the lab misses\n')
    P('rank = number of non-mine objects of the frame scoring higher than the box\'s best in-box object (under that score); no object in the box -> rank infinity. Cell: n missed: rank<1 / <3 / <5.\n')
    P('| score | ' + ' | '.join(f'{S} {c}' for S in SESS + ['pooled'] for c in ('AT', 'AP', 'all')) + ' | morning:10 | noon:15 | noon:1 |'); P('|---|' + '---|' * 15)
    RR = {name: ranks(fn) for name, fn in allsc}
    for name in RR:
        rr = RR[name]; cells = []
        def cell(x):
            rk = np.array([r[3] for r in x]); return f'{len(x)}: {(rk<1).sum()}/{(rk<3).sum()}/{(rk<5).sum()}'
        for S in SESS + ['pooled']:
            for cl in ('at', 'ap', 'all'):
                cells.append(cell([r for r in rr if not r[2] and (S == 'pooled' or r[0] == S) and (cl == 'all' or r[1] == cl)]))
        for sl in ('morning:10', 'noon:15', 'noon:1'):
            cells.append(cell([r for r in rr if not r[2] and r[4] == sl]))
        P(f'| {name} | ' + ' | '.join(cells) + ' |')
    P('\nBoxes the lab finds: share with rank < 3.\n')
    P('| score | ' + ' | '.join(f'{S} {c}' for S in SESS + ['pooled'] for c in ('AT', 'AP')) + ' |'); P('|---|' + '---|' * 8)
    for name in RR:
        cells = []
        for S in SESS + ['pooled']:
            for cl in ('at', 'ap'):
                x = np.array([r[3] for r in RR[name] if r[2] and (S == 'pooled' or r[0] == S) and r[1] == cl])
                cells.append(f'{(x<3).mean():.2f} (n={len(x)})')
        P(f'| {name} | ' + ' | '.join(cells) + ' |')

    # ---------------- c
    def evalZ(Zf, t, SS):
        apm = atm = fum = fnm = 0
        for f in frames:
            if sess_of[f] not in SS: continue
            m = D[f]['m']; Z, keep = Zf[f]; sel = keep[Z[keep] >= t]
            fo, u = match(D[f]['tb'], np.c_[m[sel, :2], Z[sel]])
            for i, c in enumerate(D[f]['tc']):
                if fo[i] < 0:
                    if c.startswith('ap'): apm += 1
                    else: atm += 1
            fl = sel[u < 0]; fum += lab[f]['um'][fl].sum(); fnm += (~lab[f]['um'][fl]).sum()
        return apm, atm, fum + fnm, fum, fnm

    def sweep_t(Zf):
        allZ = np.unique(np.concatenate([Zf[f][0][Zf[f][1]] for f in frames]))
        allZ = allZ[allZ >= -6]
        lo, hi = 0, len(allZ) - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if evalZ(Zf, allZ[mid], SESS)[2] <= 142: hi = mid
            else: lo = mid + 1
        if lo == 0: print('WARNING sweep at lower boundary', flush=True)
        return allZ[lo]
    fmt = lambda e: f'{e[0]}/{e[1]}/{e[2]}({e[3]},{e[4]})'
    P('\n## c. What-if Z = lab + w * clip(S - q, lo, 10), no fitting\n')
    P('q = 99th percentile of S over the frame\'s objects. Two-sided: lo = -10; one-sided Z+: lo = 0. Objects closer than 3 px merged (greedy by Z, keep the larger). Answers Z >= 0, +2 px greedy match. Cell: AP missed / AT missed / answers on no box (on unboxed mine, on non-mine). Last two columns: threshold t = lowest Z value with pooled answers-on-no-box <= 142 (bisection over Z values >= -6; FA is not exactly monotone in t) and the pooled errors there.\n')
    P('| score | form | w | ' + ' | '.join(SESS + ['pooled']) + ' | t | pooled @ t |'); P('|---|---|---|' + '---|' * 6)
    Zlab = {f: (labsc[f], nms(D[f]['m'], labsc[f])) for f in frames}
    P('| lab (merged) | - | - | ' + ' | '.join(fmt(evalZ(Zlab, 0.0, SS)) for SS in [[S] for S in SESS] + [SESS]) + f' | 0 | {fmt(evalZ(Zlab, 0.0, SESS))} |')
    for name in SCORES:
        for lo, form in ((-10, 'Z'), (0, 'Z+')):
            for w in (0.25, 0.5, 1.0):
                Zf = {}
                for f in frames:
                    S = SC[name][f]; q = np.percentile(S, 99)
                    Z = labsc[f] + w * np.clip(S - q, lo, 10); Zf[f] = (Z, nms(D[f]['m'], Z))
                cells = [fmt(evalZ(Zf, 0.0, SS)) for SS in [[S] for S in SESS] + [SESS]]
                t = sweep_t(Zf)
                P(f'| {name} | {form} | {w} | ' + ' | '.join(cells) + f' | {t:.3f} | {fmt(evalZ(Zf, t, SESS))} |')
                print(name, form, w, time.time() - t0, flush=True)

    # ---------------- d
    P('\n## d. Calibration: objects above the frame\'s 99.5th percentile of the score\n')
    P('Cell: n objects: share boxed / unboxed mine / non-mine. (Base rates over all objects in the label line of the Sanity section.)\n')
    P('| score | ' + ' | '.join(SESS + ['pooled']) + ' |'); P('|---|' + '---|' * 4)
    for name in SCORES + ['lab score']:
        cells = []
        for SS in [[S] for S in SESS] + [SESS]:
            nb = nu = nn = 0
            for f in frames:
                if sess_of[f] not in SS: continue
                S = labsc[f] if name == 'lab score' else SC[name][f]
                top = S > np.percentile(S, 99.5)
                nb += (top & lab[f]['boxed']).sum(); nu += (top & lab[f]['um']).sum(); nn += (top & lab[f]['nm']).sum()
            N = nb + nu + nn; cells.append(f'{N}: {nb/N:.2f} / {nu/N:.2f} / {nn/N:.2f}')
        P(f'| {name} | ' + ' | '.join(cells) + ' |')
    P('\nBase rates (all objects): ' + '; '.join(f'{S}: boxed {a/(a+b+c):.4f}, unboxed mine {b/(a+b+c):.4f}' for S, (a, b, c) in nlab.items()) + '.')

    P("""
## Plain statements (hand-written from the reported run; numbers above are regenerated, this text is not)

- With a background term the catalogue is no longer below chance: pooled AUC S_lr 0.753 (AT) / 0.856 (AP) vs 0.440 / 0.578 for S_cat. But the colour-rarity control S_rare, which uses no catalogue at all, is better: 0.917 / 0.891. Only in noon does S_lr beat S_rare (AT 0.961 vs 0.951, AP 0.951 vs 0.932). Restricting to the far entries changes little (pooled 0.760 / 0.847).
- Morning is where the catalogue fails (S_lr AT 0.541, AP 0.630): the morning bodies with their own dark/blue colours (morning:5, 6, 7, 8, 11, 12) have no counterpart in noon/afternoon, and S_lr ranks their boxes below the frames' ground (site AUC 0.02-0.41), while S_rare finds them (0.93-1.00). Bodies that recur across sessions (noon:5, 6, 8, 10, 11, 14, 16, 17; afternoon:6, 7, 9-13, 15, 17) are recognised with AUC >= 0.99. Near-ground bodies (noon:12, afternoon:12, afternoon:16) are not (0.44-0.69).
- Missed boxes: under S_lr only 3 / 7 / 13 of the 151 have < 1 / 3 / 5 non-mines of their frame above them (lab score 46 / 78 / 97; S_rare 12 / 19 / 25). For morning:10, noon:15, noon:1 it is 0/1/1, 0/0/0, 0/0/0. Colour alone does not single out the boxes the lab misses.
- What-if: no combination improves the lab on all three errors at once. Two-sided Z cuts answers on no box (e.g. S_lr w=0.25: 65) but costs AT misses (98 vs 61). At FA = 142 the best is S_lr w=0.25 at 83 AP / 74 AT missed (lab 90 / 61). One-sided Z+ w=0.25 gives 88/61/147 (S_lr) and 81/56/167 (S_rare) at t = 0. At FA = 142: 88/62 (S_lr) and 86/60 (S_rare), i.e. 1-5 boxes fewer missed in total.
- Calibration: of the objects above a frame's 99.5th S_lr percentile, 54% are boxed (morning 30%, noon 73%, afternoon 60%), against base rates of 1.2-1.6%. The lab score's own top 0.5% is 92% boxed.

## Deviations, choices, notes

- Features, refinement, frame scale k (`scale` else `medAT_boxes`), catalogue (training sites with >= 5 usable views), Sigma_w (pooled within-site over training sites with >= 2 views, + ridge 0.01*trace/3*I, as in `P3_cat_colour.py`) and the object labels are taken unchanged from `reviews/P3_cat_colour.py` (functions imported or copied). The Sigma_w in d2 and in logdet is the ridged one.
- Background law per (frame, radius index j): j = qidx(rel_e*k/2) on the 1.15^j grid as cached; m_R, C_R are computed from all the frame's lab objects at that j (refined centres, no labels). x is not clipped when evaluating d2(x; m_R, C_R); only the covariance estimate uses the clipped values.
- S_rare uses the set of radius indices used by the frame's catalogue entries (all entries, not only the far ones).
- S_lr_far: entries are selected by mu_e' Sigma_w^-1 mu_e >= 9, i.e. distance from 0 = the frame median that the N1 normalisation subtracts (the training sessions' typical ground).
- a2: per-site negatives are the non-mine objects of the frames where that site is boxed (pooled over those frames). Sites with only removed/unboxed views do not appear.
- c: the 99th percentile q is over all the frame's objects before merging. Threshold sweep restricted to Z >= -6 candidates (a warning is printed if the bisection ends at that boundary; none was printed unless stated below) (the lab's FA at t=0 is 142, so the sweep point lies near 0).
- The frame scale k of held-out frames comes from `layouts.pkl` (registration used boxes of all sessions), as in the previous test.
""")
    P(f'\nRun time: {time.time()-t0:.0f} s.')
    open(f'{LAB}/reviews/P3_results_cat_lr.md', 'w').write('\n'.join(md) + '\n')
    print('\n'.join(md))


if __name__ == '__main__':
    main()
