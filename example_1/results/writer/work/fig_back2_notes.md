# FB2: figures of the back end (new body, two views, targets not found, false regions)

Script: `writer/scripts/fig_back2.py` (arguments: operator dir, runs dir, data dir, output dir; defaults
`writer/work/tmp_fb2/op` = a copy of `writer/operator/*.py`, `writer/work/runs/final`, `data`, `writer/figs`).
Numbers: `writer/work/fig_back2.txt` (every number below is printed there). All from `runs/final`, which is identical to
`runs/final_mixed` (`cmp_final_vs_mixed.txt`: 152 of 152 images identical).

How the facts are got: for each woman the script replays `operator.answer(res, px, vr, key, 'recent')` from the saved
`internals.pkl` (as `replay.py` does). `views.pairs` and `temporal.Pair.new_bodies` are wrapped, so the script records what
goes in and out of them without changing them. The replayed final scores match the saved `region_scores` for all 38 women
(the script asserts this). Hits come from `evaluate.image_errors`. Panels marked "J" show the octave-0 equalised image. J is
not saved, so the script recomputes it with the sub-functions of `detect.grains` and the same arguments: `field`,
`breast_mask`, `_fit`, `anamorphosis(erode=30)`. All other grey panels show the raw image. Grey window: 1st to 99th
percentile of the panel's pixels above air + 40. Display uses `interpolation='nearest'` throughout. Whole-breast panels are
subsampled (stride 4 in f_newbody (c), stride 3 in f_views).

Colour code (all figures): green = target region (`region_mask`) contour (dashed green = target carried to the prior image,
or a target only partly in the window); magenta = paint (`mc_mask`) contour; red / yellow / cyan open circles = objects with
S >= ln 7 / 0 <= S < ln 7 / -3 <= S < 0; white dashed circles = single-image groups (radius = reach of the members, at least
2 mm); red = the case under discussion (body, place, partner group).

## f_newbody.png (w18 CC_recent; 16 x 6.2 cm)
All new-body records in the LOG of the final run:
- w18 CC_recent (1437, 2046) px: answer region, found target 1.
- w18 MLO_recent (1981, 2208) px: answer region, found target 1. Area 9.09 mm2, S = 17.49, NFA_reg = 2.31e-8, nt = 8, score 0.132.
- w25 CC_recent (2347, 1135) px: area 1.11 mm2, S = 6.76, nt = 3, score 0.558. It lies within 15 mm of an answer group, so it is
  not an answer region.

So there are 2 new-body answer regions, and both found a target.

- (a) J, 10 mm square about the place, i.e. the centre of the extent box (1437.0, 2045.5) px. The red contour is the body's
  extent: the first Ae pixels of `body.chain` from the body's seed, holes filled. It has 1625 px, equal to the table's Aef. For
  this body the extent is the body itself (Af = Aef = 7.96 mm2). Red + = place. A green dashed corner = the target region.
- (b) J of CC_prior, 10 mm square about the place carried back as `temporal.Pair` does it, rot(P - t, -alpha). That gives
  (1663.5, 2860.3) px; alpha = 1.0 deg, t = (2.78, 0.00) mm, m = 5. The red dashed circle has radius RES + r_body =
  2 + 1.59 mm. Prior objects with S >= -3 in the panel: 0. Over all 92 prior traces the nearest place is 8.49 mm away, and the
  smallest (distance - larger radius) is 6.90 mm, against RES = 2 mm for "occupied". There is 1 prior body of like size within
  15 mm, but it sits at the place of another recent body of like size, so it is not counted.
- (c) Raw CC_recent, the whole breast. Red square = the panel (a) window, red circle = 10 mm about the place, green = target.
- Caption numbers: body (filled extent) area 7.96 mm2, S = 7.34 (= S_G of the body), NFA_reg = 1.33e-4, nt = 8, score
  -log10(8 x 1.5/65 / 0.25) = 0.132. Not lucent-centred.

## f_views.png (w31; ~11 x 14 cm)
Choice of woman: w31 is the only pair in the run where the pair score makes both regions pass and both regions find a target.
- (a) CC_recent and (b) MLO_recent, raw, whole breast. The yellow circle is the nipple from `views.geometry`. The discs are the
  groups alive at the two-view stage, i.e. what `answer` passes to `views.pairs`, each labelled with its single-image score
  (-log10 NFA). Red = the paired group in each view; yellow = the other group (MLO, 0.08, k 4).
- The cyan band in each view is the set of breast-grid cells whose nipple distance is within TOL_V = 20 mm of the other view's
  paired group: 59.70 mm drawn in CC, 59.67 mm drawn in MLO. Green = targets.
