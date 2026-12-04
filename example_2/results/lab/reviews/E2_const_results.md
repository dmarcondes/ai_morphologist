# E2_const: the dev-estimated ("kind E") constants of operators/final/model.py

Reviewer E helper. The lab was not modified. Lab scripts that write into the lab were run as copies with their outputs
sent to /tmp/revE2/const/. Every Python run used `-B`, so no `__pycache__` was written. Scripts, all run from the lab root:

| script | what it does | output |
|---|---|---|
| `reviews/E2_const_rerun.sh` | runs copies of `hyper3.py c8_A` and `hyper_layout.py c10_P` with outputs redirected; runs `cbar.py` (print only) | /tmp/revE2/const/{hyper_c8_A.txt, prior_c8_A.pkl, hyper_layout_c10_P.txt, layout_c10_P.pkl, cbar_lab.txt} |
| `reviews/E2_const_prior_id.py 24` | re-fits 10 frames of cache o3 with m3.fit_cand under each candidate prior; compares L and U with the stored runs | /tmp/revE2/const/prior_id.txt |
| `reviews/E2_const_port.py 1 3` | runs `operators/final/model.py` (PARAMS as delivered) on all 217 dev frames | /tmp/revE2/const/port.pkl, port.txt |
| `reviews/E2_const_port_cmp.py` | compares the final operator with cache o3, c8_A and c10_P, matching candidates by (y, x, r, stat, band) | /tmp/revE2/const/port_cmp.txt |
| `reviews/E2_const_indep.py` | my own re-estimation of every kind-E constant from the definitions in the report | /tmp/revE2/const/indep.txt |
| `reviews/E2_const_loso.py <c10 flags>` | re-runs the logic of `loso.py` (output to /tmp), plus an extra "ALL frames" row | /tmp/revE2/const/loso_rerun.txt |

## 0. Verdict in brief

- **Reproduction.** Every PARAMS value reproduces to its printed precision from the lab's scripts. `hyper_c8_A.txt` and
  `hyper_layout_c10_P.txt` are byte-identical, and the pickles are equal at 1e-12. My own code reproduces them too, and
  also reproduces 5.39 / 0.399 from layouts.pkl. The one exception is **3.4**. No run fitted before 3.4 was adopted gives
  3.4: runs with the old λ prior give 3.30–3.32. Only runs that already use a small λ rate give it (c10_P / final 3.378;
  c9_rate0.1 3.39). It is a self-consistent fixed point, not a measurement made beforehand.
- **Chain.** c8_A was fitted **without** a hierarchical prior (prior=None). So the a/q prior is not circular: it is not
  estimated from a fit that used itself. But that fit has the m3 default pseudo-prior (prior_n=2 around a0=0.3, q0=0.8)
  and the old λ rate 0.399. The c8_A config is not the c10/final config. c8 and c10 differ in two flags, not one:
  `mines_rate` 0.399 → 0.117, **and** `map_obj` absent → True. map_obj has no effect on c8_A, because c8_A has no
  prior. It does affect c8_P against c10_P.
- **Port.** The evidences U of the final operator equal those of the cached runs c8_A / c10_P only up to
  **0.034 nats**, not 7e-15. The candidate sets are identical. The row order differs in all 217 frames: cache o3 was
  built before `pred_r`, which changes the "own strength" sort. The ties in the level-2 rank calibration therefore
  break differently. `check_port.py` compares the operator with a fresh `m3.detect`, not with the cached runs the
  constants come from. In practice the difference is immaterial: no candidate or object changes side of 0.
- **Every kind-E constant needs boxes.** Every one except 3.4 (and 3.4 only indirectly) also needs part of the
  operator run and its answers matched to the boxes. Details in section 4.
- **LOSO** reproduces exactly with the c10 flags. It re-estimates prior_a, prior_q and both spacing laws: 4 + 4 + 3 + 3
  = **14 numbers**. It does **not** leave out the mines-in-view Gamma (5.39, 0.399) or the 3.4. These come from all
  three sessions. The report's "eleven numbers" matches neither 14 (re-estimated) nor 17 (all kind-E numbers).

## 1. Each constant: script, run, data, reproduction

### 1a. prior_a = ((9.06, 107.24), (1.29, 5.47)), prior_q = ((8.95, 1.02), (1.92, 1.55))

**Script and input.** `work/r2/pipe/hyper3.py c8_A` reads `work/r2/runs/c8_A/fit.pkl`, which holds `res` and `lab`.

**Data.**
- `lab` comes from `run3.labels_of`. Label 2 is the object with the **largest posterior log-odds L** among the objects
  whose position lies in a box ±2 px. Each object goes to the first box that contains it. Boxes are from `frame_target.npz`.
