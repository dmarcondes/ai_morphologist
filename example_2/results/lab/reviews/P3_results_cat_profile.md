# P3: radial profile catalogue, leave-one-session-out

Script: `reviews/P3_cat_profile.py` (header gives the re-run command). Scratch: `/tmp/P3prof/`.


## Implementation choices and deviations from the brief

- Ring membership uses 4x4 sub-pixel supersampling (fractional weights), the same function for the template views
  (direct computation at the exact, possibly half-integer, centre and exact R = s/2) and for the recognition
  (FFT convolution with ring kernels at integer object positions and radii quantised to 4*1.15^n px, n = 0..17).
  So template and test profiles are computed with slightly different R (quantisation error <= 7%) and centre grids.
- Box size s = (h+w)/2 with h = y1-y0+1, w = x1-x0+1 (boxes are inclusive). Box-size classes of 4a use the same s.
- Pixels outside the image are excluded from the ring means; a ring needs >= 50% of its weight inside the image,
  otherwise the profile at that centre is undefined (correlation -1). Profile undefined also if its norm < 1e-6.
- Centre refinement: templates over integer offsets with dy^2+dx^2 <= 4 (13 positions) around the box centre;
  recognition over integer offsets with dy^2+dx^2 <= 9 (29 positions) around the object.
