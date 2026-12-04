"""E2_calc_counts.py (reviewer E, round 2 helper): calcification evidence pack, part A (counts).
Read-only on the lab. Outputs under /tmp/reviewE2/calc/: strokes.csv, answers_r1.csv, answers_r2.csv, cc_side.csv, lost_gained.csv,
big_unfound_r2.csv, border.csv, chestwall.csv, counts.md.
Conventions: stroke = 8-connected component of mc_mask; diameter = 2 sqrt(area/pi) px_mm; answer = mc row with score >= mc_threshold,
position rounded to the nearest pixel; 'found' = an answer at Euclidean distance <= 4 px from a pixel of the stroke (every stroke within
4 px of the answer is credited); stroke 'inside region' = any stroke pixel in region_mask (recent images only); answer 'on paint' =
Euclidean distance <= 6 px to any mc_mask pixel; border distance = min(y, x, H-1-y, W-1-x) * px_mm; chest wall (CC only) = the side
column strip (first/last 20 columns) with the larger median intensity (background is 0); 'promoted value' = a score >= threshold shared
exactly by >= 2 answers of the same image (members of one group share ln T - ln mu)."""
import os, json, math, csv
import numpy as np
from scipy import ndimage as ndi
from multiprocessing import Pool

L = '/lab'; OUT = '/tmp/reviewE2/calc'; os.makedirs(OUT, exist_ok=True)
IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']; WOMEN = [f'w{i:02d}' for i in range(1, 39)]
UNPAINTED = ['w04', 'w06', 'w13', 'w29']
BINS = [0, .2, .3, .5, .7, 1, 1.5, 2.5, 1e9]
BN = ['<0.2', '0.2-0.3', '0.3-0.5', '0.5-0.7', '0.7-1', '1-1.5', '1.5-2.5', '>=2.5']
ST8 = np.ones((3, 3), bool)
R4 = [(dy, dx) for dy in range(-4, 5) for dx in range(-4, 5) if dy * dy + dx * dx <= 16]


def answers(o, H, W):
    mc = np.asarray(o['mc'], float).reshape(-1, 3); th = float(o['mc_threshold'])
    y = np.clip(np.rint(mc[:, 0]).astype(int), 0, H - 1); x = np.clip(np.rint(mc[:, 1]).astype(int), 0, W - 1)
    return y, x, mc[:, 2], th


