"""r2_amount_report.py: tables, distributions, summary (reviews/S_results/r2_amount.md, r2_amount_S1..S4.csv) and the 8
figures (reviews/S_fig/r2/amount/) from /tmp/r2_amount/*.pkl written by r2_amount_run.py."""
import sys, os, glob, pickle
sys.dont_write_bytecode = True
os.environ.setdefault('MPLCONFIGDIR', '/tmp/mpl_r2_amount')
import numpy as np
import pandas as pd
sys.path.append('/lab/reviews/S_scripts')
sys.path.append('/lab/operators/final')
from r2_amount_run import parse_logs, reg_accepted, E, KS

LAB = '/lab'
RES = LAB+'/reviews/S_results'
FIG = LAB+'/reviews/S_fig/r2/amount'
QS = (5, 10, 25, 50, 75, 90, 95)

P = {f: pickle.load(open(f, 'rb')) for f in sorted(glob.glob('/tmp/r2_amount/w*_*.pkl'))}
REG = reg_accepted()


def cat(key):
    return pd.DataFrame([r for o in P.values() for r in o[key]])


S1 = cat('S1'); S2 = cat('S2'); S3f = cat('S3f'); S3r = cat('S3r'); S4 = cat('S4'); CH = cat('check')
for D in (S3f, S3r, S4, S1, S2):
    D['reg_accepted'] = [REG[(w, v)][0] for w, v in zip(D.woman, D.view)]
    D['reg_m'] = [REG[(w, v)][1] for w, v in zip(D.woman, D.view)]
    D['reg_chance_max'] = [REG[(w, v)][2] for w, v in zip(D.woman, D.view)]
ORDER = {'false': 0, 'missed': 1, 'found': 2}


def flags(r, p=''):
    f = []
    if r[p+'ncc_unreliable']: f.append('NCC<0.3' if np.isfinite(r[p+'ncc']) else 'NCC undefined')
    if r[p+'border']: f.append('border')
    if r[p+'edge']: f.append('edge(%.0f%%)' % (100*r[p+'search_frac_breast']))
    if r.get(p+'src_border', 0): f.append('src disc on border')
    return ','.join(f)


def fmt(x, d=2):
    if isinstance(x, str): return x
    if x is None or (isinstance(x, float) and not np.isfinite(x)): return ''
    return f'{x:.{d}f}'


def mdtable(df, cols, heads=None, dec=None):
    heads = heads or cols; dec = dec or {}
    out = ['| '+' | '.join(heads)+' |', '|'+'---|'*len(cols)]
    for _, r in df.iterrows():
        out.append('| '+' | '.join(fmt(r[c], dec.get(c, 2)) if not isinstance(r[c], (int, np.integer)) else str(r[c]) for c in cols)+' |')
    return '\n'.join(out)


def quant(v):
    v = np.asarray(v, float); v = v[np.isfinite(v)]
    return [len(v)]+(list(np.percentile(v, QS)) if len(v) else [np.nan]*len(QS))


# ------------------------------------------------------------------ CSVs
S1 = S1.sort_values(['r', 'kind', 'f_L_max4'], key=lambda s: s.map(ORDER) if s.name == 'kind' else s)
S1.to_csv(RES+'/r2_amount_S1.csv', index=False)
S2.to_csv(RES+'/r2_amount_S2.csv', index=False)
S3 = pd.concat([S3f.assign(direction='forward (recent place, searched on prior)'),
                S3r.assign(direction='reversed (prior place, searched on recent)')])
S3.to_csv(RES+'/r2_amount_S3.csv', index=False)
S4.to_csv(RES+'/r2_amount_S4.csv', index=False)
CH.to_csv('/tmp/r2_amount_check_i.csv', index=False)

# ------------------------------------------------------------------ markdown
L = []
w = L.append
_, skipped = parse_logs()
n_s2_places = len(S2[S2.r == 3.0])
w('# r2_amount: contour-free amount of calcium, recent vs prior (round 2 organiser outputs)\n')
w('Scripts: reviews/S_scripts/r2_amount_run.py (measurement), r2_amount_report.py (this file, CSVs, figures). '
  'Full rows: r2_amount_S1.csv .. r2_amount_S4.csv. Figures: reviews/S_fig/r2/amount/.\n')
