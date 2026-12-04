# Response to the review

Answer to `writer_review/REVIEW.md`, finding by finding. Each finding is either corrected, with the place of the
correction and the script and output that carry the numbers, or contested with evidence. Section, proposition and
failure numbers are those of the revised `REPORT.tex` (50 pages). The report is built from `tex/NN_*.tex` by
`scripts/build_report.sh`; file names below refer to those section files.

Errors are written in the order of the problem card and never added: women with a suspicious region left undiagnosed /
women without one diagnosed / target regions not found / answer regions that found none.

## What did not change

**The operator.** `writer/operator/` is byte for byte the operator that was reviewed and that the organiser ran
(`md5sum -c work/operator_md5.txt`: eight files OK). Its training errors are 0 / 3 / 5 / 16, in my run and in the
organiser's (`organiser_run/summary.json`). No finding shows an error in the code. Finding 1 shows a judgement in
it that I had not declared; I declare it and keep its value, for the reason given under finding 1.

**The predicted failures.** There are still fifteen, F1 to F15, with the same subjects. Two statements were wrong or
incomplete and are corrected now, before they are fixed: F11 (finding 1) and F10 (finding 8). The texts under F2,
F3, F4, F10, F12 and F13 have corrected numbers (finding 9). No failure was removed and none was added.

## Summary of the answer

| Finding | Answer |
|---|---|
| 1. w38 is lost by the equal division of the level, not by the proof | Accepted in full. Report, `CHANGES.md` and notes corrected; division declared (class J), kept at 1/2 |
| 2. "Its level is unknown" | Accepted in full. The lab's rule measured; table added; the reason for keeping C3 restated |
| 3. C3 otherwise sound; inaccuracies of `CHANGES.md` | Accepted. Items named; three comparisons saved |
| 4. Proposition 3, last clause false | Accepted. Statement and proof corrected; counterexample in a script; journal version read |
| 5. Scripts | Accepted. Two scripts fixed and rerun; sources corrected; stale files deleted |
| 6. Four estimates adopted without a check | Accepted. Reproduced; origin, file and material stated; caveats carried; one detail of the review made precise |
| 7. Constants missing from the table | Accepted. Fourteen rows added |
| 8. An exception gives an empty answer | Accepted, with one correction to the review's description of the code |
| 9. Numbers | Accepted, all fifteen items |
| 10. Points not objected to | No answer needed |

I contest nothing of substance. Two details of the review are made more exact below (findings 6 and 8).

## Finding 1. The division of the level

The review is right, and my text was wrong in three places: "the price of the proved level", "can never vouch", and
the account of the MLO view in F11.

**Checked.** `scripts/event_B.py` (new) recomputes the event `B` and its bound for the 29 groups that reach the rule
(`work/event_B.txt`). w38 CC: `B` holds, `P_B = 0.00841`, `P_e = 2 P_B = 0.0168`; two prior bodies lie within 20 mm
(4.5 and 6.1 mm², 10.6 mm² in all), and the body under the group is 2.4 mm across. w38 MLO: `B` fails, one member
lies 1.52 mm from the centre of a prior body of radius 1.18 mm, 0.33 mm outside; `P_e = 2 P_A = 0.77`; had `B` held,
`P_B` would be 0.0078. I made the variant with the single line `min(10*pa, pb/0.9)` (`work/variants/split`) and
replayed it: the outputs are identical to the lab's on the 152 images (`work/cmp_split_vs_lab.txt`), errors
0 / 2 / 5 / 14 (`work/eval_v_split.txt`). On foreign priors it passes 1 of 2331 tests and 0 of 228 registered ones,
and on the women's own pairs it dismisses w09 CC, w25 CC and w38 CC (`work/m_time_split.txt`). All of this agrees
with the review.

**Corrected.**

- Section 3.10 (`33_time.tex`). Proposition 14 now states and proves the level for every division fixed in advance:
  `P(min(P_A/w, P_B/(1-w)) <= alpha) <= alpha` for every `w` in (0,1); `P_e` is the case `w = 1/2`. After the rule
  the text says that the equal division is a judgement and that one outcome depends on it. A new paragraph says that
  `B` has no tolerance, with the two w38 groups and with what a tolerance would cost (with radii `sigma + RES` the
  bounds are 0.054 and 0.053 in the two views, above the level under any division).
- Section 6 (`60_changes.tex`). "Each at half the level" is replaced; a new paragraph says that what loses w38 is the
  equal division and not the proof, gives the variant and its outputs, and says that the dependence was found in the
  review.
