# The operator read from its code (step 1)

Written from `lab/operators/final/model.py` and `operator.py` and from the training frames, before reading any report of
the lab. "Code" line numbers refer to `lab/operators/final/model.py`. Measurements quoted here come from
`writer/scripts/s01`–`s07`.

## 0. What the data look like (my own look)

- 217 frames, all January; f0001–f0075 morning, f0076–f0158 noon, f0159–f0217 afternoon (`s01_dataset_summary.py`).
- Every training `lwir` is rendered in the colour palette. None is grey: the grey branch of `thermal_scalar` is never
  executed on the training data (`s01`, `s05`).
- 1,763 boxes: 399 AP, 1,364 AT. Box sizes (square root of area) go from under 10 px to over 50 px: four heights.
- The thermal image is displaced from the visible one by a few pixels in many frames (seen on the contact sheets).
- My count of the three errors reproduces the organiser's `errors_by_frame.csv` on every frame of rounds 1, 2 and 3
  (`s03_check_counting.py`); the lab's final operator, re-run with intermediates kept, gives the organiser's totals:
  90 AP not found, 61 AT not found, 142 answer points that found no mine (`s04`).

## 1. Pre-processing

| Code | What it computes | Model that makes it right |
|---|---|---|
| `whiten` (l. 91) | Affine map of the colours of the frame to zero mean and identity covariance (mean and covariance on every 9th pixel, ridge 1e-6). | No colour is privileged; only the frame's own colour statistics define "contrast". Makes the visible statistic invariant under invertible affine maps of the colour space (white balance, exposure, channel mixing). |
| `thermal_scalar` (l. 83) | Grey test: mean abs(R−B) < 4 and mean abs(R−G) < 4, then (R+G+B)/3. Otherwise s = R + G + B·clip((G−160)/60, 0, 1). | The display image is palette(v) for a scalar v per pixel; s must be an increasing function of v. On the palette black→purple→red→yellow→white: R rises first (G = 0), then G rises with R saturated, then B rises with R and G saturated. s is then a sum of pieces each non-decreasing along the palette. It is not v: it is an unknown increasing function of v. |

Not in the code: no use of `meta` (month, time of day), no estimate of the height.

## 2. Step 1 of the code: two statistics at every pixel and radius

Radii r_k = 2·1.25^k, k = 0..12 (2 to 29.1 px), in four bands (k 0–2, 3–5, 6–8, 9–12).

**Orientation field** (`orientation_field`, l. 101). For each channel c the Gaussian-derivative gradient at scale σ
(σ_v = 1 for the three whitened colours, σ_t = 2 for the thermal scalar). J = Σ_c ∇c ∇cᵀ, *not smoothed in space*:
with one channel J has rank one. Output (w cos 2θ, w sin 2θ) with (cos 2θ, sin 2θ) = (Jxx−Jyy, 2Jxy)/sqrt((Jxx−Jyy)²+4Jxy²),
θ the principal axis of J (for one channel, the direction of the gradient modulo π), and
w = min(−ln(1 − rank(tr J)), 5), rank = empirical distribution function of tr J over the frame (4096-bin histogram,
linear interpolation).

**Line field** (`line_field`, l. 112), visible only. S = Σ_c H_c² (H_c the Gaussian Hessian of channel c at σ_v);
same double-angle output with θ the principal axis of S (the eigenvector of H with the eigenvalue of largest modulus:
the direction across a thin line), w the capped surprise of tr S.

**Ring alignment** (`ring_alignment`, l. 124). A(x, r) = (1/N) Σ_{y: | |y−x| − r | ≤ h} w(y) cos 2(θ(y) − φ(y−x)),
φ the polar angle of y − x, computed as two FFT correlations with the kernels cos 2φ and sin 2φ on the ring.
Visible: field = orientation + line fields added, h = 0.75. Thermal: orientation field only, h = max(1, 0.15 r).