w('## Definitions actually used\n')
w('1. **J**: the operator\'s own noise-equalising anamorphosis `detect.anamorphosis` at octave 0, computed exactly as '
  '`detect.grains` builds it (image field `detect.field`, breast mask `detect.breast_mask(a, px)`, crop fitted to the 16-px grid, '
  'erode=30). J = Phi(G_1*a): the image smoothed by a Gaussian of sigma 1 px, then mapped so that 1 unit = one robust s.d. '
  '(1.4826 MAD) of the DoG(1,2) band at that grey level. No resampling.')
w('2. **T** = J - opening(J, flat disc of diameter 3.0 mm), disc = {dy^2+dx^2 <= (1.5 mm/px)^2} in each image\'s own pixels '
  '(radius 21.4 px at 0.07 mm, 23.0 px at 0.065238 mm); exact disc (union of row segments; checked identical to '
  'scipy grey_opening). Computed on the whole breast crop; T is set to 0 outside the breast mask, so all sums are over breast pixels.')
w('3. **A_k(c, r)** = px^2 * sum over pixels of D(c, r) of max(T-k, 0), in (noise s.d.) x mm^2; D = pixels whose centre is '
  'within r of the pixel nearest c. k = 4 and k = 8 as specified, plus a **supplementary k = 20** (deviation, see check (i)). '
  '**A_seed**: k = 4, restricted to the 8-connected components of {T > 4} within D that contain an answered operator point '
  '(score >= mc_threshold = ln 7) of that image (point rounded to the nearest pixel).')
w('4. **Pairing**: p0 = nipple-frame mapping of r2_figs.py (`from_frame(dst, to_frame(src, c))`, i.e. temporal.nipple frame, '
  'no rotation). (a) p* = argmax over integer-pixel shifts within 15 mm of p0 (candidate centre inside the dst breast mask) of '
  'the masked NCC between max(T-4,0) of the src in the disc of radius r+1 mm around c and the dst one (disc-masked mean and '
  'variance at each shift). The template is sampled on the dst pixel grid (bilinear; identical copy when the pixel sizes are '
  'equal; mirrored if chest sides differed: never the case here). NCC < 0.3 (or undefined, e.g. an empty template) is flagged '
  '"NCC<0.3" and the number kept. A_prior_local = A(p*, r). (b) A_prior_max = max of the disc-sum (radius r) of max(T-k,0) over '
  'all integer centres within 15 mm of p0 (FFT disc-sum filter, same k).')
w(f'5. **ln ratios** L_local = ln((A_src+e)/(A_dst_local+e)), L_max = ln((A_src+e)/(A_dst_max+e)); e = amount of one 0.2 mm '
  f'diameter speck (area pi 0.1^2 = 0.0314 mm^2) at T = 10: e_4 = {E[4.0]:.3f}, e_8 = {E[8.0]:.4f}; for k = 20 (where T = 10 '
  f'gives nothing) the same speck at T = 26: e_20 = {E[20.0]:.3f} (noise s.d. x mm^2).')
w('6. **Reversed**: the same with the exams exchanged. For S1 and S2 the reversed place is the forward p* (per radius) on the '
  'prior, searched on the recent; S3-reversed and S4 take their places on the prior image directly. Positive L in the reversed '
  'direction means "less calcium now than before".')
w('7. **Flags**: `NCC<0.3`; `border` = the breast is cut by the edge of the image field (detect.field) somewhere within 15 mm + r '
  'of p0 (chest-wall edge, top/bottom of the field), i.e. part of the search zone may be missing; `edge(x%)` = fewer than 90 % of '
  'the candidate centres within 15 mm of p0 lie in the breast (search zone partly in air); `src disc on border` = the source disc '
  'itself touches the cut edge.')
w('8. **Registration accepted** (S3 split): read from work/r2/k9_pairs_b2.pkl as m > max(chance), the criterion '
  'k9_measure.py prints ("registered beyond every other woman"). The pickle holds no NFA; the operator\'s own acceptance '
  '(temporal.EPS_GROUP, NFA <= 1 of temporal.register_exams) is printed only in k9_log_X1d.txt for the 23 image pairs that '
  'reached the rule (column reg_nfa in S2). '
  f'{sum(v[0] for v in REG.values())} of {len(REG)} view pairs are accepted by the k9_pairs criterion.')
