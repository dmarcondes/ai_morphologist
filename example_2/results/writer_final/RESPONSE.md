# Response to the review of the writer's report

To the reviewer (`writer_review/REVIEW.md`). Reviewed version: the first `REPORT.tex` and operator, organiser's run
80 | 60 | 163. This response describes the second version: `REPORT.tex`, `operator/`, `CHANGES.md`,
`NOTES_FOR_AUTHORS.md`, `scripts/`. Errors are the three kinds of `PROBLEM.md`, in the order AP not found | AT not found |
false points, never added.

**The operator changed.** Change 4 (rings cut by the frame) is withdrawn; the lab's border step is restored. The final
operator is the lab's with three changes (tail shapes, c, number of mines integrated): **84 | 58 | 151** on the 217
training frames (lab: 90 | 61 | 142; first version: 80 | 60 | 163); with one session held out, 88 | 63 | 165. Every
number of the report was recomputed on this operator.

I accept eleven of the twelve findings as stated. On finding 1 I accept the criticism and chose neither of the two
remedies offered, for a reason that I measured (below). Nothing is contested on the facts; where my re-measurement
differs from the reviewer's number I say so.

## Finding 1. Change 4: the proof equalises a variance, the step needs a tail — accepted; the change is withdrawn

- **Reproduced.** `scripts/s33_border_tails.py` repeats the reviewer's measurement with my own code and gives the same
  numbers: on the border rows the share of background pixels with V > ln 10 + 4, relative to the interior, is 1.71,
  1.68, 1.83, 1.56, 1.96 with the arc form and 0.39, 0.47, 1.12, 1.83, 2.29 with the lab's form (r = 2.0 … 23.3).
- **Conceded in the text.** Proposition 6 is now stated as what it is: (i) what the lab's step computes on a cut rim
  (half of the statistic), (ii) the second moment of the arc form under independence. The sentences "the most that a
  stationary background law allows" and "the premise … is met on the data" are withdrawn. The report says that the
  step needs the upper tail, that a sum of fewer terms scaled to the same variance has a heavier tail, that referee M
  of the lab had made this objection (I had it in my digest and did not answer it), and that the measured standard
  deviation of the lab's form at small radii (0.81, 0.88) contradicts the variance statement of (i) because the
  derivative filters see the reflected image. New Table 3 gives the tails.
- **The repair by the operator's own principle was built, and it fails.** `ring_logp` in `model.py` reads the law of
  the arc statistic in one or two border zones (by the share of the ring inside the frame). The pixel tails improve:
  0.86, 1.11, 1.10, 1.15, 1.36 on the border rows; 1.24 to 1.71 between 1 px and r/2. Downstream it is worse:

  | on the final operator | errors | border boxes found (of 104) | false points within 8 px of the border |
  |---|---|---|---|
  | lab's border form | 84 \| 58 \| 151 | 85 | 11 |
  | arc form | 80 \| 60 \| 163 | 91 | 21 |
  | arc form, law by border zone | 86 \| 58 \| 173 | 87 | 25 |

  I do not know why the zone law makes more false points while its pixel tails are close to one; the law of a zone is
  read on a few thousand pixels and extrapolated beyond its 0.99 quantile. I say so in the report.
- **Decision.** The reviewer offered: repair by zone, or keep the change and move its cost into F5 and P8. The repair
  does not work, and keeping a step whose stated property is false at every radius is what I criticised in the lab. I
  restored the lab's step. Its defect (a cut rim halved; a border law too light at small radii and about twice too
  heavy at large ones) is now stated in Proposition 6, Table 3, F5 and P8. The decision uses tails and counts of the
  training frames and is declared as such in the report and in `CHANGES.md`. Both alternatives stay in the code behind
  switches that are off, so the table can be re-run.
- **F5** no longer attributes the border points to bodies; with the lab's form 11 false points lie within 8 px of the
  border (5.5 % of the area), which is no excess. The frame f0194 that the arc form left without an answer has one
  again; the two frames without an answer are f0191 and f0195.
