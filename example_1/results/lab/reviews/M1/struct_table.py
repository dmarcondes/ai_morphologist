# Reviewer M, round 1. struct_table.py: /tmp/reviewM/struct/regions.pkl -> reviews/M1/struct_groups.csv, struct_groups.md (tables only;
# the summary lines are appended by hand) and /tmp/reviewM/struct_check.png
import pickle, csv
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
OUTD = '/lab/reviews/M1'
D = pickle.load(open('/tmp/reviewM/struct/regions.pkl', 'rb'))
ORD = {'FALSE': 0, 'TARGET': 1, 'PRIOR': 2}
D.sort(key=lambda d: (ORD[d['row']['cls']], d['row']['woman'], d['row']['image'], d['row']['cy']))
R = [d['row'] for d in D]
COLS = ['woman', 'image', 'cls', 'cy', 'cx', 'final', 'single', 'k', 's', 'r', 'k_ref', 'ref_eq_op', 'k_obj', 'kobj_frac', 'feret_max',
        'n_feret15', 'n_open', 'eqd_med', 'w_mm', 'l_mm', 'wl', 'p_line', 'wl_drop1', 'p_line_drop1', 'p_line_drop1_fair',
        'frac_node', 'frac_line', 'frac_end', 'frac_isolated', 'n_arm_bad', 'frac_paint', 'has_paint']
with open(f'{OUTD}/struct_groups.csv', 'w', newline='') as f:
    wr = csv.writer(f); wr.writerow(COLS)
    for r in R: wr.writerow([(f'{r[c]:.4g}' if isinstance(r[c], float) else r[c]) for c in COLS])

def fmt(v, c):
    if isinstance(v, (bool, np.bool_)): return 'y' if v else 'n'
    if c in ('cy', 'cx'): return f'{v:.0f}'
    if c.startswith('p_line'): return '' if np.isnan(v) else f'{v:.4f}'
    if isinstance(v, float): return '' if np.isnan(v) else f'{v:.2f}'
    return str(v)

L = ['# Reviewer M, round 1 -- geometry of the answered groups (measurements only)', '',
     'Scripts: reviews/M1/struct_measure.py (measures), reviews/M1/struct_table.py (tables, figure). Input: /tmp/reviewM/out/base.json',
     '(delivered operator), grain cache /tmp/reviewM/cache, images data/<w>/<image>.npy. Definitions as in the referee\'s request; details:',
     '- members: the operator\'s own member list of the group (groups.regions, recomputed from the cached grain table); `k_ref` = number of',
     '  particles given by the referee\'s definition (alive, S >= s, dskin >= 6, within r mm of the centroid), `ref_eq_op` = same set.',
     '- class: recent image, centroid within 2 mm of region_mask -> TARGET, else FALSE; prior image -> PRIOR.',
     '- (1) window = disc of radius 5 mm around the member (pixel grid of the member); "open" = component reaches the disc edge (or image edge);',
     '  Feret = max distance between corners of the component\'s pixels (convex hull); eqd = equivalent diameter.',
     '- (2) p_line: 20000 draws of k uniform points in a disc; p_line_drop1: farthest-from-line member removed, compared with k-1 uniform',
     '  points (as requested); p_line_drop1_fair: same statistic compared with k uniform points minus their own farthest point.',
     '- (3) circular local max: a(t) > a(t-1) and a(t) >= a(t+1), a >= 0.35; "line" = exactly 2 arms >= 135 deg apart.',
     '- frac_paint: fraction of members within 4 px of mc_mask; has_paint: image has any paint.', '', '## Table', '']
TC = [c for c in COLS if c not in ('n_arm_bad',)]
L.append('| ' + ' | '.join(TC) + ' |'); L.append('|' + '---|'*len(TC))
for r in R: L.append('| ' + ' | '.join(fmt(r[c], c) for c in TC) + ' |')
L += ['', '## Per class: median [Q1, Q3]', '']
Q = ['kobj_frac', 'k_obj', 'feret_max', 'p_line', 'frac_node', 'frac_line', 'frac_isolated', 'k']
L.append('| class | n | ' + ' | '.join(Q) + ' |'); L.append('|' + '---|'*(len(Q)+2))
for cl in ORD:
    rr = [r for r in R if r['cls'] == cl]
    cells = []
    for q in Q:
        v = np.array([r[q] for r in rr], float); a, m, b = np.percentile(v, [25, 50, 75])
        cells.append(f'{m:.3g} [{a:.3g}, {b:.3g}]')
    L.append(f'| {cl} | {len(rr)} | ' + ' | '.join(cells) + ' |')
