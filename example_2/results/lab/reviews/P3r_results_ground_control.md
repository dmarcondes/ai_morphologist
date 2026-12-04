# P3r ground control: empty discs of original colour on the recoloured ground (morning f0001-f0075)

Script: `reviews/P3r_ground_control.py` (prep / run / report); reuses `reviews/P3_ground.py` (discs, mask M, gains q, operator loaded by path) and `reviews/P3_view.py: match`. New outputs cached in `/tmp/P3rground/<set>/`; "half" and "ground" columns are the earlier cached runs in `/tmp/P3ground/` (no empty discs; shown for reference); "untouched" = organiser outputs `organiser_runs/round_3/outputs/`.

## What was measured

- r0 = median of the frame's box-disc radii 0.55*max(h,w). Empty places: up to 6 per frame, centres at distance >= r_i + 3*r0 from every mask disc (boxes and unboxed sites, radius r_i), >= 1.5*r0 from the border, >= 3*r0 from each other; chosen by random greedy draw among admissible pixels, seed = frame number. In "+empty" sets a disc of radius r0 at each place keeps its original colour (same soft edge: mask blurred with sigma 1 px); the rest of the ground is recoloured with q**0.5 (half) or q (ground). The same places are scored in every set, including those in which they were recoloured.
- Empty places: 450 in 75 frames (per frame: 6: 75 frames); r0 median 13.2 px (range 8.2-32.5).
- "answered" = an answer (score >= threshold) within r0 of the centre (empty places) / within the disc radius (unboxed-site discs) / matched to the box by `match` (box + 2 px, greedy by score) for boxes.
- "best score" = highest score of ANY returned object (also below threshold) within the same region (boxes: box + 2 px). Places with no object are counted in n but excluded from the quartiles (Q1 / median / Q3).
- "other AT" = all morning AT boxes except morning:10 (including boxes with no site, -1). Unboxed-site discs = the discs P3_ground.py adds for layout sites in view without a box (registered frames only), radius 0.6*rel_size*scale.

## 1. Share answered

| set | empty discs | morning:10 boxes | other morning AT boxes | unboxed-site discs |
|---|---|---|---|---|
| untouched | 0 / 450 (0%) | 22 / 50 (44%) | 515 / 529 (97%) | 37 / 289 (13%) |
| half | 0 / 450 (0%) | 43 / 50 (86%) | 525 / 529 (99%) | 76 / 289 (26%) |
| half+empty | 44 / 450 (10%) | 42 / 50 (84%) | 524 / 529 (99%) | 67 / 289 (23%) |
| ground | 1 / 450 (0%) | 50 / 50 (100%) | 528 / 529 (100%) | 165 / 289 (57%) |
| ground+empty | 326 / 450 (72%) | 46 / 50 (92%) | 526 / 529 (99%) | 124 / 289 (43%) |
| ground+tight | 0 / 450 (0%) | 49 / 50 (98%) | 527 / 529 (100%) | 136 / 289 (47%) |

## 2. Best score of any returned object (log-odds), Q1 / median / Q3

| set | empty discs | morning:10 boxes | other morning AT boxes | unboxed-site discs |
|---|---|---|---|---|
| untouched | n=450 (335 with object): -8.60 / -6.40 / -4.80 | n=50 (50 with object): -1.75 / -0.61 / 0.82 | n=529 (529 with object): 5.90 / 9.99 / 14.25 | n=289 (173 with object): -3.44 / -2.29 / -0.31 |
| half | n=450 (330 with object): -8.85 / -6.34 / -4.99 | n=50 (50 with object): 1.00 / 2.27 / 3.64 | n=529 (529 with object): 7.61 / 11.79 / 15.67 | n=289 (221 with object): -3.69 / -1.75 / 0.72 |
| half+empty | n=450 (438 with object): -7.21 / -4.53 / -2.13 | n=50 (50 with object): 0.49 / 1.80 / 2.67 | n=529 (529 with object): 6.97 / 11.02 / 14.82 | n=289 (217 with object): -3.60 / -2.04 / 0.47 |
| ground | n=450 (315 with object): -8.23 / -6.09 / -4.64 | n=50 (50 with object): 4.19 / 6.47 / 8.87 | n=529 (529 with object): 11.54 / 15.54 / 19.39 | n=289 (258 with object): -1.11 / 1.49 / 4.65 |
| ground+empty | n=450 (450 with object): -0.71 / 3.98 / 7.47 | n=50 (50 with object): 3.23 / 4.93 / 6.84 | n=529 (529 with object): 9.60 / 13.18 / 16.68 | n=289 (251 with object): -1.89 / -0.04 / 2.67 |
| ground+tight | n=450 (322 with object): -8.60 / -6.13 / -4.72 | n=50 (50 with object): 5.40 / 8.50 / 12.75 | n=529 (529 with object): 11.94 / 17.34 / 22.92 | n=289 (253 with object): -2.13 / 0.62 / 4.09 |

## 3. Morning errors (AP missed / AT missed / answers on no box), and where the no-box answers lie

| set | AP missed / AT missed / no box | no box: in empty disc / in unboxed-site disc / elsewhere | answers |
|---|---|---|---|
| untouched | 19 / 42 / 64 | 0 / 37 / 27 | 629 |
| half | 19 / 11 / 106 | 0 / 76 / 30 | 702 |
| half+empty | 20 / 13 / 138 | 44 / 67 / 27 | 731 |
| ground | 9 / 1 / 191 | 1 / 165 / 25 | 807 |
| ground+empty | 10 / 7 / 485 | 326 / 124 / 35 | 1094 |
| ground+tight | 10 / 3 / 161 | 0 / 136 / 25 | 774 |

For "untouched", "half", "ground" and "ground+tight" the empty discs are not discs of original colour in the image (they are recoloured like the rest of the ground, or untouched like everything); the column counts answers at the same places.

## Deviations / notes

- Empty discs are added to the mask only; the gains q are the P3 ones (computed from the original mask M), not recomputed.
- "ground+tight": box discs 0.40*max(h,w) around the box centre; unboxed-site discs x 0.40/0.55. For non-round or off-centre bodies the kept disc may still include some ground or miss part of the body.
- Frames with fewer than 6 admissible places would get fewer (see counts above); no morning frame has 0 box discs.
- In "ground+tight" the edge of the kept disc lies inside the body, so a colour step remains there (body part recoloured outside the disc); the set removes the ring of original ground, not every colour discontinuity.
- Box counts for morning:10 reproduce the earlier P3 numbers: untouched 22/50, half 43/50, ground 50/50.
- Answers on no box inside both an empty disc and an unboxed-site disc are counted as empty-disc (empty places are >= 3*r0 clear of every disc, so this cannot happen).
- report stage 0 s.
- operator time summed over frames: half+empty 352 s, ground+empty 353 s, ground+tight 352 s (4 processes in parallel).
