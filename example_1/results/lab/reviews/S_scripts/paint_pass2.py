"""Pass 2: aggregate the per-image pickles of paint_pass1.py into the tables T1..T7 (md + CSVs in /tmp/revS/stats)."""
import os, sys, pickle, glob, csv
sys.dont_write_bytecode = True
import numpy as np

C = '/tmp/revS/stats/cache'; O = '/tmp/revS/stats'
IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']
R = {}
for f in sorted(glob.glob(os.path.join(C, '*.pkl'))):
    r = pickle.load(open(f, 'rb')); R[(r['w'], r['im'])] = r
women = sorted({w for w, _ in R})
assert len(R) == 152, len(R)
withreg = {w: any(len(R[(w, im)]['regions']) for im in IM if im.endswith('recent')) for w in women}
WR = [w for w in women if withreg[w]]; NR = [w for w in women if not withreg[w]]

# flat stroke table
S = []
for (w, im), r in R.items():
    for s in r['strokes']:
        S.append(dict(w=w, im=im, view=im.split('_')[0], exam=im.split('_')[1], withreg=withreg[w], px=r['px'], **s,
                      inside=s['reg_major'] > 0))
def col(rows, k): return np.array([x[k] for x in rows], float)

def wcsv(name, rows, keys=None):
    keys = keys or list(rows[0].keys())
    with open(os.path.join(O, name), 'w', newline='') as fh:
        wr = csv.DictWriter(fh, keys, extrasaction='ignore'); wr.writeheader()
        for x in rows: wr.writerow({k: (round(v, 4) if isinstance(v, float) else v) for k, v in x.items() if k in keys})
wcsv('strokes.csv', sorted(S, key=lambda x: (x['w'], x['im'], x['k'])),
     ['w', 'im', 'withreg', 'px', 'k', 'area', 'd', 'cy', 'cx', 'inside', 'reg_major', 'frac_in_reg', 'reg_at_centroid',
      'dist_edge_mm', 'in_breast', 'nn_big_edge_px', 'answered', 'contrast', 'contrast_raw', 'noise', 'ring_n'])

md = ['# Paint statistics (reviewer S)', '',
      'Scripts: `reviews/S_scripts/paint_pass1.py` (per image) and `paint_pass2.py` (tables). Strokes = 8-connected components '
      'of `mc_mask`; target regions = 8-connected components of `region_mask` (4- and 8-connectivity give the same count). '
      'A stroke is "inside" a target region when any of its pixels lies in it (assigned to the region holding most of its pixels). '
      'd = 2*sqrt(area*px^2/pi). Breast = lab `detect.breast_mask` on the lab `detect.field` crop; distance to breast edge = '
      'Euclidean distance transform of that mask with edge padding (the lab convention: borders of the image field, e.g. '
      'the chest wall, are not breast edge). Nipple = lab `temporal.nipple` on the lab geo grid (rebuilt exactly as in '
      '`detect.grains`, octave 0), converted to pixels as in `temporal.points`.', '']

def fmt(v, nd=2):
    if isinstance(v, (int, np.integer)): return str(v)
    if v is None or (isinstance(v, float) and not np.isfinite(v)): return '-'
    return f'{v:.{nd}f}'
def table(header, rows):
    out = ['| ' + ' | '.join(header) + ' |', '|' + '---|'*len(header)]
    for r in rows: out.append('| ' + ' | '.join(fmt(x) if not isinstance(x, str) else x for x in r) + ' |')
    return out

# ---------------- verification
n_img_paint = sum(1 for r in R.values() if len(r['strokes']))
rin = [s for s in S if s['exam'] == 'recent' and s['inside']]; rout = [s for s in S if s['exam'] == 'recent' and not s['inside']]
pri = [s for s in S if s['exam'] == 'prior']
nreg = sum(len(r['regions']) for r in R.values())
md += ['## Verification', '',
       f'Strokes: {len(S)} on {n_img_paint} of {len(R)} images; recent inside regions {len(rin)}, recent outside {len(rout)}, '
       f'prior {len(pri)}. Target regions: {nreg} in {len(WR)} women. Expected 1330 / 122 / 387 / 420 / 523: '
       + ('all match.' if (len(S), n_img_paint, len(rin), len(rout), len(pri)) == (1330, 122, 387, 420, 523) else '**MISMATCH**.'),
       f'Rows of the target `mc` arrays: {sum(r["n_target_mc_rows"] for r in R.values())} (vs {len(S)} 8-connected strokes).', '']
