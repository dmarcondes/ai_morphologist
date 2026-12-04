# r2_rod: rod, tram-track and fine-linear measures per region (round 2)

Scripts: `reviews/S_scripts/r2_rod_measure.py` (measurements, figures; `R2ROD_HH=strict` for the secondary run),
`reviews/S_scripts/r2_rod_report.py` (this file). Data: `r2_rod.csv` (one row per region, primary),
`r2_rod_objects.csv` (one row per object, primary), `r2_rod_strictHH.csv` / `r2_rod_objects_strictHH.csv` (secondary
object rule, see deviation D2). Figures: `reviews/S_fig/r2/rod/r2_rod_<kind>_<woman>_<view>_<i>.png` (primary) and
`r2_rod_strictHH_*.png` (secondary).

## Sets

The 53 recent cases of `reviews/S_fig/r2/cases/index.csv` (14 false answer regions, 5 missed targets, 34 found
targets), joined to `reviews/S_results/r2_cases.json` for the organiser's answer region (found and false cases) or the
target component (missed cases). In addition all 30 answer regions (score ≥ region_threshold) on the PRIOR images
(kind `prior`). Total 83 regions.

## Definitions used

- **J**: the lab's noise-equalised image (`detect.anamorphosis`, octave 0), computed as in `detect.grains`: image field,
  breast mask, grid-aligned box, J = Φ(G₁ * image), where Φ makes the level-conditional robust s.d. of the DoG(1,2) band
  equal to 1. So J is in the lab's noise units. J is smoothed by a Gaussian of σ = 1 px. mm are converted with each
  image's pixel size (0.07 or 0.065238 mm).
- **T** = J − opening of J by a flat disc, computed in a window around each region (half-size = farthest seed point +
  3 + 15 + 6 mm). The disc is `detect.disc(d)` with d the odd pixel count nearest 3.0 mm: 43 px (3.01 mm) at 0.07 mm,
  45 px (2.94 mm) at 0.065238 mm. The opening is exact: chord decomposition, checked equal to scipy's grey_opening.
  T is set to 0 outside the breast mask.
- **Seeds**: the answered operator points (score ≥ mc_threshold) inside the answer region (missed target: inside the
  target component), plus every answered point within 8 mm of the region's centroid. Centroids: the answer region for
  false, found and prior cases, the target component for missed cases. For found cases the answer-region centroid
  differs from the index.csv centre, which is the target centroid. Both are in the CSV (`cy,cx` vs `region_cy,region_cx`).
- **Objects**: for each seed, m = the maximum of T within 0.3 mm; object = the 8-connected component of {T ≥ m/2}
  containing that maximum, inside a 6 × 6 mm window centred on it. Components that share any pixel are merged into one
  object (their union), with peak = the larger m. This covers points that fall in the same component, and also
  overlapping sets. The primary run modifies this rule (D2).
- Per object: area; L = maximum Feret diameter on the pixel corners; W = 2 × the maximum of the Euclidean distance
  transform (EDT); W_med = 2 × the median EDT on the skeleton (skimage skeletonize); L/W; principal-axis angle (PCA of
  the pixels; degrees counter-clockwise from the image +x axis on the displayed image); peak m; mean T. Beadedness =
  regional maxima of T on the skeleton graph (8-adjacency) whose dynamic (prominence along the skeleton) is ≥ 0.25 m.
  The highest maximum of each skeleton piece always counts.
- **Group**: principal axis by PCA of the object centroids (equal weights). E1, E2 = ranges of the centroids along and
  across that axis; linearity = E2/E1. n = 1 gives E1 = 0 and linearity undefined. n = 2 gives linearity 0.
- **Rod**: W ≥ 0.5 mm, L/W ≥ 2, and object axis within 25° of the group axis. With n = 2 the group axis is the line
  joining the centroids. With n = 1 there is no track: the rod test uses shape only, and `track_defined` = 0.
  Fractions are shares of Σ(area × mean T): rod fraction (rods), coarse fraction (W ≥ 0.5 mm), fine fraction
  (W < 0.35 mm). Satellites = fine objects whose centroid lies > 0.5 mm from the principal axis (undefined for n = 1).
- **Tram pairs (i)**: pairs among objects with L/W ≥ 2.5 that are parallel within 20°, have a perpendicular offset
  between centroids of 0.6–3 mm (measured on the normal of the mean direction), and overlap by at least half the
  shorter one. Overlap uses the projections of their pixels on the mean direction.
- **Line map (ii)**: R = max over 12 orientations (0, 15, …, 165°) of the opening of T by a line segment of length
  1.5 mm (odd px count: 21 or 23). The map is R ≥ threshold (D1) inside the breast, 8-connected components, keeping those
  with maximum Feret diameter L ≥ 1.5 mm. Components touching the 6 mm disc around the group centroid (the mean of the
  object centroids) are clipped to the disc. Tram pairs (ii) = parallel pairs of the clipped pieces (same criteria as
  (i), no L/W condition). Line length = skeleton length of the clipped pieces (4-links 1 px, diagonal links √2 px).
- **Track continuation**: a straight line (the group's PCA line) through the object centroids, and a parabola
  v = a + bu + cu² in the PCA frame if n ≥ 4. Each is extended 15 mm beyond both ends of the centroids' extent.
  Counted: answered points that are not seeds of the group's objects, and separately line components (whole map, not
  clipped), lying within 1 mm of the extended curve with their nearest curve parameter outside the group's extent.
  Span = from the farthest such item on one side to the farthest on the other, walking outward from the group's extent
  and stopping at the first gap > 8 mm. With no continuation, span = E1. For line components, the items are their
  pixels near the curve. The table shows the straight-line results. Parabola results are in the CSV (`*_parab`).
  With n = 1 the track is the object's own axis.

## Deviations and problems (read before the numbers)

