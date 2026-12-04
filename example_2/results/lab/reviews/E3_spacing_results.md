# Reviewer E3 (evidence) -- spacing law, probability of a pattern, prior on the number of mines

Helper of Reviewer E. Every number below is printed by the script named beside it (all in `reviews/`; scratch and
outputs in `/tmp/revE3/spacing/`). Script keys: **V** `E3_spacing_verify.py`, **T** `E3_spacing_tables.py`,
**R** `E3_spacing_random.py`, **LS** `E3_spacing_labseq.py`, **N** `E3_spacing_null.py`, **NC** `E3_spacing_nullcounts.py`,
**PE** `E3_spacing_person.py`, **PR** `E3_spacing_prior.py`, **C** `E3_spacing_composites.py`; lab copies **LG**
`E3_spacing_labcopy_gate_tests.py` (= work/r3/final/gate_tests.py, output to /tmp, 3 processes) and **LC**
`E3_spacing_labcopy_r3_composites.py` (= work/r3/r3_composites.py, same changes). Shared helpers and my evaluator
(written from PROBLEM.md: Euclidean distance <= 2 px to the inclusive box, one-to-one, highest score served first):
`E3_spacing_lib.py`. The delivered `operators/final/model.py` is loaded by path; nothing in the lab was modified.

## Discrepancies with the report (first)

1. **Random anchors (R6 b, "+16 ± 4.5")**: the lab's number is one draw (seed 1) of its randomisation, and the
   ± 4.5 is the frame bootstrap, not the spread over draws. I reproduce seed 1 exactly (122 / 99 / 123, +16; **LS**),
   but over 20 seeds the cost is **+4.8 ± 4.5** (sd over seeds; range −1 to +16): seed 1 is the *largest* of 20 (**LS**).
   My own version (only the main group replaced by n hard-core uniform points) gives **−1.2 ± 5.0** over 5 seeds (**R**).
   So on dev a patternless anchor set costs about +5 on average, not +16: the single draw the report quotes is the largest of 20.
2. **"P1 mean 0.64" and "0.21"** are means over all 217 frames with P1 = 0 where no main group exists. Over the 189 frames
   that have a main group the dev mean is **0.733** (median 0.889) (**V**); random anchors 0.24 (own) / 0.26 (lab-like) (**R**).
   "P1 > ½ in 139" is exact (**V**).
