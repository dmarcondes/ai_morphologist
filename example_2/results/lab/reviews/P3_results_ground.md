# P3 ground recolouring: the ground takes the olive bodies' colour (thermal untouched)

Script: `reviews/P3_ground.py` (prep / run / report). Outputs cached in `/tmp/P3ground/<set>/`.

## Gains q = o/g (session medians, R/G/B)

| session | frames | with olive box | median g | median o | median q |
|---|---|---|---|---|---|
| morning | 75 | 60 | 130 137 138 | 138 139 115 | 1.077 1.023 0.837 |
| noon | 83 | 70 | 156 152 136 | 159 161 140 | 1.026 1.077 1.040 |
| afternoon | 59 | 40 | 133 135 128 | 130 139 129 | 0.986 1.031 1.004 |

## Baseline reproduction

organiser outputs re-matched: AP missed 90 / AT missed 61 / no box 142; our baseline run: 90 / 61 / 142; frames whose answers differ from the organiser's: 0.

## a. Errors per set (AP missed / AT missed / answers on no box; frames with no answer)

| set | morning | noon | afternoon | pooled | no-answer frames |
|---|---|---|---|---|---|
| baseline | 19 / 42 / 64 | 50 / 2 / 29 | 21 / 17 / 49 | 90 / 61 / 142 | 3 (answers 1754) |
| all | 22 / 54 / 59 | 46 / 2 / 36 | 18 / 17 / 49 | 86 / 73 / 144 | 2 (answers 1748) |
| half | 19 / 11 / 106 | 54 / 3 / 33 | 22 / 19 / 47 | 95 / 33 / 186 | 4 (answers 1821) |
| ground | 9 / 1 / 191 | 35 / 3 / 56 | 18 / 12 / 57 | 62 / 16 / 304 | 2 (answers 1989) |

Totals: 399 AP boxes, 1364 AT boxes.

## b. Boxes found per physical site

