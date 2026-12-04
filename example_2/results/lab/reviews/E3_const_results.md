# E3 (constants): the forty constants of kind E of `operators/final/model.py` PARAMS, re-estimated

Reviewer E3. Everything was run on copies, in a mirror at `/tmp/revE3/const/root`, built by `E3_const_setup.py`. That mirror holds copies of the `work/r3` scripts. The only patches are the pool size (2 workers) and the hard-coded ROOT of `final/loso_parts.py`. It also holds copies of the caches `fin2`, `base`, `cfg_final5`, `statcfg_fin2` and `tailshape_base`; `data`, `work/lib`, `work/r2` and `work/r3/layout` are read through symlinks. Python ran with `-B`, so no bytecode was written into the lab. Logs are in `/tmp/revE3/const/logs/`. Each number below is followed by the script that prints it, in brackets.

The final configuration is `cfg_final5`, which is byte-identical to `cfg_pl_founder`, on cache `fin2`. Its chain log is `work/r3/tables/chain_pl_founder.txt`.

## 1. Table

Class (c) codes:
- **T0**: needs no targets.
- **T1**: needs the targets only (boxes or layout).
- **T2**: needs an operator run with its outputs matched to the targets.
- **T2'**: needs an operator run, but its outputs are not matched to any target.
- **FP**: a self-consistent fixed point of the operator's own fit.

"Layout" means the repaired session layouts. They are built from the boxes and are used here for the mines in view that have no box.

