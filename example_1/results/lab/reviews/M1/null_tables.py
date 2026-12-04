"""Tables of A1-A3 from /tmp/reviewM/null/A123_*.pkl (written by null_A123.py) and of A4 from A4.pkl (null_A4.py)."""
import pickle, os
import numpy as np
from null_common import W, IM, TL, LN12, CLEAN, OUT

R = [pickle.load(open(f'{OUT}/A123_{w}_{im}.pkl', 'rb')) for w in W for im in IM if os.path.exists(f'{OUT}/A123_{w}_{im}.pkl')]
print('images:', len(R))
CELLS = [(k, L) for k in range(4) for L in TL]

# ---------------- A1 ----------------
print('\n## A1 heterogeneity: median over images (cells with N >= 400 grains T_L >= 4, dskin >= 6 mm)')
print('cell | n_img | a: Q4/Q1 (perm) | a: max/min (perm) | b: Q4/Q1 (perm) | b: max/min (perm) | c: Q4/Q1 (perm) | c: max/min (perm)')
for cell in CELLS:
    rs = [r['A1'][cell] for r in R if 'A1' in r and cell in r['A1']]
    if not rs: print(f'{cell} | 0'); continue
    row = [f'oct {cell[0]} {cell[1]}', str(len(rs))]
    for key in 'abc':
        for s, p in (('r41', 'p41'), ('rmm', 'pmm')):
            row.append(f'{np.median([x["r"][key][s] for x in rs]):.2f} ({np.median([x["r"][key][p] for x in rs]):.2f})')
    print(' | '.join(row))
print('\nA1 tail: fraction of grains with T_L >= 4 + 3b (pooled b of image/cell) in density quartiles Q1..Q4 (pooled over images)')
for nmin in (400, 30):
    for octs, lab in (((0, 1), 'oct 0-1'), ((2, 3), 'oct 2-3')):
        cnt = np.zeros(4); ncell = 0
        for r in R:
            for cell, v in r.get('tail3', {}).items():
                if cell[0] in octs and v['N'] >= nmin: cnt += v['cnt']; ncell += 1
        fr = cnt/max(cnt.sum(), 1)
        print(f'cells N>={nmin} {lab}: n_cells {ncell}, n_grains {int(cnt.sum())}, fractions ' + ' '.join(f'{x:.3f}' for x in fr))
print('\nA1 restricted to the 16 images of the unpainted women (calcium clusters raise density; check without paint)')
for octs, lab in (((0, 1), 'oct 0-1'), ((2, 3), 'oct 2-3')):
    cnt = np.zeros(4); ncell = 0
    for r in R:
        if r['w'] not in CLEAN: continue
        for cell, v in r.get('tail3', {}).items():
            if cell[0] in octs and v['N'] >= 30: cnt += v['cnt']; ncell += 1
    print(f'tail beyond 3b, cells N>=30 {lab}: n_cells {ncell}, n_grains {int(cnt.sum())}, fractions ' + ' '.join(f'{x:.3f}' for x in cnt/max(cnt.sum(), 1)))
for cell in CELLS:
    rs = [r['A1'][cell] for r in R if r['w'] in CLEAN and cell in r.get('A1', {})]
    if rs: print(f'oct {cell[0]} {cell[1]} | n_img {len(rs)} | ' + ' | '.join(
        f'{key}: Q4/Q1 {np.median([x["r"][key]["r41"] for x in rs]):.2f} ({np.median([x["r"][key]["p41"] for x in rs]):.2f})' for key in 'abc'))

# ---------------- A2 ----------------
print('\n## A2 answers of the lab (alive, evidence >= ln 12, dskin >= 6 mm): fraction per quartile of density (b) and gray (a)')
groups = {'in paint': [], 'outside paint, images with paint': [], '16 images of unpainted women': []}
nexcl = 0; nall = 0
for r in R:
    l = r.get('lab')
    if l is None: continue
    a = l['ev'] >= LN12; nall += a.sum(); nexcl += (a & (l['dskin'] < 6)).sum()
    a &= l['dskin'] >= 6
    if r['w'] in CLEAN: groups['16 images of unpainted women'].append((l['qb'][a], l['qa'][a]))
    else:
        groups['in paint'].append((l['qb'][a & (l['st'] > 0)], l['qa'][a & (l['st'] > 0)]))
        if r['n_strokes'] > 0: groups['outside paint, images with paint'].append((l['qb'][a & (l['st'] == 0)], l['qa'][a & (l['st'] == 0)]))