- Failure F11 (`50_failures.tex`). The statement is now: a calcification broken into three objects or more, which
  was one body at the prior exam with no other trace at its members, is removed only when every member lies within
  the radius of a prior body about its carried centre, with no allowance for the error of registration, and
  `2 P_B <= 0.01`, which needs the prior bodies within 20 mm to cover at most 6.3 mm² in all. The text proves that
  `nu = 1` cannot dismiss such a group (each `q_i >= RES²/R_loc² = 0.01`, so `P_A >= 0.03` for three members), says
  that the factor 2 is the division and that nine tenths of the level for `B` would allow 11.3 mm², and gives the two
  views of w38 correctly. "The price of the proved level" and "can never vouch" are removed.
- Table of constants: row "division w = 1/2", class J.
- Table 1 (caption) and Section 7.2 name the equal division where they name the cause of w38.
- `CHANGES.md` (C3) and `NOTES_FOR_AUTHORS.md` (item 3.1): the same, with the variant and its files.

**The decision.** I keep `w = 1/2` and the operator unchanged. The value was fixed before any outcome was examined.
Any other value chosen now would be chosen with w38 known, on one woman, and would have to be declared as found by
search. The report says that it is the default and that on these women it costs one woman without a target diagnosed
and two answer regions without a target. The alternative and its measured rates are recorded for the authors.

## Finding 2. The level of the lab's rule

Accepted. I had the means to measure it and did not.

**Checked.** `scripts/m_time.py` run on the lab's operator and the lab's run (`work/m_time_lab.txt`): `P_e <= 0.01`
in 26 of 2331 foreign tests (exact 95 % interval 0.73 to 1.63 %), 16 dismissed; 3 of 231 registered, 1 dismissed;
9 tests with `P_e < 0.001` where 2.3 are expected, three below 1e-5. The proved rule: 2 of 2331, 1 dismissed, 0 of
228 (`work/m_time.txt`). These are the review's numbers.

**Corrected.**

