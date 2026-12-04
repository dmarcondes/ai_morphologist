# History of the lab (round 1)

Every line names the script or run that produced its numbers. "Errors" = missed AP + missed AT + false alarms on the
217 development frames (1,763 targets), with the evaluation of `work/lib/evalmines.py` (rules of `PROBLEM.md`).
Totals marked *diag.* are the minimum over a threshold sweep (`work/scripts/sweep.py`), shown only to compare
statistics before a threshold existed; no threshold of the final operator was taken from a sweep.

## 0. Looking at the images
- `work/scripts/show.py`, `work/scripts/crops.py` (`work/fig/a.png` to `g.png`, `work/fig/crops_*.png`): frames and mine crops.
- `work/frames_summary.txt`: per-frame counts and box sizes. `work/literature.md`: literature review (helper agent).
- Thermal rendering: all January frames use the colour palette; the afternoon session is rendered with a raised black
  level (`work/scripts/fit_palette.py`, `work/fig/pal_scatter.png`). A fitted palette curve was abandoned for a
  palette-agnostic increasing scalar (R+G, then B near white) because two rendering variants exist already in January.

## 1. Statistics tried, in order

| step | idea | result | script / run |
|---|---|---|---|
| 1 | disc-minus-annulus contrasts (colour, texture, thermal), per-frame standardised | each separates < 50% of targets from all background maxima | `work/scripts/cue_table.py` |
| 2 | Fisher sum of pixel-level tail probabilities; orientation-only circle alignment | alignment is the strongest single cue; NFA = N·p miscalibrated (36 false alarms/frame at NFA 1) | `cue_table3.py`, `operators/v1`, run `v1_*` (570-610 *diag.*) |
| 3 | weights by gradient-energy rank, colour structure tensor, harmonic (2 FFT) form of the ring statistic | same-scale separation 77% -> 85% | `work/scripts/align_exp.py`, `work/lib/feat3.py` |
| 4 | "smooth interior" hypothesis (angular residual inside the disc) | refuted: mines are not angularly smoother than grass | `work/scripts/angres_test.py` |
| 5 | peaks-over-threshold calibration on the frame's own peaks | calibrated (0.82 false alarms/frame at NFA 1) but weak: 720-790 *diag.* | `operators/v2`, runs `v2_*` |
| 6 | per-cue calibration, union / Fisher at object level | ~760 *diag.* | `operators/v3`, runs `v3_*` |
| 7 | calibration per scale band | 608 *diag.* | `operators/v4`, runs `v4_*` |
| 8 | offline rules on candidate tables: sums, decorrelated sums, region cue | 600-700 *diag.*; equal-weight sums dilute the rim statistic | `work/scripts/rules.py`, `work/lib/ctab.py` |
| 9 | per-frame two-population (Lehmann) mixture over visible rim and thermal evidence | 492 at posterior 1/2, which is also the sweep minimum | `work/scripts/mix.py` |
| 10 | same in an operator; object formation | 450 | `operators/v5`, runs `v5_K-2` |
| 11 | colour contrast (plain, robust, isolated) as extra evidence | finds stones, soil patches, leaves: 503-1133 | runs `v5_VA*`, `v5_ci_*`, `v5_ci3_*` |
| 12 | band-wise prior, spatial context, overlap linking | 422 | runs `v5_o1c1b1`, `final_r1` |
| 13 | signed colour-consistent ring; local contrast normalisation; cross-band evidence; dense radii | no gain | `work/lib/feat5.py`, runs `v5_local*`, `v5_d3_x1`, `work/lib/feat4.py` |
| 14 | second-order (line) votes in the visible orientation field | 422 -> 328 | `work/lib/feat6.py`, run `final_r1b`, `work/tables/variants_explore.tsv` |
| 15 | founder-based object formation (no chaining) | 328 -> 316 | run `final_r1c` |
| 16 | thermal registration by cross-correlation; square rims | 313-318; 353-368 (base 316 at that stage): not adopted | `work/tables/variants_r1c_emcontext.tsv`, `variants_partial_r1c.tsv` |
| 17 | stability test without the thermal statistic: the refitted (EM) context explodes (842); plug-in context update | final operator: 322 (484 without thermal) | run `final_r1d`, `work/tables/variants.tsv` |
| 18 | votes from the logarithm of the image; zero-inflated mixture | 354 / 324; 312: not adopted | `work/exp/model_exp.py`, `variants.tsv` rows `exp_*` |