L += ['', '## Per class: counts', '', '| class | n | (a) k_obj <= 2 | (b) p_line <= 0.01 | (c) frac node >= 0.5 | (d) none of a-c |', '|---|---|---|---|---|---|']
for cl in ORD:
    rr = [r for r in R if r['cls'] == cl]
    A = [r['k_obj'] <= 2 for r in rr]; B = [r['p_line'] <= 0.01 for r in rr]; Cc = [r['frac_node'] >= 0.5 for r in rr]
    Dd = [not (x or y or z) for x, y, z in zip(A, B, Cc)]
    L.append(f'| {cl} | {len(rr)} | {sum(A)} | {sum(B)} | {sum(Cc)} | {sum(Dd)} |')
open('/tmp/reviewM/struct/tables.md', 'w').write('\n'.join(L) + '\n')

# figure
SEL = [('FALSE', 'w17', 'MLO_recent'), ('FALSE', 'w18', 'MLO_recent'), ('FALSE', 'w23', 'MLO_recent'), ('FALSE', 'w28', 'CC_recent'),
       ('TARGET', 'w07', 'MLO_recent'), ('TARGET', 'w09', 'MLO_recent')]
fig, ax = plt.subplots(2, 3, figsize=(18, 12))
for a_, (cl, w, im) in zip(ax.ravel(), SEL):
    c = [d for d in D if d['row']['cls'] == cl and d['row']['woman'] == w and d['row']['image'] == im]
    if not c: a_.set_title(f'{cl} {w} {im}: not found'); continue
    d = c[0]; r = d['row']; px = r['px']; y0, x0 = d['crop']; I = d['I1']
    cy, cx = r['cy']-y0, r['cx']-x0; h = (r['r']+3.0)/px
    ya, yb = int(max(cy-h, 0)), int(min(cy+h, I.shape[0])); xa, xb = int(max(cx-h, 0)), int(min(cx+h, I.shape[1]))
    sub = I[ya:yb, xa:xb]; lo, hi = np.percentile(sub, [1, 99.8])
    a_.imshow(sub, cmap='gray', vmin=lo, vmax=hi, extent=(xa-.5, xb-.5, yb-.5, ya-.5))
    for (oy, ox, cm), col in zip(d['comps'], plt.cm.tab20(np.linspace(0, 1, len(d['comps'])))):
        yy, xx = np.mgrid[oy:oy+cm.shape[0], ox:ox+cm.shape[1]]
        a_.contour(xx, yy, cm.astype(float), levels=[0.5], colors=[col], linewidths=1)
    for (ly, lx), m in zip(d['loc'], d['arm']):
        a_.plot(lx, ly, 'r+', ms=8); a_.text(lx+4, ly-4, str(m['n_arms']), color='yellow', fontsize=11, weight='bold')
    a_.add_patch(plt.Circle((cx, cy), r['r']/px, fill=False, color='cyan', ls='--'))
    a_.set_xlim(xa-.5, xb-.5); a_.set_ylim(yb-.5, ya-.5)
    a_.set_title(f"{cl} {w} {im}  k={r['k']} k_obj={r['k_obj']} Feret_max={r['feret_max']:.1f}mm p_line={r['p_line']:.3f}\n"
                 f"node={r['frac_node']:.2f} line={r['frac_line']:.2f} iso={r['frac_isolated']:.2f}  r={r['r']}mm (width 2r+6 mm)", fontsize=9)
fig.suptitle('sigma 1 px smoothed crops; + members, contours = half-height components (1), yellow = n_arms (3), cyan = disc r', fontsize=11)
fig.tight_layout(); fig.savefig('/tmp/reviewM/struct_check.png', dpi=90)
print('\n'.join(L[-12:]))
