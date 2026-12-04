# Border null of the ring statistics: tail, not variance

Operator: `writer/operator/model.py` (functions used unchanged: `Conv`, `whiten`, `thermal_scalar`, `orientation_field`,
`line_field`, `ring_alignment`, `tail_logp`), loaded by path with `writer/scripts/lib/common.py::load_model`. Frames and
boxes from `common.load` / `common.targets`; labels from `writer/scripts/lib/labels.py::label`. Nothing was tuned.

Scripts (all in this directory, run with `/usr/bin/python3 -B`, OMP_NUM_THREADS=1, at most 2 worker processes):

- `p1_pixel_tails.py` -> `p1_counts.npz` (per-frame counts); `p1_summarise.py` -> `p1_tables.md` (Part 1)
- `p2_candidates.py` -> `p2_tables.md`, `p2_counts.npz` (Part 2)
- `p3_rim.py` -> `p3_rim.npz` (Part 3; the numbers below were computed from this file)

## Summary (facts only)

1. **Visible V = tail_logp(A_vis), border form 'arc'.** At the frame edge the sd of A is 0.96-0.98 of the interior (as
   the report says), but the upper tail of V is heavier than in the interior at every radius tested. Z0 (db <= 1),
   share above ln10+4 divided by the INT share: 1.71, 1.68, 1.83, 1.56, 1.96 for r = 2.0, 3.1, 6.1, 11.9, 23.3 (bootstrap
   se 0.09-0.31). Z1 (1 < db <= r/2): 1.48, 2.78, 1.81 for r = 6.1, 11.9, 23.3. At ln10+6 the ratios are 1.6-5.3.
   Matching the sd does not match the tail.
2. **Visible V, form 'reflect' (lab).** Z0 tail lighter than the interior at small radii (ln10+4 ratio 0.39, 0.47 at
   r = 2.0, 3.1), about 1 at r = 6.1 (1.12), heavier at large radii (1.83, 2.29 at r = 11.9, 23.3). Z1 is heavier in
   both forms at r >= 6.1 (reflect 1.24, 2.78, 2.19). So the 'arc' form turned the lighter border tail of the lab's
   form at r <= 6 into a heavier one. At r >= 11.9 the two forms give about the same excess.
3. In both forms the zone Z2 (r/2 < db <= r) has a lighter V tail (ratio 0.6-0.8, apart from the ln10+6 column).
   The visible weight field itself is 0.93 of the interior at db <= 1 and 1.01-1.03 elsewhere, so the visible texture
   hardly changes towards the border.
4. **Thermal.** The thermal rim term tail_logp(A_th) has a lighter tail at the border than in the interior in both
   forms (arc Z0/Z1 ratios at ln10+4: 0.50-0.91; reflect 0.07-0.74), and its sd is 0.64-0.84 of INT out to 2r. The
   thermal weight field is itself weaker there: hypot(t1, t2) is 0.59-0.64 of INT at db <= 1 and 0.70-0.81 out to
   db <= 2r. The full Th at Z0 has a lighter tail at r <= 6.1. At r = 11.9 and 23.3 it is heavier at the extreme
   quantile: ratio above the INT 0.9999 quantile 2.8 and 4.0 for arc, 2.3 and 3.2 for reflect (bootstrap se 1.3-2.0).
5. **Candidates (all 217 frames, stored runs).** Writer's run: the density of background V peaks with U[:,0] >= 4 in
   db <= r, divided by the density at db > 2r, is 1.45, 1.62, 1.92, 1.34 for bands 0-3. The lab's run gives 0.43, 0.87,
   1.91, 1.66. At U >= 6 the writer's ratios are 0.95, 2.98, 2.36, 1.78 and the lab's 0.13, 0.58, 2.53, 2.06. Bands 0-1
   changed and bands 2-3 did not, which matches Part 1. Thermal peaks have lower density at the border in both runs
   (ratios mostly 0.1-0.9).