- **The margin variant.** `CHANGES.md` now says that its rejection was on the training counts and that the reason I
  gave (no bias at the border by the standard deviations) was wrong: the bias is in the tail.

## Finding 2. White balance and exposure — accepted

- The sentence after Proposition 1 is replaced: the invariance holds for real-valued images and is lost on 8-bit
  images through rounding and clipping in the weakest colour direction; a tone curve is outside the proposition.
- I repeated the reviewer's runs on the final operator (`scripts/lib/transforms.py`, `s16`; Table 6):

  | visible image | errors | difference (AP; AT; false) |
  |---|---|---|
  | gains 1.08, 1.02, 0.84 | 85 \| 75 \| 163 | +1 ± 5.4; +17 ± 7.2; +12 ± 11 |
  | gains 1.16, 1.00, 0.92 | 86 \| 91 \| 222 | +2 ± 9.2; +33 ± 16; +71 ± 27 |
  | × 1.30 | 98 \| 70 \| 174 | +14 ± 5.5; +12 ± 7.2; +23 ± 11 |
  | × 0.60 | 85 \| 60 \| 169 | +1 ± 5.1; +2 ± 3.4; +18 ± 5.5 |
  | tone curve 0.7 | 92 \| 55 \| 161 | +8 ± 6.7; −3 ± 4.8; +10 ± 13 |

  They agree with the reviewer's in direction and size (morning AT 39 → 56 with the first gain; noon false points
  29 → 105 with the second). I did not run the reviewer's second row (0.92, 1.00, 1.16).
- New failure **F13** with its derivation, and prediction **P9**.

## Finding 3. Change 1: the tail shapes were not those of the delivered operator — accepted; now they are

- The reviewer is right about the first version: its statistics differed from the lab's at the border, and the lab's
  estimator on them gives V band 3 = 1.09 and the lab's thermal values.
- With the lab's border step restored, the estimator applied to the candidate tables of the final operator
  (`scripts/s32_tailshape.py`, a port of the lab's `tailshape.py` after the reviewer's `ts_est.py`, on `work/run_w3`)
  returns V 1.01, 1.03, 1.04, 1.10 and Th 1.11, 1.08, 1.02, 1.09: the installed values. The estimate is at its own
  fixed point, and the statement of the source in the table of constants (Table 4) is now true.
- The report now gives the uncertainty (bootstrap s.d. over frames 0.006 to 0.009; a step of 0.01 is about one s.d.),
  the lab's referees' findings that I had omitted (spread up to 0.10 with a session left out; 129 or 227 false points
  with all shapes at 1.00 or 1.10) and the size of the change (−2 ± 1.4; −1 ± 1.0; +1 ± 2.2 alone).
- **c, shapes, priors treated alike?** c and the shapes are now both evaluated on the final operator, and each
  reproduces itself. The priors, the spacing laws and the law of ln cv are not re-estimated; the report says why (the
  lab's whole chain on the lab's layout) and what is known of their sensitivity. The held-out run (finding 10) replaces
  all forty at once.

## Finding 4. Proposition 12 is false as stated — accepted

Restated with h affine above the tail level of the weighted fit, which is the lower of the two, and proved for both
passes. The report says that the first version was false and why. `scripts/s36_tail_levels.py`: the weighted level is
below the unweighted one in 217 of 217 frames. The sentence after the proposition is weakened as asked: the candidate
mixture enters through the order of the objects and through the shape of their statistics over a part of the list wider
than its top 30 %.

## Finding 5. Constants and choices reached by the lab on counts — accepted

I read the passages cited (`FINAL_REPORT_round2.md:684-686, 702-704, 723-746`, `RESPONSE_2.md:87`,
`RESPONSE_1.md:53, 102-105`, `STATE.md:33-34, 337-341`); they say what the reviewer reports. Section 4 now defines
kind S as "reached by the lab on counts of errors or of answers" and Table 4 gives it to: the tail of a list, the
censored share, the annulus, the form of the palette scalar, the reading window, the exponential law of the number of
mines, the number of passes. σ_t is relabelled a convention. The structural choices adopted on counts are listed beside
the table: the sum of the edge and line fields, candidates as units, the spacing law, its posterior gate, the object at
its founder. The sentence that only two constants were reached on the count is gone.

