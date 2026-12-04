# FA1: figures of the front end (field, anamorphosis, top-hat and grains, length contrasts, crossing correction)

Script: `writer/scripts/fig_front1.py [operator_dir] [runs_dir] [data_dir] [out_dir]` (defaults writer/operator, writer/work/runs/final,
data, writer/figs). Every number below is printed in `writer/work/fig_front1.txt`. PNG at 200 dpi, 16 cm wide.
Run on `runs/final` (identical to `runs/final_mixed` per `cmp_final_vs_mixed.txt`).

How the images are obtained. `detect.grains` does not return its intermediate images, so `front()` in the script makes the same calls
with the same arguments, octave by octave: `detect.field`, `detect.breast_mask`, `detect._fit`, `detect.anamorphosis`, grey opening with
`detect.disc(W_SE)`, distance to the edge, band and BIG rim, `morpho.dynamics(W, H1, H0)`, `morpho.diam_open(W, H1, L)`,
`detect.second_fibre`, `detect.down2`. Check against the run (w25 CC_recent): the recomputed grains reproduce the object table exactly:
152/157 objects of octave 0, 117/119 of octave 1, 1/1 of octaves 2 and 3 are matched to a grain with the same W and dyn, and
|T difference| = 0. The rest are not matched because two grains have equal (W, dyn), not because the values differ.
Grains of octave k are drawn at (py + 0.5) 2^k - 0.5 + offset, as in the object table.
Colours of grains (f_tophat, f_length): octave 0 cyan, 1 yellow, 2 light green, 3 magenta; circle radius = 2^k * W_SE/2 px; thick circle
W >= TB = 4, thin circle W < 4. Paint (mc_mask) contours red. Grey images: `gray`, nearest, scale bar in mm.

## f_field.png (field, breast mask, bands, nipple)
- (a) w25 CC_recent (0.07 mm), (b) w11 MLO_recent (0.0652 mm). Whole 4096x3328 array shown as 4x4 block means (display only). Grey
  window = 1st to 99.5th percentile of the breast pixels (a: 335..2618; b: 291..2795).
- Yellow dashed: the field = crop of `detect.field` (a: rows 134:4084, cols 0:1976; b: rows 12:3128, cols 0:1540). Cyan: `detect.breast_mask`.
  Orange: distance to the breast edge = 2 mm (MARGIN_MM). The band that is really cut at octave 0 is MARGIN_MM + W_SE px = 2.35 mm (a) / 2.33 mm (b),
  which you cannot tell apart from 2 mm at this scale. Magenta dashed: 6 mm (operator.D_ZONE, the group zone). Red: region_mask (a: 2 regions, b: 1).
  Green +: nipple from `temporal.nipple(geo['d'] > 0, q)`, as `temporal.frame` does (a: y 1694, x 1960 px; b: y 1967, x 1528; chest side on the left in both).
  The recomputed geo['d'] grid is the same as the run's.
- What shows: (a) the burned-in "LCC" label and the clipped body at the lower left are outside the field and outside the mask. Breast area 248.0 cm2 (a), 174.7 cm2 (b).

## f_noise.png (anamorphosis)
- (a) sigma(g) of `detect.anamorphosis` at octave 0 (the interpolated level-conditional 1.4826 MAD of the DoG(1,2) band), drawn over the
  range of its class centres. Six images, legend in the lower right: w25 CC_recent (0.07), w11 MLO_recent (0.0652), w14 CC_recent (0.0652),
  w21 MLO_recent (0.07), w10 CC_prior (0.0652), w03 MLO_prior (0.07). max/min of sigma over the class centres: 3.18, 3.25, 8.87, 4.74, 2.89, 3.45.
  sigma rises from 5.5-21.5 grey levels at the lowest class to 45-62 at its maximum. In 4 of the 6 it peaks at g ~ 1700-2000 and then
  falls again; w25 CC_recent and w10 CC_prior still rise at their highest class.
