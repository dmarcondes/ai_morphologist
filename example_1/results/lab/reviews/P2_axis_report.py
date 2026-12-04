"""Reviewer P, round 2 -- axis study, step 3: figures prof_<w>.png and tables (markdown) from m1.json / m2.json.
Run from the lab root: python3 -B reviews/P2_axis_report.py"""
import sys, json
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
sys.path.insert(0, 'reviews')
import P2_axis_analyse as A

O = '/tmp/p2/axis'
m1 = json.load(open(f'{O}/m1.json')); m2 = json.load(open(f'{O}/m2.json'))
f = lambda x, n=2: '-' if x is None else (f'{x:.{n}f}' if isinstance(x, float) else str(x))
L = []

# ------------------------------------------------------------------ table 1
ANG = list(range(-40, 41, 10))
for kind in ['P', 'I', 'Ilit']:
    L.append(f'\n### Table 1{kind}: profile agreement, calcium image {kind}\n')
    L.append('| pair | op CC/MLO | u_CC | u_MLO | rho (chest +-15) | shift mm | du implied | rho_nip | rho_shape | du shape | rho_mirror | others med/max | rank shape | rank pos | best angle (rho / rho0) | mass CC/MLO | strokes CC/MLO | answers CC/MLO |')
    L.append('|' + '---|'*18)
    S = dict(mir=0, oth=0, rk1=0, pos1=0, n=0, ranks=[], auc=[], rot=[], rotbest=[], edge=0)
    for r in m1['M1']:
        R = r[kind]
        if R.get('empty'):
            L.append(f"| {r['w']} {r['ci']}-{r['mj']} | | | | empty profile (mass CC {f(R['mass_cc'])}, MLO {f(R['mass_mlo'])}) |" + ' |'*13); continue
        S['n'] += 1; S['mir'] += R['rho_c'] > R['rho_mir']; S['oth'] += R['rho_c'] > R['oth_med']; S['rk1'] += R['rank_c'] == 1
        S['pos1'] += R['rank_pos'] == 1; S['ranks'].append(R['rank_c']); S['edge'] += R['edge']
        S['auc'].append(np.mean(np.array(R['oth_all']) < R['rho_c']))
        rot = f"{R['rot_best']:+d} ({max(R['rot']):.2f}/{R['rot'][4]:.2f})" if 'rot' in R else '-'
        if 'rot' in R: S['rot'].append(R['rot']); S['rotbest'].append(R['rot_best'])
        L.append(f"| {r['w']} {r['ci']}-{r['mj']} | {'F' if r['op_cc'] else 'm'}/{'F' if r['op_mlo'] else 'm'} | {r['u_cc']:.0f} | {r['u_mlo']:.0f} | "
                 f"{R['rho']:.2f}{'*' if R['edge'] else ''} | {R['shift_mm']:+.1f} | {R['shift_nip_mm']:+.1f} | {R['rho_nip']:.2f} | {R['rho_c']:.2f} | {R['shift_c_nip_mm']:+.1f} | {R['rho_mir']:.2f} | "
                 f"{R['oth_med']:.2f}/{R['oth_max']:.2f} | {R['rank_c']}/{R['n_oth']+1} | {R['rank_pos']}/{R['n_oth']+1} | {rot} | {R['ratio']:.2f} | "
                 f"{r['strokes_cc']}/{r['strokes_mlo']} | {r['ans_cc']}/{r['ans_mlo']} |")
    L.append(f"\nSummary {kind}: n={S['n']} pairs; rho_shape > mirror in {S['mir']}/{S['n']}; rho_shape > median of other women in {S['oth']}/{S['n']}; "
             f"true partner ranked 1st (shape) in {S['rk1']}/{S['n']}, (position, chest frame) in {S['pos1']}/{S['n']}; median rank {np.median(S['ranks']):.0f} of ~{R['n_oth']+1}; "
             f"mean fraction of other-woman profiles beaten (AUC) {np.mean(S['auc']):.2f}; best chest-frame shift at the +-15 mm edge in {S['edge']}/{S['n']}.")
    if S['rot']:
        mr = np.mean(S['rot'], 0)
        L.append(f"Rotated MLO axis, mean rho_shape over pairs by angle {ANG}: {', '.join(f'{x:.3f}' for x in mr)}; best-angle histogram: "
                 + ', '.join(f'{a:+d}:{S["rotbest"].count(a)}' for a in ANG if S['rotbest'].count(a)))