alt_c = sum(1 for s in S if s['exam'] == 'recent' and s['reg_at_centroid'] > 0)
alt_h = sum(1 for s in S if s['exam'] == 'recent' and s['frac_in_reg'] >= 0.5)
md += [f'(Alternative inside rules on recent images: centroid in region {alt_c}, >= 50 % of pixels in region {alt_h}.)', '']

# ---------------- T1
md += ['## T1. Acquisition', '', 'Per woman, pixel size (mm) and rows x cols of each image, read from the `.json` and checked '
       'against the `.npy` shape; flag = prior and recent of the same view differ in pixel size or shape.', '']
rows = []; t1 = []
for w in women:
    row = [w, 'yes' if withreg[w] else 'no']; flag = []
    for im in IM:
        r = R[(w, im)]; sh = r['shape']
        assert (r['meta']['rows'], r['meta']['cols']) == tuple(sh)
        row.append(f"{r['px']:g} {sh[0]}x{sh[1]}")
    for v in ['CC', 'MLO']:
        a, b = R[(w, v+'_recent')], R[(w, v+'_prior')]
        if a['px'] != b['px']: flag.append(f'{v} px')
        if tuple(a['shape']) != tuple(b['shape']): flag.append(f'{v} shape')
    row.append(', '.join(flag) or '')
    rows.append(row)
    t1.append(dict(w=w, withreg=withreg[w], **{im+'_px': R[(w, im)]['px'] for im in IM},
                   **{im+'_shape': 'x'.join(map(str, R[(w, im)]['shape'])) for im in IM}, flag=';'.join(flag)))
md += table(['woman', 'regions', *IM, 'flag'], rows) + ['']
wcsv('T1_acquisition.csv', t1)
md += ['Counts of (prior px, recent px) per woman (both views of an exam share one pixel size in every woman: '
       + str(all(R[(w, 'CC_prior')]['px'] == R[(w, 'MLO_prior')]['px'] and R[(w, 'CC_recent')]['px'] == R[(w, 'MLO_recent')]['px'] for w in women)) + '):', '']
combos = sorted({(R[(w, 'CC_prior')]['px'], R[(w, 'CC_recent')]['px']) for w in women})
rows = []
for c in combos:
    rows.append([f'({c[0]:g}, {c[1]:g})', sum(1 for w in WR if (R[(w, 'CC_prior')]['px'], R[(w, 'CC_recent')]['px']) == c),
                 sum(1 for w in NR if (R[(w, 'CC_prior')]['px'], R[(w, 'CC_recent')]['px']) == c)])
md += table(['(prior px, recent px)', 'women with regions', 'women without'], rows) + ['']
shp = {}
for w in women:
    k = (withreg[w], 'x'.join(map(str, R[(w, 'CC_prior')]['shape'])), 'x'.join(map(str, R[(w, 'CC_recent')]['shape'])))
    shp[k] = shp.get(k, 0)+1
md += ['Shape combinations (CC prior, CC recent) by group: ' + '; '.join(f"{'with' if k[0] else 'without'} {k[1]} -> {k[2]}: {v}" for k, v in sorted(shp.items())), '']

# ---------------- T2
def dist_row(name, rows):
    d = col(rows, 'd'); n = len(d)
    if n == 0: return [name, 0] + ['-']*9
    p = np.percentile(d, [10, 25, 50, 75, 90])
    return [name, n, *p, np.mean(d < 0.2), np.mean((d >= 0.2) & (d < 0.5)), np.mean((d >= 0.5) & (d < 1)), np.mean(d >= 1)]
cats = [('(i) recent, inside regions', rin),
        ('(ii) recent, outside regions, women with regions', [s for s in rout if s['withreg']]),
        ('(iii) recent, women without regions', [s for s in S if s['exam'] == 'recent' and not s['withreg']]),
        ('(iv) prior, women with regions', [s for s in pri if s['withreg']]),
        ('(v) prior, women without regions', [s for s in pri if not s['withreg']])]
