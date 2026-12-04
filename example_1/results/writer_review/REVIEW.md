# Review of the writer's report on the microcalcification operator

Reviewer's files: this review; my scripts and their outputs in `writer_review/own/`; the helpers' re-runs in
`writer_review/rerun/` (`H1_report.md` to `H6_report.md`) and their number-by-number tables in
`writer_review/numbers_N1.md`, `numbers_N2.md`, `numbers_N3.md`. Errors are written in the order of the problem card and
never added: women with a target left undiagnosed / women without one diagnosed / target regions not found / answer
regions that found none.

## Summary

The report is, for the most part, accurate, and it is unusually open about what it does not prove. The scripts
reproduce their saved outputs, the numbers of the report are the numbers the scripts print, the operator does what the
report says, and the three changes to the lab's operator cover everything the organiser's diff shows. I found no sign
that a change was chosen by running the operator against the targets.

The findings that matter concern the one change that alters the answer, the new test "it was there" (C3):

1. The report says the loss of w38 is "the price of the proved level". It is not. It is the price of dividing the level
   equally between the two statistics, a free choice that the report does not list as one. With the same proved test
   and another division of the same level, the outputs are identical to the lab's on all 152 images (0 / 2 / 5 / 14).
2. The report keeps C3 because the lab's rule has a level that "is unknown". The writer's own script measures it, and
   the writer did not run it on the lab's rule. Measured, the lab's rule is at its nominal level at the threshold the
   operator uses (1.1 % against 1 %), and the proved rule is about twelve times below its level (0.09 %).
3. The explanation of w38 in failure F11 is wrong for the MLO view, and the condition stated in F11 is necessary but
   not sufficient.

One proposition (Prop. 3) has a false last clause. The rest is smaller: one cited script does not run on the delivered
operator, four estimates of the lab are adopted without a check (declared), some constants are missing from the table,
one behaviour of the operator (an exception gives an empty answer) is not in the report, and a few numbers are off in
the last digit.

## What was checked, and how

- **Operator and outputs.** The organiser's outputs are identical to the writer's run `work/runs/final` on 152 images
  (`compare_runs.py`), and `evaluate.py` gives 0 / 3 / 5 / 16 on both and 0 / 2 / 5 / 14 on the lab's run; the lab's
  and the final outputs differ in the two recent images of w38 only (`rerun/H1_report.md`). I did not run the whole
  operator again; I ran it on w38 alone for finding 1.
- **Scripts.** Every script cited in the report was run again on a verified copy of the operator, without the writer's
  caches: the back-end scripts (`H1`), `m_paint`, `m_tissue`, `m_groups`, `m_time`, `m_views`, `m_errors` (`H2`),
  `m_noise`, `m_field`, `m_cells`, `h_body_loss` (`H3`), and the four figure scripts (`H5`). Outcome in finding 5.
- **Numbers.** 1229 numbers of the report and of `CHANGES.md` were traced one by one to a script output, to the code
  or to arithmetic (`numbers_N1.md`, `N2`, `N3`): two mismatches, two roundings, 26 without a source in the cited
  output, eight that rest on another set or definition than the sentence says. I checked the flagged rows myself; they
  are in finding 9.
- **Proofs.** I read every proof against the statement and against the code that the step uses. All hold as stated
  except Prop. 3 (finding 4). Prop. 14 holds as stated, conditional on a displacement chosen independently of the
  group, which the report says and measures.
- **Changes.** I compared the organiser's diff (`organiser_run/CHANGES_FROM_lab_final.diff`, 674 lines) with
  `CHANGES.md` line by line, and looked in `writer/work/` for runs and variants.
- **Helpers.** Eight helpers did the re-runs and the tracing. I checked their non-matching rows, the changes they made
  to copied scripts (path lines only, listed in each report), and a sample of their diffs.

## Findings

### 1. The loss of w38 comes from the equal division of the level, not from the proof (Sections 3.4, 5 and 6; failure F11)

**What the report says.** C3 replaces the lab's test by two statistics "each at half the level",
`P_e = min(1, 2 min(P_A, P_B))`. It costs one woman without a target (w38) and two false regions, and "the loss is
real and is announced as failure F11: the proved test cannot dismiss a large calcification that the operator has
split"; F11 calls this "the price of the proved level of Proposition 14: a large body lands on a random place too often
for its presence to be evidence".

