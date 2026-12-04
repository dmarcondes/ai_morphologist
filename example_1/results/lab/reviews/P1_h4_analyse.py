"""P1_h4 analysis: particles.csv, summary.md, figures from /tmp/rp/h4/img/*.pkl (see P1_h4_run.py)."""
import os, csv, json, pickle
import numpy as np
from scipy import ndimage as ndi
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

LAB = '/lab'
H4 = '/tmp/rp/h4'
TEX = {'w34_CC_F1', 'w34_CC_F2', 'w34_CC_F3', 'w02_MLO_F2', 'w09_CC_F1', 'w17_MLO_F2', 'w10_MLO_F1'}
FCLASS = {**{i: 'texture' for i in TEX}, 'w23_MLO_F2': 'linear', 'w12_CC_F1': 'linear', 'w28_CC_F2': 'linear',
          'w38_CC_F1': 'object', 'w18_MLO_F1': 'object',
          'w31_MLO_F1': 'calcium', 'w21_MLO_F2': 'calcium', 'w14_MLO_F2': 'calcium'}
FIGS = ['w02_MLO_F2', 'w09_CC_F1', 'w10_MLO_F1', 'w34_CC_F1', 'w11_CC_T1', 'w08_MLO_T1', 'w07_CC_T1', 'w15_CC_T1']
VARS = [(L, v) for L in (15, 30) for v in ('plain', 'robust')]
D2 = [(dy, dx) for dy in range(-2, 3) for dx in range(-2, 3) if dy*dy+dx*dx <= 4]

rois = list(csv.DictReader(open('/tmp/rp/rois.csv')))
by = {}
for r in rois: by.setdefault(f"{r['woman']}_{r['view']}", []).append(r)

rows = []; chk = {}; missing = []; nmem_tot = {}; figdata = {}
for tag in sorted(by):
    if not os.path.exists(f'{H4}/img/{tag}.pkl'):
        missing.append(tag); continue
    w, view = tag.split('_')
    R = pickle.load(open(f'{H4}/img/{tag}.pkl', 'rb'))
    d = pickle.load(open(f'/tmp/rp/dump/{tag}_recent.pkl', 'rb'))
    o = d['o']; col = {c: i for i, c in enumerate(d['cols'])}; S = d['S']; alive = d['alive']; px = R['px']
    chk[tag] = R['chk']
    z = np.load(f'{LAB}/data/{w}/{view}_recent_target.npz')
    mc = z['mc_mask']; reg = z['region_mask']
    lab, n = ndi.label(mc, structure=np.ones((3, 3)))
    eqd = np.concatenate([[0], 2*np.sqrt(ndi.sum(np.ones_like(lab), lab, range(1, n+1))/np.pi)*px]) if n else np.zeros(1)
    Hh, Ww = mc.shape
    for r in by[tag]:
        cy, cx = float(r['cy']), float(r['cx'])
        cand = [g for g in d['regions'] if np.hypot(g['cy']-cy, g['cx']-cx)*px <= 8.0]
        grp = max(cand, key=lambda g: g['score']) if cand else None
        mem = set(int(i) for i in grp['mem']) if grp is not None else set()
        nmem_tot[r['id']] = sum(1 for i in mem if o[i, col['oct']] <= 1)
        ent = R['rois'][r['id']]
        if 'win' in ent: figdata[r['id']] = (ent['win'], mem, o, col, R['off'], mc)
        for k in (0, 1):
            e = ent[k]
            for j, i in enumerate(e['idx']):
                ism = int(i in mem)
                if not ((alive[i] and S[i] >= -3) or ism): continue
                y, x = o[i, col['y']], o[i, col['x']]
                iy, ix = int(np.clip(round(y), 0, Hh-1)), int(np.clip(round(x), 0, Ww-1))
                labs = {lab[iy+dy, ix+dx] for dy, dx in D2 if 0 <= iy+dy < Hh and 0 <= ix+dx < Ww}
                painted = int(any(eqd[l] >= 0.2 for l in labs if l > 0))
                row = dict(roi=r['id'], kind=r['kind'], fclass=FCLASS.get(r['id'], ''), woman=w, view=view, idx=int(i),
                           y=y, x=x, oct=k, S=float(S[i]), alive=int(alive[i]), std_sel=int(alive[i] and S[i] >= -3),
                           W=o[i, col['W']], T8=o[i, col['T8']], T15=o[i, col['T15']], T30=o[i, col['T30']],
                           Wt=float(e['Wt'][j]))
                for L, v in VARS:
                    g1, A = float(e[(L, v)][0][j]), float(e[(L, v)][1][j])
                    row[f'g1_{L}{v[0]}'] = g1; row[f'sec_{L}{v[0]}'] = A-g1
                    row[f'Tsup_{L}{v[0]}'] = row['Wt']-g1; row[f'Tadd_{L}{v[0]}'] = max(row['Wt']-A, 0.0)
                row.update(member=ism, painted=painted, in_target=int(reg[iy, ix]))
                rows.append(row)