print(f'all answers {nall}, of which dskin < 6 mm (excluded): {nexcl}')
for g, v in groups.items():
    qb = np.concatenate([x[0] for x in v]); qa = np.concatenate([x[1] for x in v])
    fb = [np.mean(qb == i) for i in range(4)]; fa = [np.mean(qa == i) for i in range(4)]
    print(f'{g}: n={len(qb)} (unclassified {(qb < 0).sum()}) | density Q1..Q4 ' + ' '.join(f'{x:.3f}' for x in fb) +
          ' | gray Q1..Q4 ' + ' '.join(f'{x:.3f}' for x in fa))

# ---------------- A3 ----------------
size = np.concatenate([r['size'] for r in R]); inreg = np.concatenate([r['inreg'] for r in R])
rec = np.concatenate([np.full(r['n_strokes'], r['recent']) for r in R])
print(f'\n## A3 strokes: {len(size)}, >= 0.3 mm: {(size >= 0.3).sum()}, recent inside target regions: {(rec & inreg).sum()}')


def evaluate(key, t):
    found = []; per_clean = []; per_prior = []; inp = outp = 0; out_all = 0
    for r in R:
        x = r[key]; a = x['ev'] >= t; st = x['st'][a]
        f = np.zeros(r['n_strokes']+1, bool); f[st] = True; found.append(f[1:])
        if r['w'] in CLEAN: per_clean.append(a.sum())
        if 'prior' in r['im']: per_prior.append(a.sum())
        if r['n_strokes'] > 0: inp += (st > 0).sum(); outp += (st == 0).sum()
        out_all += (st == 0).sum()
    f = np.concatenate(found)
    return dict(clean=(np.mean(per_clean), np.median(per_clean)), prior=(np.mean(per_prior), np.median(per_prior)),
                found=f.sum(), f03=f[size >= 0.3].sum(), freg=f[rec & inreg].sum(), inp=inp, outp=outp, out_all=out_all)


def line(name, t, e):
    print(f'{name} | {t:.3f} | {e["clean"][0]:.2f} / {e["clean"][1]:.1f} | {e["prior"][0]:.2f} / {e["prior"][1]:.1f} | '
          f'{e["found"]} | {e["f03"]} | {e["freg"]} | {e["inp"]} | {e["outp"]} | {e["out_all"]}')


print('score | threshold | answers/img unpainted women mean/median | answers/img priors mean/median | strokes found (1330) | '
      '>=0.3 mm (812) | recent in regions (387) | answers in paint | outside paint (painted imgs) | outside paint (all 152)')
base = evaluate('lab', LN12); line('lab S', LN12, base)
for key, name in (('A3b', "S' density (b)"), ('A3a', "S' gray (a)")):
    line(name, LN12, evaluate(key, LN12))
    evs = np.sort(np.concatenate([r[key]['ev'][r[key]['st'] == 0] for r in R]))[::-1]
    K = base['out_all']
    t = (evs[K-1]+evs[K])/2 if K < len(evs) else evs[-1]
    line(name+' equal cost', t, evaluate(key, t))
for key, name in (('lab', 'lab S'), ('A3b', "S' density"), ('A3a', "S' gray")):
    g = [r['n_grains_S_ge_ln12'] if key == 'lab' else r[key]['n_grains_S_ge_ln12'] for r in R if r['w'] in CLEAN]
    print(f'grains (not particles) with score >= ln 12 per image, unpainted women, {name}: mean {np.mean(g):.2f} median {np.median(g):.1f}')

# ---------------- A4 ----------------
f4 = f'{OUT}/A4.pkl'
if os.path.exists(f4):
    A = pickle.load(open(f4, 'rb'))
    print(f'\n## A4 robust scale of Z, median over {len(A)} images (and median over images of max/min over the classes)')
    for o in (0, 2):
        v = lambda k: np.array([A[i][o][k] for i in A])
        print(f'octave {o}: all eroded mask {np.median(v("all_eroded")):.3f}, all breast {np.median(v("all_breast")):.3f}')
        for k, labs in (('dist', ['2-6', '6-12', '12-25', '>25 mm']), ('E', ['E Q1', 'Q2', 'Q3', 'Q4']), ('lev', ['lev Q1', 'Q2', 'Q3', 'Q4'])):
            m = v(k); mm = np.nanmax(m, 1)/np.nanmin(m, 1)
            print(f'  {k}: ' + ' | '.join(f'{a} {b:.3f}' for a, b in zip(labs, np.nanmedian(m, 0))) +
                  f' | max/min median {np.median(mm):.2f} (range {mm.min():.2f}-{mm.max():.2f})')