w('9. **Places**: S1 centre = centroid of the answered operator points inside the answer region (false, found) or (zoom_cy, '
  'zoom_cx) of index.csv (missed). S2 = positions printed in k9_log_X1d.txt (group lines and NEW BODY lines) and k9_frame_X1d.txt, '
  'r as S1. S3 = answered points with score >= 15 outside region_mask, greedy 6 mm thinning (highest score first), r = 1.5 mm; '
  'the reversed set (prior points, score >= 15) is thinned the same way (deviation: thinning also applied to the prior set). '
  'S4 = answer regions of the prior images (region score >= region_threshold), centre = centroid of their answered points, r = 3 mm, '
  'reversed direction only.\n')

# check (i)
w('## Checks\n')
w('**(i) calcium-free windows.** 10 random places per view pair (5 recent, 5 prior), at least 5 mm inside the breast and at least '
  f'6 mm from any operator candidate of any score; r = 3 mm (disc area 28.3 mm^2); n = {len(CH)}.')
w(mdtable(pd.DataFrame([dict(k=c, **dict(zip(['n']+[f'q{q}' for q in QS], quant(CH[c])))) for c in ('A4', 'A8', 'A20', 'Aseed')]),
          ['k', 'n']+[f'q{q}' for q in QS]))
w('\nA_4 and A_8 are **not** ~0 on calcium-free tissue. In J units, T in calcium-free breast tissue has median ~6 and '
  '99th percentile ~21 (pooled over 12 CC images: q50 5.8, q90 12.5, q99 20.8, q99.9 30.5), while answered calcifications peak at '
  'T ~ 25-55 (image medians; 5th percentiles 14-38). The 3 mm top-hat passes all tissue texture narrower than 3 mm, which is many '
  'DoG(1,2)-band s.d. high; so k = 4 and k = 8 integrate background texture. This is why k = 20 was added; it is not ~0 '
  'everywhere either (see the quantiles). All results are given for k = 4 (as specified) and k = 20; k = 8 is in the CSVs.\n')

# ------------------------------------------------------------------ S1
def s1_table(r):
    A = S1[S1.r == r].copy()
    A['flags'] = [flags(x, 'f_') for _, x in A.iterrows()]
    A['rflags'] = [flags(x, 'r_') for _, x in A.iterrows()]
    return A


A3 = s1_table(3.0); A15 = S1[S1.r == 1.5].set_index('name'); A5 = S1[S1.r == 5.0].set_index('name')
A3 = A3.set_index('name', drop=False)
for nm, B in (('15', A15), ('5', A5)):
    for c in ('f_src_A4', 'f_L_local4', 'f_L_max4', 'f_L_local20', 'f_L_max20'): A3[c+'_r'+nm] = B.loc[A3.index, c].values
A3 = A3.sort_values(['kind', 'f_L_max4'], key=lambda s: s.map(ORDER) if s.name == 'kind' else s)
w('## S1: the 53 recent cases (r = 3 mm; r = 1.5 and 5 mm columns at the right)\n')
w('A in noise s.d. x mm^2. src = recent at c; dst = prior. "rev" = reversed (place = p* on the prior, searched on the recent). '
  'op = the answer-region score (false, found); for missed targets the best region score of any region near the target is in the CSV.\n')
cols = ['kind', 'woman', 'view', 'cy', 'cx', 'op_score', 'f_src_A4', 'f_src_A8', 'f_src_A20', 'f_src_Aseed', 'f_dst_A4',
        'f_dst_Amax4', 'f_ncc', 'f_shift_mm', 'f_L_local4', 'f_L_max4', 'f_L_local20', 'f_L_max20', 'r_L_local4', 'r_L_max4',
        'r_L_max20', 'flags', 'f_src_A4_r15', 'f_L_local4_r15', 'f_L_max4_r15', 'f_src_A4_r5', 'f_L_local4_r5', 'f_L_max4_r5']
heads = ['kind', 'w', 'view', 'cy', 'cx', 'op', 'A4 rec', 'A8 rec', 'A20 rec', 'Aseed rec', 'A4 prior p*', 'A4 prior max', 'NCC',
         'shift mm', 'Lloc4', 'Lmax4', 'Lloc20', 'Lmax20', 'rev Lloc4', 'rev Lmax4', 'rev Lmax20', 'flags', 'A4 r1.5',
         'Lloc4 r1.5', 'Lmax4 r1.5', 'A4 r5', 'Lloc4 r5', 'Lmax4 r5']
