# Reviewer M, round 2: the two-view (pair) step of the final operator, measured

Everything is run on the delivered operator `operators/final/` (unmodified), from the lab's front-end cache
`work/r2/gr_x1/<w>.pkl` (no front end recomputed), 38 women, all four images. Outputs in `/tmp/M2/`. Scripts in `reviews/M2/`:

| script | role |
|---|---|
| `r2_run_M2.py` | copy of `work/scripts/r2_run.py`; only change: writes `/tmp/M2/out_<tag>/<w>.pkl` instead of `work/r2/out_<tag>/` |
| `run_partA.sh` | the five Part A runs (3 processes) and their evaluation with `work/scripts/r2_eval.py ... fast` |
| `partA_compare.py` | region-by-region comparison of two runs (match within 2 mm per image), target status, identity check |
| `pair_dump.py` | runs the operator unmodified and records the arguments of `views.pairs` in `answer(..., time=True)` (groups after the time rules, single scores, nipple geometries) and the operator's answers -> `/tmp/M2/pairs/<w>.pkl` |
| `pair_null.py` | own and exchange pair steps, tables of Part B -> `/tmp/M2/pair_null.txt`, `/tmp/M2/pair_null_rows.pkl` |
| `pair_null_shift.py` | rank of the own mean among the 37 cyclic-shift exchange means -> `/tmp/M2/pair_null_shift.txt` |

`work/scripts/r2_eval.py` and `work/lab/evalreg.py` were used as they are: they only read (`work/r2/targets_cache.pkl` exists, so
`evalreg` never writes it); run with `PYTHONDONTWRITEBYTECODE=1`, so no `__pycache__` was written. A `find -newer` over the lab after
the runs shows no file written outside `reviews/M2/`.

Commands (from the lab root, `PYTHONDONTWRITEBYTECODE=1`, 1 thread each):
```
reviews/M2/run_partA.sh        # per woman: python reviews/M2/r2_run_M2.py <tag> x1 <w> opdir=operators/final [override]
                               # then:      python work/scripts/r2_eval.py /tmp/M2/out_<tag> work/r2/out_FINAL fast
python reviews/M2/partA_compare.py work/r2/out_FINAL /tmp/M2/out_M2base
python reviews/M2/partA_compare.py work/r2/out_Fall  /tmp/M2/out_M2allbase
python reviews/M2/partA_compare.py /tmp/M2/out_M2base /tmp/M2/out_M2nopair /tmp/M2/out_M2notol
python reviews/M2/partA_compare.py /tmp/M2/out_M2base /tmp/M2/out_M2many
for w in w01..w38 (xargs -P 3): python reviews/M2/pair_dump.py <w>
python reviews/M2/pair_null.py ; python reviews/M2/pair_null_shift.py
```

## Part A: what the pair step is worth in the final operator

### Sanity check
| run | override | missed / false / women missed / false women | regions on priors | vs lab |
|---|---|---|---|---|
| M2base | none | 5 / 14 / 0 / 2 (w12, w13) | 30 | 0 differences from `work/r2/out_FINAL` (every region, centroid and score) |
| M2allbase | `operator.REGION_THRESHOLD=-9.0` | (5 / 24 / 0 / 5; all candidates) | 42 | 0 differences from `work/r2/out_Fall` |

`out_FINAL` was produced end to end from the images, so the cache reproduces it exactly.

### Switching the pair step off
- **M2nopair**: `operator.E_PAIR=1e-30`. The harness rewrites the `E_PAIR = ...` line in the source before compiling (and asserts
  the value). In `answer()` every pair score then becomes pair score - 30. The single-image threshold is unchanged, because it uses
  `e1 = E_SINGLE` whenever the exam has two images, which is true for all 76 exams.
- **M2notol**: `views.TOL_V=-1.0`, the check. No pair can satisfy `|x_a - x_b| <= -1`, so `views.pairs` returns an empty list
  and by construction no score can come from a pair.
- **Verification**: M2nopair and M2notol are **identical**: every region with its score, plus the calcification lists of all
  152 images (`partA_compare.py`, last line). So no region's score in M2nopair comes from a pair.