- **D1. Line-map threshold.** "R ≥ 4 noise s.d." with the lab's noise unit (R ≥ 4 J units) saturates. It covers 49–73 %
  of the breast pixels inside the 6 mm disc of every region (median 64 %; column `strict_frac6`). The robust s.d. of T
  over breast pixels is 2.4–6.4 J units (median 4.0; column `sdT`), which comes from tissue texture, not from noise.
  The strict map is one mesh, so pairs and lengths cannot be measured on it. Adopted instead: R ≥ 4 × sdT, with sdT =
  1.4826 × MAD of T over the window's breast pixels (column `line_thr`, 9.5–25.8 J units). The "robust equivalent"
  of the request is read as a robust s.d. of the image, texture included. With this threshold the line map keeps
  mostly calcified structure. Non-calcified vessel and duct walls largely fall below it, so 5(ii) and the line-component
  continuation measure calcified or very bright tracks only.
- **D2. Half-height objects (primary = "own-peak" rule).** The rule as written breaks on weak seeds. A seed with a low
  peak (m ≈ 15–25 J units, i.e. about 3–5 × sdT … m/2 ≈ 2 sdT) gets a half-height set that floods the tissue bed, and
  the union then absorbs everything. On w15 MLO found, the 13 seeds became ONE object of 29.8 mm², L = 11.3 mm,
  W = 2.21 mm (secondary figure `r2_rod_strictHH_found_w15_MLO_1.png`). On w23 CC false (2466,1165), 9 seeds became one
  object of 15 mm², L = 11.7 mm, W = 1.58 mm. Primary rule: the set never contains a pixel brighter than its own peak.
  (a) The seed's maximum is first climbed to its regional maximum. (b) If the m/2 component reaches a brighter pixel,
  find the saddle level s. If m − s ≥ 0.25 m (a distinct maximum, the same 25 % used for beadedness), the object is the
  component just above s. Otherwise the seed belongs to the brighter structure: restart from that structure's maximum.
  Then merge by shared pixels as above. Both rules are run in full. Every count in the summary is given for both.
- **D3. Width bias.** W = 2 × max EDT, as specified. The EDT is the distance from a pixel centre to the nearest
  background pixel centre, so W exceeds the inscribed diameter by about 1 pixel (0.065–0.07 mm). A 1-px line gets
  W = 0.14 mm. The corrected value W − px is given per object (`W_corr_mm`). The rod and coarse threshold W ≥ 0.5 mm
  thus corresponds to a corrected width ≥ 0.43 mm. J is also smoothed (σ = 1 px) before T, which widens the
  half-height sets slightly.
- **D4.** Seed points whose 0.3 mm maximum has T ≤ 0 are dropped. The figures are centred on the region centroid used
  for the measurements (answer region for found cases), not on the target centroid of index.csv.


## Table (primary: own-peak half-height objects), all regions, sorted by kind

Columns: cy, cx = case centre of index.csv (prior: answer-region centroid); score = operator region score; n = objects; E1 = extent of object centroids along the principal axis; lin = E2/E1; med W / max W = median / max object width (2 × max EDT, mm); rod / coarse / fine frac = share of Σ area × mean T; sat = fine objects > 0.5 mm off the axis; max beads = max beadedness; tram (i) objects / (ii) line comps; line len 6mm = skeleton length of line comps within 6 mm (mm); cont pts / cont lines = answered points / line comps within 1 mm of the straight track extended 15 mm, outside the group; span = track length with gaps ≤ 8 mm (points / line comps). Parabola variants, thresholds, sdT, E2 and the strict line-map coverage are in r2_rod.csv.

