# FB1: figures of the back end (groups, registration, "was there")

Script: `writer/scripts/fig_back1.py` (args: operator dir, runs dir, data dir, output dir; defaults writer/operator,
writer/work/runs/final, data, writer/figs). Run on `runs/final` (identical to `runs/final_mixed`: work/cmp_final_vs_mixed.txt).
All numbers below are printed in `writer/work/fig_back1.txt`. 200 dpi, 16 cm wide. Every saved quantity shown was checked against
the internals / LOG (match printed in the txt).

Grey images: J = the operator's anamorphosed image of octave 0 (detect.field, breast_mask, _fit, anamorphosis(c, mm, erode=30): the
first lines of detect.grains; J is not returned by grains, so it is recomputed with the same calls). Grey window = 0.5 and 99.7
percentiles of the patch (whole breast: 0.5 / 99.8 of the breast). Whole-breast panels are shown as 4x4 block means (0.28 mm pixel),
no interpolation. Paint (mc_mask) contours: thin magenta. Target region (region_mask) contours: yellow.

## figs/f_groups.png — w25 CC_recent (px 0.07 mm)

- (a) Whole breast, J in the breast window (rows/cols of the breast mask +- 40 px). Cyan dashed: limit of the zone of the tests
  Z = geo['d'] >= D_ZONE = 6 mm (16-px grid). Dots: all objects with S >= -3 (o[:, :2]); red S >= ln 7, orange 0 <= S < ln 7,
  blue -3 <= S < 0. Green circles: the three single-image groups of the internals (centroid, radius r), labelled -log10 NFA.
  Yellow: target regions (2 on this image).
  Numbers: 278 objects, 126 with S >= -3, 124 points of the tests (S >= -3 and dskin >= 6 mm), |Z| = 22501 mm2; points by class:
  25 / 14 / 85. Groups: (1) centroid px (1925, 876), -log10 NFA 13.21, r 4.0 mm, s -1.5, k 16, in target region 1;
  (2) (2317, 1072), 4.31, r 5.6, s -1.5, k 13, in target region 2; (3) (2100, 1234), 3.62, r 2.8, s -1.5, k 5, outside the targets
  (the group of row 2 of f_wasthere, dismissed by the time rule).
- (b) 25 mm window, px rows 1735-2092, cols 701-1058, J. Green circle: the tested disc D(c, r = 4 mm) about the centre point c
  (green x, px (1914, 880): argmin of groups.best_discs on all points = the first greedy step of groups.regions; log10 NFA -13.212 =
  the saved group). Yellow +: centroid of the members (the saved centre). Red circles: the 16 members (points with S >= s = -1.5 in
  D(c, r)); blue circles: the 9 other objects with S >= -3 in the window. Magenta: paint; yellow: target region.
- (c) -log10 NFA at the centre point c for each radius (7, rows) and threshold (11, columns): groups.best_discs called with
  groups.RADII and groups.THS temporarily set to the single cell (r, s) (same code, same areas from groups.disc_areas), plus
  log10(77) to restore the operator's number of tests n(s) x 7 x 11. NFA uses max(P_g, P_l) as the operator does. Number in a cell:
  k (points of score >= s in D(c, r), centre included). Grey: not tested (k < 3, or the centre point's score is below s: c has
  1.5 <= S < 3, so s >= 3 is undefined). Red frame: the chosen cell r = 4 mm, s = -1.5 (k 16, -log10 NFA 13.21, mu 0.80 = larger
  expected count of the two nulls). The global-null-only map (best_discs local=False) is printed in the txt: e.g. 22.81 at the chosen
  cell, so here the local null (20 mm) is the binding one by about 9.6 decades.

## figs/f_registration.png — w38 CC (recent and prior, px 0.07 mm)

Choice: among the 5 own pairs with NFA_reg <= 1e-3 (w17 CC, w18 CC, w18 MLO, w38 CC, w38 MLO), the largest displacement at 60 mm
from the nipple (60|alpha| + |t|): w38 CC, rotation -7 degrees and shift 6.9 mm (14.2 mm at 60 mm).
- (a) recent CC, raw image (4x4 block mean, window 0.5-99.8 % of the breast), whole breast. Yellow star: the operator's nipple
  (temporal.nipple on geo['d'] > 0, px (1968, 2038)). Red circles: the n_r = 9 recent landmarks = temporal.thin of the places
  (pl['P']) with S >= level, at the level chosen by temporal.register_exams (ln 7 = 1.946).
- (b) prior CC, same; blue squares: the n_q = 7 prior landmarks; nipple px (2092, 1924).
- (c) both sets in the nipple frame of their own image, before registration (recent red dots, prior blue squares); dotted outlines:
  breast boundary cells (temporal.breast_points) of the recent (pink) and prior (light blue). The x axis is drawn reversed so that the
  panel has the orientation of the images (frame x = side * (x - x_nipple), side = -1 here).