w(mdtable(A3, cols, heads, dec={'cy': 0, 'cx': 0, 'f_src_A4': 1, 'f_src_A8': 1, 'f_src_A20': 1, 'f_src_Aseed': 1, 'f_dst_A4': 1,
                                'f_dst_Amax4': 1, 'f_shift_mm': 1, 'f_src_A4_r15': 1, 'f_src_A4_r5': 1}))
w('')

# ------------------------------------------------------------------ S2
B = S2[S2.r == 3.0].copy(); B['flags'] = [flags(x, 'f_') for _, x in B.iterrows()]
B15 = S2[S2.r == 1.5].reset_index(drop=True); B5 = S2[S2.r == 5.0].reset_index(drop=True); B = B.reset_index(drop=True)
B['Lmax4_r15'] = B15['f_L_max4']; B['Lmax4_r5'] = B5['f_L_max4']
B = B.sort_values(['verdict', 'f_L_max4']); B['reg_nfa'] = B['reg_nfa'].map(lambda x: f'{x:.1e}')
w(f'## S2: the groups examined by the lab\'s time rule ({n_s2_places} places; r = 3 mm unless stated)\n')
w(f'Parsed from k9_log_X1d.txt (group and NEW BODY lines, registered rule; verdict kept / UNCHANGED / NEW BODY) and '
  f'k9_frame_X1d.txt (frame rules; verdict old / stable). Lines skipped (headers of image pairs are used for reg_nfa; the '
  f'remaining non-place lines): {len(skipped)} = summary/count lines, no ambiguous place line was skipped:\n')
for s in skipped: w(f'    {s}')
w('')
w(mdtable(B, ['woman', 'view', 'cy', 'cx', 'lab_score', 'in_target', 'verdict', 'reg_nfa', 'f_src_A4', 'f_src_A20', 'f_dst_A4',
              'f_dst_Amax4', 'f_ncc', 'f_L_local4', 'f_L_max4', 'f_L_local20', 'f_L_max20', 'r_L_local4', 'r_L_max4', 'Lmax4_r15',
              'Lmax4_r5', 'flags'],
          ['w', 'view', 'cy', 'cx', 'lab score', 'target', 'verdict', 'reg NFA', 'A4 rec', 'A20 rec', 'A4 prior p*', 'A4 prior max',
           'NCC', 'Lloc4', 'Lmax4', 'Lloc20', 'Lmax20', 'rev Lloc4', 'rev Lmax4', 'Lmax4 r1.5', 'Lmax4 r5', 'flags'],
          dec={'cy': 0, 'cx': 0, 'reg_nfa': 3, 'f_src_A4': 1, 'f_src_A20': 1, 'f_dst_A4': 1, 'f_dst_Amax4': 1}))
w('')

# ------------------------------------------------------------------ S3
w('## S3: null set of single strong calcifications (score >= 15), r = 1.5 mm\n')
w(f'Forward: {len(S3f)} places on the recent images (outside target regions, 6 mm thinning); reversed: {len(S3r)} places on the '
  f'prior images. Median split on A_src(k=4) within each direction. NCC<0.3: forward {int(S3f.ncc_unreliable.sum())}, '
  f'reversed {int(S3r.ncc_unreliable.sum())}; border: forward {int(S3f.border.sum())}, reversed {int(S3r.border.sum())}.\n')
rows = []
for dn, D in (('forward', S3f), ('reversed', S3r)):
    med = np.median(D.src_A4)
    subsets = [('all', D), (f'A_src4 < median ({med:.1f})', D[D.src_A4 < med]), (f'A_src4 >= median', D[D.src_A4 >= med]),
               ('registration accepted', D[D.reg_accepted == 1]), ('registration not accepted', D[D.reg_accepted == 0]),
               ('NCC >= 0.3 and no border flag', D[(D.ncc_unreliable == 0) & (D.border == 0)])]
    for sn, S in subsets:
        for c in ('L_local4', 'L_max4', 'L_local20', 'L_max20'):
            q = quant(S[c]); rows.append(dict(direction=dn, subset=sn, L=c, n=q[0], **{f'q{p}': v for p, v in zip(QS, q[1:])}))
Q3 = pd.DataFrame(rows)
w(mdtable(Q3, ['direction', 'subset', 'L', 'n']+[f'q{q}' for q in QS]))
w('')