| kind | woman | view | cy | cx | score | n | E1 mm | lin E2/E1 | med W | max W | n_rod | rod frac | coarse frac | fine frac | sat | max beads | tram (i) | tram (ii) | line len 6mm | cont pts | cont lines | span pts mm | span lines mm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| false | w02 | MLO | 225 | 481 | 0.66 | 5 | 7.6 | 0.09 | 0.42 | 0.70 | 1 | 0.54 | 0.85 | 0.05 | 0 | 3 | 0 | 1 | 17.5 | 1 | 3 | 11.5 | 25.4 |
| false | w09 | CC | 1812 | 1464 | 0.90 | 3 | 4.5 | 0.67 | 0.89 | 1.09 | 2 | 0.59 | 1.00 | 0.00 | 0 | 3 | 0 | 0 | 5.9 | 0 | 1 | 4.5 | 4.9 |
| false | w12 | CC | 1332 | 2607 | 0.63 | 3 | 2.7 | 0.19 | 0.67 | 1.04 | 1 | 0.48 | 0.96 | 0.04 | 0 | 4 | 0 | 0 | 27.3 | 0 | 4 | 2.7 | 15.4 |
| false | w12 | CC | 3320 | 2846 | 0.13 | 3 | 2.3 | 0.36 | 0.52 | 0.65 | 2 | 0.95 | 0.95 | 0.00 | 0 | 1 | 1 | 0 | 0.5 | 0 | 1 | 2.3 | 2.3 |
| false | w12 | MLO | 2566 | 2646 | 0.63 | 2 | 0.9 | 0.00 | 0.40 | 0.54 | 0 | 0.00 | 0.90 | 0.10 | 0 | 2 | 1 | 0 | 1.6 | 0 | 1 | 0.9 | 0.9 |
| false | w13 | CC | 3089 | 56 | 2.05 | 9 | 7.3 | 0.64 | 0.50 | 0.79 | 5 | 0.73 | 0.94 | 0.01 | 1 | 1 | 1 | 0 | 1.6 | 0 | 2 | 7.3 | 8.1 |
| false | w14 | MLO | 2759 | 1058 | 0.63 | 4 | 4.0 | 0.46 | 0.28 | 0.41 | 0 | 0.00 | 0.00 | 0.46 | 2 | 1 | 0 | 0 | 0.0 | 0 | 3 | 4.0 | 16.6 |
| false | w17 | MLO | 1501 | 1854 | 0.18 | 7 | 8.4 | 0.75 | 0.37 | 0.76 | 1 | 0.51 | 0.93 | 0.02 | 3 | 2 | 0 | 0 | 4.8 | 0 | 2 | 8.4 | 23.4 |
| false | w23 | CC | 2466 | 1165 | 0.88 | 5 | 10.0 | 0.16 | 0.42 | 0.58 | 1 | 0.55 | 0.55 | 0.05 | 1 | 3 | 1 | 0 | 7.8 | 1 | 4 | 16.1 | 25.4 |
| false | w23 | CC | 1987 | 1229 | 1.35 | 2 | 12.4 | 0.00 | 0.91 | 0.98 | 0 | 0.00 | 1.00 | 0.00 | 0 | 1 | 0 | 0 | 19.2 | 0 | 2 | 12.4 | 26.9 |
| false | w23 | MLO | 2616 | 951 | 1.35 | 5 | 13.7 | 0.09 | 0.59 | 1.09 | 3 | 0.94 | 0.94 | 0.01 | 0 | 2 | 0 | 0 | 14.7 | 0 | 3 | 13.7 | 16.5 |
| false | w25 | MLO | 2599 | 1100 | 1.25 | 8 | 13.9 | 0.60 | 0.42 | 0.70 | 0 | 0.00 | 0.76 | 0.04 | 1 | 2 | 0 | 0 | 5.3 | 0 | 3 | 13.9 | 28.9 |
| false | w28 | CC | 2184 | 128 | 0.65 | 9 | 13.8 | 0.04 | 0.50 | 0.85 | 5 | 0.89 | 0.89 | 0.03 | 0 | 2 | 0 | 0 | 3.0 | 1 | 2 | 17.3 | 18.6 |
| false | w34 | CC | 2069 | 1566 | 3.09 | 1 | 0.0 | – | 0.75 | 0.75 | 1 | 1.00 | 1.00 | 0.00 | – | 1 | 0 | 0 | 6.6 | 0 | 1 | 0.0 | 3.4 |
| missed | w01 | MLO | 1447 | 2738 | – | 1 | 0.0 | – | 0.90 | 0.90 | 1 | 1.00 | 1.00 | 0.00 | – | 1 | 0 | 0 | 6.3 | 0 | 2 | 0.0 | 7.4 |
| missed | w03 | MLO | 1826 | 1086 | – | 1 | 0.0 | – | 0.40 | 0.40 | 0 | 0.00 | 0.00 | 0.00 | – | 1 | 0 | 0 | 0.0 | 0 | 0 | 0.0 | 0.0 |
| missed | w08 | CC | 2801 | 1233 | – | 3 | 1.1 | 0.71 | 0.44 | 0.94 | 0 | 0.00 | 0.79 | 0.03 | 0 | 1 | 0 | 0 | 7.4 | 0 | 2 | 1.1 | 1.8 |
| missed | w09 | CC | 888 | 233 | – | 3 | 3.9 | 0.33 | 0.85 | 1.40 | 1 | 0.24 | 1.00 | 0.00 | 0 | 1 | 0 | 0 | 6.9 | 0 | 2 | 3.9 | 5.5 |
| missed | w11 | MLO | 2024 | 972 | – | 1 | 0.0 | – | 0.29 | 0.29 | 0 | 0.00 | 0.00 | 1.00 | – | 1 | 0 | 0 | 0.0 | 0 | 0 | 0.0 | 0.0 |
| found | w01 | CC | 2135 | 2956 | 2.07 | 4 | 1.4 | 0.68 | 0.57 | 0.75 | 1 | 0.61 | 0.92 | 0.03 | 0 | 1 | 0 | 0 | 5.5 | 0 | 1 | 1.4 | 2.8 |
| found | w02 | CC | 1549 | 583 | 5.87 | 7 | 10.2 | 0.75 | 0.42 | 1.07 | 0 | 0.00 | 0.87 | 0.03 | 1 | 1 | 0 | 0 | 9.4 | 0 | 2 | 10.2 | 21.9 |
| found | w02 | MLO | 1953 | 514 | 5.87 | 5 | 3.9 | 0.42 | 0.42 | 1.15 | 1 | 0.28 | 0.96 | 0.02 | 1 | 1 | 0 | 0 | 8.8 | 0 | 1 | 3.9 | 4.8 |
| found | w03 | CC | 1223 | 296 | 0.32 | 5 | 5.1 | 0.38 | 0.31 | 0.63 | 0 | 0.00 | 0.69 | 0.27 | 2 | 2 | 0 | 0 | 4.2 | 1 | 2 | 5.1 | 9.0 |
| found | w07 | CC | 1656 | 244 | 5.45 | 7 | 3.4 | 0.49 | 0.50 | 1.13 | 0 | 0.00 | 0.86 | 0.06 | 0 | 1 | 0 | 0 | 2.5 | 0 | 0 | 3.4 | 3.4 |
| found | w07 | MLO | 2608 | 107 | 10.56 | 7 | 3.9 | 0.47 | 0.42 | 0.63 | 0 | 0.00 | 0.26 | 0.03 | 1 | 2 | 0 | 0 | 0.0 | 0 | 0 | 3.9 | 3.9 |
| found | w08 | MLO | 2645 | 1339 | 2.79 | 4 | 5.7 | 0.11 | 0.57 | 0.90 | 1 | 0.43 | 0.92 | 0.04 | 0 | 1 | 0 | 0 | 11.5 | 0 | 1 | 5.7 | 9.8 |
| found | w09 | MLO | 2046 | 450 | 0.23 | 3 | 3.5 | 0.05 | 0.63 | 1.01 | 0 | 0.00 | 1.00 | 0.00 | 0 | 1 | 0 | 0 | 7.8 | 0 | 5 | 3.5 | 12.1 |
| found | w11 | CC | 2524 | 827 | 4.36 | 3 | 2.9 | 0.30 | 0.65 | 1.46 | 1 | 0.11 | 0.99 | 0.01 | 0 | 3 | 1 | 0 | 0.0 | 0 | 1 | 2.9 | 2.9 |
| found | w14 | CC | 1962 | 424 | 17.72 | 13 | 7.1 | 0.45 | 0.37 | 0.55 | 1 | 0.22 | 0.22 | 0.17 | 4 | 1 | 1 | 0 | 5.6 | 0 | 1 | 7.1 | 12.4 |
| found | w14 | MLO | 2674 | 334 | 17.72 | 14 | 9.2 | 0.67 | 0.44 | 0.99 | 2 | 0.43 | 0.66 | 0.07 | 4 | 3 | 0 | 0 | 0.0 | 1 | 0 | 13.0 | 9.2 |
| found | w15 | CC | 1411 | 2454 | 10.48 | 9 | 8.0 | 0.56 | 0.44 | 0.70 | 0 | 0.00 | 0.67 | 0.01 | 1 | 4 | 0 | 0 | 2.6 | 0 | 0 | 8.0 | 8.0 |
| found | w15 | MLO | 1748 | 2279 | 7.19 | 11 | 10.7 | 0.52 | 0.40 | 0.70 | 2 | 0.65 | 0.81 | 0.10 | 0 | 2 | 0 | 0 | 9.2 | 0 | 3 | 10.7 | 11.4 |
| found | w17 | CC | 1651 | 1460 | 5.96 | 4 | 6.9 | 0.26 | 0.52 | 1.33 | 2 | 0.96 | 0.96 | 0.00 | 0 | 3 | 1 | 0 | 23.9 | 0 | 4 | 6.9 | 34.5 |
| found | w17 | MLO | 2508 | 1362 | 5.96 | 6 | 3.3 | 0.31 | 0.38 | 1.31 | 0 | 0.00 | 0.96 | 0.01 | 0 | 2 | 1 | 0 | 13.6 | 2 | 2 | 3.3 | 3.8 |
| found | w18 | CC | 1439 | 2031 | 0.13 | 1 | 0.0 | – | 0.94 | 0.94 | 1 | 1.00 | 1.00 | 0.00 | – | 1 | 0 | 0 | 19.1 | 0 | 2 | 0.0 | 5.2 |
| found | w18 | MLO | 1983 | 2219 | 0.13 | 1 | 0.0 | – | 1.07 | 1.07 | 1 | 1.00 | 1.00 | 0.00 | – | 3 | 0 | 0 | 8.6 | 0 | 1 | 0.0 | 4.4 |
| found | w19 | CC | 995 | 3285 | 1.77 | 5 | 5.4 | 0.28 | 0.44 | 0.58 | 0 | 0.00 | 0.56 | 0.00 | 0 | 1 | 0 | 0 | 3.9 | 0 | 1 | 5.4 | 5.4 |
| found | w19 | MLO | 1285 | 3011 | 2.81 | 9 | 6.4 | 0.68 | 0.40 | 0.50 | 0 | 0.00 | 0.11 | 0.17 | 4 | 1 | 0 | 0 | 0.0 | 0 | 1 | 6.4 | 14.7 |
| found | w21 | CC | 1267 | 495 | 8.03 | 11 | 11.9 | 0.61 | 0.31 | 0.70 | 1 | 0.23 | 0.67 | 0.21 | 5 | 2 | 1 | 0 | 1.6 | 0 | 2 | 11.9 | 21.3 |
| found | w21 | MLO | 1946 | 436 | 8.03 | 11 | 6.4 | 0.66 | 0.40 | 0.70 | 1 | 0.10 | 0.75 | 0.10 | 1 | 2 | 0 | 0 | 0.0 | 0 | 0 | 6.4 | 6.4 |
| found | w23 | CC | 1358 | 2463 | 15.17 | 9 | 8.9 | 0.52 | 0.58 | 0.99 | 1 | 0.47 | 0.97 | 0.01 | 1 | 3 | 0 | 3 | 23.9 | 0 | 1 | 8.9 | 9.6 |
| found | w23 | MLO | 1805 | 2142 | 15.17 | 13 | 10.8 | 0.39 | 0.56 | 1.09 | 2 | 0.19 | 0.93 | 0.01 | 1 | 2 | 0 | 0 | 21.6 | 0 | 3 | 10.8 | 15.0 |
| found | w25 | CC | 1928 | 806 | 19.19 | 15 | 8.9 | 0.52 | 0.40 | 0.56 | 0 | 0.00 | 0.24 | 0.17 | 5 | 2 | 0 | 0 | 6.3 | 0 | 1 | 8.9 | 8.9 |
| found | w25 | CC | 2365 | 1100 | 5.32 | 12 | 9.7 | 0.62 | 0.42 | 0.70 | 3 | 0.50 | 0.73 | 0.03 | 0 | 2 | 0 | 0 | 39.9 | 0 | 4 | 9.7 | 26.8 |
| found | w25 | MLO | 2257 | 891 | 19.19 | 13 | 11.4 | 0.61 | 0.40 | 1.29 | 1 | 0.20 | 0.92 | 0.04 | 4 | 3 | 1 | 1 | 21.2 | 0 | 0 | 11.4 | 11.4 |
| found | w25 | MLO | 2586 | 986 | 5.32 | 7 | 7.1 | 0.86 | 0.31 | 0.63 | 1 | 0.62 | 0.62 | 0.29 | 2 | 1 | 0 | 0 | 2.2 | 0 | 2 | 7.1 | 12.1 |
| found | w27 | CC | 1800 | 1799 | 3.37 | 6 | 7.5 | 0.25 | 0.35 | 0.50 | 0 | 0.00 | 0.44 | 0.26 | 3 | 1 | 0 | 0 | 0.0 | 1 | 1 | 7.5 | 7.5 |
| found | w27 | MLO | 2176 | 1499 | 3.37 | 5 | 3.1 | 0.46 | 0.42 | 0.59 | 0 | 0.00 | 0.65 | 0.09 | 1 | 1 | 0 | 0 | 0.0 | 0 | 2 | 3.1 | 13.1 |
| found | w28 | CC | 2141 | 607 | 5.48 | 7 | 5.7 | 0.45 | 0.42 | 0.84 | 0 | 0.00 | 0.80 | 0.06 | 2 | 1 | 0 | 0 | 2.9 | 0 | 3 | 5.7 | 19.2 |
| found | w28 | MLO | 2230 | 877 | 5.48 | 4 | 3.7 | 0.46 | 0.49 | 1.01 | 0 | 0.00 | 0.90 | 0.00 | 0 | 1 | 0 | 0 | 11.4 | 0 | 2 | 3.7 | 4.4 |
| found | w31 | CC | 1634 | 2672 | 0.42 | 3 | 4.9 | 0.07 | 0.50 | 0.63 | 0 | 0.00 | 0.65 | 0.00 | 0 | 1 | 0 | 0 | 1.5 | 0 | 1 | 4.9 | 4.9 |
| found | w31 | MLO | 2652 | 2577 | 0.42 | 3 | 4.4 | 0.11 | 0.50 | 0.50 | 0 | 0.00 | 0.61 | 0.00 | 0 | 1 | 0 | 0 | 5.2 | 0 | 0 | 4.4 | 4.4 |
| found | w34 | MLO | 2183 | 1477 | 3.09 | 4 | 2.2 | 0.63 | 0.41 | 0.44 | 0 | 0.00 | 0.00 | 0.10 | 1 | 1 | 0 | 0 | 2.2 | 0 | 0 | 2.2 | 2.2 |
| prior | w03 | CC | 1773 | 866 | 0.54 | 1 | 0.0 | – | 0.79 | 0.79 | 1 | 1.00 | 1.00 | 0.00 | – | 1 | 0 | 1 | 15.9 | 0 | 2 | 0.0 | 11.5 |
| prior | w03 | MLO | 2558 | 840 | 0.54 | 7 | 8.8 | 1.00 | 0.40 | 0.44 | 0 | 0.00 | 0.00 | 0.23 | 3 | 1 | 0 | 0 | 8.3 | 1 | 3 | 13.6 | 22.9 |
| prior | w05 | CC | 1963 | 1388 | 0.09 | 5 | 15.1 | 0.21 | 0.75 | 0.89 | 1 | 0.14 | 1.00 | 0.00 | 0 | 2 | 1 | 0 | 19.0 | 0 | 1 | 15.1 | 23.7 |
| prior | w08 | CC | 2633 | 1140 | 0.52 | 4 | 2.1 | 0.19 | 0.30 | 0.44 | 0 | 0.00 | 0.00 | 0.41 | 0 | 1 | 0 | 0 | 4.1 | 0 | 1 | 2.1 | 3.9 |
| prior | w09 | CC | 1091 | 276 | 1.82 | 5 | 3.9 | 0.42 | 0.40 | 1.13 | 0 | 0.00 | 0.90 | 0.07 | 1 | 1 | 0 | 0 | 7.3 | 0 | 2 | 3.9 | 16.2 |
| prior | w09 | MLO | 2013 | 407 | 1.82 | 2 | 2.8 | 0.00 | 0.74 | 1.07 | 0 | 0.00 | 0.89 | 0.00 | 0 | 1 | 0 | 0 | 5.2 | 0 | 3 | 2.8 | 4.0 |
| prior | w10 | CC | 1316 | 2143 | 0.15 | 3 | 2.0 | 0.79 | 0.52 | 1.23 | 0 | 0.00 | 0.95 | 0.00 | 0 | 1 | 0 | 0 | 0.0 | 0 | 3 | 2.0 | 2.0 |
| prior | w11 | CC | 2717 | 844 | 0.04 | 3 | 3.2 | 0.43 | 0.65 | 0.91 | 1 | 0.58 | 0.93 | 0.07 | 1 | 2 | 0 | 0 | 0.0 | 0 | 2 | 3.2 | 3.2 |
| prior | w14 | CC | 1814 | 1356 | 4.68 | 5 | 2.9 | 0.39 | 0.26 | 0.37 | 0 | 0.00 | 0.00 | 0.39 | 1 | 2 | 0 | 0 | 11.5 | 0 | 3 | 2.9 | 20.2 |
| prior | w14 | CC | 1344 | 713 | 1.54 | 3 | 3.1 | 0.47 | 0.55 | 1.12 | 0 | 0.00 | 0.99 | 0.01 | 0 | 2 | 0 | 0 | 7.2 | 0 | 2 | 3.1 | 3.5 |
| prior | w14 | MLO | 2309 | 1334 | 4.68 | 5 | 3.3 | 0.28 | 0.29 | 0.29 | 0 | 0.00 | 0.00 | 1.00 | 0 | 1 | 0 | 0 | 22.6 | 0 | 3 | 3.3 | 9.1 |
| prior | w14 | MLO | 2003 | 623 | 1.54 | 5 | 3.8 | 0.56 | 0.39 | 0.65 | 1 | 0.43 | 0.74 | 0.12 | 0 | 2 | 0 | 0 | 1.1 | 0 | 1 | 3.8 | 3.8 |
| prior | w15 | CC | 1471 | 2312 | 8.63 | 10 | 7.4 | 0.26 | 0.40 | 0.50 | 1 | 0.45 | 0.45 | 0.07 | 1 | 2 | 0 | 1 | 14.3 | 0 | 3 | 7.4 | 17.0 |
| prior | w15 | MLO | 1991 | 2206 | 8.63 | 13 | 13.7 | 0.46 | 0.40 | 0.56 | 1 | 0.46 | 0.56 | 0.13 | 3 | 1 | 0 | 0 | 4.8 | 0 | 2 | 13.7 | 13.7 |
| prior | w21 | CC | 2268 | 1342 | 1.40 | 1 | 0.0 | – | 0.59 | 0.59 | 1 | 1.00 | 1.00 | 0.00 | – | 3 | 0 | 0 | 3.7 | 0 | 2 | 0.0 | 0.0 |
| prior | w21 | MLO | 1906 | 486 | 4.03 | 9 | 7.1 | 0.56 | 0.42 | 0.79 | 0 | 0.00 | 0.76 | 0.11 | 2 | 2 | 1 | 0 | 0.0 | 0 | 0 | 7.1 | 7.1 |
| prior | w23 | CC | 1455 | 2663 | 0.85 | 3 | 3.2 | 0.22 | 0.44 | 0.56 | 0 | 0.00 | 0.49 | 0.00 | 0 | 1 | 0 | 0 | 3.0 | 0 | 1 | 3.2 | 3.9 |
| prior | w23 | MLO | 689 | 2231 | 0.85 | 4 | 6.3 | 0.38 | 0.58 | 1.43 | 2 | 0.94 | 0.98 | 0.00 | 0 | 4 | 1 | 0 | 23.2 | 0 | 3 | 6.3 | 19.5 |
| prior | w25 | CC | 2443 | 1381 | 2.80 | 4 | 3.0 | 0.69 | 0.45 | 0.70 | 1 | 0.17 | 0.87 | 0.09 | 1 | 2 | 0 | 0 | 19.8 | 0 | 4 | 3.0 | 15.9 |
| prior | w25 | CC | 2251 | 924 | 1.87 | 4 | 1.8 | 0.64 | 0.35 | 0.63 | 0 | 0.00 | 0.79 | 0.14 | 1 | 1 | 0 | 0 | 2.6 | 0 | 2 | 1.8 | 7.7 |
| prior | w25 | CC | 2649 | 1204 | 0.05 | 7 | 10.9 | 0.17 | 0.59 | 0.75 | 3 | 0.62 | 0.91 | 0.00 | 0 | 2 | 0 | 0 | 21.6 | 0 | 4 | 10.9 | 18.6 |
| prior | w25 | MLO | 2834 | 1214 | 2.80 | 3 | 3.8 | 0.05 | 0.40 | 0.99 | 1 | 0.93 | 0.93 | 0.02 | 0 | 2 | 0 | 0 | 6.3 | 0 | 1 | 3.8 | 5.6 |
| prior | w26 | CC | 1672 | 1466 | 1.73 | 3 | 2.2 | 0.48 | 0.75 | 0.82 | 1 | 0.41 | 1.00 | 0.00 | 0 | 2 | 0 | 1 | 5.2 | 0 | 4 | 2.2 | 3.5 |
| prior | w27 | CC | 2155 | 2930 | 0.91 | 1 | 0.0 | – | 0.63 | 0.63 | 1 | 1.00 | 1.00 | 0.00 | – | 2 | 0 | 0 | 20.4 | 0 | 4 | 0.0 | 13.2 |
| prior | w30 | CC | 1464 | 850 | 1.96 | 3 | 2.7 | 0.06 | 0.37 | 1.23 | 0 | 0.00 | 0.97 | 0.01 | 0 | 2 | 0 | 0 | 3.9 | 0 | 0 | 2.7 | 2.7 |
| prior | w30 | MLO | 2326 | 684 | 1.96 | 3 | 1.7 | 0.67 | 0.29 | 0.79 | 0 | 0.00 | 0.92 | 0.08 | 1 | 1 | 0 | 0 | 0.0 | 0 | 1 | 1.7 | 9.6 |
| prior | w31 | CC | 3232 | 3269 | 1.14 | 4 | 2.3 | 0.47 | 0.46 | 0.50 | 0 | 0.00 | 0.66 | 0.02 | 1 | 1 | 1 | 0 | 15.4 | 0 | 2 | 2.3 | 9.0 |
| prior | w31 | MLO | 918 | 2826 | 1.14 | 2 | 2.3 | 0.00 | 0.56 | 0.70 | 1 | 0.88 | 0.88 | 0.00 | 0 | 1 | 0 | 0 | 1.3 | 0 | 3 | 2.3 | 17.3 |
| prior | w36 | CC | 1127 | 332 | 3.76 | 2 | 2.6 | 0.00 | 0.65 | 0.89 | 1 | 0.93 | 0.93 | 0.00 | 0 | 1 | 0 | 0 | 11.9 | 0 | 2 | 2.6 | 11.6 |
| prior | w36 | MLO | 1728 | 944 | 0.10 | 2 | 2.9 | 0.00 | 0.35 | 0.42 | 0 | 0.00 | 0.00 | 0.04 | 0 | 1 | 0 | 1 | 22.9 | 0 | 7 | 2.9 | 32.9 |