- Labels 3, 1, 0 and -1 (other objects in a box, an unboxed site, a non-mine, an unregistered frame) use the layouts.
  hyper3 does not use them: it reads only `lab==2`.
- For every frame with ≥ 4 targets (193 frames, 1,705 targets), hyper3 fits the zero-inflated Lehmann law per sensor to
  the **founder's evidences U** of the target objects. It uses u_min from the frame's fit (`par['um']`) and a fixed
  200-step EM started at (0.2, 0.8), with a ≤ 1 and q ≤ 0.999.
- Across frames it takes the mean and sd **weighted by the number of targets**. Gamma by moments: shape (μ/sd)²,
  rate μ/sd². q gets Beta(1 + μk, 1 + (1−μ)k) with k = μ(1−μ)/sd² − 1.

**Reproduction.** The output reproduces byte-identically (`E2_const_rerun.sh`). The full-precision prior is
a: (9.0612, 107.2399), (1.2905, 5.4707); q: (8.9517, 1.0245), (1.9206, 1.5451). It rounds to PARAMS.

**Which prior c8_A used** (`E2_const_prior_id.py`, 10 frames):

| refit | prior | max \|dL\|, \|dU\| |
|---|---|---|
| c8_A | none | 0 |
| c8_A | prior_c4_A1L2 / c6_A / c8_A / c1_* | object counts differ |
| c8_P | prior_c8_A | 0 |
| c10_P | prior_c8_A | 0 |

c8_A was therefore fitted with **no hierarchical prior**. The m3 default applies instead: a ← (W+2)/(WE+2/0.3), which
is about a Gamma(3, 6.7) pseudo-prior, and q ~ Beta(2.6, 1.4). The λ prior is Gamma(5.39, 0.399) in site units, and the
mode is chosen by likelihood gain. The chain is no prior → c8_A → prior_c8_A → c8_P / c10_P. This is not circular.
The prior is still conditioned on a fit whose λ prior and pseudo-prior differ from the delivered operator's.

**Configs** (`fit.pkl['P']`; there are no cfg json files for c8/c10 in `work/r2/cfg/`):
- c8_A == c8_P.
- c10_P = c8 + {mines_rate 0.117, map_obj True}.
- Cache o3's own P lacks norm_shown / tie_v / pred_r, so these were passed as overrides.
- The final PARAMS use mines_rate = 0.399/3.4 = 0.11735; c10_P and check_port use 0.117.

**Are c8_A's U the final operator's U?** (`E2_const_port.py`, `E2_const_port_cmp.py`, all 217 frames)
- The candidate sets are identical to cache o3 (T equal at 8e-7, a float32 cast).
- The row order differs in 217 of 217 frames.
- max |U_final − U_c8_A| = max |U_final − U_c10_P| = **0.0339** nats. Cause: ties in the rank calibration fall in a
  different row order.
- Candidate log-odds of the final operator against c10_P: max |dLc| 0.21 over 668,383 candidates. **0 change side of 0.**
  This difference also includes the rounding of the PARAMS.
- Sensor-only objects with L ≥ −5: 21,125 match within 0.5 px (max |dL| 0.86, 99th percentile 0.008, 0 change side).
  78 have no counterpart (a different founder).
- The final answers equal `work/r2/runs/final_r2/full.pkl` exactly (determinism).
- Conclusion: the statistics and evidences are the same up to tie-breaking. `check_port.py` (fresh `m3.detect`,
  10 frames, full-precision priors) does not test this, and its "7e-15" does not apply to the cached runs.

**Two facts about the q prior that the report does not state** (`E2_const_indep.py`, section (i)):

- *The lab's rule does not make the Beta the across-frame law.* The lab's Beta has its **mode**, not its mean, at the
  across-frame mean. Beta(8.95, 1.02) has mean 0.897 and sd 0.092; the across-frame law has mean 0.997 and sd 0.018.
  Beta(1.92, 1.55) has mean 0.554 and sd 0.235; the across-frame law has mean 0.628 and sd 0.308. The Gamma priors on a
  do match the across-frame mean and sd.
- *q_V is at the 0.999 clip in 190 of 193 frames.* Its sd of 0.018, and hence Beta(8.95, 1.02), comes from 3 frames. On
  the c10_P targets every frame is at the clip: sd = 0, and the rule gives k = ∞.

### 1b. mines_shape = 5.39, mines_rate = 0.399 (sites in view)

- `work/r2/tables/mines_in_view.txt` exists, but **no lab script that writes it was found**. Grep finds only the table, the
  report parts, a comment in m2.py and reviews/E1r_layout_check.