- (b) I (raw, octave 0) and (c) J, w25 CC_recent, a 20 mm (286 px) patch, full-array rows 2078:2364, cols 1440:1726. The patch is picked
  automatically: on a 2.5 mm grid, among patches lying >= 6 mm inside the mask, the one with the largest q95/q05 of sigma(G8*I) (3.07;
  sigma 14.9 to 45.8 grey levels across the patch). Window = median +- 4 x (1.4826 MAD of the patch values): I 814 +- 4 x 544; J 47.0 +- 4 x 20.9.
  J = Phi(G1*I) is also smoothed by G1.
- (d) w25 CC_recent: 1.4826 MAD per 5 mm block (71 px), from `m_noise.block_rs` / `block_red` (imported). Blocks kept: >= 2 mm inside the
  mask and no paint (905 blocks; grey = the other blocks). Left: H = G1*I - G2*I (the band that the operator's sigma is computed from).
  Right: H_J = J - G_sqrt3*J. Each is divided by its own median block scale (H 33.1 grey levels, H_J 1.006 noise units), so both share
  one log colour scale, 0.5..2 (viridis). Black line: mask contour.
  q95/q05 of the block scales: H 2.45 -> H_J 1.33. max/min: 4.11 -> 2.35. Robust scale of H_J over the 30-px-eroded breast: 1.012.
  Before equalisation the low scales lie in the dark (fatty) periphery and the nipple side; after it the map is nearly flat.

## f_tophat.png (thin top-hat and grains)
- w25 CC_recent, the upper (cranial) target region, 12 mm window (172 px), full-array rows 1859:2031, cols 804:976, centre (1945, 890),
  inside the target region. I chose it as the place with the most painted strokes inside a target region (36 strokes, 8-connected
  components of mc_mask, areas 1..98 px, median 22). w14 has only 3-7 painted strokes per region, so it was not used.
- (a) J octave 0 (window 40.1..79.7). (b) W octave 0 = J - opening(J, disc 5 px), band set to 0. (c) W octave 1, same field of view
  (octave-1 pixels are 2x2). Colour scale 0..10 noise units for (b) and (c).
  (d) J (window 40.1..79.7 + 0.2 x range, i.e. slightly darker, so the circles read) with every grain of the four octaves
  (`morpho.dynamics(W, H1 = 1.5, H0 = 2.5)` outside the band) and the paint contours.
- Grains in the window: octave 0: 193 (72 with W >= 4; 30 on paint, i.e. peak within 2 px of mc_mask, 28 of these with W >= 4; 25 are object
  representatives in the run table). Octave 1: 44 (22; 14 on paint; 0 objects). Octave 2: 7 (5; 3; 0). Octave 3: 3 (3; 1; 0).
  H1 = 1.5, H0 = 2.5, W_SE = 5 px, TB = 4.

## f_length.png (length contrasts)
- w25 CC_recent, 12 mm window (172 px), full-array rows 2014:2186, cols 1099:1271, centre (2100, 1185): a vessel running from the top left
  to two painted calcification pairs at (2105, 1216) and (2126, 1246). How I chose it: no object of the saved tables has W large and
  T30 small (every object has T30 >= 4.26, because an object needs S >= SMIN). Note also that T8 <= T15 <= T30 always holds, so
  "T8 high, T30 low" cannot occur. So I searched the recomputed grain table of the same front end instead: octave-0 grains with W >= 6,
  T30 <= 1, off paint, within 3 mm of an object on paint with T30 >= 6. The best place had 4 such vessel grains near 2 painted objects.
- (a) J. (b) W octave 0. (c)-(e) W' - gamma_L(W'), W' = W 1[W >= 1.5], gamma_L = `morpho.diam_open(W, H1, L)` exactly as detect.grains
  calls it, L = 8, 15, 30 px. Grey scale 0..10 for (b)-(e). (f) J (slightly darker window) with the grains of octaves 0 and 1, paint
  contours, and T30 labels. White labels: T30 from the object table. Yellow labels: recomputed T30 (same functions, after the crossing
  correction) for octave-0 grains with W >= 6 that are no object representative. One such grain lies within 5 px of the border and is not labelled.