## 2. Helpers
- Literature review: `work/literature.md` (one agent, web search on the phenomenon only; no dataset page opened).
- Error catalogue: `work/tables/error_catalogue.md` (one agent; every error tile of run `final_r1b` looked at); carried over
  to the final run by `work/scripts/catalogue_map.py 3`.

## 3. State of the lab
`work/STATE.md` (running log), `work/tables/` (all tables), `work/runs/` (predictions of every run), `work/fig/` (figures and error sheets).

# Round 2 (after the referees' reviews and the rebuttal `reports/RESPONSE_1.md`)

Results are triples: AP missed / AT missed / answers on no box. Reference of the development pipeline at the time
the statistics were measured: run `c4_P`, 135/120/62. Final operator: 91/62/138.

## 4. What was tried, in order

| step | idea (commitment) | result | script / run |
|---|---|---|---|
| 19 | session layouts of the physical mines, from referee P's scripts (C11); test harness with composites and re-renderings (C2) | instruments; round-1 operator on the harness in `tests_delivered.md` | `work/r2/layout/`, `work/r2/tests/` |
| 20 | objects as units of the mixture, six ways of pooling evidence (C1) | all worse than round 1 (170/146/286 … 153/163/81) | `work/r2/pipe/m2.py`, runs `c1_*` |
| 21 | A/B of the list law: tail from the top 10% is too noisy; re-weighting by 1 − ρ worsens the ranking | top 30% with censored scale; no second stage | `work/r2/pipe/ab.py`, runs `c4_A1`, `c4_B*` |
| 22 | candidates as units: level-1 list law, level-2 calibration on the band, zero-inflated mixture, priors across frames, Gamma prior on the number of mines, two starts (C1) | 135/120/62; no frame without an answer | `work/r2/pipe/m3.py`, `hyper3.py`, run `c4_P` |
| 23 | Weibull tail; second background component | over-confident (93/82/214); no change | runs `c4_k11`, `c1_bg2` |
| 24 | spacing law with two laws (answered / missed) and growth (C5) | 105/77/88 | `work/r2/pipe/layout.py`, `hyper_layout.py`, run `c4_P_lay` |
| 25 | corrections found while writing the proofs: normalised "shown" law; predictive tail with r; selection of the fit by the objective; deterministic tie rule | 132/116/71 → with spacing 103/71/99 | runs `c6_P`, `c7_P`, `c8_P`, `c9_P` |
| 26 | unit of the prior on the number of mines (candidates, 3.4 per mine) | 118/107/101; with spacing 91/62/138; posterior calibrated against physical mines | `work/r2/pipe/cbar.py`, run `c10_P` |
| 27 | thermal statistic: palette position, one-sided, own extent, with registration (C3, C4; helper) | 321–341 against 317; noon:15 26 → 16 missed with all parts; not adopted | `work/r2/stats/thermal2.py`, runs `th2_V*` |
| 28 | thermal level sets with persistence (C3 competitor; helper) | invariant but 132/255/88; as alternative 134/118/91; not adopted | `work/r2/stats/thermal_ls.py`, runs `ls_LS*` |
| 29 | ring likelihood ratio, no cap, orders through covariance (C7; helper) | 459; 314; 302 (with spacing on the final configuration 298 against 291); not adopted | `work/r2/stats/visible2.py`, runs `vis2_L*`, `c12cov_*` |
| 30 | two-phase frames: illuminant direction removed in log colour; dome concentricity (C8; helper) | 296; with spacing 290 against 291; a misfire doubles a frame's errors and the test is not stable under recolouring; dome 335; not adopted | runs `vis2_P2*`, `vis2_D*`, `c11_*`, `c13_P`, `c12covP2_*` |
| 31 | free closed outline by dynamic programming; frame scale from the answers (C9, C6; helper) | 128/131/57 (316 against 317); scale within ×1.25 in 82–90% of frames | `work/r2/stats/outline.py`, runs `out_*` |
| 32 | size law from the frame's scale (C6) | 281 / 270 against 274; 251 with the true scale; not adopted | `work/r2/pipe/sizelaw*.py`, runs `c7_S*` |
| 33 | colour coordinates: per-channel, floored whitening (C10) | 442 against 320; identical | `work/r2/stats/whiten_var.py`, runs `wh_*` |
| 34 | leave one session out; sensitivity; calibration against physical mines; errors by physical mine | 103/70/127 held out; tables of the report | `work/r2/pipe/loso.py`, `sens.py`, `final_tables.py`, `site_curves.py` |

