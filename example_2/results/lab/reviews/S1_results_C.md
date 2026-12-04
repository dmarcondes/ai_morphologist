# S1-C: geometry of the targets and the operator's sub-threshold candidates (217 January frames, round_1)

Scripts: `reviews/S1_C_common.py` (loading, matching, scale), `S1_C_c1.py`, `S1_C_c2.py`, `S1_C_c3.py`, `S1_C_c45.py`, `S1_C_c5.py`.
Full rows: `/tmp/S1/C_c1_frames.tsv`, `C_scale.tsv`, `C_layout_frames.tsv`, `C_pair_corr.tsv`, `C_candidates.tsv`, `C_tables_AB.tsv`, `C_false_alarms.tsv`, `C_rule_grid.tsv`, figure `C_hist_s.png`.

## C1. Matching
Distance from a point to an inclusive box is the Euclidean distance to the rectangle [y0,y1]x[x0,x1] (0 inside), and a point finds the box if that distance is <= 2. Answers are taken in descending score order, and each takes the nearest still-unmatched box within 2 px.
**Totals are 149 AP missed, 128 AT missed, 45 false, and all 217 frames match `errors_by_frame.csv` exactly (0 frames differ).**

## C2. Scale
s = median geometric-mean size ((h+1)(w+1))^0.5 of the AT boxes that do not touch the border. 214 frames have such a box. In the 3 frames that do not, I used the AP interior median x 2.12 (the median AT/AP ratio over the 148 frames that have both). No frame was skipped.

Histogram of s (2 px bins, count per bin):
```
 6-8 2 | 8-10 3 | 10-12 4 | 12-14 10 | 14-16 15 | 16-18 19 | 18-20 24 | 20-22 12 | 22-24 7
24-26 18 | 26-28 24 | 28-30 12 | 30-32 7 | 32-36 0 | 36-38 3 | 38-40 5 | 40-42 6 | 42-44 12
44-46 10 | 46-48 7 | 48-50 7 | 50-52 4 | 52-54 1 | 54-58 3
```
Reading: s is not a continuum. It has peaks near 18, 27 and 43 px, a small shoulder at 12-14, and an empty gap at 32-36. The groups are broad and the low ones overlap, and the peaks sit somewhat off the expected 46/23/15/11, so frame height can only be partly told from s. The 20 m and 15 m groups (s about 11-20) are not separable.

Within-frame CV of AT sizes (194 frames with at least 2 interior AT): percentiles 5/25/50/75/95 = 0.04/0.10/0.13/0.16/0.20.

size/s per class (interior boxes):

| class | n | p5 | p25 | p50 | p75 | p95 |
|---|---|---|---|---|---|---|
| ap_plastic | 269 | 0.30 | 0.41 | 0.50 | 0.60 | 1.02 |
| ap_metal | 117 | 0.25 | 0.34 | 0.41 | 0.47 | 0.59 |
| at_plastic | 1117 | 0.78 | 0.91 | 1.00 | 1.09 | 1.26 |
| at_metal | 170 | 0.80 | 0.90 | 0.97 | 1.03 | 1.16 |
| AP all | 386 | 0.28 | 0.39 | 0.46 | 0.56 | 0.99 |
| AT all | 1287 | 0.78 | 0.91 | 1.00 | 1.08 | 1.25 |

Reading: once s is known, the radius (half the size, 5-95 %) is **0.39-0.63 s for an AT mine and 0.14-0.50 s for an AP mine** (0.14-0.30 s for p5-p75 of AP). The upper AP tail (ap_plastic at p95 is about 1.0 s) overlaps AT.

## C3. Layout (box centres)
(a) Nearest-neighbour distance / s:

| group | n | p1 | p5 | p25 | p50 | p75 | p95 | p99 |
|---|---|---|---|---|---|---|---|---|
| all | 1757 | 1.41 | 1.65 | 2.71 | 3.13 | 3.66 | 4.55 | 5.74 |
| morning | 625 | 2.17 | 2.45 | 2.86 | 3.23 | 3.61 | 4.41 | 4.83 |
| noon | 702 | 1.18 | 1.53 | 2.35 | 2.89 | 3.26 | 3.98 | 4.42 |
| afternoon | 430 | 1.40 | 2.26 | 2.98 | 3.75 | 4.22 | 5.37 | 6.79 |
| s<14 | 148 | 2.55 | 2.72 | 3.10 | 3.63 | 4.04 | 5.55 | 6.96 |
| 14-20 | 621 | 1.18 | 2.11 | 2.66 | 3.01 | 3.43 | 4.28 | 4.98 |
| 20-32 | 660 | 1.43 | 1.60 | 2.69 | 3.13 | 3.57 | 4.38 | 5.29 |
| >32 | 328 | 1.41 | 1.54 | 2.61 | 3.30 | 3.85 | 4.82 | 5.76 |