## Named regions

| kind | woman | view | cy | cx | score | n | E1 mm | lin E2/E1 | med W | max W | n_rod | rod frac | coarse frac | fine frac | sat | max beads | tram (i) | tram (ii) | line len 6mm | cont pts | cont lines | span pts mm | span lines mm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| false | w23 | CC | 2466 | 1165 | 0.88 | 5 | 10.0 | 0.16 | 0.42 | 0.58 | 1 | 0.55 | 0.55 | 0.05 | 1 | 3 | 1 | 0 | 7.8 | 1 | 4 | 16.1 | 25.4 |
| false | w23 | MLO | 2616 | 951 | 1.35 | 5 | 13.7 | 0.09 | 0.59 | 1.09 | 3 | 0.94 | 0.94 | 0.01 | 0 | 2 | 0 | 0 | 14.7 | 0 | 3 | 13.7 | 16.5 |
| false | w12 | CC | 1332 | 2607 | 0.63 | 3 | 2.7 | 0.19 | 0.67 | 1.04 | 1 | 0.48 | 0.96 | 0.04 | 0 | 4 | 0 | 0 | 27.3 | 0 | 4 | 2.7 | 15.4 |
| false | w12 | CC | 3320 | 2846 | 0.13 | 3 | 2.3 | 0.36 | 0.52 | 0.65 | 2 | 0.95 | 0.95 | 0.00 | 0 | 1 | 1 | 0 | 0.5 | 0 | 1 | 2.3 | 2.3 |
| false | w12 | MLO | 2566 | 2646 | 0.63 | 2 | 0.9 | 0.00 | 0.40 | 0.54 | 0 | 0.00 | 0.90 | 0.10 | 0 | 2 | 1 | 0 | 1.6 | 0 | 1 | 0.9 | 0.9 |
| false | w28 | CC | 2184 | 128 | 0.65 | 9 | 13.8 | 0.04 | 0.50 | 0.85 | 5 | 0.89 | 0.89 | 0.03 | 0 | 2 | 0 | 0 | 3.0 | 1 | 2 | 17.3 | 18.6 |
| false | w34 | CC | 2069 | 1566 | 3.09 | 1 | 0.0 | – | 0.75 | 0.75 | 1 | 1.00 | 1.00 | 0.00 | – | 1 | 0 | 0 | 6.6 | 0 | 1 | 0.0 | 3.4 |
| found | w15 | MLO | 1748 | 2279 | 7.19 | 11 | 10.7 | 0.52 | 0.40 | 0.70 | 2 | 0.65 | 0.81 | 0.10 | 0 | 2 | 0 | 0 | 9.2 | 0 | 3 | 10.7 | 11.4 |
| found | w15 | CC | 1411 | 2454 | 10.48 | 9 | 8.0 | 0.56 | 0.44 | 0.70 | 0 | 0.00 | 0.67 | 0.01 | 1 | 4 | 0 | 0 | 2.6 | 0 | 0 | 8.0 | 8.0 |
| found | w03 | CC | 1223 | 296 | 0.32 | 5 | 5.1 | 0.38 | 0.31 | 0.63 | 0 | 0.00 | 0.69 | 0.27 | 2 | 2 | 0 | 0 | 4.2 | 1 | 2 | 5.1 | 9.0 |
| found | w02 | CC | 1549 | 583 | 5.87 | 7 | 10.2 | 0.75 | 0.42 | 1.07 | 0 | 0.00 | 0.87 | 0.03 | 1 | 1 | 0 | 0 | 9.4 | 0 | 2 | 10.2 | 21.9 |
| found | w02 | MLO | 1953 | 514 | 5.87 | 5 | 3.9 | 0.42 | 0.42 | 1.15 | 1 | 0.28 | 0.96 | 0.02 | 1 | 1 | 0 | 0 | 8.8 | 0 | 1 | 3.9 | 4.8 |
| found | w23 | CC | 1358 | 2463 | 15.17 | 9 | 8.9 | 0.52 | 0.58 | 0.99 | 1 | 0.47 | 0.97 | 0.01 | 1 | 3 | 0 | 3 | 23.9 | 0 | 1 | 8.9 | 9.6 |
| found | w23 | MLO | 1805 | 2142 | 15.17 | 13 | 10.8 | 0.39 | 0.56 | 1.09 | 2 | 0.19 | 0.93 | 0.01 | 1 | 2 | 0 | 0 | 21.6 | 0 | 3 | 10.8 | 15.0 |
| found | w09 | MLO | 2046 | 450 | 0.23 | 3 | 3.5 | 0.05 | 0.63 | 1.01 | 0 | 0.00 | 1.00 | 0.00 | 0 | 1 | 0 | 0 | 7.8 | 0 | 5 | 3.5 | 12.1 |
| found | w01 | CC | 2135 | 2956 | 2.07 | 4 | 1.4 | 0.68 | 0.57 | 0.75 | 1 | 0.61 | 0.92 | 0.03 | 0 | 1 | 0 | 0 | 5.5 | 0 | 1 | 1.4 | 2.8 |