## 5. Helpers of round 2
Six helper agents, each with one bounded task and a written brief: layouts and accounting (from referee P's
scripts); the test harness; thermal statistic variants and registration; thermal level sets; visible statistic
variants; outline and scale. Their code is in `work/r2/layout/`, `work/r2/tests/`, `work/r2/stats/`, their reports
in `work/r2/tables/*_results.md` and the READMEs. The director wrote the mixture, the spacing law, the size law,
the final operator and every table of the report, and re-measured on the final configuration every helper result
that came within reach of adoption.

## 6. State of the lab
`work/STATE.md` (running log, round-2 section), `work/r2/pipe/README.md` (interface of the development pipeline),
`work/r2/runs/` (one directory per run, with `report.txt`), `work/r2/tables/`, `work/r2/report/` (parts of the
report and `assemble.py`). `operators/round1/` is the frozen round-1 operator, which the development pipeline and
the variant modules load for the statistics; `operators/final/` is self-contained.

# Round 3 (2026-11-28/29): the twelve commitments of `RESPONSE_2.md`

## 7. What was tried, in order
Counts are AP missed / AT missed / answers on no box on the 217 dev frames; "±" is the paired block-bootstrap
standard error of a difference of the sum; "@138" = misses at 138 answers on no box. Full account:
`reports/FINAL_REPORT.md` §7.