(b) g(d/s): observed pair histogram divided by the mean of 200 uniform-random simulations, with the same n per frame over the whole 512x640 frame.

| d/s | 0-0.5 | 0.5-1 | 1-1.5 | 1.5-2 | 2-2.5 | 2.5-3 | 3-3.5 | 3.5-4 | 4-4.5 | 4.5-5 | 5-6 | 6-7 | 7-7.5 | 7.5-10 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| g | 0.00 | 0.06 | 0.33 | 0.70 | 1.21 | 3.78 | 4.88 | 4.50 | 3.53 | 2.70 | 2.6 | 2.1-2.4 | 2.11 | 1.4-1.6 |

Reading: there is a hard core below about 2 s and a strong first-neighbour peak at 3-3.5 s. The level of 1.4-2.5 beyond 5 s is the clustering of the field into part of the frame (see (d)), not a lattice. No second peak at about 6 s is visible, beyond a mild step near 7 s.

(c) Grid test (118 frames with >= 8 boxes). For the directions to the 2 NN modulo 90 deg, the median |mean exp(4i theta)| is 0.32 observed vs 0.26 for random points. Only 7.6 % of frames exceed their own random 95th percentile (5 % expected), so there is **no square-grid orientation**. The per-frame CV of NN distance has median 0.15 (p10-p90 0.11-0.33) vs 0.52 for random points, so the spacing is **very regular but not lattice-oriented**. The layout is a hard-core, roughly equal-spacing layout (about 3.1 s).

(d) Convex hull of boxes / frame area (frames with >= 3 boxes), percentiles 5/25/50/75/95:
s<14: 0.01/0.02/0.05/0.06/0.06 (n=17); 14-20: 0.02/0.06/0.09/0.12/0.16 (56); 20-32: 0.04/0.09/0.12/0.20/0.31 (77); >32: 0.10/0.18/0.28/0.34/0.47 (52).
Reading: the mines occupy a small patch, 5-30 % of the frame at the median, and less when the drone is higher.

(e) For each AP, the distance to the nearest AT / s (n=393) has percentiles 1/5/25/50/75/95/99 = 1.47/1.67/2.68/3.32/4.03/5.36/6.30. This is the same distribution as the overall NN spacing: **AP mines are slots of the same spaced layout, not placed between ATs at a special offset**. The nearest neighbour has the same exact class in 49.0 % of cases vs 50.5 % by chance, and the same AP/AT type in 67.1 % vs 69.5 % by chance: **no class clustering**.

## C4. Sub-threshold candidates (score in [-8,0), d = distance to nearest confident answer / s)
"on" = within 2 px of a target not found by the answers (the highest-scoring object per such target). 30 duplicates are excluded. Objects lying on already-found targets would be false if answered, so they count as non-target. They are shown separately ("onF") and included in the ratio denominator: ratio = on/(non+onF).

Table A (by d/s):

| d/s | non | onF | on | ratio |
|---|---|---|---|---|
| [0,1) | 2558 | 165 | 0 | 0 |
| [1,2) | 11981 | 3 | 21 | 0.0018 |
| [2,3) | 10016 | 0 | 119 | 0.0119 |
| [3,4) | 7318 | 0 | 61 | 0.0083 |
| [4,6) | 12268 | 0 | 46 | 0.0037 |
| [6,10) | 18524 | 0 | 3 | 0.0002 |
| [10,inf) | 28775 | 0 | 8 | 0.0003 |

Table B (by score):

| score | non | onF | on | ratio |
|---|---|---|---|---|
| [-8,-4) | 86227 | 153 | 54 | 0.0006 |
| [-4,-2) | 5007 | 15 | 109 | 0.022 |
| [-2,-1) | 165 | 0 | 44 | 0.27 |
| [-1,0) | 41 | 0 | 51 | 1.24 |

Reading: position alone multiplies the odds by about 5-60x against the far field (peak at 2-3 s, consistent with the 3.1 s spacing), but the base odds are about 0.003, so position helps only in combination with score. Score is far more selective: in [-1,0), on-target objects already outnumber non-target ones.

Table C: highest-scoring output object on each of the 277 missed targets.