## Separation counts (primary objects)

**Primary (own-peak half-height objects)**

Reference false regions (F5): w23 CC (2466,1165), w23 MLO (2616,951), w12 CC (1332,2607), w12 CC (3320,2846), w12 MLO (2566,2646). Targets: 39 (found 34, missed 5). "≥ thr" counts regions whose value is ≥ the smallest F5 value (a region with an undefined value is not counted).

| sign | F5 values | thr = min F5 | targets ≥ thr (found / missed) | other false ≥ thr (of 9) | prior ≥ thr (of 30) | targets undefined |
|---|---|---|---|---|---|---|
| rod fraction | 0.55, 0.94, 0.48, 0.95, 0.00 | 0.00 | 39 (34 / 5) | 9 | 30 | 0 |
| coarse fraction | 0.55, 0.94, 0.96, 0.95, 0.90 | 0.55 | 31 (28 / 3) | 8 | 23 | 0 |
| tram pairs (i) | 1, 0, 0, 1, 1 | 0 | 39 (34 / 5) | 9 | 30 | 0 |
| tram pairs (ii) | 0, 0, 0, 0, 0 | 0 | 39 (34 / 5) | 9 | 30 | 0 |
| track span, points (mm) | 16.1, 13.7, 2.7, 2.3, 0.9 | 0.9 | 34 (32 / 2) | 8 | 27 | 0 |
| track span, line comps (mm) | 25.4, 16.5, 15.4, 2.3, 0.9 | 0.9 | 37 (34 / 3) | 9 | 29 | 0 |
| continuation count, points | 1, 0, 0, 0, 0 | 0 | 39 (34 / 5) | 9 | 30 | 0 |
| continuation count, line comps | 4, 3, 4, 1, 1 | 1 | 29 (26 / 3) | 9 | 28 | 0 |