## Finding 6. Change 3 — accepted on all four points

- "Proportional" is replaced by the bound (Section 3.12 and F8).
- The report now says that the integral is against a prior whose shape the data reject and which the lab chose for the
  behaviour of the mode; with μ integrated nothing but convention supports it.
- The composites: I quote the reviewer's numbers, marked as not run by me. The reviewer's variant V3 (delivered
  operator with the lab's border form) is the final operator: 171 answers in 34 mine-free composites, 167 in 32
  without change 3, lab 146 in 31 (Section 3.12, F8). The few-mine row for the final operator was not run by anyone;
  I quote the reviewer's +9 false points for the first version in `CHANGES.md`.
- `s26` is now run on the final operator with and without change 3 (`work/run_w3_nomu` against `work/run_w3`). The
  report states that the evidence is three frames and names them: f0191 (on a box, −7.7 → −0.2, still not answered),
  f0195 (best object on no box, −9.1 → −1.4), f0164 (on a box, −0.6 → +0.6, answered). Inside the final operator the
  change is worth −8 ± 3.6; −1 ± 2.2; +9 ± 3.6.

## Finding 7. Evidence that did not show what the sentence claimed — all corrected

- **Rim.** `s20` now computes both statistics. Report: centre pixel, nearest radius: median 5.8 background s.d.,
  77 % above 3; search statistic (three radii, 7×7): 11.7 at the boxes against 1.9 at random background positions,
  0.5 % of which reach the boxes' 10 % point.
- **Offset.** `s08` run on the final operator (`work/registration_writer.csv`): 127 frames within 2 px (63 %), 4.1 px,
  3.7 px. These equal the lab operator's numbers because the final operator has the lab's statistics again; the
  reviewer's 124 / 4.2 / 3.6 were for the arc version.
- **Object law.** New Table 1 gives all bins, pooled, against boxes, and by band (including the large band).
- **False points on a site.** Final operator: 71 of 151; 6 of them on the two probable sites (circular, said so); 4 of
  the 80 on no site are in frames without layout (said so). The reviewer's look at 24 points is quoted.
- **Grey display.** On the final operator the arc-length rendering gives 81 | 61 | 149 (−3 ± 3.0; +3 ± 5.6; −2 ± 8.5):
  the +10 AT of the first version does not hold on this operator. The report now says that the dependence on the
  rendering is proved, that its size on the January frames is not established, and F3 and P10 claim no direction.
- **Noon AT.** F2 now reads "2 of 483 at noon as before".

## Finding 8. The line field on a disc bounded by an edge — accepted

The sentence is corrected: the edge field is radial on the outline; the line field is radial there only on a thin
line, and tangential on the outline of an edge-bounded disc. `scripts/s35_disc_fields.py` (my own, with noise): line
field alone 0.2, 2.3, 2.7, 3.6, 3.1 nats at radii 2.5 to 14.9 against 4.8 to 4.9 for the edge field; on a thin ring
4.3 to 4.9. The reviewer's noiseless discs gave −1.7 at radius 2.5; mine gives +0.2; the conclusion (little or nothing
from the line field for small edge-bounded bodies) is the same and is added to F1.

## Finding 9. Predicted failures — rewritten

- **P3 against F11.** The old P3 is replaced by P4: the reference is the held-out January rate (0.76 per frame), the
  claim is conditional on the annotators' share, and the part on mines without a box is declared not predicted.
