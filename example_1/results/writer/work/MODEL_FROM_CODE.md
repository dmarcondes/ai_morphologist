# The operator read from its code (Step 1)

Written from `lab/operators/final/*.py` (hash of the delivered directory in `lab/organiser_runs/round_2/README.md`) and from the
training images, before reading any report of the lab. "px" is the pixel of the image (0.07 mm for 122 of 152 images, 0.0652 mm for 30);
"octave k" is the image averaged 2x2 k times. File and line are given for each constant. Where I write "the model that makes this step
right" it is the model I infer; the lab's own model is compared with it in `AGAINST_LAB.md`.

## 0. Data seen

152 images, uint16, 12 bit (0..4095), 4096x3328 (146), 3328x2560 (6), 4084x3328 (2). The images are processed-for-presentation
mammograms: dense tissue bright, air at a constant low value (mode of the histogram below 1000: 0 to 54), a burned-in view label in the
air, the pectoral muscle and sometimes a clipped (>= 4000) band at the chest side. 39 target regions on 37 recent images (19 women);
equivalent diameter 8 to 24 mm (median 16.7). 589 painted calcifications on the recent images (241 inside target regions), 415 on
the prior ones. The number of painted calcifications inside a target region, per image with a region, runs from 1 to 33; 7 images have
only 1 or 2 (`scripts/data_overview.py`).

## 1. Chain

`run(unit)` (operator.py:153) calls `analyse` on each of the four images, then `answer` once per exam (prior, recent) with the time
rules and once without (for the calcification scores), then draws discs.

### 1.1 Field and breast (detect.py:34-81)

- `field`: air value = mode of the histogram of the 1/64 subsample below grey 1000. Tissue pixel: air+40 < a < 4090. Saturated: a >= 4090.
  A border row/column is dead when fewer than 0.5 % of its pixels are tissue or saturated pixels outnumber tissue ones. The image is
  cropped to the live rows/columns.
- `breast_mask`: {5x5 mean > air+40}, minus connected sets of clipped pixels (>= `L_SAT` = 4000) that touch the border of the field and
  whose bounding box is >= `BODY_MAX_MM` = 5 mm long; largest 4-connected component at half resolution; holes smaller than
  `HOLE_MM2` = 1 mm2 filled.
- Model that makes it right: the breast is the one large connected set brighter than air; air is flat; anything clipped and attached to
  the border is not tissue (label, thorax, compression paddle).

### 1.2 Noise equalisation ("anamorphosis", detect.py:84-118)

Per octave: S = G_1 * c (Gaussian, sigma 1 px), level = G_8 * c, band H = G_1*c - G_2*c. On the breast eroded by 30/2^k px (at least 4),
the level is cut in 24 quantile classes; sigma(class) = 1.4826 MAD of H in the class. sigma(g) is interpolated linearly in g (constant
outside the class centres), Phi(g) = sum_{g' < g} 1/sigma(g'), J = Phi(S).
- Computes: a monotone grey-level transform after which the robust scale of the fine band is about 1 at every level.
- Model: the fine band of normal tissue (noise plus fine texture) has a scale that depends on the local grey level only,
  sigma(g); then by the delta method Phi(S) has unit fine-band scale. "Noise unit" in everything that follows = one robust sd of the
  DoG(1,2) band at that grey level, at that octave. It is not the sd of S itself (for white noise the DoG(1,2) band has 0.67 of the sd
  of G_1 * n).
- Constants: 1, 2, 8 px (Gaussians), 24 classes, erosion 30 px, subsamplings 17 and 3, minimum 200 samples per class, floor 1e-3.

### 1.3 Thin top-hat and grains (detect.py:155-204, morpho.py:92-142)

Per octave k = 0..3 (`N_OCT` = 4): W = J - opening(J, disc of diameter `W_SE` = 5 px, 21 pixels): what is thinner than 5 px of the octave
(0.35, 0.7, 1.4, 2.8 mm at 0.07 mm). The opening is flat, so it commutes with Phi: W = Phi(S) - Phi(opening S).
Excluded band: distance to the breast edge < `MARGIN_MM` + 5*2^k*px (2 mm + one structuring element), and 5 px at the borders of the crop.
W = 0 in the band; the rim of the band is set to `BIG` = 1e4 (`ATTACH`): a structure that continues into the band is attached to an
infinitely high, long structure.
Grains = regional maxima of W 1[W >= `H1` = 1.5] (8-connectivity) with dynamics >= `H0` = 2.5 (dynamics: peak minus the highest saddle
to a higher maximum; `morpho.dynamics`, union-find by decreasing level).
- Model: a calcification is an additive positive object thinner than the structuring element on a background that the opening
  reproduces (smooth at that scale); noise maxima have small dynamics.

