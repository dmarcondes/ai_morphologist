# P2 pattern measurement: what the displacement repetition adds to the spacing ring

Scripts (read-only on the lab): `reviews/P2_pattern_lib.py` (helpers), `P2_pattern_verify.py`, `P2_pattern_part1.py` + `P2_pattern_an1.py`,
`P2_pattern_pca.py`, `P2_pattern_misc.py`, `P2_pattern_part2.py` + `P2_pattern_an2.py`, `P2_pattern_check.py` (second computation).
Raw outputs: `/tmp/p2/pattern/part1.txt` (all Part 1 tables, every group x point kind x density), `pca.txt`, `misc.txt`, `part2.txt`, `check.txt`,
`disp_{morning,noon,afternoon}.png`; pickles `part1.pkl`, `part2.pkl`.

## 0. Verification of the starting counts
| answer rule | AP missed | AT missed | answers on no box | no-box answers by label 1 / 0 / -1 / 3 |
|---|---|---|---|---|
| L >= 0 (final) | 91 | 62 | 138 | 62 / 65 / 9 / 2 |
| L_sensor >= 0 (sensors only) | 118 | 107 | 101 | 40 / 50 / 9 / 2 |
| L_sensor + e_ring1 (lab law, one pass, my recomputation) | 94 | 70 | **134** (reported 135) | 61 / 62 / 9 / 2 |

Both reference counts reproduce exactly. The one-pass count differs from the lab's reported number by one answer on no box. I did not chase that.
The law is applied in 176/217 frames. The lab's d0 is reproduced to 1e-6 in all 176. e_ring1 (the lab's `_spacing_evidence`, imported read-only,
one pass, anchors = L_sensor >= 0) equals e_sp = L − L_sensor to 1e-15 in the 73 frames where the anchor set does not grow. In the 103 frames where it grows,
the two differ (up to 7 nats), as they should.

## Part 1: boxes alone, leave-one-box-out (156 frames with >= 6 boxes, 1542 held-out boxes)
Definitions as in the brief, with these choices:
- 2-px grid (cell centres at 1, 3, ...). Hard core rho < 0.45 is zeroed for every density, including p_unif; ln p/p_unif uses p_unif = 1/(frame area outside the core).
- f_bg is a histogram of rho over the grid (bin 0.05 d0, no smoothing).
- p_lat is evaluated exactly at query points (sum of Gaussians). Its normaliser comes from a bilinear deposit plus `gaussian_filter` on the grid, whose
  values are about 0.4% below the exact sum (a bias of about +0.004 nats, negligible).
- Excluded sites: any a_i + v within 0.3 d0 of any anchor.
- p_lat2 weight: the number of distinct generating anchors among all sites within s·d0 of the site (1 = supported by one anchor only).
- Controls: 20 uniform points outside the core and 20 points drawn from each ring density (cell ∝ density, jittered within the cell), per held-out box.
- 1.1% of held-out boxes (4.4% of AP) lie inside the hard core of another box (density 0 for every model). They are excluded from means and differences.
- ringA = (m 0, sigma 0.12); ringB = (m −0.15, sigma 0.27).

### ln[p(x_j)/p_unif] at the true held-out box (quantiles 5/25/50/75/95; mean)
| group (n) | ringA | ringB | lat s=.15 | lat .20 | lat .30 | lat2 .20 |
|---|---|---|---|---|---|---|
| all (1542) | −9.76 −0.50 1.52 2.48 3.19; 0.08 | −1.00 0.54 1.29 1.91 2.52; 1.13 | −2.40 0.59 1.52 2.22 3.12; 1.18 | −0.89 0.76 1.54 2.13 2.90; 1.36 | −0.14 0.85 1.55 2.06 2.68; 1.44 | −1.29 0.64 1.58 2.34 3.35; 1.41 |
| morning (538) | | −0.14 0.95 1.50 1.93 2.49; 1.38 | | −0.20 0.91 1.47 2.03 2.60; 1.40 | | −0.47 0.81 1.53 2.23 2.91; 1.42 |
| noon (654) | | −1.54 0.35 1.18 1.92 2.52; 0.98 | | −1.36 0.88 1.78 2.38 3.20; 1.50 | | −1.55 0.80 1.86 2.67 3.64; 1.62 |
| afternoon (350) | | −1.58 0.34 0.96 1.80 2.61; 1.03 | | −3.57 0.42 1.17 1.87 2.74; 1.05 | | −3.62 0.10 1.16 1.99 3.04; 1.02 |
| AP (342) | | −1.98 0.13 0.92 1.70 2.47; 0.91 | | −4.03 0.43 1.26 2.11 2.94; 1.23 | | −3.99 0.21 1.31 2.44 3.51; 1.36 |
| AT (1200) | | −0.81 0.70 1.39 1.95 2.52; 1.19 | | −0.53 0.89 1.60 2.13 2.85; 1.40 | | −0.93 0.78 1.62 2.31 3.26; 1.43 |