| class/session | none | <-8 | [-8,-4) | [-4,-2) | [-2,-1) | [-1,0) |
|---|---|---|---|---|---|---|
| AP morning | 0 | 2 | 11 | 7 | 3 | 0 |
| AP noon | 3 | 0 | 19 | 40 | 9 | 11 |
| AP afternoon | 1 | 0 | 6 | 20 | 9 | 8 |
| AT morning | 3 | 1 | 14 | 33 | 17 | 23 |
| AT noon | 0 | 0 | 2 | 0 | 2 | 5 |
| AT afternoon | 9 | 0 | 2 | 9 | 4 | 4 |
| **AP total (149)** | 4 | 2 | 36 | 67 | 21 | 19 |
| **AT total (128)** | 12 | 1 | 18 | 42 | 23 | 32 |

Reading: 258/277 missed mines have a candidate in [-8,0), and 95 are within 2 log-odds of threshold. Only 16 (12 AT, 9 of them in the afternoon) have no candidate at all. No missed target carries a >= 0 answer that was taken by another target.

Table D: the 45 false alarms. Their score percentiles 0/25/50/75/100 are 0.11/0.67/1.52/3.71/12.25.
- Distance to the nearest other confident answer / s, percentiles 0/10/25/50/75/90/100: 0.28/1.33/2.65/3.47/4.40/6.5/17.3. 6 of the 45 lie more than 6 s away. For the 1486 found targets the median is 3.26 (p10-p90 2.51-4.33) and 26 lie more than 6 s away.
- Distance to the nearest target box / s: 0.09/0.99/2.0/2.8/4.85/12.9/35.2.
- **7/45 false alarms are isolated (more than 6 s from every target), vs 8/1486 found targets whose answer is more than 6 s from every other box.**

Reading: most false alarms sit inside the mine layout at normal spacing, so position does not distinguish them. The isolated ones (16 %) are a clear minority, though isolation is about 30x rarer for true answers.

## C5. Rule R(dlo,dhi,L0): add score in [L0,0) if d to the original confident set is in [dlo s, dhi s] and the object is not within 1.0 s of an already kept higher-scoring point (processed in descending score)
The target-free scale is s_hat = median NN distance among the confident answers / 3.1. For the 22 frames with fewer than 3 confident answers I used the global median of s_hat. s_hat/s percentiles 5/25/50/75/95 are 0.63/0.93/1.05/1.19/1.47, the log-correlation is 0.77, and 71 % of frames are within 25 %.

Errors are given as AP missed / AT missed / false = total, with the number of points added in brackets.

| L0 | (dlo,dhi) | target s | s_hat |
|---|---|---|---|
| baseline | - | 149/128/45 = 322 | 149/128/45 = 322 |
| -1 | (1.2,4.5) | 132/101/63 = 296 [+62] | 130/97/61 = **288** [+66] |
| -1 | (1.2,6) | 130/96/74 = 300 [+80] | 130/97/67 = 294 [+72] |
| -1 | (0,6) | 130/96/76 = 302 | 130/97/71 = 298 |
| -2 | (1.2,4.5) | 112/81/135 = 328 | 111/75/139 = 325 |
| -2 | (1.2,6) | 109/74/171 = 354 | 110/74/156 = 340 |
| -2 | (0,6) | 109/74/186 = 369 | 109/74/171 = 354 |
| -3 | (1.2,4.5) | 78/63/389 = 530 | 75/55/389 = 519 |
| -3 | (1.2,6) | 73/54/485 = 612 | 72/54/456 = 582 |
| -3 | (0,6) | 73/54/519 = 646 | 71/54/497 = 622 |
| -4 | (1.2,4.5) | 52/49/1176 = 1277 | 49/39/1173 = 1261 |
| -4 | (1.2,6) | 46/37/1441 = 1524 | 46/37/1378 = 1461 |
| -4 | (0,6) | 46/37/1538 = 1621 | 45/37/1487 = 1569 |

Reading: only L0 = -1 lowers the total, from 322 to 288-302, with about 45 more mines found for about 20 more false alarms. At L0 <= -2, false alarms grow faster than misses fall. The target-free s_hat behaves the same as, and here slightly better than, target-based s. This is in-sample on January data, so it is a diagnosis, not a validated rule.

## Deviations / choices
- C2: the 3 frames without an interior AT use the AP fallback (x2.12) rather than border-touching AT boxes.
- C3b: the random reference is uniform over the whole frame, so g > 1 at large d reflects the field occupying a small patch.
- C3c: theta uses vectors to the 2 NN of each box, pooled per frame.
- C3e: "chance" for class is the mean share of the same class among the other boxes in the frame.
- C4: d = inf for frames with no confident answer (put in [10,inf)). Objects on already-found targets are counted as non-target (onF column). "On target" picks the nearest unfound box if several apply.
- C4 Table D "found targets isolated" uses the distance from the matched answer to every other box.
- C5: d is measured to the original confident set, the 1.0 s exclusion is measured against all points kept so far, and scoring uses the standard matching with the added points' own scores.