def one(arg):
    w, im = arg
    a = np.load(f'{L}/data/{w}/{im}.npy', mmap_mode='r'); H, W = a.shape
    px = float(json.load(open(f'{L}/data/{w}/{im}.json'))['pixel_size_mm'])
    t = np.load(f'{L}/data/{w}/{im}_target.npz'); pm = t['mc_mask'].astype(bool)
    rm = t['region_mask'].astype(bool) if im.endswith('recent') else np.zeros_like(pm)
    O = {r: answers(np.load(f'{L}/organiser_runs/round_{r}/outputs/{w}/{im}.npz'), H, W) for r in (1, 2)}
    side = ''
    if im.startswith('CC'):
        lm, rmed = float(np.median(a[:, :20])), float(np.median(a[:, -20:]))
        side = 'left' if lm > rmed else 'right'
    has = bool(pm.any())
    if has:
        dpaint = ndi.distance_transform_edt(~pm)
        lab, n = ndi.label(pm, structure=ST8)
    else:
        dpaint = None; lab = None; n = 0
    # strokes
    strokes = []
    if n:
        objs = ndi.find_objects(lab); area = np.bincount(lab.ravel(), minlength=n + 1)
        com = ndi.center_of_mass(pm, lab, range(1, n + 1))
        inreg = ndi.maximum(rm, lab, range(1, n + 1)) if rm.any() else np.zeros(n)
        found = {1: np.zeros(n + 1, bool), 2: np.zeros(n + 1, bool)}
        best = {1: np.full(n + 1, -99.0), 2: np.full(n + 1, -99.0)}
        nans = {1: np.zeros(n + 1, int), 2: np.zeros(n + 1, int)}
        for r in (1, 2):
            y, x, s, th = O[r]
            for i in np.nonzero(dpaint[y, x] <= 4)[0]:
                ks = set()
                for dy, dx in R4:
                    yy, xx = y[i] + dy, x[i] + dx
                    if 0 <= yy < H and 0 <= xx < W and lab[yy, xx]: ks.add(lab[yy, xx])
                for k in ks:
                    best[r][k] = max(best[r][k], s[i])
                    if s[i] >= th: found[r][k] = True; nans[r][k] += 1
        for k in range(1, n + 1):
            d = 2 * math.sqrt(area[k] / math.pi) * px
            cy, cx = com[k - 1]; cyi, cxi = int(round(cy)), int(round(cx))
            if lab[cyi, cxi] != k:          # centroid outside the stroke: nearest stroke pixel
                pts = np.argwhere(lab[objs[k - 1]] == k) + [objs[k - 1][0].start, objs[k - 1][1].start]
                j = np.argmin(((pts - [cy, cx]) ** 2).sum(1)); cyi, cxi = map(int, pts[j])
            strokes.append(dict(id=f'{w}_{im}_{k}', woman=w, image=im, y=cyi, x=cxi, area_px=int(area[k]), diam_mm=round(d, 4),
                                bin=BN[np.searchsorted(BINS, d, side='right') - 1],
                                split=('prior' if im.endswith('prior') else ('recent_in' if inreg[k - 1] else 'recent_out')),
                                inside_region=int(bool(inreg[k - 1])), found_r1=int(found[1][k]), found_r2=int(found[2][k]),
                                n_ans_r1=int(nans[1][k]), n_ans_r2=int(nans[2][k]),
                                best_r1=round(float(best[1][k]), 4), best_r2=round(float(best[2][k]), 4)))
    ans = {}
    for r in (1, 2):
        y, x, s, th = O[r]; k = s >= th; y, x, s = y[k], x[k], s[k]
        vals, cnt = np.unique(s, return_counts=True); tied = set(vals[cnt >= 2].tolist())
        rows = []
        for i in range(len(s)):
            dp = float(dpaint[y[i], x[i]]) if has else float('inf')
            db = min(y[i], x[i], H - 1 - y[i], W - 1 - x[i]) * px
            dcw = '' if not side else round((x[i] if side == 'left' else W - 1 - x[i]) * px, 3)
            rows.append(dict(woman=w, image=im, y=int(y[i]), x=int(x[i]), score=round(float(s[i]), 6),
                             d_paint_px=('inf' if not has else round(dp, 2)), on_paint=int(dp <= 6),
                             in_region=int(bool(rm[y[i], x[i]])), recent=int(im.endswith('recent')), img_has_paint=int(has),
                             d_border_mm=round(db, 3), d_chestwall_mm=dcw, promoted_value=int(float(s[i]) in tied)))
        ans[r] = rows
    return dict(w=w, im=im, px=px, H=H, W=W, side=side, has=has, strokes=strokes, ans=ans,
                lm=float(np.median(a[:, :20])) if side else '', rmd=float(np.median(a[:, -20:])) if side else '')


def wcsv(fn, rows, cols=None):
    cols = cols or (list(rows[0].keys()) if rows else ['empty'])
    with open(f'{OUT}/{fn}', 'w', newline='') as f:
        wr = csv.DictWriter(f, cols, extrasaction='ignore'); wr.writeheader(); [wr.writerow(r) for r in rows]