(The cells left empty, and every other group x density x control combination, are in `part1.txt`.)
The narrow ring (ringA, sigma 0.12) has a heavy lower tail on held-out boxes (5% at −9.8 nats). A held-out mine is often not at about 1 d0 from its nearest box,
for example at the end or edge of the strip. The wide ring (ringB) does not have this tail.

### ln[p_lat/p_ring] at the true held-out box: quantiles, mean, share with p_lat > p_ring (all)
| | 5% | 25% | 50% | 75% | 95% | mean | share lat > ring |
|---|---|---|---|---|---|---|---|
| lat.15 / ringA | −1.86 | −0.71 | 0.07 | 1.54 | 8.53 | 1.11 | 0.525 |
| lat.20 / ringA | −1.50 | −0.67 | −0.01 | 1.67 | 9.10 | 1.29 | 0.494 |
| lat2.15 / ringA | −2.29 | −0.76 | 0.31 | 1.65 | 8.31 | 1.14 | 0.588 |
| lat.15 / ringB | −2.18 | −0.39 | 0.28 | 0.84 | 1.61 | 0.05 | 0.608 |
| lat.20 / ringB | −1.09 | −0.21 | 0.29 | 0.75 | 1.58 | 0.23 | 0.644 |
| lat2.15 / ringB | −2.41 | −0.60 | 0.35 | 1.11 | 1.87 | 0.08 | 0.601 |

The large mean against ringA comes from ringA's tail, not from the lattice being sharp. On the median box, lat and ringA are equal.

### Headline: expected log-likelihood ratio, true held-out mine vs a non-mine drawn from p_ring, under p_lat
E_true[ln p_lat/p_ring] is the expected evidence that the lattice adds for a true mine. For a ring-distributed point the same quantity is −KL ≤ 0.
"mix" uses 0.9 p + 0.1 p_unif for both densities, to tame tails.

| group | ring | p_lat | E_true raw (median) | E at p_ring points raw (median) | E_true mix | E at ring pts mix |
|---|---|---|---|---|---|---|
| all | ringB | lat .15 | 0.05 (0.28) | −0.68 (−0.40) | 0.16 | −0.50 |
| all | ringB | lat .20 | **0.23** (0.29) | −0.38 (−0.30) | 0.24 | −0.32 |
| all | ringB | lat .30 | 0.31 (0.23) | −0.23 (−0.28) | 0.27 | −0.22 |
| all | ringB | lat2 .20 | 0.28 (0.39) | −0.56 (−0.51) | 0.30 | −0.47 |
| all | ringB | lat2 .30 | 0.39 (0.40) | −0.40 (−0.45) | 0.35 | −0.37 |
| all | ringA | lat .20 | 1.29 (−0.01) | −1.07 (−1.08) | 0.42 | −1.01 |
| morning | ringB | lat .20 | 0.01 (0.06) | −0.36 | 0.02 | −0.32 |
| noon | ringB | lat .20 | **0.53** (0.51) | −0.36 | 0.50 | −0.32 |
| noon | ringB | lat2 .20 | 0.64 (0.69) | −0.56 | 0.63 | −0.48 |
| afternoon | ringB | lat .20 | 0.03 (0.05) | −0.43 | 0.07 | −0.32 |
| AP | ringB | lat .20 | 0.32 (0.34) | −0.44 | 0.32 | −0.35 |
| AT | ringB | lat .20 | 0.21 (0.28) | −0.36 | 0.21 | −0.31 |

