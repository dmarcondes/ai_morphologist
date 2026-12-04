# Presence of the recent groups in the prior image (image-level statistic)

Reviewer M, round 1. Scripts: `reviews/M1/presence_measure.py` (measurement, per (woman, view); results `/tmp/reviewM/presence/res_<w>_<view>.pkl`),
`reviews/M1/presence_table.py` (sections 1-3 below; all rows also in `reviews/M1/presence_rows.csv`), `reviews/M1/presence_figure.py`
(check figure `/tmp/reviewM/presence/check.png`).

## 0. How it was computed, and departures from the definition

- The per-woman pickles `/tmp/reviewM/time/prep_w??.pkl` were no longer on disk. The recent groups and their members were therefore recomputed
  as `time_prep.py` does: `operator.analyse` on the cached grain table (`/tmp/reviewM/cache`), members = `regions[*]['mem']`. The 63 groups equal
  the base.json groups (score checked to 1e-6, same order). Member position, octave and `W` come from the grain table; S from `particles` + `evidence`.
- Labels: TARGET/false taken from `work/time13.txt` table (2) for the 57 rows. For the 6 extra rows (score < 0.3, from table B4 of
  `time_exchangeability.md`, marked `x`): centroid within 2 mm of `region_mask`. The 2 mm rule gives the same label as the lab table on all 57 rows.
  j and NFA_match are the lab values (57 rows) and the B4 reproduction values (6 extra rows).
- W_o is the array the grain table's `W` is read from: `J_o - grey_opening(J_o, disc(5))` **after** the detector's own zeroing of the skin band
  (distance to the edge < 2 + 5·2^o·px mm) and of a 5 px band at a censored image border. So W_o = 0 in that band; this is the only array for which
  the check of section 1 holds exactly. W_o >= 0 everywhere (top-hat), so the "negative D count 0" clause never applied.
- D_o: exact grey dilation by the disc of radius ρ/(2^o px) pixels at the octave's own resolution, then bilinear sampling at the nodes of a fixed
  0.28 mm grid in prior-image mm (pixel row r has centre (r+0.5)·px). The grid pitch is 0.28 mm for both pixel sizes in the data (0.07 and
  0.065238 mm). Nodes outside the detector's breast mask are set to 0.
- Mapping: recent pixel -> recent nipple frame (`temporal.points`) -> prior image mm by the inverse of the prior frame (prior nipple, prior side
  sign, i.e. the mirroring of `temporal.frame`). c = mean of the mapped members; q_i = mapped member − c.
- M(x) was evaluated at x = c + t for t on the 0.28 mm lattice with |t| <= 15 mm (D read by bilinear interpolation of the grid maps). Ties of the
  maximum: the smallest |t| is taken as t*.