- Caption numbers:
  - nipple distances: CC 59.67 mm, MLO 59.70 mm, difference 0.02 mm;
  - band fractions 0.2736 (MLO zone) and 0.3875 (CC zone), so f = 0.3875;
  - single-image scores a = 0.432 and b = 0.307 (k 3 each); single finals -0.170 and -0.295;
  - pair score 0.719, minus log10(1/E_PAIR) gives 0.418;
  - final score 0.418 for both regions.

## f_missed.png (5 rows; 16 x 25 cm)
Each row is one target region that was not found (evaluate.py): w01 MLO, w03 MLO, w08 CC, w09 CC, w11 MLO.
- (a) Raw image, the region's bounding box + 3 mm. It shows the region, the paint (thin), every object with S >= -3 in the
  window, and the single-image groups.
- (b) For w08 and w09: the prior image at the carried place, with the same drawing plus the carried region contour (dashed).
  - w09: the exams register (NFA_reg 0.042), so the place is carried by the registration.
  - w08: the exams do not register (NFA_reg 1.5), so the place is carried by identical nipple-frame coordinates, as the frame
    rules compare them.
- (b) For the other three rows: zoom x3 about the maximum of the paint density (paint inside the region, Gaussian 1 mm).
- Left column: woman, view, number of strokes, objects inside the region per class.

Per region. Strokes = 8-connected paint components meeting the region (in brackets: rows of the target's `mc` inside it).
Object classes are given as (>= ln 7 / 0..ln 7 / -3..0), inside / within 2 mm.

| region | strokes | objects inside | objects within 2 mm | groups within 15 mm, and their fate (replay + LOG/DISMISSED) |
|---|---|---|---|---|
| w01 MLO | 3 (3) | 2/0/0 | 2/0/0 | none; NFA_reg 21.6 |
| w03 MLO | 3 (3) | 1/0/1 | 1/0/2 | none; NFA_reg 0.0107 |
| w08 CC | 5 (2) | 2/1/0 | 2/1/0 | group (2806, 1210), score 1.62, k 3: dismissed by frame rule "old" (not registered, NFA_reg 1.5). Prior window: 1 object (class -3..0), 0 paint components |
| w09 CC | 4 (3) | 2/1/1 | 2/1/1 | group (900, 194), score 1.87, k 4: dismissed as unchanged under the registration (n_old 4, nu 4, P_A 1.2e-4, P_e 2.3e-4, n_new 0, n_gone 0, P_c 1.0). Prior window: 3/1/2 objects, 3 paint components |
| w11 MLO | 3 (3) | 1/0/2 | 1/0/2 | none; NFA_reg 100 |

Check against `writer/work/m_errors.txt`, which exists:
- Strokes agree for all 5 regions.
- Objects "inside or within 2 mm" with S >= -3, S >= 0 and S >= ln 7 agree for all 5. My "inside" count differs only for w03,
  where m_errors counts one more -3..0 object; it lies within 2 mm but outside the region.
- The groups and their fates agree (w08 "old", w09 "unchanged").
- For w08 the prior window holds 1 object, while the "old" rule matched 3/3 members. The rule searches a shift of up to 15 mm,
  and the panel shows a zero shift.

## f_false_1.png, f_false_2.png (8 tiles each; 16 x 9.5 cm each)
These are the 16 answer regions that found no target, ordered by woman.
- Each tile: 15 mm about the centroid of the drawn region (evaluate's centroid), raw image. Cyan + = members (`mem`) of the
  answered group; magenta = paint; green = target. White means outside the image (w13 CC lies at x = 56 px).
- Under each tile: woman, view, final score, rule, k.

| region | final | rule | k | notes |
|---|---|---|---|---|
| w02 MLO | 0.66 | single | 7 | |
| w09 CC | 0.90 | single | 6 | |
| w12 CC r1 | 0.63 | pair | 5 | |
| w12 CC r2 | 0.13 | single | 3 | |
| w12 MLO | 0.63 | pair | 3 | |
| w13 CC | 2.05 | single | 9 | |
| w14 MLO | 0.63 | single | 4 | |
| w17 MLO | 0.18 | single | 7 | |
| w23 CC r2 | 0.88 | single | 11 | |
| w23 CC r3 | 1.35 | pair | 10 | |
| w23 MLO | 1.35 | pair | 6 | |
| w25 MLO r3 | 1.25 | single | 13 | lies inside target 2, which answer region 2 (higher score) found; each target counts once |
| w28 CC | 0.65 | single | 12 | |
| w34 CC | 3.09 | pair | 4 | |
| w38 CC | 0.86 | pair | 3 | |
| w38 MLO | 0.86 | pair | 3 | |

None of the 16 is a new-body region. Paint components in the tile and distance to the nearest target are in fig_back2.txt.
