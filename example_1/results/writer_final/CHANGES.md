# Changes made by the writer

Base: `lab/operators/final/` (8 files). Result: `writer/operator/` (the same 8 files; `body.py` and `views.py` are
byte-identical to the lab's). The report gives the reasons in Section 6; this file lists the changes one by one with
their measured effect on the 38 training women.

The four kinds of error are never added. They are written below in the order of the problem card:

    women with a suspicious region left undiagnosed / women without one diagnosed /
    target regions not found / answer regions that found none

| Operator | Errors on the training data | Source |
|---|---|---|
| lab's final operator | 0 / 2 / 5 / 14 | `work/runs/lab`, `work/eval_lab.txt` |
| writer's operator (C1 + C2 + C3) | 0 / 3 / 5 / 16 | `work/runs/final`, `work/eval_final.txt` |

**No change was chosen by running the operator against the targets.** Each change was decided on the code or on a
proof; the effect was measured afterwards and is reported whatever its sign. The one change that alters the answer (C3)
makes the training errors worse and was kept. C3 contains one judgement that the proof does not fix, the equal division
of the level between its two statistics; the whole effect of C3 on the training data rests on it (see C3 below). It was
not examined when it was fixed and was not changed after the review, so it is not a choice made against the targets,
but the reader should know that another division, equally proved, gives the lab's outputs.

How the effects were measured. `scripts/replay.py` passes the tables saved by a run of the front end (objects, bodies,
groups) through the back end of a given operator directory. Replaying the lab's tables through the lab's back end
reproduces the lab's run on all 152 images, with the saved groups (`work/runs/replay_lab`,
`work/cmp_replaylab_vs_lab.txt`) and with the groups recomputed (`work/runs/replay_lab_rg`,
`work/cmp_replaylabrg_vs_lab.txt`), so a replay measures a change of the back end exactly. Comparisons are made by `scripts/compare_runs.py` (label images, region scores and calcification rows equal to
1e-9) and errors are counted by `scripts/evaluate.py`.

## C1. Code that is never run was removed

Reason: with the delivered values of the switches these branches are not reached; the code read should be the code run.
Decided on the code.

| File | Removed |
|---|---|
| `detect.py` (222 -> 192 lines) | the constant `RB` (window of the earlier bodies), the switches `FINE_MASK`, `ABS_GRID` and the branches of the earlier breast mask and of the earlier alignment of the pyramid; the columns `barea`, `bext`, `leak`, `h0`, `h1`, `h2`, `h3` of the grain table (the half-contrast bodies; `COLS` goes from 22 to 15 columns) and the code that filled them |
| `groups.py` (110 -> 97) | the negative-binomial ("cox") null, its table `C2`, and the argument `null=` of `best_discs` and `regions` that selected it |
| `morpho.py` (178 -> 141) | the function `bodies` (bodies of an earlier round) |
| `particles.py` (155 -> 104) | the switches `SHRINK`, `SHAPE` and `COARSE` with the branches they closed; the constants `RAD_MERGE`, `DELTA_COARSE`, `S_OBJ`; the functions `merge_octaves`, `particles` and `evidence`; the unshrunk branch of `score`, with its fallback `if np.isnan(b)` for a cell with too few grains. The signature of `tail_fit` changed: the lab's was `tail_fit(v, t0=T0, cell=None)`, it is now `tail_fit(v, cell, t0=T0)`, the cell being required since the shrunk scale needs it |
| `temporal.py` | `OLD_NIPPLE` and `nipple_deepest` as an alternative nipple; the branch `ONE_TO_ONE = False`; `_pb_tail` (replaced under C3) |
| `operator.py` (189 -> 190) | nothing removed; docstring and comments corrected (the calcification threshold is ln 7, not ln 12 as one comment said) |

Measured effect: none. The full run of `writer/operator/` on the 152 images is identical to the replay of the lab's
saved tables through the back end with C2 and C3 (`work/cmp_final_vs_c23.txt`: 0 of 152 images differ). The front end
therefore produces the same tables with and without the removed code.