### The earlier many-to-one form
- **M2many**: `operator.ONE_TO_ONE=False`. This is the switch in `operator.answer` (K11). With `False`, a group may take part in
  several pairs, and its final score is the max over its partners.

### Counts
| run | missed | false | women missed | false women | regions on priors |
|---|---|---|---|---|---|
| final (one-to-one pairs) | 5 | 14 | 0 | 2 (w12, w13) | 30 |
| pair step off (E_PAIR=1e-30, identical to TOL_V=-1) | 7 | 10 | 1 (w31) | 2 (w12, w13) | 25 |
| many-to-one pairs (ONE_TO_ONE=False) | 5 | 16 | 0 | 2 (w12, w13) | 32 |

### Regions that disappear when the pair step is off (answer regions, final run -> pair step off)
Centroid = (row, col) in px of the drawn region. "In target" = centroid within 2 mm of a target region, the evaluator's criterion.

| image | woman | centroid | final score | in target |
|---|---|---|---|---|
| recent CC | w23 | (1987, 1229) | 1.35 | no (false in final) |
| recent MLO | w23 | (2616, 951) | 1.35 | no (false in final) |
| recent MLO | w12 | (2566, 2646) | 0.63 | no (false in final; w12 has no regions) |
| recent CC | w34 | (2069, 1566) | 3.09 | no (false in final) |
| recent CC | w31 | (1646, 2659) | 0.42 | **yes** (w31's only target on CC) |
| recent MLO | w31 | (2655, 2565) | 0.42 | **yes** (w31's only target on MLO) |
| prior CC | w03 | (1773, 866) | 0.54 | (prior) |
| prior MLO | w09 | (2013, 407) | 1.82 | (prior) |
| prior CC | w14 | (1344, 713) | 1.54 | (prior) |
| prior CC | w23 | (1455, 2663) | 0.85 | (prior) |
| prior MLO | w31 | (918, 2826) | 1.14 | (prior) |

- No region appears when the step is off. The K10 new-body rule could in principle add one, because a pair-lifted region can
  suppress a nearby new body. None appeared.
- Net effect of the step on recent images: +2 target regions found (both w31; this also accounts for woman w31 not being missed),
  +4 false regions (w12 MLO, w23 CC, w23 MLO, w34 CC). w12 is a false woman either way. On priors it adds 5 regions.
- The step also raises the score of 33 regions that answer anyway. These are listed by `/tmp/M2/cmp_nopair.txt`. Examples, final
  -> pair step off:
  - w12 CC recent (1332,2607), 0.63 -> 0.19. Not in target; still answers.
  - target regions of w02, w14, w17, w21, w23, w25, w27, w28 and w34 (MLO 3.09 -> 2.43), and priors of w03, w09, w14, w15, w23,
    w25, w30 and w31.

### Many-to-one vs one-to-one (final run -> ONE_TO_ONE=False)
| change | image | woman | centroid | score | in target |
|---|---|---|---|---|---|
| appears | recent MLO | w25 | (1312, 1206) | 12.38 | no (new false region) |
| appears | recent CC | w34 | (2881, 1642) | 3.08 | no (new false region) |
| appears | prior MLO | w03 | (2538, 620) | 0.18 | (prior) |
| appears | prior MLO | w14 | (2894, 793) | 0.18 | (prior) |
| score | recent MLO | w25 | (2599, 1100) | 1.25 -> 13.77 | yes, but a second answer in an already found target, so counted false in both runs |
| score | recent CC | w25 | (2317, 1072) | 5.32 -> 10.52 | yes |
| score | recent MLO | w25 | (2536, 887) | 5.32 -> 13.86 | yes |
| score | prior CC | w25 | (2649, 1204) | 0.05 -> 1.12 | (prior) |

## Part B: the pair step under its own null, by exchange

### Definitions
- **Groups handed to the pair step.** For each woman and round: the lists `cand[CC]`, `cand[MLO]` that `operator.answer(...,
  time=True)` passes to `views.pairs`. These are recorded by wrapping `views.pairs` and calling through, with the operator
  otherwise untouched.
  - On recent images these lists come after the time rules (registered `unchanged` rule, or frame rules `stable`/`old` where the
    exams do not register).
  - Each group carries its single score a = -log10 NFA and its single final score a - log10(2/E_SINGLE) = a - log10 4.
  - Geometry: `views.geometry` of each image (nipple, sorted nipple distances of the zone).
  - Check: the dumped A list is always the CC image and B the MLO image (coordinates asserted among that image's groups).
  - Group counts: prior CC 25, prior MLO 17, recent CC 29, recent MLO 27. All have a > 0, and 33 have a < log10 4 (single final
    < 0).
- **Pair step.** As `answer()`:
  - `views.pairs(A, gA, B, gB)` (lab function, TOL_V = 20 mm), sorted by decreasing score, greedy one-to-one.
  - Assigned pair passes if pair score - log10(1/E_PAIR) = pair score - log10 2 >= 0.
  - Check: on the 76 own exams this re-implementation gives exactly the operator's final score for all 76 answering groups, and
    no non-answering group answers (K10 new bodies excluded; they are not groups).
- **Synthetic exam X(i, j)** = (CC of woman i, MLO of woman j), same round; X(i, i) = the own exam. Each image keeps its own
  groups (after its own time rules) and its own nipple frame.
- **Pair-only region**: single final < 0, and its assigned pair passes.
- **N_ij** = pair-only regions on CC(i) in X(i, j) + pair-only regions on MLO(i) in X(j, i). These are regions of woman i's
  images only, so they can be stratified by woman i.
  - Own count: N_ii.
  - Exchange: the 37 values j != i for each i (38 x 37 = 1406 per round).
- **Strata.** Women with regions = a target region on CC_recent or MLO_recent (19 women); without regions: 19.
  Inside / outside target = group centroid within 2 mm of a target region (evaluator's criterion; only recent images have
  targets).
- **Spread over j**, reported three ways:
  - (a) the 37 cyclic shifts j = i+s mod 38, each a full exchanged data set; min / median / max of the stratum mean over s;
  - (b) per exam i, the mean over its 37 j; min / max over i;
  - (c) the distribution of N_ij.

### Pair-only regions per exam, own vs exchange
| stratum | n exams | own: mean (total) | exchange: mean over all (i,j) | exchange, cyclic shifts: min / median / max over 37 | exchange, mean over j per i: min / max | N_ij distribution (value:count) | shifts with mean >= own (of 37) |
|---|---|---|---|---|---|---|---|
| (i) priors, all | 38 | 0.132 (5) | 0.043 | 0.000 / 0.026 / 0.158 | 0.000 / 0.297 | 0:1348 1:55 2:3 | 1 |
| (i) priors, women without regions | 19 | 0.000 (0) | 0.034 | 0.000 / 0.053 / 0.158 | 0.000 / 0.216 | 0:679 1:24 | 37 |
| (i) priors, women with regions | 19 | 0.263 (5) | 0.053 | 0.000 / 0.053 / 0.158 | 0.000 / 0.297 | 0:669 1:31 2:3 | 0 |
| (ii) recent, women without regions | 19 | 0.053 (1) | 0.057 | 0.000 / 0.053 / 0.158 | 0.000 / 0.432 | 0:666 1:34 2:3 | 22 |
| (iii) recent, women with regions, all | 19 | 0.263 (5) | 0.064 | 0.000 / 0.053 / 0.263 | 0.000 / 0.541 | 0:665 1:32 2:5 3:1 | 1 |
| (iii) ... inside target regions | 19 | 0.105 (2) | 0.023 | 0.000 / 0.000 / 0.105 | 0.000 / 0.432 | 0:692 1:6 2:5 | 5 |
| (iii) ... outside target regions | 19 | 0.158 (3) | 0.041 | 0.000 / 0.053 / 0.158 | 0.000 / 0.324 | 0:675 1:27 2:1 | 2 |
| recent, all | 38 | 0.158 (6) | 0.060 | 0.000 / 0.053 / 0.184 | 0.000 / 0.541 | 0:1331 1:66 2:8 3:1 | 2 |

Pairs that lift at least one region, per synthetic exam X(i, j):

| round | own: mean over 38 (total) | exchange: mean over 1406 | exchange distribution |
|---|---|---|---|
| prior | 0.132 (5) | 0.036 | 0:1355 1:51 |
| recent | 0.105 (4) | 0.053 | 0:1333 1:71 2:2 |

**Against the allowance.** E_PAIR = 0.5 false pair-regions per exam. The exchange count is 0.043 on priors, 0.057 on recent exams
of women without regions and 0.041 outside target regions on recent exams of women with regions, so it lies within the allowance.
The largest cyclic-shift mean is 0.263 and the largest per-exam mean over j is 0.541 (one recent exam of a woman with regions).

The own counts are also below 0.5: 0.132 on priors, 0.053 for (ii), 0.158 outside targets for (iii). They are higher than the
exchange counts on priors of women with regions (5 own; 0 of 37 shifts reach the own mean) and outside targets on recent exams
(2 of 37 shifts reach it).

### Own-exam pair-only regions
| round | woman | stratum | image | centroid | a | single final | pair score - log10 2 | partner (image, centroid, a) | in target |
|---|---|---|---|---|---|---|---|---|---|
| prior | w03 | regions | CC | (1773, 866) | 0.05 | -0.55 | 0.54 | MLO (2558, 840), 0.74 | - |
| prior | w09 | regions | MLO | (2013, 407) | 0.17 | -0.43 | 1.82 | CC (1091, 276), 2.40 | - |
| prior | w14 | regions | CC | (1344, 713) | 0.19 | -0.41 | 1.54 | MLO (2003, 623), 2.07 | - |
| prior | w23 | regions | CC | (1455, 2663) | 0.31 | -0.29 | 0.85 | MLO (689, 2231), 0.92 | - |
| prior | w31 | regions | MLO | (918, 2826) | 0.08 | -0.52 | 1.14 | CC (3232, 3269), 1.28 | - |
| recent | w12 | no regions | MLO | (2566, 2646) | 0.27 | -0.33 | 0.63 | CC (1332, 2607), 0.80 | no |
| recent | w23 | regions | CC | (1987, 1229) | 0.28 | -0.32 | 1.35 | MLO (2616, 951), 0.52 | no |
| recent | w23 | regions | MLO | (2616, 951) | 0.52 | -0.09 | 1.35 | CC (1987, 1229), 0.28 | no |
| recent | w31 | regions | CC | (1646, 2659) | 0.43 | -0.17 | 0.42 | MLO (2655, 2565), 0.31 | yes |
| recent | w31 | regions | MLO | (2655, 2565) | 0.31 | -0.29 | 0.42 | CC (1646, 2659), 0.43 | yes |
| recent | w34 | regions | CC | (2069, 1566) | 0.59 | -0.01 | 3.09 | MLO (2180, 1460), 3.03 | no |

These are exactly the 11 regions that disappear in Part A, which cross-checks the two parts.

### Paint in the discs, own-exam lifting pairs on (i) priors and (ii) recent exams of women without regions
- Disc = group centroid, radius max(rd, RHO_MIN = 2 mm), where rd = reach of the members from the centroid. This is `draw()`
  without its disjointness and border limits.
- "On paint" = at least one `mc_mask` pixel in the disc.
- Each pair lifts one region.

| round | woman | CC group: centroid, a, painted px / strokes | MLO group: centroid, a, painted px / strokes | groups on paint |
|---|---|---|---|---|
| prior | w03 | (1773, 866), 0.05, 0 / 0 | (2558, 840), 0.74, 0 / 0 | none |
| prior | w09 | (1091, 276), 2.40, 697 / 3 | (2013, 407), 0.17, 529 / 1 | both |
| prior | w14 | (1344, 713), 0.19, 0 / 0 | (2003, 623), 2.07, 0 / 0 | none |
| prior | w23 | (1455, 2663), 0.31, 470 / 3 | (689, 2231), 0.92, 0 / 0 | one (CC) |
| prior | w31 | (3232, 3269), 1.28, 0 / 0 | (918, 2826), 0.08, 0 / 0 | none |
| recent | w12 | (1332, 2607), 0.80, 0 / 0 | (2566, 2646), 0.27, 0 / 0 | none |

| stratum | n pairs | both on paint | one | none |
|---|---|---|---|---|
| (i) priors | 5 | 1 | 1 | 3 |
| (ii) recent, women without regions | 1 | 0 | 0 | 1 |

### Factor f and the share of passing pairs (all candidate pairs in the band, before the one-to-one assignment)
| round | pairing | n pairs | f: min / q10 / median / q90 / max | share f > 0.45 | share f > 0.5 | pairs with a >= 0 and b >= 0 | share passing | min (pair score - log10 2) |
|---|---|---|---|---|---|---|---|---|
| prior | own | 12 | 0.202 / 0.229 / 0.313 / 0.425 / 0.482 | 0.083 (1) | 0 | 12 | 1.000 | 0.176 |
| prior | exchange | 111 | 0.150 / 0.267 / 0.346 / 0.474 / 0.605 | 0.126 | 0.081 (9) | 111 | 1.000 | 0.120 |
| recent | own | 20 | 0.050 / 0.173 / 0.308 / 0.428 / 0.468 | 0.100 (2) | 0 | 20 | 1.000 | 0.418 |
| recent | exchange | 210 | 0.061 / 0.157 / 0.363 / 0.501 / 0.603 | 0.205 | 0.105 (22) | 210 | 1.000 | 0.338 |

- Every group reaching the pair step has a > 0, so "pairs of two groups each with a >= 0" are all pairs.
- All 353 candidate pairs (own and exchange) pass the pair threshold.
- The lab's reason, "f <= 0.45", does not hold for every pair. Own pairs reach f = 0.482 on priors and 0.468 on recent exams, and
  10.5 % of the recent exchange pairs have f > 0.5 (max 0.605).
- These pairs pass anyway because a + b is large enough. The pair score minus log10 2 is increasing in ab = a + b, and at ab = 0
  it equals -log10 f - log10 2. So it is >= 0 for every ab exactly when f <= 0.5. For f > 0.5 it needs ab above a small value,
  which every such pair had.
- In this data, therefore, any two groups (one per view) whose nipple distances differ by at most 20 mm form a passing pair. The
  one-to-one assignment decides which group is paired.

## Caveats
- **Small n.** Part B rests on 98 groups in total and on 11 own pair-only regions (5 prior, 6 recent). Most images hand 0 or 1
  group to the pair step, so most N_ij are 0. The exchange means are averages over 1406 (i, j) per round but involve the same few
  groups repeatedly: they are not independent replicates.
- **Exchange null.** Exchange keeps each image's own groups, time rules, breast zone and nipple frame, and pairs it with another
  woman's view of the same round. It breaks the 3-D correspondence but also mixes breasts of different sizes and shapes, and left
  and right breasts (laterality was not checked). The nipple distance band is computed in each image's own frame, as the operator
  does.
- **Counting.** The allowance E_PAIR is stated per exam for false pair groups. N_ij counts regions (a pair may lift 0, 1 or 2
  regions), and the lifting-pair counts are given as well.
- **Inside/outside target.** Uses the group centroid with the evaluator's 2 mm criterion. On recent exams this is a region-level
  label, not an evaluation of false answers: a second answer inside a found target still counts as false for the evaluator.
- **Paint.** Uses an undrawn disc (no disjointness/border clipping). Any painted pixel counts.
- **Regions not modelled in Part B.** K10 new-body regions are outside the pair step and not counted. In Part A none was
  affected.
- **Differences in r2_eval.py.** Its +/- list matches regions on a 30-px grid and does not show score changes. The full list of
  differences in Part A is from `partA_compare.py` (`/tmp/M2/cmp_nopair.txt`, `/tmp/M2/cmp_many.txt`).
- **Nothing failed.** All 38 x 5 runs and 38 dumps completed, with no operator exceptions in the logs.