- (d) after registration: prior landmarks and outline carried by temporal.carry (rotation alpha about the nipple, then shift t).
  Circles of radius RES = 2 mm around the recent landmarks: green filled = matched (a carried prior landmark within RES), grey = not.
  Numbers: m = 7, n_r = 9, n_q = 7, prior breast area 14057 mm2, p = n_q pi RES^2 / area = 0.0063, NFA_reg = 3.70e-10 (= LOG),
  alpha = -7 degrees, t = (-6.90, 0.01) mm, |t| = 6.90 mm; residuals of the 7 pairs 0.14-1.25 mm.
- (e) histogram of log10 NFA_reg over the 76 own pairs (38 women x 2 views, from the LOG; none unregistered), bins 0.5; dashed lines
  EPS_GROUP = 1 (red) and EPS_NEW = 0.01 (blue); w38 CC marked. 34/76 pairs have NFA_reg <= 1, 11 <= 0.01, 5 <= 1e-3;
  median log10 NFA_reg 0.12, range -9.62 to 2.42. Foreign pairs are not overlaid (writer/work/m_time.txt did not exist).

## figs/f_wasthere.png — the registered rule on three groups (one row each, all CC_recent, px 0.07 mm)

Per row: the group of the internals nearest the given px; c = temporal.points of its centroid, r = max(group r, reach of its members
from c), s = group threshold, exactly as operator.answer calls Pair.unchanged; reg = temporal.register_exams; Pair(R, Q, reg).group.
Members = recent objects with place within r of c, S >= s, place in the prior breast (Pair.group's selection); traces = prior
objects with S >= -3 carried to the recent frame; matching = scipy maximum_bipartite_matching on the edge matrix of temporal._distinct
(D - max(r_i, r_j) <= RES); its size equals nu in all three rows.
- (a) recent J patch centred on c; red small circles: members at their places (pl['c']); red dashed: their place discs of radius
  RES + r_i (r_i = radius of the body's filled extent, 0 without body); green +: c; magenta paint; yellow target region.
- (b) prior J patch centred on c carried back to the prior image (temporal._rot(c - t, -alpha), then the prior nipple frame to px);
  squares: prior traces in the patch, cyan = matched to a member by the maximum matching, orange = not; solid circles = extent
  radius r_j of bodies; green dashed: the disc of radius r about the carried centre.
- (c) recent nipple frame (x axis oriented as the image): members filled red dots with solid red circles RES + r_i; traces open blue
  squares, traces with a body also a dashed blue circle RES + r_j (an edge exists iff the trace is in a red circle or the member is in
  a blue one, i.e. distance <= RES + max(r_i, r_j)); black segments: edges of the maximum matching; green dashed: D(c, r).

Row 1, w09 (group in the target region, a known lesion already present): centroid px (900, 194), -log10 NFA 1.87, r 2.8 mm, s -1.5;
registration NFA 4.2e-2, alpha -2 deg, |t| 8.8 mm. k 4, nu 4, P_A 1.17e-4, P_B 1, P_e 2.33e-4, P_c 1, n_old 4, n_new 0, n_gone 0
-> dismissed (= LOG). Windows: recent rows 799-1000, cols 93-295; prior rows 980-1182, cols 175-377 (14 mm).
Row 2, w25 (group near px (2100, 1234)): -log10 NFA 3.62, r 2.8 mm, s -1.5; registration NFA 8.4e-3, alpha 1 deg, |t| 4.5 mm.
k 5, nu 5, P_A 7.23e-4, P_B 1, P_e 1.45e-3, P_c 1, n_old 5, n_new 0, n_gone 0 -> dismissed (= LOG). Windows: recent rows
2011-2189, cols 1144-1323; prior rows 2350-2529, cols 1293-1472 (12 mm).
Row 3, w38 (group near px (1855, 2885)): -log10 NFA 0.96, r 1.4 mm, s 1.5; registration NFA 3.7e-10, alpha -7 deg, |t| 6.9 mm.
k 3, nu 1, P_A 0.5, P_B 8.41e-3, P_e 1.68e-2, P_c 1, n_old 3, n_new 0, n_gone 0 -> not dismissed (= LOG; P_e > ALPHA_E = 0.01).
The three members lie inside the extent of one large prior body (all three "old" by matched(), P_B small), but one trace matches one
member only (nu = 1), and P_e = 2 min(P_A, P_B) misses 0.01 by a factor 1.7. Windows: recent rows 1769-1940, cols 2799-2971; prior
rows 1888-2060, cols 2677-2848 (12 mm).