L.append("\nColumns: op F/m = operator found / missed the region in that view (an answered operator region touches it). u = column distance of the region centroid from the lab's nipple (mm). "
         "rho = max cosine NCC over shifts of +-15 mm in the chest-wall frame (* = at the edge); shift = MLO position minus CC position (chest frame); du implied = u_MLO - u_CC implied by that shift. "
         "rho_nip = same, shifts +-15 mm around equal nipple distance. rho_shape = profiles brought to the same centroid, +-15 mm. du shape = u_MLO - u_CC implied by the best shape-mode alignment (the measured displacement of the calcium profile between views, in the nipple frame). rho_mirror = MLO mirrored about its centroid, same. "
         "others = other women's MLO target profiles in place of the MLO one (shape mode). rank shape/pos = rank of the true partner among true+others (shape mode / chest-frame mode). "
         "best angle = rotation of the MLO projection axis maximising rho_shape (point-splatted profiles), rho at that angle / at 0. mass = total calcium in the dilated region. strokes = painted strokes (mc rows) in the region; answers = operator mc answers (score >= mc_threshold) in the region.")

# ------------------------------------------------------------------ table 2
L.append('\n### Table 2a: transfer, primary configuration (template I, window 10 mm, search +-25 mm around equal nipple distance)\n')
L.append('| pair | A->B | missed in B | rank of best hit / #cand (#hit cands) | hit NCC | top NCC | top at (row,col) | top shift mm | top is hit | null tops (3 other women) |')
L.append('|' + '---|'*10)
prim = [r for r in m2 if r['kind'] == 'I' and r['frame'] == 'nip' and r['h'] == 10]
for r in prim:
    L.append(f"| {r['w']} {r['pair']} | {r['A']}->{r['B']} | {'**MISSED**' if r['missed'] else ''} | {f(r.get('rank'))}/{r['n']} ({r.get('n_hit', 0)}) | {f(r.get('hit_ncc'))} | {f(r.get('top'))} | "
             f"{'(%d,%d)' % tuple(r['top_rc']) if r.get('top_rc') else '-'} | {f(r.get('top_shift'), 1)} | {r.get('top_is_hit')} | {', '.join(f(x) for x in r['null'])} |")
L.append('\n### Table 2b: transfer, all configurations (both directions, all pairs)\n')
L.append('| template | frame | h mm | searches | any hit cand | hit rank 1 | hit rank <=3 | median rank (when hit) | median #cand | chance rank-1 hits (sum n_hit/n) | null top > true top | missed halves: rank/#cand |')
L.append('|' + '---|'*12)
for kind in ['I', 'P']:
    for frame in ['nip', 'chest']:
        for h in [5, 10, 20]:
            rs = [r for r in m2 if r['kind'] == kind and r['frame'] == frame and r['h'] == h]
            rk = [r['rank'] for r in rs if r.get('rank')]
            nb = [(x is not None and r.get('top') is not None and x > r['top']) for r in rs for x in r['null']]
            nn = [1 for r in rs for x in r['null']]
            mh = [f"{r['w']}{r['B']}:{f(r.get('rank'))}/{r['n']}" for r in rs if r['missed']]
            L.append(f"| {kind} | {frame} | {h} | {len(rs)} | {len(rk)} | {sum(1 for x in rk if x == 1)} | {sum(1 for x in rk if x <= 3)} | "
                     f"{f(float(np.median(rk)), 0) if rk else '-'} | {np.median([r['n'] for r in rs]):.0f} | {sum(r.get('n_hit', 0)/r['n'] for r in rs if r['n']):.1f} | {sum(nb)}/{len(nn)} | {' '.join(mh)} |")
open(f'{O}/tables.md', 'w').write('\n'.join(L) + '\n')
print('tables written')