md += ['## T2. Stroke sizes', '', 'Equivalent diameter d (mm) of each stroke; percentiles (np.percentile, linear) and fractions by class.', '']
md += table(['class', 'n', 'p10', 'p25', 'p50', 'p75', 'p90', '<0.2', '0.2-0.5', '0.5-1', '>=1'], [dist_row(*c) for c in cats]) + ['']
for px in sorted({s['px'] for s in S}):
    pass
md += ['Same, split by pixel size (all strokes): ' + '; '.join(
    f"px {px:g}: n={len(rr)}, median d={np.median(col(rr, 'd')):.2f}, frac<0.2={np.mean(col(rr, 'd') < 0.2):.2f}"
    for px in sorted({s['px'] for s in S}) for rr in [[s for s in S if s['px'] == px]]), '']
md += ['Strokes per woman per image (all sizes; in brackets those with d >= 0.2 mm). Women without regions first.', '']
cnt = {}
for s in S: cnt.setdefault((s['w'], s['im']), [0, 0]); cnt[(s['w'], s['im'])][0] += 1; cnt[(s['w'], s['im'])][1] += s['d'] >= 0.2
rows = []; t2 = []
for w in NR + WR:
    c = [cnt.get((w, im), [0, 0]) for im in IM]
    rows.append([w, 'yes' if withreg[w] else 'no'] + [f'{a} ({b})' for a, b in c] +
                [f'{c[0][0]+c[1][0]} / {c[2][0]+c[3][0]}'])
    t2.append(dict(w=w, withreg=withreg[w], **{im: cnt.get((w, im), [0, 0])[0] for im in IM},
                   **{im+'_d>=0.2': cnt.get((w, im), [0, 0])[1] for im in IM}))
md += table(['woman', 'regions', *IM, 'recent / prior total'], rows) + ['']
wcsv('T2_strokes_per_image.csv', t2)
for grp, ws in [('without regions', NR), ('with regions', WR)]:
    rec = np.array([cnt.get((w, 'CC_recent'), [0, 0])[0]+cnt.get((w, 'MLO_recent'), [0, 0])[0] for w in ws])
    pr = np.array([cnt.get((w, 'CC_prior'), [0, 0])[0]+cnt.get((w, 'MLO_prior'), [0, 0])[0] for w in ws])
    rec2 = np.array([cnt.get((w, 'CC_recent'), [0, 0])[1]+cnt.get((w, 'MLO_recent'), [0, 0])[1] for w in ws])
    pr2 = np.array([cnt.get((w, 'CC_prior'), [0, 0])[1]+cnt.get((w, 'MLO_prior'), [0, 0])[1] for w in ws])
    md.append(f'- Women {grp} (n={len(ws)}): strokes recent {rec.sum()} vs prior {pr.sum()} (d >= 0.2: {rec2.sum()} vs {pr2.sum()}); '
              f'women with more recent than prior strokes {int((rec > pr).sum())}, fewer {int((rec < pr).sum())}, equal {int((rec == pr).sum())}; '
              f'women with no paint on prior but paint on recent {int(((pr == 0) & (rec > 0)).sum())}, the reverse {int(((rec == 0) & (pr > 0)).sum())}.')
md.append('')

# ---------------- T3
tiny = [s for s in S if s['d'] < 0.2]; mid = [s for s in S if 0.3 <= s['d'] < 0.5]
md += ['## T3. Tiny strokes (d < 0.2 mm)', '',
       '(a) Edge-to-edge distance = minimum Euclidean distance between pixel centres of the stroke and of the nearest other stroke '
       'with d >= 0.2 mm on the same image (two distinct 8-connected strokes are always >= 2 px apart by this measure).', '']
rows = []
for name, rr in [('d < 0.2 mm', tiny), ('0.3 <= d < 0.5 mm', mid)]:
    e = col(rr, 'nn_big_edge_px')
    rows.append([name, len(rr), np.mean(e <= 3), np.mean(e <= 10), np.mean(e <= 30)])
md += table(['strokes', 'n', '<= 3 px', '<= 10 px', '<= 30 px'], rows) + ['']
tw = {}
for s in tiny: tw.setdefault(s['w'], {}); tw[s['w']][s['im']] = tw[s['w']].get(s['im'], 0)+1
rows = []
for w in sorted(tw, key=lambda w: -sum(tw[w].values())):
    rows.append([w, 'yes' if withreg[w] else 'no'] + [tw[w].get(im, 0) for im in IM] + [sum(tw[w].values()),
                f"{sum(tw[w].values())}/{sum(cnt.get((w, im), [0, 0])[0] for im in IM)}"])
