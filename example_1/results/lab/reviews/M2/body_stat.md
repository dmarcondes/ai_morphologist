# Body statistics of the final operator (Reviewer M, round 2): the sharpness tail and the edge width

Scripts (run from the lab root, `PYTHONDONTWRITEBYTECODE=1`):
`reviews/M2/bs_extract.py` (cache -> `/tmp/M2/bs_cache.pkl`), `reviews/M2/bs_heights.py k K` (edge height h of all chains on a subset -> `/tmp/M2/bs_h_k.pkl`),
`reviews/M2/bs_analyse.py` (all tables below; raw output `/tmp/M2/bs_tables.md`). Nothing in the lab was modified.

## Definitions and column mapping

- **Source.** The lab's cache of the final front end, `work/r2/gr_x1/<w>.pkl` (152 images). `operators/final/body.py` and `detect.py` are byte-identical
  to `operators/r2/` (which produced the cache); `operator.py`, `particles.py`, `temporal.py` differ between the two, but none of them is used here
  (objlib / `particles.objects` were not needed: body seeds are read from the body table directly).
- **Chains and G\*.** `detect.grains` calls `body.bodies` on the grains with `W >= TB = 4` and writes the returned `G[inv]` (first-pass sharpness of the
  seed's chain) into grain column **`'G'`** (index 18) and the seed into **`'sy'`, `'sx'`** (indices 20, 21; full-image pixels). Grains sharing a seed
  share a chain, so **a chain = a unique (sy, sx) among grains with W >= 4**; its G\* = column `'G'` (identical for all grains of the seed: checked).
  Check: `body.tail` applied to these unique G\* reproduces the stored `geo['gfit']` (N, b) exactly on all 152 images (max abs diff 0).
  So G\* of all chains is in the cache; the first-pass **edge height h of all chains is not** (only bodies have h), see Q4 last part.
- **Bodies.** `geo['bodies']`, columns `body.B`: `G` (G\* of the body, after `select`), `h`, `A` (pixels of the set at the sharpest ring; "area" below),
  `S` (= S_G), `e` (= h/G\*; checked equal), `sy, sx` (seed), `main`, `id`. All 1158 body rows have S_G >= 0 (min 0.0039).
- **S_G** of a chain = (G\* - 3)/b - ln N with the image's stored (N, b). Note: chains with S_G >= 0 are not the same as bodies: `select` absorbs seeds
  falling inside an accepted body and re-evaluates stopped chains, so #bodies <= #chains with S_G >= 0.
- **Paint distance** = Euclidean distance (`ndi.distance_transform_edt`) from the seed pixel to `mc_mask` (target keys: `mc_mask`, `region_mask`, `mc`).
  On paint: <= 4 px; off paint: >= 8 px; seeds 4-8 px away are dropped. Image without paint: empty `mc_mask` (distance = inf, all chains off paint).
  (The lab's objlib uses 4 iterations of a 4-connected dilation, i.e. city-block distance <= 4: slightly smaller disc.)
- **Target regions** exist only on recent images of 19 women (w01 02 03 07 08 09 11 14 15 17 18 19 21 23 25 27 28 31 34); no prior image has a region.
  **Design material** = 76 priors + 38 recent images of the other 19 women = **114 images**; chains/bodies with seed in `region_mask` are excluded
  everywhere (there are none in design material). **Target-region bodies** = bodies with seed in `region_mask` on recent images (reported only).
- **Images without paint**: 30, all in design material: all 4 images of w04, w06, w13, w29; priors of w01, w02, w31; w03 CC_prior; w05 CC_recent,
  MLO_recent, CC_prior; w20 MLO_recent; w30 MLO_recent; w32 MLO_recent, MLO_prior.
- **Units.** J is in noise units; G\* in noise units per pixel; e = h/G\* in pixels (octave 0 = image pixel, 0.07 mm, or 0.065238 mm on some images; mm2 uses
  each image's `pixel_size_mm`). d = 2 sqrt(A/pi) px.
- **AUC** = P(score_on > score_off) + P(tie)/2 (Mann-Whitney), on paint = positive. For e the score is -e (small e = calcium, as the model says);
  AUC < 0.5 for e means on-paint bodies have the LARGER edge width. Pooled over images, no clustering correction, no CIs.
- Means +- SE over images: SE = sd/sqrt(number of images).

## Q1. The fit (N, b, gmin), 152 images

| quantity | n | min | Q1 | median | Q3 | max |
|---|---|---|---|---|---|---|
| chains per image (all G\*) | 152 | 1660 | 4380 | 6090 | 7790 | 17600 |
| N (chains with G\* >= 3) | 152 | 208 | 586 | 780 | 976 | 2020 |
| b | 152 | 0.381 | 0.457 | 0.489 | 0.530 | 0.700 |
| gmin = G0 + b ln N | 152 | 5.31 | 6.02 | 6.24 | 6.48 | 8.15 |

Fallback (N < 30, b = 0.5): **0 images**. Floor (b = 0.25): **0 images**; the smallest b is 0.381 (no image has b < 0.30).

## Q2. Is the tail exponential?

Pooled survival of x = (G\* - 3)/b (image's own b) over chains with G\* >= 3; counts = chains with x >= t. (P = 0.5 at t = ln 2 by construction of b.
No fallback or floor image exists, so the "fallback excluded" variant is identical and omitted.)

| t | exp(-t) | design, off paint: P (count) | images without paint: P (count) | design, on paint: P (count) |
|---|---|---|---|---|
| ln 2 | 0.5 | 0.495 (46779) | 0.500 (11825) | 0.970 (1029) |
| 1 | 0.368 | 0.363 (34282) | 0.366 (8660) | 0.958 (1016) |
| 2 | 0.135 | 0.139 (13110) | 0.141 (3341) | 0.921 (977) |
| 3 | 0.0498 | 0.0584 (5521) | 0.0570 (1347) | 0.878 (932) |
| 4 | 0.0183 | 0.0287 (2712) | 0.0264 (623) | 0.846 (898) |
| 5 | 0.00674 | 0.0155 (1468) | 0.0130 (307) | 0.811 (860) |
| 6 | 0.00248 | 0.00865 (818) | 0.00707 (167) | 0.773 (820) |
| 7 | 0.000912 | 0.00552 (522) | 0.00419 (99) | 0.736 (781) |
| 8 | 0.000335 | 0.00370 (350) | 0.00237 (56) | 0.700 (743) |
| 9 | 0.000123 | 0.00278 (263) | 0.00173 (41) | 0.671 (712) |
| 10 | 4.54e-05 | 0.00217 (205) | 0.00140 (33) | 0.641 (680) |
| n (G\* >= 3) | | 94528 (114 images) | 23635 (30 images) | 1061 |

Ratio empirical / exp(-t), design off paint: 1.17 at t = 3, 1.57 at 4, 2.3 at 5, 6.1 at 7, 22.6 at 9, 48 at 10.

Chains per image with S_G >= k (first-pass G\*, image's stored N, b); mean +- SE over images (total in parentheses). Null (exact exponential, all chains of
the image): e^-k per image.

| set | images | S_G >= 0 | S_G >= 1 | S_G >= 2 | S_G >= 4 |
|---|---|---|---|---|---|
| null expectation | | 1 | 0.368 | 0.135 | 0.018 |
| (i) images without paint, all chains | 30 | 3.73 +- 0.66 (112) | 2.23 +- 0.52 (67) | 1.43 +- 0.41 (43) | 1.00 +- 0.37 (30) |
| (ii) design material, off-paint chains | 114 | 5.09 +- 0.40 (580) | 3.33 +- 0.31 (380) | 2.43 +- 0.27 (277) | 1.49 +- 0.20 (170) |
| (ii) same, images with paint only | 84 | 5.57 +- 0.47 (468) | 3.73 +- 0.37 (313) | 2.79 +- 0.33 (234) | 1.67 +- 0.23 (140) |

The same count on accepted bodies (body table) instead of chains:

| set | images | S_G >= 0 | S_G >= 1 | S_G >= 2 | S_G >= 4 |
|---|---|---|---|---|---|
| (i) images without paint, all bodies | 30 | 2.70 +- 0.44 (81) | 1.57 +- 0.34 (47) | 1.03 +- 0.26 (31) | 0.63 +- 0.18 (19) |
| (ii) design material, off-paint bodies | 114 | 3.85 +- 0.27 (439) | 2.63 +- 0.22 (300) | 1.91 +- 0.19 (218) | 1.07 +- 0.12 (122) |

On the 16 images of the four women without any paint (w04, w06, w13, w29; the set of the report's "0.9 bodies per image away from paint", §2.7,
`k1_objects_x1.txt`, which counts objects by the lab's own rules, not reproduced here): chains with S_G >= 0: 1.88 +- 0.50 per image; bodies: 1.69 +- 0.47 per image.

Per image without paint, chains with S_G >= 0: w31 MLO_prior 12, w20 MLO_recent 12, w03 CC_prior 10, w05 MLO_recent 9, w05 CC_recent 9, w06 MLO_prior 6,
w30 MLO_recent 5, w06 MLO_recent 5, w06 CC_recent 5, w02 MLO_prior 5, w01 MLO_prior 5, w01 CC_prior 5, w32 MLO_prior 4, w32 MLO_recent 3, w29 CC_prior 3,
w06 CC_prior 3, w13 MLO_recent 2, w04 CC_prior 2, w31 CC_prior 1, w29 MLO_recent 1, w29 MLO_prior 1, w29 CC_recent 1, w05 CC_prior 1, w04 CC_recent 1,
w02 CC_prior 1, and 0 on w13 MLO_prior, CC_recent, CC_prior, w04 MLO_recent, MLO_prior.

## Q3. G0 = 2.5 and 3.5

N, b refitted with `body.tail(G, g0)` on all chains of each image (as the operator does), S_G' = (G\* - g0)/b' - ln N'.

| G0 | N: median [min, max] | b: median [min, max] | fallback images | floor images |
|---|---|---|---|---|
| 2.5 | 2026 [587, 5873] | 0.527 [0.438, 0.678] | 0 | 0 |
| 3.0 | 779 [208, 2025] | 0.489 [0.381, 0.700] | 0 | 0 |
| 3.5 | 285 [62, 806] | 0.526 [0.343, 0.890] | 0 | 0 |

Under an exact exponential tail b would not depend on G0; it is 0.489 at G0 = 3 and about 0.53 at both 2.5 and 3.5 (median over images).

Chains of design material whose sign of S_G (>= 0 vs < 0) differs from G0 = 3 ("chains" = all chains, including those with G\* < G0):

| G0 | class | chains | S_G >= 0 at G0 = 3 | S_G >= 0 at new G0 | changed sign | + to - | - to + |
|---|---|---|---|---|---|---|---|
| 2.5 | off paint | 753809 | 580 | 478 | 122 | 112 | 10 |
| 2.5 | on paint | 1145 | 796 | 769 | 29 | 28 | 1 |
| 2.5 | all design (incl. 4-8 px) | 755163 | 1381 | 1252 | 151 | 140 | 11 |
| 3.5 | off paint | 753809 | 580 | 485 | 169 | 132 | 37 |
| 3.5 | on paint | 1145 | 796 | 774 | 26 | 24 | 2 |
| 3.5 | all design (incl. 4-8 px) | 755163 | 1381 | 1264 | 195 | 156 | 39 |

All 152 images: 209 (G0 = 2.5) and 299 (G0 = 3.5) chains change sign; 99 and 101 images have at least one change.

Calibration (my addition, not asked): with finite N the median estimate fluctuates, so even an exactly exponential tail changes some signs. Simulation,
20 replicates, seed 0: per design image, round(N e^{0.5/b}) i.i.d. Exp(b) excesses above 2.5 with the image's stored (N, b), refitted exactly as above.

| G0 | simulated sign changes (114 images): mean (range, 20 reps) | simulated S_G >= 0 at G0 = 3 | observed (design, all classes) |
|---|---|---|---|
| 2.5 | 40.1 (33-51) | 118.8 | 151 |
| 3.5 | 55.0 (42-64) | 118.8 | 195 |

## Q4. Edge width e = h/G\*

Accepted bodies of design material: **276 on paint, 439 off paint**; target-region bodies on recent images: 164 (reported only).

| variable | set | n | min | Q1 | median | Q3 | max |
|---|---|---|---|---|---|---|---|
| e (px) | on paint | 276 | 0.478 | 1.88 | 2.60 | 3.13 | 6.96 |
| e (px) | off paint | 439 | 0.515 | 1.25 | 2.13 | 2.91 | 7.04 |
| e (px) | target regions | 164 | 0.558 | 1.57 | 2.09 | 2.85 | 4.96 |
| h (noise units) | on paint | 276 | 3.90 | 17.2 | 25.8 | 40.1 | 109 |
| h (noise units) | off paint | 439 | 3.41 | 9.45 | 16.5 | 22.7 | 90.6 |
| h (noise units) | target regions | 164 | 3.47 | 12.3 | 18.5 | 28.1 | 69.2 |
| G\* (noise units/px) | on paint | 276 | 5.68 | 7.88 | 10.1 | 14.2 | 29.9 |
| G\* (noise units/px) | off paint | 439 | 5.35 | 6.57 | 7.27 | 8.53 | 22.3 |
| G\* (noise units/px) | target regions | 164 | 6.22 | 7.56 | 8.69 | 10.9 | 20.9 |
| area A (px) | on paint | 276 | 2 | 17 | 45 | 241 | 2550 |
| area A (px) | off paint | 439 | 2 | 10 | 17 | 39 | 1920 |
| area A (px) | target regions | 164 | 2 | 10 | 17 | 31 | 1620 |
| area (mm2) | on paint | 276 | 0.0085 | 0.083 | 0.218 | 1.13 | 10.8 |
| area (mm2) | off paint | 439 | 0.0085 | 0.049 | 0.083 | 0.191 | 9.39 |
| area (mm2) | target regions | 164 | 0.0085 | 0.049 | 0.083 | 0.148 | 7.93 |
| d (px) | on paint | 276 | 1.6 | 4.65 | 7.57 | 17.5 | 57 |
| d (px) | off paint | 439 | 1.6 | 3.57 | 4.65 | 7.05 | 49.4 |
| d (px) | target regions | 164 | 1.6 | 3.57 | 4.65 | 6.28 | 45.4 |
| S_G | on paint | 276 | 0.004 | 3.12 | 7.66 | 16.3 | 49.8 |
| S_G | off paint | 439 | 0.006 | 0.74 | 1.97 | 4.33 | 35.5 |
| S_G | target regions | 164 | 0.124 | 1.84 | 3.81 | 7.77 | 24.3 |

(Model value s sqrt(2 pi): e = 2.5 px would correspond to s = 1.0 px; s is not measured here.)

AUC, on paint vs off paint, by equivalent diameter d:

| d (px) | n on | n off | AUC(-e) | AUC(G\*) | AUC(h) | AUC(S_G) |
|---|---|---|---|---|---|---|
| all | 276 | 439 | **0.391** | 0.766 | 0.727 | 0.768 |
| < 8 | 143 | 343 | 0.380 | 0.640 | 0.663 | 0.634 |
| 8-16 | 54 | 69 | 0.649 | 0.884 | 0.683 | 0.906 |
| 16-24 | 43 | 18 | 0.615 | 0.703 | 0.616 | 0.716 |
| >= 24 | 36 | 9 | 0.667 | 0.840 | 0.688 | 0.818 |

Main bodies only (id == main): 261 on, 438 off; AUC(-e) 0.373, AUC(G\*) 0.775.

Edge width by size class:

| d (px) | n on | e on paint: Q1 / median / Q3 | n off | e off paint: Q1 / median / Q3 |
|---|---|---|---|---|
| < 8 | 143 | 1.58 / 2.14 / 2.99 | 343 | 1.11 / 1.86 / 2.51 |
| 8-16 | 54 | 2.34 / 2.74 / 3.18 | 69 | 2.55 / 3.29 / 4.02 |
| 16-24 | 43 | 2.53 / 2.89 / 3.31 | 18 | 2.62 / 3.28 / 3.82 |
| >= 24 | 36 | 1.99 / 2.64 / 3.14 | 9 | 2.13 / 3.63 / 4.41 |

Spearman correlations:

| set | n | rho(e, d) (p) | rho(G\*, h) (p) |
|---|---|---|---|
| on paint | 276 | 0.344 (4e-9) | 0.778 (3e-57) |
| off paint | 439 | 0.577 (2e-40) | 0.335 (6e-13) |
| target regions | 164 | 0.505 (5e-12) | 0.621 (7e-19) |

### All chains with G\* >= 3 (not only accepted)

h of every chain is not in the cache: recomputed with the operator's own functions (`detect.field`, `breast_mask`, `_fit`, `anamorphosis` at octave 0,
then `body.first_pass` on the cached seeds, amax as in `detect.grains`) on **50 images**: the 30 images without paint + 20 painted priors, evenly spaced
in the list of the 59 painted priors (women in order, CC before MLO): w03 MLO, w07 MLO, w09 CC, w10 MLO, w12 CC, w14 MLO, w16 CC, w17 MLO, w19 CC,
w20 MLO, w22 MLO, w24 CC, w25 MLO, w27 CC, w28 MLO, w32 CC, w34 CC, w35 MLO, w37 CC, w38 MLO (all prior). The recomputed G\* equals the cached
G\* exactly on all 50 images (max abs diff 0), so the crop and seeds are the operator's. On-paint chains come only from the 20 priors.

| comparison | n on | n off | AUC(-e) | AUC(G\*) | AUC(h) |
|---|---|---|---|---|---|
| on (20 priors) vs off (all 50 images) | 277 | 40214 | **0.251** | 0.963 | 0.915 |
| on vs off, both from the 20 painted priors | 277 | 16579 | 0.248 | 0.961 | 0.915 |

| variable | set | n | min | Q1 | median | Q3 | max |
|---|---|---|---|---|---|---|---|
| e (px) | chains on paint | 277 | 0.608 | 2.33 | 2.91 | 3.42 | 7.08 |
| e (px) | chains off paint | 40214 | 0.418 | 0.823 | 1.56 | 2.51 | 14.8 |
| G\* | chains on paint | 277 | 3.09 | 6.54 | 12.8 | 20.0 | 29.9 |
| G\* | chains off paint | 40214 | 3.00 | 3.14 | 3.33 | 3.68 | 22.3 |
| h | chains on paint | 277 | 2.21 | 13.7 | 42.0 | 67.2 | 112 |
| h | chains off paint | 40214 | 1.26 | 3.01 | 5.32 | 8.86 | 91.7 |

rho(G\*, h): 0.892 on paint (n 277), 0.259 off paint (n 40214).

## Q5. Is the column 'e' used by a decision?

No. In `operators/final/*.py` the edge width appears only where it is named and written:

- `body.py:367`  `'S', 'mass', 'sat', 'major', 'minor', 'rim', 'hole', 'e', 'pass', 'pit', 'lc')`  (column list MB)
- `body.py:436`  `r[B['e']] = r[B['h']]/max(r[B['G']], 1e-6)`  (written in `bodies()`)
- plus the docstring `body.py:11-12`.

The body-table columns read outside body.py are only: `particles.py:140` `T[:, B['main']]`, `T[:, B['S']]`; `particles.py:144` `B['sy']`, `B['sx']`, `B['G']`;
`temporal.py:216-217` `B['ey0']`, `B['ey1']`, `B['ex0']`, `B['ex1']`, `B['Aef']`, `B['lc']` (`operator.py:53` passes `geo['bodies']` to
`temporal.places`). No integer-index access to column 31 was found. The existence decision uses G\* only (S_G); `e` is computed and stored, never read.

## Caveats

1. Paint is incomplete: much real calcium is unpainted (the report states most bodies away from paint are calcium by reading, §4.4). "Off paint" is
   not "tissue", so the off-paint counts in Q2 and the AUCs in Q4 mix tissue and unpainted calcium; Q2's excess over the null is an upper bound on
   the tissue false alarms only in that sense. Images without paint may also contain calcium.
2. Chains are not independent: neighbouring seeds can climb into the same level sets, so one bright structure can give several chains with
   S_G >= 0 (one reason why chains > bodies; not measured here). The pooled survival counts chains, not structures.
3. S_G of chains uses the first-pass G\*; body G\* can be lower after `select` stops a chain at an accepted body. Bodies and chains with S_G >= 0 are different sets.
4. AUCs and Spearman correlations pool bodies over images, ignore within-image and within-woman clustering, and have no confidence intervals; the
   size classes >= 16 px have 9-18 off-paint bodies.
5. On/off paint is decided at the seed only (Euclidean <= 4 / >= 8 px); a large body with seed off a small paint stroke can be misclassed. Bodies
   4-8 px from paint are left out.
6. h of all chains (last part of Q4) is from a 50-image subset; on-paint chains come from 20 priors only. G\* of all chains (Q2, Q3) is from all 152 images.
7. Area = column `A` (pixels of the set at the sharpest ring, holes not filled); the lab's objlib uses the filled extent `Aef` for object size.
8. Very small bodies (A of a few pixels) have a sharpest ring among the first rings of the chain (area step >= 2 px), where the model's
   assumption (radius of curvature >> s) does not hold; e there need not be the border width of Prop. 7'(b). Not examined further.
9. The Q3 calibration simulation assumes i.i.d. exponential excesses with the image's own (N, b); it is a reference for sampling noise only.