6. **Objects.** Background objects answered (score >= 0) in the strip db < 8 (5.55 % of the area): writer 20 of 88
   (22.7 %), lab 7 of 74 (9.5 %). With L_sensor >= 0: writer 15 of 80, lab 4 of 64. Answers that match no box at
   db < 8: writer 21, lab 9 (the report's 9 -> 20 under the PROBLEM.md matching). Border boxes found: writer 91 of 104,
   lab 84 of 104.
7. **Rim evidence (Part 3, 'arc').** The s20 statistic at the boxes is reproduced: 534 boxes, median 11.63, 10 % point
   5.21, 90 % point 20.80. The share above 3 is 0.998, not "all": the minimum is 2.97. The same statistic (max over 3
   radii and a 7x7 window) at 1460 random background positions has median 1.80, 90 % 2.96, 99 % 4.03. Its share
   above 3 is 0.091, above 5.2 is 0.002, and above the boxes' 10 % point is 0.002. So the background reference for
   that statistic is about 1.8, not 0. The plain single-pixel, single-radius statistic has median 5.76 at the boxes
   (10 % point 1.64, share above 3 0.772) and median -0.02 at random positions (99 % 2.27, share above 3 0.001).

## Definitions

- db = min(y, H-1-y, x, W-1-x) for the centre pixel (H, W = 512, 640).
- Part 1 frames: `FRAMES[::3]` (73). Background pixel: outside every box enlarged by 30 px (the s20 mask). Zones:
  Z0 db <= 1; Z1 1 < db <= r/2; Z2 r/2 < db <= r; Z3 r < db <= 2r; INT db >= 2r+2. Z1 is empty for r = 2.0 and 3.12.
- A_vis = `ring_alignment(cv, fft(e1+l1), fft(e2+l2), r, ring_hw=0.75, arc)`, where the fields are padded 'constant'
  for arc and 'reflect' for reflect, as in `statistics()`. V = `tail_logp(A_vis, 0.90, 0.99)` over the whole frame.
  A_th uses `orientation_field([T], sigma_t=2)` and hw = max(1, 0.15 r). Th = tail_logp(contrast) + tail_logp(A_th),
  where the contrast uses the reflected T in both forms (as in `statistics()`). Th is unshifted: the frame's
  registration offset is not applied.
- share = fraction of the zone's background pixels (pooled over frames) above the threshold. ratio = share / share
  in INT. For Th the thresholds are the INT quantiles pooled over frames (histogram bin 0.01). sd(A) is pooled (sum,
  sum of squares) over frames. Bootstrap: 1000 resamples of frames with replacement, with the pooled ratio recomputed
  each time and the Th thresholds held fixed. Field magnitude: mean of hypot(e1+l1, e2+l2) and of hypot(t1, t2) at the
  zone's background pixels, divided by the same mean in INT.
- Part 2: all 217 frames, pickles `writer/work/run_w2` (writer, arc) and `writer/work/run_lab_final` (lab, reflect).
  A background candidate or object is more than 6 px from every box (`box_dist`) and has `label()==0`. For candidates,
  `label` was evaluated only where needed (U >= 4); the "all background candidates" reference table excludes only the
  boxes, not label 2. The evidence is U[:,0] for statistic 0 and U[:,1] for statistic 1. Zones use the candidate's own
  radius r (T column 2). Area: **exact per candidate radius**. For each of the 13 radii, the zone's pixels in the whole
  frame are counted and multiplied by 217. The band density = sum over the band's radii of count(r, zone) / area(r, zone).
  Two variants are also shown: "bg-area" (area restricted to pixels more than 6 px from every box) and "mid-r"
  (the band's middle radius for all its candidates). Objects: rows of `mines` with the founder position, L_sensor and
  r in the same order. Border box: y0 <= 2, x0 <= 2, y1 >= H-3 or x1 >= W-3. "Found" means `common.match` of the
  answers (score >= 0) against all boxes. "Answered objects within 2 px of a border box" counts answers with box_dist
  <= 2 to a border box.
- Part 3: `FRAMES[::3]`, form arc. Box statistic exactly as in s20 (c): the centre is rounded, k = nearest radius to
  the half-size 0.25 (h+w), and the box is kept if the centre db >= 2 r_k. The statistic is the max over k-1, k, k+1 and
  a 7x7 window of A divided by sd(A) over the 30-px background mask. Random positions: 20 per frame, seed 12345 + frame
  index. k is drawn from the empirical distribution of the 534 boxes' k. The position is uniform among background-mask
  pixels with db >= 2 r_k. (iii) uses A at the single pixel and single radius k, divided by the same sd.

## Part 3 tables

| statistic | set | n | median | 10 % | 90 % | 99 % | share > 3 | share > 5.2 | share > boxes' 10 % point |
|---|---|---|---|---|---|---|---|---|---|
| s20 (max over 3 radii, 7x7) | boxes | 534 | 11.63 | 5.21 | 20.80 | | 0.998 (min 2.97) | | |
| s20 (max over 3 radii, 7x7) | random background | 1460 | 1.80 | | 2.96 | 4.03 | 0.091 | 0.002 | 0.002 (> 5.21) |
| plain (centre pixel, nearest radius) | boxes | 534 | 5.76 | 1.64 | | | 0.772 | | |
| plain (centre pixel, nearest radius) | random background | 1460 | -0.02 | -1.25 | 1.19 | 2.27 | 0.001 | | 0.040 (> 1.64) |

Empirical distribution of the boxes' radius index k (0..12): 0, .004, .026, .015, .064, .135, .174, .200, .165, .105, .047, .041, .024.

## Part 1 tables (pixel level)

Background pixels: more than 30 px outside every box. Pooled over 73 frames (FRAMES[::3]). share = fraction of the zone's background pixels above the threshold; ratio = share / share in INT. sd(A) pooled over frames (around the pooled mean).

### V = tail_logp(A_vis) (visible rim statistic)

| form | r | zone | n bg px | sd(A)/sd_INT | share>ln10+1 | share>ln10+2 | share>ln10+3 | share>ln10+4 | share>ln10+6 | ratio>ln10+1 | ratio>ln10+2 | ratio>ln10+3 | ratio>ln10+4 | ratio>ln10+6 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| arc | 2.00 | Z0 db<=1 | 318187 | 0.977 | 5.86e-02 | 2.25e-02 | 8.67e-03 | 3.21e-03 | 4.59e-04 | 1.65 | 1.73 | 1.78 | 1.71 | 1.63 |
| arc | 2.00 | Z1 (1,r/2] | 0 | | | | | | | | | | | |
| arc | 2.00 | Z2 (r/2,r] | 157880 | 0.960 | 2.31e-02 | 8.06e-03 | 2.93e-03 | 1.12e-03 | 1.84e-04 | 0.65 | 0.62 | 0.60 | 0.60 | 0.65 |
| arc | 2.00 | Z3 (r,2r] | 313534 | 1.001 | 3.18e-02 | 1.16e-02 | 4.20e-03 | 1.70e-03 | 2.55e-04 | 0.90 | 0.89 | 0.86 | 0.91 | 0.91 |
| arc | 2.00 | INT db>=2r+2 | 19604296 | 1.000 | 3.55e-02 | 1.30e-02 | 4.87e-03 | 1.87e-03 | 2.81e-04 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| arc | 3.12 | Z0 db<=1 | 318187 | 0.966 | 5.18e-02 | 1.98e-02 | 7.40e-03 | 2.69e-03 | 3.77e-04 | 1.43 | 1.55 | 1.64 | 1.68 | 1.75 |
| arc | 3.12 | Z1 (1,r/2] | 0 | | | | | | | | | | | |
| arc | 3.12 | Z2 (r/2,r] | 314933 | 0.952 | 2.85e-02 | 9.53e-03 | 3.26e-03 | 1.10e-03 | 1.24e-04 | 0.79 | 0.74 | 0.72 | 0.69 | 0.58 |
| arc | 3.12 | Z3 (r,2r] | 467287 | 0.992 | 3.26e-02 | 1.14e-02 | 3.96e-03 | 1.37e-03 | 1.88e-04 | 0.90 | 0.88 | 0.88 | 0.85 | 0.87 |
| arc | 3.12 | INT db>=2r+2 | 19141655 | 1.000 | 3.62e-02 | 1.28e-02 | 4.52e-03 | 1.60e-03 | 2.15e-04 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| arc | 6.10 | Z0 db<=1 | 318187 | 0.971 | 4.49e-02 | 1.67e-02 | 5.80e-03 | 1.97e-03 | 2.42e-04 | 1.26 | 1.43 | 1.59 | 1.83 | 2.67 |
| arc | 6.10 | Z1 (1,r/2] | 314933 | 0.960 | 4.53e-02 | 1.65e-02 | 5.54e-03 | 1.60e-03 | 1.75e-04 | 1.27 | 1.41 | 1.52 | 1.48 | 1.93 |
| arc | 6.10 | Z2 (r/2,r] | 467287 | 0.968 | 2.72e-02 | 8.90e-03 | 2.73e-03 | 8.69e-04 | 1.26e-04 | 0.77 | 0.76 | 0.75 | 0.80 | 1.39 |
| arc | 6.10 | Z3 (r,2r] | 914392 | 1.007 | 3.74e-02 | 1.28e-02 | 4.13e-03 | 1.35e-03 | 1.36e-04 | 1.05 | 1.09 | 1.13 | 1.25 | 1.50 |
| arc | 6.10 | INT db>=2r+2 | 18236217 | 1.000 | 3.56e-02 | 1.17e-02 | 3.65e-03 | 1.08e-03 | 9.07e-05 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| arc | 11.92 | Z0 db<=1 | 318187 | 0.962 | 3.63e-02 | 1.20e-02 | 3.75e-03 | 1.15e-03 | 2.04e-04 | 1.10 | 1.19 | 1.33 | 1.56 | 4.39 |
| arc | 11.92 | Z1 (1,r/2] | 627248 | 0.993 | 5.50e-02 | 1.92e-02 | 6.41e-03 | 2.06e-03 | 2.46e-04 | 1.67 | 1.91 | 2.27 | 2.78 | 5.28 |
| arc | 11.92 | Z2 (r/2,r] | 918786 | 0.993 | 3.36e-02 | 1.04e-02 | 3.00e-03 | 8.30e-04 | 4.90e-05 | 1.02 | 1.03 | 1.06 | 1.12 | 1.05 |
| arc | 11.92 | Z3 (r,2r] | 1756747 | 1.004 | 2.98e-02 | 9.22e-03 | 2.65e-03 | 6.56e-04 | 2.90e-05 | 0.91 | 0.91 | 0.94 | 0.89 | 0.62 |
| arc | 11.92 | INT db>=2r+2 | 16646111 | 1.000 | 3.29e-02 | 1.01e-02 | 2.82e-03 | 7.40e-04 | 4.65e-05 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| arc | 23.28 | Z0 db<=1 | 318187 | 0.982 | 4.27e-02 | 1.42e-02 | 4.41e-03 | 1.29e-03 | 7.23e-05 | 1.35 | 1.50 | 1.69 | 1.96 | 2.74 |
| arc | 23.28 | Z1 (1,r/2] | 1546034 | 0.991 | 4.14e-02 | 1.36e-02 | 4.06e-03 | 1.19e-03 | 1.13e-04 | 1.31 | 1.44 | 1.56 | 1.81 | 4.26 |
| arc | 23.28 | Z2 (r/2,r] | 1756747 | 0.981 | 2.54e-02 | 7.41e-03 | 1.98e-03 | 5.15e-04 | 4.55e-05 | 0.80 | 0.78 | 0.76 | 0.78 | 1.72 |
| arc | 23.28 | Z3 (r,2r] | 3086970 | 0.996 | 3.06e-02 | 9.35e-03 | 2.54e-03 | 6.30e-04 | 3.24e-05 | 0.97 | 0.99 | 0.97 | 0.96 | 1.23 |
| arc | 23.28 | INT db>=2r+2 | 13588986 | 1.000 | 3.16e-02 | 9.48e-03 | 2.61e-03 | 6.56e-04 | 2.64e-05 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| reflect | 2.00 | Z0 db<=1 | 318187 | 0.809 | 3.14e-02 | 9.03e-03 | 2.42e-03 | 7.48e-04 | 5.34e-05 | 0.87 | 0.68 | 0.49 | 0.39 | 0.19 |
| reflect | 2.00 | Z1 (1,r/2] | 0 | | | | | | | | | | | |
| reflect | 2.00 | Z2 (r/2,r] | 157880 | 0.960 | 2.34e-02 | 8.16e-03 | 2.98e-03 | 1.14e-03 | 1.84e-04 | 0.65 | 0.62 | 0.60 | 0.60 | 0.64 |
| reflect | 2.00 | Z3 (r,2r] | 313534 | 1.001 | 3.22e-02 | 1.18e-02 | 4.25e-03 | 1.71e-03 | 2.62e-04 | 0.90 | 0.89 | 0.86 | 0.89 | 0.91 |
| reflect | 2.00 | INT db>=2r+2 | 19604296 | 1.000 | 3.59e-02 | 1.32e-02 | 4.95e-03 | 1.91e-03 | 2.89e-04 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| reflect | 3.12 | Z0 db<=1 | 318187 | 0.807 | 3.01e-02 | 8.79e-03 | 2.46e-03 | 7.70e-04 | 6.29e-05 | 0.82 | 0.67 | 0.53 | 0.47 | 0.28 |
| reflect | 3.12 | Z1 (1,r/2] | 0 | | | | | | | | | | | |
| reflect | 3.12 | Z2 (r/2,r] | 314933 | 0.926 | 2.30e-02 | 7.61e-03 | 2.63e-03 | 8.89e-04 | 1.17e-04 | 0.63 | 0.58 | 0.57 | 0.54 | 0.53 |
| reflect | 3.12 | Z3 (r,2r] | 467287 | 0.992 | 3.30e-02 | 1.15e-02 | 4.03e-03 | 1.40e-03 | 1.97e-04 | 0.90 | 0.89 | 0.88 | 0.86 | 0.89 |
| reflect | 3.12 | INT db>=2r+2 | 19141655 | 1.000 | 3.66e-02 | 1.30e-02 | 4.60e-03 | 1.63e-03 | 2.21e-04 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| reflect | 6.10 | Z0 db<=1 | 318187 | 0.885 | 3.40e-02 | 1.15e-02 | 3.77e-03 | 1.23e-03 | 1.51e-04 | 0.95 | 0.97 | 1.02 | 1.12 | 1.63 |
| reflect | 6.10 | Z1 (1,r/2] | 314933 | 0.947 | 4.15e-02 | 1.41e-02 | 4.55e-03 | 1.36e-03 | 1.24e-04 | 1.16 | 1.19 | 1.23 | 1.24 | 1.33 |
| reflect | 6.10 | Z2 (r/2,r] | 467287 | 0.967 | 2.36e-02 | 7.60e-03 | 2.32e-03 | 8.11e-04 | 1.09e-04 | 0.66 | 0.64 | 0.63 | 0.74 | 1.18 |
| reflect | 6.10 | Z3 (r,2r] | 914392 | 1.007 | 3.77e-02 | 1.29e-02 | 4.19e-03 | 1.37e-03 | 1.38e-04 | 1.05 | 1.09 | 1.13 | 1.25 | 1.49 |
| reflect | 6.10 | INT db>=2r+2 | 18236217 | 1.000 | 3.59e-02 | 1.19e-02 | 3.70e-03 | 1.10e-03 | 9.28e-05 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| reflect | 11.92 | Z0 db<=1 | 318187 | 0.968 | 4.00e-02 | 1.40e-02 | 4.59e-03 | 1.36e-03 | 1.89e-04 | 1.21 | 1.38 | 1.62 | 1.83 | 4.03 |
| reflect | 11.92 | Z1 (1,r/2] | 627248 | 0.999 | 5.34e-02 | 1.91e-02 | 6.60e-03 | 2.07e-03 | 1.40e-04 | 1.61 | 1.89 | 2.33 | 2.78 | 3.00 |
| reflect | 11.92 | Z2 (r/2,r] | 918786 | 0.990 | 2.89e-02 | 8.91e-03 | 2.55e-03 | 6.54e-04 | 1.74e-05 | 0.87 | 0.88 | 0.90 | 0.88 | 0.37 |
| reflect | 11.92 | Z3 (r,2r] | 1756747 | 1.004 | 3.00e-02 | 9.25e-03 | 2.66e-03 | 6.62e-04 | 2.96e-05 | 0.91 | 0.91 | 0.94 | 0.89 | 0.63 |
| reflect | 11.92 | INT db>=2r+2 | 16646111 | 1.000 | 3.31e-02 | 1.01e-02 | 2.83e-03 | 7.44e-04 | 4.67e-05 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| reflect | 23.28 | Z0 db<=1 | 318187 | 0.984 | 4.44e-02 | 1.52e-02 | 4.82e-03 | 1.46e-03 | 1.19e-04 | 1.42 | 1.62 | 1.88 | 2.29 | 4.64 |
| reflect | 23.28 | Z1 (1,r/2] | 1546034 | 1.012 | 4.85e-02 | 1.65e-02 | 4.96e-03 | 1.40e-03 | 8.15e-05 | 1.55 | 1.77 | 1.93 | 2.19 | 3.16 |
| reflect | 23.28 | Z2 (r/2,r] | 1756747 | 0.986 | 2.29e-02 | 6.50e-03 | 1.76e-03 | 4.68e-04 | 3.64e-05 | 0.73 | 0.69 | 0.69 | 0.73 | 1.41 |
| reflect | 23.28 | Z3 (r,2r] | 3086970 | 0.996 | 3.03e-02 | 9.20e-03 | 2.47e-03 | 6.16e-04 | 3.08e-05 | 0.97 | 0.98 | 0.96 | 0.96 | 1.19 |
| reflect | 23.28 | INT db>=2r+2 | 13588986 | 1.000 | 3.13e-02 | 9.35e-03 | 2.56e-03 | 6.39e-04 | 2.58e-05 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |

Bootstrap over frames (1000 resamples of the 73 frames), V:

| form | r | zone | ratio>ln10+2 (bootstrap se) | ratio>ln10+4 (bootstrap se) |
|---|---|---|---|---|
| arc | 2.00 | Z0 db<=1 | 1.73 (0.05) | 1.71 (0.09) |
| arc | 3.12 | Z0 db<=1 | 1.55 (0.05) | 1.68 (0.12) |
| arc | 6.10 | Z0 db<=1 | 1.43 (0.06) | 1.83 (0.19) |
| arc | 6.10 | Z1 (1,r/2] | 1.41 (0.06) | 1.48 (0.13) |
| arc | 11.92 | Z0 db<=1 | 1.19 (0.07) | 1.56 (0.21) |
| arc | 11.92 | Z1 (1,r/2] | 1.91 (0.13) | 2.78 (0.31) |
| arc | 23.28 | Z0 db<=1 | 1.50 (0.09) | 1.96 (0.31) |
| arc | 23.28 | Z1 (1,r/2] | 1.44 (0.09) | 1.81 (0.21) |
| reflect | 2.00 | Z0 db<=1 | 0.68 (0.03) | 0.39 (0.04) |
| reflect | 3.12 | Z0 db<=1 | 0.67 (0.03) | 0.47 (0.04) |
| reflect | 6.10 | Z0 db<=1 | 0.97 (0.05) | 1.12 (0.13) |
| reflect | 6.10 | Z1 (1,r/2] | 1.19 (0.04) | 1.24 (0.11) |
| reflect | 11.92 | Z0 db<=1 | 1.38 (0.08) | 1.83 (0.24) |
| reflect | 11.92 | Z1 (1,r/2] | 1.89 (0.11) | 2.78 (0.28) |
| reflect | 23.28 | Z0 db<=1 | 1.62 (0.11) | 2.29 (0.34) |
| reflect | 23.28 | Z1 (1,r/2] | 1.77 (0.12) | 2.19 (0.27) |

### tail_logp(A_th) (thermal rim term)

| form | r | zone | n bg px | sd(A)/sd_INT | share>ln10+1 | share>ln10+2 | share>ln10+3 | share>ln10+4 | share>ln10+6 | ratio>ln10+1 | ratio>ln10+2 | ratio>ln10+3 | ratio>ln10+4 | ratio>ln10+6 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| arc | 2.00 | Z0 db<=1 | 318187 | 0.743 | 3.12e-02 | 1.07e-02 | 4.37e-03 | 1.94e-03 | 5.06e-04 | 1.17 | 0.94 | 0.78 | 0.67 | 0.62 |
| arc | 2.00 | Z1 (1,r/2] | 0 | | | | | | | | | | | |
| arc | 2.00 | Z2 (r/2,r] | 157880 | 0.637 | 9.19e-03 | 2.63e-03 | 9.94e-04 | 3.93e-04 | 6.97e-05 | 0.35 | 0.23 | 0.18 | 0.14 | 0.09 |
| arc | 2.00 | Z3 (r,2r] | 313534 | 0.720 | 1.32e-02 | 4.81e-03 | 1.87e-03 | 8.74e-04 | 2.26e-04 | 0.50 | 0.42 | 0.33 | 0.30 | 0.28 |
| arc | 2.00 | INT db>=2r+2 | 19604296 | 1.000 | 2.66e-02 | 1.14e-02 | 5.59e-03 | 2.89e-03 | 8.16e-04 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| arc | 3.12 | Z0 db<=1 | 318187 | 0.718 | 2.65e-02 | 8.84e-03 | 3.33e-03 | 1.37e-03 | 2.48e-04 | 0.94 | 0.75 | 0.61 | 0.53 | 0.45 |
| arc | 3.12 | Z1 (1,r/2] | 0 | | | | | | | | | | | |
| arc | 3.12 | Z2 (r/2,r] | 314933 | 0.681 | 1.25e-02 | 3.77e-03 | 1.31e-03 | 4.99e-04 | 6.35e-05 | 0.44 | 0.32 | 0.24 | 0.19 | 0.12 |
| arc | 3.12 | Z3 (r,2r] | 467287 | 0.752 | 1.50e-02 | 5.47e-03 | 2.26e-03 | 9.46e-04 | 1.41e-04 | 0.53 | 0.47 | 0.41 | 0.37 | 0.26 |
| arc | 3.12 | INT db>=2r+2 | 19141655 | 1.000 | 2.82e-02 | 1.17e-02 | 5.45e-03 | 2.58e-03 | 5.48e-04 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| arc | 6.10 | Z0 db<=1 | 318187 | 0.770 | 2.66e-02 | 9.41e-03 | 3.40e-03 | 1.29e-03 | 1.79e-04 | 0.82 | 0.78 | 0.70 | 0.64 | 0.50 |
| arc | 6.10 | Z1 (1,r/2] | 314933 | 0.773 | 2.24e-02 | 7.66e-03 | 2.64e-03 | 1.13e-03 | 1.81e-04 | 0.69 | 0.63 | 0.54 | 0.56 | 0.50 |
| arc | 6.10 | Z2 (r/2,r] | 467287 | 0.750 | 1.31e-02 | 3.99e-03 | 1.44e-03 | 5.54e-04 | 5.14e-05 | 0.41 | 0.33 | 0.30 | 0.27 | 0.14 |
| arc | 6.10 | Z3 (r,2r] | 914392 | 0.799 | 1.69e-02 | 5.83e-03 | 2.24e-03 | 9.16e-04 | 1.55e-04 | 0.52 | 0.48 | 0.46 | 0.45 | 0.43 |
| arc | 6.10 | INT db>=2r+2 | 18236217 | 1.000 | 3.23e-02 | 1.21e-02 | 4.88e-03 | 2.02e-03 | 3.59e-04 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| arc | 11.92 | Z0 db<=1 | 318187 | 0.777 | 2.13e-02 | 6.96e-03 | 2.44e-03 | 9.40e-04 | 1.10e-04 | 0.61 | 0.59 | 0.61 | 0.69 | 0.72 |
| arc | 11.92 | Z1 (1,r/2] | 627248 | 0.780 | 2.06e-02 | 6.67e-03 | 2.15e-03 | 7.14e-04 | 6.22e-05 | 0.59 | 0.56 | 0.54 | 0.53 | 0.41 |
| arc | 11.92 | Z2 (r/2,r] | 918786 | 0.779 | 1.47e-02 | 4.09e-03 | 1.22e-03 | 4.09e-04 | 3.16e-05 | 0.42 | 0.34 | 0.30 | 0.30 | 0.21 |
| arc | 11.92 | Z3 (r,2r] | 1756747 | 0.811 | 1.72e-02 | 5.09e-03 | 1.56e-03 | 4.83e-04 | 4.90e-05 | 0.49 | 0.43 | 0.39 | 0.36 | 0.32 |
| arc | 11.92 | INT db>=2r+2 | 16646111 | 1.000 | 3.49e-02 | 1.19e-02 | 4.01e-03 | 1.36e-03 | 1.53e-04 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| arc | 23.28 | Z0 db<=1 | 318187 | 0.792 | 2.19e-02 | 7.12e-03 | 2.76e-03 | 1.06e-03 | 1.60e-04 | 0.59 | 0.58 | 0.72 | 0.91 | 1.53 |
| arc | 23.28 | Z1 (1,r/2] | 1546034 | 0.797 | 2.06e-02 | 6.15e-03 | 1.85e-03 | 5.85e-04 | 3.62e-05 | 0.56 | 0.50 | 0.48 | 0.50 | 0.35 |
| arc | 23.28 | Z2 (r/2,r] | 1756747 | 0.799 | 1.41e-02 | 3.72e-03 | 9.63e-04 | 2.39e-04 | 2.79e-05 | 0.38 | 0.30 | 0.25 | 0.20 | 0.27 |
| arc | 23.28 | Z3 (r,2r] | 3086970 | 0.841 | 1.97e-02 | 5.47e-03 | 1.56e-03 | 4.88e-04 | 2.92e-05 | 0.53 | 0.45 | 0.41 | 0.42 | 0.28 |
| arc | 23.28 | INT db>=2r+2 | 13588986 | 1.000 | 3.69e-02 | 1.22e-02 | 3.82e-03 | 1.16e-03 | 1.04e-04 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| reflect | 2.00 | Z0 db<=1 | 318187 | 0.640 | 2.15e-02 | 5.46e-03 | 1.62e-03 | 6.16e-04 | 8.80e-05 | 0.80 | 0.48 | 0.29 | 0.21 | 0.11 |
| reflect | 2.00 | Z1 (1,r/2] | 0 | | | | | | | | | | | |
| reflect | 2.00 | Z2 (r/2,r] | 157880 | 0.631 | 8.75e-03 | 2.45e-03 | 8.99e-04 | 3.55e-04 | 6.97e-05 | 0.33 | 0.21 | 0.16 | 0.12 | 0.08 |
| reflect | 2.00 | Z3 (r,2r] | 313534 | 0.720 | 1.33e-02 | 4.87e-03 | 1.91e-03 | 8.77e-04 | 2.39e-04 | 0.50 | 0.42 | 0.34 | 0.30 | 0.29 |
| reflect | 2.00 | INT db>=2r+2 | 19604296 | 1.000 | 2.68e-02 | 1.15e-02 | 5.64e-03 | 2.92e-03 | 8.27e-04 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| reflect | 3.12 | Z0 db<=1 | 318187 | 0.558 | 1.29e-02 | 2.74e-03 | 7.32e-04 | 1.92e-04 | 1.89e-05 | 0.46 | 0.23 | 0.13 | 0.07 | 0.03 |
| reflect | 3.12 | Z1 (1,r/2] | 0 | | | | | | | | | | | |
| reflect | 3.12 | Z2 (r/2,r] | 314933 | 0.639 | 9.80e-03 | 2.93e-03 | 9.24e-04 | 3.08e-04 | 5.08e-05 | 0.35 | 0.25 | 0.17 | 0.12 | 0.09 |
| reflect | 3.12 | Z3 (r,2r] | 467287 | 0.752 | 1.51e-02 | 5.53e-03 | 2.31e-03 | 9.76e-04 | 1.52e-04 | 0.53 | 0.47 | 0.42 | 0.37 | 0.27 |
| reflect | 3.12 | INT db>=2r+2 | 19141655 | 1.000 | 2.83e-02 | 1.18e-02 | 5.50e-03 | 2.61e-03 | 5.60e-04 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| reflect | 6.10 | Z0 db<=1 | 318187 | 0.688 | 1.94e-02 | 5.34e-03 | 1.52e-03 | 3.93e-04 | 7.23e-05 | 0.60 | 0.44 | 0.31 | 0.19 | 0.20 |
| reflect | 6.10 | Z1 (1,r/2] | 314933 | 0.677 | 1.57e-02 | 4.81e-03 | 1.76e-03 | 7.30e-04 | 1.33e-04 | 0.48 | 0.39 | 0.36 | 0.36 | 0.37 |
| reflect | 6.10 | Z2 (r/2,r] | 467287 | 0.731 | 1.13e-02 | 3.70e-03 | 1.38e-03 | 5.82e-04 | 3.85e-05 | 0.35 | 0.30 | 0.28 | 0.28 | 0.11 |
| reflect | 6.10 | Z3 (r,2r] | 914392 | 0.799 | 1.70e-02 | 5.88e-03 | 2.26e-03 | 9.31e-04 | 1.59e-04 | 0.52 | 0.48 | 0.46 | 0.46 | 0.44 |
| reflect | 6.10 | INT db>=2r+2 | 18236217 | 1.000 | 3.26e-02 | 1.22e-02 | 4.92e-03 | 2.04e-03 | 3.63e-04 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| reflect | 11.92 | Z0 db<=1 | 318187 | 0.745 | 1.79e-02 | 5.12e-03 | 1.39e-03 | 4.12e-04 | 3.46e-05 | 0.51 | 0.43 | 0.35 | 0.30 | 0.23 |
| reflect | 11.92 | Z1 (1,r/2] | 627248 | 0.765 | 1.99e-02 | 6.57e-03 | 2.31e-03 | 7.81e-04 | 9.41e-05 | 0.57 | 0.55 | 0.57 | 0.57 | 0.61 |
| reflect | 11.92 | Z2 (r/2,r] | 918786 | 0.773 | 1.34e-02 | 3.83e-03 | 1.25e-03 | 4.48e-04 | 7.07e-05 | 0.38 | 0.32 | 0.31 | 0.33 | 0.46 |
| reflect | 11.92 | Z3 (r,2r] | 1756747 | 0.812 | 1.72e-02 | 5.12e-03 | 1.56e-03 | 4.84e-04 | 4.78e-05 | 0.49 | 0.43 | 0.39 | 0.35 | 0.31 |
| reflect | 11.92 | INT db>=2r+2 | 16646111 | 1.000 | 3.50e-02 | 1.19e-02 | 4.03e-03 | 1.37e-03 | 1.53e-04 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| reflect | 23.28 | Z0 db<=1 | 318187 | 0.804 | 2.36e-02 | 7.82e-03 | 2.59e-03 | 8.45e-04 | 9.11e-05 | 0.65 | 0.65 | 0.69 | 0.74 | 0.89 |
| reflect | 23.28 | Z1 (1,r/2] | 1546034 | 0.810 | 2.25e-02 | 7.16e-03 | 2.12e-03 | 6.83e-04 | 5.24e-05 | 0.62 | 0.59 | 0.56 | 0.60 | 0.51 |
| reflect | 23.28 | Z2 (r/2,r] | 1756747 | 0.811 | 1.53e-02 | 4.05e-03 | 1.01e-03 | 2.35e-04 | 2.50e-05 | 0.42 | 0.34 | 0.27 | 0.21 | 0.24 |
| reflect | 23.28 | Z3 (r,2r] | 3086970 | 0.843 | 1.95e-02 | 5.40e-03 | 1.55e-03 | 4.76e-04 | 2.53e-05 | 0.53 | 0.45 | 0.41 | 0.42 | 0.25 |
| reflect | 23.28 | INT db>=2r+2 | 13588986 | 1.000 | 3.66e-02 | 1.21e-02 | 3.76e-03 | 1.15e-03 | 1.03e-04 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |

Bootstrap over frames, tail_logp(A_th):

| form | r | zone | ratio>ln10+2 (bootstrap se) | ratio>ln10+4 (bootstrap se) |
|---|---|---|---|---|
| arc | 2.00 | Z0 db<=1 | 0.94 (0.12) | 0.67 (0.19) |
| arc | 3.12 | Z0 db<=1 | 0.75 (0.10) | 0.53 (0.16) |
| arc | 6.10 | Z0 db<=1 | 0.78 (0.07) | 0.64 (0.10) |
| arc | 6.10 | Z1 (1,r/2] | 0.63 (0.05) | 0.56 (0.11) |
| arc | 11.92 | Z0 db<=1 | 0.59 (0.06) | 0.69 (0.14) |
| arc | 11.92 | Z1 (1,r/2] | 0.56 (0.05) | 0.53 (0.09) |
| arc | 23.28 | Z0 db<=1 | 0.58 (0.06) | 0.91 (0.22) |
| arc | 23.28 | Z1 (1,r/2] | 0.50 (0.05) | 0.50 (0.13) |
| reflect | 2.00 | Z0 db<=1 | 0.48 (0.11) | 0.21 (0.12) |
| reflect | 3.12 | Z0 db<=1 | 0.23 (0.06) | 0.07 (0.04) |
| reflect | 6.10 | Z0 db<=1 | 0.44 (0.05) | 0.19 (0.05) |
| reflect | 6.10 | Z1 (1,r/2] | 0.39 (0.03) | 0.36 (0.07) |
| reflect | 11.92 | Z0 db<=1 | 0.43 (0.04) | 0.30 (0.08) |
| reflect | 11.92 | Z1 (1,r/2] | 0.55 (0.05) | 0.57 (0.09) |
| reflect | 23.28 | Z0 db<=1 | 0.65 (0.07) | 0.74 (0.24) |
| reflect | 23.28 | Z1 (1,r/2] | 0.59 (0.05) | 0.60 (0.13) |

### Th = tail_logp(contrast) + tail_logp(A_th) (full thermal statistic, unshifted)

Thresholds = pooled INT quantiles (bin 0.01): arc r=2.00: 8.30, 14.22, 21.04; arc r=3.12: 8.49, 13.96, 19.58; arc r=6.10: 8.33, 13.16, 18.05; arc r=11.92: 7.51, 11.29, 15.31; arc r=23.28: 6.84, 9.75, 12.42; reflect r=2.00: 8.31, 14.24, 21.07; reflect r=3.12: 8.50, 13.98, 19.61; reflect r=6.10: 8.33, 13.17, 18.06; reflect r=11.92: 7.51, 11.29, 15.30; reflect r=23.28: 6.83, 9.74, 12.43
| form | r | zone | n bg px | share>q0.99 | share>q0.999 | share>q0.9999 | ratio>q0.99 | ratio>q0.999 | ratio>q0.9999 |
|---|---|---|---|---|---|---|---|---|---|
| arc | 2.00 | Z0 db<=1 | 318187 | 6.75e-03 | 3.96e-04 | 0.00e+00 | 0.68 | 0.40 | 0.00 |
| arc | 2.00 | Z1 (1,r/2] | 0 | | | | | | |
| arc | 2.00 | Z2 (r/2,r] | 157880 | 1.93e-03 | 5.70e-05 | 0.00e+00 | 0.19 | 0.06 | 0.00 |
| arc | 2.00 | Z3 (r,2r] | 313534 | 3.87e-03 | 1.75e-04 | 9.57e-06 | 0.39 | 0.18 | 0.10 |
| arc | 2.00 | INT db>=2r+2 | 19604296 | 9.97e-03 | 9.98e-04 | 9.97e-05 | 1.00 | 1.00 | 1.00 |
| arc | 3.12 | Z0 db<=1 | 318187 | 6.18e-03 | 3.65e-04 | 3.77e-05 | 0.62 | 0.36 | 0.38 |
| arc | 3.12 | Z1 (1,r/2] | 0 | | | | | | |
| arc | 3.12 | Z2 (r/2,r] | 314933 | 2.46e-03 | 6.35e-05 | 0.00e+00 | 0.25 | 0.06 | 0.00 |
| arc | 3.12 | Z3 (r,2r] | 467287 | 4.12e-03 | 1.97e-04 | 2.14e-06 | 0.41 | 0.20 | 0.02 |
| arc | 3.12 | INT db>=2r+2 | 19141655 | 9.98e-03 | 9.99e-04 | 9.99e-05 | 1.00 | 1.00 | 1.00 |
| arc | 6.10 | Z0 db<=1 | 318187 | 8.96e-03 | 8.77e-04 | 1.10e-04 | 0.90 | 0.88 | 1.11 |
| arc | 6.10 | Z1 (1,r/2] | 314933 | 5.19e-03 | 5.14e-04 | 7.30e-05 | 0.52 | 0.51 | 0.73 |
| arc | 6.10 | Z2 (r/2,r] | 467287 | 2.20e-03 | 1.61e-04 | 1.93e-05 | 0.22 | 0.16 | 0.19 |
| arc | 6.10 | Z3 (r,2r] | 914392 | 4.30e-03 | 3.92e-04 | 3.50e-05 | 0.43 | 0.39 | 0.35 |
| arc | 6.10 | INT db>=2r+2 | 18236217 | 9.95e-03 | 9.99e-04 | 9.94e-05 | 1.00 | 1.00 | 1.00 |
| arc | 11.92 | Z0 db<=1 | 318187 | 9.90e-03 | 1.44e-03 | 2.80e-04 | 0.99 | 1.44 | 2.81 |
| arc | 11.92 | Z1 (1,r/2] | 627248 | 6.37e-03 | 6.92e-04 | 2.02e-04 | 0.64 | 0.70 | 2.04 |
| arc | 11.92 | Z2 (r/2,r] | 918786 | 2.44e-03 | 2.27e-04 | 3.48e-05 | 0.24 | 0.23 | 0.35 |
| arc | 11.92 | Z3 (r,2r] | 1756747 | 4.20e-03 | 3.24e-04 | 3.07e-05 | 0.42 | 0.33 | 0.31 |
| arc | 11.92 | INT db>=2r+2 | 16646111 | 9.98e-03 | 9.94e-04 | 9.95e-05 | 1.00 | 1.00 | 1.00 |
| arc | 23.28 | Z0 db<=1 | 318187 | 1.09e-02 | 1.83e-03 | 3.96e-04 | 1.10 | 1.84 | 3.97 |
| arc | 23.28 | Z1 (1,r/2] | 1546034 | 7.04e-03 | 7.92e-04 | 1.16e-04 | 0.71 | 0.80 | 1.17 |
| arc | 23.28 | Z2 (r/2,r] | 1756747 | 2.12e-03 | 1.15e-04 | 3.42e-06 | 0.21 | 0.12 | 0.03 |
| arc | 23.28 | Z3 (r,2r] | 3086970 | 4.46e-03 | 6.16e-04 | 1.89e-04 | 0.45 | 0.62 | 1.89 |
| arc | 23.28 | INT db>=2r+2 | 13588986 | 9.94e-03 | 9.93e-04 | 9.98e-05 | 1.00 | 1.00 | 1.00 |
| reflect | 2.00 | Z0 db<=1 | 318187 | 4.34e-03 | 1.45e-04 | 0.00e+00 | 0.44 | 0.14 | 0.00 |
| reflect | 2.00 | Z1 (1,r/2] | 0 | | | | | | |
| reflect | 2.00 | Z2 (r/2,r] | 157880 | 1.84e-03 | 4.43e-05 | 0.00e+00 | 0.18 | 0.04 | 0.00 |
| reflect | 2.00 | Z3 (r,2r] | 313534 | 3.89e-03 | 1.79e-04 | 9.57e-06 | 0.39 | 0.18 | 0.10 |
| reflect | 2.00 | INT db>=2r+2 | 19604296 | 9.96e-03 | 9.98e-04 | 9.97e-05 | 1.00 | 1.00 | 1.00 |
| reflect | 3.12 | Z0 db<=1 | 318187 | 3.35e-03 | 1.26e-04 | 2.51e-05 | 0.34 | 0.13 | 0.25 |
| reflect | 3.12 | Z1 (1,r/2] | 0 | | | | | | |
| reflect | 3.12 | Z2 (r/2,r] | 314933 | 2.09e-03 | 4.76e-05 | 0.00e+00 | 0.21 | 0.05 | 0.00 |
| reflect | 3.12 | Z3 (r,2r] | 467287 | 4.13e-03 | 1.95e-04 | 2.14e-06 | 0.41 | 0.19 | 0.02 |
| reflect | 3.12 | INT db>=2r+2 | 19141655 | 9.98e-03 | 9.99e-04 | 9.99e-05 | 1.00 | 1.00 | 1.00 |
| reflect | 6.10 | Z0 db<=1 | 318187 | 6.98e-03 | 5.25e-04 | 6.60e-05 | 0.70 | 0.53 | 0.66 |
| reflect | 6.10 | Z1 (1,r/2] | 314933 | 3.87e-03 | 3.30e-04 | 4.45e-05 | 0.39 | 0.33 | 0.45 |
| reflect | 6.10 | Z2 (r/2,r] | 467287 | 1.96e-03 | 1.31e-04 | 1.07e-05 | 0.20 | 0.13 | 0.11 |
| reflect | 6.10 | Z3 (r,2r] | 914392 | 4.32e-03 | 3.93e-04 | 3.50e-05 | 0.43 | 0.39 | 0.35 |
| reflect | 6.10 | INT db>=2r+2 | 18236217 | 9.99e-03 | 9.99e-04 | 9.97e-05 | 1.00 | 1.00 | 1.00 |
| reflect | 11.92 | Z0 db<=1 | 318187 | 8.09e-03 | 1.06e-03 | 2.33e-04 | 0.81 | 1.06 | 2.33 |
| reflect | 11.92 | Z1 (1,r/2] | 627248 | 5.81e-03 | 7.72e-04 | 1.58e-04 | 0.58 | 0.77 | 1.58 |
| reflect | 11.92 | Z2 (r/2,r] | 918786 | 2.25e-03 | 2.33e-04 | 1.96e-05 | 0.22 | 0.23 | 0.20 |
| reflect | 11.92 | Z3 (r,2r] | 1756747 | 4.20e-03 | 3.23e-04 | 3.13e-05 | 0.42 | 0.32 | 0.31 |
| reflect | 11.92 | INT db>=2r+2 | 16646111 | 1.00e-02 | 9.98e-04 | 9.97e-05 | 1.00 | 1.00 | 1.00 |
| reflect | 23.28 | Z0 db<=1 | 318187 | 1.04e-02 | 1.40e-03 | 3.21e-04 | 1.04 | 1.41 | 3.24 |
| reflect | 23.28 | Z1 (1,r/2] | 1546034 | 7.14e-03 | 8.45e-04 | 1.07e-04 | 0.72 | 0.85 | 1.08 |
| reflect | 23.28 | Z2 (r/2,r] | 1756747 | 2.22e-03 | 9.56e-05 | 1.71e-06 | 0.22 | 0.10 | 0.02 |
| reflect | 23.28 | Z3 (r,2r] | 3086970 | 4.47e-03 | 6.14e-04 | 1.85e-04 | 0.45 | 0.62 | 1.87 |
| reflect | 23.28 | INT db>=2r+2 | 13588986 | 9.95e-03 | 9.92e-04 | 9.89e-05 | 1.00 | 1.00 | 1.00 |

Bootstrap over frames, Th (thresholds held fixed):

| form | r | zone | ratio>q0.999 (bootstrap se) | ratio>q0.9999 (bootstrap se) |
|---|---|---|---|---|
| arc | 2.00 | Z0 db<=1 | 0.40 (0.14) | 0.00 (0.00) |
| arc | 3.12 | Z0 db<=1 | 0.36 (0.11) | 0.38 (0.30) |
| arc | 6.10 | Z0 db<=1 | 0.88 (0.17) | 1.11 (0.64) |
| arc | 6.10 | Z1 (1,r/2] | 0.51 (0.14) | 0.73 (0.54) |
| arc | 11.92 | Z0 db<=1 | 1.44 (0.29) | 2.81 (1.47) |
| arc | 11.92 | Z1 (1,r/2] | 0.70 (0.20) | 2.04 (1.20) |
| arc | 23.28 | Z0 db<=1 | 1.84 (0.44) | 3.97 (2.03) |
| arc | 23.28 | Z1 (1,r/2] | 0.80 (0.25) | 1.17 (0.62) |
| reflect | 2.00 | Z0 db<=1 | 0.14 (0.06) | 0.00 (0.00) |
| reflect | 3.12 | Z0 db<=1 | 0.13 (0.05) | 0.25 (0.24) |
| reflect | 6.10 | Z0 db<=1 | 0.53 (0.13) | 0.66 (0.46) |
| reflect | 6.10 | Z1 (1,r/2] | 0.33 (0.10) | 0.45 (0.42) |
| reflect | 11.92 | Z0 db<=1 | 1.06 (0.25) | 2.33 (1.35) |
| reflect | 11.92 | Z1 (1,r/2] | 0.77 (0.19) | 1.58 (1.00) |
| reflect | 23.28 | Z0 db<=1 | 1.41 (0.41) | 3.24 (1.51) |
| reflect | 23.28 | Z1 (1,r/2] | 0.85 (0.22) | 1.08 (0.57) |

### Weight-field magnitude at the centre pixel (mean over background pixels of the zone, relative to INT; independent of the border form)

| r | zone | hypot(e1+l1, e2+l2) / INT | hypot(t1, t2) / INT |
|---|---|---|---|
| 2.00 | Z0 db<=1 | 0.926 | 0.636 |
| 2.00 | Z2 (r/2,r] | 1.009 | 0.780 |
| 2.00 | Z3 (r,2r] | 1.012 | 0.811 |
| 2.00 | INT db>=2r+2 | 1.000 | 1.000 |
| 3.12 | Z0 db<=1 | 0.927 | 0.633 |
| 3.12 | Z2 (r/2,r] | 1.011 | 0.791 |
| 3.12 | Z3 (r,2r] | 1.008 | 0.799 |
| 3.12 | INT db>=2r+2 | 1.000 | 1.000 |
| 6.10 | Z0 db<=1 | 0.927 | 0.625 |
| 6.10 | Z1 (1,r/2] | 1.012 | 0.782 |
| 6.10 | Z2 (r/2,r] | 1.009 | 0.789 |
| 6.10 | Z3 (r,2r] | 1.011 | 0.749 |
| 6.10 | INT db>=2r+2 | 1.000 | 1.000 |
| 11.92 | Z0 db<=1 | 0.929 | 0.611 |
| 11.92 | Z1 (1,r/2] | 1.013 | 0.770 |
| 11.92 | Z2 (r/2,r] | 1.012 | 0.740 |
| 11.92 | Z3 (r,2r] | 1.027 | 0.734 |
| 11.92 | INT db>=2r+2 | 1.000 | 1.000 |
| 23.28 | Z0 db<=1 | 0.934 | 0.585 |
| 23.28 | Z1 (1,r/2] | 1.018 | 0.720 |
| 23.28 | Z2 (r/2,r] | 1.032 | 0.702 |
| 23.28 | Z3 (r,2r] | 1.020 | 0.757 |
| 23.28 | INT db>=2r+2 | 1.000 | 1.000 |

## Part 2 tables (candidates and objects, stored runs)

Frames: 217 (all). Candidate area: whole-frame pixels of the zone for the candidate's own radius (exact, per radius), x 217 frames; density per band = sum over the radii of the band of count(r, zone) / area(r, zone). Column "bg-area ratio" uses instead the frame pixels more than 6 px from every box (the same exclusion as the candidates). Column "mid-r ratio" uses the whole-frame area of the band's middle radius for all its candidates.

**V peaks (statistic 0), U[:,0]**

| run | band | U >= | n (db<=r) | n (r<db<=2r) | n (db>2r) | dens/Mpx db<=r | dens r<db<=2r | dens db>2r | ratio (db<=r)/(db>2r) | ratio (r,2r]/(db>2r) | bg-area ratio (db<=r)/(db>2r) | mid-r ratio (db<=r)/(db>2r) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| writer, arc | 0 | 4 | 77 | 41 | 2229 | 47.4 | 32.2 | 32.7 | 1.45 | 0.98 | 1.43 | 1.58 |
| writer, arc | 0 | 6 | 6 | 8 | 252 | 3.5 | 5.8 | 3.7 | 0.95 | 1.56 | 0.93 | 1.09 |
| writer, arc | 0 | 8 | 1 | 1 | 26 | 0.5 | 0.7 | 0.4 | 1.32 | 1.78 | 1.29 | 1.76 |
| writer, arc | 1 | 4 | 95 | 44 | 1619 | 39.6 | 18.7 | 24.4 | 1.62 | 0.77 | 1.59 | 1.57 |
| writer, arc | 1 | 6 | 19 | 4 | 179 | 8.0 | 1.8 | 2.7 | 2.98 | 0.66 | 2.93 | 2.84 |
| writer, arc | 1 | 8 | 5 | 0 | 23 | 2.1 | 0.0 | 0.3 | 6.08 | 0.00 | 5.97 | 5.81 |
| writer, arc | 2 | 4 | 196 | 85 | 1332 | 41.4 | 18.8 | 21.6 | 1.92 | 0.87 | 1.89 | 1.84 |
| writer, arc | 2 | 6 | 22 | 2 | 119 | 4.5 | 0.4 | 1.9 | 2.36 | 0.23 | 2.32 | 2.31 |
| writer, arc | 2 | 8 | 3 | 0 | 9 | 0.7 | 0.0 | 0.1 | 4.95 | 0.00 | 4.86 | 4.17 |
| writer, arc | 3 | 4 | 198 | 90 | 734 | 19.1 | 10.0 | 14.2 | 1.34 | 0.71 | 1.32 | 1.16 |
| writer, arc | 3 | 6 | 24 | 9 | 62 | 2.1 | 0.9 | 1.2 | 1.78 | 0.76 | 1.75 | 1.67 |
| writer, arc | 3 | 8 | 3 | 0 | 3 | 0.2 | 0.0 | 0.1 | 4.15 | 0.00 | 4.07 | 4.31 |
| lab, reflect | 0 | 4 | 23 | 43 | 2294 | 14.4 | 34.5 | 33.6 | 0.43 | 1.03 | 0.42 | 0.46 |
| lab, reflect | 0 | 6 | 1 | 8 | 261 | 0.5 | 5.8 | 3.8 | 0.13 | 1.50 | 0.13 | 0.17 |
| lab, reflect | 0 | 8 | 0 | 1 | 27 | 0.0 | 0.7 | 0.4 | 0.00 | 1.71 | 0.00 | 0.00 |
| lab, reflect | 1 | 4 | 52 | 48 | 1663 | 21.8 | 20.5 | 25.0 | 0.87 | 0.82 | 0.85 | 0.84 |
| lab, reflect | 1 | 6 | 4 | 5 | 183 | 1.6 | 2.3 | 2.7 | 0.58 | 0.83 | 0.57 | 0.58 |
| lab, reflect | 1 | 8 | 0 | 0 | 25 | 0.0 | 0.0 | 0.4 | 0.00 | 0.00 | 0.00 | 0.00 |
| lab, reflect | 2 | 4 | 191 | 84 | 1327 | 40.9 | 18.7 | 21.5 | 1.91 | 0.87 | 1.87 | 1.80 |
| lab, reflect | 2 | 6 | 23 | 4 | 117 | 4.8 | 1.0 | 1.9 | 2.53 | 0.51 | 2.48 | 2.46 |
| lab, reflect | 2 | 8 | 3 | 0 | 9 | 0.6 | 0.0 | 0.1 | 4.02 | 0.00 | 3.95 | 4.17 |
| lab, reflect | 3 | 4 | 245 | 87 | 726 | 23.4 | 9.7 | 14.1 | 1.66 | 0.69 | 1.63 | 1.45 |
| lab, reflect | 3 | 6 | 29 | 5 | 64 | 2.6 | 0.5 | 1.2 | 2.06 | 0.43 | 2.02 | 1.95 |
| lab, reflect | 3 | 8 | 4 | 0 | 3 | 0.4 | 0.0 | 0.1 | 6.70 | 0.00 | 6.57 | 5.74 |

**Th peaks (statistic 1), U[:,1]**

| run | band | U >= | n (db<=r) | n (r<db<=2r) | n (db>2r) | dens/Mpx db<=r | dens r<db<=2r | dens db>2r | ratio (db<=r)/(db>2r) | ratio (r,2r]/(db>2r) | bg-area ratio (db<=r)/(db>2r) | mid-r ratio (db<=r)/(db>2r) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| writer, arc | 0 | 4 | 8 | 9 | 2342 | 5.2 | 7.8 | 34.2 | 0.15 | 0.23 | 0.15 | 0.16 |
| writer, arc | 0 | 6 | 1 | 1 | 213 | 0.7 | 1.0 | 3.1 | 0.22 | 0.33 | 0.21 | 0.21 |
| writer, arc | 0 | 8 | 0 | 0 | 9 | 0.0 | 0.0 | 0.1 | 0.00 | 0.00 | 0.00 | 0.00 |
| writer, arc | 1 | 4 | 29 | 15 | 1967 | 10.7 | 5.9 | 29.6 | 0.36 | 0.20 | 0.35 | 0.39 |
| writer, arc | 1 | 6 | 3 | 3 | 152 | 1.3 | 1.3 | 2.3 | 0.56 | 0.55 | 0.55 | 0.53 |
| writer, arc | 1 | 8 | 0 | 0 | 21 | 0.0 | 0.0 | 0.3 | 0.00 | 0.00 | 0.00 | 0.00 |
| writer, arc | 2 | 4 | 76 | 40 | 1845 | 16.8 | 9.7 | 29.6 | 0.57 | 0.33 | 0.56 | 0.52 |
| writer, arc | 2 | 6 | 12 | 8 | 185 | 2.7 | 2.1 | 3.0 | 0.90 | 0.70 | 0.89 | 0.81 |
| writer, arc | 2 | 8 | 1 | 3 | 22 | 0.2 | 0.8 | 0.3 | 0.58 | 2.24 | 0.57 | 0.57 |
| writer, arc | 3 | 4 | 104 | 57 | 1063 | 11.7 | 7.3 | 19.4 | 0.60 | 0.37 | 0.59 | 0.42 |
| writer, arc | 3 | 6 | 17 | 9 | 127 | 1.9 | 1.1 | 2.3 | 0.84 | 0.48 | 0.82 | 0.58 |
| writer, arc | 3 | 8 | 2 | 1 | 15 | 0.2 | 0.1 | 0.3 | 0.63 | 0.43 | 0.62 | 0.57 |
| lab, reflect | 0 | 4 | 5 | 8 | 2350 | 3.4 | 6.8 | 34.3 | 0.10 | 0.20 | 0.10 | 0.10 |
| lab, reflect | 0 | 6 | 1 | 1 | 215 | 0.7 | 1.0 | 3.1 | 0.21 | 0.32 | 0.21 | 0.21 |
| lab, reflect | 0 | 8 | 0 | 0 | 9 | 0.0 | 0.0 | 0.1 | 0.00 | 0.00 | 0.00 | 0.00 |
| lab, reflect | 1 | 4 | 12 | 14 | 1975 | 4.6 | 5.6 | 29.7 | 0.15 | 0.19 | 0.15 | 0.16 |
| lab, reflect | 1 | 6 | 3 | 2 | 148 | 1.3 | 0.9 | 2.2 | 0.58 | 0.41 | 0.57 | 0.54 |
| lab, reflect | 1 | 8 | 0 | 0 | 20 | 0.0 | 0.0 | 0.3 | 0.00 | 0.00 | 0.00 | 0.00 |
| lab, reflect | 2 | 4 | 56 | 43 | 1879 | 12.3 | 10.4 | 30.1 | 0.41 | 0.34 | 0.40 | 0.37 |
| lab, reflect | 2 | 6 | 6 | 6 | 191 | 1.2 | 1.6 | 3.1 | 0.39 | 0.51 | 0.39 | 0.39 |
| lab, reflect | 2 | 8 | 2 | 2 | 25 | 0.4 | 0.5 | 0.4 | 1.02 | 1.31 | 1.00 | 1.00 |
| lab, reflect | 3 | 4 | 99 | 55 | 1072 | 11.2 | 7.0 | 19.6 | 0.57 | 0.36 | 0.56 | 0.40 |
| lab, reflect | 3 | 6 | 14 | 6 | 120 | 1.6 | 0.7 | 2.2 | 0.75 | 0.34 | 0.74 | 0.50 |
| lab, reflect | 3 | 8 | 0 | 0 | 13 | 0.0 | 0.0 | 0.2 | 0.00 | 0.00 | 0.00 | 0.00 |

All background candidates (far from boxes, any evidence), share per zone, both runs (reference: is the peak density itself uniform?):

| run | statistic | band | n db<=r | n r<db<=2r | n db>2r | density ratio (db<=r)/(db>2r) |
|---|---|---|---|---|---|---|
| writer, arc | V | 0 | 2759 | 1210 | 77848 | 1.52 |
| writer, arc | V | 1 | 3792 | 2453 | 74419 | 1.39 |
| writer, arc | V | 2 | 7472 | 4577 | 70319 | 1.38 |
| writer, arc | V | 3 | 10377 | 6398 | 41964 | 1.38 |
| writer, arc | Th | 0 | 1292 | 642 | 77024 | 0.74 |
| writer, arc | Th | 1 | 2041 | 1128 | 76469 | 0.75 |
| writer, arc | Th | 2 | 4218 | 2670 | 75162 | 0.77 |
| writer, arc | Th | 3 | 11288 | 7480 | 63921 | 1.12 |
| lab, reflect | V | 0 | 1384 | 1247 | 79161 | 0.77 |
| lab, reflect | V | 1 | 2902 | 2450 | 75299 | 1.03 |
| lab, reflect | V | 2 | 7266 | 4627 | 70471 | 1.34 |
| lab, reflect | V | 3 | 10452 | 6619 | 42207 | 1.36 |
| lab, reflect | Th | 0 | 843 | 585 | 77513 | 0.49 |
| lab, reflect | Th | 1 | 1417 | 1072 | 77128 | 0.51 |
| lab, reflect | Th | 2 | 3665 | 2700 | 75664 | 0.67 |
| lab, reflect | Th | 3 | 11150 | 7536 | 64208 | 1.09 |

**Objects** (rows of `mines`; position = founder; strips by db of the object; area share of the strip in the frame: db<8 0.0555, 8<=db<30 0.1445, db>=30 0.8000)

| run | strip | area share | bg objects (all) | bg L_sensor>=0 | bg score>=0 | label-2 L_sensor>=0 | label-2 score>=0 | answers (score>=0) matching no box |
|---|---|---|---|---|---|---|---|---|
| writer, arc | db<8 | 0.0555 | 10941 | 15 | 20 | 1 | 1 | 21 |
| writer, arc | 8<=db<30 | 0.1445 | 18561 | 8 | 5 | 1 | 4 | 9 |
| writer, arc | db>=30 | 0.8000 | 123937 | 57 | 63 | 48 | 69 | 133 |
| lab, reflect | db<8 | 0.0555 | 9754 | 4 | 7 | 2 | 2 | 9 |
| lab, reflect | 8<=db<30 | 0.1445 | 18432 | 6 | 4 | 1 | 4 | 8 |
| lab, reflect | db>=30 | 0.8000 | 124779 | 54 | 63 | 46 | 61 | 125 |

Boxes touching the border (box within 2 px of the frame edge):

| run | boxes (all) | border boxes | border boxes found (score>=0, PROBLEM.md matching) | answered objects within 2 px of a border box |
|---|---|---|---|---|
| writer, arc | 1763 | 104 | 91 | 91 |
| lab, reflect | 1763 | 104 | 84 | 84 |