| constant | PARAMS value | lab code re-run (a) | independent re-estimate (b) | what it needs (c) | remarks |
|---|---|---|---|---|---|
| tail_shape V (4) | 1.01, 1.03, 1.04, 1.10 | `tailshape.py` on a copy of cache **base** gives 1.01, 1.03, 1.04, 1.10. The pickle is identical to the lab's, session-out values included. On **fin2** it gives the same 1.01, 1.03, 1.04, 1.10. [E3_const_tail] | Continuous pooled profile likelihood, my own labels, on fin2 (lab definition): 1.008, 1.031, 1.039, 1.096. With the tail level taken on the full list (as `fit_law` does): 1.007, 1.028, 1.042, 1.086. [E3_const_tail] | **T2**. The peaks of the operator's own lists (statistic level, before any fit), one list per statistic and band, are matched to the boxes (±2 px) and to every layout site (0.5 frame AT size). Only the 185 frames registered to the layout are used. Non-mine peaks are kept and nothing is censored. | The label-free censored estimate is **T0**: 0.993, 0.992, 1.006, 1.049 [E3_const_tail], i.e. the report's "0.99–1.06". 95% profile intervals are about ±0.012. Session-out values move by up to 0.04 (band 3: 1.076 / 1.115 / 1.099), so the pooled interval understates the uncertainty. |
| tail_shape Th (4) | 1.11, 1.07, 1.02, 1.08 | On **base**: 1.11, 1.07, 1.02, 1.08, reproduced. On **fin2**, the final statistics with thermal registration: **1.11, 1.08, 1.02, 1.09**. [E3_const_tail] | On base: 1.111, 1.073, 1.020, 1.083. On fin2: 1.114, 1.077, 1.021, 1.085. Full-list level on fin2: 1.116, 1.079, 1.016, 1.083. [E3_const_tail] | **T2**, as for V. | **The shapes were estimated on cache `base`** (round-2 statistics, with no thermal registration), not on the delivered statistics. `loso.py` and `loso_parts.py` read `tailshape_base.pkl`. Against fin2 the difference is 0.01 in two bands, well inside the sensitivity of ±0.03. Session-out spread is 1.167 / 1.069 / 1.109 for band 0 against a pooled interval of [1.101, 1.126] (fin2), so the pooled interval understates the uncertainty. Label-free: 1.047, 1.011, 1.003, 1.061. |
| prior_a | Gamma(8.1777, 88.9865), Gamma(1.8438, 9.2413) | Stage A gives (8.17767, 88.98648), (1.84382, 9.24134), equal to cfg_final5. PARAMS is rounded; max difference 3.9e-5. [E3_const_chain] | Direct ML with L-BFGS-B, my own matching, on the delivered model's evidences U: Gamma(8.1777, 88.9865), Gamma(1.8438, 9.2413). [E3_const_indep] | **T2**. For each registered frame with at least 4 points, the points are every box (±2 px) and every layout site in view that is unboxed in that frame (radius 0.5 AT). Each point takes the candidate within reach with the largest U_V + U_Th, or zero evidence if there is none (2.1% of 2,239 points). A per-frame ML fit of the zero-inflated Lehmann law follows, then a Gamma by moments across frames. | U does not depend on any mixture constant; it depends on the tail shapes. Moments are **weighted by the number of mines in view**, which the report does not say. Unweighted a_V mean is 0.0875 (weighted 0.0919). The EM M-step uses the prior's mode (α−1)/β = 0.0807, not its mean 0.092. [E3_const_indep] |
| prior_q | Beta(3.896, 1.3011), Beta(2.7186, 2.3053) | Reproduced exactly, as for prior_a. [E3_const_chain] | Same: (3.8960, 1.3011), (2.7186, 2.3053). [E3_const_indep] | **T2**, as for prior_a. | **Discrepancy of description.** `hyper._moments` builds a Beta whose **mode** equals the across-frame mean: α = 1 + m·k, β = 1 + (1−m)·k. Beta(3.896, 1.301) has mean 0.750, sd 0.174 and mode 0.906. §5 reads "q_V mean 0.906, sd 0.143". A Beta matched to those moments would be (2.896, 0.301) for V and (1.719, 1.305) for Th. [E3_const_indep] |
| unit_c | 3.48 | Stage B: 4.00 → 3.48 → 3.48. [E3_const_chain] My ratio on the stashed stage-B run is 7772.18 / 2232.31 = 3.4817. [E3_const_indep] | Same ratio on the **delivered** operator (level-3 objects): 7772.16 / 2624.24 = **2.9617**. Its fixed point is **2.96**. The final operator with c = 2.96 gives 92 / 59 / 142, i.e. +0 ± 2.9. [E3_const_indep, E3_const_cfix] | **FP**. The ratio of the operator's own posteriors, iterated, with no targets in the ratio. It does depend on prior_a and prior_q, which are T2. | **c is a fixed point of a different operator**: stage B runs `object_level='max'` (round-2 objects) with the spacing law off. For the delivered object level it is 2.96; the count does not change. Against the targets: 16.6 candidates inside a box on average (median 12), with posterior mass 3.37 per box. [E3_const_indep] |
| mines (shape, rate) | (1.0, 0.0867) | `chain.estimate` takes it as input (`mines_prior`) and returns (1.0, 0.0867), including obj_mines. [E3_const_chain] | My projection of the layout: mean 11.535 sites of kind *boxed* in view over 185 registered frames, so rate 0.08669. Session-out means 11.38 / 11.69 / 11.54, the values `loso.py` hard-codes. [E3_const_mines] | **T1** (layout only). | The shape 1 (exponential) is the model's choice. Its fit to the counts is in (d). |
| obj_prior_a | Gamma(10.3199, 140.6603) | Stage C: (10.31987, 140.66028), equal to cfg_final5. [E3_const_chain] | Direct ML, my own matching, on z of the lab's weak-prior object run: (10.3199, 140.6603). [E3_const_indep] | **T2**. The same points, matched to the objects (founder position) with the largest z within reach. The run uses weak object priors (Gamma(1.5, 5), Beta(1.5, 1.5)) but the final candidate priors and c. | z depends on c and on the candidate priors. |
| obj_prior_q | Beta(3.6241, 1.2105) | Reproduced exactly. [E3_const_chain] | (3.6241, 1.2105). [E3_const_indep] | **T2**, as for obj_prior_a. | Same Beta form as prior_q: mean 0.750, sd 0.179, mode 0.926. §5 reads "q mean 0.926, sd 0.134". [E3_const_indep] |
| spacing.pattern m, s | m (−2.4629, −1.7067); s (1.1638, 0.5992) | Stage D0 reproduces cfg_final5 exactly. [E3_const_chain] | From the delivered operator's own answers, with my own main-group code (scipy connected components): n = 34 / 155 over 189 frames; m −2.4629, −1.7067; s 1.1638, 0.5992 (population sd; ddof1 gives 1.1813 and 0.6011). [E3_const_indep] | **T2'**. Operator run only: the anchors are objects with L_sensor ≥ 0, and no box is used. The supervision is the premise that every dev frame shows the laid pattern. | It is a function of every upstream E constant. The split at 6 is in the report. |
| spacing.ans (7) | core LN(0.0075, 0.0722), wide LN(−0.0128, 0.3327), w (0.5195, 0.5326, 0.4434) | Stage D reproduces cfg_final5 exactly (n = 1,504; by border class 236 / 227 / 1,041). [E3_const_chain] | Joint ML of the class-weighted 2-component model: core LN(0.0046, 0.0592), wide LN(−0.0079, 0.3158), w (0.683, 0.659, 0.470). Its log-likelihood is **+5.97 nats** above the PARAMS law, with the same 7 parameters. [E3_const_indep] | **T2**. Boxes of the 189 frames with a main group are matched to the operator's objects: "answered" means some object with L_sensor ≥ 0 lies inside the box ±2 px. ρ is the distance from the answering object to the nearest main-group anchor not inside the box, divided by d0. | The lab's estimator is EM with one pooled weight, then smoothed per-class posterior shares; it is not the ML of the model it is used in. Not a reproduction failure. |
| spacing.miss (7) | core LN(−0.1164, 0.2769), wide LN(−1.5989, 0.2769), w (0.0011, 0.0005, 0.0071) | Reproduced exactly (n = 188). [E3_const_chain] | ML: core LN(−0.1085, 0.2638), wide LN(−0.516, 0.609), w (0.168, 0.0, 0.021). Log-likelihood +0.05 nats over PARAMS. One log-normal: LN(−0.1245, 0.2961). [E3_const_indep] | **T2**, as for ans. "Unanswered" means no object with L_sensor ≥ 0 in the box; ρ is measured from the best object in the box, or from the box centre. | The data do not determine the second component: two very different second components fit equally well. PARAMS' wide part (ρ ≈ 0.20, weight ≤ 0.007) is not in the report; see (f). |