# ------------------------------------------------------------------ S4
C = S4.copy(); C['flags'] = [flags(x) for _, x in C.iterrows()]; C = C.sort_values('L_max4')
w(f'## S4: answer regions of the prior images, reversed (prior place searched on the recent), r = 3 mm ({len(C)} places)\n')
w('src = prior, dst = recent. Positive L = less calcium in the recent exam than in the prior.\n')
w(mdtable(C, ['woman', 'view', 'region', 'cy', 'cx', 'region_score', 'n_answered', 'src_A4', 'src_A20', 'src_Aseed', 'dst_A4',
              'dst_Amax4', 'ncc', 'shift_mm', 'L_local4', 'L_max4', 'L_local20', 'L_max20', 'flags'],
          ['w', 'view', 'region', 'cy', 'cx', 'score', 'n ans', 'A4 prior', 'A20 prior', 'Aseed prior', 'A4 rec p*', 'A4 rec max',
           'NCC', 'shift mm', 'Lloc4', 'Lmax4', 'Lloc20', 'Lmax20', 'flags'],
          dec={'cy': 0, 'cx': 0, 'src_A4': 1, 'src_A20': 1, 'src_Aseed': 1, 'dst_A4': 1, 'dst_Amax4': 1, 'shift_mm': 1}))
w('')

# ------------------------------------------------------------------ null comparison
NULL3 = {c: np.r_[C[c].values, A3['r_'+c].values] for c in ('L_local4', 'L_max4', 'L_local20', 'L_max20')}
NULL3_S4 = {c: C[c].values for c in NULL3}
NULL15 = {c: S3r[c].values for c in NULL3}
w('## Summary: named cases against the reversed nulls\n')
w(f'Group-scale null at r = 3 mm = S4 reversed ({len(C)}) + S1 reversed ({len(A3)}) = {len(NULL3["L_max4"])} values. '
  f'Single-calcification null at r = 1.5 mm = S3 reversed ({len(S3r)}).\n')
rows = []
for c in NULL3:
    for nm, V in (('group null r=3 (S4rev+S1rev)', NULL3[c]), ('S4 reversed only r=3', NULL3_S4[c]), ('S3 reversed r=1.5', NULL15[c])):
        q = quant(V); rows.append(dict(null=nm, L=c, n=q[0], **{f'q{p}': v for p, v in zip(QS, q[1:])}))
w(mdtable(pd.DataFrame(rows), ['null', 'L', 'n']+[f'q{q}' for q in QS]))
w('')
named = A3[(A3.kind != 'found') | (A3.woman.isin(['w18', 'w31'])) | ((A3.woman == 'w09') & (A3.view == 'MLO')) |
           ((A3.woman == 'w03') & (A3.view == 'CC'))].copy()


def nexc(v, V):
    V = V[np.isfinite(V)]
    return f'{int((V >= v).sum())}/{len(V)}'


for c in NULL3:
    named['exc_'+c] = [nexc(v, NULL3[c]) for v in named['f_'+c]]
named['exc15_L_max4'] = [nexc(v, NULL15['L_max4']) for v in named['f_L_max4_r15']]
named['exc15_L_local4'] = [nexc(v, NULL15['L_local4']) for v in named['f_L_local4_r15']]
w('Number of null places whose L is **at least** the case\'s forward value (r = 3 mm against the group null; r = 1.5 mm against S3 reversed).\n')
w(mdtable(named, ['kind', 'woman', 'view', 'cy', 'cx', 'op_score', 'f_src_A4', 'f_L_local4', 'exc_L_local4', 'f_L_max4', 'exc_L_max4',
                  'f_L_local20', 'exc_L_local20', 'f_L_max20', 'exc_L_max20', 'f_L_local4_r15', 'exc15_L_local4', 'f_L_max4_r15',
                  'exc15_L_max4', 'flags'],
          ['kind', 'w', 'view', 'cy', 'cx', 'op', 'A4 rec', 'Lloc4', '#null>=', 'Lmax4', '#null>=', 'Lloc20', '#null>=', 'Lmax20',
           '#null>=', 'Lloc4 r1.5', '#S3rev>=', 'Lmax4 r1.5', '#S3rev>=', 'flags'],
          dec={'cy': 0, 'cx': 0, 'f_src_A4': 1}))