3. **The 5% test on dev** passes in **115** of 189 frames under the delivered operator's anchors (**NC**); report §4.10/§7 say
   117 (the lab's final3 table shows 116 under its own anchors, **LG**). Minor.
4. **"Frames from above about 25 m (21)"**: with the definition "median AT box half-size < 6.5 px" there are **14** frames
   (f0184–f0197) (**PR**); the 21 of §8.1 use the layout's predicted scale (adds f0050–f0055, f0183, half-sizes 6.7–7.6 px),
   and the composites table of §6.4 uses a third definition giving **20** frames (**C**, **LC**). Three definitions, three counts.
5. **The Gamma comparison in §6.4/§4.8 (388 mine-free answers; few-mine 26/20/168)** is from the earlier ref3 configuration.
   With the delivered model and only `mines` swapped to Gamma(6.16, 0.534): mine-free **332 answers in 93 frames**, few-mine
   **28 / 22 / 158** (recall 0.82/0.87/0.89, 9 frames without an answer) (**C**); on dev **87 / 55 / 147 vs 90 / 61 / 142,
   −4 ± 8.3** (paired block bootstrap; **PR**) -- the exponential prior is not better on dev, indistinguishable.
6. **§8.1(e) "the reason is the prior with its mode at zero"**: true for part of the group only. On the lab's 21 frames the
   Gamma prior recovers 4 AT boxes (18 → 14 missed) at +10 answers on no box (19 → 29): errors 42 → 48; on f0164/f0191/f0195
   it turns 2 / 5 / 0 into 1 / 3 / 5 (**PR**). In f0195 the best object is not on a box under either prior (**PR**).
7. **The person under the test** (§7 R6 d, −17.2) used the laws estimated with the test (config final3). With the delivered
   laws and P1 = 1 the person would be −10.64; the cap of the evidence (−30) is not what refuses it (raw evidence −23.46) (**PE**).
8. **False patterns are not rare for clustered clutter**: tight clusters of non-overlapping points (σ = 20 px) get P1 > ½ in
   62–69% of sets and pass the 5% test in 45–55% (**N**). The null (uniform over the frame) does not cover them. Neither form
   guards against that.

Everything else checked matches the report exactly (below).

## 0. Reproduction of the delivered run

| check | result | script |
|---|---|---|
| `model.infer(T, names, (512,640), PARAMS)` on cache **fin2** vs `organiser_runs/round_3/outputs` | 217 of 217 frames bitwise identical | V |
| the same on cache **fin3** | 217 of 217 bitwise identical; fin2 and fin3 tables differ in 0 frames | V |
| my evaluator on these outputs | 90 / 61 / 142 (morning 19/42/64, noon 50/2/29, afternoon 21/17/49) = organiser summary 90/61/142 = lab evaluator | V |
| lab's gate_tests on copies (final3, final5, fin2) | output identical to `work/r3/tables/gate_tests_final3__final5.txt` (diff) | LG |
| lab's r3_composites on copies (final5, fin2) | output identical to `work/r3/tables/r3_composites_final5.txt` (diff) | LC |

All later runs use fin3 (= organiser outputs) with the delivered PARAMS unless stated.

## 1. Probability of a pattern on the 217 dev frames (V, T)

Main group in **189** of 217 frames; the other 28 all have fewer than 4 anchors. P1 > ½ in **139**; mean P1 **0.733** over the
189 (median 0.889); **0.639** over 217 with P1 = 0 for no group (the report's "0.64"). Histogram of P1 (189 frames), bins
0–.1–.25–.5–.75–.9–.99–1: 1 / 22 / 27 / 22 / 27 / 33 / 57 (57 frames at or near the cap 400/401 = 0.9975).

| session | frames | main group | P1 > ½ | mean P1 | median | q10 | q90 | median n | median cv | median d0 (px) |
|---|---|---|---|---|---|---|---|---|---|---|
| morning | 75 | 71 | 63 | 0.845 | 0.988 | 0.484 | 0.998 | 8 | 0.117 | 77.5 |
| noon | 83 | 71 | 42 | 0.640 | 0.762 | 0.154 | 0.998 | 9 | 0.249 | 67.2 |
| afternoon | 59 | 47 | 34 | 0.706 | 0.807 | 0.315 | 0.991 | 7 | 0.212 | 82.2 |

By size: n < 6: 34 frames, P1 > ½ in 23, mean 0.674; n ≥ 6: 155 frames, 116, mean 0.746 (V). The 5% test passes in 115
of the 189; every frame that passes it has P1 > ½; 24 frames have P1 > ½ and fail the test (NC). Mean ln(1 − P1) on dev
−2.83 (morning −3.76, noon −2.42, afternoon −2.04) (N).

Per-frame table (anchors = objects with sensor log-odds ≥ 0; h = 2 × median radius of the group = the operator's hard core):
see the appendix (T).

## 2. Anchors without a pattern (R6 b)

**Lab's script on copies (LG)**: identical to the lab table: final5, random anchors 122 / 99 / 123 (344) vs no law
116 / 98 / 114 (328); P(pattern) mean 0.21 (over 217), > ½ in 20 frames; "random anchors against no law +16 ± 4.5";
true positions 90 / 61 / 142; with the test (final3) random anchors 118 / 100 / 116, +5 ± 2.6.

**The lab's randomisation, re-implemented on the delivered model (LS)** (all anchors L ≥ 0 moved, 500 tries each, one generator
over the frames in order, objects in sensor order): seed 1 = **122 / 99 / 123 (+16)**, exactly the lab's. Twenty seeds:

| seeds | AP | AT | no box | sum − no law | P1 mean (217) | frames P1 > ½ |
|---|---|---|---|---|---|---|
| 1–5 | 118.0 ± 3.3 | 97.4 ± 1.5 | 121.0 ± 1.9 | +8.4 ± 6.1 (−1 … +16) | 0.232 ± 0.011 | 26.2 ± 5.4 |
| 1–20 | 117.1 ± 2.4 | 96.9 ± 1.7 | 118.8 ± 3.1 | **+4.8 ± 4.5** (−1 … +16) | 0.227 ± 0.015 | 24.9 ± 5.6 |

**My own version (R)**: in each of the 189 frames the n main-group anchors are replaced, for the law only, by n uniform points with
the operator's hard core h (sequential rejection, the null of `null_lncv`); P1, d0 and the spacing evidence recomputed; the
growth loop unchanged; answers scored at their true positions. Check: the same loop at the true positions equals
`model.spacing` to 0.0 in all 189 frames (R). Five seeds (mean ± sd over seeds):

| | AP | AT | no box | sum | − no law | admitted / removed | P1 mean (189 / 217) | P1 > ½ | mean ln(1−P1) |
|---|---|---|---|---|---|---|---|---|---|
| no law | 116 | 98 | 114 | 328 | | | | | |
| law, true positions | 90 | 61 | 142 | 293 | −35 (LG) | 123 / 32 | 0.733 / 0.639 | 139 | |
| own, random main group | 115.4 ± 2.3 | 97.8 ± 2.2 | 113.6 ± 4.9 | 326.8 ± 5.0 | **−1.2 ± 5.0** | 11.0 / 10.6 | 0.24 / 0.21 | 20.0 ± 3.8 | −0.38 ± 0.06 |
| lab-like, per-frame seeds | 116.0 ± 1.9 | 97.2 ± 2.7 | 117.0 ± 5.7 | 330.2 ± 5.0 | +2.2 ± 5.0 | 14.4 / 10.6 | 0.26 / 0.22 | 21.6 ± 2.5 | −0.40 ± 0.04 |

Sums by session (own): morning 151.8 ± 1.9, noon 94.4 ± 3.4, afternoon 80.6 ± 2.1 (no law: morning 22/77/56, noon 62/2/29,
afternoon 32/19/29) (R).
**Reading**: with patternless anchors the law is close to inert (P1 ≈ 0.2, at most ~0.4 nats taken on average) and the count
is that of no law within one sd. The reported +16 is the worst of 20 draws.

## 3. P1 on point sets that are not regular (N, NC)

Hard cores h drawn from the 189 dev main groups (median 15.3 px, range 6.2–46.6). *raw* = P1 of all n points (exactly the null
of `pattern_probability`); *pipeline* = the points as anchors, main group formed by `_main_group`, P1 of the group.
"5% test" = cv below the 5% quantile of the lab's `null_cv` (work/r3/model.py, same simulation).

| point sets | sets | P1 > ½ | mean P1 | mean ln(1−P1) | min ln(1−P1) | P1 > 0.9 | 5% test passes |
|---|---|---|---|---|---|---|---|
| (i) uniform hard-core, raw, n = 4..20 | 17000 | **0.093** (1585) | 0.212 | −0.33 | −5.99 | 0.020 | **0.054** (918) |
|   n = 4–5 | 2000 | 0.149 | 0.305 | −0.51 | −5.99 | 0.037 | 0.056 |
|   n = 6–20 | 15000 | 0.086 | 0.200 | −0.30 | −5.99 | 0.018 | 0.054 |
|   n = 4 / 10 / 20 | 1000 each | 0.179 / 0.096 / 0.048 | 0.346 / 0.213 / 0.155 | −0.56 / −0.34 / −0.21 | | | 0.049 / 0.050 / 0.051 |
| (i) uniform, pipeline | 16396 | **0.117** | 0.245 | −0.39 | −5.99 | 0.026 | 0.065 |
| (ii) 2 clusters, σ = 20 px | 4271 | **0.691** | 0.703 | −2.56 | −5.99 | 0.430 | 0.547 |
| (ii) 2 clusters, σ = 40 px | 4415 | 0.364 | 0.449 | −1.09 | −5.99 | 0.145 | 0.242 |
| (ii) 2 clusters, σ = 80 px | 4773 | 0.156 | 0.284 | −0.49 | −5.99 | 0.037 | 0.089 |
| (ii) 3 clusters, σ = 20 px | 3913 | **0.624** | 0.642 | −2.08 | −5.99 | 0.337 | 0.448 |
| (ii) 3 clusters, σ = 40 px | 4328 | 0.299 | 0.399 | −0.86 | −5.99 | 0.099 | 0.180 |
| (ii) 3 clusters, σ = 80 px | 4758 | 0.149 | 0.275 | −0.47 | −5.99 | 0.034 | 0.085 |
| (ii) all clustered | 26458 | 0.369 | 0.449 | −1.22 | −5.99 | 0.173 | 0.256 |
| (iii) own anchors, mine-free composites (fin2_minefree) | 11 of 217 frames with a group | 0.091 (1: f0020, n = 4, cv 0.030, P1 0.944) | 0.218 | −0.41 | −2.88 | 0.091 | 0.091 (1) |
| (iii) own anchors, few-mine composites (fin2_fewmine) | 21 of 194 | 0.143 (3: f0029, f0059, f0060) | 0.337 | −0.48 | −1.64 | 0 | 0.095 (2) |
| dev (fin3), for reference | 189 of 217 | 0.735 (139) | 0.733 | −2.83 | −5.99 | 0.476 | 0.608 (115) |

Clustered sets within σ = 20 px: P1 > ½ in 45% (n 4–7), 68% (8–13), 80% (14–20) for 2 clusters (N). 44 of the 17000 uniform
sets reach the LR cap (P1 = 0.9975, ln(1 − P1) = −5.99) (NC).

**False-pattern rate.** Against the null it was built for (uniform, hard core) P1 > ½ in **9.3%** of sets (raw; 11.7% after
the operator's main-group selection), against 5.4% (6.5%) for the dropped test; the mean P1 is 0.21 (0.25), so the law
takes on average 0.33 (0.39) nats from an answered object, at most 5.99. The Bayesian form trades a false-pattern rate about
twice the test's for power (dev: 139 vs 115 frames). On the operator's own patternless anchors (mine-free composites) the law
is almost never engaged: a main group exists in only 11 frames, P1 > ½ in 1. The weak point is **clustered** clutter: a tight
cluster of non-overlapping objects is locally regular, and both the posterior (62–69%) and the test (45–55%) call it a
pattern; there the mean cost to an answered object is 2–2.6 nats.

## 4. The person of f0043 (PE)

Object at y 30, x 482 (r 11.9 px), 412.7 px from the nearest of the frame's 5 boxes. **Sensor log-odds +12.82, final +9.71,
P1 0.955**: reproduced. It is the frame's strongest object by sensors (rank 1 of 721; rank 2 after the law). Frame: 8
anchors, main group n = 6 (the person is not in it), cv 0.0833, d0 46.0 px, h 15.3 px; ln cv −2.485 against the pattern law
N(−1.707, 0.599) and the null N(−0.894, 0.565): LR 21.4 (below the cap) → P1 0.955; ln(1 − P1) = −3.11, and the law takes
exactly that (−3.11): the bound of Proposition 9 binds. Its nearest anchor is 425.6 px = 9.24 d0 away; raw spacing evidence
−23.46. **The 5% test**: cv 0.0833 < 5% quantile of the null 0.1428 → passes, so the law applies with P1 = 1 and the person
gets 12.82 − 23.46 = **−10.64** with the delivered laws (the report's −17.18 is with the final3 laws; LG reproduces −17.18).
f0043 errors (AP/AT/no box): no law 0/0/3, delivered 0/0/2, with the test 0/0/1. The other answer on no box (y 510, x 268,
sensor 5.66, final 7.48) is raised by the law in both forms.

## 5. The prior on the number of mines (PR)

Delivered `mines` = Gamma(1, 0.0867) (exponential, mean 11.5) at both levels; alternative = Gamma(6.16, 0.534) (cfg_ref3,
candidate and object level) put into `PARAMS['mines']`, every other constant as delivered (the lab's ref3 had re-estimated
priors around it).

**(a) The three frames without an answer** (all afternoon):

| frame | boxes (class, half-size px) | prior | cand. λ (μ = λ/c) | object μ | answers | errors | top objects (final log-odds; on box?) | best object on each box (final, rank) |
|---|---|---|---|---|---|---|---|---|
| f0164 | ap_metal 3.5 [217 429 222 436]; ap_metal 3.7 [162 88 168 95] | exp | 0.494 (0.142) | 0.521 | 0 | 2/0/0 | −0.59 ON box 0; −4.41, −4.82, −5.10, −5.31 off | box 0: −0.59, rank 1/711; box 1: −5.63, rank 7 |
| | | Gamma | 16.368 (4.703) | 6.240 | 1 | 1/0/0 | 2.75 ON box 0; −1.47, −2.05, −2.42, −2.68 off | box 0: 2.75, 1/729; box 1: −3.04, 7 |
| f0191 | at_plastic 5.2 [58 300 67 310]; at_plastic 5.0 [0 305 9 314] (border) | exp | 0.002 (0.001) | 0.001 | 0 | 0/2/0 | −7.72 ON box 0; −10.07, −10.94, −11.51, −11.71 off | box 0: −7.72, 1/742; box 1: −12.02, 7 |
| | | Gamma | 16.579 (4.764) | 6.841 | 2 | 0/1/1 | 3.55 ON box 0; 0.50 off (392 px), −1.57, −2.04, −2.25 off | box 0: 3.55, 1/855; box 1: −2.78, 8 |
| f0195 | at_plastic 4.5 [56 390 63 399]; 3.5 [5 394 11 400]; 3.9 [0 433 5 442] (border) | exp | 0.002 (0.000) | 0.001 | 0 | 0/3/0 | −9.08 **off** (374 px); −9.20 ON box 0; −10.10, −10.55, −10.96 off | box 0: −9.20, 2/705; box 1: −11.01, 6; box 2: −12.71, 18 |
| | | Gamma | 18.182 (5.225) | 9.824 | 5 | 0/2/4 | 3.05 off; 2.83 ON box 0; 1.62, 1.00, 0.42 off | box 0: 2.83, 2/893; box 1: −0.63, 7; box 2: −2.03, 13 |

The best object is on a box in f0164 and f0191, not in f0195 (second). Under the exponential prior the candidate fit collapses
to μ ≈ 0.001 in f0191 and f0195: "no mines" is the MAP. Sum over the three frames: exp 2 / 5 / 0 (7 errors, 7 boxes), Gamma
1 / 3 / 5 (9).

**(b) Frames from above about 25 m.** Median AT box half-size (√ of the inclusive box area / 2) < 6.5 px: **14 frames**,
f0184 (5.9) f0185 (6.0) f0186 (6.3) f0187 (6.0) f0188 (6.0) f0189 (6.1) f0190 (5.5) f0191 (5.1) f0192 (5.0) f0193 (4.6)
f0194 (5.0) f0195 (3.9) f0196 (3.5) f0197 (4.4). The lab's 21 (error_groups.py, layout scale < 13 px) add f0050–f0055
(6.7–7.6) and f0183 (7.2).

| frame set | boxes | exp, sensors | exp, final | Gamma, sensors | Gamma, final | frames without answer exp / Gamma |
|---|---|---|---|---|---|---|
| 3 no-answer frames | 7 | 2 / 5 / 0 | 2 / 5 / 0 | 1 / 3 / 5 | 1 / 3 / 5 | 3 / 0 |
| 14 frames (my definition) | 92 | 12 / 14 / 8 | 5 / 13 / 15 (33) | 12 / 10 / 17 | 5 / 9 / 25 (39) | 2 / 0 |
| 21 frames (lab's list) | 168 | 12 / 35 / 9 | 5 / 18 / 19 (42) | 12 / 31 / 18 | 5 / 14 / 29 (48) | 2 / 0 |
| all 217 | 1763 | 116 / 98 / 114 | 90 / 61 / 142 (293) | 112 / 95 / 119 | 87 / 55 / 147 (289) | 3 / 0 |

All 217 by session, Gamma final: morning 18/40/61, noon 52/2/27, afternoon 17/13/59 (exp: 19/42/64, 50/2/29, 21/17/49).
Gamma − exponential (final, 217 frames, paired block bootstrap): sum **−4 ± 8.3**, AP −3 ± 3.7, AT −6 ± 4.2, no box +5 ± 10.2.
Per frame (exp vs Gamma, final), of the 21 frames the prior changes only f0190 (one more answer on no box), f0191, f0192 (+2 on no box), f0194
(0/4/0 → 0/2/2), f0195; the 7 frames f0050–f0055, f0183 are unchanged (object μ 10.8–14.1 under both).

## 6. Composites (§6.4)

Lab script on copies (LC): identical to `r3_composites_final5.txt`. My evaluator on the delivered model (C):

| set | prior | result |
|---|---|---|
| mine-free (217 frames, 0 boxes) | exp | **146 answers in 31 frames** (0.67 per frame); per frame morning **1.64**, noon **0.02**, afternoon **0.36**; above 25 m (20 frames by the composites definition) 0.15, below 0.73; sensors only 143; main group in 11 frames |
| few-mine (194 frames; 93 AP, 293 AT boxes) | exp | **32 / 31 / 99**; recall 1: 0.75, 2: 0.83, 3: 0.87; 17 frames without an answer |
| mine-free | Gamma(6.16, 0.534) | 332 answers in 93 frames (1.53 per frame); morning 3.21, noon 0.47, afternoon 0.88; above 25 m 0.50; main group in 20 frames |
| few-mine | Gamma | 28 / 22 / 158; recall 0.82 / 0.87 / 0.89; 9 frames without an answer |

Lab table (LC), reproduced: prior at half weight 155 answers, double 129; few-mine half 32/30/110, double 33/31/83; split of the
146: 42 on unboxed mines, 5 on covered boxes, 83 on no mine, 16 unregistered. All of §6.4's composite numbers for the
delivered operator are exact; its Gamma numbers (388; 26/20/168) belong to ref3, not to the delivered model with the Gamma
prior (332; 28/22/158).

## Appendix: per-frame table of task 1 (T)

| frame | session | anchors | main | n | cv | d0 | h | P1 |
|---|---|---|---|---|---|---|---|---|
| f0001 | morn | 4 | y | 4 | 0.061 | 132.6 | 33.5 | 0.763 |
| f0002 | morn | 4 | y | 4 | 0.057 | 132.7 | 29.8 | 0.822 |
| f0003 | morn | 3 | - |  |  |  |  |  |
| f0004 | morn | 3 | - |  |  |  |  |  |
| f0005 | morn | 4 | y | 4 | 0.047 | 143.4 | 33.5 | 0.836 |
| f0006 | morn | 9 | y | 9 | 0.417 | 121.0 | 19.1 | 0.190 |
| f0007 | morn | 7 | y | 7 | 0.395 | 167.4 | 37.3 | 0.239 |
| f0008 | morn | 4 | y | 4 | 0.612 | 109.2 | 37.3 | 0.205 |
| f0009 | morn | 4 | y | 4 | 0.119 | 183.9 | 37.3 | 0.548 |
| f0010 | morn | 1 | - |  |  |  |  |  |
| f0011 | morn | 4 | y | 4 | 0.035 | 65.7 | 19.1 | 0.949 |
| f0012 | morn | 2 | - |  |  |  |  |  |
| f0013 | morn | 5 | y | 5 | 0.023 | 75.2 | 23.8 | 0.998 |
| f0014 | morn | 7 | y | 7 | 0.286 | 77.1 | 19.1 | 0.484 |
| f0015 | morn | 6 | y | 6 | 0.126 | 82.1 | 17.2 | 0.903 |
| f0016 | morn | 10 | y | 10 | 0.063 | 79.2 | 15.3 | 0.998 |
| f0017 | morn | 8 | y | 8 | 0.136 | 80.7 | 15.3 | 0.989 |
| f0018 | morn | 9 | y | 9 | 0.125 | 84.3 | 19.1 | 0.998 |
| f0019 | morn | 9 | y | 9 | 0.134 | 85.4 | 19.1 | 0.998 |
| f0020 | morn | 12 | y | 12 | 0.196 | 84.3 | 19.1 | 0.971 |
| f0021 | morn | 11 | y | 11 | 0.098 | 87.2 | 19.1 | 0.998 |
| f0022 | morn | 5 | y | 5 | 0.035 | 102.3 | 19.1 | 0.998 |
| f0023 | morn | 12 | y | 12 | 0.250 | 84.7 | 19.1 | 0.803 |
| f0024 | morn | 4 | y | 4 | 0.012 | 107.2 | 21.5 | 0.989 |
| f0025 | morn | 4 | y | 4 | 0.012 | 105.5 | 19.1 | 0.998 |
| f0026 | morn | 6 | y | 6 | 0.085 | 105.4 | 19.1 | 0.985 |
| f0027 | morn | 4 | y | 4 | 0.016 | 102.7 | 19.1 | 0.995 |
| f0028 | morn | 4 | y | 4 | 0.133 | 111.8 | 19.1 | 0.540 |
| f0029 | morn | 5 | y | 5 | 0.069 | 103.4 | 19.1 | 0.968 |
| f0030 | morn | 14 | y | 14 | 0.154 | 91.3 | 19.1 | 0.998 |
| f0031 | morn | 8 | y | 8 | 0.063 | 92.6 | 17.2 | 0.998 |
| f0032 | morn | 8 | y | 8 | 0.272 | 80.2 | 19.1 | 0.545 |
| f0033 | morn | 5 | y | 5 | 0.150 | 59.5 | 15.3 | 0.631 |
| f0034 | morn | 9 | y | 9 | 0.333 | 63.3 | 15.3 | 0.371 |
| f0035 | morn | 10 | y | 10 | 0.092 | 63.7 | 15.3 | 0.998 |
| f0036 | morn | 11 | y | 10 | 0.105 | 65.6 | 15.3 | 0.998 |
| f0037 | morn | 11 | y | 11 | 0.146 | 67.1 | 15.3 | 0.997 |
| f0038 | morn | 10 | y | 10 | 0.126 | 65.1 | 15.3 | 0.997 |
| f0039 | morn | 7 | y | 7 | 0.041 | 61.2 | 15.3 | 0.998 |
| f0040 | morn | 10 | y | 10 | 0.256 | 61.8 | 15.3 | 0.678 |
| f0041 | morn | 11 | y | 11 | 0.076 | 58.2 | 15.3 | 0.998 |
| f0042 | morn | 8 | y | 8 | 0.086 | 56.7 | 15.3 | 0.998 |
| f0043 | morn | 8 | y | 6 | 0.083 | 46.0 | 15.3 | 0.955 |
| f0044 | morn | 5 | y | 5 | 0.089 | 50.0 | 9.8 | 0.905 |
| f0045 | morn | 10 | y | 10 | 0.093 | 53.3 | 15.3 | 0.998 |
| f0046 | morn | 11 | y | 10 | 0.095 | 55.2 | 15.3 | 0.998 |
| f0047 | morn | 11 | y | 10 | 0.100 | 55.6 | 13.7 | 0.998 |
| f0048 | morn | 10 | y | 10 | 0.092 | 56.7 | 13.7 | 0.998 |
| f0049 | morn | 10 | y | 10 | 0.129 | 56.0 | 15.3 | 0.997 |
| f0050 | morn | 8 | y | 8 | 0.193 | 47.8 | 9.8 | 0.875 |
| f0051 | morn | 8 | y | 8 | 0.190 | 46.8 | 9.8 | 0.886 |
| f0052 | morn | 8 | y | 8 | 0.189 | 46.8 | 9.8 | 0.889 |
| f0053 | morn | 9 | y | 9 | 0.063 | 45.2 | 9.8 | 0.998 |
| f0054 | morn | 8 | y | 8 | 0.188 | 47.1 | 9.8 | 0.893 |
| f0055 | morn | 8 | y | 8 | 0.192 | 47.0 | 9.8 | 0.879 |
| f0056 | morn | 13 | y | 13 | 0.101 | 82.6 | 19.1 | 0.998 |
| f0057 | morn | 13 | y | 13 | 0.231 | 83.2 | 19.1 | 0.929 |
| f0058 | morn | 9 | y | 9 | 0.091 | 104.7 | 19.1 | 0.998 |
| f0059 | morn | 10 | y | 10 | 0.117 | 100.1 | 19.1 | 0.998 |
| f0060 | morn | 7 | y | 7 | 0.258 | 89.4 | 19.1 | 0.582 |
| f0061 | morn | 11 | y | 10 | 0.102 | 62.6 | 15.3 | 0.998 |
| f0062 | morn | 10 | y | 10 | 0.086 | 69.0 | 15.3 | 0.998 |
| f0063 | morn | 7 | y | 7 | 0.124 | 77.5 | 15.3 | 0.988 |
| f0064 | morn | 4 | y | 4 | 0.007 | 75.7 | 15.3 | 0.997 |
| f0065 | morn | 9 | y | 9 | 0.108 | 65.6 | 15.3 | 0.998 |
| f0066 | morn | 10 | y | 10 | 0.085 | 53.8 | 12.2 | 0.998 |
| f0067 | morn | 13 | y | 11 | 0.117 | 50.6 | 15.3 | 0.998 |
| f0068 | morn | 11 | y | 10 | 0.099 | 54.2 | 12.2 | 0.998 |
| f0069 | morn | 9 | y | 9 | 0.273 | 50.4 | 15.3 | 0.605 |
| f0070 | morn | 8 | y | 8 | 0.188 | 57.2 | 12.2 | 0.920 |
| f0071 | morn | 6 | y | 6 | 0.169 | 128.3 | 24.4 | 0.784 |
| f0072 | morn | 9 | y | 9 | 0.422 | 118.0 | 19.1 | 0.184 |
| f0073 | morn | 8 | y | 8 | 0.401 | 138.8 | 24.4 | 0.226 |
| f0074 | morn | 6 | y | 6 | 0.084 | 166.5 | 37.3 | 0.944 |
| f0075 | morn | 4 | y | 4 | 0.571 | 106.2 | 33.5 | 0.214 |
| f0076 | noon | 8 | y | 8 | 0.064 | 120.2 | 29.8 | 0.998 |
| f0077 | noon | 9 | y | 9 | 0.136 | 133.9 | 29.8 | 0.990 |
| f0078 | noon | 9 | y | 9 | 0.477 | 113.9 | 29.8 | 0.146 |
| f0079 | noon | 7 | y | 7 | 0.279 | 155.0 | 37.3 | 0.443 |
| f0080 | noon | 10 | y | 10 | 0.444 | 76.4 | 17.2 | 0.161 |
| f0081 | noon | 10 | y | 10 | 0.459 | 76.4 | 17.2 | 0.148 |
| f0082 | noon | 1 | - |  |  |  |  |  |
| f0083 | noon | 1 | - |  |  |  |  |  |
| f0084 | noon | 2 | - |  |  |  |  |  |
| f0085 | noon | 1 | - |  |  |  |  |  |
| f0086 | noon | 9 | y | 9 | 0.360 | 92.8 | 19.1 | 0.295 |
| f0087 | noon | 8 | y | 8 | 0.298 | 121.7 | 17.2 | 0.510 |
| f0088 | noon | 8 | y | 8 | 0.285 | 135.5 | 37.3 | 0.419 |
| f0089 | noon | 4 | y | 4 | 0.064 | 146.2 | 37.3 | 0.762 |
| f0090 | noon | 2 | - |  |  |  |  |  |
| f0091 | noon | 3 | - |  |  |  |  |  |
| f0092 | noon | 6 | y | 6 | 0.114 | 195.0 | 46.6 | 0.892 |
| f0093 | noon | 6 | y | 6 | 0.091 | 189.6 | 37.3 | 0.930 |
| f0094 | noon | 9 | y | 9 | 0.265 | 125.4 | 29.8 | 0.583 |
| f0095 | noon | 8 | y | 8 | 0.454 | 78.0 | 15.3 | 0.171 |
| f0096 | noon | 5 | y | 5 | 0.456 | 150.6 | 12.2 | 0.155 |
| f0097 | noon | 5 | y | 5 | 0.469 | 164.5 | 15.3 | 0.151 |
| f0098 | noon | 1 | - |  |  |  |  |  |
| f0099 | noon | 2 | - |  |  |  |  |  |
| f0100 | noon | 9 | y | 9 | 0.358 | 67.2 | 15.3 | 0.306 |
| f0101 | noon | 9 | y | 9 | 0.344 | 56.0 | 12.2 | 0.349 |
| f0102 | noon | 10 | y | 10 | 0.469 | 62.5 | 11.0 | 0.136 |
| f0103 | noon | 9 | y | 9 | 0.338 | 55.6 | 12.2 | 0.364 |
| f0104 | noon | 10 | y | 10 | 0.433 | 64.5 | 12.5 | 0.176 |
| f0105 | noon | 12 | y | 12 | 0.307 | 77.0 | 19.1 | 0.501 |
| f0106 | noon | 11 | y | 11 | 0.138 | 88.3 | 23.8 | 0.998 |
| f0107 | noon | 9 | y | 9 | 0.368 | 87.5 | 19.1 | 0.276 |
| f0108 | noon | 4 | y | 4 | 0.019 | 89.5 | 23.8 | 0.971 |
| f0109 | noon | 6 | y | 6 | 0.062 | 92.9 | 23.8 | 0.992 |
| f0110 | noon | 5 | y | 5 | 0.123 | 75.3 | 19.1 | 0.742 |
| f0111 | noon | 6 | y | 6 | 0.070 | 87.5 | 23.8 | 0.988 |
| f0112 | noon | 5 | y | 5 | 0.065 | 86.5 | 23.8 | 0.967 |
| f0113 | noon | 12 | y | 12 | 0.478 | 66.6 | 12.5 | 0.115 |
| f0114 | noon | 9 | y | 9 | 0.342 | 63.7 | 15.3 | 0.346 |
| f0115 | noon | 9 | y | 9 | 0.332 | 68.5 | 15.3 | 0.375 |
| f0116 | noon | 10 | y | 10 | 0.434 | 75.4 | 13.7 | 0.186 |
| f0117 | noon | 11 | y | 11 | 0.399 | 61.0 | 15.3 | 0.224 |
| f0118 | noon | 12 | y | 12 | 0.107 | 59.6 | 15.3 | 0.998 |
| f0119 | noon | 10 | y | 10 | 0.054 | 59.5 | 15.3 | 0.998 |
| f0120 | noon | 6 | y | 6 | 0.089 | 61.3 | 19.1 | 0.982 |
| f0121 | noon | 8 | y | 8 | 0.475 | 60.1 | 15.3 | 0.154 |
| f0122 | noon | 9 | y | 9 | 0.138 | 56.1 | 15.3 | 0.993 |
| f0123 | noon | 10 | y | 9 | 0.131 | 54.1 | 15.3 | 0.996 |
| f0124 | noon | 6 | y | 6 | 0.073 | 65.3 | 19.1 | 0.992 |
| f0125 | noon | 6 | y | 6 | 0.110 | 57.7 | 15.3 | 0.908 |
| f0126 | noon | 9 | y | 8 | 0.249 | 58.6 | 15.3 | 0.685 |
| f0127 | noon | 2 | - |  |  |  |  |  |
| f0128 | noon | 1 | - |  |  |  |  |  |
| f0129 | noon | 3 | - |  |  |  |  |  |
| f0130 | noon | 4 | y | 4 | 0.137 | 41.9 | 8.8 | 0.499 |
| f0131 | noon | 2 | - |  |  |  |  |  |
| f0132 | noon | 8 | y | 8 | 0.136 | 46.1 | 12.2 | 0.990 |
| f0133 | noon | 4 | y | 4 | 0.408 | 46.0 | 13.7 | 0.237 |
| f0134 | noon | 8 | y | 8 | 0.061 | 49.1 | 13.7 | 0.998 |
| f0135 | noon | 8 | y | 8 | 0.151 | 47.3 | 12.2 | 0.980 |
| f0136 | noon | 13 | y | 13 | 0.084 | 48.4 | 12.2 | 0.998 |
| f0137 | noon | 11 | y | 11 | 0.071 | 44.9 | 12.2 | 0.998 |
| f0138 | noon | 12 | y | 12 | 0.217 | 45.4 | 12.2 | 0.942 |
| f0139 | noon | 13 | y | 13 | 0.365 | 74.5 | 19.1 | 0.281 |
| f0140 | noon | 11 | y | 11 | 0.371 | 88.3 | 23.8 | 0.245 |
| f0141 | noon | 11 | y | 11 | 0.126 | 86.0 | 23.8 | 0.998 |
| f0142 | noon | 13 | y | 13 | 0.238 | 81.0 | 23.8 | 0.891 |
| f0143 | noon | 13 | y | 12 | 0.582 | 48.6 | 17.2 | 0.084 |
| f0144 | noon | 12 | y | 12 | 0.215 | 56.3 | 15.3 | 0.982 |
| f0145 | noon | 14 | y | 14 | 0.087 | 55.0 | 15.3 | 0.998 |
| f0146 | noon | 13 | y | 13 | 0.351 | 60.7 | 15.3 | 0.379 |
| f0147 | noon | 13 | y | 12 | 0.140 | 54.5 | 15.3 | 0.998 |
| f0148 | noon | 10 | y | 10 | 0.057 | 60.0 | 15.3 | 0.998 |
| f0149 | noon | 13 | y | 12 | 0.262 | 48.5 | 15.3 | 0.871 |
| f0150 | noon | 11 | y | 11 | 0.068 | 45.9 | 12.2 | 0.998 |
| f0151 | noon | 12 | y | 12 | 0.258 | 49.3 | 13.7 | 0.798 |
| f0152 | noon | 12 | y | 12 | 0.112 | 46.8 | 15.3 | 0.998 |
| f0153 | noon | 12 | y | 12 | 0.250 | 47.1 | 12.2 | 0.831 |
| f0154 | noon | 9 | y | 9 | 0.151 | 123.3 | 29.8 | 0.978 |
| f0155 | noon | 9 | y | 9 | 0.146 | 143.6 | 37.3 | 0.977 |
| f0156 | noon | 10 | y | 10 | 0.465 | 75.1 | 17.2 | 0.142 |
| f0157 | noon | 10 | y | 10 | 0.338 | 94.7 | 24.4 | 0.340 |
| f0158 | noon | 8 | y | 8 | 0.268 | 121.9 | 21.5 | 0.563 |
| f0159 | afte | 6 | y | 6 | 0.087 | 167.2 | 33.5 | 0.968 |
| f0160 | afte | 6 | y | 6 | 0.157 | 179.2 | 28.2 | 0.840 |
| f0161 | afte | 7 | y | 7 | 0.329 | 150.6 | 15.3 | 0.358 |
| f0162 | afte | 7 | y | 7 | 0.324 | 150.1 | 23.8 | 0.373 |
| f0163 | afte | 7 | y | 7 | 0.364 | 141.5 | 23.8 | 0.301 |
| f0164 | afte | 0 | - |  |  |  |  |  |
| f0165 | afte | 7 | y | 7 | 0.357 | 134.4 | 29.8 | 0.302 |
| f0166 | afte | 2 | - |  |  |  |  |  |
| f0167 | afte | 3 | - |  |  |  |  |  |
| f0168 | afte | 2 | - |  |  |  |  |  |
| f0169 | afte | 5 | y | 5 | 0.056 | 206.6 | 29.8 | 0.976 |
| f0170 | afte | 4 | y | 4 | 0.050 | 153.4 | 15.3 | 0.819 |
| f0171 | afte | 7 | y | 7 | 0.375 | 82.5 | 19.1 | 0.274 |
| f0172 | afte | 6 | y | 6 | 0.304 | 81.6 | 19.6 | 0.416 |
| f0173 | afte | 7 | y | 7 | 0.179 | 106.8 | 23.8 | 0.812 |
| f0174 | afte | 7 | y | 7 | 0.193 | 104.0 | 19.1 | 0.831 |
| f0175 | afte | 6 | y | 6 | 0.157 | 74.5 | 13.4 | 0.855 |
| f0176 | afte | 8 | y | 7 | 0.185 | 80.0 | 19.1 | 0.859 |
| f0177 | afte | 5 | y | 5 | 0.040 | 97.1 | 19.1 | 0.998 |
| f0178 | afte | 2 | - |  |  |  |  |  |
| f0179 | afte | 8 | y | 8 | 0.226 | 116.2 | 19.1 | 0.738 |
| f0180 | afte | 3 | - |  |  |  |  |  |
| f0181 | afte | 1 | - |  |  |  |  |  |
| f0182 | afte | 4 | y | 4 | 0.208 | 82.2 | 12.2 | 0.390 |
| f0183 | afte | 7 | y | 7 | 0.285 | 46.2 | 9.8 | 0.475 |
| f0184 | afte | 6 | y | 6 | 0.212 | 53.6 | 9.8 | 0.707 |
| f0185 | afte | 8 | y | 8 | 0.216 | 49.6 | 8.8 | 0.807 |
| f0186 | afte | 6 | y | 6 | 0.220 | 53.5 | 9.8 | 0.681 |
| f0187 | afte | 9 | y | 9 | 0.202 | 47.4 | 9.8 | 0.934 |
| f0188 | afte | 10 | y | 10 | 0.267 | 46.7 | 9.8 | 0.706 |
| f0189 | afte | 9 | y | 9 | 0.205 | 48.3 | 9.8 | 0.927 |
| f0190 | afte | 11 | y | 11 | 0.249 | 41.9 | 9.8 | 0.801 |
| f0191 | afte | 0 | - |  |  |  |  |  |
| f0192 | afte | 1 | - |  |  |  |  |  |
| f0193 | afte | 5 | y | 4 | 0.197 | 37.8 | 6.2 | 0.398 |
| f0194 | afte | 1 | - |  |  |  |  |  |
| f0195 | afte | 0 | - |  |  |  |  |  |
| f0196 | afte | 6 | y | 4 | 0.201 | 33.6 | 6.2 | 0.392 |
| f0197 | afte | 2 | - |  |  |  |  |  |
| f0198 | afte | 8 | y | 8 | 0.349 | 84.2 | 21.5 | 0.312 |
| f0199 | afte | 13 | y | 13 | 0.293 | 87.3 | 19.1 | 0.621 |
| f0200 | afte | 10 | y | 10 | 0.288 | 84.7 | 19.1 | 0.560 |
| f0201 | afte | 14 | y | 14 | 0.242 | 89.1 | 17.2 | 0.953 |
| f0202 | afte | 14 | y | 14 | 0.230 | 98.4 | 19.1 | 0.937 |
| f0203 | afte | 8 | y | 8 | 0.196 | 77.7 | 15.3 | 0.889 |
| f0204 | afte | 15 | y | 15 | 0.222 | 61.3 | 15.3 | 0.985 |
| f0205 | afte | 16 | y | 16 | 0.225 | 58.5 | 15.3 | 0.991 |
| f0206 | afte | 14 | y | 14 | 0.203 | 70.8 | 15.3 | 0.988 |
| f0207 | afte | 8 | y | 8 | 0.291 | 75.0 | 15.3 | 0.511 |
| f0208 | afte | 12 | y | 12 | 0.186 | 59.8 | 15.3 | 0.997 |
| f0209 | afte | 13 | y | 13 | 0.154 | 62.0 | 12.2 | 0.998 |
| f0210 | afte | 14 | y | 13 | 0.195 | 47.8 | 12.2 | 0.991 |
| f0211 | afte | 13 | y | 13 | 0.164 | 58.0 | 12.2 | 0.998 |
| f0212 | afte | 7 | y | 7 | 0.170 | 64.4 | 12.2 | 0.891 |
| f0213 | afte | 9 | y | 9 | 0.256 | 186.9 | 29.8 | 0.625 |
| f0214 | afte | 4 | y | 4 | 0.114 | 210.2 | 38.2 | 0.582 |
| f0215 | afte | 5 | y | 5 | 0.325 | 147.9 | 15.3 | 0.210 |
| f0216 | afte | 7 | y | 7 | 0.183 | 162.2 | 15.3 | 0.885 |
| f0217 | afte | 4 | y | 4 | 0.272 | 200.6 | 28.2 | 0.318 |