- Catalogue entries are the sites that have a template for all of P1, P2, P3 (>= 5 views each); in practice the sets are identical.
- The frame scale k (`scale` from the registration, else `medAT_boxes`) is computed by the lab from the target boxes
  of the frame itself, including for the held-out session. The brief prescribes it; it is a use of held-out target
  information (the size of the frame's AT boxes) in the radius of the test. The scale-free variant does not use it.
- "Unboxed mine" uses the layout's site positions of the held-out session (built from its boxes); this is used only for labelling
  objects in the evaluation, not in any score.
- 4a restricted AUC: objects outside lab score [-6, +3] are removed before choosing a box's best in-box object and from the non-mines.
  Boxes with no in-box object are left out of the AUCs (count given) and are counted as never ranked in 4b.
- 4c: the 3 px merging is greedy non-maximum suppression in decreasing Z (distance < 3 px). It is applied to all objects once;
  for any threshold this equals merging among the answers. The lab baseline (90/61/142) has no merging; w = 0 shows the effect of merging alone.
  "Answers on no box" include answers inside a box already taken by a higher answer (column "dup").
  The equal-142 threshold is a single pooled threshold on Z across the three sessions (the largest answer set with <= 142 answers on no box).
- Best variant for the scale-free run chosen by the pooled AUC of 4a (all boxes, unrestricted), a choice made on the held-out results themselves.

## Summary of the measured numbers (pooled over the three held-out sessions)

- Template stage: 1484 usable views and 15/18/19 templates (morning/noon/afternoon). Mean within-site LOO correlation is 0.81-0.94.
  The mean correlation with the other sites of the same session is 0.13-0.15 in the morning and 0.51-0.68 at noon and in the afternoon (P1/P2/P3).
  Of the by-eye pairs, the noon-afternoon pairs of all four bodies are rank 1-4 matches with r 0.965-0.995. The morning partners are
  weaker: yellow disc r 0.61-0.92, blue disc r -0.01-0.34, square r 0.90-0.99, dome r 0.84-0.96, at ranks 1-12.
- Boxed vs non-mine AUC (frame scale, all boxes): S_prof P1 0.747 / P2 0.721 / P3 0.710 / P1 scale-free 0.754, against 0.996 for the lab score.
  On objects with lab score in [-6, +3]: 0.636 / 0.604 / 0.589 / 0.675, against 0.897 for the lab score.
- Of the 151 boxes the lab misses, these have rank < 3 among their frame's non-mine objects: P1 10, P2 9, P3 10, P1 scale-free 3, lab score 78.
  P1 gets 7 of its 10 from afternoon AT boxes.
- Combination Z: no w in {0.25, 0.5, 1} lowers the misses at the lab threshold 0. Pooled misses go from 151 up to 152-171, while the answers on no box drop from 142 to 99-140.
  Holding the answers on no box at 142, the misses become 145-150 against 150 for the merged lab score at w = 0. The lowest is P3 at w = 0.25 (85 AP + 60 AT) and at w = 0.5 (84 + 61), 145 each.
- morning:10 (dome, 28 missed): the best P1 rank among the missed boxes is 2 (f0046). The median rank is 113.5 against 2-3 non-mines. The best in-box match is mostly
  noon:9 (28 of 50), never the dome template noon:17. noon:15: 0-3 of 14 missed boxes reach rank < 3 depending on the variant (lab score: 12). noon:1: 0 of 15 in every variant.
- Pipeline check (10 frames, `reviews/P3_cat_profile_insess_check.py`, templates of the frame's OWN session, so not leave-one-out):
  boxed vs not-boxed AUC is P1 0.846 / P2 0.732 / P3 0.844 with in-session templates, against 0.754 / 0.742 / 0.718 for LOSO on the same 10 frames (88 boxes).

## 0. Sanity checks

- Reproduction of the lab run with `P3_view.match`: missed AP = 90, missed AT = 61, total missed = 151, answers on no box = 142 (brief: 90 / 61 / 151 / 142).
- Objects: 156834 in 217 frames. Boxes: 1763.
- Frames with neither `scale` nor finite `medAT_boxes` (skipped for the frame-scale variants): 0. Registered frames: 185; the other 32 use `medAT_boxes`.

Usable template views per session (boxes with `box_sites`>=0):

| session | boxes with site | touching border | size<10 px | ring coverage <50% | used views | sites with >=5 views (templates) |
|---|---|---|---|---|---|---|
| morning | 600 | 29 | 1 | 0 | 570 | 15 (P2 15, P3 15) |
| noon | 676 | 31 | 69 | 0 | 576 | 18 (P2 18, P3 18) |
| afternoon | 393 | 18 | 37 | 0 | 338 | 19 (P2 19, P3 19) |

Catalogue per held-out session (templates of the other two sessions): morning: 37 entries, noon: 34 entries, afternoon: 33 entries.

Run time: scoring stage 680 s wall with 4 processes (report stage 551 s, template stage 126 s; per-frame times in the score files: median 12.6 s).
Entries with R_e >= 4 px per frame (frame scale): median 32, min 0; frames with no usable entry at all (S_prof = -1 everywhere): 3.

## 1. Templates: within-site and between-site correlations

Per view: correlation with its own site template computed without that view (leave-that-view-out, renormalised), and the mean correlation with the templates of the other sites of the same session (and of all other sites, both sessions included). Only views of sites with a template (>=5 views).

| variant | session | n views | mean within-site r (LOO) | median | mean r vs other sites same session | mean r vs all other sites (all sessions) |
|---|---|---|---|---|---|---|
| P1 | morning | 565 | 0.813 | 0.926 | 0.136 | 0.257 |
| P1 | noon | 576 | 0.921 | 0.961 | 0.630 | 0.518 |
| P1 | afternoon | 336 | 0.853 | 0.943 | 0.526 | 0.477 |
| P2 | morning | 565 | 0.749 | 0.922 | 0.154 | 0.306 |
| P2 | noon | 576 | 0.936 | 0.973 | 0.679 | 0.572 |
| P2 | afternoon | 336 | 0.853 | 0.952 | 0.594 | 0.531 |
| P3 | morning | 565 | 0.827 | 0.922 | 0.127 | 0.238 |
| P3 | noon | 576 | 0.921 | 0.960 | 0.613 | 0.500 |
| P3 | afternoon | 336 | 0.853 | 0.941 | 0.510 | 0.461 |

Template-to-template: for every site, its best-correlated site in each other session (template of each site from its own session only).


### P1

| site | cls | rel | n views | best morning (r, cls, rel) | best noon | best afternoon |
|---|---|---|---|---|---|---|
| morning:0 | at_plastic | 1.15 | 35 |  | noon:6 (0.963, at_plastic, 0.83) | afternoon:11 (0.973, at_plastic, 1.16) |
| morning:1 | at_plastic | 0.96 | 45 |  | noon:16 (0.987, at_plastic, 1.06) | afternoon:4 (0.996, at_plastic, 1.26) |
| morning:2 | at_plastic | 1.06 | 43 |  | noon:1 (0.961, ap_plastic, 0.34) | afternoon:10 (0.961, at_plastic, 0.91) |
| morning:3 | at_plastic | 0.81 | 49 |  | noon:11 (0.996, at_plastic, 0.81) | afternoon:13 (0.995, at_plastic, 1.07) |
| morning:4 | at_plastic | 0.76 | 44 |  | noon:10 (0.848, at_plastic, 0.80) | afternoon:17 (0.879, ap_plastic, 0.43) |
| morning:5 | at_plastic | 0.91 | 43 |  | noon:12 (0.221, at_plastic, 1.03) | afternoon:12 (0.535, at_plastic, 1.01) |
| morning:6 | at_plastic | 0.99 | 44 |  | noon:12 (0.183, at_plastic, 1.03) | afternoon:12 (0.455, at_plastic, 1.01) |
| morning:7 | at_plastic | 0.94 | 43 |  | noon:2 (0.216, ap_plastic, 0.27) | afternoon:0 (0.657, ap_plastic, 0.45) |
| morning:8 | at_plastic | 1.03 | 50 |  | noon:3 (0.829, ap_plastic, 0.46) | afternoon:5 (0.910, at_plastic, 1.08) |
| morning:9 | at_plastic | 1.22 | 51 |  | noon:16 (0.998, at_plastic, 1.06) | afternoon:13 (0.996, at_plastic, 1.07) |
| morning:10 | at_metal | 0.88 | 47 |  | noon:9 (0.969, at_plastic, 0.92) | afternoon:8 (0.978, ap_metal, 0.46) |
| morning:11 | at_metal | 1.04 | 45 |  | noon:12 (0.475, at_plastic, 1.03) | afternoon:12 (0.755, at_plastic, 1.01) |
| morning:12 | ap_plastic | 0.52 | 14 |  | noon:2 (0.524, ap_plastic, 0.27) | afternoon:0 (0.852, ap_plastic, 0.45) |
| morning:18 | ap_metal | 0.43 | 6 |  | noon:9 (0.957, at_plastic, 0.92) | afternoon:15 (0.961, at_metal, 0.87) |
| morning:21 | ap_metal | 0.31 | 6 |  | noon:17 (0.849, at_metal, 0.90) | afternoon:3 (0.795, at_plastic, 0.92) |
| noon:0 | ap_metal | 0.32 | 19 | morning:3 (0.975, at_plastic, 0.81) |  | afternoon:10 (0.988, at_plastic, 0.91) |
| noon:1 | ap_plastic | 0.34 | 18 | morning:2 (0.961, at_plastic, 1.06) |  | afternoon:2 (0.963, ap_plastic, 0.51) |
| noon:2 | ap_plastic | 0.27 | 16 | morning:10 (0.940, at_metal, 0.88) |  | afternoon:8 (0.966, ap_metal, 0.46) |
| noon:3 | ap_plastic | 0.46 | 25 | morning:3 (0.981, at_plastic, 0.81) |  | afternoon:9 (0.979, at_plastic, 0.99) |
| noon:4 | ap_plastic | 0.55 | 36 | morning:18 (0.931, ap_metal, 0.43) |  | afternoon:8 (0.956, ap_metal, 0.46) |
| noon:5 | at_plastic | 1.00 | 35 | morning:1 (0.985, at_plastic, 0.96) |  | afternoon:4 (0.994, at_plastic, 1.26) |
| noon:6 | at_plastic | 0.83 | 41 | morning:1 (0.979, at_plastic, 0.96) |  | afternoon:4 (0.985, at_plastic, 1.26) |
| noon:7 | at_metal | 1.06 | 42 | morning:0 (0.853, at_plastic, 1.15) |  | afternoon:5 (0.962, at_plastic, 1.08) |
| noon:8 | at_plastic | 1.09 | 43 | morning:0 (0.896, at_plastic, 1.15) |  | afternoon:11 (0.941, at_plastic, 1.16) |
| noon:9 | at_plastic | 0.92 | 37 | morning:10 (0.969, at_metal, 0.88) |  | afternoon:16 (0.974, ap_metal, 0.41) |
| noon:10 | at_plastic | 0.80 | 39 | morning:10 (0.914, at_metal, 0.88) |  | afternoon:1 (0.992, ap_plastic, 0.38) |
| noon:11 | at_plastic | 0.81 | 38 | morning:3 (0.996, at_plastic, 0.81) |  | afternoon:10 (0.994, at_plastic, 0.91) |
| noon:12 | at_plastic | 1.03 | 37 | morning:11 (0.475, at_metal, 1.04) |  | afternoon:12 (0.917, at_plastic, 1.01) |
| noon:13 | at_plastic | 1.07 | 37 | morning:8 (0.724, at_plastic, 1.03) |  | afternoon:14 (0.916, ap_plastic, 1.02) |
| noon:14 | at_plastic | 1.21 | 35 | morning:1 (0.986, at_plastic, 0.96) |  | afternoon:4 (0.990, at_plastic, 1.26) |
| noon:15 | ap_metal | 0.43 | 18 | morning:3 (0.985, at_plastic, 0.81) |  | afternoon:10 (0.977, at_plastic, 0.91) |
| noon:16 | at_plastic | 1.06 | 30 | morning:9 (0.998, at_plastic, 1.22) |  | afternoon:13 (0.996, at_plastic, 1.07) |
| noon:17 | at_metal | 0.90 | 30 | morning:9 (0.936, at_plastic, 1.22) |  | afternoon:15 (0.974, at_metal, 0.87) |
| afternoon:0 | ap_plastic | 0.45 | 9 | morning:12 (0.852, ap_plastic, 0.52) | noon:2 (0.651, ap_plastic, 0.27) |  |
| afternoon:1 | ap_plastic | 0.38 | 6 | morning:10 (0.937, at_metal, 0.88) | noon:10 (0.992, at_plastic, 0.80) |  |
| afternoon:2 | ap_plastic | 0.51 | 11 | morning:3 (0.956, at_plastic, 0.81) | noon:0 (0.972, ap_metal, 0.32) |  |
| afternoon:3 | at_plastic | 0.92 | 14 | morning:10 (0.937, at_metal, 0.88) | noon:9 (0.962, at_plastic, 0.92) |  |
| afternoon:4 | at_plastic | 1.26 | 21 | morning:1 (0.996, at_plastic, 0.96) | noon:5 (0.994, at_plastic, 1.00) |  |
| afternoon:5 | at_plastic | 1.08 | 19 | morning:8 (0.910, at_plastic, 1.03) | noon:7 (0.962, at_metal, 1.06) |  |
| afternoon:6 | at_plastic | 0.76 | 17 | morning:18 (0.928, ap_metal, 0.43) | noon:10 (0.991, at_plastic, 0.80) |  |
| afternoon:7 | at_plastic | 0.80 | 17 | morning:3 (0.994, at_plastic, 0.81) | noon:11 (0.990, at_plastic, 0.81) |  |
| afternoon:8 | ap_metal | 0.46 | 13 | morning:10 (0.978, at_metal, 0.88) | noon:2 (0.966, ap_plastic, 0.27) |  |
| afternoon:9 | at_plastic | 0.99 | 23 | morning:3 (0.993, at_plastic, 0.81) | noon:5 (0.989, at_plastic, 1.00) |  |
| afternoon:10 | at_plastic | 0.91 | 19 | morning:3 (0.993, at_plastic, 0.81) | noon:11 (0.994, at_plastic, 0.81) |  |
| afternoon:11 | at_plastic | 1.16 | 29 | morning:0 (0.973, at_plastic, 1.15) | noon:6 (0.973, at_plastic, 0.83) |  |
| afternoon:12 | at_plastic | 1.01 | 29 | morning:11 (0.755, at_metal, 1.04) | noon:12 (0.917, at_plastic, 1.03) |  |
| afternoon:13 | at_plastic | 1.07 | 28 | morning:9 (0.996, at_plastic, 1.22) | noon:16 (0.996, at_plastic, 1.06) |  |
| afternoon:14 | ap_plastic | 1.02 | 25 | morning:2 (0.669, at_plastic, 1.06) | noon:13 (0.916, at_plastic, 1.07) |  |
| afternoon:15 | at_metal | 0.87 | 26 | morning:18 (0.961, ap_metal, 0.43) | noon:0 (0.975, ap_metal, 0.32) |  |
| afternoon:16 | ap_metal | 0.41 | 13 | morning:18 (0.955, ap_metal, 0.43) | noon:9 (0.974, at_plastic, 0.92) |  |
| afternoon:17 | ap_plastic | 0.43 | 12 | morning:10 (0.890, at_metal, 0.88) | noon:10 (0.946, at_plastic, 0.80) |  |
| afternoon:20 | ap_metal | 0.24 | 5 | morning:3 (0.979, at_plastic, 0.81) | noon:11 (0.979, at_plastic, 0.81) |  |

By-eye identities (P1): correlation of the named pair and the rank of the partner among the other session's templates (1 = best-correlated).

| body | pair | r | rank of partner (from first) | rank of first (from partner) |
|---|---|---|---|---|
| square | morning:9 - noon:14 | 0.969 | 4/18 | 3/15 |
| square | morning:9 - afternoon:4 | 0.988 | 2/19 | 3/15 |
| square | noon:14 - afternoon:4 | 0.990 | 1/19 | 3/18 |
| yellow disc | morning:4 - noon:11 | 0.626 | 8/18 | 10/15 |
| yellow disc | morning:4 - afternoon:7 | 0.612 | 11/19 | 10/15 |
| yellow disc | noon:11 - afternoon:7 | 0.990 | 2/19 | 1/18 |
| blue disc | morning:7 - noon:10 | 0.105 | 2/18 | 12/15 |
| blue disc | morning:7 - afternoon:6 | -0.009 | 5/19 | 12/15 |
| blue disc | noon:10 - afternoon:6 | 0.991 | 2/19 | 1/18 |
| metal dome | morning:10 - noon:17 | 0.886 | 5/18 | 4/15 |
| metal dome | morning:10 - afternoon:15 | 0.895 | 6/19 | 5/15 |
| metal dome | noon:17 - afternoon:15 | 0.974 | 1/19 | 2/18 |

### P2

| site | cls | rel | n views | best morning (r, cls, rel) | best noon | best afternoon |
|---|---|---|---|---|---|---|
| morning:0 | at_plastic | 1.15 | 35 |  | noon:13 (0.985, at_plastic, 1.07) | afternoon:5 (0.997, at_plastic, 1.08) |
| morning:1 | at_plastic | 0.96 | 45 |  | noon:11 (0.999, at_plastic, 0.81) | afternoon:4 (0.997, at_plastic, 1.26) |
| morning:2 | at_plastic | 1.06 | 43 |  | noon:11 (0.961, at_plastic, 0.81) | afternoon:9 (0.982, at_plastic, 0.99) |
| morning:3 | at_plastic | 0.81 | 49 |  | noon:11 (0.999, at_plastic, 0.81) | afternoon:7 (0.998, at_plastic, 0.80) |
| morning:4 | at_plastic | 0.76 | 44 |  | noon:1 (0.976, ap_plastic, 0.34) | afternoon:20 (0.966, ap_metal, 0.24) |
| morning:5 | at_plastic | 0.91 | 43 |  | noon:12 (0.345, at_plastic, 1.03) | afternoon:12 (0.380, at_plastic, 1.01) |
| morning:6 | at_plastic | 0.99 | 44 |  | noon:12 (0.105, at_plastic, 1.03) | afternoon:12 (0.127, at_plastic, 1.01) |
| morning:7 | at_plastic | 0.94 | 43 |  | noon:2 (0.410, ap_plastic, 0.27) | afternoon:0 (0.458, ap_plastic, 0.45) |
| morning:8 | at_plastic | 1.03 | 50 |  | noon:13 (0.918, at_plastic, 1.07) | afternoon:11 (0.929, at_plastic, 1.16) |
| morning:9 | at_plastic | 1.22 | 51 |  | noon:16 (0.997, at_plastic, 1.06) | afternoon:16 (0.998, ap_metal, 0.41) |
| morning:10 | at_metal | 0.88 | 47 |  | noon:9 (0.978, at_plastic, 0.92) | afternoon:8 (0.982, ap_metal, 0.46) |
| morning:11 | at_metal | 1.04 | 45 |  | noon:12 (0.688, at_plastic, 1.03) | afternoon:12 (0.779, at_plastic, 1.01) |
| morning:12 | ap_plastic | 0.52 | 14 |  | noon:2 (0.809, ap_plastic, 0.27) | afternoon:0 (0.787, ap_plastic, 0.45) |
| morning:18 | ap_metal | 0.43 | 6 |  | noon:9 (0.983, at_plastic, 0.92) | afternoon:15 (0.994, at_metal, 0.87) |
| morning:21 | ap_metal | 0.31 | 6 |  | noon:17 (0.843, at_metal, 0.90) | afternoon:3 (0.881, at_plastic, 0.92) |
| noon:0 | ap_metal | 0.32 | 19 | morning:9 (0.980, at_plastic, 1.22) |  | afternoon:13 (0.987, at_plastic, 1.07) |
| noon:1 | ap_plastic | 0.34 | 18 | morning:4 (0.976, at_plastic, 0.76) |  | afternoon:20 (0.972, ap_metal, 0.24) |
| noon:2 | ap_plastic | 0.27 | 16 | morning:10 (0.944, at_metal, 0.88) |  | afternoon:8 (0.969, ap_metal, 0.46) |
| noon:3 | ap_plastic | 0.46 | 25 | morning:1 (0.988, at_plastic, 0.96) |  | afternoon:4 (0.995, at_plastic, 1.26) |
| noon:4 | ap_plastic | 0.55 | 36 | morning:10 (0.973, at_metal, 0.88) |  | afternoon:8 (0.981, ap_metal, 0.46) |
| noon:5 | at_plastic | 1.00 | 35 | morning:1 (0.982, at_plastic, 0.96) |  | afternoon:4 (0.990, at_plastic, 1.26) |
| noon:6 | at_plastic | 0.83 | 41 | morning:1 (0.964, at_plastic, 0.96) |  | afternoon:4 (0.976, at_plastic, 1.26) |
| noon:7 | at_metal | 1.06 | 42 | morning:0 (0.960, at_plastic, 1.15) |  | afternoon:14 (0.978, ap_plastic, 1.02) |
| noon:8 | at_plastic | 1.09 | 43 | morning:0 (0.817, at_plastic, 1.15) |  | afternoon:11 (0.908, at_plastic, 1.16) |
| noon:9 | at_plastic | 0.92 | 37 | morning:18 (0.983, ap_metal, 0.43) |  | afternoon:3 (0.980, at_plastic, 0.92) |
| noon:10 | at_plastic | 0.80 | 39 | morning:10 (0.919, at_metal, 0.88) |  | afternoon:17 (0.997, ap_plastic, 0.43) |
| noon:11 | at_plastic | 0.81 | 38 | morning:3 (0.999, at_plastic, 0.81) |  | afternoon:4 (0.996, at_plastic, 1.26) |
| noon:12 | at_plastic | 1.03 | 37 | morning:0 (0.733, at_plastic, 1.15) |  | afternoon:12 (0.972, at_plastic, 1.01) |
| noon:13 | at_plastic | 1.07 | 37 | morning:0 (0.985, at_plastic, 1.15) |  | afternoon:5 (0.992, at_plastic, 1.08) |
| noon:14 | at_plastic | 1.21 | 35 | morning:1 (0.982, at_plastic, 0.96) |  | afternoon:4 (0.991, at_plastic, 1.26) |
| noon:15 | ap_metal | 0.43 | 18 | morning:3 (0.995, at_plastic, 0.81) |  | afternoon:13 (0.994, at_plastic, 1.07) |
| noon:16 | at_plastic | 1.06 | 30 | morning:9 (0.997, at_plastic, 1.22) |  | afternoon:13 (0.994, at_plastic, 1.07) |
| noon:17 | at_metal | 0.90 | 30 | morning:18 (0.970, ap_metal, 0.43) |  | afternoon:3 (0.991, at_plastic, 0.92) |
| afternoon:0 | ap_plastic | 0.45 | 9 | morning:12 (0.787, ap_plastic, 0.52) | noon:2 (0.724, ap_plastic, 0.27) |  |
| afternoon:1 | ap_plastic | 0.38 | 6 | morning:10 (0.938, at_metal, 0.88) | noon:10 (0.996, at_plastic, 0.80) |  |
| afternoon:2 | ap_plastic | 0.51 | 11 | morning:9 (0.986, at_plastic, 1.22) | noon:11 (0.980, at_plastic, 0.81) |  |
| afternoon:3 | at_plastic | 0.92 | 14 | morning:18 (0.939, ap_metal, 0.43) | noon:17 (0.991, at_metal, 0.90) |  |
| afternoon:4 | at_plastic | 1.26 | 21 | morning:1 (0.997, at_plastic, 0.96) | noon:11 (0.996, at_plastic, 0.81) |  |
| afternoon:5 | at_plastic | 1.08 | 19 | morning:0 (0.997, at_plastic, 1.15) | noon:13 (0.992, at_plastic, 1.07) |  |
| afternoon:6 | at_plastic | 0.76 | 17 | morning:4 (0.950, at_plastic, 0.76) | noon:10 (0.994, at_plastic, 0.80) |  |
| afternoon:7 | at_plastic | 0.80 | 17 | morning:3 (0.998, at_plastic, 0.81) | noon:11 (0.995, at_plastic, 0.81) |  |
| afternoon:8 | ap_metal | 0.46 | 13 | morning:10 (0.982, at_metal, 0.88) | noon:4 (0.981, ap_plastic, 0.55) |  |
| afternoon:9 | at_plastic | 0.99 | 23 | morning:1 (0.997, at_plastic, 0.96) | noon:11 (0.995, at_plastic, 0.81) |  |
| afternoon:10 | at_plastic | 0.91 | 19 | morning:3 (0.994, at_plastic, 0.81) | noon:11 (0.995, at_plastic, 0.81) |  |
| afternoon:11 | at_plastic | 1.16 | 29 | morning:0 (0.955, at_plastic, 1.15) | noon:13 (0.982, at_plastic, 1.07) |  |
| afternoon:12 | at_plastic | 1.01 | 29 | morning:11 (0.779, at_metal, 1.04) | noon:12 (0.972, at_plastic, 1.03) |  |
| afternoon:13 | at_plastic | 1.07 | 28 | morning:9 (0.997, at_plastic, 1.22) | noon:16 (0.994, at_plastic, 1.06) |  |
| afternoon:14 | ap_plastic | 1.02 | 25 | morning:0 (0.942, at_plastic, 1.15) | noon:7 (0.978, at_metal, 1.06) |  |
| afternoon:15 | at_metal | 0.87 | 26 | morning:18 (0.994, ap_metal, 0.43) | noon:16 (0.978, at_plastic, 1.06) |  |
| afternoon:16 | ap_metal | 0.41 | 13 | morning:9 (0.998, at_plastic, 1.22) | noon:16 (0.994, at_plastic, 1.06) |  |
| afternoon:17 | ap_plastic | 0.43 | 12 | morning:10 (0.911, at_metal, 0.88) | noon:10 (0.997, at_plastic, 0.80) |  |
| afternoon:20 | ap_metal | 0.24 | 5 | morning:3 (0.974, at_plastic, 0.81) | noon:1 (0.972, ap_plastic, 0.34) |  |

By-eye identities (P2): correlation of the named pair and the rank of the partner among the other session's templates (1 = best-correlated).

| body | pair | r | rank of partner (from first) | rank of first (from partner) |
|---|---|---|---|---|
| square | morning:9 - noon:14 | 0.948 | 8/18 | 3/15 |
| square | morning:9 - afternoon:4 | 0.977 | 7/19 | 3/15 |
| square | noon:14 - afternoon:4 | 0.991 | 1/19 | 4/18 |
| yellow disc | morning:4 - noon:11 | 0.896 | 3/18 | 6/15 |
| yellow disc | morning:4 - afternoon:7 | 0.916 | 5/19 | 6/15 |
| yellow disc | noon:11 - afternoon:7 | 0.995 | 4/19 | 1/18 |
| blue disc | morning:7 - noon:10 | 0.337 | 2/18 | 11/15 |
| blue disc | morning:7 - afternoon:6 | 0.232 | 5/19 | 12/15 |
| blue disc | noon:10 - afternoon:6 | 0.994 | 3/19 | 1/18 |
| metal dome | morning:10 - noon:17 | 0.947 | 3/18 | 3/15 |
| metal dome | morning:10 - afternoon:15 | 0.961 | 2/19 | 4/15 |
| metal dome | noon:17 - afternoon:15 | 0.969 | 3/19 | 4/18 |

### P3

| site | cls | rel | n views | best morning (r, cls, rel) | best noon | best afternoon |
|---|---|---|---|---|---|---|
| morning:0 | at_plastic | 1.15 | 35 |  | noon:6 (0.929, at_plastic, 0.83) | afternoon:11 (0.932, at_plastic, 1.16) |
| morning:1 | at_plastic | 0.96 | 45 |  | noon:5 (0.962, at_plastic, 1.00) | afternoon:4 (0.980, at_plastic, 1.26) |
| morning:2 | at_plastic | 1.06 | 43 |  | noon:0 (0.950, ap_metal, 0.32) | afternoon:10 (0.957, at_plastic, 0.91) |
| morning:3 | at_plastic | 0.81 | 49 |  | noon:16 (0.973, at_plastic, 1.06) | afternoon:13 (0.988, at_plastic, 1.07) |
| morning:4 | at_plastic | 0.76 | 44 |  | noon:11 (0.658, at_plastic, 0.81) | afternoon:7 (0.673, at_plastic, 0.80) |
| morning:5 | at_plastic | 0.91 | 43 |  | noon:12 (0.194, at_plastic, 1.03) | afternoon:12 (0.499, at_plastic, 1.01) |
| morning:6 | at_plastic | 0.99 | 44 |  | noon:12 (0.189, at_plastic, 1.03) | afternoon:12 (0.447, at_plastic, 1.01) |
| morning:7 | at_plastic | 0.94 | 43 |  | noon:10 (0.310, at_plastic, 0.80) | afternoon:0 (0.597, ap_plastic, 0.45) |
| morning:8 | at_plastic | 1.03 | 50 |  | noon:11 (0.788, at_plastic, 0.81) | afternoon:7 (0.756, at_plastic, 0.80) |
| morning:9 | at_plastic | 1.22 | 51 |  | noon:11 (0.960, at_plastic, 0.81) | afternoon:7 (0.961, at_plastic, 0.80) |
| morning:10 | at_metal | 0.88 | 47 |  | noon:9 (0.930, at_plastic, 0.92) | afternoon:8 (0.951, ap_metal, 0.46) |
| morning:11 | at_metal | 1.04 | 45 |  | noon:12 (0.344, at_plastic, 1.03) | afternoon:12 (0.601, at_plastic, 1.01) |
| morning:12 | ap_plastic | 0.52 | 14 |  | noon:10 (0.478, at_plastic, 0.80) | afternoon:0 (0.768, ap_plastic, 0.45) |
| morning:18 | ap_metal | 0.43 | 6 |  | noon:9 (0.944, at_plastic, 0.92) | afternoon:2 (0.942, ap_plastic, 0.51) |
| morning:21 | ap_metal | 0.31 | 6 |  | noon:17 (0.794, at_metal, 0.90) | afternoon:11 (0.772, at_plastic, 1.16) |
| noon:0 | ap_metal | 0.32 | 19 | morning:3 (0.960, at_plastic, 0.81) |  | afternoon:10 (0.985, at_plastic, 0.91) |
| noon:1 | ap_plastic | 0.34 | 18 | morning:2 (0.900, at_plastic, 1.06) |  | afternoon:2 (0.924, ap_plastic, 0.51) |
| noon:2 | ap_plastic | 0.27 | 16 | morning:10 (0.911, at_metal, 0.88) |  | afternoon:8 (0.964, ap_metal, 0.46) |
| noon:3 | ap_plastic | 0.46 | 25 | morning:3 (0.965, at_plastic, 0.81) |  | afternoon:9 (0.974, at_plastic, 0.99) |
| noon:4 | ap_plastic | 0.55 | 36 | morning:18 (0.885, ap_metal, 0.43) |  | afternoon:8 (0.946, ap_metal, 0.46) |
| noon:5 | at_plastic | 1.00 | 35 | morning:1 (0.962, at_plastic, 0.96) |  | afternoon:4 (0.992, at_plastic, 1.26) |
| noon:6 | at_plastic | 0.83 | 41 | morning:1 (0.959, at_plastic, 0.96) |  | afternoon:4 (0.985, at_plastic, 1.26) |
| noon:7 | at_metal | 1.06 | 42 | morning:2 (0.832, at_plastic, 1.06) |  | afternoon:5 (0.944, at_plastic, 1.08) |
| noon:8 | at_plastic | 1.09 | 43 | morning:0 (0.844, at_plastic, 1.15) |  | afternoon:11 (0.940, at_plastic, 1.16) |
| noon:9 | at_plastic | 0.92 | 37 | morning:18 (0.944, ap_metal, 0.43) |  | afternoon:16 (0.973, ap_metal, 0.41) |
| noon:10 | at_plastic | 0.80 | 39 | morning:10 (0.823, at_metal, 0.88) |  | afternoon:6 (0.990, at_plastic, 0.76) |
| noon:11 | at_plastic | 0.81 | 38 | morning:9 (0.960, at_plastic, 1.22) |  | afternoon:7 (0.990, at_plastic, 0.80) |
| noon:12 | at_plastic | 1.03 | 37 | morning:0 (0.420, at_plastic, 1.15) |  | afternoon:12 (0.917, at_plastic, 1.01) |
| noon:13 | at_plastic | 1.07 | 37 | morning:2 (0.648, at_plastic, 1.06) |  | afternoon:14 (0.889, ap_plastic, 1.02) |
| noon:14 | at_plastic | 1.21 | 35 | morning:3 (0.960, at_plastic, 0.81) |  | afternoon:4 (0.987, at_plastic, 1.26) |
| noon:15 | ap_metal | 0.43 | 18 | morning:3 (0.967, at_plastic, 0.81) |  | afternoon:10 (0.973, at_plastic, 0.91) |
| noon:16 | at_plastic | 1.06 | 30 | morning:3 (0.973, at_plastic, 0.81) |  | afternoon:13 (0.991, at_plastic, 1.07) |
| noon:17 | at_metal | 0.90 | 30 | morning:3 (0.883, at_plastic, 0.81) |  | afternoon:15 (0.965, at_metal, 0.87) |
| afternoon:0 | ap_plastic | 0.45 | 9 | morning:12 (0.768, ap_plastic, 0.52) | noon:2 (0.656, ap_plastic, 0.27) |  |
| afternoon:1 | ap_plastic | 0.38 | 6 | morning:10 (0.896, at_metal, 0.88) | noon:10 (0.962, at_plastic, 0.80) |  |
| afternoon:2 | ap_plastic | 0.51 | 11 | morning:3 (0.949, at_plastic, 0.81) | noon:0 (0.968, ap_metal, 0.32) |  |
| afternoon:3 | at_plastic | 0.92 | 14 | morning:10 (0.902, at_metal, 0.88) | noon:9 (0.960, at_plastic, 0.92) |  |
| afternoon:4 | at_plastic | 1.26 | 21 | morning:3 (0.984, at_plastic, 0.81) | noon:5 (0.992, at_plastic, 1.00) |  |
| afternoon:5 | at_plastic | 1.08 | 19 | morning:2 (0.857, at_plastic, 1.06) | noon:7 (0.944, at_metal, 1.06) |  |
| afternoon:6 | at_plastic | 0.76 | 17 | morning:10 (0.842, at_metal, 0.88) | noon:10 (0.990, at_plastic, 0.80) |  |
| afternoon:7 | at_plastic | 0.80 | 17 | morning:9 (0.961, at_plastic, 1.22) | noon:11 (0.990, at_plastic, 0.81) |  |
| afternoon:8 | ap_metal | 0.46 | 13 | morning:10 (0.951, at_metal, 0.88) | noon:2 (0.964, ap_plastic, 0.27) |  |
| afternoon:9 | at_plastic | 0.99 | 23 | morning:3 (0.987, at_plastic, 0.81) | noon:5 (0.987, at_plastic, 1.00) |  |
| afternoon:10 | at_plastic | 0.91 | 19 | morning:3 (0.987, at_plastic, 0.81) | noon:0 (0.985, ap_metal, 0.32) |  |
| afternoon:11 | at_plastic | 1.16 | 29 | morning:0 (0.932, at_plastic, 1.15) | noon:6 (0.972, at_plastic, 0.83) |  |
| afternoon:12 | at_plastic | 1.01 | 29 | morning:11 (0.601, at_metal, 1.04) | noon:12 (0.917, at_plastic, 1.03) |  |
| afternoon:13 | at_plastic | 1.07 | 28 | morning:3 (0.988, at_plastic, 0.81) | noon:16 (0.991, at_plastic, 1.06) |  |
| afternoon:14 | ap_plastic | 1.02 | 25 | morning:2 (0.656, at_plastic, 1.06) | noon:13 (0.889, at_plastic, 1.07) |  |
| afternoon:15 | at_metal | 0.87 | 26 | morning:3 (0.945, at_plastic, 0.81) | noon:0 (0.973, ap_metal, 0.32) |  |
| afternoon:16 | ap_metal | 0.41 | 13 | morning:18 (0.939, ap_metal, 0.43) | noon:9 (0.973, at_plastic, 0.92) |  |
| afternoon:17 | ap_plastic | 0.43 | 12 | morning:10 (0.845, at_metal, 0.88) | noon:10 (0.941, at_plastic, 0.80) |  |
| afternoon:20 | ap_metal | 0.24 | 5 | morning:3 (0.972, at_plastic, 0.81) | noon:0 (0.975, ap_metal, 0.32) |  |

By-eye identities (P3): correlation of the named pair and the rank of the partner among the other session's templates (1 = best-correlated).

| body | pair | r | rank of partner (from first) | rank of first (from partner) |
|---|---|---|---|---|
| square | morning:9 - noon:14 | 0.902 | 5/18 | 3/15 |
| square | morning:9 - afternoon:4 | 0.942 | 3/19 | 3/15 |
| square | noon:14 - afternoon:4 | 0.987 | 1/19 | 2/18 |
| yellow disc | morning:4 - noon:11 | 0.658 | 1/18 | 10/15 |
| yellow disc | morning:4 - afternoon:7 | 0.673 | 1/19 | 9/15 |
| yellow disc | noon:11 - afternoon:7 | 0.990 | 1/19 | 1/18 |
| blue disc | morning:7 - noon:10 | 0.310 | 1/18 | 10/15 |
| blue disc | morning:7 - afternoon:6 | 0.228 | 3/19 | 11/15 |
| blue disc | noon:10 - afternoon:6 | 0.990 | 1/19 | 1/18 |
| metal dome | morning:10 - noon:17 | 0.837 | 4/18 | 3/15 |
| metal dome | morning:10 - afternoon:15 | 0.870 | 5/19 | 6/15 |
| metal dome | noon:17 - afternoon:15 | 0.965 | 1/19 | 2/18 |

## 2. Recognition, leave one session out

Labels: boxed = inside a box (+2 px); unboxed mine = not boxed, within 0.5*k of a projected site or probable site of the frame's session (registered frames only); non-mine = the rest. Object counts: morning: boxed 880, unboxed mine 508, non-mine 52864, noon: boxed 905, unboxed mine 453, non-mine 57818, afternoon: boxed 521, unboxed mine 218, non-mine 42667.

Choice of the "best of the three" for the scale-free variant: pooled AUC (all boxes, unrestricted) at the frame scale: P1 0.747, P2 0.721, P3 0.710 -> **P1**.


### Variant P1 (frame scale k)


#### 4a. AUC, P1: boxed (best in-box object per box) vs non-mine objects

Each cell: AUC of S_prof / AUC of the lab score (n boxes). "restricted" = only objects with lab score in [-6, +3] (the box's best in-box object is chosen among them; non-mines likewise).

| held out | restr. | all | AT | AP | s<8 | 8-12 | 12-20 | >=20 | boxes without in-box object |
|---|---|---|---|---|---|---|---|---|---|
| morning | no | 0.683 / 0.998 (626) | 0.692 / 0.999 (579) | 0.566 / 0.992 (47) | - / - (0) | 0.659 / 0.999 (9) | 0.673 / 0.997 (277) | 0.691 / 0.999 (340) | 0 |
| morning | yes | 0.617 / 0.942 (136) | 0.625 / 0.939 (110) | 0.586 / 0.954 (26) | - / - (0) | 0.366 / 0.988 (3) | 0.615 / 0.971 (92) | 0.640 / 0.873 (41) | 490 |
| noon | no | 0.802 / 0.999 (704) | 0.833 / 1.000 (483) | 0.734 / 0.997 (221) | 0.560 / 0.997 (30) | 0.723 / 0.995 (84) | 0.839 / 0.999 (260) | 0.816 / 1.000 (330) | 2 |
| noon | yes | 0.665 / 0.839 (109) | 0.510 / 0.489 (21) | 0.702 / 0.923 (88) | 0.566 / 0.992 (26) | 0.753 / 0.923 (40) | 0.833 / 0.890 (22) | 0.442 / 0.437 (21) | 597 |
| afternoon | no | 0.752 / 0.987 (429) | 0.795 / 0.983 (301) | 0.650 / 0.995 (128) | 0.646 / 0.911 (14) | 0.675 / 0.951 (87) | 0.780 / 0.998 (172) | 0.773 / 1.000 (156) | 2 |
| afternoon | yes | 0.606 / 0.902 (84) | 0.508 / 0.805 (30) | 0.661 / 0.957 (54) | 0.692 / 0.850 (12) | 0.489 / 0.942 (36) | 0.717 / 0.878 (28) | 0.616 / 0.888 (8) | 347 |
| pooled | no | 0.747 / 0.996 (1759) | 0.770 / 0.996 (1363) | 0.666 / 0.996 (396) | 0.556 / 0.970 (44) | 0.679 / 0.974 (180) | 0.760 / 0.998 (709) | 0.761 / 1.000 (826) | 4 |
| pooled | yes | 0.636 / 0.897 (329) | 0.612 / 0.856 (161) | 0.659 / 0.937 (168) | 0.578 / 0.946 (38) | 0.601 / 0.934 (79) | 0.691 / 0.940 (142) | 0.597 / 0.742 (70) | 1434 |

#### 4b. Rank of the box among the frame's non-mine objects, P1

rank = number of non-mine objects of the frame with a strictly higher score than the box's best in-box object. Missed = boxes the lab run misses (151). Cells: S_prof / lab score. Boxes with no in-box object count as not ranked (never < n).

| held out | class | n missed | rank<1 | rank<3 | rank<5 | n found | found: share rank<3 |
|---|---|---|---|---|---|---|---|
| morning | AT | 42 | 1 / 12 | 2 / 20 | 2 / 24 | 537 | 0.084 / 1.000 |
| morning | AP | 19 | 0 / 4 | 0 / 10 | 0 / 13 | 28 | 0.036 / 1.000 |
| morning | all | 61 | 1 / 16 | 2 / 30 | 2 / 37 | 565 | 0.081 / 1.000 |
| noon | AT | 2 | 0 / 0 | 0 / 0 | 0 / 1 | 481 | 0.216 / 1.000 |
| noon | AP | 50 | 1 / 20 | 1 / 31 | 3 / 39 | 173 | 0.029 / 1.000 |
| noon | all | 52 | 1 / 20 | 1 / 31 | 3 / 40 | 654 | 0.167 / 1.000 |
| afternoon | AT | 17 | 7 / 3 | 7 / 7 | 8 / 8 | 285 | 0.175 / 1.000 |
| afternoon | AP | 21 | 0 / 7 | 0 / 10 | 0 / 12 | 108 | 0.028 / 1.000 |
| afternoon | all | 38 | 7 / 10 | 7 / 17 | 8 / 20 | 393 | 0.135 / 1.000 |
| pooled | AT | 61 | 8 / 15 | 9 / 27 | 10 / 33 | 1303 | 0.153 / 1.000 |
| pooled | AP | 90 | 1 / 31 | 1 / 51 | 3 / 64 | 309 | 0.029 / 1.000 |
| pooled | all | 151 | 9 / 46 | 10 / 78 | 13 / 97 | 1612 | 0.129 / 1.000 |

#### 4c. What-if combination Z = lab + clip(w*10*(S_prof - q), -10, 10), P1

q = the frame's 99th percentile of S_prof over all its objects. Objects closer than 3 px merged (keep larger Z), answers = Z >= 0, matching as in the error rule. "no box" answers split into: on an unboxed mine / non-mine / inside a box already taken by a higher answer ("dup"). w = 0 is the lab score with the merging only.

| w | held out | AP missed | AT missed | answers on no box | (unboxed mine / non-mine / dup) |
|---|---|---|---|---|---|
| lab run | pooled | 90 | 61 | 142 | |
| 0.0 | morning | 19 | 42 | 64 | 43 / 21 / 0 |
| 0.0 | noon | 50 | 2 | 29 | 8 / 21 / 0 |
| 0.0 | afternoon | 21 | 17 | 49 | 21 / 28 / 0 |
| 0.0 | pooled | 90 | 61 | 142 | 72 / 70 / 0 |
| 0.25 | morning | 20 | 44 | 60 | 43 / 17 / 0 |
| 0.25 | noon | 50 | 2 | 27 | 7 / 20 / 0 |
| 0.25 | afternoon | 21 | 17 | 47 | 20 / 27 / 0 |
| 0.25 | pooled | 91 | 63 | 134 | 70 / 64 / 0 |
| 0.5 | morning | 20 | 45 | 58 | 43 / 15 / 0 |
| 0.5 | noon | 50 | 2 | 25 | 7 / 18 / 0 |
| 0.5 | afternoon | 21 | 17 | 46 | 20 / 26 / 0 |
| 0.5 | pooled | 91 | 64 | 129 | 70 / 59 / 0 |
| 1.0 | morning | 21 | 51 | 50 | 41 / 9 / 0 |
| 1.0 | noon | 50 | 2 | 18 | 6 / 12 / 0 |
| 1.0 | afternoon | 23 | 17 | 43 | 20 / 23 / 0 |
| 1.0 | pooled | 94 | 70 | 111 | 67 / 44 / 0 |

At the pooled threshold on Z where the answers on no box equal 142 (all answers with Z >= threshold):

| w | threshold Z | AP missed | AT missed | no box (unb/nonm/dup) | morning AP/AT missed | noon AP/AT | afternoon AP/AT |
|---|---|---|---|---|---|---|---|
| 0.0 | -0.003 | 89 | 61 | 142 (72/70/0) | 19/42 | 49/2 | 21/17 |
| 0.25 | -0.077 | 86 | 62 | 142 (73/69/0) | 18/43 | 48/2 | 20/17 |
| 0.5 | -0.128 | 86 | 62 | 142 (73/69/0) | 18/43 | 48/2 | 20/17 |
| 1.0 | -0.254 | 83 | 63 | 142 (74/68/0) | 18/44 | 45/2 | 20/17 |

#### 4d. Named sites, P1


**morning:10** (at_metal, rel 0.88): 50 boxes, 28 missed by the lab. Missed boxes with S_prof rank < 1 / < 3 / < 5: 0 / 1 / 1; same for the lab score: 4 / 10 / 14. Median S_prof rank, missed: 113.5; found: 204.5.
Matched entry (best in-box object) counts: noon:9: 28, afternoon:3: 4, afternoon:6: 4, noon:10: 3, afternoon:1: 2, noon:3: 2, afternoon:15: 2, afternoon:2: 1, noon:0: 1, afternoon:10: 1, afternoon:8: 1, afternoon:7: 1.

| frame | box size | k | lab found | S_prof | rank S_prof | rank lab score | matched entry | n non-mine |
|---|---|---|---|---|---|---|---|---|
| f0001 | 36.0 | 48.6 | yes | 0.973 | 141 | 0 | afternoon:3 | 538 |
| f0002 | 35.5 | 46.2 | yes | 0.972 | 185 | 0 | afternoon:3 | 600 |
| f0006 | 35.0 | 54.4 | yes | 0.983 | 63 | 0 | noon:9 | 594 |
| f0016 | 20.5 | 26.1 | yes | 0.984 | 152 | 0 | afternoon:6 | 695 |
| f0017 | 22.5 | 25.4 | yes | 0.991 | 53 | 0 | afternoon:2 | 647 |
| f0018 | 22.5 | 26.4 | no | 0.980 | 191 | 0 | afternoon:6 | 611 |
| f0019 | 23.5 | 27.1 | yes | 0.979 | 224 | 0 | afternoon:6 | 653 |
| f0020 | 25.0 | 26.9 | yes | 0.996 | 8 | 0 | noon:9 | 609 |
| f0021 | 24.5 | 27.3 | yes | 0.995 | 8 | 0 | noon:9 | 601 |
| f0023 | 25.0 | 27.4 | yes | 0.993 | 30 | 0 | noon:9 | 665 |
| f0026 | 24.0 | 26.4 | yes | 0.962 | 416 | 0 | noon:0 | 699 |
| f0030 | 26.5 | 28.1 | no | 0.996 | 9 | 2 | noon:9 | 624 |
| f0031 | 26.5 | 28.5 | no | 0.994 | 16 | 6 | afternoon:1 | 646 |
| f0032 | 25.0 | 27.2 | yes | 0.960 | 376 | 0 | afternoon:3 | 605 |
| f0034 | 17.5 | 19.1 | no | 0.960 | 550 | 13 | noon:10 | 719 |
| f0035 | 18.0 | 19.1 | no | 0.990 | 111 | 25 | noon:3 | 769 |
| f0036 | 17.5 | 19.8 | no | 0.966 | 552 | 37 | noon:9 | 749 |
| f0037 | 21.0 | 19.7 | no | 0.956 | 608 | 13 | afternoon:10 | 764 |
| f0038 | 16.0 | 18.9 | no | 0.971 | 473 | 5 | noon:9 | 767 |
| f0040 | 18.5 | 19.2 | no | 0.967 | 558 | 47 | noon:10 | 755 |
| f0041 | 16.0 | 18.2 | no | 0.994 | 35 | 15 | afternoon:8 | 782 |
| f0042 | 18.5 | 17.7 | no | 0.984 | 279 | 26 | noon:9 | 791 |
| f0044 | 15.5 | 15.3 | no | 0.994 | 61 | 0 | afternoon:6 | 792 |
| f0045 | 18.5 | 15.6 | no | 0.991 | 116 | 4 | noon:9 | 791 |
| f0046 | 16.5 | 16.0 | no | 0.998 | 2 | 2 | noon:9 | 791 |
| f0047 | 17.5 | 15.9 | no | 0.993 | 81 | 1 | noon:9 | 832 |
| f0048 | 16.0 | 16.0 | no | 0.994 | 54 | 3 | noon:9 | 800 |
| f0049 | 12.5 | 15.9 | no | 0.994 | 45 | 0 | noon:9 | 806 |
| f0050 | 12.5 | 13.0 | yes | 0.982 | 353 | 0 | noon:9 | 884 |
| f0051 | 14.0 | 12.4 | yes | 0.966 | 578 | 0 | noon:9 | 864 |
| f0052 | 12.5 | 12.4 | yes | 0.975 | 468 | 0 | afternoon:7 | 898 |
| f0053 | 12.0 | 12.5 | yes | 0.965 | 597 | 0 | afternoon:15 | 942 |
| f0054 | 10.5 | 12.4 | no | 0.962 | 577 | 0 | noon:9 | 878 |
| f0055 | 14.0 | 12.5 | yes | 0.966 | 574 | 0 | afternoon:15 | 887 |
| f0056 | 25.0 | 27.3 | yes | 0.991 | 38 | 0 | noon:9 | 600 |
| f0057 | 23.0 | 28.0 | yes | 0.992 | 30 | 0 | noon:9 | 613 |
| f0058 | 25.5 | 28.8 | yes | 0.955 | 484 | 0 | noon:10 | 724 |
| f0059 | 26.5 | 28.5 | no | 0.995 | 5 | 1 | noon:9 | 613 |
| f0061 | 18.5 | 19.0 | no | 0.982 | 312 | 21 | noon:3 | 755 |
| f0062 | 18.5 | 19.9 | no | 0.881 | 737 | 32 | afternoon:3 | 786 |
| f0063 | 17.0 | 20.2 | no | 0.986 | 210 | 5 | noon:9 | 789 |
| f0064 | 22.5 | 19.4 | no | 0.983 | 317 | 10 | noon:9 | 804 |
| f0065 | 21.5 | 19.6 | yes | 0.984 | 263 | 0 | noon:9 | 768 |
| f0066 | 14.5 | 15.4 | no | 0.994 | 58 | 3 | noon:9 | 804 |
| f0067 | 16.5 | 15.7 | no | 0.991 | 127 | 1 | noon:9 | 775 |
| f0068 | 15.5 | 15.5 | no | 0.993 | 59 | 4 | noon:9 | 798 |
| f0069 | 14.5 | 15.9 | no | 0.995 | 42 | 10 | noon:9 | 780 |
| f0070 | 18.0 | 15.4 | no | 0.995 | 38 | 1 | noon:9 | 845 |
| f0071 | 44.0 | 54.1 | yes | 0.982 | 71 | 0 | noon:9 | 559 |
| f0072 | 41.0 | 53.6 | yes | 0.956 | 288 | 0 | afternoon:1 | 640 |

**noon:15** (ap_metal, rel 0.43): 27 boxes, 14 missed by the lab. Missed boxes with S_prof rank < 1 / < 3 / < 5: 1 / 1 / 3; same for the lab score: 8 / 12 / 14. Median S_prof rank, missed: 33.5; found: 24.0.
Matched entry (best in-box object) counts: afternoon:2: 22, morning:6: 2, afternoon:20: 1, afternoon:8: 1, morning:18: 1.

| frame | box size | k | lab found | S_prof | rank S_prof | rank lab score | matched entry | n non-mine |
|---|---|---|---|---|---|---|---|---|
| f0077 | 18.0 | 42.0 | no | 0.997 | 0 | 0 | afternoon:2 | 583 |
| f0089 | 22.5 | 44.0 | no | 0.959 | 255 | 2 | afternoon:20 | 640 |
| f0091 | 19.0 | 52.6 | no | 0.992 | 8 | 1 | afternoon:2 | 613 |
| f0092 | 21.0 | 53.7 | yes | 0.989 | 20 | 0 | afternoon:2 | 579 |
| f0106 | 11.5 | 28.0 | no | 0.996 | 4 | 0 | afternoon:2 | 632 |
| f0107 | 11.5 | 26.3 | no | 0.989 | 38 | 2 | afternoon:2 | 624 |
| f0108 | 12.0 | 26.5 | no | 0.986 | 47 | 0 | afternoon:2 | 598 |
| f0109 | 13.5 | 25.9 | yes | 0.983 | 102 | 0 | afternoon:8 | 654 |
| f0111 | 11.5 | 23.9 | yes | 0.982 | 124 | 0 | afternoon:2 | 601 |
| f0112 | 12.5 | 24.6 | no | 0.984 | 106 | 0 | morning:18 | 612 |
| f0118 | 8.0 | 18.3 | yes | 0.991 | 54 | 0 | afternoon:2 | 760 |
| f0119 | 7.5 | 17.7 | no | 0.989 | 61 | 0 | afternoon:2 | 817 |
| f0120 | 8.5 | 17.3 | no | 0.992 | 22 | 0 | afternoon:2 | 806 |
| f0121 | 9.0 | 17.4 | yes | 0.991 | 51 | 0 | afternoon:2 | 837 |
| f0122 | 10.0 | 17.5 | yes | 0.984 | 164 | 0 | afternoon:2 | 821 |
| f0123 | 10.5 | 17.2 | yes | 0.995 | 6 | 0 | afternoon:2 | 831 |
| f0124 | 9.5 | 18.2 | yes | 0.996 | 9 | 0 | afternoon:2 | 830 |
| f0134 | 7.5 | 14.5 | no | 0.962 | 509 | 0 | morning:6 | 812 |
| f0140 | 12.0 | 26.1 | no | 0.989 | 29 | 1 | afternoon:2 | 592 |
| f0141 | 15.0 | 27.7 | yes | 0.992 | 12 | 0 | afternoon:2 | 623 |
| f0142 | 11.5 | 28.9 | yes | 0.991 | 12 | 1 | afternoon:2 | 602 |
| f0145 | 8.0 | 17.6 | yes | 0.994 | 16 | 0 | afternoon:2 | 788 |
| f0146 | 8.5 | 18.6 | no | 0.996 | 7 | 3 | afternoon:2 | 771 |
| f0148 | 10.5 | 18.0 | yes | 0.990 | 55 | 0 | afternoon:2 | 800 |
| f0151 | 11.5 | 14.8 | no | 0.991 | 50 | 4 | morning:6 | 781 |
| f0154 | 17.0 | 37.3 | no | 0.995 | 4 | 0 | afternoon:2 | 624 |
| f0155 | 15.5 | 42.7 | yes | 0.988 | 24 | 0 | afternoon:2 | 607 |

**noon:1** (ap_plastic, rel 0.34): 39 boxes, 15 missed by the lab. Missed boxes with S_prof rank < 1 / < 3 / < 5: 0 / 0 / 0; same for the lab score: 3 / 7 / 10. Median S_prof rank, missed: 558.0; found: 54.5.
Matched entry (best in-box object) counts: afternoon:8: 24, morning:18: 5, morning:4: 4, afternoon:2: 2, afternoon:6: 2, morning:3: 1, morning:10: 1.

| frame | box size | k | lab found | S_prof | rank S_prof | rank lab score | matched entry | n non-mine |
|---|---|---|---|---|---|---|---|---|
| f0078 | 15.0 | 45.6 | yes | 0.983 | 58 | 0 | afternoon:8 | 641 |
| f0080 | 19.5 | 45.0 | yes | 0.984 | 51 | 0 | afternoon:8 | 625 |
| f0081 | 17.5 | 48.3 | yes | 0.983 | 46 | 0 | afternoon:8 | 571 |
| f0086 | 15.5 | 42.5 | yes | 0.971 | 174 | 0 | afternoon:8 | 672 |
| f0087 | 16.5 | 47.5 | yes | 0.987 | 18 | 0 | afternoon:8 | 610 |
| f0088 | 18.5 | 50.3 | yes | 0.969 | 132 | 0 | afternoon:8 | 583 |
| f0094 | 16.0 | 46.7 | yes | 0.992 | 5 | 0 | afternoon:8 | 627 |
| f0095 | 16.5 | 47.4 | yes | 0.980 | 66 | 0 | morning:18 | 726 |
| f0100 | 12.5 | 31.4 | yes | 0.979 | 103 | 0 | afternoon:8 | 676 |
| f0101 | 10.5 | 24.8 | yes | 0.994 | 11 | 0 | afternoon:8 | 681 |
| f0102 | 10.0 | 24.7 | yes | 0.988 | 49 | 0 | afternoon:8 | 676 |
| f0103 | 9.0 | 24.6 | yes | 0.972 | 271 | 0 | morning:18 | 652 |
| f0104 | 9.5 | 25.4 | yes | 0.994 | 11 | 0 | afternoon:8 | 682 |
| f0105 | 9.5 | 27.1 | yes | 0.967 | 248 | 0 | afternoon:8 | 640 |
| f0113 | 11.5 | 29.0 | yes | 0.995 | 4 | 0 | afternoon:8 | 722 |
| f0114 | 10.0 | 28.8 | yes | 0.991 | 24 | 0 | afternoon:8 | 657 |
| f0115 | 11.0 | 30.1 | yes | 0.975 | 129 | 0 | afternoon:8 | 733 |
| f0116 | 9.5 | 29.2 | yes | 0.978 | 122 | 0 | afternoon:8 | 712 |
| f0117 | 9.0 | 20.0 | no | 0.971 | 340 | 2 | morning:18 | 699 |
| f0118 | 6.5 | 18.3 | no | 0.953 | 630 | 0 | afternoon:8 | 760 |
| f0125 | 5.0 | 18.5 | no | 0.965 | 498 | 4 | afternoon:2 | 704 |
| f0126 | 7.5 | 18.3 | no | 0.961 | 568 | 2 | afternoon:8 | 766 |
| f0132 | 6.0 | 13.8 | no | 0.918 | 703 | 4 | morning:3 | 787 |
| f0133 | 5.5 | 14.7 | no | 0.958 | 444 | 8 | morning:4 | 719 |
| f0135 | 5.0 | 14.6 | no | 0.945 | 636 | 0 | morning:4 | 835 |
| f0136 | 6.0 | 14.9 | no | 0.937 | 582 | 0 | morning:4 | 788 |
| f0138 | 6.0 | 13.8 | no | 0.946 | 647 | 2 | morning:4 | 808 |
| f0139 | 11.5 | 26.1 | yes | 0.982 | 92 | 0 | afternoon:8 | 691 |
| f0142 | 14.0 | 28.9 | yes | 0.975 | 141 | 0 | afternoon:8 | 602 |
| f0143 | 8.0 | 29.7 | yes | 0.975 | 143 | 0 | afternoon:8 | 653 |
| f0144 | 8.5 | 18.2 | no | 0.962 | 472 | 2 | afternoon:2 | 668 |
| f0145 | 8.5 | 17.6 | no | 0.962 | 553 | 4 | afternoon:8 | 788 |
| f0146 | 8.0 | 18.6 | no | 0.964 | 543 | 5 | morning:18 | 771 |
| f0149 | 6.5 | 14.7 | no | 0.942 | 558 | 5 | afternoon:6 | 702 |
| f0150 | 5.5 | 14.1 | no | 0.935 | 650 | 10 | afternoon:6 | 745 |
| f0151 | 10.0 | 14.8 | no | 0.973 | 336 | 19 | morning:10 | 781 |
| f0156 | 16.5 | 44.7 | yes | 0.992 | 11 | 0 | afternoon:8 | 733 |
| f0157 | 18.5 | 46.4 | yes | 0.987 | 28 | 0 | afternoon:8 | 631 |
| f0158 | 17.5 | 48.8 | yes | 0.982 | 48 | 0 | morning:18 | 611 |

### Variant P2 (frame scale k)


#### 4a. AUC, P2: boxed (best in-box object per box) vs non-mine objects

Each cell: AUC of S_prof / AUC of the lab score (n boxes). "restricted" = only objects with lab score in [-6, +3] (the box's best in-box object is chosen among them; non-mines likewise).

| held out | restr. | all | AT | AP | s<8 | 8-12 | 12-20 | >=20 | boxes without in-box object |
|---|---|---|---|---|---|---|---|---|---|
| morning | no | 0.683 / 0.998 (626) | 0.691 / 0.999 (579) | 0.584 / 0.992 (47) | - / - (0) | 0.721 / 0.999 (9) | 0.675 / 0.997 (277) | 0.689 / 0.999 (340) | 0 |
| morning | yes | 0.634 / 0.942 (136) | 0.644 / 0.939 (110) | 0.592 / 0.954 (26) | - / - (0) | 0.352 / 0.988 (3) | 0.647 / 0.971 (92) | 0.625 / 0.873 (41) | 490 |
| noon | no | 0.764 / 0.999 (704) | 0.812 / 1.000 (483) | 0.659 / 0.997 (221) | 0.553 / 0.997 (30) | 0.565 / 0.995 (84) | 0.788 / 0.999 (260) | 0.814 / 1.000 (330) | 2 |
| noon | yes | 0.592 / 0.839 (109) | 0.510 / 0.489 (21) | 0.611 / 0.923 (88) | 0.569 / 0.992 (26) | 0.584 / 0.923 (40) | 0.761 / 0.890 (22) | 0.457 / 0.437 (21) | 597 |
| afternoon | no | 0.703 / 0.987 (429) | 0.758 / 0.983 (301) | 0.576 / 0.995 (128) | 0.518 / 0.911 (14) | 0.583 / 0.951 (87) | 0.709 / 0.998 (172) | 0.781 / 1.000 (156) | 2 |
| afternoon | yes | 0.550 / 0.902 (84) | 0.495 / 0.805 (30) | 0.580 / 0.957 (54) | 0.579 / 0.850 (12) | 0.447 / 0.942 (36) | 0.633 / 0.878 (28) | 0.676 / 0.888 (8) | 347 |
| pooled | no | 0.721 / 0.996 (1759) | 0.755 / 0.996 (1363) | 0.604 / 0.996 (396) | 0.518 / 0.970 (44) | 0.559 / 0.974 (180) | 0.727 / 0.998 (709) | 0.762 / 1.000 (826) | 4 |
| pooled | yes | 0.604 / 0.897 (329) | 0.621 / 0.856 (161) | 0.588 / 0.937 (168) | 0.552 / 0.946 (38) | 0.495 / 0.934 (79) | 0.683 / 0.940 (142) | 0.597 / 0.742 (70) | 1434 |

#### 4b. Rank of the box among the frame's non-mine objects, P2

rank = number of non-mine objects of the frame with a strictly higher score than the box's best in-box object. Missed = boxes the lab run misses (151). Cells: S_prof / lab score. Boxes with no in-box object count as not ranked (never < n).

| held out | class | n missed | rank<1 | rank<3 | rank<5 | n found | found: share rank<3 |
|---|---|---|---|---|---|---|---|
| morning | AT | 42 | 0 / 12 | 0 / 20 | 0 / 24 | 537 | 0.028 / 1.000 |
| morning | AP | 19 | 0 / 4 | 0 / 10 | 1 / 13 | 28 | 0.000 / 1.000 |
| morning | all | 61 | 0 / 16 | 0 / 30 | 1 / 37 | 565 | 0.027 / 1.000 |
| noon | AT | 2 | 0 / 0 | 0 / 0 | 0 / 1 | 481 | 0.064 / 1.000 |
| noon | AP | 50 | 0 / 20 | 0 / 31 | 1 / 39 | 173 | 0.017 / 1.000 |
| noon | all | 52 | 0 / 20 | 0 / 31 | 1 / 40 | 654 | 0.052 / 1.000 |
| afternoon | AT | 17 | 7 / 3 | 9 / 7 | 9 / 8 | 285 | 0.053 / 1.000 |
| afternoon | AP | 21 | 0 / 7 | 0 / 10 | 0 / 12 | 108 | 0.000 / 1.000 |
| afternoon | all | 38 | 7 / 10 | 9 / 17 | 9 / 20 | 393 | 0.038 / 1.000 |
| pooled | AT | 61 | 7 / 15 | 9 / 27 | 9 / 33 | 1303 | 0.047 / 1.000 |
| pooled | AP | 90 | 0 / 31 | 0 / 51 | 2 / 64 | 309 | 0.010 / 1.000 |
| pooled | all | 151 | 7 / 46 | 9 / 78 | 11 / 97 | 1612 | 0.040 / 1.000 |

#### 4c. What-if combination Z = lab + clip(w*10*(S_prof - q), -10, 10), P2

q = the frame's 99th percentile of S_prof over all its objects. Objects closer than 3 px merged (keep larger Z), answers = Z >= 0, matching as in the error rule. "no box" answers split into: on an unboxed mine / non-mine / inside a box already taken by a higher answer ("dup"). w = 0 is the lab score with the merging only.

| w | held out | AP missed | AT missed | answers on no box | (unboxed mine / non-mine / dup) |
|---|---|---|---|---|---|
| lab run | pooled | 90 | 61 | 142 | |
| 0.0 | morning | 19 | 42 | 64 | 43 / 21 / 0 |
| 0.0 | noon | 50 | 2 | 29 | 8 / 21 / 0 |
| 0.0 | afternoon | 21 | 17 | 49 | 21 / 28 / 0 |
| 0.0 | pooled | 90 | 61 | 142 | 72 / 70 / 0 |
| 0.25 | morning | 19 | 43 | 62 | 43 / 19 / 0 |
| 0.25 | noon | 50 | 2 | 29 | 8 / 21 / 0 |
| 0.25 | afternoon | 21 | 17 | 47 | 20 / 27 / 0 |
| 0.25 | pooled | 90 | 62 | 138 | 71 / 67 / 0 |
| 0.5 | morning | 20 | 43 | 61 | 43 / 18 / 0 |
| 0.5 | noon | 50 | 2 | 29 | 8 / 21 / 0 |
| 0.5 | afternoon | 21 | 17 | 47 | 20 / 27 / 0 |
| 0.5 | pooled | 91 | 62 | 137 | 71 / 66 / 0 |
| 1.0 | morning | 20 | 45 | 61 | 43 / 18 / 0 |
| 1.0 | noon | 50 | 2 | 29 | 8 / 21 / 0 |
| 1.0 | afternoon | 21 | 17 | 47 | 20 / 27 / 0 |
| 1.0 | pooled | 91 | 64 | 137 | 71 / 66 / 0 |

At the pooled threshold on Z where the answers on no box equal 142 (all answers with Z >= threshold):

| w | threshold Z | AP missed | AT missed | no box (unb/nonm/dup) | morning AP/AT missed | noon AP/AT | afternoon AP/AT |
|---|---|---|---|---|---|---|---|
| 0.0 | -0.003 | 89 | 61 | 142 (72/70/0) | 19/42 | 49/2 | 21/17 |
| 0.25 | -0.044 | 86 | 60 | 142 (72/70/0) | 18/41 | 48/2 | 20/17 |
| 0.5 | -0.064 | 86 | 60 | 142 (72/70/0) | 18/41 | 48/2 | 20/17 |
| 1.0 | -0.091 | 87 | 61 | 142 (72/70/0) | 18/42 | 49/2 | 20/17 |

#### 4d. Named sites, P2


**morning:10** (at_metal, rel 0.88): 50 boxes, 28 missed by the lab. Missed boxes with S_prof rank < 1 / < 3 / < 5: 0 / 0 / 0; same for the lab score: 4 / 10 / 14. Median S_prof rank, missed: 186.0; found: 112.0.
Matched entry (best in-box object) counts: afternoon:15: 14, noon:11: 6, noon:9: 6, afternoon:16: 5, afternoon:7: 4, afternoon:10: 3, noon:4: 3, afternoon:2: 2, afternoon:8: 2, noon:3: 2, afternoon:6: 1, noon:15: 1, noon:2: 1.

| frame | box size | k | lab found | S_prof | rank S_prof | rank lab score | matched entry | n non-mine |
|---|---|---|---|---|---|---|---|---|
| f0001 | 36.0 | 48.6 | yes | 1.000 | 12 | 0 | afternoon:15 | 538 |
| f0002 | 35.5 | 46.2 | yes | 0.999 | 69 | 0 | afternoon:15 | 600 |
| f0006 | 35.0 | 54.4 | yes | 0.999 | 42 | 0 | afternoon:15 | 594 |
| f0016 | 20.5 | 26.1 | yes | 0.999 | 38 | 0 | afternoon:6 | 695 |
| f0017 | 22.5 | 25.4 | yes | 0.999 | 78 | 0 | afternoon:15 | 647 |
| f0018 | 22.5 | 26.4 | no | 0.999 | 92 | 0 | afternoon:16 | 611 |
| f0019 | 23.5 | 27.1 | yes | 0.999 | 115 | 0 | afternoon:15 | 653 |
| f0020 | 25.0 | 26.9 | yes | 0.998 | 158 | 0 | afternoon:16 | 609 |
| f0021 | 24.5 | 27.3 | yes | 0.999 | 73 | 0 | afternoon:2 | 601 |
| f0023 | 25.0 | 27.4 | yes | 0.998 | 196 | 0 | afternoon:15 | 665 |
| f0026 | 24.0 | 26.4 | yes | 0.999 | 109 | 0 | noon:11 | 699 |
| f0030 | 26.5 | 28.1 | no | 0.996 | 273 | 2 | afternoon:16 | 624 |
| f0031 | 26.5 | 28.5 | no | 0.999 | 48 | 6 | afternoon:8 | 646 |
| f0032 | 25.0 | 27.2 | yes | 0.997 | 265 | 0 | afternoon:15 | 605 |
| f0034 | 17.5 | 19.1 | no | 0.998 | 157 | 13 | afternoon:15 | 719 |
| f0035 | 18.0 | 19.1 | no | 0.999 | 83 | 25 | noon:3 | 769 |
| f0036 | 17.5 | 19.8 | no | 1.000 | 26 | 37 | afternoon:15 | 749 |
| f0037 | 21.0 | 19.7 | no | 0.986 | 669 | 13 | afternoon:10 | 764 |
| f0038 | 16.0 | 18.9 | no | 0.997 | 321 | 5 | afternoon:2 | 767 |
| f0040 | 18.5 | 19.2 | no | 0.999 | 179 | 47 | afternoon:15 | 755 |
| f0041 | 16.0 | 18.2 | no | 0.999 | 61 | 15 | afternoon:8 | 782 |
| f0042 | 18.5 | 17.7 | no | 0.996 | 425 | 26 | noon:9 | 791 |
| f0044 | 15.5 | 15.3 | no | 0.999 | 163 | 0 | noon:4 | 792 |
| f0045 | 18.5 | 15.6 | no | 0.998 | 269 | 4 | afternoon:7 | 791 |
| f0046 | 16.5 | 16.0 | no | 0.999 | 102 | 2 | noon:9 | 791 |
| f0047 | 17.5 | 15.9 | no | 0.998 | 342 | 1 | noon:9 | 832 |
| f0048 | 16.0 | 16.0 | no | 1.000 | 29 | 3 | afternoon:7 | 800 |
| f0049 | 12.5 | 15.9 | no | 0.997 | 386 | 0 | noon:9 | 806 |
| f0050 | 12.5 | 13.0 | yes | 0.993 | 618 | 0 | afternoon:15 | 884 |
| f0051 | 14.0 | 12.4 | yes | 0.996 | 476 | 0 | afternoon:10 | 864 |
| f0052 | 12.5 | 12.4 | yes | 0.999 | 134 | 0 | afternoon:15 | 898 |
| f0053 | 12.0 | 12.5 | yes | 0.998 | 337 | 0 | noon:11 | 942 |
| f0054 | 10.5 | 12.4 | no | 0.998 | 249 | 0 | noon:11 | 878 |
| f0055 | 14.0 | 12.5 | yes | 0.999 | 152 | 0 | noon:11 | 887 |
| f0056 | 25.0 | 27.3 | yes | 1.000 | 23 | 0 | afternoon:16 | 600 |
| f0057 | 23.0 | 28.0 | yes | 0.997 | 260 | 0 | afternoon:15 | 613 |
| f0058 | 25.5 | 28.8 | yes | 0.999 | 49 | 0 | afternoon:15 | 724 |
| f0059 | 26.5 | 28.5 | no | 0.998 | 170 | 1 | afternoon:16 | 613 |
| f0061 | 18.5 | 19.0 | no | 0.998 | 193 | 21 | noon:3 | 755 |
| f0062 | 18.5 | 19.9 | no | 0.997 | 383 | 32 | afternoon:7 | 786 |
| f0063 | 17.0 | 20.2 | no | 0.999 | 126 | 5 | noon:15 | 789 |
| f0064 | 22.5 | 19.4 | no | 0.999 | 112 | 10 | noon:4 | 804 |
| f0065 | 21.5 | 19.6 | yes | 0.998 | 287 | 0 | noon:11 | 768 |
| f0066 | 14.5 | 15.4 | no | 0.996 | 528 | 3 | noon:9 | 804 |
| f0067 | 16.5 | 15.7 | no | 0.999 | 204 | 1 | noon:11 | 775 |
| f0068 | 15.5 | 15.5 | no | 1.000 | 36 | 4 | noon:4 | 798 |
| f0069 | 14.5 | 15.9 | no | 0.996 | 474 | 10 | noon:9 | 780 |
| f0070 | 18.0 | 15.4 | no | 0.997 | 449 | 1 | afternoon:10 | 845 |
| f0071 | 44.0 | 54.1 | yes | 0.998 | 72 | 0 | noon:2 | 559 |
| f0072 | 41.0 | 53.6 | yes | 0.998 | 76 | 0 | afternoon:7 | 640 |

**noon:15** (ap_metal, rel 0.43): 27 boxes, 14 missed by the lab. Missed boxes with S_prof rank < 1 / < 3 / < 5: 0 / 0 / 0; same for the lab score: 8 / 12 / 14. Median S_prof rank, missed: 138.0; found: 137.0.
Matched entry (best in-box object) counts: afternoon:2: 12, afternoon:16: 6, morning:18: 3, afternoon:17: 2, afternoon:7: 1, morning:11: 1, afternoon:15: 1, morning:6: 1.

| frame | box size | k | lab found | S_prof | rank S_prof | rank lab score | matched entry | n non-mine |
|---|---|---|---|---|---|---|---|---|
| f0077 | 18.0 | 42.0 | no | 0.999 | 55 | 0 | afternoon:16 | 583 |
| f0089 | 22.5 | 44.0 | no | 0.998 | 64 | 2 | afternoon:16 | 640 |
| f0091 | 19.0 | 52.6 | no | 0.997 | 123 | 1 | afternoon:16 | 613 |
| f0092 | 21.0 | 53.7 | yes | 0.995 | 170 | 0 | afternoon:2 | 579 |
| f0106 | 11.5 | 28.0 | no | 0.999 | 62 | 0 | afternoon:2 | 632 |
| f0107 | 11.5 | 26.3 | no | 0.998 | 92 | 2 | afternoon:16 | 624 |
| f0108 | 12.0 | 26.5 | no | 0.996 | 212 | 0 | afternoon:2 | 598 |
| f0109 | 13.5 | 25.9 | yes | 0.998 | 171 | 0 | morning:18 | 654 |
| f0111 | 11.5 | 23.9 | yes | 0.995 | 302 | 0 | afternoon:2 | 601 |
| f0112 | 12.5 | 24.6 | no | 0.998 | 153 | 0 | afternoon:17 | 612 |
| f0118 | 8.0 | 18.3 | yes | 0.997 | 198 | 0 | afternoon:2 | 760 |
| f0119 | 7.5 | 17.7 | no | 0.999 | 29 | 0 | afternoon:7 | 817 |
| f0120 | 8.5 | 17.3 | no | 0.997 | 225 | 0 | afternoon:2 | 806 |
| f0121 | 9.0 | 17.4 | yes | 0.999 | 75 | 0 | afternoon:2 | 837 |
| f0122 | 10.0 | 17.5 | yes | 0.995 | 372 | 0 | afternoon:2 | 821 |
| f0123 | 10.5 | 17.2 | yes | 0.999 | 37 | 0 | afternoon:2 | 831 |
| f0124 | 9.5 | 18.2 | yes | 0.998 | 130 | 0 | morning:11 | 830 |
| f0134 | 7.5 | 14.5 | no | 0.993 | 493 | 0 | afternoon:15 | 812 |
| f0140 | 12.0 | 26.1 | no | 0.995 | 300 | 1 | morning:18 | 592 |
| f0141 | 15.0 | 27.7 | yes | 0.999 | 56 | 0 | afternoon:16 | 623 |
| f0142 | 11.5 | 28.9 | yes | 0.999 | 25 | 1 | afternoon:17 | 602 |
| f0145 | 8.0 | 17.6 | yes | 0.997 | 258 | 0 | afternoon:2 | 788 |
| f0146 | 8.5 | 18.6 | no | 0.998 | 185 | 3 | afternoon:2 | 771 |
| f0148 | 10.5 | 18.0 | yes | 0.998 | 137 | 0 | afternoon:2 | 800 |
| f0151 | 11.5 | 14.8 | no | 0.997 | 244 | 4 | morning:6 | 781 |
| f0154 | 17.0 | 37.3 | no | 0.998 | 96 | 0 | afternoon:16 | 624 |
| f0155 | 15.5 | 42.7 | yes | 0.999 | 42 | 0 | morning:18 | 607 |

**noon:1** (ap_plastic, rel 0.34): 39 boxes, 15 missed by the lab. Missed boxes with S_prof rank < 1 / < 3 / < 5: 0 / 0 / 0; same for the lab score: 3 / 7 / 10. Median S_prof rank, missed: 401.0; found: 170.0.
Matched entry (best in-box object) counts: afternoon:8: 10, afternoon:20: 8, morning:4: 4, afternoon:1: 3, morning:18: 3, afternoon:6: 3, afternoon:17: 2, afternoon:2: 2, morning:11: 2, afternoon:7: 1, morning:12: 1.

| frame | box size | k | lab found | S_prof | rank S_prof | rank lab score | matched entry | n non-mine |
|---|---|---|---|---|---|---|---|---|
| f0078 | 15.0 | 45.6 | yes | 0.996 | 169 | 0 | afternoon:8 | 641 |
| f0080 | 19.5 | 45.0 | yes | 0.998 | 96 | 0 | afternoon:20 | 625 |
| f0081 | 17.5 | 48.3 | yes | 0.999 | 32 | 0 | afternoon:20 | 571 |
| f0086 | 15.5 | 42.5 | yes | 0.995 | 216 | 0 | afternoon:20 | 672 |
| f0087 | 16.5 | 47.5 | yes | 1.000 | 3 | 0 | afternoon:20 | 610 |
| f0088 | 18.5 | 50.3 | yes | 0.997 | 83 | 0 | afternoon:1 | 583 |
| f0094 | 16.0 | 46.7 | yes | 0.998 | 55 | 0 | afternoon:20 | 627 |
| f0095 | 16.5 | 47.4 | yes | 0.998 | 66 | 0 | afternoon:20 | 726 |
| f0100 | 12.5 | 31.4 | yes | 0.998 | 124 | 0 | afternoon:17 | 676 |
| f0101 | 10.5 | 24.8 | yes | 0.994 | 418 | 0 | afternoon:8 | 681 |
| f0102 | 10.0 | 24.7 | yes | 0.992 | 489 | 0 | afternoon:8 | 676 |
| f0103 | 9.0 | 24.6 | yes | 0.998 | 108 | 0 | morning:18 | 652 |
| f0104 | 9.5 | 25.4 | yes | 0.996 | 330 | 0 | afternoon:8 | 682 |
| f0105 | 9.5 | 27.1 | yes | 0.993 | 379 | 0 | afternoon:17 | 640 |
| f0113 | 11.5 | 29.0 | yes | 0.997 | 171 | 0 | afternoon:8 | 722 |
| f0114 | 10.0 | 28.8 | yes | 0.996 | 242 | 0 | afternoon:8 | 657 |
| f0115 | 11.0 | 30.1 | yes | 0.994 | 309 | 0 | afternoon:1 | 733 |
| f0116 | 9.5 | 29.2 | yes | 0.994 | 353 | 0 | afternoon:6 | 712 |
| f0117 | 9.0 | 20.0 | no | 0.990 | 617 | 2 | afternoon:8 | 699 |
| f0118 | 6.5 | 18.3 | no | 1.000 | 9 | 0 | afternoon:8 | 760 |
| f0125 | 5.0 | 18.5 | no | 0.996 | 311 | 4 | afternoon:2 | 704 |
| f0126 | 7.5 | 18.3 | no | 0.984 | 732 | 2 | afternoon:6 | 766 |
| f0132 | 6.0 | 13.8 | no | 0.995 | 354 | 4 | morning:11 | 787 |
| f0133 | 5.5 | 14.7 | no | 0.993 | 401 | 8 | morning:4 | 719 |
| f0135 | 5.0 | 14.6 | no | 0.997 | 233 | 0 | morning:4 | 835 |
| f0136 | 6.0 | 14.9 | no | 0.972 | 756 | 0 | afternoon:7 | 788 |
| f0138 | 6.0 | 13.8 | no | 0.997 | 268 | 2 | morning:4 | 808 |
| f0139 | 11.5 | 26.1 | yes | 0.997 | 212 | 0 | morning:12 | 691 |
| f0142 | 14.0 | 28.9 | yes | 0.995 | 264 | 0 | morning:18 | 602 |
| f0143 | 8.0 | 29.7 | yes | 0.992 | 363 | 0 | afternoon:8 | 653 |
| f0144 | 8.5 | 18.2 | no | 0.995 | 334 | 2 | afternoon:2 | 668 |
| f0145 | 8.5 | 17.6 | no | 0.990 | 614 | 4 | afternoon:8 | 788 |
| f0146 | 8.0 | 18.6 | no | 0.993 | 544 | 5 | morning:18 | 771 |
| f0149 | 6.5 | 14.7 | no | 0.997 | 185 | 5 | morning:4 | 702 |
| f0150 | 5.5 | 14.1 | no | 0.978 | 710 | 10 | afternoon:6 | 745 |
| f0151 | 10.0 | 14.8 | no | 0.987 | 642 | 19 | morning:11 | 781 |
| f0156 | 16.5 | 44.7 | yes | 0.997 | 128 | 0 | afternoon:20 | 733 |
| f0157 | 18.5 | 46.4 | yes | 1.000 | 2 | 0 | afternoon:1 | 631 |
| f0158 | 17.5 | 48.8 | yes | 0.997 | 79 | 0 | afternoon:20 | 611 |

### Variant P3 (frame scale k)


#### 4a. AUC, P3: boxed (best in-box object per box) vs non-mine objects

Each cell: AUC of S_prof / AUC of the lab score (n boxes). "restricted" = only objects with lab score in [-6, +3] (the box's best in-box object is chosen among them; non-mines likewise).

| held out | restr. | all | AT | AP | s<8 | 8-12 | 12-20 | >=20 | boxes without in-box object |
|---|---|---|---|---|---|---|---|---|---|
| morning | no | 0.586 / 0.998 (626) | 0.593 / 0.999 (579) | 0.500 / 0.992 (47) | - / - (0) | 0.605 / 0.999 (9) | 0.604 / 0.997 (277) | 0.570 / 0.999 (340) | 0 |
| morning | yes | 0.527 / 0.942 (136) | 0.537 / 0.939 (110) | 0.482 / 0.954 (26) | - / - (0) | 0.323 / 0.988 (3) | 0.573 / 0.971 (92) | 0.439 / 0.873 (41) | 490 |
| noon | no | 0.794 / 0.999 (704) | 0.828 / 1.000 (483) | 0.720 / 0.997 (221) | 0.567 / 0.997 (30) | 0.721 / 0.995 (84) | 0.806 / 0.999 (260) | 0.823 / 1.000 (330) | 2 |
| noon | yes | 0.665 / 0.839 (109) | 0.527 / 0.489 (21) | 0.698 / 0.923 (88) | 0.581 / 0.992 (26) | 0.726 / 0.923 (40) | 0.831 / 0.890 (22) | 0.477 / 0.437 (21) | 597 |
| afternoon | no | 0.759 / 0.987 (429) | 0.794 / 0.983 (301) | 0.675 / 0.995 (128) | 0.610 / 0.911 (14) | 0.661 / 0.951 (87) | 0.805 / 0.998 (172) | 0.775 / 1.000 (156) | 2 |
| afternoon | yes | 0.599 / 0.902 (84) | 0.494 / 0.805 (30) | 0.658 / 0.957 (54) | 0.652 / 0.850 (12) | 0.480 / 0.942 (36) | 0.728 / 0.878 (28) | 0.606 / 0.888 (8) | 347 |
| pooled | no | 0.710 / 0.996 (1759) | 0.719 / 0.996 (1363) | 0.677 / 0.996 (396) | 0.574 / 0.970 (44) | 0.684 / 0.974 (180) | 0.726 / 0.998 (709) | 0.709 / 1.000 (826) | 4 |
| pooled | yes | 0.589 / 0.897 (329) | 0.521 / 0.856 (161) | 0.654 / 0.937 (168) | 0.603 / 0.946 (38) | 0.603 / 0.934 (79) | 0.640 / 0.940 (142) | 0.464 / 0.742 (70) | 1434 |

#### 4b. Rank of the box among the frame's non-mine objects, P3

rank = number of non-mine objects of the frame with a strictly higher score than the box's best in-box object. Missed = boxes the lab run misses (151). Cells: S_prof / lab score. Boxes with no in-box object count as not ranked (never < n).

| held out | class | n missed | rank<1 | rank<3 | rank<5 | n found | found: share rank<3 |
|---|---|---|---|---|---|---|---|
| morning | AT | 42 | 0 / 12 | 0 / 20 | 1 / 24 | 537 | 0.020 / 1.000 |
| morning | AP | 19 | 0 / 4 | 0 / 10 | 0 / 13 | 28 | 0.000 / 1.000 |
| morning | all | 61 | 0 / 16 | 0 / 30 | 1 / 37 | 565 | 0.019 / 1.000 |
| noon | AT | 2 | 0 / 0 | 0 / 0 | 0 / 1 | 481 | 0.229 / 1.000 |
| noon | AP | 50 | 0 / 20 | 3 / 31 | 4 / 39 | 173 | 0.087 / 1.000 |
| noon | all | 52 | 0 / 20 | 3 / 31 | 4 / 40 | 654 | 0.191 / 1.000 |
| afternoon | AT | 17 | 7 / 3 | 7 / 7 | 7 / 8 | 285 | 0.253 / 1.000 |
| afternoon | AP | 21 | 0 / 7 | 0 / 10 | 1 / 12 | 108 | 0.000 / 1.000 |
| afternoon | all | 38 | 7 / 10 | 7 / 17 | 8 / 20 | 393 | 0.183 / 1.000 |
| pooled | AT | 61 | 7 / 15 | 7 / 27 | 8 / 33 | 1303 | 0.148 / 1.000 |
| pooled | AP | 90 | 0 / 31 | 3 / 51 | 5 / 64 | 309 | 0.049 / 1.000 |
| pooled | all | 151 | 7 / 46 | 10 / 78 | 13 / 97 | 1612 | 0.129 / 1.000 |

#### 4c. What-if combination Z = lab + clip(w*10*(S_prof - q), -10, 10), P3

q = the frame's 99th percentile of S_prof over all its objects. Objects closer than 3 px merged (keep larger Z), answers = Z >= 0, matching as in the error rule. "no box" answers split into: on an unboxed mine / non-mine / inside a box already taken by a higher answer ("dup"). w = 0 is the lab score with the merging only.

| w | held out | AP missed | AT missed | answers on no box | (unboxed mine / non-mine / dup) |
|---|---|---|---|---|---|
| lab run | pooled | 90 | 61 | 142 | |
| 0.0 | morning | 19 | 42 | 64 | 43 / 21 / 0 |
| 0.0 | noon | 50 | 2 | 29 | 8 / 21 / 0 |
| 0.0 | afternoon | 21 | 17 | 49 | 21 / 28 / 0 |
| 0.0 | pooled | 90 | 61 | 142 | 72 / 70 / 0 |
| 0.25 | morning | 20 | 44 | 56 | 43 / 13 / 0 |
| 0.25 | noon | 50 | 2 | 26 | 7 / 19 / 0 |
| 0.25 | afternoon | 21 | 17 | 47 | 20 / 27 / 0 |
| 0.25 | pooled | 91 | 63 | 129 | 70 / 59 / 0 |
| 0.5 | morning | 21 | 47 | 49 | 41 / 8 / 0 |
| 0.5 | noon | 50 | 2 | 22 | 7 / 15 / 0 |
| 0.5 | afternoon | 22 | 17 | 42 | 20 / 22 / 0 |
| 0.5 | pooled | 93 | 66 | 113 | 68 / 45 / 0 |
| 1.0 | morning | 22 | 55 | 46 | 39 / 7 / 0 |
| 1.0 | noon | 51 | 2 | 16 | 6 / 10 / 0 |
| 1.0 | afternoon | 24 | 17 | 37 | 17 / 20 / 0 |
| 1.0 | pooled | 97 | 74 | 99 | 62 / 37 / 0 |

At the pooled threshold on Z where the answers on no box equal 142 (all answers with Z >= threshold):

| w | threshold Z | AP missed | AT missed | no box (unb/nonm/dup) | morning AP/AT missed | noon AP/AT | afternoon AP/AT |
|---|---|---|---|---|---|---|---|
| 0.0 | -0.003 | 89 | 61 | 142 (72/70/0) | 19/42 | 49/2 | 21/17 |
| 0.25 | -0.161 | 85 | 60 | 142 (74/68/0) | 18/41 | 48/2 | 19/17 |
| 0.5 | -0.221 | 84 | 61 | 142 (73/69/0) | 18/42 | 47/2 | 19/17 |
| 1.0 | -0.419 | 84 | 65 | 142 (74/68/0) | 20/46 | 45/2 | 19/17 |

#### 4d. Named sites, P3


**morning:10** (at_metal, rel 0.88): 50 boxes, 28 missed by the lab. Missed boxes with S_prof rank < 1 / < 3 / < 5: 0 / 0 / 1; same for the lab score: 4 / 10 / 14. Median S_prof rank, missed: 343.0; found: 402.5.
Matched entry (best in-box object) counts: noon:9: 29, afternoon:15: 8, afternoon:3: 5, noon:2: 2, afternoon:8: 2, afternoon:2: 1, noon:15: 1, noon:3: 1, afternoon:20: 1.

| frame | box size | k | lab found | S_prof | rank S_prof | rank lab score | matched entry | n non-mine |
|---|---|---|---|---|---|---|---|---|
| f0001 | 36.0 | 48.6 | yes | 0.885 | 249 | 0 | afternoon:3 | 538 |
| f0002 | 35.5 | 46.2 | yes | 0.879 | 351 | 0 | afternoon:3 | 600 |
| f0006 | 35.0 | 54.4 | yes | 0.888 | 267 | 0 | noon:2 | 594 |
| f0016 | 20.5 | 26.1 | yes | 0.913 | 505 | 0 | afternoon:15 | 695 |
| f0017 | 22.5 | 25.4 | yes | 0.917 | 471 | 0 | afternoon:2 | 647 |
| f0018 | 22.5 | 26.4 | no | 0.921 | 392 | 0 | noon:9 | 611 |
| f0019 | 23.5 | 27.1 | yes | 0.920 | 421 | 0 | afternoon:3 | 653 |
| f0020 | 25.0 | 26.9 | yes | 0.949 | 222 | 0 | noon:9 | 609 |
| f0021 | 24.5 | 27.3 | yes | 0.924 | 348 | 0 | noon:9 | 601 |
| f0023 | 25.0 | 27.4 | yes | 0.928 | 363 | 0 | noon:9 | 665 |
| f0026 | 24.0 | 26.4 | yes | 0.892 | 542 | 0 | noon:9 | 699 |
| f0030 | 26.5 | 28.1 | no | 0.929 | 330 | 2 | noon:9 | 624 |
| f0031 | 26.5 | 28.5 | no | 0.986 | 3 | 6 | afternoon:8 | 646 |
| f0032 | 25.0 | 27.2 | yes | 0.918 | 394 | 0 | afternoon:3 | 605 |
| f0034 | 17.5 | 19.1 | no | 0.927 | 556 | 13 | noon:9 | 719 |
| f0035 | 18.0 | 19.1 | no | 0.947 | 448 | 25 | noon:15 | 769 |
| f0036 | 17.5 | 19.8 | no | 0.936 | 533 | 37 | noon:9 | 749 |
| f0037 | 21.0 | 19.7 | no | 0.864 | 712 | 13 | afternoon:15 | 764 |
| f0038 | 16.0 | 18.9 | no | 0.926 | 594 | 5 | afternoon:15 | 767 |
| f0040 | 18.5 | 19.2 | no | 0.924 | 613 | 47 | noon:9 | 755 |
| f0041 | 16.0 | 18.2 | no | 0.990 | 9 | 15 | afternoon:8 | 782 |
| f0042 | 18.5 | 17.7 | no | 0.968 | 273 | 26 | noon:9 | 791 |
| f0044 | 15.5 | 15.3 | no | 0.968 | 220 | 0 | noon:9 | 792 |
| f0045 | 18.5 | 15.6 | no | 0.968 | 203 | 4 | noon:9 | 791 |
| f0046 | 16.5 | 16.0 | no | 0.974 | 130 | 2 | noon:9 | 791 |
| f0047 | 17.5 | 15.9 | no | 0.962 | 350 | 1 | noon:9 | 832 |
| f0048 | 16.0 | 16.0 | no | 0.974 | 167 | 3 | noon:9 | 800 |
| f0049 | 12.5 | 15.9 | no | 0.960 | 336 | 0 | noon:9 | 806 |
| f0050 | 12.5 | 13.0 | yes | 0.962 | 411 | 0 | noon:9 | 884 |
| f0051 | 14.0 | 12.4 | yes | 0.951 | 525 | 0 | noon:9 | 864 |
| f0052 | 12.5 | 12.4 | yes | 0.956 | 466 | 0 | afternoon:15 | 898 |
| f0053 | 12.0 | 12.5 | yes | 0.952 | 550 | 0 | afternoon:15 | 942 |
| f0054 | 10.5 | 12.4 | no | 0.951 | 489 | 0 | afternoon:15 | 878 |
| f0055 | 14.0 | 12.5 | yes | 0.961 | 422 | 0 | afternoon:15 | 887 |
| f0056 | 25.0 | 27.3 | yes | 0.931 | 303 | 0 | noon:9 | 600 |
| f0057 | 23.0 | 28.0 | yes | 0.932 | 299 | 0 | noon:9 | 613 |
| f0058 | 25.5 | 28.8 | yes | 0.898 | 512 | 0 | afternoon:15 | 724 |
| f0059 | 26.5 | 28.5 | no | 0.921 | 336 | 1 | noon:9 | 613 |
| f0061 | 18.5 | 19.0 | no | 0.960 | 302 | 21 | noon:3 | 755 |
| f0062 | 18.5 | 19.9 | no | 0.828 | 745 | 32 | afternoon:3 | 786 |
| f0063 | 17.0 | 20.2 | no | 0.935 | 547 | 5 | noon:9 | 789 |
| f0064 | 22.5 | 19.4 | no | 0.928 | 605 | 10 | noon:9 | 804 |
| f0065 | 21.5 | 19.6 | yes | 0.937 | 534 | 0 | noon:9 | 768 |
| f0066 | 14.5 | 15.4 | no | 0.976 | 132 | 3 | noon:9 | 804 |
| f0067 | 16.5 | 15.7 | no | 0.960 | 356 | 1 | noon:9 | 775 |
| f0068 | 15.5 | 15.5 | no | 0.975 | 110 | 4 | noon:9 | 798 |
| f0069 | 14.5 | 15.9 | no | 0.978 | 93 | 10 | noon:9 | 780 |
| f0070 | 18.0 | 15.4 | no | 0.959 | 365 | 1 | noon:9 | 845 |
| f0071 | 44.0 | 54.1 | yes | 0.892 | 238 | 0 | afternoon:20 | 559 |
| f0072 | 41.0 | 53.6 | yes | 0.904 | 238 | 0 | noon:2 | 640 |

**noon:15** (ap_metal, rel 0.43): 27 boxes, 14 missed by the lab. Missed boxes with S_prof rank < 1 / < 3 / < 5: 0 / 3 / 4; same for the lab score: 8 / 12 / 14. Median S_prof rank, missed: 14.0; found: 18.0.
Matched entry (best in-box object) counts: afternoon:2: 22, afternoon:8: 2, afternoon:20: 1, afternoon:10: 1, afternoon:15: 1.

| frame | box size | k | lab found | S_prof | rank S_prof | rank lab score | matched entry | n non-mine |
|---|---|---|---|---|---|---|---|---|
| f0077 | 18.0 | 42.0 | no | 0.993 | 1 | 0 | afternoon:2 | 583 |
| f0089 | 22.5 | 44.0 | no | 0.955 | 189 | 2 | afternoon:20 | 640 |
| f0091 | 19.0 | 52.6 | no | 0.978 | 18 | 1 | afternoon:2 | 613 |
| f0092 | 21.0 | 53.7 | yes | 0.982 | 12 | 0 | afternoon:2 | 579 |
| f0106 | 11.5 | 28.0 | no | 0.993 | 2 | 0 | afternoon:2 | 632 |
| f0107 | 11.5 | 26.3 | no | 0.986 | 12 | 2 | afternoon:2 | 624 |
| f0108 | 12.0 | 26.5 | no | 0.983 | 16 | 0 | afternoon:2 | 598 |
| f0109 | 13.5 | 25.9 | yes | 0.982 | 27 | 0 | afternoon:8 | 654 |
| f0111 | 11.5 | 23.9 | yes | 0.979 | 55 | 0 | afternoon:2 | 601 |
| f0112 | 12.5 | 24.6 | no | 0.979 | 64 | 0 | afternoon:8 | 612 |
| f0118 | 8.0 | 18.3 | yes | 0.988 | 25 | 0 | afternoon:2 | 760 |
| f0119 | 7.5 | 17.7 | no | 0.986 | 36 | 0 | afternoon:2 | 817 |
| f0120 | 8.5 | 17.3 | no | 0.990 | 6 | 0 | afternoon:2 | 806 |
| f0121 | 9.0 | 17.4 | yes | 0.989 | 22 | 0 | afternoon:2 | 837 |
| f0122 | 10.0 | 17.5 | yes | 0.982 | 81 | 0 | afternoon:2 | 821 |
| f0123 | 10.5 | 17.2 | yes | 0.991 | 5 | 0 | afternoon:2 | 831 |
| f0124 | 9.5 | 18.2 | yes | 0.993 | 3 | 0 | afternoon:2 | 830 |
| f0134 | 7.5 | 14.5 | no | 0.930 | 437 | 0 | afternoon:10 | 812 |
| f0140 | 12.0 | 26.1 | no | 0.986 | 7 | 1 | afternoon:2 | 592 |
| f0141 | 15.0 | 27.7 | yes | 0.990 | 1 | 0 | afternoon:2 | 623 |
| f0142 | 11.5 | 28.9 | yes | 0.989 | 1 | 1 | afternoon:2 | 602 |
| f0145 | 8.0 | 17.6 | yes | 0.991 | 6 | 0 | afternoon:2 | 788 |
| f0146 | 8.5 | 18.6 | no | 0.993 | 3 | 3 | afternoon:2 | 771 |
| f0148 | 10.5 | 18.0 | yes | 0.987 | 33 | 0 | afternoon:2 | 800 |
| f0151 | 11.5 | 14.8 | no | 0.950 | 276 | 4 | afternoon:15 | 781 |
| f0154 | 17.0 | 37.3 | no | 0.991 | 2 | 0 | afternoon:2 | 624 |
| f0155 | 15.5 | 42.7 | yes | 0.984 | 18 | 0 | afternoon:2 | 607 |

**noon:1** (ap_plastic, rel 0.34): 39 boxes, 15 missed by the lab. Missed boxes with S_prof rank < 1 / < 3 / < 5: 0 / 0 / 0; same for the lab score: 3 / 7 / 10. Median S_prof rank, missed: 516.0; found: 214.5.
Matched entry (best in-box object) counts: afternoon:8: 19, afternoon:20: 6, afternoon:6: 5, afternoon:1: 4, morning:5: 3, afternoon:2: 2.

| frame | box size | k | lab found | S_prof | rank S_prof | rank lab score | matched entry | n non-mine |
|---|---|---|---|---|---|---|---|---|
| f0078 | 15.0 | 45.6 | yes | 0.917 | 327 | 0 | afternoon:1 | 641 |
| f0080 | 19.5 | 45.0 | yes | 0.947 | 163 | 0 | afternoon:20 | 625 |
| f0081 | 17.5 | 48.3 | yes | 0.910 | 256 | 0 | afternoon:1 | 571 |
| f0086 | 15.5 | 42.5 | yes | 0.929 | 303 | 0 | afternoon:20 | 672 |
| f0087 | 16.5 | 47.5 | yes | 0.923 | 237 | 0 | afternoon:8 | 610 |
| f0088 | 18.5 | 50.3 | yes | 0.880 | 366 | 0 | afternoon:20 | 583 |
| f0094 | 16.0 | 46.7 | yes | 0.938 | 218 | 0 | afternoon:1 | 627 |
| f0095 | 16.5 | 47.4 | yes | 0.930 | 224 | 0 | afternoon:1 | 726 |
| f0100 | 12.5 | 31.4 | yes | 0.948 | 225 | 0 | afternoon:8 | 676 |
| f0101 | 10.5 | 24.8 | yes | 0.985 | 27 | 0 | afternoon:8 | 681 |
| f0102 | 10.0 | 24.7 | yes | 0.978 | 54 | 0 | afternoon:8 | 676 |
| f0103 | 9.0 | 24.6 | yes | 0.952 | 315 | 0 | afternoon:8 | 652 |
| f0104 | 9.5 | 25.4 | yes | 0.980 | 51 | 0 | afternoon:8 | 682 |
| f0105 | 9.5 | 27.1 | yes | 0.958 | 180 | 0 | afternoon:8 | 640 |
| f0113 | 11.5 | 29.0 | yes | 0.972 | 65 | 0 | afternoon:8 | 722 |
| f0114 | 10.0 | 28.8 | yes | 0.979 | 28 | 0 | afternoon:8 | 657 |
| f0115 | 11.0 | 30.1 | yes | 0.962 | 99 | 0 | afternoon:8 | 733 |
| f0116 | 9.5 | 29.2 | yes | 0.966 | 107 | 0 | afternoon:8 | 712 |
| f0117 | 9.0 | 20.0 | no | 0.969 | 194 | 2 | afternoon:8 | 699 |
| f0118 | 6.5 | 18.3 | no | 0.951 | 485 | 0 | afternoon:8 | 760 |
| f0125 | 5.0 | 18.5 | no | 0.959 | 373 | 4 | afternoon:2 | 704 |
| f0126 | 7.5 | 18.3 | no | 0.960 | 386 | 2 | afternoon:8 | 766 |
| f0132 | 6.0 | 13.8 | no | 0.900 | 587 | 4 | morning:5 | 787 |
| f0133 | 5.5 | 14.7 | no | 0.901 | 510 | 8 | afternoon:6 | 719 |
| f0135 | 5.0 | 14.6 | no | 0.879 | 716 | 0 | morning:5 | 835 |
| f0136 | 6.0 | 14.9 | no | 0.806 | 753 | 0 | morning:5 | 788 |
| f0138 | 6.0 | 13.8 | no | 0.885 | 701 | 2 | afternoon:6 | 808 |
| f0139 | 11.5 | 26.1 | yes | 0.969 | 108 | 0 | afternoon:8 | 691 |
| f0142 | 14.0 | 28.9 | yes | 0.950 | 215 | 0 | afternoon:8 | 602 |
| f0143 | 8.0 | 29.7 | yes | 0.950 | 200 | 0 | afternoon:8 | 653 |
| f0144 | 8.5 | 18.2 | no | 0.958 | 339 | 2 | afternoon:8 | 668 |
| f0145 | 8.5 | 17.6 | no | 0.962 | 370 | 4 | afternoon:8 | 788 |
| f0146 | 8.0 | 18.6 | no | 0.948 | 516 | 5 | afternoon:2 | 771 |
| f0149 | 6.5 | 14.7 | no | 0.874 | 608 | 5 | afternoon:6 | 702 |
| f0150 | 5.5 | 14.1 | no | 0.909 | 557 | 10 | afternoon:6 | 745 |
| f0151 | 10.0 | 14.8 | no | 0.912 | 535 | 19 | afternoon:6 | 781 |
| f0156 | 16.5 | 44.7 | yes | 0.920 | 315 | 0 | afternoon:20 | 733 |
| f0157 | 18.5 | 46.4 | yes | 0.933 | 235 | 0 | afternoon:20 | 631 |
| f0158 | 17.5 | 48.8 | yes | 0.925 | 214 | 0 | afternoon:20 | 611 |

### Variant P1, scale-free (max over k = 8 .. 56.9 px, ratio 1.15, and entries)


#### 4a. AUC, P1 scale-free: boxed (best in-box object per box) vs non-mine objects

Each cell: AUC of S_prof / AUC of the lab score (n boxes). "restricted" = only objects with lab score in [-6, +3] (the box's best in-box object is chosen among them; non-mines likewise).

| held out | restr. | all | AT | AP | s<8 | 8-12 | 12-20 | >=20 | boxes without in-box object |
|---|---|---|---|---|---|---|---|---|---|
| morning | no | 0.667 / 0.998 (626) | 0.672 / 0.999 (579) | 0.613 / 0.992 (47) | - / - (0) | 0.713 / 0.999 (9) | 0.676 / 0.997 (277) | 0.660 / 0.999 (340) | 0 |
| morning | yes | 0.644 / 0.942 (136) | 0.668 / 0.939 (110) | 0.545 / 0.954 (26) | - / - (0) | 0.306 / 0.988 (3) | 0.664 / 0.971 (92) | 0.624 / 0.873 (41) | 490 |
| noon | no | 0.825 / 0.999 (704) | 0.832 / 1.000 (483) | 0.810 / 0.997 (221) | 0.647 / 0.997 (30) | 0.777 / 0.995 (84) | 0.856 / 0.999 (260) | 0.829 / 1.000 (330) | 2 |
| noon | yes | 0.709 / 0.839 (109) | 0.590 / 0.489 (21) | 0.737 / 0.923 (88) | 0.647 / 0.992 (26) | 0.749 / 0.923 (40) | 0.808 / 0.890 (22) | 0.603 / 0.437 (21) | 597 |
| afternoon | no | 0.780 / 0.987 (429) | 0.804 / 0.983 (301) | 0.725 / 0.995 (128) | 0.774 / 0.911 (14) | 0.762 / 0.951 (87) | 0.772 / 0.998 (172) | 0.800 / 1.000 (156) | 2 |
| afternoon | yes | 0.685 / 0.902 (84) | 0.719 / 0.805 (30) | 0.666 / 0.957 (54) | 0.733 / 0.850 (12) | 0.681 / 0.942 (36) | 0.683 / 0.878 (28) | 0.638 / 0.888 (8) | 347 |
| pooled | no | 0.754 / 0.996 (1759) | 0.757 / 0.996 (1363) | 0.747 / 0.996 (396) | 0.666 / 0.970 (44) | 0.757 / 0.974 (180) | 0.762 / 0.998 (709) | 0.752 / 1.000 (826) | 4 |
| pooled | yes | 0.675 / 0.897 (329) | 0.675 / 0.856 (161) | 0.675 / 0.937 (168) | 0.657 / 0.946 (38) | 0.696 / 0.934 (79) | 0.694 / 0.940 (142) | 0.623 / 0.742 (70) | 1434 |

#### 4b. Rank of the box among the frame's non-mine objects, P1 scale-free

rank = number of non-mine objects of the frame with a strictly higher score than the box's best in-box object. Missed = boxes the lab run misses (151). Cells: S_prof / lab score. Boxes with no in-box object count as not ranked (never < n).

| held out | class | n missed | rank<1 | rank<3 | rank<5 | n found | found: share rank<3 |
|---|---|---|---|---|---|---|---|
| morning | AT | 42 | 1 / 12 | 1 / 20 | 2 / 24 | 537 | 0.024 / 1.000 |
| morning | AP | 19 | 1 / 4 | 1 / 10 | 2 / 13 | 28 | 0.036 / 1.000 |
| morning | all | 61 | 2 / 16 | 2 / 30 | 4 / 37 | 565 | 0.025 / 1.000 |
| noon | AT | 2 | 0 / 0 | 0 / 0 | 0 / 1 | 481 | 0.133 / 1.000 |
| noon | AP | 50 | 0 / 20 | 0 / 31 | 0 / 39 | 173 | 0.064 / 1.000 |
| noon | all | 52 | 0 / 20 | 0 / 31 | 0 / 40 | 654 | 0.115 / 1.000 |
| afternoon | AT | 17 | 0 / 3 | 0 / 7 | 0 / 8 | 285 | 0.063 / 1.000 |
| afternoon | AP | 21 | 0 / 7 | 1 / 10 | 1 / 12 | 108 | 0.037 / 1.000 |
| afternoon | all | 38 | 0 / 10 | 1 / 17 | 1 / 20 | 393 | 0.056 / 1.000 |
| pooled | AT | 61 | 1 / 15 | 1 / 27 | 2 / 33 | 1303 | 0.073 / 1.000 |
| pooled | AP | 90 | 1 / 31 | 2 / 51 | 3 / 64 | 309 | 0.052 / 1.000 |
| pooled | all | 151 | 2 / 46 | 3 / 78 | 5 / 97 | 1612 | 0.069 / 1.000 |

#### 4c. What-if combination Z = lab + clip(w*10*(S_prof - q), -10, 10), P1 scale-free

q = the frame's 99th percentile of S_prof over all its objects. Objects closer than 3 px merged (keep larger Z), answers = Z >= 0, matching as in the error rule. "no box" answers split into: on an unboxed mine / non-mine / inside a box already taken by a higher answer ("dup"). w = 0 is the lab score with the merging only.

| w | held out | AP missed | AT missed | answers on no box | (unboxed mine / non-mine / dup) |
|---|---|---|---|---|---|
| lab run | pooled | 90 | 61 | 142 | |
| 0.0 | morning | 19 | 42 | 64 | 43 / 21 / 0 |
| 0.0 | noon | 50 | 2 | 29 | 8 / 21 / 0 |
| 0.0 | afternoon | 21 | 17 | 49 | 21 / 28 / 0 |
| 0.0 | pooled | 90 | 61 | 142 | 72 / 70 / 0 |
| 0.25 | morning | 19 | 44 | 63 | 43 / 20 / 0 |
| 0.25 | noon | 50 | 2 | 29 | 8 / 21 / 0 |
| 0.25 | afternoon | 21 | 17 | 48 | 21 / 27 / 0 |
| 0.25 | pooled | 90 | 63 | 140 | 72 / 68 / 0 |
| 0.5 | morning | 20 | 44 | 61 | 43 / 18 / 0 |
| 0.5 | noon | 50 | 2 | 28 | 7 / 21 / 0 |
| 0.5 | afternoon | 21 | 17 | 48 | 21 / 27 / 0 |
| 0.5 | pooled | 91 | 63 | 137 | 71 / 66 / 0 |
| 1.0 | morning | 20 | 44 | 60 | 43 / 17 / 0 |
| 1.0 | noon | 50 | 2 | 26 | 7 / 19 / 0 |
| 1.0 | afternoon | 21 | 17 | 48 | 21 / 27 / 0 |
| 1.0 | pooled | 91 | 63 | 134 | 71 / 63 / 0 |

At the pooled threshold on Z where the answers on no box equal 142 (all answers with Z >= threshold):

| w | threshold Z | AP missed | AT missed | no box (unb/nonm/dup) | morning AP/AT missed | noon AP/AT | afternoon AP/AT |
|---|---|---|---|---|---|---|---|
| 0.0 | -0.003 | 89 | 61 | 142 (72/70/0) | 19/42 | 49/2 | 21/17 |
| 0.25 | -0.031 | 88 | 62 | 142 (72/70/0) | 18/43 | 49/2 | 21/17 |
| 0.5 | -0.051 | 86 | 62 | 142 (73/69/0) | 18/43 | 48/2 | 20/17 |
| 1.0 | -0.103 | 85 | 61 | 142 (74/68/0) | 18/42 | 47/2 | 20/17 |

#### 4d. Named sites, P1 scale-free


**morning:10** (at_metal, rel 0.88): 50 boxes, 28 missed by the lab. Missed boxes with S_prof rank < 1 / < 3 / < 5: 1 / 1 / 2; same for the lab score: 4 / 10 / 14. Median S_prof rank, missed: 93.5; found: 112.0.
Matched entry (best in-box object) counts: afternoon:13: 11, noon:9: 10, noon:4: 7, noon:16: 6, afternoon:16: 4, noon:14: 2, afternoon:8: 2, afternoon:10: 2, noon:6: 1, noon:11: 1, noon:17: 1, afternoon:7: 1, noon:15: 1, noon:3: 1.

| frame | box size | k | lab found | S_prof | rank S_prof | rank lab score | matched entry | n non-mine |
|---|---|---|---|---|---|---|---|---|
| f0001 | 36.0 | 48.6 | yes | 0.990 | 215 | 0 | noon:6 (k=32.4) | 538 |
| f0002 | 35.5 | 46.2 | yes | 0.991 | 205 | 0 | noon:9 (k=42.8) | 600 |
| f0006 | 35.0 | 54.4 | yes | 0.994 | 94 | 0 | afternoon:13 (k=9.2) | 594 |
| f0016 | 20.5 | 26.1 | yes | 0.995 | 128 | 0 | noon:9 (k=24.5) | 695 |
| f0017 | 22.5 | 25.4 | yes | 0.996 | 71 | 0 | noon:14 (k=12.2) | 647 |
| f0018 | 22.5 | 26.4 | no | 0.998 | 16 | 0 | noon:9 (k=24.5) | 611 |
| f0019 | 23.5 | 27.1 | yes | 0.994 | 157 | 0 | noon:11 (k=21.3) | 653 |
| f0020 | 25.0 | 26.9 | yes | 0.996 | 57 | 0 | noon:9 (k=28.1) | 609 |
| f0021 | 24.5 | 27.3 | yes | 0.997 | 29 | 0 | noon:16 (k=16.1) | 601 |
| f0023 | 25.0 | 27.4 | yes | 0.993 | 232 | 0 | noon:9 (k=28.1) | 665 |
| f0026 | 24.0 | 26.4 | yes | 0.996 | 95 | 0 | afternoon:16 (k=49.2) | 699 |
| f0030 | 26.5 | 28.1 | no | 0.996 | 88 | 2 | noon:9 (k=28.1) | 624 |
| f0031 | 26.5 | 28.5 | no | 0.994 | 183 | 6 | noon:16 (k=16.1) | 646 |
| f0032 | 25.0 | 27.2 | yes | 0.988 | 374 | 0 | noon:16 (k=18.5) | 605 |
| f0034 | 17.5 | 19.1 | no | 0.998 | 11 | 13 | noon:16 (k=12.2) | 719 |
| f0035 | 18.0 | 19.1 | no | 0.999 | 4 | 25 | noon:9 (k=18.5) | 769 |
| f0036 | 17.5 | 19.8 | no | 0.992 | 330 | 37 | afternoon:16 (k=37.2) | 749 |
| f0037 | 21.0 | 19.7 | no | 0.973 | 633 | 13 | noon:17 (k=18.5) | 764 |
| f0038 | 16.0 | 18.9 | no | 0.999 | 7 | 5 | afternoon:8 (k=42.8) | 767 |
| f0040 | 18.5 | 19.2 | no | 0.998 | 19 | 47 | afternoon:7 (k=16.1) | 755 |
| f0041 | 16.0 | 18.2 | no | 1.000 | 0 | 15 | afternoon:10 (k=10.6) | 782 |
| f0042 | 18.5 | 17.7 | no | 0.993 | 290 | 26 | afternoon:16 (k=32.4) | 791 |
| f0044 | 15.5 | 15.3 | no | 0.997 | 41 | 0 | noon:15 (k=21.3) | 792 |
| f0045 | 18.5 | 15.6 | no | 0.996 | 147 | 4 | afternoon:13 (k=9.2) | 791 |
| f0046 | 16.5 | 16.0 | no | 0.998 | 30 | 2 | noon:9 (k=16.1) | 791 |
| f0047 | 17.5 | 15.9 | no | 0.998 | 24 | 1 | afternoon:13 (k=9.2) | 832 |
| f0048 | 16.0 | 16.0 | no | 0.997 | 94 | 3 | afternoon:13 (k=9.2) | 800 |
| f0049 | 12.5 | 15.9 | no | 0.997 | 90 | 0 | afternoon:13 (k=9.2) | 806 |
| f0050 | 12.5 | 13.0 | yes | 0.997 | 75 | 0 | noon:4 (k=18.5) | 884 |
| f0051 | 14.0 | 12.4 | yes | 0.996 | 153 | 0 | noon:4 (k=18.5) | 864 |
| f0052 | 12.5 | 12.4 | yes | 0.996 | 213 | 0 | noon:4 (k=18.5) | 898 |
| f0053 | 12.0 | 12.5 | yes | 0.994 | 323 | 0 | afternoon:8 (k=28.1) | 942 |
| f0054 | 10.5 | 12.4 | no | 0.995 | 213 | 0 | noon:4 (k=18.5) | 878 |
| f0055 | 14.0 | 12.5 | yes | 0.998 | 35 | 0 | noon:4 (k=18.5) | 887 |
| f0056 | 25.0 | 27.3 | yes | 0.995 | 94 | 0 | afternoon:16 (k=49.2) | 600 |
| f0057 | 23.0 | 28.0 | yes | 0.994 | 162 | 0 | noon:4 (k=42.8) | 613 |
| f0058 | 25.5 | 28.8 | yes | 0.995 | 175 | 0 | noon:16 (k=16.1) | 724 |
| f0059 | 26.5 | 28.5 | no | 0.995 | 93 | 1 | noon:9 (k=28.1) | 613 |
| f0061 | 18.5 | 19.0 | no | 0.998 | 12 | 21 | afternoon:10 (k=12.2) | 755 |
| f0062 | 18.5 | 19.9 | no | 0.974 | 642 | 32 | noon:3 (k=32.4) | 786 |
| f0063 | 17.0 | 20.2 | no | 0.996 | 94 | 5 | afternoon:13 (k=10.6) | 789 |
| f0064 | 22.5 | 19.4 | no | 0.993 | 283 | 10 | noon:4 (k=32.4) | 804 |
| f0065 | 21.5 | 19.6 | yes | 0.997 | 73 | 0 | afternoon:13 (k=12.2) | 768 |
| f0066 | 14.5 | 15.4 | no | 0.997 | 109 | 3 | noon:16 (k=9.2) | 804 |
| f0067 | 16.5 | 15.7 | no | 0.997 | 98 | 1 | afternoon:13 (k=9.2) | 775 |
| f0068 | 15.5 | 15.5 | no | 0.999 | 12 | 4 | afternoon:13 (k=9.2) | 798 |
| f0069 | 14.5 | 15.9 | no | 0.996 | 105 | 10 | afternoon:13 (k=9.2) | 780 |
| f0070 | 18.0 | 15.4 | no | 0.995 | 210 | 1 | noon:9 (k=16.1) | 845 |
| f0071 | 44.0 | 54.1 | yes | 0.995 | 63 | 0 | noon:14 (k=8.0) | 559 |
| f0072 | 41.0 | 53.6 | yes | 0.994 | 96 | 0 | afternoon:13 (k=9.2) | 640 |

**noon:15** (ap_metal, rel 0.43): 27 boxes, 14 missed by the lab. Missed boxes with S_prof rank < 1 / < 3 / < 5: 0 / 0 / 0; same for the lab score: 8 / 12 / 14. Median S_prof rank, missed: 41.0; found: 64.0.
Matched entry (best in-box object) counts: morning:10: 8, afternoon:2: 5, afternoon:6: 4, morning:9: 3, morning:6: 1, morning:1: 1, morning:11: 1, afternoon:1: 1, afternoon:4: 1, afternoon:8: 1, morning:3: 1.

| frame | box size | k | lab found | S_prof | rank S_prof | rank lab score | matched entry | n non-mine |
|---|---|---|---|---|---|---|---|---|
| f0077 | 18.0 | 42.0 | no | 0.997 | 15 | 0 | afternoon:2 (k=42.8) | 583 |
| f0089 | 22.5 | 44.0 | no | 0.996 | 36 | 2 | morning:9 (k=10.6) | 640 |
| f0091 | 19.0 | 52.6 | no | 0.992 | 128 | 1 | afternoon:2 (k=56.6) | 613 |
| f0092 | 21.0 | 53.7 | yes | 0.997 | 19 | 0 | afternoon:6 (k=42.8) | 579 |
| f0106 | 11.5 | 28.0 | no | 0.997 | 16 | 0 | afternoon:2 (k=24.5) | 632 |
| f0107 | 11.5 | 26.3 | no | 0.996 | 46 | 2 | morning:9 (k=9.2) | 624 |
| f0108 | 12.0 | 26.5 | no | 0.996 | 56 | 0 | morning:6 (k=42.8) | 598 |
| f0109 | 13.5 | 25.9 | yes | 0.999 | 2 | 0 | morning:9 (k=9.2) | 654 |
| f0111 | 11.5 | 23.9 | yes | 0.993 | 169 | 0 | morning:1 (k=10.6) | 601 |
| f0112 | 12.5 | 24.6 | no | 0.998 | 14 | 0 | morning:11 (k=21.3) | 612 |
| f0118 | 8.0 | 18.3 | yes | 0.996 | 64 | 0 | morning:10 (k=14.0) | 760 |
| f0119 | 7.5 | 17.7 | no | 0.994 | 200 | 0 | morning:10 (k=14.0) | 817 |
| f0120 | 8.5 | 17.3 | no | 0.992 | 315 | 0 | afternoon:2 (k=18.5) | 806 |
| f0121 | 9.0 | 17.4 | yes | 0.993 | 263 | 0 | afternoon:1 (k=32.4) | 837 |
| f0122 | 10.0 | 17.5 | yes | 0.998 | 23 | 0 | morning:10 (k=14.0) | 821 |
| f0123 | 10.5 | 17.2 | yes | 0.995 | 114 | 0 | morning:10 (k=12.2) | 831 |
| f0124 | 9.5 | 18.2 | yes | 0.996 | 89 | 0 | afternoon:2 (k=18.5) | 830 |
| f0134 | 7.5 | 14.5 | no | 0.996 | 102 | 0 | morning:10 (k=10.6) | 812 |
| f0140 | 12.0 | 26.1 | no | 0.997 | 13 | 1 | afternoon:4 (k=8.0) | 592 |
| f0141 | 15.0 | 27.7 | yes | 0.995 | 64 | 0 | afternoon:8 (k=42.8) | 623 |
| f0142 | 11.5 | 28.9 | yes | 0.996 | 41 | 1 | morning:10 (k=21.3) | 602 |
| f0145 | 8.0 | 17.6 | yes | 0.997 | 44 | 0 | afternoon:6 (k=14.0) | 788 |
| f0146 | 8.5 | 18.6 | no | 0.998 | 15 | 3 | morning:10 (k=14.0) | 771 |
| f0148 | 10.5 | 18.0 | yes | 0.995 | 123 | 0 | morning:10 (k=14.0) | 800 |
| f0151 | 11.5 | 14.8 | no | 0.995 | 132 | 4 | afternoon:6 (k=16.1) | 781 |
| f0154 | 17.0 | 37.3 | no | 0.998 | 11 | 0 | morning:3 (k=10.6) | 624 |
| f0155 | 15.5 | 42.7 | yes | 0.993 | 119 | 0 | afternoon:6 (k=32.4) | 607 |

**noon:1** (ap_plastic, rel 0.34): 39 boxes, 15 missed by the lab. Missed boxes with S_prof rank < 1 / < 3 / < 5: 0 / 0 / 0; same for the lab score: 3 / 7 / 10. Median S_prof rank, missed: 370.0; found: 48.5.
Matched entry (best in-box object) counts: afternoon:2: 9, afternoon:8: 8, morning:1: 6, afternoon:9: 4, morning:10: 3, afternoon:15: 2, afternoon:6: 1, afternoon:20: 1, afternoon:10: 1, afternoon:16: 1, morning:18: 1, afternoon:7: 1, morning:3: 1.

| frame | box size | k | lab found | S_prof | rank S_prof | rank lab score | matched entry | n non-mine |
|---|---|---|---|---|---|---|---|---|
| f0078 | 15.0 | 45.6 | yes | 0.991 | 180 | 0 | afternoon:2 (k=18.5) | 641 |
| f0080 | 19.5 | 45.0 | yes | 0.996 | 27 | 0 | afternoon:9 (k=14.0) | 625 |
| f0081 | 17.5 | 48.3 | yes | 0.999 | 0 | 0 | morning:1 (k=14.0) | 571 |
| f0086 | 15.5 | 42.5 | yes | 0.995 | 58 | 0 | afternoon:6 (k=24.5) | 672 |
| f0087 | 16.5 | 47.5 | yes | 0.995 | 60 | 0 | afternoon:20 (k=37.2) | 610 |
| f0088 | 18.5 | 50.3 | yes | 0.995 | 51 | 0 | morning:1 (k=16.1) | 583 |
| f0094 | 16.0 | 46.7 | yes | 0.996 | 27 | 0 | afternoon:10 (k=14.0) | 627 |
| f0095 | 16.5 | 47.4 | yes | 0.998 | 5 | 0 | afternoon:9 (k=14.0) | 726 |
| f0100 | 12.5 | 31.4 | yes | 0.994 | 110 | 0 | morning:1 (k=9.2) | 676 |
| f0101 | 10.5 | 24.8 | yes | 0.997 | 15 | 0 | afternoon:2 (k=18.5) | 681 |
| f0102 | 10.0 | 24.7 | yes | 0.997 | 19 | 0 | afternoon:2 (k=18.5) | 676 |
| f0103 | 9.0 | 24.6 | yes | 0.996 | 54 | 0 | afternoon:2 (k=18.5) | 652 |
| f0104 | 9.5 | 25.4 | yes | 0.995 | 90 | 0 | afternoon:2 (k=18.5) | 682 |
| f0105 | 9.5 | 27.1 | yes | 0.995 | 50 | 0 | afternoon:2 (k=21.3) | 640 |
| f0113 | 11.5 | 29.0 | yes | 0.997 | 29 | 0 | afternoon:2 (k=21.3) | 722 |
| f0114 | 10.0 | 28.8 | yes | 0.994 | 103 | 0 | afternoon:2 (k=21.3) | 657 |
| f0115 | 11.0 | 30.1 | yes | 0.996 | 26 | 0 | morning:1 (k=9.2) | 733 |
| f0116 | 9.5 | 29.2 | yes | 0.998 | 11 | 0 | morning:1 (k=9.2) | 712 |
| f0117 | 9.0 | 20.0 | no | 0.994 | 126 | 2 | morning:10 (k=12.2) | 699 |
| f0118 | 6.5 | 18.3 | no | 0.988 | 486 | 0 | morning:10 (k=14.0) | 760 |
| f0125 | 5.0 | 18.5 | no | 0.992 | 268 | 4 | afternoon:15 (k=12.2) | 704 |
| f0126 | 7.5 | 18.3 | no | 0.994 | 148 | 2 | afternoon:16 (k=21.3) | 766 |
| f0132 | 6.0 | 13.8 | no | 0.987 | 521 | 4 | afternoon:8 (k=21.3) | 787 |
| f0133 | 5.5 | 14.7 | no | 0.995 | 98 | 8 | afternoon:8 (k=18.5) | 719 |
| f0135 | 5.0 | 14.6 | no | 0.993 | 298 | 0 | afternoon:8 (k=21.3) | 835 |
| f0136 | 6.0 | 14.9 | no | 0.991 | 353 | 0 | afternoon:8 (k=21.3) | 788 |
| f0138 | 6.0 | 13.8 | no | 0.981 | 717 | 2 | morning:18 (k=21.3) | 808 |
| f0139 | 11.5 | 26.1 | yes | 0.986 | 467 | 0 | afternoon:2 (k=18.5) | 691 |
| f0142 | 14.0 | 28.9 | yes | 0.992 | 175 | 0 | morning:1 (k=9.2) | 602 |
| f0143 | 8.0 | 29.7 | yes | 0.992 | 188 | 0 | afternoon:7 (k=12.2) | 653 |
| f0144 | 8.5 | 18.2 | no | 0.989 | 370 | 2 | afternoon:8 (k=24.5) | 668 |
| f0145 | 8.5 | 17.6 | no | 0.988 | 480 | 4 | afternoon:8 (k=24.5) | 788 |
| f0146 | 8.0 | 18.6 | no | 0.988 | 489 | 5 | afternoon:15 (k=12.2) | 771 |
| f0149 | 6.5 | 14.7 | no | 0.994 | 174 | 5 | afternoon:8 (k=21.3) | 702 |
| f0150 | 5.5 | 14.1 | no | 0.986 | 566 | 10 | afternoon:8 (k=18.5) | 745 |
| f0151 | 10.0 | 14.8 | no | 0.991 | 389 | 19 | morning:10 (k=10.6) | 781 |
| f0156 | 16.5 | 44.7 | yes | 0.996 | 47 | 0 | morning:3 (k=16.1) | 733 |
| f0157 | 18.5 | 46.4 | yes | 0.998 | 2 | 0 | afternoon:9 (k=14.0) | 631 |
| f0158 | 17.5 | 48.8 | yes | 0.996 | 38 | 0 | afternoon:9 (k=14.0) | 611 |