Against uniform control points, p_lat and p_ring both put most points at very low density (lat .20 / ringB: median −2.96, 25% −50 nats). Uniform points
are rejected by either density, so this is not the comparison that matters.

Second computation (`P2_pattern_check.py`, independent code: a 1-px grid, rho histogram bin 0.02, p_lat normaliser = exact erf integral of each Gaussian over the
frame minus an exact sum over core pixels, triple-loop site construction): see section "Check" below.

### Descriptive (frames with >= 8 boxes: 43 morning, 55 noon, 20 afternoon)
| | morning | noon | afternoon |
|---|---|---|---|
| sd2/sd1 (5/25/50/75/95%) | 0.38 0.41 0.50 0.59 0.81 | 0.29 0.42 0.54 0.60 0.64 | 0.47 0.51 0.57 0.68 0.73 |
| strip width max−min perp (d0), median [5–95%] | 2.17 [1.80–3.05] | 2.08 [1.86–2.57] | 2.87 [2.44–3.75] |
| strip length along axis (d0), median | 5.0 | 4.4 | 5.1 |
| lanes chosen by 1-D k-means + BIC (k = 1/2/3/4) | 0/0/15/28 | 0/0/10/45 | 0/0/13/7 |
| spacing between adjacent cluster centres (d0), 10/50/90% | 0.45 0.75 1.06 | 0.42 0.61 0.94 | 0.66 0.94 1.25 |

- The pooled perpendicular histogram at noon has three clear modes, at about −0.8, 0 and +0.75 d0 (`disp_noon.png`). Morning and afternoon are less clean.
- The BIC choice of 3–4 clusters overstates the number of lanes. A zig-zag lane (alternating offset of about 0.3 d0) splits into two clusters.
  "2 or 3 lanes" is consistent with the data, but the count is not robust.
- Nearest-neighbour displacement vectors in the PCA frame cluster in two families:
  - cross-lane: along ≈ 0–0.25, perp ≈ ±0.75–1.0 d0
  - along-lane with zig-zag offset: along ≈ 0.75–1.0, perp ≈ ±0.25–0.5 d0
- |v| is 0.82–1.31 d0 (5–95%, morning) and 0.61–1.45 (noon). The angle to the axis spreads over 3–87 degrees. The clusters are visible but broad.
  The coarse 2-D tables are in `pca.txt`.

## Part 2: the operator's own anchors (176 frames where the law applies)
The features are computed as follows:
- e_lat = ln[p_lat/p_unif] with the lab's anchors and d0 and the same hard core.
- For anchors, everything is leave-self-out: p_lat, the hull and the axis are built from the other anchors, with the lab's d0 kept.
- hull = distance to the convex hull of the anchors / d0 (0 inside).
- perp = |coordinate perpendicular to the anchors' principal axis| / d0.

### AUC, non-anchors with L_sensor in [−6, 0) (m12: mine = label 2 or 1; m2: label 2; non-mine = label 0)
| group | | e_sp | e_ring1 | e_lat.15 | e_lat.20 | lat.15−ring1 | lat.20−ring1 | −hull | in hull+0.5 | in hull+1 | −perp | n pos12 / pos2 / neg |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| morning | m12 | 0.848 | 0.846 | 0.783 | 0.792 | 0.735 | 0.715 | 0.824 | 0.686 | 0.789 | 0.742 | 248/94/12088 |
| | m2 | 0.897 | 0.897 | 0.852 | 0.869 | 0.785 | 0.768 | 0.815 | 0.659 | 0.797 | 0.738 | |
| noon | m12 | 0.826 | 0.827 | 0.694 | 0.702 | 0.659 | 0.656 | 0.914 | 0.850 | 0.858 | 0.888 | 204/65/16899 |
| | m2 | 0.939 | 0.943 | 0.947 | 0.955 | 0.885 | 0.871 | 0.907 | 0.839 | 0.862 | 0.913 | |
| afternoon | m12 | 0.823 | 0.858 | 0.813 | 0.816 | 0.725 | 0.702 | 0.799 | 0.719 | 0.741 | 0.777 | 118/26/11395 |
| | m2 | 0.863 | 0.892 | 0.854 | 0.861 | 0.770 | 0.745 | 0.798 | 0.747 | 0.719 | 0.730 | |
| all | m12 | 0.834 | 0.840 | 0.758 | 0.767 | 0.706 | 0.694 | 0.849 | 0.748 | 0.801 | 0.801 | 570/185/40382 |
| | m2 | 0.910 | 0.914 | 0.887 | 0.901 | 0.817 | 0.801 | 0.838 | 0.729 | 0.804 | 0.799 | |