tot = len(tiny); top = sorted((sum(v.values()) for v in tw.values()), reverse=True)
md += [f'(b) {tot} tiny strokes in {len(tw)} of {len(women)} women ({sum(1 for w in tw if withreg[w])} with regions, '
       f'{sum(1 for w in tw if not withreg[w])} without); the top 3 women carry {sum(top[:3])} ({sum(top[:3])/max(tot,1):.0%}), the top 5 {sum(top[:5])} ({sum(top[:5])/max(tot,1):.0%}).', '']
md += table(['woman', 'regions', *IM, 'total tiny', 'tiny / all strokes'], rows) + ['']
wcsv('T3_tiny_per_woman.csv', [dict(w=w, withreg=withreg[w], **{im: tw[w].get(im, 0) for im in IM}) for w in sorted(tw)])
ar = col(tiny, 'area').astype(int)
md += ['(c) Area (px) of tiny strokes: ' + ', '.join(f'{a} px: {int((ar == a).sum())}' for a in range(1, 8)) +
       f' (px 0.07: max area for d<0.2 is 6 px; px 0.065: 7 px).', '']
rw = [s for s in S if s['exam'] == 'recent' and s['withreg']]
t_ = [s for s in rw if s['d'] < 0.2]; b_ = [s for s in rw if s['d'] >= 0.2]
md += [f'(d) Recent images of women with regions: tiny strokes inside target regions {sum(s["inside"] for s in t_)}/{len(t_)} '
       f'({np.mean([s["inside"] for s in t_]) if t_ else np.nan:.2f}); strokes d >= 0.2 mm inside {sum(s["inside"] for s in b_)}/{len(b_)} '
       f'({np.mean([s["inside"] for s in b_]):.2f}).', '']
wcsv('T3_tiny_strokes.csv', tiny, ['w', 'im', 'withreg', 'px', 'k', 'area', 'd', 'cy', 'cx', 'inside', 'nn_big_edge_px'])

# ---------------- T4
desc_keys = ['n', 'med_d', 'max_d', 'cv_area', 'extent_mm', 'elong', 'angle_nip', 'nip_dist_mm']
T4 = []
for (w, im), r in sorted(R.items()):
    for g in r['regions']:
        T4.append(dict(w=w, view=im.split('_')[0], r=g['r'], eqd_mm=g['eqd_mm'], n_big=g['n_big'], n_tiny=g['n_tiny'],
                       med_d=g['med_d'], max_d=g['max_d'], cv_area=g['cv_area'], extent_mm=g['extent_mm'], elong=g['elong'],
                       angle_nip=g['angle_nip'], nip_dist_mm=g['nip_dist_mm'], edge_mm=g['region_dist_edge_mm'],
                       found=g['found'], cy=g['cy'], cx=g['cx']))
nf = [f"{x['w']} {x['view']}" for x in T4 if not x['found']]
md += ['## T4. Target regions', '',
       f'Per 8-connected target region ({len(T4)}). Stroke descriptors use the strokes inside with d >= 0.2 mm (median/max d, CV of area '
       '(sample SD/mean, >= 2 strokes), extent = max pairwise centroid distance, PCA elongation sqrt(l1/l2) and angle (only >= 4 strokes); '
       'angle = unsigned angle between the PCA long axis and the line group centroid -> nipple; edge = distance of the region '
       'centroid to the breast edge. Found = organiser round_1 answer region (score >= threshold), centroid inside or within 2 mm '
       'of the target, matched to its nearest target, one-to-one by highest score.', '',
       f'Found {sum(x["found"] for x in T4)}, not found {len(nf)}: {", ".join(nf)} (expected 35 / 4: w03 MLO, w09 CC, w11 MLO, w18 CC).', '']
md += table(['woman', 'view', 'eq. diam mm', 'n d>=0.2', 'n d<0.2', 'med d', 'max d', 'CV area', 'extent mm', 'elong',
             'angle deg', 'nipple mm', 'edge mm', 'found'],
            [[x['w'], x['view'], x['eqd_mm'], x['n_big'], x['n_tiny'], x['med_d'], x['max_d'], x['cv_area'], x['extent_mm'],
              x['elong'], x['angle_nip'], x['nip_dist_mm'], x['edge_mm'], 'yes' if x['found'] else 'NO'] for x in T4]) + ['']