| # | idea | result | where |
|---|---|---|---|
| 35 | instruments: paired block bootstrap; implants; partial cover; camera rendering; repaired layouts (R1; helpers) | noise of a count difference about 7–16; mines in view 11.5, not 13.5; 470 mine views without a box | `work/r3/lab.py`, `work/r3/tests/`, `work/r3/layout/` |
| 36 | unit through every prior; priors on the mines in view (R3) | 99/69/122, −1 ± 7.4 | `work/r3/chain.py`, `hyper.py`, run `ladder_inf_1` |
| 37 | tail shape per band (R2) | label-free k ≈ 1; labelled 1.01–1.11; +26 ± 6.8 before the object law, −1 ± 9.0 after | `work/r3/tailshape.py` |
| 38 | object level: per band; geometry grouping; evidence-only; number of candidates as evidence (R2) | 245, 215–220, 220 misses @138 against 201; 1,064 answers on no box: refuted | runs `v_pb`, `t1`–`t6`, `v_lr` |
| 39 | object law pooled over the frame, with one pass weighted by the background probability (R2) | calibrated: 0.50 → 0.50, 0.70 → 0.76 (round 2: 0.59, 0.81); 0 ± 12.7 | `work/r3/model.py: object_level`, run `u_e` |
| 40 | object at its best visible member (R8) | −8 ± 4.5 before registration; nothing after | run `ladder_inf_4` |
| 41 | spacing law: main group, two log-normal laws by border class, honest far tail (R6) | −21 ± 10.2 | `work/r3/model.py: spacing3`, `r6.py` |
| 42 | regularity test at the 5% level (R6 a) | +11 ± 8.4 on dev (+17 ± 7.4 in the final configuration); protects against anchors without a pattern; under a re-rendered thermal image +53 ± 16.1: replaced by #53 | `work/r3/r6.py`, `final/ladder_instr.py` |
| 43 | foreign body as a third population (R6 d) | no answer changes; in the operator at frequency zero | `r6_*.txt` |
| 44 | Gamma prior on the number of mines in the consistent unit | 388 answers on mine-free composites; replaced by the exponential law (146), −2 ± 8.6 on dev; costs 12 misses on few-mine composites and AT mines where the thermal image is degraded | `work/r3/r3_composites.py` |
| 45 | model R weights for the visible statistic; energy term (R4; helper) | −11 ± 12.1; held-out likelihood for it; JPEG +25 ± 8.5: not adopted; energy +27 ± 10 | `work/r3/stats/modelR*.py` |
| 46 | colour outliers: rails out of the moments, zero votes, Winsorising, robust covariance (R5; helper) | no form removes the clipping exposure; zero votes +91 ± 18; not adopted | `work/r3/stats/colour3.py` |
| 47 | registration of the thermal image, ungated (R7 a; helper, ported) | within 2 px in 70% of frames; +8 ± 10.4; adopted | `work/r3/stats/thermal3.py`, `model.py: registration` |
| 48 | warm and cold as exclusive states; palette position (R7 b, c; helper) | +44 ± 18.1; as alternatives morning AT +10 ± 6.5; not adopted | `work/r3/stats/thermal3.py` |
| 49 | two-pass frame scale: dome at the frame's scale, size prior (R9; helper for the field) | morning:10 28 → 24; +28 ± 14 @138; not adopted | `work/r3/stats/dome3.py`, `r9_runs.log` |
| 50 | lightness extremum as a third sensor for small mines (R10; helper) | finds 31 small views; +67 ± 20 answers on no box; not adopted | `work/r3/stats/dot3.py` |
| 51 | two-illuminant colours behind bimodality and `time_of_day` (R11) | target views 47 → 30 missed; +29 ± 12.7, +36 ± 8.3 answers on no box; not adopted | cache `fin2_two`, run `g_two2` |
| 52 | first assembly (test at 5%, R8) | 90/66/148; against round 2 +13 ± 16.4; under a re-rendered thermal image it lost 38 ± 14.3 more than round 2: superseded | `work/r3/final/superseded/test5/`, run `final3`, tables `*_final3*`, `*_r3_test5*` |
| 53 | posterior probability of a pattern in place of the test | dev −6 ± 6.9; camera rendering −19 ± 8.6; rank rendering −24 ± 10.6; held out −13 ± 7.5; random anchors +14 ± 3.6 over no law; adopted | `work/r3/final/gate_tests.py`, `cfg_on_sets.py`; `superseded/visible/`, run `final4` |
| 54 | R8 removed after the implants (thermal-only discs found 56% with it, 77% at the founder) | dev −5 ± 3.3; visible covered −22 ± 6.0; rank rendering +8 ± 3.3 | runs `pl_founder`, `pl_vlink`; `instr_final_r3_founder_implants.md` |
| 55 | final operator | 90/61/142; against round 2 +2 ± 12.8, @138 +0.8 ± 10.0; held out 91/68/151 | `operators/final/`, run `final_r3` (= `final5`) |

## 8. Helpers of round 3
Six helper agents, each with a written brief and the interface of `work/r3/README.md`: repair of the layouts;
instruments (implants, partial cover, camera rendering); model R; colour outliers; thermal sensor; dot sensor and
dome field. Their code is in `work/r3/layout/`, `work/r3/tests/`, `work/r3/stats/`; their reports in
`work/r3/tables/*_results.md`. The director wrote the staging model and laboratory (`work/r3/model.py`, `lab.py`,
`chain.py`), the object law, the spacing law and its gates, the final operator, every table of the report, and
re-measured under the final inference every helper statistic (`work/r3/final/remeasure.py`).

## 9. State of the lab
`work/STATE.md` (running log, round-3 section), `work/r3/README.md`, `work/r3/runs/`, `work/r3/tables/`,
`work/r3/final/` (final assembly and measurement scripts; the staged operator is in `work/r3/final/op/`),
`work/r3/report/` (parts of the report, `fills.py`, `assemble.py`). Operators: `operators/final/` (round 3),
`operators/round2/`, `operators/round1/`; superseded assemblies of round 3 in `work/r3/final/superseded/`.