**What the numbers say.** In w38 CC the three members lie inside one prior body and the proved bound of event B is
`P_B = 0.00841`, under the level 0.01 (`writer/work/m_time.txt`, section (c); my run `own/w38_B.txt`). By the report's
own proposition, the chance that a group unrelated to the prior exam falls wholly inside prior bodies there is under
1 %. The group is kept only because `P_e = 2 P_B = 0.0168`. The factor 2 is the equal division of the level between A
and B. Proposition 14 holds for any division fixed in advance: `min(P_A/w, P_B/(1-w))` has level alpha for every
`w` in (0,1). The value `w = 1/2` is a judgement. It is not in the table of constants and the report does not say that
an outcome depends on it.

I measured the dependence. With the operator unchanged except for line 340 of `temporal.py`, where
`2*min(pa, pb)` becomes `min(10*pa, pb/0.9)` (level 0.001 for A, 0.009 for B), the replay of the back end on the
writer's saved tables gives 0 / 2 / 5 / 14, and the outputs are identical to the lab's run on all 152 images
(`own/op_split/`, `own/replay_split.txt`). The CC group of w38 is dismissed (criterion 0.0093); the MLO group, which
alone has a final score of -0.07, loses its partner and is not answered. On the writer's own control (groups against
the prior exam of another woman, `rerun/H4_report.md`) this division passes 1 of 2331 tests at 0.01 and 0 of the 228
registered ones, against 2 and 0 for the equal division. On the women's own pairs it dismisses w09 CC, w25 CC and
w38 CC; the equal division dismisses the first two.

So the whole cost of C3 on the training data is the cost of `w = 1/2`. The proof is not what loses w38.

**F11 is wrong for the MLO view.** F11 says "The event B holds, but P_B >= ... On the training data the case is w38,
in both views (k = 3, P_e = 0.017 and 0.77)". In the MLO view B does not hold: `P_B = 1` and `P_e = 2 P_A = 0.774`.
One of the three members lies 1.52 mm from the centre of a prior body of radius 1.18 mm, 0.33 mm outside
(`own/w38_B.txt`). The code tests B with no tolerance (`D <= rt` in `Pair.group`), while the registration that carries
the prior body has residuals of median 0.84 mm and 95th percentile 1.87 mm (Assumption 9), and while the count
`n_old` of the same function accepts the member (it allows `RES`). Had B held, `P_B` would be 0.0078. Section 6 has it
right ("through B in the CC view and 0.77 in the MLO view"); F11 does not.

**The statement of F11 is necessary, not sufficient.** It says the rule removes the group "when the prior bodies within
20 mm cover less than 0.5 % of the breast there". Removal through B also needs every member within the radius of a
prior body about its centre, exactly, after a registration that is exact to about 1 mm only. The sentence "a prior
calcification of 2.8 mm or more can thus never vouch" is also not the case of w38: the body there is 2.4 mm across
(4.4 mm2); the bound is 0.0084 because a second prior body lies within 20 mm (10.6 mm2 in all).

**What the writer should do.**
- Say in Sections 3.4 and 6 and in F11 that the division of the level is a judgement, add it to the table of constants
  (class J), and say what it decides: with the equal division w38 is diagnosed, and with 0.001 / 0.009 the training
  outputs are those of the lab's operator.
- Remove "the price of the proved level" and "can never vouch"; state the true condition: `2 P_B <= 0.01`.
- Correct F11 for the MLO view, and add to its statement that B has no tolerance for the registration error. A
  tolerance cannot be added for free: with radius `sigma + RES` the bound for a body of 1.2 mm radius within 20 mm is
  already 0.025. This belongs in the failure.
- Decide the division and say how. Any division chosen now is chosen with w38 known. If the writer keeps 1/2, the
  report should say that it is the default and that it costs w38. If the writer changes it, the report must say that
  the value was set after seeing w38, and give its measured rate on foreign priors. I do not recommend either; I ask
  that the report stop presenting the outcome as forced by the proof.

