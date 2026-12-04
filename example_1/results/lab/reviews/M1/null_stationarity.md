# Stationarity of the grain null within an image (Reviewer M, measurements A1-A4)

Scripts (in this directory): `null_common.py` (loading, paint, density), `null_A123.py` (raw per-image measurements for
A1-A3, written to /tmp/reviewM/null/A123_*.pkl), `null_A4.py` (A4, written to /tmp/reviewM/null/A4.pkl),
`null_tables.py` (all tables below). Operator code: the exact copy in /tmp/reviewM/op; grain tables: /tmp/reviewM/cache.

Readings I chose where the brief was ambiguous (I took the simplest one each time):
- Density (covariate b) of a grain in cell (k, L) = the number of *other* grains of octave k with T_L >= 4 within 5 mm. In A1/A2
  the grains counted, and the grains being classified, are those with dskin >= 6 mm. In A3 all grains are used, because the
  lab's score is fitted on all grains of the table and the particle rules need the whole table.
- Quartile classes: A1/A2 use equal-size classes by rank, with ties broken at random. A3 adds U(0,1) jitter to the integer
  density counts and applies the quartile edges of the cell's T_L >= 4 grains to every grain of the octave, including those with T_L < 4.
- b = max(median excess / ln 2, 0.25), the same as `particles.tail_fit`. The A1 permutation baseline permutes the class labels
  among the cell's T_L >= 4 grains, which is the same as permuting the covariate. Each permutation ratio is averaged over 20 draws per image, then I take the median over images.
- Paint conventions follow the lab's `work/scripts/mcstats.py`. An answer's position is rounded to the nearest pixel, and "in paint" means within 4 px of a stroke.
  A stroke is "inside recent target regions" if it lies on a recent image and any of its pixels is in `region_mask`.
- A2 has three groups: "in paint" (all images), "outside paint" (the 122 images that carry paint), and the 16 images of w04/w06/w13/w29.
  Answers with dskin < 6 mm are excluded from A2: 145 of the 1230 answers.
- A3 (v): "same number of answers outside paint" is counted over all 152 images. The lab's S at ln 12 gives 699. The particle set built
  with S' is held fixed; only the threshold on the evidence changes.
- A4: octave 0 uses every 3rd pixel in each direction, octave 2 uses all pixels. The E smoothing is 12 px of the octave in both cases.

## Sanity check (lab score, no member rule)
With `particles.particles` + `evidence` at ln 12, I find **466 strokes found, 458 of the 812 with diameter >= 0.3 mm**. These are
exactly the lab's figures without the member rule. The 16 unpainted images have 3.50 grains per image with S >= ln 12, against 3.5 in the lab's report.

## A1. Heterogeneity of the tail scale within an image
For each image and each cell with N >= 400 (T_L >= 4, dskin >= 6 mm), I computed b_c in the quartile classes of a covariate. The table gives
the median over images of b_Q4/b_Q1 and of max_c b_c / min_c b_c, with the permutation (chance) level in parentheses. Covariates: (a) gray,
(b) density within 5 mm, (c) dskin (`null_A123.py`, `null_tables.py`).

| cell | n images | (a) Q4/Q1 | (a) max/min | (b) Q4/Q1 | (b) max/min | (c) Q4/Q1 | (c) max/min |
|---|---|---|---|---|---|---|---|
| oct 0 T8 | 151 | 1.03 (1.01) | 1.19 (1.16) | 1.17 (1.01) | 1.24 (1.16) | 0.87 (1.01) | 1.24 (1.16) |
| oct 0 T15 | 152 | 1.05 (1.00) | 1.15 (1.10) | 1.28 (1.00) | 1.30 (1.10) | 0.81 (1.00) | 1.28 (1.10) |
| oct 0 T30 | 152 | 1.09 (1.00) | 1.19 (1.09) | 1.39 (1.00) | 1.40 (1.09) | 0.76 (1.00) | 1.35 (1.09) |
| oct 1 T8 | 23 | 1.33 (1.00) | 1.43 (1.33) | 1.36 (1.04) | 1.49 (1.32) | 0.70 (1.03) | 1.49 (1.28) |
| oct 1 T15 | 140 | 1.22 (1.01) | 1.35 (1.23) | 1.45 (1.00) | 1.48 (1.23) | 0.73 (1.01) | 1.42 (1.22) |
| oct 1 T30 | 150 | 1.29 (1.01) | 1.38 (1.18) | 1.60 (1.01) | 1.60 (1.18) | 0.70 (1.00) | 1.50 (1.18) |
| oct 2 T8 | 0 | - | - | - | - | - | - |
| oct 2 T15 | 19 | 1.63 (1.01) | 1.67 (1.30) | 1.56 (1.00) | 1.66 (1.30) | 0.67 (1.00) | 1.71 (1.31) |
| oct 2 T30 | 76 | 1.71 (1.03) | 1.79 (1.29) | 1.54 (1.01) | 1.61 (1.30) | 0.71 (1.01) | 1.49 (1.30) |
| oct 3 (all L) | 0 | - | - | - | - | - | - |