# ------------------------------------------------------------------ figures
data, pairs, notes = A.build()
want = {'w01', 'w03', 'w08', 'w09', 'w11'} | set(A.FOUND_FIG)
rows = {(r['w'], r['ci'], r['mj']): r for r in m1['M1']}
done = []
for (w, i, j, how) in pairs:
    if w not in want: continue
    cc, ml = data[w]['CC'], data[w]['MLO']; c1, c2 = cc['comps'][i], ml['comps'][j]
    r = rows[(w, i, j)]
    sI = r['I']['shift_c_mm'] if not r['I'].get('empty') else 0.0
    sP = r['P']['shift_c_mm'] if not r['P'].get('empty') else 0.0
    fig = plt.figure(figsize=(12, 9))
    # crop boxes in mm: chest-frame x (MLO moved by -sI to align with CC), rows in mm about each region centroid
    def ext(d, c, sh):
        ys, xs = np.nonzero(c['dil']); y0, x0 = c['box'][0], c['box'][2]
        xm = A.xch(d, xs+x0) - sh; ym = (ys+y0)*d['px']
        return xm.min(), xm.max(), ym.min()-c['cy']*d['px'], ym.max()-c['cy']*d['px']
    e1, e2 = ext(cc, c1, 0), ext(ml, c2, sI)
    xlo, xhi = min(e1[0], e2[0])-3, max(e1[1], e2[1])+3
    hy = max(-e1[2], e1[3], -e2[2], e2[3])+3
    for k, (d, c, sh, name) in enumerate([(cc, c1, 0.0, 'CC'), (ml, c2, sI, 'MLO')]):
        ax = fig.add_subplot(2, 2, k+1)
        img = np.load(f"data/{w}/{A.VIEWS[name]}.npy", mmap_mode='r')
        px = d['px']; W = d['W']
        # columns covering chest-frame [xlo+sh, xhi+sh]
        cols = np.arange(W); xc = A.xch(d, cols); sel = np.nonzero((xc >= xlo+sh) & (xc <= xhi+sh))[0]
        r0 = max(int((c['cy']*px-hy)/px), 0); r1 = min(int((c['cy']*px+hy)/px), d['H'])
        crop = np.log(np.asarray(img[r0:r1, sel.min():sel.max()+1], np.float32)+1)
        if d['side'] == -1: crop = crop[:, ::-1]
        xa, xb = A.xch(d, sel).min()-sh, A.xch(d, sel).max()-sh
        ya, yb = r0*px-c['cy']*px, r1*px-c['cy']*px
        lo_, hi_ = np.percentile(crop, [1, 99.5])
        ax.imshow(crop, cmap='gray', vmin=lo_, vmax=hi_, extent=(xa, xb, yb, ya), aspect='equal')
        # contours: region, dilated region, paint; I points
        def cont(mask, y0, x0, **kw):
            yy = (np.arange(mask.shape[0])+y0)*px-c['cy']*px
            xx = A.xch(d, np.arange(mask.shape[1])+x0)-sh
            o = np.argsort(xx); ax.contour(xx[o], yy, mask[:, o].astype(float), [0.5], **kw)
        cont(c['comp'], c['box'][0], c['box'][2], colors='y', linewidths=1)
        cont(c['dil'], c['box'][0], c['box'][2], colors='y', linewidths=0.6, linestyles='dashed')
        y, x, _ = d['P']; s = A.inside(c, y, x)
        ax.plot(A.xch(d, x[s])-sh, y[s]*px-c['cy']*px, ',', color='r', alpha=0.6)
        y, x, wv = d['I']; s = A.inside(c, y, x)
        ax.scatter(A.xch(d, x[s])-sh, y[s]*px-c['cy']*px, s=1, c='c', alpha=0.5, linewidths=0)
        ax.set_xlim(xlo, xhi); ax.set_ylim(hy, -hy)
        miss = (w, name) in A.MISSED
        ax.set_title(f"{w} {name} region {i if name == 'CC' else j}{' (operator MISSES)' if miss else ''}\nx = mm from chest wall" + (f' - {sh:+.1f} (aligned to CC by I shape shift)' if name == 'MLO' else ''), fontsize=9)
        ax.set_ylabel('rows, mm from region centroid', fontsize=8)
    for k, (kind, sh) in enumerate([('I', sI), ('P', sP)]):
        ax = fig.add_subplot(4, 2, 5+2*k) if False else fig.add_subplot(4, 1, 3+k)
        pc = A.region_prof(cc, c1, kind)[0]; pm = A.region_prof(ml, c2, kind)[0]
        x = np.arange(A.NB)*A.DX+A.DX/2
        ax.plot(x, pc/max(pc.max(), 1e-30), 'b', label='CC')
        ax.plot(x-sh, pm/max(pm.max(), 1e-30), 'r', label=f'MLO shifted by {-sh:+.1f} mm')
        R = r[kind]
        ax.set_xlim(xlo, xhi)
        ax.set_title(f"{kind}: rho={f(R.get('rho'))} shape={f(R.get('rho_c'))} mirror={f(R.get('rho_mir'))} others med={f(R.get('oth_med'))} rank={R.get('rank_c')}/{R.get('n_oth', 0)+1}  mass CC/MLO={f(R.get('ratio'))}", fontsize=9)
        ax.legend(fontsize=7); ax.set_yticks([])
    ax.set_xlabel('mm from chest wall (CC frame)')
    plt.tight_layout()
    nm = f'prof_{w}.png' if sum(1 for p in pairs if p[0] == w) == 1 else f'prof_{w}_{i}-{j}.png'
    plt.savefig(f'{O}/{nm}', dpi=80); plt.close(fig); done.append(nm)
print('figures', done)