Conjunction "rod fraction ≥ 0.00 (min F5) AND linearity ≤ 0.36 (max F5)": F5 5/5; targets 10 (found 9, missed 1): missed w09 CC, found w08 MLO, found w09 MLO, found w11 CC, found w17 CC, found w17 MLO, found w19 CC, found w27 CC, found w31 CC, found w31 MLO; other false 3/9; prior 12/30.
"tram pairs (i) ≥ 1": F5 3/5 (w23 CC 1, w12 CC 2, w12 MLO 1); targets 6 (found 6, missed 0): found w11 CC, found w14 CC, found w17 CC, found w17 MLO, found w21 CC, found w25 MLO; other false 1/9; prior 4/30.
"tram pairs (ii) ≥ 1": F5 0/5 (none); targets 2 (found 2, missed 0): found w23 CC, found w25 MLO; other false 1/9; prior 4/30.
"tram pairs (i) or (ii) ≥ 1": F5 3/5; targets 7; other false 2/9; prior 8/30.

## Separation counts (secondary: half-height set exactly as written, r2_rod_strictHH.csv)

**Secondary (strict half-height objects)**

Reference false regions (F5): w23 CC (2466,1165), w23 MLO (2616,951), w12 CC (1332,2607), w12 CC (3320,2846), w12 MLO (2566,2646). Targets: 39 (found 34, missed 5). "≥ thr" counts regions whose value is ≥ the smallest F5 value (a region with an undefined value is not counted).