The same Q4/Q1 restricted to the 16 images of the unpainted women (permutation level in parentheses):

| cell | n | (a) | (b) | (c) |
|---|---|---|---|---|
| oct 0 T8 | 16 | 0.96 (1.01) | 1.20 (1.01) | 0.87 (1.01) |
| oct 0 T15 | 16 | 0.98 (1.00) | 1.32 (1.00) | 0.79 (1.01) |
| oct 0 T30 | 16 | 1.05 (1.00) | 1.47 (1.01) | 0.75 (1.00) |
| oct 1 T15 | 14 | 1.23 (1.02) | 1.53 (1.01) | 0.69 (1.01) |
| oct 1 T30 | 16 | 1.26 (1.00) | 1.83 (1.01) | 0.65 (1.00) |
| oct 2 T30 | 12 | 1.53 (1.01) | 1.67 (1.01) | 0.66 (1.00) |

(Cells with n = 2: oct 1 T8 (a) 1.56, (b) 1.06, (c) 0.93; oct 2 T15 (a) 1.65, (b) 1.73, (c) 0.80.)

Next, the grains beyond 3 pooled scale units (T_L >= 4 + 3b, with b the image/cell fit), split by density quartile and pooled over images.
Homogeneity predicts 0.25 in each quartile (`null_A123.py`, `null_tables.py`):

| cells | n cells | n grains | Q1 (sparse) | Q2 | Q3 | Q4 (dense) |
|---|---|---|---|---|---|---|
| N >= 400, oct 0-1 | 768 | 85609 | 0.171 | 0.205 | 0.255 | 0.369 |
| N >= 400, oct 2-3 | 95 | 2920 | 0.165 | 0.215 | 0.239 | 0.380 |
| N >= 30, oct 0-1 | 912 | 88086 | 0.171 | 0.206 | 0.255 | 0.368 |
| N >= 30, oct 2-3 | 858 | 9695 | 0.185 | 0.220 | 0.250 | 0.345 |
| N >= 30, oct 0-1, 16 unpainted images | 96 | 9574 | 0.167 | 0.212 | 0.260 | 0.361 |
| N >= 30, oct 2-3, 16 unpainted images | 91 | 968 | 0.176 | 0.211 | 0.240 | 0.374 |

## A2. Where the lab's answers are
Over all 152 images, I took the alive particles with evidence >= ln 12 and dskin >= 6 mm. For each, I report the fraction in each quartile of density (b) and of gray (a).
The quartiles are those of the T_L >= 4 grains (dskin >= 6 mm) of the answer's own image, octave and arg-max L (`null_A123.py`, `null_tables.py`).
Note: density counts every grain, so the members of a calcification cluster count each other.

| group | n | dens Q1 | Q2 | Q3 | Q4 | gray Q1 | Q2 | Q3 | Q4 |
|---|---|---|---|---|---|---|---|---|---|
| in paint | 529 | 0.134 | 0.202 | 0.185 | 0.478 | 0.000 | 0.009 | 0.106 | 0.885 |
| outside paint (122 images with paint) | 488 | 0.201 | 0.193 | 0.219 | 0.387 | 0.051 | 0.117 | 0.238 | 0.594 |
| 16 images of the unpainted women | 25 | 0.440 | 0.160 | 0.200 | 0.200 | 0.040 | 0.160 | 0.200 | 0.600 |

## A3. Class-conditional null
I computed S' = max_L (T_L - 4)/b_c - ln N_c - ln 4 with fits per cell x quartile class. When N_c < 30, b_c is the lab's pooled b of the cell.
The particles were then rebuilt with the lab's rules by monkeypatching `particles.score` to return S', followed by `particles.evidence`, and the answers are those with evidence >= threshold.
"Outside paint (painted)" counts only the images that carry paint (`null_A123.py`, `null_tables.py`).

| score | threshold | answers/img, unpainted women (mean / median) | answers/img, 76 priors (mean / median) | strokes found (of 1330) | >= 0.3 mm (of 812) | recent, in regions (of 387) | answers in paint | outside paint (painted) | outside paint (all 152) |
|---|---|---|---|---|---|---|---|---|---|
| lab S | ln 12 = 2.485 | 2.00 / 1.0 | 7.25 / 6.0 | 466 | 458 | 119 | 531 | 610 | 699 |
| S', density (b) | ln 12 | 3.19 / 2.0 | 7.51 / 7.0 | 436 | 428 | 96 | 495 | 627 | 740 |
| S', density (b), equal cost | 2.693 | 2.88 / 2.0 | 7.13 / 6.0 | 427 | 419 | 95 | 485 | 594 | 699 |
| S', gray (a) | ln 12 | 2.12 / 1.0 | 6.58 / 6.0 | 432 | 424 | 104 | 487 | 555 | 643 |
| S', gray (a), equal cost | 2.218 | 2.50 / 1.0 | 7.12 / 6.0 | 443 | 435 | 106 | 500 | 598 | 699 |