**Reproduction (a).** The re-run chain, applied to the copy of fin2, gives 90 / 61 / 142 (293). So does cfg_final5, and so does the delivered `model.py` with its own PARAMS on fin2. Sensors only: 116 / 98 / 114. [E3_const_chain, E3_const_indep]

**Registration.** The candidate tables of `fin2` were built with `statcfg_fin2` (c = 3.32, prior_a[0] = (8.41, 92.2)), not with PARAMS. The delivered operator was run on the 217 dev images both ways. The thermal offset differs between the two sets of constants in 0 of 217 frames, and the delivered candidate tables are identical to fin2 in all 217. [E3_const_regcheck]

## 2. (d) The prior on the number of mines in view: goodness of fit only [E3_const_mines]

These are sites of kind *boxed* of the repaired layout in view, with the centre anywhere in the frame (the layout's definition), over the 185 registered frames:

| | n | mean | sd | min | q05 | q10 | q25 | med | q75 | q95 | max | frames with 0 / 1 / 2 / 3 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| all | 185 | 11.535 | 4.648 | 4 | 5.0 | 6.0 | 8.0 | 11.0 | 15.0 | 20.0 | 21 | 0 / 0 / 0 / 0 |
| morning | 68 | 11.809 | 4.403 | 4 | 5.0 | 6.0 | 7.8 | 12.5 | 16.2 | 17.0 | 17 | 0 / 0 / 0 / 0 |
| noon | 70 | 11.286 | 4.283 | 4 | 5.0 | 6.9 | 9.0 | 11.0 | 13.0 | 20.0 | 20 | 0 / 0 / 0 / 0 |
| afternoon | 47 | 11.511 | 5.426 | 4 | 4.3 | 5.0 | 6.5 | 11.0 | 16.0 | 21.0 | 21 | 0 / 0 / 0 / 0 |

Frames with fewer than 6 sites: 5 / 6 / 7 by session. Histogram: 4: 6 frames, 5: 12, 6: 14, 7: 13, 8: 13.

**STATE.md's "always ≥ 4 mines in view" is partly a selection effect.** A frame is registered only if at least 4 boxes match the map, or 3 when the frame has exactly 3 boxes (`work/r2/layout/P1_map_s1_build.py`, lines 19 and 75). The 32 unregistered frames (7 / 13 / 12 by session) have 1–6 boxes, and **23 of them have 1–3 boxes**. Over the 217 frames, 6, 9 and 8 frames have 1, 2 and 3 boxes. Their mines in view are unknown; the boxes are only a lower bound. So at most 23 / 217 = 0.106 of the frames can have 0–3 mines in view. The registered frames show none.

Log-likelihood of the 185 counts under n | μ ~ Poisson(μ):

| law of μ | log-lik | morning / noon / afternoon | P(n ≤ 3) | expected frames with 0–3 (of 185) | truncated at ≥ 4 | 217 frames, unregistered as censored n ≥ boxes |
|---|---|---|---|---|---|---|
| Gamma(1, 0.0867), i.e. **geometric** (PARAMS) | −645.20 | −238.70 / −242.68 / −163.82 | 0.2829 | 52.3 | −583.67 | −652.76 |
| Gamma(6.16, 0.534) (rejected by the lab) | −549.39 | −201.95 / −203.21 / −144.23 | 0.0466 | 8.6 | −540.56 | −550.36 |
| Gamma(13.22, 1.146) (moments of μ: var n − mean n) | −543.00 | | 0.0190 | 3.5 | −539.45 | −543.42 |
| Gamma(12.50, 1.084) (ML on the 185 counts) | −542.97 | | 0.0202 | 3.7 | −539.19 | −543.42 |
| Poisson(11.54) (no spread of μ) | −566.45 | | 0.0033 | 0.6 | −565.84 | −566.54 |

On the 217 frames with censoring, the ML law is Gamma(12.77, 1.105), mean 11.56, log-lik −543.41.

- Gamma(6.16, 0.534) is better than the geometric law by **95.8 nats** (0.518 per frame), and the ML law by 102.2 nats.
- After truncating both at ≥ 4, which removes the registration selection, the gap is still **43.1 nats**.
- P(all 185 counts ≥ 4) is 1.9e-27 under the geometric law and 1.5e-4 under Gamma(6.16, 0.534).
- The geometric law puts 28.3% of frames at 0–3 mines; the upper bound for the data is 10.6%.

As a description of the January mines in view, the exponential prior is refuted by the counts. Gamma(6.16, 0.534) is the moment fit to n, so it is over-dispersed for μ; the consistent laws are near Gamma(12.5–13.2, 1.08–1.15). This is a goodness-of-fit finding only. It says nothing about the lab's reason for the choice, which was answers on mine-free composites.

## 3. (e) Leave-one-session-out, reproduced on copies [E3_const_loso_cmp]

`loso.py fin2 final5 fin2` and `final/loso_parts.py fin2 final5 2` were re-run in the mirror. Both tables are **identical line by line** to `work/r3/tables/loso_final5.txt` (4 of 4 lines) and `loso_parts_final5.txt` (11 of 11 lines).

- Held out: morning 20 / 49 / 67, noon 51 / 2 / 34, afternoon 20 / 17 / 50. All: **91 / 68 / 151 (310)**, against 90 / 61 / 142 (293) in sample: **+17 ± 8.3**, and +12.6 ± 5.6 at 138. Session-out c: 3.28 / 3.67 / 3.51.
- One family at a time, against all-frames estimates:
  - tail shapes −4 ± 4.3
  - candidate priors and c +0 ± 5.1
  - object priors −6 ± 3.7
  - **spacing laws +9 ± 4.3**
  - mean number of mines −1 ± 0.9
- Priors at half weight held out: 314. At a quarter: 318. Tail shape 1: 304 held out, 284 in sample. All as the report says.
- The family rows sum to −2 against +17 for all families together, as the report says ("the parts do not add up").

Coverage notes:
- The LOSO tail shapes come from cache `base`, not fin2.
- The constants used inside the cached registration pass are not held out. They do not change any offset (§1, regcheck), so this has no effect here.

## 4. (f) Numbers in `model.py` that are neither in the §5 table nor in its list of numerical conventions [E3_const_numbers]

- **L58 `spacing.miss` m2 = −1.5989, s2 = 0.2769, w = (0.0011, 0.0005, 0.0071).** This is the second component of the unanswered law and its weights by border class. §4.10 and §5 give only LN(−0.116, 0.277).
- **L396 hard core of the null simulation, min(2·median radius, ½·√(HW/n)), rounded to whole px.** The report gives only "no two closer than twice their median radius". The ½·√(HW/n) cap is not mentioned. L401: 300 rejection tries per point, and a point that is never placed stays at (0, 0).
- **L201** fewer than 5 visible candidates → offset (0, 0). **L206** during the offset search the thermal statistic is read as 0 outside the frame.
- **L230** at least min(m, 10) uncensored excesses. **L232** empirical survival floored at 1/(n+1). **L241** weighted tail of at least min(40, W/2): the 0.5.
- **L281** a band with fewer than 5 candidates gives all of its candidates zero evidence.
- **L332** at least 6 EM iterations; the object EM is the same. **L345** the second start is kept only if J is larger by 1e-6.
- **L386** the value −20 of the "no answer" log-odds, for fewer than 5 objects.
- **L496** the growth keeps only anchors in the largest group linked at 3·d0, and stops below 2 anchors.
- **L457** the ρ histogram extends to at least ρ = 4. **L463 / L464** the smoothing kernel (0.25, 0.5, 0.25) and pseudo-count 0.5. These are listed by name but without their values.
- **L30** radii rounded to 2 decimals. **L143** FFT padding of 2.5·r_max + 4 px. **L134** the histogram range of ℓ_r is the 0.01–99.99 percentiles.
- Numerical guards only: 1e-6·I on the colour covariance (L93); 1e-6 inside the surprise weight (L109; inactive under the cap); exponent clips ±60 (L315); λ ≥ 1e-3 and π ≥ 1e-6 (L329); ln cv ≥ ln 1e-3 (L415); spacing evidence clipped at ±50 (L494); ρ ≥ 1e-6 (L442).
- Everything else is in the table or the conventions list: registration 10 px and 3, the clips of the EM starts, 2,400 pre-selected maxima, every ninth pixel, 4,096 bins, every third pixel, the fallback of 50, the floor of −30, 5,000 rows.