- Numbers. Painted objects: T30 18.25 (W 18.25), 15.60 (15.60), 13.55 (13.55), 7.05 (11.43). Non-painted objects next to them:
  T30 8.26 (W 11.52, octave 0), 7.75 (W 12.81, octave 1) and 8.82 (W 8.82, octave 1). Vessel grains (W 6.8-11.2): T30 0.00, 0.00, 0.16, 0.00,
  0.00, 1.42, 0.80. Share of the window pixels with W' >= 1.5 whose residue is < 1: L = 8: 0.49, 15: 0.24, 30: 0.13. The vessel is
  gone from the residue at every L, while the calcifications keep their full W at L = 15 and 30 (T8 is lower: 9.76, 10.57, 5.07).
- The crossing correction also lowered the T30 of objects next to the vessel: 9.89 -> 8.26, 9.24 -> 7.05 (on paint),
  and 10.28 -> 7.75 at octave 1.

## f_crossing.png (crossing correction, detect.second_fibre)
- w25 CC_recent, octave-0 grain at (2211, 1464), W 8.10, not on paint, not in a target region, no object row in the run table.
  It sits on a branching/crossing point of three vessel segments. 5 mm window, full-array rows 2175:2247, cols 1428:1500.
- (a) J. (b) W. (c) gamma_15 (`morpho.diam_open(W, 1.5, 15)`); 15 is the L with the largest drop. Grey 0..10. The grain is circled
  in cyan. (d) W zoomed to 2 mm. The ring is drawn at radii 4, 5, 6 px and 24 directions (`detect._RING`, `_ANG`); each yellow dot has
  area proportional to (gamma_L/W)^2 at that ring point. Lines: arm 1 cyan, arm 2 green, l3 red (L = 15). The arms are found with the
  expressions of `detect.second_fibre`, re-evaluated in `ring_arms()`; the l3 found there equals second_fibre's output for all three L.
- T before -> after (l3): L = 8: 3.16 -> 0.00 (3.92). L = 15: 3.67 -> 0.00 (3.92). L = 30: 4.70 -> 1.29 (3.40).
  Angles at L = 8 and 15: arm 1 75 deg, arm 2 315 deg, l3 210 deg (image x axis = 0, y down = 90). At L = 30: arm 1 75, arm 2 210, l3 105.
- How it was found, and what this says about the correction (w25 CC_recent only; not measured on other images). The largest drops
  of T in the image come from grains lying on a single vessel, not on crossings. Octave 0: 220 grains with W >= 4 lose >= 3 at some L.
  For 218 of them the l3 direction lies 30-45 deg from arm 1 or arm 2, i.e. the same vessel read again beside the arm, since at 4-6 px
  directions 15-30 deg apart are 1-3 px apart. Only 2 have a third arm >= 60 deg from both arms; the one shown is one of them.
  Octave 1: 187, of which 6 have a third arm. The largest drop in octave 0 (T30 7.6 -> 0 at (917, 1167); another example at
  (2750, 1272): T30 5.1 -> 0, l3 at 105 deg next to arm 1 at 75 deg) is on a straight vessel. So I found no grain on a crossing whose T
  changes by "a large amount" (more than 4); the third-arm case shown changes by 3.2-3.7 and takes T30 from above T0 = 4 to below it.

## Not done / caveats
- f_length (f): the yellow labels are not from the saved tables, because grains below the object criteria are not saved. They are
  recomputed by the same functions; for the objects the values agree exactly.
- The (d) map of f_noise is normalised by each map's median block scale; H (grey levels) and H_J (noise units) have different units.