keys = list(rows[0].keys())
with open(f'{H4}/particles.csv', 'w', newline='') as fh:
    wr = csv.DictWriter(fh, keys); wr.writeheader(); wr.writerows(rows)

# ---------------------------------------------------------------- summary
P = {k: np.array([r[k] for r in rows]) for k in keys}
out = ['# P1_h4: additive vs sup line residue at lab grains (octaves 0-1)', '']
out += ['Definitions: line footprints = 1-px discrete segments of Euclidean length L (px at the octave), 12 '
           'orientations; plain = grey opening; robust = 25th-percentile rank filter then dilation, min with Wt. '
           'g1 = max over theta; A = max over pairs >= 30 deg apart of G1+G2, capped at Wt; T_sup = Wt-g1, '
           'T_add = max(Wt-A, 0). Lab T15/T30 = diameter-opening contrasts from the dump. Threshold 4 everywhere. '
           'Particle rows: alive & S>=-3 & oct<=1 & within 10 mm of ROI centre, plus all oct<=1 members of the ROI '
           'group (column std_sel distinguishes). painted = within 2 px of an mc_mask component of eq. diameter '
           '>= 0.2 mm.', '']
if missing: out += [f'**Missing (dump not available at run time): {", ".join(missing)}**', '']
out += ['## 1. Reconstruction check', '',
        'Wt rebuilt at octaves 0 and 1 compared with column W at every octave-0/1 grain of every processed image '
        '(not a sample).', '', '| image | n oct0 | max abs diff oct0 | n oct1 | max abs diff oct1 |', '|---|---|---|---|---|']
for t, c in chk.items():
    out.append(f'| {t} | {c[0][0]} | {c[0][1]:.2g} | {c[1][0]} | {c[1][1]:.2g} |')
mx = max(max(c[0][1], c[1][1]) for c in chk.values())
out += ['', f'Overall max abs difference: {mx:.3g} over {sum(c[0][0]+c[1][0] for c in chk.values())} grains.', '']


def cnt(m):
    return (f"{m.sum()} | {(P['T15'][m] >= 4).sum()} | "
            + ' | '.join(f"{(P[f'Tsup_{L}{v}'][m] >= 4).sum()}/{(P[f'Tadd_{L}{v}'][m] >= 4).sum()}"
                         for L, v in [(15, 'p'), (15, 'r')])
            + f" | {(P['T30'][m] >= 4).sum()} | "
            + ' | '.join(f"{(P[f'Tsup_{L}{v}'][m] >= 4).sum()}/{(P[f'Tadd_{L}{v}'][m] >= 4).sum()}"
                         for L, v in [(30, 'p'), (30, 'r')]))


hdr = ('| n | lab T15>=4 | sup/add L15 plain | sup/add L15 robust | lab T30>=4 | sup/add L30 plain | '
       'sup/add L30 robust |')
out += ['## 2. Per ROI', '', 'Cells "a/b": a = # with T_sup >= 4, b = # with T_add >= 4.', '',
        '### False ROIs: members of the lab group (oct 0-1)', '',
        '| roi | class | score | members oct0-1 (in dump) ' + hdr, '|---|---|---|---' + '|---'*7 + '|']
for r in rois:
    if r['kind'] != 'false': continue
    m = (P['roi'] == r['id']) & (P['member'] == 1)
    out.append(f"| {r['id']} | {FCLASS[r['id']]} | {r['score']} | {nmem_tot.get(r['id'], 'NA')} " + '| ' + cnt(m) + ' |')
out += ['', '### Target ROIs', '', 'Row 1: members of the highest-score lab group within 8 mm; row 2 (p): painted '
        'particles in the target region within 10 mm (member or not).', '',
        '| roi | set ' + hdr, '|---|---' + '|---'*7 + '|']
for r in rois:
    if r['kind'] != 'target': continue
    m = (P['roi'] == r['id']) & (P['member'] == 1)
    mp = (P['roi'] == r['id']) & (P['painted'] == 1) & (P['in_target'] == 1) & (P['std_sel'] == 1)
    out.append(f"| {r['id']} | mem({nmem_tot.get(r['id'], 'NA')}) | " + cnt(m) + ' |')
    out.append(f"| {r['id']} | p | " + cnt(mp) + ' |')