A note on reading the lat−ring1 columns: lat−ring1 > 0.5 means e_lat carries some ranking information that e_ring1 lacks. It is not a gain in the combined
evidence. To first order, e_lat and e_ring1 are two summaries of the same geometry. On non-anchors, e_lat by itself ranks below e_ring1 (0.77 vs 0.84 all).

### AUC, anchors (L_sensor >= 0), leave-self-out (true 1450 / label-2 1414 vs false 35)
| group | e_sp | e_ring1 | e_lat.15 | e_lat.20 | lat.20−ring1 | −hull | in hull+1 | −perp |
|---|---|---|---|---|---|---|---|---|
| morning (501 / 15) | 0.795 | 0.792 | 0.852 | 0.865 | 0.698 | 0.751 | 0.627 | 0.671 |
| noon (596 / 13) | 0.849 | 0.875 | 0.872 | 0.885 | 0.646 | 0.735 | 0.717 | 0.801 |
| afternoon (353 / 7) | 0.744 | 0.748 | 0.709 | 0.809 | 0.418 | 0.828 | 0.798 | 0.524 |
| all | 0.803 | 0.814 | 0.839 | **0.861** | 0.621 | 0.760 | 0.693 | 0.683 |

The m2 values are within 0.01 of these and are given in `part2.txt`. False anchors get lower e_lat than true ones (AUC 0.86 at s = .20, against 0.81 for the ring).
These AUCs rest on only 35 false anchors (7–15 per session), so session differences are noise.

### Extent: answers (L >= 0) outside the strip (applied frames; anchors leave-self-out)
| label of answer | n | outside hull+0.5 d0 | outside hull+1 d0 | perp > 1.5 d0 | perp > 1.5 or outside hull+1 |
|---|---|---|---|---|---|
| 2 (best object of a box) | 1486 | 0.398 (591) | 0.095 (141) | 0.100 (148) | 0.158 |
| 1 (mine, no box) | 58 | 0.276 | 0.069 | 0.121 | 0.138 |
| 0 (not a mine) | 50 | 0.720 (36) | 0.180 (9) | 0.420 (21) | 0.460 |

By session, label 0 vs label 2 for perp > 1.5:

| session | label 0 | label 2 |
|---|---|---|
| morning | 0.48 (11/23) | 0.07 (38/517) |
| noon | 0.44 (4/9) | 0.06 (38/614) |
| afternoon | 0.33 (6/18) | 0.20 (72/355) |

False answers do lie off the strip more often. But in absolute numbers, 21 false answers beyond 1.5 d0 sit against 148 true ones. The hull+0.5 criterion is inflated
for anchors by the leave-self-out construction: an edge anchor always lies outside the hull of the others.
Only 50 of the 65 label-0 no-box answers are in applied frames. The other 15 are in frames where the law does not apply.

### What-if: L'' = L_sensor + clip(ln[(1−eta) p_lat/p_unif + eta], ln eta, hi), one pass, eta 0.015 / 0.103 (non-anchor / anchor)
| rule | AP missed | AT missed | no box | total | morning | noon | afternoon | no-box by label 1 / 0 / −1 / 3 |
|---|---|---|---|---|---|---|---|---|
| sensors only | 118 | 107 | 101 | 326 | | | | 40/50/9/2 |
| lab law, one pass (recomputed) | 94 | 70 | 134 | 298 | 21/50/63 | 51/3/18 | 22/17/53 | 61/62/9/2 |
| lab final | 91 | 62 | 138 | 291 | 21/44/67 | 48/3/18 | 22/15/53 | 62/65/9/2 |
| lat s=.15, hi=inf | 91 | 77 | 132 | 300 | 22/60/53 | 46/3/27 | 23/14/52 | 63/58/9/2 |
| lat s=.15, hi=3 | 92 | 77 | 130 | 299 | 22/60/52 | 47/3/27 | 23/14/51 | 63/56/9/2 |
| lat s=.15, hi=2 | 98 | 79 | 122 | 299 | 22/62/51 | 53/3/25 | 23/14/46 | 62/49/9/2 |
| lat s=.20, hi=inf | 86 | 70 | 143 | 299 | 21/53/60 | 44/3/29 | 21/14/54 | 67/65/9/2 |
| lat s=.20, hi=3 | 87 | 70 | 142 | 299 | 21/53/60 | 45/3/29 | 21/14/53 | 67/64/9/2 |
| lat s=.20, hi=2 | 93 | 72 | 135 | 300 | 21/55/59 | 51/3/28 | 21/14/48 | 66/58/9/2 |