| site | class | rel_size | olive ref | n boxes | baseline | all | half | ground |
|---|---|---|---|---|---|---|---|---|
| morning:0 | at_plastic | 1.15 |  | 38 | 38 | 38 | 38 | 38 |
| morning:1 | at_plastic | 0.96 |  | 45 | 45 | 45 | 45 | 45 |
| morning:2 | at_plastic | 1.06 |  | 47 | 46 | 46 | 46 | 47 |
| morning:3 | at_plastic | 0.81 |  | 51 | 51 | 51 | 51 | 51 |
| morning:4 | at_plastic | 0.76 |  | 46 | 46 | 46 | 46 | 46 |
| morning:5 | at_plastic | 0.91 |  | 44 | 44 | 44 | 44 | 44 |
| morning:6 | at_plastic | 0.99 |  | 45 | 41 | 39 | 45 | 45 |
| morning:7 | at_plastic | 0.94 |  | 45 | 44 | 43 | 45 | 45 |
| morning:8 | at_plastic | 1.03 | yes | 52 | 51 | 49 | 52 | 52 |
| morning:9 | at_plastic | 1.22 |  | 52 | 49 | 47 | 50 | 50 |
| morning:10 | at_metal | 0.88 |  | 50 | 22 | 18 | 43 | 50 |
| morning:11 | at_metal | 1.04 | yes | 48 | 46 | 45 | 48 | 48 |
| morning:12 | ap_plastic | 0.52 |  | 15 | 5 | 4 | 5 | 12 |
| morning:16 | ap_metal | 0.35 |  | 4 | 3 | 3 | 3 | 4 |
| morning:18 | ap_metal | 0.43 | yes | 9 | 6 | 4 | 4 | 4 |
| morning:21 | ap_metal | 0.31 |  | 6 | 6 | 6 | 6 | 6 |
| morning:22 | ap_metal | 0.32 |  | 3 | 3 | 3 | 3 | 3 |
| noon:0 | ap_metal | 0.32 |  | 27 | 23 | 23 | 24 | 27 |
| noon:1 | ap_plastic | 0.34 |  | 39 | 24 | 25 | 25 | 27 |
| noon:2 | ap_plastic | 0.27 |  | 30 | 25 | 26 | 26 | 28 |
| noon:3 | ap_plastic | 0.46 | yes | 39 | 36 | 36 | 34 | 36 |
| noon:4 | ap_plastic | 0.55 |  | 39 | 37 | 38 | 37 | 38 |
| noon:5 | at_plastic | 1.00 |  | 36 | 36 | 36 | 36 | 36 |
| noon:6 | at_plastic | 0.83 |  | 41 | 41 | 41 | 41 | 41 |
| noon:7 | at_metal | 1.06 | yes | 50 | 50 | 50 | 50 | 50 |
| noon:8 | at_plastic | 1.09 |  | 47 | 47 | 47 | 47 | 47 |
| noon:9 | at_plastic | 0.92 |  | 42 | 41 | 41 | 40 | 40 |
| noon:10 | at_plastic | 0.80 |  | 41 | 41 | 41 | 41 | 41 |
| noon:11 | at_plastic | 0.81 |  | 39 | 39 | 39 | 39 | 39 |
| noon:12 | at_plastic | 1.03 | yes | 38 | 38 | 38 | 38 | 38 |
| noon:13 | at_plastic | 1.07 | yes | 41 | 40 | 40 | 40 | 40 |
| noon:14 | at_plastic | 1.21 |  | 36 | 36 | 36 | 36 | 36 |
| noon:15 | ap_metal | 0.43 |  | 27 | 13 | 15 | 11 | 18 |
| noon:16 | at_plastic | 1.06 |  | 30 | 30 | 30 | 30 | 30 |
| noon:17 | at_metal | 0.90 |  | 30 | 30 | 30 | 30 | 30 |
| noon:18 | ap_plastic | 0.49 |  | 2 | 0 | 0 | 0 | 0 |
| noon:20 | ap_metal | 0.22 |  | 2 | 0 | 0 | 0 | 0 |
| afternoon:0 | ap_plastic | 0.45 |  | 13 | 12 | 12 | 11 | 12 |
| afternoon:1 | ap_plastic | 0.38 |  | 11 | 10 | 10 | 10 | 10 |
| afternoon:2 | ap_plastic | 0.51 | yes | 20 | 18 | 19 | 18 | 19 |
| afternoon:3 | at_plastic | 0.92 |  | 14 | 12 | 12 | 12 | 14 |
| afternoon:4 | at_plastic | 1.26 |  | 21 | 21 | 21 | 21 | 21 |
| afternoon:5 | at_plastic | 1.08 | yes | 20 | 20 | 20 | 20 | 20 |
| afternoon:6 | at_plastic | 0.76 |  | 20 | 20 | 20 | 20 | 20 |
| afternoon:7 | at_plastic | 0.80 |  | 22 | 22 | 22 | 22 | 22 |
| afternoon:8 | ap_metal | 0.46 |  | 14 | 12 | 12 | 12 | 12 |
| afternoon:9 | at_plastic | 0.99 |  | 28 | 26 | 26 | 26 | 27 |
| afternoon:10 | at_plastic | 0.91 |  | 22 | 20 | 20 | 20 | 21 |
| afternoon:11 | at_plastic | 1.16 |  | 31 | 29 | 29 | 29 | 30 |
| afternoon:12 | at_plastic | 1.01 | yes | 30 | 30 | 30 | 30 | 30 |
| afternoon:13 | at_plastic | 1.07 |  | 31 | 29 | 29 | 29 | 30 |
| afternoon:14 | ap_plastic | 1.02 | yes | 29 | 26 | 26 | 26 | 26 |
| afternoon:15 | at_metal | 0.87 |  | 32 | 31 | 31 | 30 | 30 |
| afternoon:16 | ap_metal | 0.41 |  | 13 | 13 | 13 | 13 | 13 |
| afternoon:17 | ap_plastic | 0.43 |  | 13 | 13 | 13 | 13 | 13 |
| afternoon:18 | ap_plastic | 0.20 |  | 1 | 1 | 1 | 0 | 0 |
| afternoon:19 | ap_plastic | 0.25 |  | 1 | 0 | 0 | 0 | 0 |
| afternoon:20 | ap_metal | 0.24 |  | 7 | 4 | 4 | 4 | 5 |
| (no site, -1) | - | - |  | 94 | 70 | 71 | 70 | 78 |

Totals per session (found / n boxes):

| session | group | n boxes | baseline | all | half | ground |
|---|---|---|---|---|---|---|
| morning | olive reference | 109 | 103 (94%) | 98 (90%) | 104 (95%) | 104 (95%) |
| morning | other AT | 463 | 426 (92%) | 417 (90%) | 453 (98%) | 461 (100%) |
| morning | other AP | 28 | 17 (61%) | 16 (57%) | 17 (61%) | 25 (89%) |
| noon | olive reference | 168 | 164 (98%) | 164 (98%) | 162 (96%) | 164 (98%) |
| noon | other AT | 342 | 341 (100%) | 341 (100%) | 340 (99%) | 340 (99%) |
| noon | other AP | 166 | 122 (73%) | 127 (77%) | 123 (74%) | 138 (83%) |
| afternoon | olive reference | 99 | 94 (95%) | 95 (96%) | 94 (95%) | 95 (96%) |
| afternoon | other AT | 221 | 210 (95%) | 210 (95%) | 209 (95%) | 215 (97%) |
| afternoon | other AP | 73 | 65 (89%) | 65 (89%) | 63 (86%) | 65 (89%) |
| pooled | olive reference | 376 | 361 (96%) | 357 (95%) | 360 (96%) | 363 (97%) |
| pooled | other AT | 1026 | 977 (95%) | 968 (94%) | 1002 (98%) | 1016 (99%) |
| pooled | other AP | 267 | 204 (76%) | 208 (78%) | 203 (76%) | 228 (85%) |