### 1.4 Length contrasts T_8, T_15, T_30 (detect.py:190-194, morpho.py:27-89)

For L in `LS` = (8, 15, 30) px of the octave: gamma_L(W)(p) = sup{v >= H1 : the 8-connected component of {W >= v} holding p has Feret
extent >= L} (extent = max over the 4 directions 0, 45, 90, 135 degrees; 0 when there is no such v). T_L = W(peak) - gamma_L(peak).
It is the height of the grain above the level at which it becomes part of something at least L long. A grain on a fibre or a vessel
wall has a small T_L; an isolated grain has T_L = W.
`second_fibre` (`CROSS`): for the grains with W >= `TB` = 4, on rings of radius 4, 5, 6 px around the peak, in 24 directions, read
gamma_L; arm 1 = largest value, arm 2 = largest at >= 60 degrees from arm 1, l3 = largest value at >= 30 degrees from both;
T_L <- max(T_L - l3, 0).
- Model: attenuations add; where two linear structures of heights a >= b cross, W = a + b and gamma_L = a, so the crossing gets
  T_L = b without being calcium; l3 estimates b from the third arm.

### 1.5 Dead code in the delivered chain

`morpho.bodies` (half-contrast bodies; columns barea, bext, leak, h0..h3), `particles.particles`, `particles.merge_octaves`,
`particles.evidence`, `DELTA_COARSE`, `S_OBJ` (= ln 12, with a comment that it equals `operator.MC_THRESHOLD`, which is ln 7),
`groups.C2` and the 'cox' null, `temporal.nipple_deepest`, `temporal.occupied` in `Pair.group` when ONE_TO_ONE, `body.select` with ext = 2,
`body.hollow` outputs rim/hole/pass/pit (only lc is used). `morpho.bodies` is computed for every image and its result is never used by
`objects`, `groups`, `temporal` or `views`.

### 1.6 Bodies (body.py)

Seeds: for every grain with W >= TB (all four octaves), the brightest pixel of J (octave 0) within +-2^k px of the grain.
Chain of a seed: priority flood from the seed (8-connectivity) up to 1.5 * pi (2.5 mm)^2 pixels: the nested components C(t) of {J >= t}
holding the seed, with area A and 4-neighbour perimeter L4 after each pixel.
Rings: areas A_0 = 1, A_{j+1} = A_j + max(2, L4/2). Sharpness of a ring G_j = dt * (pi/4) * mean L4 / dA.
- Computes (coarea): level drop per pixel of normal displacement = harmonic mean of |grad J| on the level lines of the ring,
  if (pi/4) L4 is the length of the level line.
G* = max over rings inside area pi (2.5 mm)^2. Edge = run of rings with G >= G*/2. Height h = level drop over the edge / 0.761.
Null per image: N chains with G* >= `G0` = 3, exponential excess of scale b = median excess / ln 2 (>= 0.25; 0.5 if N < 30).
S_G = (G* - G0)/b - ln N. A body exists when S_G >= 0 (gmin = G0 + b ln N).
`select` phase 1: seeds by decreasing G*; a seed inside an accepted body is skipped; its chain stops where it would enter an accepted body
(then it is requeued with the lower sharpness); the body = the largest whole component of the chain not larger than the middle area of
the sharpest ring, with holes filled.
Phase 2 (`EXTENT` = 1): extent of a body = the outermost set of its unstopped chain, larger than the body, at a ring with G >= gmin and
area <= pi (2.5 mm)^2. Seeds and other bodies inside the extent that are "not resolved" (the level at which the chain reaches them is
above the half height of the lower of the two over the base of the extent) are merged into the object ("main" body).
`lc` (lucent-centred): the centroid of the filled extent lies in a hole of the half-height set of the extent.
- Model: a calcified body of any size is a set with a border as sharp as the detector blur allows (profile h Phi(x/s) across it, maximal
  gradient h/(s sqrt(2 pi))), whereas tissue bumps have borders as wide as themselves. Sharpness is tested against the image's own chains.