The brief left the clip bounds open. lo = ln eta is the natural floor of the mixture, and I report hi = inf, 3 and 2. Session cells are AP/AT/no-box.
The lattice what-if replaces the ring (it is not added to it). It lands at 299–300 total errors against the ring's 298 (one pass) and 291 (final). It trades errors between
kinds and sessions (for example, noon AP 44–46 vs 51, but noon no-box 27–29 vs 18, and morning AT 53–60 vs 50) and does not reduce the total.

## Check (second independent computation of the headline)
`P2_pattern_check.py` is an independent implementation:
- 1-px grid, with its own rho histogram (bin 0.02) and its own core;
- the p_lat normaliser is the exact erf integral of each Gaussian over the frame, minus an exact sum over core pixels;
- sites are built by explicit loops.

It gives, over the same 1525 held-out boxes outside the core:

| quantity | main | check |
|---|---|---|
| E[ln p_lat.20/p_ringB] | 0.234 | **0.216** |
| median | 0.293 | 0.274 |
| share > 0 | 0.644 | 0.633 |
| E[ln p_ringB/p_unif] | 1.13 | 1.131 |
| E[ln p_lat.20/p_unif] | 1.36 | 1.347 |

The headline agrees to within 0.02 nats. The residual comes from grid resolution and binning.

## What failed / caveats
- Lane counting by gaps (> 0.4 d0) and by k-means + BIC both overcount (zig-zag offsets split lanes). The "2 or 3 lanes" statement rests on the pooled noon histogram and the pictures.
- The one-pass lab law gives 134 answers on no box here against the reported 135 (one point). Not investigated.
- My first launch briefly ran two pools at once (about 12 processes for about 1 minute) before I killed and reran Part 2 alone. The results are unaffected.
- p_lat2 (agreement weighting) is implemented as defined above. It adds about 0.05–0.1 nats over p_lat.

## Five-line summary (facts)
1. From the boxes alone, the displacement-repetition density predicts a held-out mine better than the wide ring, by E[ln p_lat/p_ring] = +0.23 nats (independent recomputation: +0.22) (s = 0.20; +0.31 at s = 0.30; +0.28 to +0.39 with agreement weighting). Ring-distributed decoys score −0.38. The median gain is +0.29, and lat beats ring for 64% of boxes.
2. The gain is concentrated at noon (+0.53 nats; +0.64 weighted). It is about 0 in the morning (+0.01) and afternoon (+0.03). AP +0.32, AT +0.21.
3. The pattern is a strip: box sd2/sd1 median 0.50–0.57, width about 2–3 d0, length about 4.5–5 d0. NN displacements fall in two broad families (cross-lane perp about ±0.8 d0; along-lane about 0.9 d0 with a ±0.3 d0 zig-zag offset).
4. With the operator's own anchors, e_lat does not rank non-anchor candidates better than the lab's ring (AUC 0.77 vs 0.84, mine = 2 or 1). It ranks the 35 false anchors slightly better (0.86 vs 0.81). Off-strip position (perp > 1.5 d0) flags 42% of label-0 answers but also 10% of label-2 answers (21 vs 148).
5. Replacing the ring by the lattice in a one-pass what-if gives 86–98 AP / 70–79 AT / 122–143 no-box (299–300 total) against the ring's 94/70/134 (one pass) and final 91/62/138. The extra precision does not reduce the error count.
