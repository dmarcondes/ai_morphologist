# Notes for the authors

What the report does not settle, where it departs from the lab's account, and what you should check before signing it.
Section, proposition and failure numbers are those of `REPORT.tex`. The claim-by-claim record is in
`work/AGAINST_LAB.md`; the model as I read it from the code alone, before reading the lab, is in
`work/MODEL_FROM_CODE.md`.

Errors are written in the order of the problem card and never added: women with a suspicious region left undiagnosed /
women without one diagnosed / target regions not found / answer regions that found none. Training data: lab's operator
0 / 2 / 5 / 14, corrected operator 0 / 3 / 5 / 16.

## 1. Claims I could not prove, or found false

Statements of the lab that are false as stated (each replaced in the report by what is true):

1. **"The registration index is a number of false alarms" (lab's Prop. 9).** Not proved, for two reasons that remain:
   the thinned recent landmarks are not independent; the count of displacements does not bound a continuum. (A third,
   the Poisson probability, wrong for landmarks with a hard core, was corrected by change C2.) The report keeps it as an
   index and measures it: foreign pairs pass at 9.0 %, 1.7 % and 0.25 % for the levels 1, 0.1 and 0.01.
2. **The level of the test "it was there" (lab's Prop. 10a).** The proof did not cover the code (members counted
   several times on one prior body; radii of prior bodies ignored). Replaced by a test with a proved level (change C3,
   Prop. 14).
3. **"At most one tissue chain per image passes the body test."** Measured: 1.7 ± 0.5 bodies per image in the 16 images
   of the four women without any paint, and 3.2 to 4.7 per image away from the paint elsewhere.
4. **The proposition on crossings.** With the windows the code uses, it holds for two strips crossing at 60° or more
   and read in two narrow windows, not from 30°. For a single strip of three pixels or more the correction subtracts
   the strip's own height (Prop. 6 ii). On the training images this general case is the common one.
5. **"Every pair passes since f ≤ 0.45."** f reaches 0.47 among the pairs in band. The conclusion is true for another
   reason (Corollary 18: every pair in band is answered when f ≤ 1/2).
6. **"The matching between exams is one to one."** Only among objects that are not inside the extent of a body.
7. **"A body is a set with a border as sharp as the detector allows."** The code tests height over border width against
   the other chains of the image; it never tests the width.
8. **The bound of the rule `old`.** The area (k−1)πρ² holds only for members more than ρ apart; otherwise kπρ² (Prop.
   15). The threshold 1 of the rule bounds nothing.
9. **"Rules designed on material without targets."** By the lab's own later statement (`lab/reports/RESPONSE_2.md`)
   the new-body rule, the one-to-one pairing, the rules of the frame and the extent of a body were introduced after
   reading the errors on these women. The report declares them as found by search.

Claims that remain open. They are reported as open and are not adopted:

1. **Whether the bodies found away from the paint are calcium.** If they are tissue, Assumption A6 (exponential tail of
   the sharpness) is false; if they are unpainted calcium, it may hold. Figure 1 shows all 27 bodies of the four women
   without paint. A radiologist can decide this in minutes; I cannot.
2. **The tail of tissue grains beyond the tables.** Every answered fine calcification (127 of 127) is scored on a
   linear continuation of ln Ḡ beyond the last entry of the table. Proposition 8 holds there only if the true tail is
   not heavier than that line. The evidence (Figure 7) is on the images the tables were made from, plus the counts of
   Table 2 on the recent images of the same women.
3. **The level of the registered rule when the displacement is chosen on the group's own objects.** Prop. 14 is
   conditional on a displacement fixed independently of the group. Measured on foreign priors (2 of 2331), not proved.
4. **The rules `stable` and `old`.** No level is proved. Measured false removal on foreign priors: 1.07 % together.
   What they do when the same woman has an older benign group near a new lesion is not measured (no such training case).
5. **The rate of false new bodies.** Q_NEW = 1.5/65 rests on one event; the exact one-sided 95 % upper limit for one
   event in 64 is 0.072. The 64 trials are 34 with the exams exchanged (one called new) and 30 forward outside targets
   (none), the 30 being 32 less the two painted bodies of w18, the woman whose answer the constant decides. My count
   on the final operator, every tested body a trial, is 1 of 81, that is 1.5/82 = 0.018, under which w18 scores 0.23
   instead of 0.13. With the exchanged trials alone (1 of 34 for the lab, 1 of 40 for me) the estimate is 0.043 or
   0.037, and w18, with eight bodies tested, scores below zero (`scripts/derived_numbers.py`). The woman with the
   smallest margin is thus found or lost according to which trials one admits.
6. **Additivity (Assumption A2).** No direct test is possible on these data.
7. **Whether the tolerance RES = 2 mm is wide enough.** The residuals are cut at 2 mm by construction, so the data only
   show that the tolerance is used in full.
8. **The effect of the crossing correction on regions.** Measured on objects only (127 answered fine objects with it,
   134 without). Measuring it on regions needs the front end run again without it; I did not do it.
9. **The event B of the registered rule has no tolerance.** A member must lie within the radius of a prior body about
   its carried centre exactly, while the registration has a median residual of 0.84 mm. B holds in one of the 29
   training groups (w38 CC) and fails by 0.33 mm in one member in w38 MLO. A tolerance is not free: with radii
   sigma + RES the bounds become 0.054 and 0.053 there (`scripts/event_B.py`). Report: Section 3.10 and failure F11.
10. **What the operator does when a step raises an error** (Section 3.12, failure F10) is described from the code and
   was never run: no training image raises one.

## 2. Disagreements with the lab, and how each was settled

| Subject | Lab | Settled by | Outcome |
|---|---|---|---|
| Probability in the registration index | Poisson, 1 − exp(−·) | proof (disjoint discs) | exact share; C2; no output changes |
| Test "it was there" | sum of independent indicators | proof (Prop. 14) and the code | new statistic; C3; w38 is now diagnosed, through the equal division of the level (item 3.1) |
| Groups the registered rule dismisses | — | measurement (`m_time.py`) | lab's rule four of 29, proved rule two |
| What the count P_c decides | presented as part of the rule | measurement (`lab_rule.py`, `m_time.py`) | one group of 29, the same in the lab's run and under C3 (w23 CC, in a target, kept) |
| Tissue bodies per image | at most one | measurement (`m_tissue.py`) | 1.7 ± 0.5 without paint; open whether calcium |
| Crossing correction | removes the second fibre from 30° | proof (Prop. 6) and measurement (`m_cells.py`) | removes any structure outside two windows; left unchanged |
| Border of the field | 2 mm margin | the code | one structuring element from the working rectangle, plus up to 15 px trimmed |
| Band fraction | f ≤ 0.45 | measurement (`m_views.py`) | up to 0.47 in band, 0.63 over candidates |
| Origin of T0 = 4 | plateau of the scale | the lab's own figures | judgement |
| Origin of RES = 2 mm | quantile of a fitted mixture | the lab's own procedure | judgement (fit made with the constant in use) |
| Gain of the second view | finds targets | measurement (`m_nopair.py`) | two targets, both of w31; five false regions; without pairs 1 / 3 / 7 / 11 |
| Gain of the prior exam | removes old groups | measurement (`m_notime.py`) | finds w18 (new body), removes two false regions and two targets; without it 1 / 4 / 5 / 18 |
| Group null | objects uniform | measurement (`m_groups.py`) | false for tissue (pair correlation 3.4 under 1 mm); the test is conservative under its own null by a factor near 100, and the two compensate in part |
| Training errors of the lab's operator | 0 / 2 / 5 / 14 | my run of the lab's code | agree |

## 3. Choices that you should check

1. **C3 was kept although it makes the training errors worse** (one more woman without a target diagnosed, two more
   false regions). Two things are to be decided by you, and the review showed that I had presented them wrongly.
   - *The division of the level.* The proof gives the level 0.01 to every division of it between the two statistics
     that is fixed in advance. The code divides it equally, and that alone loses w38: with 0.001 for `nu` and 0.009
     for `B` the CC group of w38 is dismissed and the outputs are identical to the lab's on the 152 images
     (0 / 2 / 5 / 14; `work/variants/split`, `work/cmp_split_vs_lab.txt`). I kept the equal division because I had
     fixed it before any outcome was examined and any other value would now be chosen with w38 known. If you change
     it, the report must declare the value as found by search on one woman.
   - *The lab's rule.* I wrote that its level is unknown. It is not proved, but it can be measured, and I had not
     measured it: on foreign priors it passes 26 of 2331 tests at the threshold 0.01 (1.1 %, its nominal level; the
     proved rule passes 2), and 3 of 231 where the foreign pair is registered. Its small values are too small (9
     tests under 0.001 where 2.3 are allowed). So the lab's rule is unproved and, at the threshold used, not shown
     to err more often than stated (Table 6 of the report). I kept the proved rule for a reason of proof, not of
     measured error. Returning to the lab's rule would be defensible if the report says exactly this.
2. **I re-estimated nothing.** `B_PRIOR`, `G_SHAPE`, `Q_NEW`, `SD_S` are the lab's estimates on the same 38 women.
   After the review I had the lab's scripts run again from the lab's saved caches (`scripts/lab_estimates.sh`,
   `work/check_lab_estimates.md`): they give the values in the code. The check is of the arithmetic and the origin,
   not of the caches. The origins differ, and my first version was wrong to say "on the 76 prior images" for all four:
   - `B_PRIOR` (`k21_front.py x1`): the 76 prior images, all grains of each cell, paint included.
   - `G_SHAPE` (`k21_shape.py x1`): the same images, tissue grains at 8 px or more from the paint and outside bodies,
     scaled by the shrunk scale, so conditional on `B_PRIOR`.
   - `Q_NEW` (`k10_new.py b3`): registered pairs in both directions, on a cache earlier than the final one; see item 5
     of the open claims above.
   - `SD_S` (`time14.py`): 87 score differences in 14 pairs of images of 10 women, 58 of them inside targets, not one
     to one; the lab's second estimate on other material is 11.9 (`lab/work/time13.txt`). With 11.9 the outputs are
     identical on the 152 images (`work/cmp_sds119_vs_final.txt`): the test of increase keeps no group under either
     value.
   In the lab's folder only the outputs tagged `x1` equal the code for `B_PRIOR` and `G_SHAPE`; those tagged `b3` and
   the untagged ones are from earlier runs and differ.
3. **The causes named for the 16 false regions and the five lost targets** (Tables 7 and 8, "along a vessel", "one
   bright structure", "painted calcium not circled") are my reading of the images and the paint. They need a
   radiologist's eye. Three false regions have no cause that I can name (w09 CC, w13 CC, w23 CC).
4. **The two expectations for the test stated in Section 5**: undiagnosed women among those with few calcifications,
   and about one woman without a target in six diagnosed. The second is the training rate (three of 19) and not a
   derived number. Both are fixed before the test.
5. **Fifteen predicted failures (F1 to F15).** F3 (calcifications under 0.3 mm), F8 (new lesion next to an old group in
   an unregistered pair) and the undiagnosed case of F7 have no training example; they rest on the model alone.
6. **The noise unit in F3** assumes white noise in the image, which the detector noise is not; the contrasts quoted
   there are orders of magnitude.
7. **Assumption A8 is stated although it is false for tissue.** I kept it because the operator's test is computed under
   it, and reported what happens instead (Table 3).
8. **Time and memory** were measured with six women running at once on one machine: median 53 s, at most 153 s,
   median 0.8 GB, at most 1.2 GB per woman (`scripts/m_errors.py`). The organiser's run, one woman at a time: median
   45 s, at most 101 s, median 0.9 GB, at most 1.3 GB. These are measurements, not bounds.
9. **The title and the author line** of the report are placeholders of mine.

## 3b. The sealed test (report, Section 8; added after everything above was fixed)

Counts, in the card's order (undiagnosed / women without a target diagnosed / targets not found / answer regions that
found none), 60 women, 30 with a suspicious region, 64 targets: lab round 1: 2 / 7 / 21 / 54; lab final: 0 / 10 / 14 /
44; delivered operator: 0 / 10 / 14 / 47. Sections 1 to 7 and the operator were not touched; Section 5 is as it was.

What you should know beyond the counts:

1. **Two predictions were wrong.** "About one woman without a target in six" gave 5; there are 10 of 30 (probability
   0.02 at one in six). "Undiagnosed women among lesions of few calcifications": there is none. Both were stated without
   an interval; the training rate 3/19 has an interval of 0.03 to 0.40. If you keep an expectation in Section 5, give it
   with its interval.
2. **The zero of the first kind is partly an accident.** tst44 loses both targets (large soft calcifications, F4 and
   F2) and is counted as diagnosed by one tissue group 67 mm from her lesion with a final score of 0.01.
3. **Four lost targets were not announced by any predicted failure**, all in two women with a multifocal or extended
   lesion (tst53, tst51 MLO). Two rules of `groups.py` lose them: the local null (density within 20 mm, to which the
   lesion's own objects and its other foci contribute) and the rule that a group whose centroid is within 15 mm of an
   earlier one is not kept, followed by the clearing within 10 mm. Failure F2 states the global null only although the
   operator takes the larger of the two probabilities; F15 states one direction of the 15 mm rule only. Both are
   omissions of mine in Section 5, not of the lab.
4. **The growth of the fourth kind is calcium the radiologists did not circle** (my reading: 34 of 47 regions; 12 along
   calcified vessels in two women, 7 one coarse or rim calcification counted as several objects). F12 announced the kind
   and gave no size. The model has no statement of what makes calcium suspicious other than Assumption A9 (new, or has
   gained objects).
5. **The rules of time removed little.** In the 27 women I could examine, five groups are removed, two of them in
   targets. By a crude measure on the operator's answers to the prior images (`scripts/test_prior_answer.py`; the prior
   images were not given), about half of the false groups, and 7 of 25 groups on targets, were in the prior answer. The
   measure is not the operator's rule; a real check needs the prior images.
6. **Change C3 cost three answer regions on the test and gained nothing counted** (a5, b19, b27 in the report). The
   attribution to C3 rather than C2 is an inference (C2 changed no output on training), not a measurement. The variant
   `w = 0.1` of CHANGES.md was not run on the test and cannot be by me. The reason for C3 remains one of proof.
7. **Limits.** I was given images for the 27 women with an error only, and no prior image; the classes of the false
   regions are my reading of tiles, not a radiologist's (`scripts/test_reading.py` holds the reading, tile by tile).
   Nothing was re-tuned on the test and nothing should be: it is the only test there is.

## 4. References

Eleven works are cited. I looked each one up (catalogue or publisher record; details in `work/references_checked.md`).

Read (the text itself):

- D. Cohen-Steiner, H. Edelsbrunner, J. Harer, *Stability of persistence diagrams*: read in the conference version
  (Proc. 21st ACM SoCG, 2005, pp. 263–271) and, after the review, in the journal version that the report cites
  (Discrete Comput. Geom. 37, 2007, pp. 103–109 read). The result used in Proposition 3 is the "Main Theorem", p. 109
  of the journal version, with the same statement in both. The last clause of my Proposition 3 was false (my error,
  not the paper's) and is corrected.

Only cited (found, but the text not opened; cited for the origin of a method or for a standard fact):

- N. Karssemeijer (1993), noise equalisation. The DOI and pages come from secondary records.
- F. Meyer (1979), top-hat. Only the abstract was seen; it does not use the word "top-hat". The attribution follows
  the later literature.
- J. Serra (1982), *Image Analysis and Mathematical Morphology*.
- M. Grimaud (1992), dynamics. Abstract only.
- E. J. Breen and R. Jones (1996), attribute openings.
- A. Desolneux, L. Moisan, J.-M. Morel (2008), a-contrario method and the number of false alarms.
- B. Efron and C. Morris (1973), shrinkage towards a population value.
- L. C. Evans and R. F. Gariepy (1992), coarea formula, Section 3.4 of the 1992 edition (the numbering of the 2015
  edition differs). The section number comes from secondary sources; please check it in the book.
- J. E. Hopcroft and R. M. Karp (1973), maximum bipartite matching. The code calls
  `scipy.sparse.csgraph.maximum_bipartite_matching`.
- R. A. Fisher (1932), combination of independent tests. Cited without a section number, because I could not confirm it
  for the 4th edition.

Looked up and not cited in the end: Matheron (1975), Vincent (1993), Desolneux–Moisan–Morel (2000), Grosjean–Moisan
(2009), Last–Penrose (2018, read: Theorems 4.1 and 4.4), Federer (1969), Santaló (1976), Soille (2003), Hall (1935),
Anscombe (1948), Hoeffding (1956), the BI-RADS atlas (2013). One further book I meant to cite could not be found and is
not cited.

No public copy of the dataset or of its annotations was sought or used.