### 2. "Its level is unknown": the level of the lab's rule was not measured, and it can be (Section 6, `CHANGES.md`, `NOTES_FOR_AUTHORS.md` 3.1)

**What the report says.** "The lab's rule had the better outcome here by a count that no statement supports ... and
its level is unknown." This is the reason given for keeping C3 at a cost in errors. The report measures the proved
rule against foreign priors (2 of 2331 tests with `P_e <= 0.01`, one dismissed; none among the 228 registered) and
does not measure the lab's rule in the same way.

**The measurement.** The writer's `m_time.py`, section (d), run with the lab's operator on the lab's run (script copy
with path lines and three print lines changed; it reproduces the writer's `m_time.txt` exactly for the final
operator; `rerun/H4_report.md`):

| Rule | `P_e <= 0.01`, all 2331 foreign tests | dismissed | `P_e <= 0.01`, registered foreign tests | dismissed |
|---|---|---|---|---|
| Lab's rule | 26 (1.1 %; exact 95 % interval 0.7 to 1.6 %) | 16 (0.7 %) | 3 of 231 | 1 |
| Proved rule (C3) | 2 (0.09 %; 0.01 to 0.31 %) | 1 (0.04 %) | 0 of 228 | 0 |

The intervals treat the tests as independent, which they are not (each group meets 37 priors); they are rough.

At the threshold the operator uses, the lab's rule is at its nominal level, and the proved rule is about twelve times
below it. Below the threshold the lab's `P_e` is too small: 9 foreign tests have `P_e < 0.001` where 2.3 are expected,
and 3 have `P_e < 0.00001`. So the lab's `P_e` is not a valid probability, as the writer shows on the proof, but the
decision the operator takes with it is not shown to be wrong more often than stated.

This changes how the choice should be presented. It is not a proved rule against a rule of unknown level. It is a
proved rule that uses a tenth of its level, against an unproved rule measured at its level on the only control the
data allow. The report measures the unproved rules `stable` and `old` in exactly this way and keeps them (Section
3.4); it should treat the lab's rule alike.

**What the writer should do.** Put the table above in Section 6 beside the count of four against two dismissed
groups; replace "its level is unknown" by "its level is not proved; measured on foreign priors it is 1.1 % at the
threshold used, and its small values are too small"; correct item 3.1 of the notes to the authors, which tells them
that keeping the lab's rule would mean a rule of unknown level. Keeping C3 remains defensible (the lab's proof does
fail, in the two ways the report gives, and I confirm both on the code), but the reader must be given both rates.

### 3. C3 is otherwise sound, and I found no choice made against the targets

This is not a defect; the brief asks for it. C1 (dead code) and C2 (registration probability) are justified by the
code and by a proof, and change no output: `runs/v_c2_regp`, `runs/replay_lab` and `runs/replay_lab_rg` are identical
to the lab's run on 152 images (my runs of `compare_runs.py`; the writer saved no output for these three comparisons,
which `CHANGES.md` asserts). C3 is justified by a real gap in the lab's proof. `writer/work/variants/` holds two
operators only (`lab`, `c2_regp`); the runs made with C3 are `r_c23` (17:51) and `final` (18:13), identical to each
other; no other form of the rule was run. The effect was measured after the change and is reported although it is
unfavourable. Finding 1 does not contradict this: the equal division was not tuned, it was not examined.

Every changed line of the organiser's diff falls under C1, C2 or C3. Small inaccuracies of `CHANGES.md`: it says
`tail_fit(v, cell, t0=T0)` "keeps its signature", and the lab's was `tail_fit(v, t0=T0, cell=None)`; the removed
functions `particles()` and `evidence()`, the constant `COARSE`, the `np.isnan(b)` fallback and the removed columns
(`barea`, `bext`, `leak`, `h0` to `h3`) are not all named. The writer should name them.

### 4. Proposition 3 (stability of the dynamics): the last clause is false

**Statement.** "... every other maximum of g has dynamics at most 2 epsilon", and after it: "no grain arises from a
perturbation bounded by epsilon < h0/2 alone".

**Why it fails.** The bijection of the stability theorem moves each point by at most epsilon. The proof treats the
points of g sent to the diagonal (persistence at most 2 epsilon). It omits the points of g matched to points of f of
persistence at most 2 epsilon; these can have persistence up to 4 epsilon.