## c. Thermal contrast of olive-reference boxes found in baseline: kept vs lost in "ground"

contrast = |disc(0.4 size) - annulus(0.8..1.3 size)| of tau = sum of lwir channels, at the best integer offset within 6 px, / sd of the same difference at 500 random places whose 1.3-size disc does not overlap M (size = the layout's box size, sqrt of box height x width). Quartiles Q1 / median / Q3.

| session | kept | lost | lost with contrast >= 3 | lost with contrast >= 2 |
|---|---|---|---|---|
| morning | n=100: 8.71 / 12.05 / 16.93 | n=3: 1.16 / 1.57 / 1.89 | 0 | 1 |
| noon | n=163: 2.38 / 4.93 / 8.54 | n=1: 6.62 / 6.62 / 6.62 | 1 | 1 |
| afternoon | n=94: 2.40 / 3.85 / 8.01 | n=0 | 0 | 0 |
| pooled | n=357: 2.87 / 6.32 / 11.66 | n=4: 1.37 / 1.89 / 3.32 | 1 | 2 |

## d. Best in-box object score (log-odds; all objects returned, box enlarged by 2 px) for olive-reference boxes

| session | olive boxes | median baseline | median ground | boxes with no object baseline / ground |
|---|---|---|---|---|
| morning | 109 | 6.13 | 12.21 | 0 / 0 |
| noon | 168 | 13.28 | 12.71 | 0 / 0 |
| afternoon | 99 | 7.74 | 7.81 | 0 / 0 |

## e. Run time and deviations

- baseline: operator time per frame median 6.71 s, max 10.38 s, total 1500 s (4 processes in parallel).
- all: operator time per frame median 5.08 s, max 8.58 s, total 1126 s (4 processes in parallel).
- half: operator time per frame median 4.84 s, max 5.39 s, total 966 s (4 processes in parallel).
- ground: operator time per frame median 3.95 s, max 4.96 s, total 747 s (4 processes in parallel).
- report stage 21 s.
- The operator is imported by file path with importlib (not by putting `operators/final` on sys.path): its file is called `operator.py` and would shadow the standard-library `operator` module; the operator itself loads `model.py` by path. `tools/library` is appended to sys.path (the model does not use it).
- Probable sites 190/191 also appear in `L['sites']` (kind probable_unboxed, rel_size nan); each is used once, radius 0.6*0.35*scale.
- Mask discs for sites are only added in registered frames; frames that are not registered get box discs only.
- Olive colour o uses the union of the 0.35*max(h,w) discs of all olive-site boxes of the frame (one median).
- "Best in-box object" uses all objects the operator returns (also below threshold); boxes with none are counted separately.
- Contrast null places must lie at distance > 1.3*size from M (so the whole annulus avoids M); seed 0.
## Added check (not in the brief): where the extra "ground" false answers are

False answers (on no box) classified by position relative to the body mask M of the frame (computed ad hoc after the report,
same mask as the instrument): inside a disc of an unboxed site/probable site, inside a box disc, within 10 px of M, or far.

| set | session | unboxed-site disc | box disc | <=10 px of M | far |
|---|---|---|---|---|---|
| baseline | morning | 37 | 0 | 6 | 21 |
| baseline | noon | 7 | 0 | 1 | 21 |
| baseline | afternoon | 20 | 0 | 3 | 26 |
| ground | morning | 165 | 0 | 4 | 22 |
| ground | noon | 32 | 0 | 0 | 24 |
| ground | afternoon | 28 | 0 | 3 | 26 |

Almost all of the +162 false answers of "ground" (142 -> 304) lie in the preserved discs of unboxed sites: the instrument leaves
a disc of original-colour ground around every body (radius 0.55*max(h,w) for boxes, 0.6*rel_size*scale for sites), and in the
morning (largest gains, q ~ 1.08/1.02/0.84) these discs are visibly different from the recoloured ground (see the f0020/f0057
panels). The gain in found boxes under "ground" (AT missed 61 -> 16, AP 90 -> 62; morning:10 22 -> 50) is therefore likely
inflated by the same artefact (a colour-discontinuity ring at each true body), and is not evidence of robustness to olive
ground. Whether these unboxed-site answers are real mines (unlabelled) or artefacts cannot be separated with this instrument.
Note also that the arrays render bluish in the morning when shown as RGB (as `P3_view.py` does); the transform is per-channel
and does not depend on channel order, but "olive" was chosen by eye on the lab's rendering.
