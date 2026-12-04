# FA2: four figures of the front end (notes)

Script: `writer/scripts/fig_front2.py` (`python3 -B writer/scripts/fig_front2.py writer/operator writer/work/runs/final data writer/figs`).
Each figure has its own function (`fig_tail`, `fig_body`, `fig_objects`, `fig_bodies_nopaint`), all taking (operator dir, runs dir, data dir, output dir).
Every number below is printed in `writer/work/fig_front2.txt`. Run used: `writer/work/runs/final` (complete; `cmp_final_vs_mixed.txt`: 152 images, 0 differ, so `final_mixed` would give the same figures).
How the operator is run: its .py files are copied to `writer/work/tmp_fa2/op/` and imported from there. The front end is recomputed with the unmodified `detect.grains(a, px)`. `body.bodies` is wrapped only to keep its first argument J (octave-0 anamorphosed image). For every recomputed image, `particles.objects(grains, geo)` equals the object table of the runs directory: True in 76/76 priors and in all 15 other images.
PNG files: 200 dpi, 1260 px wide (16 cm). Grey images: `cmap='gray'`, `interpolation='nearest'`.

## f_tail.png: the model of tissue grains
- Data: all grains (`detect.grains`) of the 76 prior images, octaves 0 and 1. For each image and cell, b comes from `particles.tail_fit(v, cell)` on all the grains of the cell, exactly as `particles.score` does. x = (T_L - T0)/b for the grains with T_L >= T0 = 4 that lie more than 6 px from mc_mask (distance transform at the rounded grain place). The values are pooled over the 76 images.
- (a) octave 0, (b) octave 1. Top: empirical share of grains with excess >= x (solid step), operator tail G = exp(`particles.ln_tail(x, cell)`) (dashed), exp(-x) (black dotted). Colours by length: L = 8 blue, 15 orange, 30 green. Bottom: ratio empirical/model, drawn where at least 10 grains lie beyond. Solid = all grains away from paint. Dotted = away from paint and not held by a body (`body` column 0), which is the set the code comment says G_SHAPE was fitted on. Markers: x at the model levels 1/7 (circle), 1/50 (square), 1/400 (triangle). x is cut at 20; 2 to 17 grains per cell lie beyond (largest x 21 to 33).
- Ratio empirical/model at the model levels 1/7, 1/50, 1/400 (number of grains beyond), grains away from paint:

| cell | n (T_L >= T0) | 1/7 | 1/50 | 1/400 |
|---|---|---|---|---|
| oct 0, L 8 | 102359 | 1.01 (14734) | 1.07 (2192) | 1.53 (391) |
| oct 0, L 15 | 270578 | 1.01 (38888) | 1.04 (5607) | 1.23 (834) |
| oct 0, L 30 | 369325 | 1.01 (53092) | 1.03 (7611) | 1.23 (1133) |
| oct 1, L 8 | 16436 | 1.05 (2455) | 1.25 (410) | 2.41 (99) |
| oct 1, L 15 | 54683 | 1.02 (7995) | 1.10 (1200) | 1.48 (202) |
| oct 1, L 30 | 90850 | 1.01 (13124) | 1.07 (1946) | 1.39 (315) |

  For the grains away from paint and not held by a body, the ratio is 0.97 to 1.03 at all 18 points (txt, "nb" lines). The empirical tail above the model at the 1/400 level, and the rise of the ratio to 10-300 beyond x of about 8-10, therefore come from grains held by bodies away from paint. Against exp(-x), the empirical share at the 1/50 level is 0.75 to 0.86 times exp(-x) for octave 0 and 1.03 to 1.31 times for octave 1.
- (c) the 76 recent images, using the objects of the runs table: fine objects (ib < 0) more than 8 px from paint (`m_tissue.at` and `m_tissue.D_AWAY` = 8, imported) and outside region_mask. The plot shows the mean count per image with S >= s (purple, band = +-1 s.e. over images) against the bound 6 e^{-s} (black dashed), for s from -3 to 8. Note: the "away" distance is 8 px in (c), as in m_tissue.py, and 6 px in (a, b), as the task says.
  Mean (bound): s = 0: 4.26 +- 0.31 (6.00); s = ln 7: 0.59 +- 0.12 (0.85); s = 3: 0.25 (0.30); s = 4: 0.118 +- 0.037 (0.110); s = 5: 0.053 +- 0.026 (0.040). The mean exceeds the bound for s from 3.95 to 7.40 on the 0.05 grid, by less than one s.e. at the printed points s = 4 and 5. At s <= ln 7 the ratio mean/bound is 0.69 to 0.73.