w('')
open('/tmp/r2_amount_body.md', 'w').write('\n'.join(L)+'\n')   # assembled with the summary into reviews/S_results/r2_amount.md
pickle.dump(dict(A3=A3, named=named, NULL3=NULL3, NULL15=NULL15, S3f=S3f, S3r=S3r, C=C, CH=CH, B=B, Q3=Q3), open('/tmp/r2_amount_tables.pkl', 'wb'))

# ------------------------------------------------------------------ figures
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
os.makedirs(FIG, exist_ok=True)
figs = {k: v for o in P.values() for k, v in o['figs'].items()}
want = [('S1', 'missed_w09_CC_1', 'w09_CC_missed'), ('S1', 'found_w09_MLO_1', 'w09_MLO_found'),
        ('S1', 'missed_w08_CC_1', 'w08_CC_missed'), ('S1', 'missed_w01_MLO_1', 'w01_MLO_missed'),
        ('S1', 'false_w34_CC_1', 'w34_CC_false'), ('S1', 'false_w12_CC_1', 'w12_CC_false1'),
        ('S1', 'false_w23_MLO_1', 'w23_MLO_false')]
top = C.sort_values('L_max4').iloc[-1]
want.append(('S4', top['name'], 'S4_maxrev_'+top['name'][3:]))
for kind, key, out in want:
    g = figs[(kind, key)]; r = g['row']; p = 'f_' if kind == 'S1' else ''
    lab_src, lab_dst = ('recent', 'prior') if kind == 'S1' else ('prior', 'recent')
    fig, ax = plt.subplots(1, 2, figsize=(10, 5.6))
    vmax = max(np.percentile(g['src'], 99.7), np.percentile(g['dst'], 99.7), 1.0)
    for a, nm, lb in ((ax[0], 'src', lab_src), (ax[1], 'dst', lab_dst)):
        im = g[nm]; px = g[nm+'_px']; h = (im.shape[0]-1)/2
        ext = [-(h+0.5)*px, (h+0.5)*px, (h+0.5)*px, -(h+0.5)*px]
        a.imshow(im, cmap='gray', vmin=0, vmax=vmax, extent=ext, interpolation='nearest')
        a.add_patch(Circle((0, 0), 3.0, fill=False, color='yellow', lw=1.2))
        if nm == 'dst':
            dy0 = (r[p+'p0y']-r[p+'psy'])*px; dx0 = (r[p+'p0x']-r[p+'psx'])*px
            a.plot([dx0], [dy0], '+', color='cyan', ms=12, mew=1.5)
            dy1 = (r[p+'amax_y']-r[p+'psy'])*px; dx1 = (r[p+'amax_x']-r[p+'psx'])*px
            a.add_patch(Circle((dx1, dy1), 3.0, fill=False, color='orange', lw=1.0, ls='--'))
            a.set_title(f'{lab_dst} at p*=({r[p+"psy"]:.0f},{r[p+"psx"]:.0f})  [cyan + = p0 ({r[p+"p0y"]:.0f},{r[p+"p0x"]:.0f}); '
                        f'orange = A_max disc]', fontsize=8)
        else:
            a.set_title(f'{lab_src} at c=({r["cy"]:.0f},{r["cx"]:.0f})', fontsize=8)
        a.set_xlim(-6, 6); a.set_ylim(6, -6); a.set_xlabel('mm'); a.set_ylabel('mm')
    fig.suptitle(f'{out}: max(T-4,0), 12 mm windows, disc r=3 mm, grey 0..{vmax:.0f}\n'
                 f'A4 {lab_src}={r[p+"src_A4"]:.1f}  A4 {lab_dst}(p*)={r[p+"dst_A4"]:.1f}  A4 {lab_dst} max={r[p+"dst_Amax4"]:.1f}  '
                 f'NCC={r[p+"ncc"]:.2f} shift={r[p+"shift_mm"]:.1f} mm\n'
                 f'L_local4={r[p+"L_local4"]:.2f}  L_max4={r[p+"L_max4"]:.2f}  |  A20 {r[p+"src_A20"]:.1f} vs {r[p+"dst_A20"]:.1f} '
                 f'(max {r[p+"dst_Amax20"]:.1f}): L_local20={r[p+"L_local20"]:.2f} L_max20={r[p+"L_max20"]:.2f}', fontsize=9)
    fig.tight_layout(); fig.savefig(f'{FIG}/{out}.png', dpi=110); plt.close(fig)
print('written', len(want), 'figures')