### 1.7 Score of a grain, objects (particles.py)

Cell = (octave k in 0..3, length j in 0..2). In a cell: N = number of grains with T_L >= `T0` = 4; b_image = median excess / ln 2
(>= 0.25); shrunk: ln b = w ln b_image + (1 - w) ln b0, w = tau^2/(tau^2 + 1.44^2/N), (b0, tau) = `B_PRIOR[cell]` (12 pairs, "from the
76 priors"). Tail: ln G_cell(x), x = (T - T0)/b, a table at step 0.5 (`G_SHAPE`, 6 cells: octaves 0-1; "pooled over the 76 prior
images, grains away from paint and not held by a body"), linear beyond the table, and ln G = -x for x <= 0 (so G > 1 below T0).
S_cell = -ln(N G_cell(x)); S = max over the three lengths. Octaves 2-3: S = -inf (`COARSE` = 'body').
- Computes: minus the log of the expected number of tissue grains of the cell at least as contrasted, if the tissue grains of the image
  have the tail G_cell with scale b.
Objects (`objects`): (i) each main body holding at least one grain with W >= TB: place = the body's seed; score max(S_G of its bodies,
S of its grains of octaves 0-1); (ii) grains of octaves 0-1 with W >= TB, in no body, S >= `SMIN` = -4, resolved (dynamics >= W/2),
one per seed. `N_CELLS` = 7 families (6 cells + the sharpness); an object is a calcification when S >= ln 7 (`MC_THRESHOLD`).

### 1.8 Groups (groups.py, operator.py:47-62)

Points: objects with S >= `S_GROUP` = -3 at >= `D_ZONE` = 6 mm from the breast edge. Zone Z = cells of the 16-px grid at >= 6 mm from the
edge. For each threshold s in `THS` = -3, -1.5, ..., 12 (11), each radius r in `RADII` = 1, 1.4, 2, 2.8, 4, 5.6, 8 mm (7), each point c
with score >= s: k = number of points with score >= s in D(c, r) (c included), k >= `KMIN` = 3.
P_g = P(Bin(n(s) - 1, |D n Z|/|Z|) >= k - 1) (|D n Z|/|Z| capped at 0.5); P_l = P(Bin(m - 1, |D(c,r) n Z| / |D(c,R) n Z|) >= k - 1), m = number
of points >= s in D(c, R), R = `RLOC` = 20 mm. NFA = n(s) * 7 * 11 * max(P_g, P_l). Score of a group = -log10 NFA.
Greedy: the best disc with NFA < 1 becomes a group (centre = centroid of its members; not created if within `SUP` = 15 mm of an earlier
one); points within max(`CLEAR` = 10 mm, r) of the centroid are removed; repeat.
`members`: calcifications of a group = its points with score >= t, t = lowest threshold >= s at which the background expected in the
disc, estimated outside the disc (globally and within 20 mm), is <= `MU_MAX` = 1.
- Model: tissue objects of score >= s are a Poisson (binomial) process, uniform on Z (global) or uniform within 20 mm (local);
  calcifications of one process cluster within a few mm.

### 1.9 Time (temporal.py, operator.py:91-124, 140-149)

Nipple frame: chest side = the vertical border with more breast; nipple = apex of the most prominent bulge of the depth profile;
coordinates (y - y_nipple, depth from the nipple) in mm.
Registration of the recent and prior image of a view: landmarks = objects with S >= level (levels ln 7, 0, -1.5), thinned to a hard core
of 2 `RES` = 4 mm; search over rotations about the nipple (-20..20 degrees, step 1) and shifts (|t| < 15 mm, 1 mm histogram, 3x3 box
maximum, refined by the median); m = recent landmarks with a prior landmark within `RES` = 2 mm.
NFA_reg = 3 * N_T * P(Bin(n_r, p) >= m), p = 1 - exp(-n_q pi RES^2 / area), N_T = (2*15/2)^2 * 41 = 9225.
If NFA_reg <= `EPS_GROUP` = 1: for each recent group, in the disc of its reach around its centroid, at its threshold s:
  n_old = members with their own trace (prior object with S >= -3, one-to-one, within RES beyond the radii),
  P_e = P(Poisson-binomial(p_i) >= n_old), p_i = 1 - exp(-lam pi (RES + r_i)^2), lam = larger of the global and 20-mm densities of prior traces;
  n_new = k - n_old, n_gone = prior objects of the disc without a recent trace, pi = (u_R + 0.5)/(u_R + u_Q + 1) from the unmatched objects
  outside the disc, P_c = P(Bin(n_new + n_gone, pi) >= n_new).
  The group is dismissed ("unchanged") when P_e <= `ALPHA_E` = 0.01 and P_c > 0.5.