wcsv('T4_regions.csv', T4)

# ---------------- T5
T5 = []
for (w, im), r in sorted(R.items()):
    for c in r['clusters']:
        T5.append(dict(w=w, view=im.split('_')[0], withreg=withreg[w], gy=c['gy'], gx=c['gx'], n=c['n'], med_d=c['med_d'],
                       max_d=c['max_d'], cv_area=c['cv_area'], extent_mm=c['extent_mm'], elong=c['elong'], angle_nip=c['angle_nip'],
                       nip_dist_mm=c['nip_dist_mm'], edge_mm=c['dist_edge_mm'], n_answered=c['n_answered']))
md += ['## T5. Paint clusters outside target regions (recent images)', '',
       'Strokes with d >= 0.2 mm not inside any target region, single linkage at 5 mm between centroids (connected components of '
       'the <= 5 mm graph), clusters with >= 3 strokes; descriptors as T4 (edge = distance of the cluster centroid to the breast edge; '
       'n answered = strokes with an operator answer within 4 px).', '',
       f'{len(T5)} clusters in {len({x["w"] for x in T5})} women ({sum(x["withreg"] for x in T5)} clusters in women with regions, '
       f'{sum(not x["withreg"] for x in T5)} in women without).', '']
md += table(['woman', 'view', 'regions', 'cy', 'cx', 'n', 'med d', 'max d', 'CV area', 'extent mm', 'elong', 'angle deg',
             'nipple mm', 'edge mm', 'n answered'],
            [[x['w'], x['view'], 'yes' if x['withreg'] else 'no', f"{x['gy']:.0f}", f"{x['gx']:.0f}", x['n'], x['med_d'], x['max_d'],
              x['cv_area'], x['extent_mm'], x['elong'], x['angle_nip'], x['nip_dist_mm'], x['edge_mm'], x['n_answered']] for x in T5]) + ['']
wcsv('T5_clusters.csv', T5)
def q3(v):
    v = np.asarray(v, float); v = v[np.isfinite(v)]
    return f'{np.percentile(v, 25):.2f} / {np.median(v):.2f} / {np.percentile(v, 75):.2f} (n={len(v)})' if len(v) else '-'
rows = []
for k, lab in [('n', 'strokes d>=0.2 (T4: n d>=0.2)'), ('med_d', 'median d'), ('max_d', 'max d'), ('cv_area', 'CV area'),
               ('extent_mm', 'extent mm'), ('elong', 'elongation'), ('angle_nip', 'angle to nipple deg'), ('nip_dist_mm', 'nipple distance mm'),
               ('edge_mm', 'edge mm')]:
    kk = 'n_big' if k == 'n' else k
    t4 = [x[kk] for x in T4]; t4s = [x[kk] for x in T4 if x['n_big'] >= 3]
    rows.append([lab, q3(t4), q3(t4s), q3([x[k] for x in T5])])
md += ['Summary (Q1 / median / Q3): T4 all target regions; T4 regions with >= 3 strokes d >= 0.2 (comparable to the T5 cluster rule); T5 clusters.', '']
md += table(['descriptor', 'T4 regions', 'T4 regions (>= 3 strokes)', 'T5 clusters'], rows) + ['']

# ---------------- T6
bands = [(0, 2), (2, 6), (6, 15), (15, np.inf)]
big3 = [s for s in S if s['d'] >= 0.3]
A = []
for (w, im), r in R.items():
    if not r['strokes']: continue
    for a in r['answers']: A.append(dict(w=w, im=im, **a))
rows = []
for lo, hi in bands:
    ss = [s for s in big3 if lo <= s['dist_edge_mm'] < hi]
    aa = [a for a in A if lo <= a['dist_edge_mm'] < hi]
    rows.append([f'[{lo},{hi})' if np.isfinite(hi) else f'>= {lo}', len(ss), sum(s['answered'] for s in ss),
                 np.mean([s['answered'] for s in ss]) if ss else np.nan, len(aa), sum(a['near_paint'] for a in aa),
                 np.mean([a['near_paint'] for a in aa]) if aa else np.nan])