## C2. The probability in the registration index

`temporal.py`, `register`: `p = min(1.0, nq*np.pi*res*res/max(area, 1.0))` in place of
`1 - exp(-nq*pi*res^2/area)`.

Reason (a proof): the prior landmarks are thinned to a hard core of 2 RES, so their discs of radius RES are disjoint
and the probability that a uniform point lies within RES of one of them is the covered share, exactly. The Poisson
value is smaller and made the index too small. The index is still not a bound (report, Section 3.10).

Measured effect: the index of the 76 pairs of exams grows by a factor between 1.001 and 1.07; no pair changes side at
the level 1 or at the level 0.01; no output changes (`work/runs/v_c2_regp` is identical to `work/runs/lab` on 152
images, `work/cmp_c2regp_vs_lab.txt`; `scripts/m_time.py`). Errors: 0 / 2 / 5 / 14, unchanged.

## C3. The test "it was there" (registered rule)

`temporal.py`: new functions `object_points`, `_distinct` (maximum bipartite matching), `_esym_min`; `Pair.group` now
returns `k, n_old, pe, n_new, n_gone, pi, pc, nu, pa, pb` with `pe = min(1.0, 2*min(pa, pb))`.

What the lab's code did: it counted as old every member of a recent group that lay inside the extent of a prior body or
had a trace of its own, and computed `pe` as the tail of a sum of independent indicators with probabilities
`1 - exp(-lambda*pi*(RES + rho_i)^2)`, lambda the density of the prior traces over the whole mask.

Reason (the lab's proof fails for its code; a statistic with a proved level replaces it):

1. several members inside one prior body were each counted, although under the null they fall there together;
2. the probability of a member ignored the radii of the prior bodies;
3. the argument "the matching can only lower the count" bounds the wrong way once extents are added;
4. a trace can lie only where an object can: the area of the null is the breast less the excluded band, not the mask.

What the code does now: two statistics, with the level divided equally between them (`2*min(pa, pb)`). `nu` is the largest number of members paired with
distinct traces at their places, with the bound `min_j e_j(q_1..q_k)` (elementary symmetric polynomials of the
per-member probabilities, global and local area); `B` is the event that every member lies within the extent of a prior
body, with the bound `pi * sum(sigma_j^2) / |Q|` (global and local). Proposition 14 of the report proves
`P(min(pa/w, pb/(1-w)) <= alpha) <= alpha` under the null for every division `w` fixed in advance; the code has
`w = 1/2`, which is a judgement and not part of the proof. The rule, its level `ALPHA_E = 0.01` and the count test `pc > 1/2` are
unchanged.

Measured effect (`work/cmp_final_vs_lab.txt`, `scripts/m_time.py`, `scripts/lab_rule.py`, `scripts/m_errors.py`):

- Of the 29 groups that reach the rule, the lab's rule dismissed four (w09 CC, w25 CC, w38 CC, w38 MLO); the proved
  one dismisses two (w09 CC, P_e 2.3e-4; w25 CC, P_e 1.45e-3).
- The two groups of w38 are kept: three objects on one large calcification that was one body at the prior exam
  (nu = 1; P_e 0.017 in CC through `B`, 0.77 in MLO). Both are answered through the pair, with final score 0.86.
- Only the two recent images of w38 differ from the lab's run; every other output is identical.
- Errors: 0 / 2 / 5 / 14 -> 0 / 3 / 5 / 16. One more woman without a target is diagnosed (w38) and two more answer
  regions find no target. Women with targets and targets found are unchanged.
- The count `pc` decides one group of the 29, the strongest of w23 CC (P_e 0.0099, 7 new members, P_c 0.007): it is in
  a target and is kept. It decided the same group, and no other, in the lab's run (P_e 0.0023 there;
  `scripts/lab_rule.py`, `work/lab_rule.txt`).