**Thermal contrast** (l. 149). C(x, r) = | mean of s on the disc |y−x| ≤ r − mean of s on the annulus 1.3r < |y−x| ≤ 2r |.

**Per-radius transform** (`tail_logp`, l. 131). z ↦ −ln(1 − F(z)) with F the empirical distribution of the field at
that radius below its 0.90 quantile, and an exponential tail through the 0.90 and 0.99 quantiles above (linear in z).

V(x, r) = tail_logp(A_vis(·, r)); Th(x, r) = tail_logp(C(·, r)) + tail_logp(A_th(·, r)).

Model that makes this right: a mine is a disc of unknown radius r; on its rim the gradient (or the normal of a thin
line) is radial, so cos 2(θ−φ) = 1 on the ring and A equals the mean weight; in a background whose orientations are
uniform and independent of position the summand has mean zero. The thermal level of the mine differs from that of the
annulus around it, with either sign (absolute value). The frame's own distribution of each field supplies the unit:
each value is replaced by its surprise in that frame.

Boundary: reflection padding of 76 px (l. 143) for every correlation.

## 3. Step 2 of the code: candidates and registration

**Peaks** (`peaks`, `peak_table`). For each band and each statistic: M = max over the radii of the band; local maxima
of M in a 5×5 window; greedy exclusion in decreasing order (no peak inside the disc, of radius max of the two radii,
of a stronger one); at most 400 kept. A candidate = (y, x, r, statistic, band, reading of V, reading of Th). The
reading of a candidate's own statistic is its peak value; the reading of the other statistic is the maximum over the
band's radii and over a (2h+1)² window, h = round(r_mid/3) = 1, 2, 3, 8 px for the four bands.

**Registration** (`registration`, l. 194). One integer vector t per frame, |t| ≤ 10. Steps 3–5 are run on the visible
statistic alone; the objects with candidate log-odds ≥ 0 are kept; t maximises Σ_objects max_{r in band} Th(object + t, r);
ties to the smallest |t|; t = 0 if fewer than 3 such objects or fewer than 5 visible candidates. Then Th is translated:
Th'(x) = Th(x + t), edge padding.

Model: thermal(x + t) shows what visible(x) shows, one t per frame; and the objects the visible image answers are mostly
objects the thermal image answers too. Measured on training (`s04` summary): t = (0,0) in 38 of 217 frames; the rest are
spread up to |t| ≈ 9.

## 4. Step 3 of the code: the law of a list of values

`fit_law(x, k)`: tail level τ = the value of rank ⌈max(40, 0.3 n)⌉ from the top; m values above. The excesses to the power
k are taken exponential with unknown scale; only the r = ⌈0.7 m⌉ smallest are used (type-II censoring: the largest
may be mines); S = total time on test. Predictive survival with the scale integrated out against the prior 1/scale:
P(X > τ + e) = (m/n)(1 + e^k/S)^(−r). Below τ: empirical survival. `apply_law` returns max(predictive, empirical) above τ.
Returns None (evidence 0) for lists of fewer than 5 values or with tied tails.

`fit_law_w`: same with weights (probability of being background), no censoring, k = 1.

**Level 1** (`_level1`): in each band, for each statistic, the law is fitted to the readings of the peaks *of that
statistic* in that band, with k from `tail_shape`, and applied to the readings of every candidate of the band.