- My own projection (`E2_const_indep.py` (ii): z_frame = (z_map − c)/a for every session site, centre inside
  [−0.5, W−0.5] × [−0.5, H−0.5]) agrees with `layout_tools.sites_in_view` in 185 of 185 registered frames.
- Result: mean 13.49, sd 5.81 (ddof 0) → **Gamma(5.39, 0.399) reproduced**. With ddof 1: (5.36, 0.397).
- Data: layouts.pkl, which referee P's maps built **from the boxes**. No operator output is used.

Sensitivity of this prior to what counts as a site in view (`E2_const_indep.py` (ii)):

| counting | mean | Gamma(shape, rate) |
|---|---|---|
| all registered frames | 13.49 | (5.39, 0.399) |
| morning | 16.6 | (7.49, 0.452) |
| noon | 11.8 | (7.27, 0.614) |
| afternoon | 11.5 | (4.50, 0.391) |
| sites boxed in ≥ 2 frames | 11.7 | (6.06, 0.519) |
| boxes per frame (all frames; the alternative printed in the table) | — | (4.82, 0.594) |
| boxes per registered frame | 9.04 | (8.13, 0.900) |

### 1c. 3.4 candidates per mine

**Script.** `work/r2/pipe/cbar.py RUN` uses only `fit.pkl`: candidate L, object L. **No boxes.** It prints three numbers.
The report's 3.4 ("answered candidates per answered object") is the **third**: #(candidates with L ≥ 0) / #(objects with
L ≥ 0), pooled. The script's docstring defines c as the **first**, the sum of candidate posteriors / answered objects.
That number is 4.0–4.4 in every run, not 3.4.

**Values** (`E2_const_rerun.sh` / cbar_lab.txt; `E2_const_indep.py` (iii)):

| run | λ rate used by the fit | ratio |
|---|---|---|
| c8_A (no a/q prior, so no box-derived input) | 0.399 | 3.325 |
| c8_P | 0.399 | 3.30 |
| c9_P | 0.399 | 3.30 |
| c7_P | 0.399 | 3.31 |
| c9_rate0.222 | 0.222 | 3.36 |
| c9_rate0.1 | 0.1 | 3.39 |
| c10_P | 0.399/3.4 | 3.378 |
| final operator (my run) | 0.399/3.4 | 3.378 |
| c10k_P | — | 3.53 |

With boxes, for comparison: answered candidates inside a box answered by an object = 3.45 per box.

**Reading.** 3.4 is a fixed point of the c10 configuration. Before c10, the base gives 3.3. The ratio does not depend
on the boxes directly. It depends on them indirectly through prior_c8_A in the fit. The fit with no box-derived prior
(c8_A) gives 3.325. The report's sensitivity row (2 or 5 in place of 3.4) shows the difference between 3.3 and 3.4 is
immaterial.

### 1d. Spacing laws: miss (−0.149, 0.275, 0.015), ans (0.004, 0.123, 0.103)

**Script and inputs.** `work/r2/pipe/hyper_layout.py c10_P` reads the c10_P objects and their **sensor log-odds L**.
Anchors are the objects with L ≥ 0. d0 is the median nearest-neighbour distance of the anchors. A frame is used if it
has ≥ 4 anchors and cv < 0.5: 176 frames.

**Data.** The boxes, from frame_target.npz. For every box: ρ = distance from the **box centre** to the nearest anchor
not inside the box ±2 px, divided by d0. A box is "answered" if an anchor lies inside it. The law is (m, σ, η) =
median of ln ρ, 1.4826 × MAD, and the share beyond 3σ. The labels in `lab` are not used.

**Reproduction.** The output is byte-identical. My own code gives the same numbers from c10_P and from the final
operator's sensor-only objects (`E2_const_indep.py` (iv)): miss n 195 (−0.149, 0.275, 0.015); ans n 1,414 (0.004,
0.123, 0.103).

**Small definitional gap.** The operator measures an anchor's ρ from the anchor's own position to the nearest other
anchor. Measured that way, the answered law is (0.000, 0.118, 0.104). The difference is immaterial.

**Wording.** The report's §5 says "ln ρ of answered boxes to the nearest other anchor". The code measures from the box
centre.

## 2. Independent re-estimates (own code: `reviews/E2_const_indep.py` → /tmp/revE2/const/indep.txt)

My ML maximises the per-frame likelihood directly (L-BFGS-B over a ∈ [0.001, 1], q ∈ [0.02, 0.999], 9 starts). For
comparison I also rewrote the lab's 200-step EM. u_min was recomputed from the candidate U.