| sign | F5 values | thr = min F5 | targets ≥ thr (found / missed) | other false ≥ thr (of 9) | prior ≥ thr (of 30) | targets undefined |
|---|---|---|---|---|---|---|
| rod fraction | 0.94, 0.94, 1.00, 0.00, 0.00 | 0.00 | 39 (34 / 5) | 9 | 30 | 0 |
| coarse fraction | 0.94, 0.94, 1.00, 0.95, 0.92 | 0.92 | 29 (25 / 4) | 8 | 25 | 0 |
| tram pairs (i) | 0, 0, 0, 0, 1 | 0 | 39 (34 / 5) | 9 | 30 | 0 |
| tram pairs (ii) | 0, 0, 0, 0, 0 | 0 | 39 (34 / 5) | 9 | 30 | 0 |
| track span, points (mm) | 13.0, 13.7, 0.0, 0.9, 0.9 | 0.0 | 39 (34 / 5) | 9 | 30 | 0 |
| track span, line comps (mm) | 25.4, 16.5, 24.1, 11.5, 0.9 | 0.9 | 36 (33 / 3) | 9 | 29 | 0 |
| continuation count, points | 1, 0, 0, 0, 0 | 0 | 39 (34 / 5) | 9 | 30 | 0 |
| continuation count, line comps | 4, 3, 5, 2, 1 | 1 | 28 (25 / 3) | 9 | 28 | 0 |