If the exams do not register (NFA_reg > 1): the two "frame rules": `stable` (a prior group within `TOL_T` = 15 mm in the nipple frame with
score >= the recent group's score) and `old` (all members matched to prior objects within `RHO` = 1 mm under one shift <= 15 mm, with
NFA_match <= 1, and mean score increase z = dS sqrt(k)/`SD_S` < 1.645, SD_S = 3.9).
New body (NFA_reg <= `EPS_NEW` = 0.01): a recent object with S >= ln 7 and a body (filled extent) >= `A_NEW` = 1 mm2, inside the prior
breast, not lucent-centred, with no prior trace at its place, and no prior body of like size (factor `FAC` = 3) within 15 mm that is not
itself matched to another recent body: it is an answer region by itself with score -log10(nt * `Q_NEW` / (E_NEW/2)), nt = number of
bodies tested in the image, Q_NEW = 1.5/65. The score is >= 0 iff nt <= 10. Not created within 15 mm of an answer group.
- Model: benign calcium is stable between exams; the prior exam holds no suspicious group; new or increased calcium is suspicious;
  the two exams of a view differ by a rotation about the nipple and a shift, to within 2 mm on objects.

### 1.10 Two views and the final score (views.py, operator.py:125-139)

Single view: final = score - log10(2/`E_SINGLE`) = score - log10 4 (two images in the exam).
Pair: groups A (one view) and B (the other), nipple distances within `TOL_V` = 20 mm, f = larger of the two fractions of the zone of the
other image in the band; score_pair = a + b - log10 f - log10(1 + (a+b) ln 10) - log10(1/`E_PAIR`); most significant pair first, one to
one. final = max(single, pair). Answer iff final >= 0 (`REGION_THRESHOLD`).
- Model: under the null the two views are independent; a real group is at the same distance from the nipple in CC and MLO within 20 mm.

### 1.11 Output

`mc`: every object, score S; members (`cal`) of the groups answered without the time rules get max(S, ln 7 - ln mu1). `mc_threshold` = ln 7.
`region_labels`: one disc per answer region, centred on the centroid of the group, radius = reach of its members (>= `RHO_MIN` = 2 mm),
limited to half the distance to the nearest other region minus 1 px and to the image. Regions are also answered on the prior images
(without time rule); they are not counted.

## 2. Constants and where the code says they come from