# ---- pooled classes (dedupe by image, grain)
img = np.array([f'{a}_{b}' for a, b in zip(P['woman'], P['view'])])
gid = np.array([f'{a}:{b}' for a, b in zip(img, P['idx'])])
memany = {g for g, m in zip(gid, P['member']) if m == 1}
cls = {
    'a texture members': (P['fclass'] == 'texture') & (P['member'] == 1),
    'b painted in target': (P['painted'] == 1) & (P['in_target'] == 1) & (P['std_sel'] == 1),
    'c linear members': (P['fclass'] == 'linear') & (P['member'] == 1),
    'c object members': (P['fclass'] == 'object') & (P['member'] == 1),
    'c calcium members': (P['fclass'] == 'calcium') & (P['member'] == 1),
    'd background': (P['painted'] == 0) & (P['in_target'] == 0) & (P['std_sel'] == 1)
                    & np.array([g not in memany for g in gid]),
}


def dedupe(m):
    seen = set(); keep = np.zeros(len(m), bool)
    for i in np.nonzero(m)[0]:
        if gid[i] not in seen: seen.add(gid[i]); keep[i] = True
    return keep


def auc(pos, neg):
    if len(pos) == 0 or len(neg) == 0: return np.nan
    allv = np.concatenate([pos, neg]); rk = ndi.rank_filter if False else None
    from scipy.stats import rankdata
    rr = rankdata(allv)
    return (rr[:len(pos)].sum()-len(pos)*(len(pos)+1)/2)/(len(pos)*len(neg))


out += ['', '## 3. Pooled (deduplicated by grain)', '']
for L in (15, 30):
    out += [f'### L = {L}', '', '| class | n | n T_sup>=4 (plain/robust) | ratio T_add/T_sup quartiles plain | '
            'quartiles robust | frac T_add>=4 given T_sup>=4 plain | robust | frac lab T%d>=4 |' % L,
            '|---|---|---|---|---|---|---|---|']
    for name, m in cls.items():
        m = dedupe(m); cells = []; fr = []; ns = []
        for v in 'pr':
            s = m & (P[f'Tsup_{L}{v}'] >= 4); ns.append(str(s.sum()))
            q = np.quantile(P[f'Tadd_{L}{v}'][s]/P[f'Tsup_{L}{v}'][s], [.25, .5, .75]) if s.sum() else [np.nan]*3
            cells.append('%.2f / %.2f / %.2f' % tuple(q))
            fr.append('%.2f' % ((P[f'Tadd_{L}{v}'][s] >= 4).mean() if s.sum() else np.nan))
        out.append(f"| {name} | {m.sum()} | {'/'.join(ns)} | {cells[0]} | {cells[1]} | {fr[0]} | {fr[1]} | "
                   f"{(P[f'T{L}'][m] >= 4).mean():.2f} |")
    out.append('')

# separation a vs b
ma, mb = dedupe(cls['a texture members']), dedupe(cls['b painted in target'])
out += ['### Line support at the particle pixel (medians over the class, all particles)', '',
        '| class | n | Wt | g1 L15 p | second L15 p | g1 L15 r | second L15 r | g1 L30 p | second L30 p | g1 L30 r | second L30 r |',
        '|---|---|---|---|---|---|---|---|---|---|---|']
for name, m in cls.items():
    m = dedupe(m)
    if not m.sum(): continue
    out.append(f"| {name} | {m.sum()} | {np.median(P['Wt'][m]):.1f} | " +
               ' | '.join(f"{np.median(P[f'{s}_{L}{v}'][m]):.1f}" for L in (15, 30) for v in 'pr' for s in ('g1', 'sec')) + ' |')
out.append('')
out += ['### Separation texture members (a) vs painted target particles (b)', '',
        'Kept fraction at threshold 4 (all particles of the class, no T_sup pre-selection) and AUC '
        '(P[b value > a value]).', '', '| statistic | kept a | kept b | AUC b vs a |', '|---|---|---|---|']
stats = [('lab T15', P['T15']), ('lab T30', P['T30'])] + \
        [(f'T_{t} L{L} {"plain" if v == "p" else "robust"}', P[f'T{t}_{L}{v}']) for L in (15, 30) for v in 'pr'
         for t in ('sup', 'add')]
for nm, s in stats:
    out.append(f'| {nm} | {(s[ma] >= 4).mean():.2f} | {(s[mb] >= 4).mean():.2f} | {auc(s[mb], s[ma]):.3f} |')
out.append('')

# ---- section 4 failures
out += ['## 4. Verdict data', '']
out.append('### Targets: painted particles (in target, within 10 mm) with T_sup(L15 robust) >= 4 that the additive '
           'residue drops (T_add < 4)')
out += ['', '| roi | painted with T_sup>=4 | dropped by T_add | kept | dropped (L15 plain) of sup-plain>=4 |',
        '|---|---|---|---|---|']