**Counterexample**, computed with the operator's own `morpho.dynamics` (`own/check_dynamics.py`,
`own/check_dynamics.txt`): on a floor of 2, the profiles f = (10, 5, 7) and g = (10, 4, 8) differ by epsilon = 1. The
second maximum of f has dynamics 2 = 2 epsilon, so it is not "above 2 epsilon"; that of g has dynamics 4 = 4 epsilon.
With h0 = 2.5 and epsilon = 1 < h0/2, f has one grain and g has two.

**Consequence.** Small. The first part (a maximum of dynamics above h0 + 2 epsilon yields a grain) is right. The second
needs epsilon < h0/4, or a noise-free top-hat without maxima of positive dynamics at or below 2 epsilon. The report
says in the next sentence that the noise is not bounded and that the count of noise grains is handled by the tail
model, so nothing downstream uses the clause.

**What the writer should do.** Replace the clause by "every other maximum of g has dynamics at most 4 epsilon, and at
most 2 epsilon if it corresponds to no maximum of f", and the sentence after the proof by "no grain arises from a
perturbation bounded by epsilon < h0/4 alone". Also check the statement in the journal version of the cited paper,
which the writer's notes say was not opened.

### 5. Re-running the scripts: one cited script fails on the delivered operator; some sources are not the ones cited

All scripts that ran reproduce the writer's saved outputs; the only differing lines are header lines that hold a path
(`rerun/H1_report.md`, `H2`, `H3`). The exceptions and the loose ends:

- **`h_body_loss.py` does not run on the delivered operator**: `AttributeError: module 'detect' has no attribute
  'ABS_GRID'` (line 52; the switch was removed by C1). It runs with the lab's operator and then reproduces
  `work/h_body_loss.txt`, whose header names `work/variants/lab`. The report cites it for Assumption 6 and failure F4
  (the five large calcifications without an object). The front end is unchanged in its outputs, so the numbers stand,
  but a script of the delivery fails on the operator of the delivery. The writer should remove the four references to
  `D.ABS_GRID` and run it on `writer/operator`.
- **`m_noise.txt` does not say which operator made it**, and the script's default is `work/variants/lab`. Run on the
  final operator it gives the same 107 lines. The writer should print the operator path, as the other scripts do.
- **Time and memory** (Section 7: median 53 s, at most 153 s, at most 1.2 GB, median 0.8) are cited to `run_all.py`,
  whose log does not hold them; they are in `m_errors.txt`, section (e), and match the internals of `runs/final`
  (791 MB median, 1199 MB at most). The organiser's run, one woman at a time, has a median of 45 s, at most 101 s, a
  median of 894 MB and at most 1293 MB (w37). "At most 1.2 gigabytes" is therefore not an upper bound of what the
  operator needs; the writer should cite the right script and give the organiser's figures too.
- **`minimal_group.log` and `minimal_group_edge.txt` are stale**: they differ from `minimal_group.txt` (the zone
  centre and several rows). The report's Table kmin equals `minimal_group.txt`, which the re-run reproduces. The writer
  should delete or mark the two stale files.
- **Figure scripts.** [PENDING: the re-run of the four figure scripts had not ended when this was written.]
- `compare_runs.py` does not compare the two thresholds of the answer; they are constants of the code and equal.

### 6. Four estimates of the lab are adopted without a check (Section 4)