| constant | value | file | source stated in the code | kind |
|---|---|---|---|---|
| air margin | 40 grey levels | detect.py:39,63 | none | convention |
| saturation in `field` | 4090 | detect.py:38 | none | convention (full scale 4095) |
| L_SAT | 4000 | detect.py:21 | "grey level from which the detector is clipped" | to check on data |
| dead-row share | 0.5 % | detect.py:42 | none | convention |
| HOLE_MM2 | 1 mm2 | detect.py:23 | "smaller are noise, larger are air" | convention |
| BODY_MAX_MM | 5 mm | detect.py:22 | "largest calcified body of the model" | model parameter |
| Gaussians 1, 2, 8 px; 24 classes; erosion 30 | | detect.py:84-118 | none | estimator design |
| N_OCT | 4 | detect.py:9 | scales | design |
| W_SE | 5 px | detect.py:10 | thickness of the thin opening | model parameter |
| H1, H0 | 1.5, 2.5 noise units | detect.py:11-12 | floor, minimal dynamics | to check |
| MARGIN_MM | 2 mm | detect.py:13 | skin band | to check |
| LS | 8, 15, 30 px | detect.py:14 | lengths | design |
| TB | 4 | detect.py:15 | = T0: only grains that can score | derived |
| ring 4,5,6 px; 60, 30 degrees | | detect.py:135-152 | K15 | design |
| G0 | 3 | body.py:364 | floor of the sharpness tail | to check |
| 0.761 | | body.py:97 | Gaussian edge: checked, 2 Phi(sqrt(2 ln 2)) - 1 = 0.7610 | derived |
| pi/4 | | body.py:18 | Crofton | derived (to check: see AGAINST_LAB) |
| T0 | 4 | particles.py:19 | none | to check |
| SMIN | -4 | particles.py:20 | none | convention |
| B_PRIOR | 12 x (b0, tau) | particles.py:27 | "from the 76 priors (k21_front.py x1)" | estimated on training images |
| G_SHAPE | 6 tables | particles.py:35 | "pooled over the 76 prior images, away from paint" | estimated on training images, uses the paint |
| N_CELLS | 7 | operator.py:28 | count of test families | derived |
| S_GROUP | -3 | operator.py:35 | lowest threshold of THS | derived |
| D_ZONE | 6 mm | operator.py:36 | peripheral band | to check |
| RADII, THS, KMIN, RLOC | | groups.py:20-23 | none | design |
| SUP, CLEAR | 15, 10 mm | groups.py:24 | none | to check |
| E_SINGLE, E_PAIR, E_NEW | 0.5 each | operator.py:30-39 | allowances of false alarms | convention |
| MU_MAX | 1 | operator.py:32 | one background object expected | convention |
| RHO_MIN | 2 mm | operator.py:38 | drawing | convention |
| TOL_T | 15 mm | temporal.py:39 | "= groups.SUP"; "84 % within 15 mm" | measured on training |
| RHO | 1 mm | temporal.py:40 | residual after the shift | to check |
| SD_S, Z_INC | 3.9, 1.645 | temporal.py:41-42 | time14.py; 5 % level | measured; convention |
| RES | 2 mm | temporal.py:147 | k9_measure.py | measured |
| T_MAX, A_MAX | 15 mm, 20 degrees | temporal.py:148-149 | "measured: up to 15" | measured |
| LEVELS | ln 7, 0, -1.5 | temporal.py:198 | none | design |
| S_TRACE | -3 | temporal.py:199 | lowest score of the group tests | derived |
| ALPHA_E | 0.01 | temporal.py:200 | level | convention |
| A_NEW | 1 mm2 | temporal.py:201 | "false-new rate of the smaller ones measured 2/10 and 2/12" | chosen on training data with targets? to check |
| FAC | 3 | temporal.py:202 | k9_size.py | measured |
| EPS_GROUP, EPS_NEW | 1, 0.01 | temporal.py:203-204 | none / k10_new.py | to check |
| Q_NEW | 1.5/65 | temporal.py:206 | "1 of 64 (forward outside target regions and reversed)" | measured with the targets |
| TOL_V | 20 mm | views.py:15 | "8.6 mm in median, 82 % within 20 mm" (of targets) | measured with the targets |

## 3. Points to settle (my reading, before the lab's account)

1. Registration null: with landmarks thinned to a hard core of 2 RES the discs of radius RES around the prior landmarks are disjoint,
   so the covered fraction is n_q pi RES^2/area, larger than the 1 - exp(-n_q pi RES^2/area) used: the binomial p is too small.
   The number of tests N_T is a count on a grid, while the shift is refined on the data. Is NFA_reg a bound? Measure on unrelated pairs.
2. The score below T0 uses ln G = -x > 0: an "expected number" above N. Grains with T_L < T0 can enter the group tests in images where N is small.
3. Perimeter: (pi/4) * (4-neighbour edge count) as the length of a level line. For a digital disc L4 = 8 r = (4/pi)(2 pi r): right on average
   over orientations; check on small sets.
4. S_G: exponential null fitted on the same chains that contain the calcium; b = 0.5 when N < 30.
5. "7 families": the sharpness family tests chains of all octaves' seeds; the 6 cells each have their own N. S >= ln 7 gives
   at most one expected false object per image only if the tails are right; G_SHAPE was estimated on the same 38 women.
6. Pair test: f is an area fraction, the tests are centred on points; (1 - ln tau) factor: check the formula and the clipping of
   scores at 0.
7. `unchanged`: tie rule, pi estimated outside the disc; `P_e` with lam the larger of two densities.
8. New body: Q_NEW measured on the training women with their targets; nt <= 10 is the effective rule.
9. Dead code and stale constants (S_OBJ = ln 12; comment "ln 12" in operator.py:176).
10. The operator answers regions on prior images; harmless for the errors.
11. `draw`: the centroid of the drawn disc is the centroid of the group only if the disc is not clipped by a neighbour's label.
12. `breast_mask` keeps the largest component at half resolution of the 5x5 mean: the view label in air is another component (dropped).