tl = []
for r in rois:
    if r['kind'] != 'target': continue
    m = (P['roi'] == r['id']) & (P['painted'] == 1) & (P['in_target'] == 1) & (P['std_sel'] == 1)
    s = m & (P['Tsup_15r'] >= 4); dr = s & (P['Tadd_15r'] < 4)
    sp = m & (P['Tsup_15p'] >= 4); drp = sp & (P['Tadd_15p'] < 4)
    tl.append((dr.sum()/max(s.sum(), 1), dr.sum(), r['id'], s.sum(), drp.sum(), sp.sum()))
tl.sort(reverse=True)
for fr, nd, i, ns, ndp, nsp in tl:
    out.append(f'| {i} | {ns} | {nd} ({fr:.0%}) | {ns-nd} | {ndp}/{nsp} |')
out += ['', '### False side: texture-group members that survive the additive residue (T_add L15 robust >= 4), '
        'sorted by T_add', '', '| roi | idx | y | x | oct | S | Wt | lab T15 | T_sup15r | T_add15r | T_add15p | T_add30r |',
        '|---|---|---|---|---|---|---|---|---|---|---|---|']
m = ma & (P['Tadd_15r'] >= 4)
for i in np.nonzero(m)[0][np.argsort(-P['Tadd_15r'][m])]:
    out.append(f"| {P['roi'][i]} | {P['idx'][i]} | {P['y'][i]:.0f} | {P['x'][i]:.0f} | {P['oct'][i]} | {P['S'][i]:.2f} | "
               f"{P['Wt'][i]:.1f} | {P['T15'][i]:.1f} | {P['Tsup_15r'][i]:.1f} | {P['Tadd_15r'][i]:.1f} | "
               f"{P['Tadd_15p'][i]:.1f} | {P['Tadd_30r'][i]:.1f} |")
out += ['', '### Per texture ROI: members with lab T15>=4 / T_sup15r>=4 / T_add15r>=4 / T_add30r>=4', '']
for r in sorted(TEX):
    mm = (P['roi'] == r) & (P['member'] == 1)
    out.append(f"- {r}: n={mm.sum()}  {(P['T15'][mm] >= 4).sum()} / {(P['Tsup_15r'][mm] >= 4).sum()} / "
               f"{(P['Tadd_15r'][mm] >= 4).sum()} / {(P['Tadd_30r'][mm] >= 4).sum()}")
out += ['', 'VERDICT_PLACEHOLDER', '']
open(f'{H4}/summary_auto.md', 'w').write('\n'.join(out))

# ---------------------------------------------------------------- figures
for rid in FIGS:
    if rid not in figdata: print('no fig data', rid); continue
    win, mem, o, col, off, mc = figdata[rid]
    r = next(x for x in rois if x['id'] == rid); w, view = r['woman'], r['view']
    a = np.load(f'{LAB}/data/{w}/{view}_recent.npy')
    cy, cx = int(round(float(r['cy']))), int(round(float(r['cx'])))
    y0, x0 = cy-150, cx-150
    raw = a[max(0, y0):y0+300, max(0, x0):x0+300].astype(float)
    lo, hi = np.percentile(raw, [0.5, 99.9])
    oy, ox = y0-off[0]-win['ya'], x0-off[1]-win['xa']
    sl = (slice(max(0, oy), oy+300), slice(max(0, ox), ox+300))
    Wv = win['Wwin'][sl]; Ts = (win['Wwin']-win['g1'])[sl]; Ta = np.maximum(win['Wwin']-win['A'], 0)[sl]
    fig, ax = plt.subplots(1, 4, figsize=(20, 5.4))
    ax[0].imshow(raw, cmap='gray', vmin=lo, vmax=hi)
    ax[0].contour(mc[max(0, y0):y0+300, max(0, x0):x0+300], levels=[0.5], colors='r', linewidths=0.7)
    for i in mem:
        yy, xx = o[i, col['y']]-max(0, y0), o[i, col['x']]-max(0, x0)
        if 0 <= yy < 300 and 0 <= xx < 300:
            ax[0].add_patch(plt.Circle((xx, yy), 4, fill=False, color='c', lw=0.8))
    for k, (im, t) in enumerate([(Wv, 'Wt'), (Ts, 'T_sup L15 robust'), (Ta, 'T_add L15 robust')]):
        h = ax[k+1].imshow(im, cmap='magma', vmin=0, vmax=12); ax[k+1].set_title(t); plt.colorbar(h, ax=ax[k+1], fraction=0.046)
    ax[0].set_title(f'{rid} raw (octave 0, 300 px)')
    for x_ in ax: x_.set_xticks([]); x_.set_yticks([])
    plt.tight_layout(); plt.savefig(f'{H4}/fig_{rid}.png', dpi=90); plt.close()
print('missing', missing, 'rows', len(rows))