The report says so: `B_PRIOR`, `G_SHAPE`, `Q_NEW` and `SD_S` are the lab's, "the lab's scripts for these are in its
folder and I did not run them again". The first two set the score of every fine calcification; `Q_NEW` decides w18,
the woman with the smallest margin (0.13). The reason in `work/AGAINST_LAB.md` ("the lab's scripts are read-only and
the estimate needs the paint") is not a reason: a read-only script can be run, and the writer's own measurements use
the paint. What the report checks is the consequences (Table 2, Figure 7), on the same women.

Three things I checked:
- `Q_NEW`: the writer's recount on the final operator is 0 of 41 forward outside targets and 1 of 40 with the exams
  exchanged (`m_time.txt`, last lines). With the lab's estimator this is 1.5/82 = 0.018, lower than 1.5/65, and w18
  would score 0.23 instead of 0.13. The adopted value is not contradicted. The report says only "agrees in size"; it
  should give the number.
- The report's "20 to 26 %" and "3 to 8 %" for the dependence of the scale on the floor (Section 4) are from the
  lab's `k21_front_b3.txt`. The run that the code names as the origin of `B_PRIOR` (`k21_front.py x1`) gives 17 to
  26 % and 4 to 9 % (`numbers_N3.md`, row 40:7). The conclusion (4 is not singled out) holds with either.
- I had the lab's scripts run (`rerun/H6_report.md`; copies of the scripts, no line changed, starting from the lab's
  saved grain caches, which were not regenerated). All four constants are reproduced: `k21_front.py x1` gives the 24
  numbers of `B_PRIOR`, `k21_shape.py x1` the 120 entries of `G_SHAPE` (output byte-identical to the lab's),
  `k10_new.py b3` the counts 0 of 30 and 1 of 34 of `Q_NEW`, `time14.py` gives 3.91 for `SD_S`. The check took a
  few minutes of computing. So the adopted values are what the lab's scripts give, and the writer could have said so.

The same check shows two things about the origins that the report does not say:
- `SD_S = 3.9` comes from 87 matched pairs of which 58 lie inside target regions (inside 3.80, elsewhere 4.68;
  `lab/work/time14.txt`). The lab's own report (Section 2.10) says that these pairs are not one to one (43 are) and
  that "a second estimate on other material gave 11.9 [`time13.txt`], under which the test would never fire". The
  writer's report gives 3.9 as "the lab's estimate" with class E and drops this caveat. The constant sits in the
  test of increase of the rule `old`, which removes one target (w08 CC).
- `NOTES_FOR_AUTHORS.md` 3.2 says the four are "the lab's estimates on the 76 prior images". That is true of
  `B_PRIOR` and `G_SHAPE` only. `Q_NEW` is counted on the registered pairs in both directions, after leaving out
  the two painted bodies of w18, the woman whose answer it decides; `SD_S` is as above.
- Only the lab's outputs tagged `x1` equal the code; the outputs tagged `b3` and the untagged files in the same
  folder differ in all 24 numbers of `B_PRIOR` (by up to 0.146) and in 111 of 120 entries of `G_SHAPE`. `Q_NEW` is
  from the `b3` run. A reader who opens the lab's folder can pick the wrong file; the table should name the file of
  each estimate.

**What the writer should do.** State in Section 4 that the four values are reproduced by the lab's scripts from the
lab's caches (or run them and say so in the writer's own name); give for each the file and the material it was
estimated on; carry the lab's caveat on `SD_S` (the pairs, the second estimate of 11.9) into Section 3.4 and say what
the rule `old` does under it; correct item 3.2 of the notes.

### 7. Constants: the table is right, and it is not complete

All 53 rows of the table agree with the code (`numbers_N3.md`, section 4). Not in the table (`numbers_N3.md`, section
3; I checked the text for each):

- named constants: `temporal.R_LOC = 20` mm (the local null of the time rule; the table has only the `RLOC` of the
  groups) and `REGION_THRESHOLD = 0`; both are in the text;
- the division of the level between A and B (finding 1);
- in neither the table nor the text: `body.py` uses the scale `b = 0.5` when an image has fewer than 30 chains, and
  stops at 600 rings; `detect.py` skips a grey-level class with fewer than 200 pixels;
- in the text only, with no origin: the threshold 1 of the rule `old`, the cap 1/2 of the global probability, the
  saturation level 4090 of the field (beside `L_SAT = 4000`), the 0.5 % of live pixels of a row, the 3 px floor of a
  drawn radius, the estimator `(u_R + 1/2)/(u_R + u_Q + 1)`, the factor 0.761, the erosion `max(4, 30//2^k)`.

**What the writer should do.** Add these with their class (all J, or D for 0.761 if derived), or say that the table
lists the named constants only and where the others are.

### 8. A behaviour of the operator that the report does not describe: an exception gives an empty answer