Grains (not particles) with score >= ln 12 per image on the 16 unpainted images: lab S 3.50 (median 2.5), S' density 5.31 (median 5.0),
S' gray 3.75 (median 2.0).

## A4. Is the noise unit the same everywhere?
I used 16 images: CC_recent and MLO_prior of w04, w06, w13, w29, w10, w20, w02, w34. The method follows detect.grains: field, breast_mask, _fit crop, and level_sigma on the eroded mask.
I took Z = (G1*c - G2*c) / sigma(G8*c) and its robust scale (1.4826 MAD) in classes of distance to the edge. For pixels more than 12 mm from the edge I also used quartiles of
E = G12*(|G2*c - G6*c| / sigma) and of lev. The table gives the median over the 16 images of the scale in each class; the last column is the median (range) over images of max/min over the 4 classes (`null_A4.py`, `null_tables.py`).

| octave | covariate | class 1 | class 2 | class 3 | class 4 | max/min median (range) |
|---|---|---|---|---|---|---|
| 0 | distance 2-6 / 6-12 / 12-25 / >25 mm | 0.909 | 0.920 | 1.040 | 0.999 | 1.17 (1.04-1.28) |
| 0 | E quartiles Q1..Q4 | 0.906 | 0.967 | 1.032 | 1.160 | 1.27 (1.18-1.36) |
| 0 | lev quartiles Q1..Q4 | 1.008 | 1.025 | 1.002 | 0.983 | 1.05 (1.01-1.10) |
| 2 | distance 2-6 / 6-12 / 12-25 / >25 mm | 1.508 | 0.930 | 1.058 | 0.955 | 1.62 (1.40-2.13) |
| 2 | E quartiles Q1..Q4 | 0.791 | 0.932 | 1.047 | 1.257 | 1.60 (1.30-1.84) |
| 2 | lev quartiles Q1..Q4 | 0.991 | 0.970 | 0.970 | 0.969 | 1.06 (1.01-1.19) |

Over the whole eroded mask the scale is 0.999 at octave 0 and 1.007 at octave 2, which is 1 by construction.

## Summary
1. Within an image the tail scale b depends on the covariates far beyond chance. Dense neighbourhoods give a larger b: Q4/Q1 is 1.17-1.60 by cell, against a chance level of 1.00-1.04.
   Grains far from the edge give a smaller b (Q4/Q1 0.67-0.87). Gray matters little at octave 0 (1.03-1.09) and more at octaves 1-2 (1.22-1.71).
2. The same holds on the 16 unpainted images alone (density Q4/Q1 1.20-1.83), so calcium clusters are not what drives it.
3. Of the grains beyond 3 pooled scale units, 36-38 % lie in the densest quartile and 17-18 % in the sparsest; homogeneity predicts 25 % each.
4. The lab's answers in paint lie mostly in the brightest gray quartile (88.5 %) and in the densest quartile (47.8 %). Answers outside paint on painted images: gray Q4 59 %, density Q4 39 %.
   On the unpainted women there are 25 answers (dskin >= 6 mm): 44 % in the sparsest density quartile, 60 % in gray Q4.
5. The class-conditional null with quartiles of density (A3) does not reduce the excess on the unpainted women: answers per image go from 2.00 to 3.19 at ln 12, and grains with S' >= ln 12 from 3.50 to 5.31.
   At equal cost (699 answers outside paint) it finds fewer strokes: 427 vs 466 overall, 419 vs 458 of those >= 0.3 mm, 95 vs 119 inside regions.
6. With quartiles of gray, S' at ln 12 gives fewer answers outside paint (643 vs 699) and fewer strokes (432 vs 466). At equal cost it finds 443 vs 466 strokes (435 vs 458 of those >= 0.3 mm, 106 vs 119 in regions).
7. Neither class split, at equal cost, finds more paint than the lab's pooled score.
8. Noise unit (A4): at octave 0, Z has scale about 1 in every grey-level class (max/min 1.05). It still varies with local texture energy E (0.91 to 1.16, max/min 1.27) and with distance to the edge (0.91 within 12 mm, max/min 1.17).
   At octave 2 the dependence is stronger: E quartiles 0.79 to 1.26 (max/min 1.60), and 1.51 in the 2-6 mm band (max/min 1.62).
9. Sanity: the lab's own score reproduces 466 strokes found (458 of 812) and 3.50 grains with S >= ln 12 per unpainted image, as the lab reports.