- Section 6: new Table 6 with the three rules (lab's; proved with `w = 1/2`; proved with `w = 0.1`), on all foreign
  tests, on the registered ones and on the women's own pairs. "Its level is unknown" is replaced by: the level is
  not proved; its small values are too small; at the threshold used it passes 1.1 %, its nominal level; the proved
  rule passes 0.09 %. The choice is stated as the review asks: a proved rule that uses a tenth of its level against
  an unproved rule that the only available control does not show to err more often than stated. I keep the proved
  rule because the lab's proof fails for its code in two ways; the report says that this is a reason of proof and not
  of measured error, that it has a cost on the training data, and that `stable` and `old` are in the same position as
  the lab's rule and are kept.
- Section 3.10: the measured rate of the proved rule is given as a share of its level ("about a tenth"), with the
  remark that the tests are not independent.
- `CHANGES.md`: the same table, and "no stated level" replaced.
- `NOTES_FOR_AUTHORS.md`, item 3.1: rewritten. It no longer tells the authors that the lab's rule has an unknown
  level; it gives both rates and says that returning to the lab's rule would be defensible if the report says so.

## Finding 3. `CHANGES.md`

Accepted.

- The three comparisons that `CHANGES.md` asserted without a saved output are now saved, each "152 images compared,
  0 differ": `work/cmp_c2regp_vs_lab.txt`, `work/cmp_replaylab_vs_lab.txt`, `work/cmp_replaylabrg_vs_lab.txt`
  (`scripts/compare_runs.py`). `CHANGES.md` cites them.
- `tail_fit`: the signature did change, from `tail_fit(v, t0=T0, cell=None)` to `tail_fit(v, cell, t0=T0)`.
  `CHANGES.md` now says so.
- Named in `CHANGES.md` now: the functions `particles` and `evidence`; the switch `COARSE` and its branch; the
  fallback `if np.isnan(b)` of the unshrunk branch; the constant `RB`; the columns `barea`, `bext`, `leak`, `h0` to
  `h3` (`COLS` from 22 to 15); the argument `null=` of `best_discs` and `regions`. I checked each against
  `lab/operators/final/`.
- `CHANGES.md` now states at its head that C3 holds one judgement that the proof does not fix, and what rests on it.

## Finding 4. Proposition 3

Accepted. The error was in my proof: the points of `g` matched to points of `f` of persistence at most 2ε were left
out, and they can have persistence up to 4ε.

- `30_front.tex`: I did not patch the clause with the bound 4ε that the review proposes; I restated the proposition
  as what the cited theorem gives and no more. There is a one-to-one correspondence between a subset of the maxima of
  `f` and a subset of those of `g`; corresponding maxima have dynamics that differ by at most 2ε; a maximum without a
  correspondent has dynamics at most 2ε. Hence a maximum of either image with dynamics above d + 2ε corresponds to
  one of the other with dynamics above d. The proof is the bottleneck matching, and no point is left out of it.
- The text after the proposition draws the two consequences that are true. A calcification with dynamics above
  h0 + 2ε yields a grain. A perturbation bounded by ε < h0/2 makes no more grains than `f` has maxima with dynamics
  above h0 − 2ε, and it can make a grain from a maximum of `f` whose dynamics lies between h0 − 2ε and h0. The false
  claim, that such a perturbation makes no grain of its own, is removed. The text says that the maxima of `g` whose
  correspondent is below 2ε can reach 4ε, and gives the review's counterexample. The review's condition ε < h0/4 is
  the case in which no such maximum passes h0; it follows from the statement and I did not add it as a separate
  clause.
- `scripts/check_dynamics.py` (new) runs the counterexample through the operator's own `morpho.dynamics`
  (`work/check_dynamics.txt`): the profiles (10, 5, 7) and (10, 4, 8) on a floor of 2 have second maxima of dynamics
  2 and 4; with `h0 = 2.5` the first has one grain and the second two.
- The journal version of the cited paper was opened and pages 103 to 109 read. The "Main Theorem" is on p. 109, with
  the same statement as in the conference version. The citation gives the page; the bibliography, the notes (Section
  4) and `work/references_checked.md` (entry 7) record what was read.

Nothing downstream used the clause, as the review says.

## Finding 5. Scripts

Accepted.

- `scripts/h_body_loss.py`: the four references to `D.ABS_GRID` are removed; the default operator is
  `writer/operator`; the header prints the operator. Rerun: `work/h_body_loss.txt` differs from the earlier output
  (kept as `work/h_body_loss_lab.txt`) in header lines only. The note `work/h_body_loss.md` has the line numbers of
  the delivered operator and a note at its head on three passages that described the lab's code.
- `scripts/m_noise.py`: prints the operator path; default `writer/operator`. Rerun: `work/m_noise.txt` differs from
  `work/m_noise_lab.txt` in header lines only.
- `scripts/m_groups.py`: its default operator was also `work/variants/lab`; it is now `writer/operator`. The output
  cited by the report (`work/m_groups_final.txt`) was already made with the delivered operator and equals the lab's
  (`work/m_groups.txt`) but for the header.
- Time and memory (Section 7): cited to `scripts/m_errors.py` (`work/m_errors.txt`, section (e)); the organiser's
  figures are given beside mine (median 45 s, at most 101 s; median 0.9 GB, at most 1.3 GB); the text says that these
  are measurements and not bounds. Section 7 also says that the organiser's run gives the same four counts with no
  error raised.
- `work/minimal_group.log` and `work/minimal_group_edge.txt` were stale and are deleted. Table 5 equals
  `work/minimal_group.txt`.
- The record of the reruns is `work/check_scripts_rerun.md`.

The review's item on the figure scripts is marked pending there; I have nothing to answer. The figures were not
rebuilt in this revision: the operator and the runs are unchanged, and only captions changed.

## Finding 6. The four estimates of the lab

Accepted. The reason I had written in `work/AGAINST_LAB.md` was no reason, and is corrected there.

**Checked.** `scripts/lab_estimates.sh` (new) runs copies of the lab's scripts, path lines only changed, from the
lab's saved caches (`work/lab_estimates/`, record in `work/check_lab_estimates.md`). `k21_front.py x1` gives the 24
numbers of `B_PRIOR`; `k21_shape.py x1` the 120 entries of `G_SHAPE`; `k10_new.py b3` the counts 0 of 30 and 1 of 34
of `Q_NEW`; `time14.py` gives 3.91 for `SD_S`. The caches were not regenerated: the check is of the arithmetic and
the origin.

**Corrected.**

- Section 4 (`40_constants.tex`): the paragraph on class E is rewritten. For each estimate it gives the script, the
  output file, the material and what it is conditional on. `B_PRIOR`: the 76 prior images, every grain of the cell,
  paint included (my first version said "away from the paint", which is true of `G_SHAPE` only; Section 2 is
  corrected too). `G_SHAPE`: tissue grains at 8 px or more from the paint and outside bodies, scaled by the shrunk
  scale, hence conditional on `B_PRIOR`. `Q_NEW`: counted on a cache earlier than the final one. `SD_S`: from
  `time14.py`, second estimate in `time13.txt`. The text warns that the lab's folder holds outputs of earlier runs
  with other values and names the files that equal the code.
- Section 4: the dependence of the scale on the floor is now 17 to 26 % and 4 to 9 %, from `k21_front_x1.txt`, the
  run that gave the priors.
- Section 3.10: the caveat on `SD_S` is carried: 87 differences in 14 pairs of images of 10 women, 58 inside
  targets, 43 one to one, second estimate 11.9. What the rule `old` does under it is measured: with `SD_S = 11.9` the
  outputs are identical on the 152 images (`work/variants/sds119`, `work/cmp_sds119_vs_final.txt`,
  `work/eval_v_sds119.txt`), because the test of increase keeps no group under either value (the three groups with
  all members matched have z = -0.99, -1.60 and 0.35 with 3.9; `scripts/derived_numbers.py`, part 5).
- Section 3.10: `Q_NEW`. The number is given, not "agrees in size": the lab's 64 trials are 34 exchanged with one
  event and 30 forward with none, the 30 being 32 less the two painted bodies of w18; the limit 0.072 is called
  one-sided.
- `NOTES_FOR_AUTHORS.md`, item 3.2: rewritten with the four origins.

**One detail made more exact.** The review reads my recount as "0 of 41 forward outside targets and 1 of 40
exchanged", giving 1.5/82 = 0.018 and a score of 0.23 for w18. The 41 are all the bodies tested forward; three are
called new and all three are in targets (`work/m_time.txt`, last lines). So 41 is not a number of trials outside
targets, and I do not present it as one. The report gives 1.5/82 as the estimate "with all 81 tested bodies as
trials". It also gives what the review did not ask: with the exchanged trials alone, which are the only ones where
every body called new is false by construction, the estimate is 1.5/35 = 0.043 (lab) or 1.5/41 = 0.037 (mine), and
under either w18, with eight bodies tested, scores below zero (-0.14 and -0.07; `scripts/derived_numbers.py`, part
4). The adopted value is not contradicted, but the woman with the smallest margin is found or lost according to
which trials are admitted. This is said in Sections 3.10 and 4 and in the notes.

## Finding 7. Constants

Accepted. I checked each in the code and added it to Table 4 with its class:

| Row added | Value | Class | Code |
|---|---|---|---|
| field | air is the mode under 1000; tissue between air + 40 and 4090 | J | `detect.py:35-36` |
| dead row | 0.5 % | J | `detect.py:39` |
| level classes | a class under 200 sampled pixels is skipped | J | `detect.py:81` |
| erosion | max(4, 30 // 2^k) px | J | `detect.py:154` |
| scale of Γ* | 0.5 in an image with fewer than 30 chains | J | `body.py:374` |
| 0.761 | 2 N(√(2 ln 2)) − 1 | D (Proposition 11) | `body.py:97` |
| rings | at most 600 per chain | J | `body.py:204, 270` |
| cap of p_g | 1/2 | J | `groups.py:44` |
| division w | 1/2 | J | `temporal.py:340` |
| `temporal.R_LOC` | 20 mm | J | `temporal.py:144` |
| growth | estimator (u_R + 1/2)/(u_R + u_Q + 1) | J | `temporal.py:341` |
| threshold of `old` | 1 | J | `temporal.py:137` |
| `REGION_THRESHOLD` | 0 | D (each kind at its allowance) | `operator.py:35` |
| `RHO_MIN` | floor of 3 px of a drawn radius | J | `operator.py:78` |

The sentence before the table now says that it lists the named constants and the literal numbers of the code that
act on the answer. The floor of 3 px is also described in Section 3.12, where the text on the drawn region now
follows `operator.draw` exactly.

## Finding 8. Exceptions

Accepted: the report did not describe this behaviour and no failure listed it.

- Section 3.12 has a new paragraph, "When a step fails", written from the code (`operator.py:154-187`), and says that
  it describes the code and no experiment.
- Failure F10 now includes it in its statement and in its text, with the sentence that the operator was never run on
  an input that makes a step fail, and that a woman with a target can be left undiagnosed in this way with nothing in
  the output to show it. No training image raises an error, in my runs or in the organiser's (`organiser_run/logs`,
  `summary.json`: no crash).

**One correction to the review's description.** The review says that the image "or the whole exam, then gets no
calcification and no region" and that "an exception in one image of an exam removes the answers of both views". The
code does three different things, and the report states them as they are:

1. An error in the analysis of one image (`operator.py:158-162`) empties that image only. The other view of the exam
   is still answered, and it is answered as an exam of one image: `names` leaves the failed image out
   (`operator.py:96`), so the pair rule is absent and the final score is `a` instead of `a − log10 4`
   (`operator.py:126-128`). The other view is therefore answered at NFA ≤ 1 where it would have needed NFA ≤ 1/4. If
   the failed image is the prior one, the recent view is answered without any rule of time. The consequence is thus
   not only lost targets in the failed image but a looser answer in its partners.
2. An error in the step that forms the answer of an exam (`operator.py:165-169`) leaves both views of that exam
   without regions. Their calcifications are still returned, at their own scores (`operator.py:180`). The answer is
   formed twice (`:166`, with the rules of time; `:167`, without them, for the raised scores); an error in the second
   call alone leaves the regions and withholds only the raised scores.
3. An error in the drawing of one image (`operator.py:185-187`) leaves that image without regions.

## Finding 9. Numbers

Accepted, every item. The values that no output held are now printed by `scripts/derived_numbers.py` (new;
`work/derived_numbers.txt`).

| Item | Correction |
|---|---|
| `30_front:24` | erosion written `max(4, ⌊30/2^k⌋)` |
| `30_front:169` | "its 72 sample points, which are 68 distinct pixels" |
| `33_time:65, 73` | w25: `P_e = 1.45e-3` (caption and text; also `CHANGES.md`) |
| `60_changes:23` | "two reasons" (also the notes, item 1.1) |
| `20_model:29` | the blur leaves 0.64 of the height at 0.2 mm with pixels of 0.07 mm and 0.69 with 0.0652 mm; 0.39 and 0.44 at 0.14 mm (part 1). F3 gives the factors for both pixel sizes |
| `50_failures:23` | computed (part 2): three objects within 1 mm are a group if n(s) ≤ 98 and answered alone if n(s) ≤ 62; 99 of the 152 images have n(−3) ≤ 98 and one has n(−3) ≤ 62; three objects within 2 mm: n ≤ 39 and n ≤ 25 |
| `50_failures:43` | w11 MLO: the quantity is 4.4 for three objects at the radius 1.4 mm, four are needed; w03 MLO: 54 at 5.6 mm, five are needed; both with the zone of the image |
| `50_failures:113` | at n = 91 and r = 4 mm five objects are a group and six are answered alone |
| `50_failures:91` | 0.24 to 0.44 for a scale 5 % too high, 0.27 to 0.48 for 5 % too low, by cell (part 3); "in each of the six cells the 5 % and 95 % quantiles of the ratio lie between 0.91 and 1.09" |
| `50_failures:55` | five images: borders 1.9, 2.5, 2.6, 3.2, 3.7 px; heights 12, 15.5, 16.5, 20, 23 (`work/h_body_loss.txt`) |
| `33_time:98` | `old`: 6 of 2331 over all foreign tests, and 2 of 2308 as the operator applies it, after `stable` |
| `33_time:111` | "one-sided" |
| `31_objects:118` | "16 an object with S ≥ ln 7 by its own score" |
| `20_model:11` | "of the mask inside the working rectangle" |
| `34_views:37` | "about 0.3 to 0.5" removed: no script computes f*; it is at least the band fraction of every pair formed, whose quartiles are given |
| `70_results:42`, `50_failures:107, 113` | "my reading of the images" is now said at Table 8 (caption) and in F12; it was already said in F13 and in Section 7.4 |

## Files changed in this revision

- Report: `tex/10_task.tex`, `20_model.tex`, `30_front.tex`, `31_objects.tex`, `33_time.tex`,
  `34_views_decision.tex`, `40_constants.tex`, `50_failures.tex`, `60_changes.tex`, `70_results.tex`, `90_bib.tex`;
  `REPORT.tex` and `REPORT.pdf` rebuilt (50 pages; no undefined reference).
- `CHANGES.md`, `NOTES_FOR_AUTHORS.md`.
- New scripts: `scripts/derived_numbers.py`, `scripts/event_B.py`, `scripts/check_dynamics.py`,
  `scripts/lab_estimates.sh`. Changed scripts: `scripts/h_body_loss.py`, `scripts/m_noise.py`, `scripts/m_groups.py`
  (default operator and header only).
- New outputs in `work/`: `derived_numbers.txt`, `event_B.txt`, `check_dynamics.txt`, `m_time_lab.txt`,
  `m_time_split.txt`, `cmp_c2regp_vs_lab.txt`, `cmp_replaylab_vs_lab.txt`, `cmp_replaylabrg_vs_lab.txt`,
  `cmp_split_vs_lab.txt`, `eval_v_split.txt`, `cmp_sds119_vs_final.txt`, `eval_v_sds119.txt`,
  `check_lab_estimates.md`, `lab_estimates/`, `check_scripts_rerun.md`; variants `work/variants/split` and
  `work/variants/sds119` (measured, not delivered).
- `writer/operator/`: unchanged.