- Foreign priors (each of the 63 groups of the recent images against the prior image of each other woman, where
  every dismissal is false; `scripts/m_time.py` with each operator directory):

  | Rule | P_e <= 0.01, all 2331 tests | dismissed | P_e <= 0.01, registered foreign pairs | dismissed | own pairs dismissed | Output |
  |---|---|---|---|---|---|---|
  | lab's rule | 26 (1.1 %; exact 95 % interval 0.7 to 1.6) | 16 | 3 of 231 | 1 | 4 of 29 | `work/m_time_lab.txt` |
  | proved rule, w = 1/2 (delivered) | 2 (0.09 %; 0.01 to 0.31) | 1 | 0 of 228 | 0 | 2 of 29 | `work/m_time.txt` |
  | proved rule, w = 0.1 (not delivered) | 1 (0.04 %; 0.00 to 0.24) | 1 | 0 of 228 | 0 | 3 of 29 | `work/m_time_split.txt` |

  The intervals treat the tests as independent, which they are not. The lab's small values are too small (9 tests
  with P_e < 0.001 where a valid probability allows 2.3 in expectation, three below 1e-5), but at the threshold 0.01
  its measured rate is its nominal level.

The division of the level (found in the review, not before). The group of w38 CC is kept because `pe = 2*pb = 0.017`,
while the proved bound of the event `B` alone is `pb = 0.0084`, under the level (`scripts/event_B.py`,
`work/event_B.txt`). With the level divided as 0.001 for `nu` and 0.009 for `B` (w = 0.1) that group is dismissed, the
MLO group loses its partner, and the outputs are identical to the lab's on the 152 images, with errors 0 / 2 / 5 / 14
(operator copy `work/variants/split`, one line changed; `work/runs/v_split`, `work/cmp_split_vs_lab.txt`,
`work/eval_v_split.txt`). The cost of C3 on the training data is
therefore the cost of `w = 1/2`. I kept `w = 1/2`: it was fixed before any outcome was examined, and any other value
chosen now would be chosen with w38 known. The variant is recorded here so that the authors can decide otherwise.

Why C3 was kept although it costs errors here: the lab's proof fails for its code in the ways listed above, and its
outcome on w38 comes from counting three members on the evidence of one prior body. This is a reason of proof, not of
measured error: the level of the lab's rule is not proved, but measured on foreign priors it is not shown to exceed
its nominal value at the threshold used. The loss is announced in the report as predicted failure F11, which also
states that the event `B` has no tolerance for the registration error (in w38 MLO it fails by 0.33 mm in one member).
The repair belongs in the objects (one calcification, one object); I did not attempt it, because I could only have
chosen it by its effect on the targets.

## Prepared and void

Below the floor `T0` the code continues the tail as an exponential of scale one (`particles.ln_tail`), which
Proposition 8 does not cover. I prepared a change and measured first: none of the 38 826 objects of the 152 images is
scored there (`scripts/below_t0.py`, `work/below_t0.txt`). The code was left as it is.

## Not changed, although found wanting

These are reported in the report and in `NOTES_FOR_AUTHORS.md`; a change could only have been chosen by its effect on
the targets, so none was made.

- The crossing correction subtracts the height of any structure read outside its two windows, not only of a second
  fibre (report, Proposition 6 and failure F5).
- The scores of answered fine calcifications lie on a linear continuation of the tail tables (Section 3.6).
- The rules `stable` and `old` have no proved level (Section 3.10); the threshold of `old` does not restrict. The
  constant `SD_S = 3.9` of its test of increase rests on pairs most of which lie in targets; with the lab's second
  estimate 11.9 the outputs are identical on the 152 images (`work/runs/v_sds119`, `work/cmp_sds119_vs_final.txt`,
  `work/eval_v_sds119.txt`). Measured, not adopted.
- The body test admits more tissue chains than its null allows, or the paint is incomplete there (Assumption A6).
- All constants, including those the lab found by reading the errors on these women, keep the lab's values.

## Changes to the account (not to the code)

Listed in Section 6.2 of the report and, claim by claim, in `work/AGAINST_LAB.md`.