**Level 2** (`evidences`): within the band, v = −ln(share of the band's candidates with at least that level-1 value)
below s_ref = 2, and level-1 value plus a constant above (continuous at s_ref in the sense of shares); 0 stays 0.

Model: the readings of background candidates of one statistic and band are i.i.d. with a tail that is exponential
after a power; mines are at most the top 30 % of the tail.

## 5. Step 4 of the code: mixture over candidates (`em`, `mixture`)

Sensors: visible (V) and thermal (Th). Per sensor g and band b, for a background candidate v = 0 with probability
p0 (measured: share of zeros), else v − u_min ~ Exp(1), u_min = −ln(1 − p0). For a mine: with probability q_g(b) it
shows, v − u_min ~ Exp(a_g), else it follows the background law; sensors independent given the class. Likelihood ratio
of a sensor: (1 − q) + q a exp((1 − a)(v − u_min) + u_min) 1{v>0}. Prior probability of "mine" per candidate π_b.
Priors: a_g ~ Gamma, q_g ~ Beta, expected mines in view μ ~ Gamma(1, 0.0867); one mine is worth c = 3.48 candidates, so
all priors are multiplied by c in the updates. Thermal q constrained non-decreasing in the band (PAVA). EM from two
starts, the larger objective kept. Output: candidate log-odds Lc = Σ_g ln LR_g + logit π_b.

Things to check in step 2: whether the update of π_b (l. 329–330) is the maximiser of the stated objective J; whether
J increases along the iterations.

## 6. Step 5 of the code: objects (`objects`, `object_posterior`)

Greedy grouping in decreasing Lc: a candidate whose disc overlaps the extent of an existing object joins the nearest
such object; otherwise it founds one. The extent of an object grows only through members centred inside the founder's
disc with Lc ≥ link = −2. The object sits at its founder, with the founder's Lc as statistic M.

`object_posterior`: z = −ln P0(M ≥ m) under the list law of the frame's objects (k = 1); mixture background z ~ Exp(1)
vs mine (shows w.p. q with z ~ Exp(a), else background), π = μ/m clipped to [1e-6, 0.5], priors `obj_prior_a`,
`obj_prior_q`, `mines`; a second pass refits the list law with each object weighted by its probability of being
background. Fewer than 5 objects: every object gets −20.

Model: two mines do not overlap; one object per mine; the largest candidate log-odds of an object is the object's
statistic; its background law is again read in the frame.

## 7. Step 6 of the code: spacing (`spacing` and helpers)

Anchors = objects with L ≥ 0; main group = the largest connected component of the anchors under "closer than 3 × the
median nearest-neighbour distance" (needs ≥ 4 anchors, unique largest). d0 = median nearest-neighbour distance in the
group; cv = its coefficient of variation. P1 = posterior probability of "pattern" from ln cv: Normal(m, s) under
pattern (two sets of constants by group size < 6 / ≥ 6), Normal from a simulation of n uniform points with hard-core
distance 2·median r under no pattern, likelihood ratio clipped to [1/400, 400], prior 1/2.
ρ = (distance to nearest other anchor)/d0. Under "mine in a pattern": two-lognormal mixture with weights by border class
(distance to the frame border < 0.5 d0, < d0, ≥ d0), separate constants for objects the sensors answer (`ans`) and do
not (`miss`). Under background: ρ of a point uniform in the frame, same border class (grid of 4 px, bins of 0.1).
New log-odds L + ln(P1 e^e + 1 − P1). Objects with new L ≥ 0 that hang with the group become anchors; repeat ≤ 6 times.

Model: the mines of a frame were laid at a regular spacing; the organisers' pattern is a property of the field.

## 8. Answer

Every object is returned with its final log-odds as score; threshold 0 (posterior probability 1/2). On any exception
the answer is empty.

## 9. Constants, as far as the code tells

| Constant | Value | Role | Source visible from the code |
|---|---|---|---|
| radii | 2·1.25^k, k=0..12 | ring radii | geometry: covers 2–29 px; ratio 1.25 and the limits are a choice |
| bands | (0,3),(3,6),(6,9),(9,13) | groups of radii | choice |
| sigma_v, sigma_t | 1, 2 px | derivative scales | comment: visible resolution; native thermal sample spacing — to check on data |
| w_cap | 5 nats | cap of pixel weight | choice (no source in code) |
| ring_hw, ring_hw_t | 0.75; max(1, 0.15 r) | ring half-widths | choice |
| annulus | 1.3 r – 2 r | surround of contrast | choice |
| q_tail | 0.90, 0.99 | quantiles of the tail transform | choice |
| peak_max | 400 | peaks per list | choice |
| window 5×5 of local maxima | — | peak definition | hard-coded, not in PARAMS |
| reading window h = r_mid/3 | 1, 2, 3, 8 px | cross-statistic reading | hard-coded |
| register.smax, min_answers | 10 px, 3 | offset search | choice — to check against the measured offsets |
| grey test thresholds | 4, 4 | choose rendering | hard-coded; never exercised on training data |
| palette constants | 160, 60 | where B joins the scalar | hard-coded; to check against the palette |
| tail_frac, tail_min, tail_keep | 0.30, 40, 0.70 | tail of a list, censoring | choice |
| tail_shape | 8 numbers 1.01–1.11 | power of the excess | labelled "E" — fitted on the frames; to check |
| s_ref | 2 | switch empirical/predictive in level 2 | choice |
| prior_a, prior_q | Gamma, Beta parameters, 4 decimals | priors across frames | labelled E: can only come from fits that use the targets |
| q_by_band | (False, True) | thermal q monotone in band | choice |
| unit_c | 3.48 | candidates per mine | labelled E: needs the targets |
| mines | Gamma(1, 0.0867) | prior of the number of mines in view (mean 11.5) | labelled E: needs the targets. Mean boxes per training frame is 1763/217 = 8.1, not 11.5: to check |
| band_smooth, max_iter, tol | 0.25, 300, 1e-4 | EM | choice |
| clips: a ≤ 1, q in [0.02, 0.999], π ≤ 0.3 (candidates), π ≤ 0.5 (objects) | — | EM | hard-coded |
| link | −2 | growth of an object's extent | choice |
| obj_prior_a, obj_prior_q | Gamma, Beta | object mixture | labelled E: needs the targets |
| object count minimum 5; score −20 | — | degenerate frames | hard-coded |
| spacing.min_anchors, link, grid, bin, max_iter | 4, 3, 4, 0.1, 6 | spacing step | choice |
| spacing.pattern m, s, split, prior, cap | 4 numbers; 6; 0.5; 400 | law of ln cv on a pattern | labelled E: needs the targets |
| spacing.ans, spacing.miss | 5 + 3 numbers each | laws of ρ for mines | labelled E: needs the targets |
| null simulation: 400 draws, seed 1000n + h, hard core 2·median r | — | law of ln cv without pattern | hard-coded |
| threshold | 0 | posterior 1/2 | Bayes rule under equal costs |

Every constant labelled E has four or more decimals and no source in the code: its origin can only be established
from the lab's scripts (step 2).

## 10. First measurements on the lab's final operator (my run, `writer/work/run_lab_final/`)

Stage at which each of the 1,763 targets is lost (`s06_anatomy.py`): found by the sensors 1,543; found only through
the spacing law 69; "silent" (an object is founded in the box but its final log-odds is negative) 141; demoted by the
spacing law (sensor log-odds ≥ 0, final < 0) 6; absorbed by an object founded outside the box 4; no candidate at all 0.
Answer points that found no mine: 142, of which 141 are more than 10 px from every box; 87 are objects the sensors
answer and 54 are admitted by the spacing law. Pattern probability: no main group in 28 frames; median P1 = 0.89.

## 11. Questions the code raises (to settle in step 2)

1. Is s increasing along the palette, and how far is it from the camera's scaled value?
2. Were the boxes drawn on the visible or on the thermal image, and is the registration vector right?
3. Do the frame's own lists follow the tail law (exponential after a power), with the stated shapes?
4. Is the background evidence Exp(1) and are the two sensors independent given the class?
5. Are the "E" constants estimated without choosing them by the error count? Leave-one-session-out?
6. Is the EM a monotone ascent on the stated objective?
7. Does the spacing law describe the field (and will it describe the May flights)? It adds 69 found mines and 54 false points.
8. What does the operator do on a grey `lwir`? On a frame without mines? On a frame cut by the border?