- Null: hexagonal lattice of pitch 30 mm anchored at the prior image origin; centres kept when the distance to the breast edge (Euclidean distance
  transform of the detector's breast mask, sampled at the node) is >= 6 mm and the distance to c is > 30 mm. F_null(j) = max of M over the 15 mm
  disc around centre j (same lattice of shifts). p = (1 + #{F_null >= F})/(1 + #discs). For 2 groups (w19 CC, w27 CC) fewer than 10 discs fit at
  pitch 30 and pitch 20 was used. Number of discs per group: 11 to 52, so the smallest attainable p is 0.02-0.08 (the observed minimum is 0.029).
  p2 = the same null with ρ = 2 mm.
- w21 MLO: the operator's frame maps the TARGET group (score 7.74) to c = prior pixel (−600, 1080), above the image, and the false group (1.43) to
  (526, 1938), where every point within 15 mm is outside the breast or in its outer 1 mm. W_o is 0 there, so D = 0 at every member place and
  F = F2 = 0, p = 1 for both groups. The maximum of M over the
  whole prior zone is reported separately (section 2, sub-table).
- |t*| is at the limit of the search (>= 14 mm) for 9 of 36 TARGET groups, 3 of 21 false groups (2 of the 15 final false regions) and 1 of the 6
  extra groups: for those the maximum of M lies on the boundary of the search disc.
- F_null medians are high in many images (e.g. 0.98 for w08 MLO, 0.99 for w11 CC, 1.00 for w15 CC extra): a 1 mm dilation of the prior W_o
  exceeds the member heights W_i at many places of those images.

## 1. W check

Prior images of the 44 (woman, view) pairs with recent groups: W_o recomputed from the raw image with the calls of detect.grains (field, breast_mask, _fit, anamorphosis, grey_opening by disc(5), the skin-band and border zeroing, down2), read at the 1350525 grain positions of the cached grain tables: max |W_o - W| = 0, grains with |difference| > 1e-3: 0.

| pair | grains | max abs diff |
|---|---|---|
| w01 CC | 17085 | 0 |
| w01 MLO | 21517 | 0 |
| w02 CC | 10578 | 0 |
| w02 MLO | 16756 | 0 |
| w03 CC | 24987 | 0 |
| w07 CC | 14140 | 0 |
| w07 MLO | 24094 | 0 |
| w08 CC | 58460 | 0 |
| w08 MLO | 61203 | 0 |
| w09 CC | 29716 | 0 |
| w09 MLO | 36704 | 0 |
| w10 CC | 41978 | 0 |
| w10 MLO | 40734 | 0 |
| w11 CC | 18111 | 0 |
| w12 CC | 29535 | 0 |
| w14 CC | 20787 | 0 |
| w14 MLO | 27485 | 0 |
| w15 CC | 27683 | 0 |
| w15 MLO | 32681 | 0 |
| w17 CC | 44326 | 0 |
| w17 MLO | 44850 | 0 |
| w18 MLO | 20536 | 0 |
| w19 CC | 8689 | 0 |
| w19 MLO | 19281 | 0 |
| w21 CC | 26065 | 0 |
| w21 MLO | 32710 | 0 |
| w23 CC | 54116 | 0 |
| w23 MLO | 57058 | 0 |
| w25 CC | 45481 | 0 |
| w25 MLO | 50152 | 0 |
| w27 CC | 13700 | 0 |
| w27 MLO | 25334 | 0 |
| w28 CC | 28023 | 0 |
| w28 MLO | 36397 | 0 |
| w30 CC | 19422 | 0 |
| w30 MLO | 27966 | 0 |
| w31 CC | 21347 | 0 |
| w31 MLO | 28753 | 0 |
| w34 CC | 37961 | 0 |
| w34 MLO | 42612 | 0 |
| w35 CC | 26812 | 0 |
| w35 MLO | 38980 | 0 |
| w36 MLO | 26725 | 0 |
| w38 CC | 18995 | 0 |

## 2. Groups

63 recent groups (57 of work/time13.txt table (2), 6 extra from B4 of time_exchangeability.md, marked "x"). Label = lab table (TARGET/false); for the extra rows, centroid within 2 mm of region_mask. Lab label vs 2 mm rule disagreements: none.
FF = one of the 15 final false regions of the operator (sweep_downstream.md, centre within 5 mm). F, p, |t*| with rho = 1 mm; F2, p2 with rho = 2 mm. ratio = min(1, D_{o_i}(x*+q_i)/W_i) at the arg-max x* of F; n>=.8, n<=.3, med ratio. null: number of 15 mm discs (pitch 30 mm hexagonal unless marked), median / max of F_null (rho 1) and of F2_null (rho 2).

| woman | view | label | FF | score | k | lab j | NFA_match | F | p | \|t*\| mm | F2 | p2 | n ratio>=0.8 | n ratio<=0.3 | med ratio | #discs | F_null med / max | F2_null med / max |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| w01 | CC | TARGET |  | 2.74 | 4 | 1 | 20 | 0.47 | 0.692 | 14.9 | 0.48 | 0.692 | 0 | 0 | 0.44 | 12 | 0.51 / 0.63 | 0.53 / 0.64 |
| w01 | MLO | TARGET |  | 2.47 | 3 | 1 | 6 | 0.51 | 0.929 | 4.6 | 0.55 | 0.786 | 0 | 0 | 0.51 | 13 | 0.60 / 0.99 | 0.64 / 0.99 |
| w02 | CC | TARGET |  | 0.39 | 5 | 2 | 18 | 0.63 | 0.167 | 8.4 | 0.71 | 0.250 | 0 | 0 | 0.64 | 11 | 0.53 / 0.79 | 0.58 / 0.83 |
| w02 | MLO | TARGET |  | 3.69 | 6 | 2 | 2.9 | 0.76 | 0.312 | 13.7 | 0.87 | 0.312 | 2 | 0 | 0.74 | 15 | 0.67 / 0.81 | 0.80 / 0.95 |
| w02 | MLO | false | FF | 3.72 | 16 | 2 | 23 | 0.53 | 0.722 | 14.8 | 0.68 | 0.500 | 2 | 2 | 0.51 | 17 | 0.55 / 0.58 | 0.67 / 0.73 |
| w03 | CC | TARGET |  | 1.59 | 6 | 2 | 4.3 | 0.80 | 0.364 | 8.8 | 0.97 | 0.136 | 4 | 0 | 0.88 | 21 | 0.75 / 0.91 | 0.88 / 0.99 |
| w07 | CC | TARGET |  | 6.56 | 6 | 3 | 0.46 | 0.78 | 0.615 | 14.1 | 0.85 | 0.692 | 2 | 0 | 0.78 | 12 | 0.82 / 1.00 | 0.91 / 1.00 |
| w07 | MLO | TARGET |  | 12.23 | 11 | 2 | 18 | 0.37 | 0.579 | 14.7 | 0.47 | 0.579 | 0 | 3 | 0.50 | 18 | 0.38 / 0.49 | 0.49 / 0.64 |
| w08 | CC | TARGET |  | 2.59 | 4 | 1 | 12 | 1.00 | 0.089 | 14.9 | 1.00 | 0.089 | 4 | 0 | 1.00 | 44 | 0.76 / 1.00 | 0.80 / 1.00 |
| w08 | MLO | TARGET |  | 1.03 | 3 | 1 | 9 | 1.00 | 0.434 | 8.3 | 1.00 | 0.453 | 3 | 0 | 1.00 | 52 | 0.98 / 1.00 | 0.99 / 1.00 |
| w09 | CC | false | FF | 2.41 | 7 | 3 | 3.6 | 0.83 | 0.038 | 7.7 | 0.91 | 0.115 | 6 | 0 | 0.94 | 25 | 0.64 / 0.73 | 0.78 / 0.92 |
| w09 | MLO | TARGET |  | 0.68 | 3 | 3 | 0.002 | 0.52 | 0.033 | 3.9 | 0.58 | 0.033 | 0 | 0 | 0.69 | 29 | 0.29 / 0.43 | 0.32 / 0.46 |
| w10 | CC | false x |  | 0.02 | 3 | 1 | 9 | 1.00 | 0.074 | 2.2 | 1.00 | 0.111 | 3 | 0 | 1.00 | 26 | 0.70 / 1.00 | 0.71 / 1.00 |
| w10 | MLO | false | FF | 0.68 | 11 | 4 | 0.12 | 0.76 | 0.036 | 6.2 | 0.90 | 0.036 | 6 | 0 | 0.81 | 27 | 0.61 / 0.75 | 0.74 / 0.89 |
| w11 | CC | TARGET |  | 3.47 | 5 | 3 | 0.24 | 1.00 | 0.467 | 6.2 | 1.00 | 0.733 | 5 | 0 | 1.00 | 14 | 0.99 / 1.00 | 1.00 / 1.00 |
| w12 | CC | false | FF | 1.34 | 3 | 2 | 5.4 | 0.98 | 0.167 | 7.6 | 0.98 | 0.222 | 3 | 0 | 1.00 | 17 | 0.83 / 1.00 | 0.83 / 1.00 |
| w14 | CC | TARGET |  | 12.33 | 15 | 2 | 37 | 0.66 | 0.667 | 5.9 | 0.77 | 0.800 | 4 | 0 | 0.70 | 14 | 0.70 / 0.85 | 0.85 / 0.97 |
| w14 | MLO | TARGET |  | 2.62 | 7 | 4 | 0.0037 | 0.64 | 0.364 | 14.9 | 0.72 | 0.500 | 2 | 0 | 0.71 | 21 | 0.60 / 0.73 | 0.68 / 0.91 |
| w14 | MLO | false | FF | 1.10 | 6 | 1 | 1.2e+02 | 0.53 | 0.348 | 15.0 | 0.67 | 0.261 | 2 | 0 | 0.55 | 22 | 0.48 / 0.62 | 0.57 / 0.84 |
| w14 | MLO | false |  | 1.19 | 4 | 2 | 3.3 | 0.78 | 0.045 | 14.9 | 0.99 | 0.045 | 2 | 0 | 0.85 | 21 | 0.50 / 0.73 | 0.58 / 0.96 |
| w15 | CC | TARGET |  | 11.72 | 15 | 9 | 1.7e-07 | 0.82 | 0.048 | 15.0 | 0.92 | 0.048 | 10 | 1 | 1.00 | 20 | 0.65 / 0.77 | 0.78 / 0.92 |
| w15 | CC | false x |  | 0.26 | 3 | 1 | 3 | 1.00 | 0.545 | 14.1 | 1.00 | 0.545 | 3 | 0 | 1.00 | 21 | 1.00 / 1.00 | 1.00 / 1.00 |
| w15 | MLO | TARGET |  | 7.46 | 12 | 7 | 7.9e-06 | 0.95 | 0.037 | 10.1 | 0.97 | 0.148 | 11 | 0 | 1.00 | 26 | 0.72 / 0.93 | 0.85 / 1.00 |
| w15 | MLO | false x |  | 0.13 | 5 | 2 | 6.4 | 0.81 | 0.179 | 13.4 | 0.81 | 0.393 | 4 | 0 | 1.00 | 27 | 0.70 / 0.92 | 0.79 / 0.95 |
| w17 | CC | TARGET |  | 1.77 | 9 | 4 | 4.7 | 0.79 | 0.034 | 6.3 | 0.98 | 0.034 | 6 | 0 | 1.00 | 28 | 0.58 / 0.78 | 0.71 / 0.92 |
| w17 | MLO | TARGET |  | 2.12 | 6 | 4 | 2.1 | 0.98 | 0.219 | 9.4 | 0.98 | 0.219 | 6 | 0 | 1.00 | 31 | 0.87 / 1.00 | 0.92 / 1.00 |
| w17 | MLO | false | FF | 0.76 | 13 | 4 | 14 | 0.65 | 0.061 | 10.8 | 0.80 | 0.030 | 8 | 2 | 0.94 | 32 | 0.37 / 0.65 | 0.46 / 0.77 |
| w17 | MLO | TARGET |  | 0.45 | 4 | 4 | 0.8 | 0.98 | 0.030 | 4.3 | 1.00 | 0.061 | 4 | 0 | 1.00 | 32 | 0.57 / 0.94 | 0.64 / 1.00 |
| w18 | MLO | false | FF | 1.08 | 3 | 2 | 0.7 | 0.99 | 0.077 | 2.9 | 0.99 | 0.077 | 3 | 0 | 1.00 | 12 | 0.41 / 0.96 | 0.44 / 0.96 |
| w18 | MLO | TARGET |  | 1.14 | 4 | 1 | 16 | 0.17 | 1.000 | 13.5 | 0.22 | 0.929 | 0 | 3 | 0.15 | 13 | 0.28 / 0.75 | 0.32 / 0.84 |
| w19 | CC | TARGET |  | 2.39 | 5 | 2 | 15 | 0.47 | 0.267 | 14.9 | 0.54 | 0.400 | 0 | 0 | 0.42 | 14 (pitch 20) | 0.44 / 0.49 | 0.51 / 0.55 |
| w19 | MLO | TARGET |  | 7.65 | 11 | 4 | 3.3 | 0.67 | 0.071 | 9.0 | 0.84 | 0.071 | 4 | 1 | 0.67 | 13 | 0.35 / 0.48 | 0.44 / 0.60 |
| w21 | CC | TARGET |  | 1.93 | 11 | 2 | 32 | 0.71 | 0.050 | 14.7 | 0.84 | 0.050 | 5 | 0 | 0.78 | 19 | 0.59 / 0.71 | 0.68 / 0.83 |
| w21 | MLO **(frame broken)** | TARGET |  | 7.74 | 14 | 0 | inf | 0.00 | 1.000 | 0.0 | 0.00 | 1.000 | 0 | 14 | 0.00 | 28 | 0.52 / 0.70 | 0.66 / 0.85 |
| w21 | MLO **(frame broken)** | false | FF | 1.43 | 3 | 0 | inf | 0.00 | 1.000 | 0.0 | 0.00 | 1.000 | 0 | 3 | 0.00 | 28 | 0.50 / 0.96 | 0.51 / 0.96 |
| w23 | CC | TARGET |  | 5.39 | 9 | 2 | 0.46 | 0.53 | 0.167 | 13.9 | 0.74 | 0.111 | 4 | 3 | 0.32 | 35 | 0.43 / 0.67 | 0.56 / 0.84 |
| w23 | MLO | TARGET |  | 11.51 | 16 | 3 | 0.044 | 0.38 | 0.179 | 9.3 | 0.48 | 0.154 | 3 | 7 | 0.41 | 38 | 0.33 / 0.44 | 0.39 / 0.56 |
| w23 | MLO | false | FF | 2.23 | 8 | 2 | 9.1 | 0.29 | 0.075 | 10.9 | 0.37 | 0.075 | 0 | 5 | 0.27 | 39 | 0.24 / 0.34 | 0.29 / 0.40 |
| w25 | CC | TARGET |  | 13.36 | 17 | 5 | 0.59 | 0.70 | 0.061 | 5.0 | 0.86 | 0.061 | 8 | 0 | 0.72 | 32 | 0.53 / 0.70 | 0.64 / 0.92 |
| w25 | CC | TARGET |  | 4.46 | 14 | 7 | 0.0091 | 0.60 | 0.061 | 4.8 | 0.74 | 0.061 | 4 | 3 | 0.72 | 32 | 0.43 / 0.61 | 0.53 / 0.75 |
| w25 | CC | false |  | 3.71 | 5 | 5 | 0.027 | 0.85 | 0.030 | 3.4 | 0.97 | 0.030 | 4 | 0 | 0.85 | 32 | 0.50 / 0.71 | 0.61 / 0.96 |
| w25 | MLO | TARGET |  | 6.89 | 10 | 3 | 2.5 | 0.67 | 0.152 | 14.0 | 0.89 | 0.152 | 4 | 0 | 0.62 | 32 | 0.54 / 0.75 | 0.65 / 0.94 |
| w25 | MLO | TARGET |  | 3.39 | 19 | 4 | 1.8 | 0.63 | 0.029 | 2.7 | 0.74 | 0.029 | 7 | 1 | 0.59 | 33 | 0.49 / 0.63 | 0.58 / 0.72 |
| w27 | CC | TARGET |  | 2.51 | 6 | 2 | 19 | 0.68 | 0.368 | 11.2 | 0.74 | 0.526 | 2 | 0 | 0.73 | 18 (pitch 20) | 0.65 / 0.77 | 0.74 / 0.87 |
| w27 | MLO | TARGET |  | 0.87 | 3 | 2 | 0.35 | 0.76 | 0.684 | 3.7 | 0.76 | 0.737 | 1 | 0 | 0.73 | 18 | 0.84 / 1.00 | 0.85 / 1.00 |
| w28 | CC | TARGET |  | 4.42 | 8 | 1 | 40 | 0.65 | 0.333 | 9.1 | 0.82 | 0.370 | 2 | 1 | 0.69 | 26 | 0.60 / 0.84 | 0.74 / 0.94 |
| w28 | CC | false | FF | 1.04 | 9 | 2 | 2.1 | 0.71 | 0.259 | 7.3 | 0.76 | 0.593 | 1 | 0 | 0.78 | 26 | 0.65 / 0.90 | 0.76 / 0.99 |
| w28 | MLO | TARGET |  | 3.24 | 7 | 1 | 21 | 0.41 | 0.733 | 6.3 | 0.52 | 0.533 | 1 | 3 | 0.44 | 29 | 0.45 / 0.69 | 0.55 / 0.90 |
| w30 | CC | false |  | 2.26 | 3 | 3 | 0.036 | 1.00 | 0.143 | 1.1 | 1.00 | 0.143 | 3 | 0 | 1.00 | 13 | 0.67 / 1.00 | 0.67 / 1.00 |
| w30 | MLO | false x |  | 0.24 | 5 | 1 | 25 | 0.83 | 0.278 | 2.7 | 0.95 | 0.389 | 3 | 0 | 0.87 | 17 | 0.79 / 0.88 | 0.89 / 1.00 |
| w31 | CC | TARGET |  | 0.43 | 3 | 1 | 15 | 0.50 | 0.692 | 10.2 | 0.53 | 0.769 | 1 | 1 | 0.61 | 12 | 0.56 / 0.80 | 0.62 / 0.94 |
| w31 | MLO | false | FF | 3.61 | 4 | 1 | 24 | 0.64 | 0.400 | 13.5 | 0.68 | 0.400 | 1 | 0 | 0.62 | 19 | 0.54 / 0.98 | 0.62 / 0.99 |
| w31 | MLO | TARGET |  | 0.43 | 3 | 1 | 12 | 0.33 | 0.650 | 12.1 | 0.35 | 0.600 | 0 | 2 | 0.28 | 19 | 0.34 / 0.58 | 0.37 / 0.67 |
| w34 | CC | false | FF | 1.95 | 16 | 4 | 5 | 0.73 | 0.032 | 11.6 | 0.86 | 0.032 | 7 | 0 | 0.71 | 30 | 0.56 / 0.69 | 0.68 / 0.86 |
| w34 | CC | false | FF | 1.33 | 3 | 2 | 0.49 | 1.00 | 0.067 | 6.1 | 1.00 | 0.067 | 3 | 0 | 1.00 | 29 | 0.61 / 1.00 | 0.63 / 1.00 |
| w34 | CC | false | FF | 0.41 | 4 | 1 | 32 | 0.84 | 0.300 | 8.5 | 0.89 | 0.333 | 3 | 0 | 0.84 | 29 | 0.73 / 0.99 | 0.81 / 1.00 |
| w34 | MLO | TARGET |  | 2.85 | 4 | 2 | 0.34 | 0.67 | 0.083 | 14.3 | 0.85 | 0.083 | 2 | 1 | 0.76 | 35 | 0.47 / 0.90 | 0.53 / 1.00 |
| w35 | CC | false x |  | 0.28 | 5 | 2 | 8.8 | 0.63 | 0.059 | 5.2 | 0.85 | 0.059 | 0 | 0 | 0.61 | 16 | 0.46 / 0.61 | 0.57 / 0.83 |
| w35 | MLO | false |  | 4.81 | 5 | 5 | 3.8e-07 | 0.98 | 0.069 | 8.3 | 0.98 | 0.069 | 5 | 0 | 1.00 | 28 | 0.55 / 1.00 | 0.56 / 1.00 |
| w36 | MLO | false |  | 0.51 | 4 | 2 | 1.4 | 1.00 | 0.125 | 6.7 | 1.00 | 0.125 | 4 | 0 | 1.00 | 23 | 0.74 / 1.00 | 0.88 / 1.00 |
| w38 | CC | false | FF | 1.26 | 3 | 1 | 12 | 0.71 | 0.500 | 1.2 | 0.71 | 0.500 | 0 | 0 | 0.71 | 13 | 0.63 / 1.00 | 0.69 / 1.00 |
| w38 | CC | false |  | 0.67 | 3 | 3 | 0.069 | 0.85 | 0.188 | 5.1 | 0.92 | 0.188 | 2 | 0 | 0.96 | 15 | 0.53 / 0.87 | 0.61 / 0.95 |
| w38 | CC | false x |  | 0.25 | 3 | 2 | 7.6 | 0.73 | 0.286 | 5.7 | 0.80 | 0.214 | 2 | 0 | 0.81 | 13 | 0.53 / 0.93 | 0.64 / 0.93 |

### w21 MLO (prior nipple estimate at the top border): maximum of M over the whole prior zone (points >= 6 mm inside the edge)

| group | F (operator frame) | max M over zone (rho 1) | at prior row, col (px) | distance from c (mm) | max M2 over zone (rho 2) | at row, col | distance (mm) |
|---|---|---|---|---|---|---|---|
| w21 MLO TARGET 7.74 | 0.00 | 0.71 | 2800, 320 | 243.8 | 0.93 | 1720, 1384 | 163.7 |
| w21 MLO false 1.43 | 0.00 | 0.96 | 2788, 308 | 195.2 | 0.96 | 2772, 304 | 194.4 |

(For every group, the maximum of M over the whole prior zone is in presence_rows.csv, columns Fzone, Fzone2.)

## 3. Summary

Distribution: min / Q1 / median / Q3 / max.

| set | n | F | F2 | p | p2 |
|---|---|---|---|---|---|
| TARGET (lab table, 36) | 36 | 0.00 / 0.50 / 0.66 / 0.78 / 1.00 | 0.00 / 0.54 / 0.76 / 0.89 / 1.00 | 0.03 / 0.07 / 0.29 / 0.62 / 1.00 | 0.03 / 0.08 / 0.28 / 0.62 / 1.00 |
| false (lab table, 21) | 21 | 0.00 / 0.65 / 0.78 / 0.98 / 1.00 | 0.00 / 0.71 / 0.90 / 0.98 / 1.00 | 0.03 / 0.06 / 0.12 / 0.30 / 1.00 | 0.03 / 0.07 / 0.12 / 0.33 / 1.00 |
| 15 final false regions | 15 | 0.00 / 0.58 / 0.71 / 0.84 / 1.00 | 0.00 / 0.68 / 0.80 / 0.90 / 1.00 | 0.03 / 0.06 / 0.17 / 0.37 / 1.00 | 0.03 / 0.07 / 0.22 / 0.45 / 1.00 |
| false, not final (lab table) | 6 | 0.78 / 0.85 / 0.92 / 0.99 / 1.00 | 0.92 / 0.97 / 0.99 / 1.00 / 1.00 | 0.03 / 0.05 / 0.10 / 0.14 / 0.19 | 0.03 / 0.05 / 0.10 / 0.14 / 0.19 |
| extra 6 (score < 0.3, all false) | 6 | 0.63 / 0.75 / 0.82 / 0.96 / 1.00 | 0.80 / 0.82 / 0.90 / 0.99 / 1.00 | 0.06 / 0.10 / 0.23 / 0.28 / 0.55 | 0.06 / 0.14 / 0.30 / 0.39 / 0.55 |
| all false incl. extra (27) | 27 | 0.00 / 0.68 / 0.81 / 0.98 / 1.00 | 0.00 / 0.78 / 0.90 / 0.99 / 1.00 | 0.03 / 0.06 / 0.14 / 0.29 / 1.00 | 0.03 / 0.07 / 0.14 / 0.39 / 1.00 |

Counts by thresholds (F >= 0.8, F2 >= 0.8, p <= 0.1; p is the rho = 1 placement p-value).

| set | F>=.8 F2>=.8 p<=.1 | F>=.8 F2>=.8 p>.1 | F>=.8 F2<.8 p<=.1 | F>=.8 F2<.8 p>.1 | F<.8 F2>=.8 p<=.1 | F<.8 F2>=.8 p>.1 | F<.8 F2<.8 p<=.1 | F<.8 F2<.8 p>.1 | F>=.8 | F2>=.8 | p<=.1 | F>=.8 & p<=.1 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| TARGET (lab table, 36) (n 36) | 4 | 3 | 0 | 0 | 5 | 5 | 3 | 16 | 7 | 17 | 12 | 4 |
| false (lab table, 21) (n 21) | 5 | 5 | 0 | 0 | 3 | 0 | 2 | 6 | 10 | 13 | 10 | 5 |
| 15 final false regions (n 15) | 3 | 2 | 0 | 0 | 2 | 0 | 2 | 6 | 5 | 7 | 7 | 3 |
| false, not final (lab table) (n 6) | 2 | 3 | 0 | 0 | 1 | 0 | 0 | 0 | 5 | 6 | 3 | 2 |
| extra 6 (score < 0.3, all false) (n 6) | 1 | 3 | 0 | 0 | 1 | 1 | 0 | 0 | 4 | 6 | 2 | 1 |
| all false incl. extra (27) (n 27) | 6 | 8 | 0 | 0 | 4 | 1 | 2 | 6 | 14 | 19 | 12 | 6 |

- TARGET groups with F >= 0.8 (7): w08 CC score 2.59 (F 1.00, F2 1.00, p 0.089, k 4), w08 MLO score 1.03 (F 1.00, F2 1.00, p 0.434, k 3), w11 CC score 3.47 (F 1.00, F2 1.00, p 0.467, k 5), w15 CC score 11.72 (F 0.82, F2 0.92, p 0.048, k 15), w15 MLO score 7.46 (F 0.95, F2 0.97, p 0.037, k 12), w17 MLO score 2.12 (F 0.98, F2 0.98, p 0.219, k 6), w17 MLO score 0.45 (F 0.98, F2 1.00, p 0.030, k 4)
- final false regions with F >= 0.8 (5): w09 CC score 2.41 (F 0.83, F2 0.91, p 0.038, k 7), w12 CC score 1.34 (F 0.98, F2 0.98, p 0.167, k 3), w18 MLO score 1.08 (F 0.99, F2 0.99, p 0.077, k 3), w34 CC score 1.33 (F 1.00, F2 1.00, p 0.067, k 3), w34 CC score 0.41 (F 0.84, F2 0.89, p 0.300, k 4)
- TARGET groups with F2 >= 0.8 (17): w02 MLO score 3.69 (F 0.76, F2 0.87, p 0.312, k 6), w03 CC score 1.59 (F 0.80, F2 0.97, p 0.364, k 6), w07 CC score 6.56 (F 0.78, F2 0.85, p 0.615, k 6), w08 CC score 2.59 (F 1.00, F2 1.00, p 0.089, k 4), w08 MLO score 1.03 (F 1.00, F2 1.00, p 0.434, k 3), w11 CC score 3.47 (F 1.00, F2 1.00, p 0.467, k 5), w15 CC score 11.72 (F 0.82, F2 0.92, p 0.048, k 15), w15 MLO score 7.46 (F 0.95, F2 0.97, p 0.037, k 12), w17 CC score 1.77 (F 0.79, F2 0.98, p 0.034, k 9), w17 MLO score 2.12 (F 0.98, F2 0.98, p 0.219, k 6), w17 MLO score 0.45 (F 0.98, F2 1.00, p 0.030, k 4), w19 MLO score 7.65 (F 0.67, F2 0.84, p 0.071, k 11), w21 CC score 1.93 (F 0.71, F2 0.84, p 0.050, k 11), w25 CC score 13.36 (F 0.70, F2 0.86, p 0.061, k 17), w25 MLO score 6.89 (F 0.67, F2 0.89, p 0.152, k 10), w28 CC score 4.42 (F 0.65, F2 0.82, p 0.333, k 8), w34 MLO score 2.85 (F 0.67, F2 0.85, p 0.083, k 4)
- final false regions with F2 >= 0.8 (7): w09 CC score 2.41 (F 0.83, F2 0.91, p 0.038, k 7), w10 MLO score 0.68 (F 0.76, F2 0.90, p 0.036, k 11), w12 CC score 1.34 (F 0.98, F2 0.98, p 0.167, k 3), w18 MLO score 1.08 (F 0.99, F2 0.99, p 0.077, k 3), w34 CC score 1.95 (F 0.73, F2 0.86, p 0.032, k 16), w34 CC score 1.33 (F 1.00, F2 1.00, p 0.067, k 3), w34 CC score 0.41 (F 0.84, F2 0.89, p 0.300, k 4)

final false regions identified with a group: 15 of 15; not identified: none

## 4. Check figure

`/tmp/reviewM/presence/check.png` (script `presence_figure.py`): 6 groups, two 16 mm panels each, raw image with a local 1-99.5 % stretch.
Left: recent image around the group centroid, members as cyan circles (radius 0.5 mm). Right: prior image around c + t*, predicted member places
x* + q_i as circles coloured by the member ratio (green >= 0.8, yellow between, red <= 0.3; dashed circle = 1 mm).

| group | F | \|t*\| mm | what the panels show |
|---|---|---|---|
| false w18 MLO (1597, 2055), score 1.08 | 0.99 | 2.9 | the same large bright object (and a second one below it) is in both panels; the 3 predicted places lie on it |
| false w38 CC (1859, 2891), score 1.26 | 0.71 | 1.2 | the same coarse bright object is in both panels; the predicted places lie on it, member ratios between 0.3 and 0.8 |
| false w34 CC (1768, 1646), score 1.33 | 1.00 | 6.1 | a bright detail is at the predicted places in the prior panel; its shape differs from the 3 recent dots |
| false w31 MLO (668, 2477), score 3.61 | 0.64 | 13.5 | t* near the search limit; the prior panel shows no object resembling the 4 recent dots at the predicted places |
| TARGET w09 MLO (2018, 420), score 0.68 | 0.52 | 3.9 | a bright blob is at the same place in the prior panel; member ratios between 0.3 and 0.8 |
| TARGET w19 MLO (1351, 2940), score 7.65 | 0.67 | 9.0 | predicted places fall on faint scattered detail; 4 members >= 0.8, 1 member <= 0.3 |