## f_body.png: how a body is found
- Top row: w31 CC_recent, painted component of 120 px (0.588 mm2, equivalent diameter 0.87 mm) inside target region 1. Seed (y, x) = (1606, 2670), main body row 0. Choice rule (printed): among the 54 painted components that are 0.5 to 1 mm, at least half in a target region and hold a main-body seed, keep the 13 with exactly one main body and filled extent / painted area in [0.7, 1.4]; take the one whose S_G is closest to their median (12.22).
- Bottom row: w35 MLO_prior, painted component at (3483, 3043), 506 px = 2.48 mm2 (case of h_body_loss.md; rechecked on the final operator: none of its 5 grains with W >= TB is held by a body, and there is no object within 20 px). Seed = the seed of largest G* among those grains: (3487, 3036).
- (a)/(d): J on a 4 mm window (57 x 57 px) centred on the seed. Display: 0.5 and 99.5 percentiles of the window. Paint outline in green, seed as red +. Scale bar 1 mm.
- (b)/(e): the same J with the level sets of the seed's chain. The chain is computed by `body.chain`, `body.rings` and `body.sharpest`, called as `body.first_pass` calls them (same amax_body = 4007 px, amax_chain = 6010 px). This is done on an 801 x 801 px window of J; the chain does not reach the window border, so it is the chain on the whole J. Level sets are the distinct whole components (`body._cut`) at the ring borders inside the body cap. Panel (b) draws all 7 of them (30 to 144 px). Panel (e) draws every 3rd of 23 (13 to 1104 px). They are coloured red (inner) to yellow (outer) (`autumn`). Thick cyan: the set at the sharpest ring, i.e. the first `_cut(ov, (ra[j]+ra[j+1])//2)` pixels, as `body.select` takes the body. In the top row this is the body: 72 px = table A. In the bottom row it is not a body, because G* is below the threshold. Thick blue dashed: the extent, i.e. the first Ae = 135 px of the unstopped chain (Ae from the body table; `_cut(ov, 135) = 135`). The phase-2 loop of `body.select` is not re-run; its result Ae is read from the table.
- (c)/(f): x = level t of J, decreasing to the right. Left axis (black): area A of the chain's set against its level (all 6010 px). Right axis (red): sharpness G = dt (pi/4) L4/dA of each ring at the ring's mid level; rings beyond the body cap are pale. Star: G*. Red dashed: threshold G0 + b ln N (S_G = 0). Red dotted: G0 = 3. Vertical cyan: level of the set at the sharpest ring. Vertical blue dashed: base level of the extent.
- Numbers, top: G* = 11.086 at ring 6 (areas 62-83 px, levels 83.4-77.0), h = 35.2. Image null N = 522, b = 0.4377, threshold 5.739, S_G = 12.216 (= object S). Body 72 px = 0.353 mm2, extent 135 px = 0.662 mm2. All of these are recomputed and equal to the body table.
- Numbers, bottom: G* = 4.928 at ring 13 (areas 419-467 px), h = 12.10. Null N = 977, b = 0.4889, threshold 6.366, S_G = -2.941. The set at the sharpest ring is 443 px = 2.17 mm2 and holds 82 % of the painted set.

## f_objects.png: objects and scores on two target regions
- (a) w25 MLO_recent, target 1, found by the run. Window rows 2096-2420, cols 761-1026 (22.8 x 18.6 mm = region bbox + 2 mm). Rule (printed): among the found regions with >= 20 strokes, the one with the most strokes per cm2 of its bbox (12.5).
- (b) w11 MLO_recent, target 1, missed by the run. Window rows 1868-2171, cols 820-1123 (19.8 x 19.8 mm). px = 0.0652.
- Display: J, 0.5 and 99.8 percentiles of the window. Paint outline: thin green. Target region: white dashed. Objects of the runs table with S >= -3 are coloured by class: red S >= ln 7, yellow 0 <= S < ln 7, cyan -3 <= S < 0. Fine object: hollow circle at its place. Body: hollow square at its seed plus the outline of its extent, drawn in the class colour. The extent is the first Ae pixels of the chain from the seed, by `body.chain`; for all 11 bodies it is checked to be a whole component. Objects with S < -3 are not drawn (6 in (a), 3 in (b)). Scale bar 2 mm.
- Counts ("at paint" = <= 6 px from mc_mask; strokes = painted 8-components):
  - (a): 34 strokes, all in the region. Strokes with any object at <= 6 px: 24; with S >= -3: 23; with S >= ln 7: 16. Objects S >= ln 7: 8 (8 at paint, 0 away; 8 bodies). 0 <= S < ln 7: 2 (2 at paint, 0 away; 2 bodies). -3 <= S < 0: 10 (6 at paint, 4 away; fine).
  - (b): 3 strokes, none with an object at <= 6 px. Objects S >= ln 7: 1 (away; a body). 0 <= S < ln 7: 0. -3 <= S < 0: 2 (away).
- Run-wide: 34 target regions found, 5 missed (w01 MLO, w03 MLO, w11 MLO, w09 CC, w08 CC; all recent).

## f_bodies_nopaint.png: every body in the four women without paint
- w04, w06, w13, w29: mc_mask and region_mask are empty (0 px) in all 16 images (printed per image).
- Every object with a body (ib >= 0; each has S_G >= 0) in these 16 images: 27, so all are shown. They are sorted by decreasing object S, 8 per row.
- Per image: w04 CC_recent 1, CC_prior 2; w06 CC_recent 4, MLO_recent 5, CC_prior 3, MLO_prior 6; w13 MLO_recent 1; w29 CC_recent 1, MLO_recent 1, CC_prior 2, MLO_prior 1; the others 0. 18 of the 27 are in w06. 15 have S >= ln 7; 11 have S_G >= ln 7.
- Tile: 3 mm (43 x 43 px), centred on the centre of the extent's bbox. Display window per tile: median +- 6 x (1.4826 MAD) of the tile's J. Yellow thin line: outline of the extent, i.e. the first Ae px of the chain from the body's seed (`body.chain`; checked for all 27; the recomputed G* equals the table G* for all 27). White number: rank. Printed under each tile: object S, S_G (sharpest of the object's bodies, as `particles.objects` takes it) and filled extent area (Aef) in mm2. Scale bar (1 mm) on tile 1.
- The txt lists, per rank: woman, image, seed, S, S_G, extent and body areas, and lc (0 for all 27).