if __name__ == '__main__':
    with Pool(6) as p:
        R = p.map(one, [(w, im) for w in WOMEN for im in IM], chunksize=2)
    S = [s for r in R for s in r['strokes']]; A = {k: [a for r in R for a in r['ans'][k]] for k in (1, 2)}
    wcsv('strokes.csv', S); wcsv('answers_r1.csv', A[1]); wcsv('answers_r2.csv', A[2])
    wcsv('cc_side.csv', [dict(woman=r['w'], image=r['im'], chest_wall_side=r['side'], median_left20=r['lm'], median_right20=r['rmd'])
                         for r in R if r['side']])
    md = ['# Calcification evidence pack: counts (reviewer E2 helper)', '',
          'Script: reviews/E2_calc_counts.py. Conventions in the script docstring. Round 1 = organiser_runs/round_1, round 2 = '
          'organiser_runs/round_2 (delivered). Pixel sizes: ' + ', '.join(sorted({str(r["px"]) for r in R})) + ' mm.', '']
    SPL = [('all', lambda s: True), ('recent_in', lambda s: s['split'] == 'recent_in'),
           ('recent_out', lambda s: s['split'] == 'recent_out'), ('prior', lambda s: s['split'] == 'prior')]
    # A1
    md += ['## A1. Stroke recall by diameter (found = answer within 4 px of the stroke)', '',
           'Cells: found r1 / found r2 / n (recall r1 -> r2).', '',
           '| bin mm | ' + ' | '.join(n for n, _ in SPL) + ' |', '|' + '---|' * (len(SPL) + 1)]
    for b in BN + ['total']:
        cells = []
        for _, f in SPL:
            ss = [s for s in S if f(s) and (b == 'total' or s['bin'] == b)]; n = len(ss)
            f1 = sum(s['found_r1'] for s in ss); f2 = sum(s['found_r2'] for s in ss)
            cells.append(f'{f1} / {f2} / {n} ({f1 / max(n, 1):.2f} -> {f2 / max(n, 1):.2f})')
        md.append(f'| {b} | ' + ' | '.join(cells) + ' |')
    # A2
    lost = [s for s in S if s['found_r1'] and not s['found_r2']]; gained = [s for s in S if s['found_r2'] and not s['found_r1']]
    md += ['', '## A2. Strokes found in round 1 but not round 2 (lost) and the reverse (gained)', '',
           'Cells: lost / gained.', '', '| bin mm | ' + ' | '.join(n for n, _ in SPL) + ' |', '|' + '---|' * (len(SPL) + 1)]
    for b in BN + ['total']:
        md.append(f'| {b} | ' + ' | '.join(f"{sum(1 for s in lost if f(s) and (b == 'total' or s['bin'] == b))} / "
                                           f"{sum(1 for s in gained if f(s) and (b == 'total' or s['bin'] == b))}" for _, f in SPL) + ' |')
    lg = [dict(s, change='lost') for s in lost] + [dict(s, change='gained') for s in gained]
    cols = ['id', 'change', 'woman', 'image', 'y', 'x', 'diam_mm', 'bin', 'split', 'inside_region', 'best_r2', 'best_r1', 'n_ans_r1', 'n_ans_r2']
    wcsv('lost_gained.csv', lg, cols)
    md += ['', 'CSV: lost_gained.csv (best_rX = best score of any mc row of round X within 4 px of the stroke, -99 if none).']
    # A3
    big = [s for s in S if s['diam_mm'] >= 1.5 and not s['found_r2']]
    wcsv('big_unfound_r2.csv', big, ['id', 'woman', 'image', 'y', 'x', 'diam_mm', 'split', 'inside_region', 'best_r2', 'best_r1', 'found_r1'])
    md += ['', f'## A3. Strokes >= 1.5 mm not found in round 2: {len(big)} (of {sum(1 for s in S if s["diam_mm"] >= 1.5)})', '',
           '| id | y | x | diam mm | split | best r2 | best r1 | found r1 |', '|---|---|---|---|---|---|---|---|']
    for s in big:
        md.append(f"| {s['id']} | {s['y']} | {s['x']} | {s['diam_mm']:.2f} | {s['split']} | {s['best_r2']} | {s['best_r1']} | {s['found_r1']} |")
    # A4
    md += ['', '## A4. Answers on / away from paint (on = within 6 px of paint)', '']
    imgs = {(r['w'], r['im']): r for r in R}
    for k in (1, 2):
        T = A[k]; th = 'ln 12' if k == 1 else 'ln 7'
        md += [f'Round {k} (threshold {th}): total {len(T)}, on paint {sum(a["on_paint"] for a in T)}, away {sum(1 - a["on_paint"] for a in T)}.', '',
               '| group | images | answers | on paint | away | away per image (mean) | away per image (median) |', '|---|---|---|---|---|---|---|']
        for g, f in (('recent, painted women', lambda w, im: w not in UNPAINTED and im.endswith('recent')),
                     ('prior, painted women', lambda w, im: w not in UNPAINTED and im.endswith('prior')),
                     ('unpainted women (w04 w06 w13 w29), all 4 images', lambda w, im: w in UNPAINTED),
                     ('unpainted women, recent', lambda w, im: w in UNPAINTED and im.endswith('recent')),
                     ('unpainted women, prior', lambda w, im: w in UNPAINTED and im.endswith('prior'))):
            keys = [kk for kk in imgs if f(*kk)]
            per = [sum(1 for a in imgs[kk]['ans'][k] if not a['on_paint']) for kk in keys]
            tot = sum(len(imgs[kk]['ans'][k]) for kk in keys)
            md.append(f'| {g} | {len(keys)} | {tot} | {tot - sum(per)} | {sum(per)} | {np.mean(per):.2f} | {np.median(per):.1f} |')
        md.append('')
    # A5
    md += ['## A5. Answers near the array border', '',
           '| | r1 | r1 on paint | r2 | r2 on paint |', '|---|---|---|---|---|']
    for nm, f in (('< 1 mm of border', lambda a: a['d_border_mm'] < 1), ('1-6 mm of border', lambda a: 1 <= a['d_border_mm'] < 6),
                  ('< 1.5 mm of border', lambda a: a['d_border_mm'] < 1.5),
                  ('CC: < 6 mm of chest-wall column', lambda a: a['d_chestwall_mm'] != '' and a['d_chestwall_mm'] < 6),
                  ('CC: < 1 mm of chest-wall column', lambda a: a['d_chestwall_mm'] != '' and a['d_chestwall_mm'] < 1)):
        c = [(sum(1 for a in A[k] if f(a)), sum(1 for a in A[k] if f(a) and a['on_paint'])) for k in (1, 2)]
        md.append(f'| {nm} | {c[0][0]} | {c[0][1]} | {c[1][0]} | {c[1][1]} |')
    bcols = ['round', 'woman', 'image', 'y', 'x', 'score', 'on_paint', 'd_paint_px', 'in_region', 'd_border_mm', 'd_chestwall_mm', 'promoted_value']
    wcsv('border.csv', [dict(a, round=k) for k in (1, 2) for a in A[k] if a['d_border_mm'] < 6], bcols)
    wcsv('chestwall.csv', [dict(a, round=k) for k in (1, 2) for a in A[k] if a['d_chestwall_mm'] != '' and a['d_chestwall_mm'] < 6], bcols)
    md += ['', 'Which side touches: cc_side.csv. CSVs: border.csv (all answers < 6 mm of the border), chestwall.csv (CC, < 6 mm of the chest-wall column).']
    # breakdown of r2 border answers by image kind
    for k in (1, 2):
        b1 = [a for a in A[k] if a['d_border_mm'] < 1]
        md.append(f'- r{k} answers < 1 mm of the border: recent {sum(a["recent"] for a in b1)}, prior {sum(1 - a["recent"] for a in b1)}, '
                  f'promoted value {sum(a["promoted_value"] for a in b1)}, in unpainted women {sum(a["woman"] in UNPAINTED for a in b1)}')
    # A6
    md += ['', '## A6. Answers carrying a promoted-member value', '',
           'operator.py (final): members of a significant group get Sm = max(S, ln 7 - ln max(mu1, 1e-3)), one value per group, so the '
           'members of a group share the score exactly. Identified here as scores >= threshold shared exactly by >= 2 answers of one '
           'image. Not identifiable: a group with a single member raised, and which of the tied members had their own score below '
           'ln 7 (work/r2/r2_members_X1d.txt, from the lab cache with own scores, reports 334 promoted = own score < ln 7).', '',
           '| | r1 (same rule, ln 12) | r2 |', '|---|---|---|']
    for nm, f in (('answers carrying a tied value', lambda a: True), ('  on paint', lambda a: a['on_paint']),
                  ('  away from paint', lambda a: not a['on_paint']), ('  recent, inside target region', lambda a: a['recent'] and a['in_region']),
                  ('  recent, outside', lambda a: a['recent'] and not a['in_region']), ('  prior', lambda a: not a['recent']),
                  ('  recent in region, on paint', lambda a: a['recent'] and a['in_region'] and a['on_paint']),
                  ('  recent outside, on paint', lambda a: a['recent'] and not a['in_region'] and a['on_paint']),
                  ('  prior, on paint', lambda a: not a['recent'] and a['on_paint']),
                  ('  in unpainted women', lambda a: a['woman'] in UNPAINTED)):
        md.append(f'| {nm} | ' + ' | '.join(str(sum(1 for a in A[k] if a['promoted_value'] and f(a))) for k in (1, 2)) + ' |')
    ng = {k: len({(a['woman'], a['image'], a['score']) for a in A[k] if a['promoted_value']}) for k in (1, 2)}
    md.append(f'| tied groups (distinct image, value) | {ng[1]} | {ng[2]} |')
    md.append(f'| answers NOT tied: total / on paint | {sum(1 for a in A[1] if not a["promoted_value"])} / '
              f'{sum(1 for a in A[1] if not a["promoted_value"] and a["on_paint"])} | {sum(1 for a in A[2] if not a["promoted_value"])} / '
              f'{sum(1 for a in A[2] if not a["promoted_value"] and a["on_paint"])} |')
    open(f'{OUT}/counts.md', 'w').write('\n'.join(md) + '\n')
    print('\n'.join(md))