md += ['## T6. Periphery', '',
       'Strokes with d >= 0.3 mm (all 152 images), band by distance of the stroke centroid to the breast edge; answered = an operator '
       'mc with score >= mc_threshold within 4 px (Euclidean, rounded mc coordinates) of a stroke pixel. Answers: all operator mc >= '
       f'threshold on the {n_img_paint} images with paint, banded by their own distance to the edge; near paint = within 4 px of any paint pixel.', '']
md += table(['band (mm)', 'strokes', 'answered', 'frac', 'operator answers', 'within 4 px of paint', 'frac'], rows) + ['']
md += [f'(Strokes d >= 0.3 mm whose centroid falls outside the breast mask: {sum(1 for s in big3 if not s["in_breast"])}; they are in band [0,2).)', '']
wcsv('T6_answers.csv', A)

# ---------------- T7
md += ['## T7. Contrast of painted calcifications, prior vs recent', '',
       'Strokes with d >= 0.3 mm; c = (max of I in the stroke - median of I in the ring 5 < dist <= 10 px from the stroke, paint pixels '
       'excluded) / (1.4826 MAD of I - gaussian_filter(I, 2) in the same ring); strokes whose ring has < 20 pixels are dropped. '
       'Raw 12-bit values, no normalisation between exams.', '']
c7 = [s for s in S if s['d'] >= 0.3 and np.isfinite(s.get('contrast', np.nan))]
rows = []; t7 = []
def med(v): return float(np.median(v)) if len(v) else np.nan
for w in NR:
    p = [s['contrast'] for s in c7 if s['w'] == w and s['exam'] == 'prior']; q = [s['contrast'] for s in c7 if s['w'] == w and s['exam'] == 'recent']
    pr_px = R[(w, 'CC_prior')]['px']; re_px = R[(w, 'CC_recent')]['px']
    rows.append([w, f'{pr_px:g}/{re_px:g}', len(p), med(p), len(q), med(q), med(q)-med(p) if p and q else np.nan])
    t7.append(dict(w=w, px_prior=pr_px, px_recent=re_px, n_prior=len(p), med_c_prior=med(p), n_recent=len(q), med_c_recent=med(q)))
md += ['Women without regions:', '']
md += table(['woman', 'px prior/recent', 'n prior', 'median c prior', 'n recent', 'median c recent', 'recent - prior'], rows) + ['']
both = [r for r in rows if r[2] and r[4]]
diff = np.array([r[6] for r in both])
md += [f'Women without regions with strokes on both exams: {len(both)}; recent median c higher in {int((diff > 0).sum())}, lower in '
       f'{int((diff < 0).sum())}; median of per-woman differences {np.median(diff) if len(diff) else np.nan:.2f}.', '']
wcsv('T7_contrast_women_without.csv', t7)
grp = [('without regions, prior', [s for s in c7 if not s['withreg'] and s['exam'] == 'prior']),
       ('without regions, recent', [s for s in c7 if not s['withreg'] and s['exam'] == 'recent']),
       ('with regions, prior', [s for s in c7 if s['withreg'] and s['exam'] == 'prior']),
       ('with regions, recent, outside targets', [s for s in c7 if s['withreg'] and s['exam'] == 'recent' and not s['inside']]),
       ('with regions, recent, inside targets', [s for s in c7 if s['withreg'] and s['exam'] == 'recent' and s['inside']])]
rows = []
for name, rr in grp:
    c = col(rr, 'contrast'); raw = col(rr, 'contrast_raw'); nz = col(rr, 'noise'); d = col(rr, 'd')
    rows.append([name, len(rr), *(np.percentile(c, [25, 50, 75]) if len(c) else [np.nan]*3), med(raw), med(nz), med(d)])
md += ['Pooled:', '']
md += table(['group', 'n', 'c Q1', 'c median', 'c Q3', 'median raw contrast (gray)', 'median noise (gray)', 'median d mm'], rows) + ['']
rows = []
for px in sorted({s['px'] for s in c7}):
    for ex in ['prior', 'recent']:
        rr = [s for s in c7 if s['px'] == px and s['exam'] == ex]
        if rr: rows.append([f'px {px:g}, {ex}', len(rr), med(col(rr, 'contrast')), med(col(rr, 'noise'))])
md += ['By pixel size and exam (all women):', ''] + table(['group', 'n', 'median c', 'median noise'], rows) + ['']

open(os.path.join(O, 'paint_stats.md'), 'w').write('\n'.join(md) + '\n')
print('\n'.join(md))