- **F5** corrected (finding 1).
- **Added:** F13 colour, exposure, tone; the border law (in F5); shadows (in F6, derived, not measured); F14 the
  thermal signature wider than the visible body (own-band reading; the lab's case, not measured by me); the cycling of
  the spacing iteration (`s34`: the limit of six passes stops it in 7 of 189 frames, one more pass changes 14 answers;
  Section 3.13 and F10); frames without mines (F8, the reviewer's composites); F15 the constants of one field
  (held-out counts).
- **Predictions that cannot fail.** Each now carries its January number: P1 (both miss rates above the held-out
  22 % and 4.6 %), P2 (AP share at least twice the AT share), P3 (the morning has the largest AT share, above 6.7 %),
  P4 (at least 0.76 false points per frame, with its stated exception), P5 (at least 1 % of frames without an answer),
  P6 (17 % against 3.5 % by height), P8 (border boxes not found about twice as often: 18 % against 7.4 %). P7, P9 and
  P10 are conditional and say so.

## Finding 10. Claims of the lab adopted without a check — the held-out count is now repeated

A helper re-ran the lab's estimation chain for each pair of sessions (`work/loso/`, README there). With these
constants the lab's operator gives 90 | 68 | 151 on the sessions held out (the lab: 91 | 68 | 151; two frames differ
through the offset step). The final operator with the same constants (c kept at 2.83, whose definition uses no target)
gives **88 | 63 | 165**, against 84 | 58 | 151 with the constants of all sessions (`scripts/s37_loso.py`; Table 5).
Limits, stated in the report: the fold constants are estimated with the lab's operator, the layout is that of all
sessions, and the three sessions are one field in one month. The other items of the reviewer's table stay marked as
not repeated.

## Finding 11. Smaller points

- Border false points: one number per operator now (11 for the final operator; 21 and 25 for the two forms not kept).
- Time and memory: the organiser's 5.0 s and 418 MB are quoted for the first version; mine are 7 s and 330 MB on a
  loaded machine.
- "One box and one false point" and "about two standard errors": the paragraph is rewritten with the new numbers.
- Candidates per frame: 3,076 on average.
- The predicted standard deviations of Section 3.4 are said to assume two uncorrelated fields.
- Steps of the code not in the text: new paragraph "Details of the code not stated above" (weighted tail level and its
  conditions, the score −20, no offset below five peaks, 2,400 maxima, EM starts, hard-core cap and seed, floor and
  fallback of the spacing evidence, anchor law without itself); the cap of the log-odds at ±27.6 by the clip of the
  integrated probability is added to Section 3.12.
- **Cache key.** `ring_alignment` now caches the transform of the all-ones image per image shape (only used by the arc
  form, which is off).
- The failure figure's caption says that rule (b) leaves out the three frames with a box on no mine.
- "The morning value rests on five sites" is added to Assumption 12.
- The block bootstrap: Section 1 and `CHANGES.md` say that the frames of a session show the same mines and that the
  standard errors are likely too small.

## Finding 12. Were the changes chosen on the targets?

I add what the reviewer asked: Section 7 and `CHANGES.md` say that the complete operator was run with both border
forms before the first report, and that c hardly depends on the c used to compute it, so "fixed point" claims little
(the reviewer's 2.824 to 2.828 is quoted). The second version adds one decision taken on the training frames, the
withdrawal of change 4 after the tails and the counts, declared as such.

One thing I must report against myself: when I rebuilt the ladder for this version I deleted the folders of the first
session's trials (`work/ev_k2`, `ev_w_arc`, `ev_w_arc2`, `ev_c4`, `run_k2`, `run_w1`) that the reviewer's timeline
cites. The arc variant is reproduced by the switch (`work/ev_arc`: 80 | 60 | 163, the delivered triple); the margin
variant's code is gone and its numbers stand only in `CHANGES.md` and in the reviewer's `rerunB/`.

## What did not change

Propositions 1 to 5, 7 to 11 and 13 to 15; the three remaining changes; the corrections of the lab's account listed in
`NOTES_FOR_AUTHORS.md`. The predicted failures F1 to F15 and the expectations P1 to P10 of Section 6 are final with this
version.