**(i) a/q prior.** Weighted by targets per frame, frames with ≥ 4 targets:

| targets | a_V | a_Th | q_V | q_Th |
|---|---|---|---|---|
| c8_A best-L (= lab), direct ML | 0.084 / 0.028 → Gamma(9.06, 107.24) | 0.236 / 0.207 → Gamma(1.30, 5.51) | 0.997 / 0.018 → (8.95, 1.02) | 0.628 / 0.308 → (1.92, 1.55) |
| c8_A, lab EM | Gamma(9.06, 107.24) | Gamma(1.29, 5.47) | (8.95, 1.02) | (1.92, 1.55) |
| c10_P best-L (final config) | Gamma(8.88, 104.67) | Gamma(1.30, 5.50) | sd 0 (all at clip) → degenerate | (1.95, 1.57) |
| fit-free (box candidate with max U_V + U_Th) | Gamma(9.08, 107.64) | Gamma(1.43, 6.34) | (8.45, 1.07) | (1.98, 1.58) |

- **Unweighted** means: a_V 0.085, a_Th 0.227, q_Th 0.652.
- **By session** (weighted means): a_V 0.113 / 0.064 / 0.076, a_Th 0.132 / 0.297 / 0.292, q_Th 0.914 / 0.427 / 0.534
  for morning / noon / afternoon.
- **a_Th at the clip 1** in 7 frames.
- The a_V prior is robust to how the target is chosen. The a_Th and q_V priors move moderately.

**(ii) Sites in view.** See 1b: 5.39 / 0.399 reproduced.

**(iii) 3.4.** See 1c: 3.378 from the final operator itself, 3.3 from fits before c10, and no boxes are used.

**(iv) Spacing laws.** See 1d: reproduced exactly from c10_P and from the final operator.

## 3. LOSO (`work/r2/pipe/loso.py`; table `work/r2/tables/loso_c10.txt`)

**Is loso_c10.txt the c10 configuration?** loso_c10.txt is byte-identical to loso_o3.txt: the script writes
`loso_<CACHE>.txt`, so the c10 file is a copy. The command line was not logged. My re-run of the same logic with
`norm_shown tie_v pred_r map_obj mines_rate=0.117` (`E2_const_loso.py`) reproduces **every line** of loso_c10.txt. So
it is the c10 configuration.

**What it re-estimates.**
- On the two training sessions only: prior_a and prior_q (`hyperlib.prior_from`, the same estimator as hyper3), and
  both spacing laws (`hyperlib.layout_from`, the same as hyper_layout). That is 14 numbers.
- The stage-A fit is without a prior, as c8_A was. It runs on all frames, but frames are fitted independently and no
  prior is involved, so only the training frames' labels and U enter the estimate. There is no leak through it.
- **Not left out:** mines_shape / mines_rate (sites from the layouts of all three sessions) and 3.4 (from fits on all
  frames). They are fixed in P.

**LOSO's chain is not the delivered chain.**
- Its stage A uses mines_rate 0.117; c8_A used 0.399.
- My extra ALL-frames row (the same chain, nothing left out) gives a: (9.01, 106.77), (1.29, 5.48) and q: (8.93, 1.03),
  (1.92, 1.55). The spacing laws are identical.
- The triple is 118/107/101 for sensors only and 91/62/**137** with spacing, against the delivered 91/62/138.
- So the "+9 optimism" (300 vs 291) is measured against a slightly different chain. The difference is 1 answer.

**Count.** The report's "eleven numbers" does not match either 14 (re-estimated by LOSO) or 17 (all kind-E numbers in
§5: 4 + 4 + 2 + 1 + 6).

## 4. Does the estimation need the operator, matched to the targets?

| constant | needs boxes | needs (part of) the operator run | matches operator answers to targets |
|---|---|---|---|
| prior_a, prior_q | yes | yes: a full mixture fit (c8_A, no prior) | yes: the target = the best-L object in each box; U = its founder's evidences; u_min from the fit. A fit-free target choice gives nearly the same a_V and moves a_Th to Gamma(1.43, 6.34). |
| mines_shape / rate | yes, through the layouts built from boxes | no | no |
| 3.4 | no (indirectly, through prior_c8_A in the fit) | yes: a full fit (candidate and object L) | no |
| spacing laws | yes | yes: the sensor-only operator (c10_P, which itself uses prior_c8_A and 3.4) | yes: "answered" = an anchor (L ≥ 0) inside the box; ρ from the box centre to the nearest anchor outside the box |

So the spacing laws sit downstream of the a/q prior and of 3.4, and 3.4 sits downstream of the a/q prior and of itself.
None of these dependencies is a self-loop on the same number, except 3.4.