Conjunction "rod fraction ≥ 0.00 (min F5) AND linearity ≤ 0.09 (max F5)": F5 4/5; targets 8 (found 7, missed 1): missed w09 CC, found w02 MLO, found w07 MLO, found w08 MLO, found w09 MLO, found w15 MLO, found w17 CC, found w31 CC; other false 3/9; prior 10/30.
"tram pairs (i) ≥ 1": F5 1/5 (w12 MLO 1); targets 1 (found 1, missed 0): found w14 MLO; other false 1/9; prior 4/30.
"tram pairs (ii) ≥ 1": F5 0/5 (none); targets 2 (found 2, missed 0): found w23 CC, found w25 MLO; other false 0/9; prior 4/30.
"tram pairs (i) or (ii) ≥ 1": F5 1/5; targets 3; other false 1/9; prior 7/30.

### Named regions, strict half-height objects

| kind | woman | view | cy | cx | score | n | E1 mm | lin E2/E1 | med W | max W | n_rod | rod frac | coarse frac | fine frac | sat | max beads | tram (i) | tram (ii) | line len 6mm | cont pts | cont lines | span pts mm | span lines mm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| false | w23 | CC | 2466 | 1165 | 0.88 | 2 | 6.9 | 0.00 | 1.00 | 1.58 | 1 | 0.94 | 0.94 | 0.00 | 0 | 5 | 0 | 0 | 9.0 | 1 | 4 | 13.0 | 25.4 |
| false | w23 | MLO | 2616 | 951 | 1.35 | 5 | 13.7 | 0.09 | 0.70 | 1.09 | 3 | 0.94 | 0.94 | 0.01 | 0 | 2 | 0 | 0 | 14.5 | 0 | 3 | 13.7 | 16.5 |
| false | w12 | CC | 1332 | 2607 | 0.63 | 1 | 0.0 | – | 1.61 | 1.61 | 1 | 1.00 | 1.00 | 0.00 | – | 5 | 0 | 0 | 27.7 | 0 | 5 | 0.0 | 24.1 |
| false | w12 | CC | 3320 | 2846 | 0.13 | 2 | 0.9 | 0.00 | 0.51 | 0.65 | 0 | 0.00 | 0.95 | 0.00 | 0 | 2 | 0 | 0 | 0.4 | 0 | 2 | 0.9 | 11.5 |
| false | w12 | MLO | 2566 | 2646 | 0.63 | 2 | 0.9 | 0.00 | 0.57 | 0.88 | 0 | 0.00 | 0.92 | 0.08 | 0 | 3 | 1 | 0 | 1.6 | 0 | 1 | 0.9 | 0.9 |
| false | w28 | CC | 2184 | 128 | 0.65 | 5 | 12.4 | 0.06 | 0.59 | 1.29 | 4 | 0.99 | 0.99 | 0.00 | 0 | 4 | 0 | 0 | 3.5 | 1 | 3 | 17.3 | 18.6 |
| false | w34 | CC | 2069 | 1566 | 3.09 | 1 | 0.0 | – | 0.75 | 0.75 | 1 | 1.00 | 1.00 | 0.00 | – | 1 | 0 | 0 | 6.6 | 0 | 1 | 0.0 | 3.4 |
| found | w15 | MLO | 1748 | 2279 | 7.19 | 3 | 7.3 | 0.03 | 0.50 | 2.21 | 0 | 0.00 | 0.99 | 0.00 | 0 | 5 | 0 | 0 | 7.7 | 0 | 1 | 7.3 | 7.3 |
| found | w15 | CC | 1411 | 2454 | 10.48 | 6 | 7.8 | 0.57 | 0.59 | 1.51 | 0 | 0.00 | 0.96 | 0.00 | 0 | 7 | 0 | 0 | 3.1 | 0 | 0 | 7.8 | 7.8 |
| found | w03 | CC | 1223 | 296 | 0.32 | 5 | 5.1 | 0.39 | 0.40 | 0.70 | 0 | 0.00 | 0.84 | 0.13 | 2 | 2 | 0 | 0 | 3.5 | 0 | 2 | 5.1 | 9.0 |
| found | w02 | CC | 1549 | 583 | 5.87 | 4 | 8.4 | 0.47 | 0.90 | 1.78 | 1 | 0.17 | 0.98 | 0.00 | 0 | 5 | 0 | 0 | 8.3 | 0 | 2 | 8.4 | 22.3 |
| found | w02 | MLO | 1953 | 514 | 5.87 | 3 | 3.0 | 0.05 | 0.28 | 2.14 | 0 | 0.00 | 0.99 | 0.01 | 0 | 2 | 0 | 0 | 8.7 | 0 | 2 | 3.0 | 4.7 |
| found | w23 | CC | 1358 | 2463 | 15.17 | 8 | 9.2 | 0.53 | 0.58 | 1.12 | 1 | 0.43 | 0.99 | 0.00 | 0 | 3 | 0 | 3 | 23.9 | 0 | 2 | 9.2 | 12.8 |
| found | w23 | MLO | 1805 | 2142 | 15.17 | 7 | 10.8 | 0.28 | 0.98 | 1.44 | 2 | 0.13 | 0.99 | 0.00 | 0 | 4 | 0 | 0 | 21.8 | 0 | 3 | 10.8 | 15.6 |
| found | w09 | MLO | 2046 | 450 | 0.23 | 2 | 2.6 | 0.00 | 0.89 | 1.15 | 0 | 0.00 | 1.00 | 0.00 | 0 | 2 | 0 | 0 | 7.3 | 0 | 4 | 2.6 | 20.8 |
| found | w01 | CC | 2135 | 2956 | 2.07 | 1 | 0.0 | – | 1.29 | 1.29 | 1 | 1.00 | 1.00 | 0.00 | – | 2 | 0 | 0 | 5.5 | 0 | 1 | 0.0 | 2.9 |