`operator.run` catches every exception in three places (`operator.py` lines 158 to 187): in the analysis of an image,
in the answer of an exam, and in the writing of an image. The image, or the whole exam, then gets no calcification and
no region, with a line on stderr. Section 3 does not mention it and no failure lists it. The consequence follows from
the code alone: an image on which a step raises (a mask without breast, a field of a size or pixel the front end does
not expect, an empty table) leaves a woman with a target undiagnosed without any trace in the answer, and an
exception in one image of an exam removes the answers of both views. No training image raises (the organiser's logs
show none), so the case is untested. It should be added to F10 ("another detector, an incomplete exam"), with the
statement that the operator was never run on an input that makes a step fail.

The other predicted failures are derived from the model and the propositions, each with its training cases, and I
found no other obvious one missing, apart from the missing tolerance of B (finding 1). The two expectations for the
test are stated before the test; the second (one woman without a target in six) is the training rate, and the report
says so.

### 9. Numbers: two mismatches and some loose statements

Of 1229 numbers, these do not match (file:line of `writer/tex/`; details in `numbers_N1.md` to `N3.md`):

- `30_front:24`: erosion "max(4, 30/2^k)"; the code has `30//f`, so 7 px at octave 2, not 7.5.
- `30_front:169`: "the 72 pixels nearest to its sample points"; the 72 sample points fall on 68 distinct pixels.
- `33_time:65, 73`: w25, `P_e = 1.4e-3`; the outputs print 0.00145.
- `60_changes:23`: "for the three reasons given in Section 3.4"; that section gives two (the third, the Poisson
  probability, was removed by C2).
- `20_model:29`: the blur leaves a calcification of 0.2 mm "less than two thirds" of its height; true at 0.07 mm
  pixels (0.64), false at 0.0652 mm (0.69). No script gives it.
- `50_failures:23`: "fewer than about 95 objects", "below about 60 objects"; `:43` "five or more are needed";
  `:113` "six are a group" (the row n = 100; the image has 91): Table kmin has no such rows. They are
  interpolations and should be computed.
- `50_failures:91`: "an error of 5 % in the scale moves the score by 0.25 to 0.45" is in no output; recomputed it
  is 0.24 to 0.44 for a scale 5 % too high and 0.27 to 0.48 for 5 % too low. "Within 0.91 and 1.09 in 90 % of the
  training images" is the range of per-cell 5 % and 95 % quantiles (0.909 to 1.085), not one figure over images.
- `50_failures:55`: "the three images I examined"; `h_body_loss` examined five.
- `33_time:98`: "old in 0.26 %" is over all 2331 foreign tests; applied after the stability rule, as the operator
  applies it, it is 2 of 2308.
- `33_time:111`: 0.072 is a one-sided 95 % limit (the lab gives it as the end of a 90 % interval); the sentence
  should say one-sided.
- `31_objects:118`: "16 an answered one" counts objects with their own score above ln 7; elsewhere "answered"
  includes the members promoted by a group.
- `20_model:11`: "81 to 94 % of the mask" is of the mask inside the working rectangle.
- `34_views:37`: "f*, about 0.3 to 0.5 pairs per exam": no script prints f*.
- `70_results:42` and `50_failures:107, 113`: the causes named for the false regions are the writer's reading of the
  images. The notes to the authors say so; the report should say so at the table. I looked at the crops
  (`figs/f_false_1.png`, `f_false_2.png`) and the readings are plausible; I am not a radiologist either.

None of these changes a conclusion.

### 10. Points I examined and do not object to

So that the writer need not look for them: the pair rule answers any two groups with NFA < 1 in band (seven of the
16 false regions) and the report says so and measures it (Corollary 18, F14); every answered fine calcification is
scored on the continued part of the tail tables, and the report says so; the body null admits 1.7 bodies per image
where it allows one, and the report says so and leaves the cause open; the rules `stable` and `old` have no level and
are measured; several rules of the lab were found by search on these women, and the report says that the training
errors are optimistic for that reason.

## Not done

- I did not run the whole operator again on the 38 women (the organiser's run equals the writer's); only w38, and
  replays of the back end.
- I did not compare the figures pixel by pixel.
- I did not open the cited papers.
- I did not look for any copy of the dataset outside the lab's folder, and I did not touch the sealed test.
