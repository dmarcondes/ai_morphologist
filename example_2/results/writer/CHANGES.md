# Changes made by the writer to the lab's operator

Operator: `writer/operator/` (`operator.py`, `model.py`), copied from `lab/operators/final/` and changed in three places.
Each change has a switch in `PARAMS`; with the three switched off the code gives the lab's answer on every training
frame (0 frames differ; `scripts/s15_changes_ladder.sh`, output `work/changes_ladder.txt`).

This is the second version. The first version (reviewed in `writer_review/REVIEW.md`) had a fourth change, to the border
of the ring statistic. It is withdrawn; the reasons are in the section "Withdrawn" below and in `RESPONSE.md`.

Errors are the three kinds of `PROBLEM.md`, never added: AP not found | AT not found | answer points that found no
mine, on the 217 training frames (399 AP and 1,364 AT boxes). Differences carry the standard error of a block
bootstrap over groups of ten consecutive frames (`scripts/s11_compare.py`); the frames of a session show the same mines,
so these standard errors are likely too small.

| | AP not found | AT not found | false points | difference AP; AT; false |
|---|---|---|---|---|
| lab's operator (organiser's run reproduced) | 90 | 61 | 142 | |
| change 1 alone | 88 | 60 | 143 | -2 ± 1.4; -1 ± 1.0; +1 ± 2.2 (against the lab) |
| change 2 alone (c = 2.96, the value of its definition on the lab's operator) | 92 | 59 | 142 | +2 ± 1.9; -2 ± 1.3; 0 ± 2.4 |
| change 3 alone | 82 | 57 | 155 | -8 ± 3.0; -4 ± 2.3; +13 ± 4.3 |
| all three: the writer's operator (c = 2.83) | 84 | 58 | 151 | -6 ± 3.2; -3 ± 2.5; +9 ± 2.7 |
| the writer's operator without change 3 | 92 | 59 | 142 | change 3 inside the operator: -8 ± 3.6; -1 ± 2.2; +9 ± 3.6 |

By session, the writer's operator: morning 18 | 39 | 69, noon 49 | 2 | 29, afternoon 17 | 17 | 53
(lab: 19 | 42 | 64, 50 | 2 | 29, 21 | 17 | 49).

None of the three was chosen by running the operator against the targets. Each was decided on a proof or on the stated
definition of a constant, and its effect was measured afterwards. What was built and rejected on measurements of the
training frames is declared in the last two sections.

## 1. Thermal tail shapes (`PARAMS['tail_shape']['Th']`: 1.11, 1.07, 1.02, 1.08 -> 1.11, 1.08, 1.02, 1.09)

- **Issue.** The lab's report says the eight tail shapes were estimated on the statistics of the delivered operator.
  They were estimated on the statistics of an earlier operator (cache `base`: round-2 statistics, no offset step).
- **Correction.** The lab's estimator (`lab/work/r3/tailshape.py`, lines 44-63) applied to the candidate tables of the
  writer's operator (`scripts/s32_tailshape.py` on `work/run_w3`): V 1.01, 1.03, 1.04, 1.10; Th 1.11, 1.08, 1.02, 1.09.
  These are the installed values, so the estimate is at its own fixed point.
- **Uncertainty.** Bootstrap standard deviation over frames 0.006 to 0.009 per shape: a step of 0.01 is about one
  standard deviation. The lab's referees found a spread of up to 0.10 with a session left out and a strong sensitivity
  (129 false points with all shapes at 1.00, 227 with all at 1.10, on the lab's operator).
- **History.** In the first version the operator had another border step (the arc form), on whose statistics the
  estimator gives V band 3 = 1.09 and the lab's thermal values (reviewer, `writer_review/tailshape/`). The installed
  values were then not those of the delivered operator. With the lab's border step restored they are.
- **Effect alone.** 88 | 60 | 143.

## 2. The constant c, "candidates per mine" (`PARAMS['unit_c']`: 3.48 -> 2.83)

- **Issue.** The report defines c as the sum of the candidate posteriors divided by the sum of the object posteriors
  and calls 3.48 self-consistent. By that definition the lab's operator has c = 2.962 (`scripts/s12_unit_c.py` on
  `work/run_lab_final`); 3.48 is the value of the round-2 objects.
- **Correction.** The value of the definition on the writer's operator: 2.83 (ratio 2.827 at c = 2.83, `work/run_w3`).
  No target is used. The ratio hardly depends on the c used to compute it (2.824 to 2.828 for c in 2.5..3.48, measured
  by the reviewer on the first version), so "fixed point" claims little.
- **Effect alone.** With c = 2.96 on the lab's operator: 92 | 59 | 142.

## 3. The number of mines integrated out of the object posterior (`PARAMS['mu_integrated']`: new, True)

- **Issue.** The report calls the score the posterior probability that an object is a mine. `object_posterior`
  returned the probability given the most probable number of mines. With the mode at zero every score of the frame
  collapses whatever the evidence, so the score is not on one scale across frames, which `PROBLEM.md` asks.
- **Correction.** `_integrate_mu`: the posterior probability under the stated model, with the expected number of mines
  integrated against its posterior (Proposition 13 of the report), by a quadrature of 400 points in ln(mu); 3,200
  points change no log-odds of absolute value below 5 by 1e-4 (`scripts/s28_quadrature.py`). a and q stay at their
  modes. The probability is clipped to [1e-12, 1 - 1e-12].
- **Effect.** Alone on the lab's operator 82 | 57 | 155. Inside the writer's operator: 9 more boxes found, 9 more
  false points. The frames in which it matters: f0191 (best object, on a box, -7.7 -> -0.2), f0195 (best object, on
  no box, -9.1 -> -1.4), f0164 (best object, on a box, -0.6 -> +0.6, answered) (`scripts/s26_score_scale.py`).
- **What it leaves open.** The integral is against the exponential prior, which the site counts reject and whose
  shape the lab chose for the behaviour of the mode; with mu integrated nothing but convention supports the shape. On
  the lab's composites without boxed mines the reviewer measured 171 answers in 34 frames with the change and 167 in 32
  without it (lab's operator: 146 in 31); on composites with 1 to 3 boxes, on the first version, 9 more false points
  with the change (`writer_review/minefree/`). I did not run the composites.

## Withdrawn after the review: rings cut by the frame (`PARAMS['ring_border']`, now 'reflect', the lab's form)

- **The defect is real.** The lab's code reflects the two components (cos 2θ, sin 2θ) of the orientation field as
  scalars. For a centre on the border it computes (2/N) Σ w cos 2θ' cos 2φ' over the half ring inside, which gives a rim
  cut in half one half of its statistic (Proposition 6 (i)). The lab's account ("a reflected border") does not say so.
- **The first version's correction** was the arc form, Σ_in w cos ψ / sqrt(N · N_in), justified by its background
  variance being that of a full ring.
- **Why it is withdrawn.** The step does not use the variance; it uses the upper tail of the law of A over the frame.
  The reviewer measured, and `scripts/s33_border_tails.py` reproduces, that on the border rows the share of background
  pixels with V > ln 10 + 4 is 1.56 to 1.96 times the interior's with the arc form (lab's form: 0.39, 0.47, 1.12,
  1.83, 2.29 at r = 2.0, 3.1, 6.1, 11.9, 23.3), while the standard deviation ratio is 0.96 to 0.99.
- **The repair tried.** The law of the arc statistic read by border zone (`PARAMS['border_law']`): tail ratios 0.86 to
  1.36 on the border rows, 1.24 to 1.71 between 1 px and r/2. Downstream it is worse, not better.

| on the writer's operator | AP n.f. | AT n.f. | false | border boxes found (of 104) | false points within 8 px of the border |
|---|---|---|---|---|---|
| lab's border form (kept) | 84 | 58 | 151 | 85 | 11 |
| arc form (first version; with the other three changes this was the delivered 80 \| 60 \| 163) | 80 | 60 | 163 | 91 | 21 |
| arc form, law by border zone | 86 | 58 | 173 | 87 | 25 |

- **Decision.** Neither alternative has the property the step needs. The lab's form is restored and its defect is
  stated in the report (Proposition 6, failure F5). This decision uses the tails and the counts of the training
  frames and is declared as such. Both alternatives remain in `model.py` behind switches that are off, so that the
  table can be re-run.

## Tried and not kept (decisions taken on the training frames, declared as such)

- **Arc form of the border, and its law by zone:** above.
- **Border margin for the arc form** (first session): leaving out the votes of the pixels within two derivative scales
  of the border. 84 | 61 | 166 against 80 | 60 | 163 for the arc form without it. Rejected then on the training counts,
  with the wrong reason that the standard deviations showed no bias at the border: the bias is in the tail. The code of
  this variant is no longer in `model.py`.
- **Order of the trials** (asked by the reviewer): change 3 alone; changes 1 to 3 with the lab's border (84 | 58 | 151);
  the same with the arc form (80 | 60 | 163); the margin variant; then the first ladder. The complete operator was thus
  seen with both border forms before the first report, and the form kept then had more false points. The intermediate
  folders of these trials (`work/ev_k2`, `ev_w_arc`, `ev_w_arc2`, `ev_c4`) were removed when the ladder was rebuilt for
  this version; the reviewer's copies and timeline are in `writer_review/rerunB/`.

## Not changed, corrected in the account only

See `NOTES_FOR_AUTHORS.md`: the score depends on the size of the object; the two branches of the thermal scalar are
two different statistics; the offset's search bound is reached; the probability of a pattern is computed once and the
spacing iteration cycles in seven frames; the exponential law of the number of mines; the border step; the constants
and choices reached on counts; the Beta priors parametrised by their mode. The priors, the spacing laws and the law of
ln cv were estimated with the lab's operator and not re-estimated.
