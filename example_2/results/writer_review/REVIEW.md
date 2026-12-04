# Review of the writer's report on the mine operator

Reviewed: `writer/REPORT.tex`, `writer/operator/`, `writer/CHANGES.md`, `writer/NOTES_FOR_AUTHORS.md`, `writer/scripts/`,
against `PROBLEM.md`, the lab's files and the organiser's run (`organiser_run/`: 80 AP not found | 60 AT not found |
163 answer points that found no mine; no crash; at most 5.0 s and 418 MB).

Errors are always the three kinds of `PROBLEM.md`, in the order AP not found | AT not found | answer points that found no
box ("false points"), never added. "±" is the block-bootstrap standard error of the writer's `s11_compare.py`.

## Verdict

The report is reproducible and, for most of its length, accurate: every stored output is reproduced exactly by re-running
the scripts, the organiser's answers are identical to the writer's in all 217 frames, and fourteen of the fifteen
propositions are valid as mathematics and match the code. It is also candid about most of what fails.

It is not yet accurate or complete on five points, which should be corrected before it is relied on:

1. **The border change (change 4) rests on a proof that does not prove what the step needs, and the measurement
   contradicts the conclusion.** The background law at the border is inflated in the tail by a factor 1.4 to 2.8.
2. **The report asserts an invariance to white balance and exposure that fails on the 8-bit images the operator
   receives**, and the failure, which is larger than several that are listed, is missing from the predicted failures.
3. **The tail shapes of change 1 are not those of the delivered operator**, contrary to the table of constants.
4. **Proposition 12 is false as stated** for the two-pass step that the operator executes.
5. **Several constants and structural choices labelled "convention" were reached by the lab on error counts.**

None of the four changes was chosen by an undeclared search on the targets (finding 12). But changes 1 and 4 are not
justified in the form in which they were made.

## How the review was done

- I read the operator and all scripts, then the report, and checked each proof by hand against the code.
- Helpers re-ran the writer's scripts from scratch in mirror trees and ran the additional measurements below; I checked
  their outputs. Nothing outside `writer_review/` was written.

| Directory in `writer_review/` | Content |
|---|---|
| `rerunA/REPORT_A.md` | re-run of s01–s31, s41 and comparison with the stored outputs and the report's numbers |
| `rerunB/REPORT_B.md` | re-run of the changes ladder (s15) and the transforms (s16); the delivered operator with each change switched off; the writer's stored variants by time |
| `border/BORDER_NULL.md` | the background law of the ring statistic at the border, both border forms; the rim evidence |
| `wb/WB.md` | the operator under white-balance, exposure and tone changes of the visible image |
| `tailshape/TAILSHAPE_C.md` | the lab's tail-shape estimator on the writer's own operator; the constant c |
| `minefree/MINEFREE.md` | the lab's composites without boxed mines and with 1–3 boxes, on the lab's and the writer's operators |
| `constants_history/CONSTANTS_HISTORY.md` | which constants the lab varied against counts, with file and line |
| `crops/` | crops of the 163 false points, by label |
| `own/` | my own short checks (`disc_line_field.py`, `prop_inv_check.py`, `small_checks.py`, `misc_counts.py`) |

## Findings, the most important first

### 1. Change 4 (rings cut by the frame): the proof equalises a variance, the step needs a tail, and the tail is inflated

**What the report claims.** Proposition 6 shows that the form (1), a sum over the part of the ring inside the frame
divided by sqrt(N·N_in), has the background variance of a full ring at every position, under uncorrelated pixels. The
text concludes that it gives a cut rim "the most that a stationary background law allows" and that "the premise of (ii),
a background variance that does not depend on the position, is met on the data" (standard deviation at the border 0.96
to 0.99 of the interior, `s20`).

**Why this is not what the step needs.**
- The operator never uses the variance of A. It maps A to V = ℓ_r(A), minus the log of a tail probability under the law
  of A over the whole frame, and takes peaks. What must be equal at the border and in the interior is the upper tail.
- A sum over fewer pixels rescaled to the same variance has a heavier tail (the weights are exponential, capped at 5).
- The independence that the proof assumes is refuted by the report's own Section 3.4: the measured variance is 2.7 to
  5.7 times the one predicted for independent pixels.
- The same proposition, part (i), predicts for the lab's form a variance equal to that of a full ring. The writer's own
  `s20` measures a standard deviation of 0.81 and 0.88 of the interior at r = 3.1 and 6.1. The report quotes these
  numbers without noting that they contradict its proposition.
- The lab's referee M made exactly this objection to this normalisation: it "repairs the variance and not the law. A
  mean over fewer pixels has a heavier tail" (`lab/reports/REVIEW_M_3_reply1.md:142-143`). The writer's own digest
  records it (`writer/work/REVIEWS_DIGEST.md`, "Q10's arc normalisation fixes variance, not the law"). The report does
  not mention or answer it.

**What the data say** (`border/BORDER_NULL.md`; 73 frames, background pixels more than 30 px from every box; ratio =
share of pixels above the level in the zone divided by the same share in the interior; 1 = same tail).

Visible statistic V, centres within 1 px of the border:

| Radius (px) | 2.0 | 3.1 | 6.1 | 11.9 | 23.3 |
|---|---|---|---|---|---|
| writer's form, share above ln 10 + 2 | 1.73 | 1.55 | 1.43 | 1.19 | 1.50 |
| writer's form, share above ln 10 + 4 | 1.71 | 1.68 | 1.83 | 1.56 | 1.96 |
| lab's form, share above ln 10 + 4 | 0.39 | 0.47 | 1.12 | 1.83 | 2.29 |
| writer's form, standard deviation of A | 0.98 | 0.97 | 0.97 | 0.96 | 0.98 |

- Bootstrap standard errors over frames are 0.05 to 0.09 at ln 10 + 2 and 0.09 to 0.31 at ln 10 + 4.
- In the zone from 1 px to r/2 the writer's form gives 1.48, 2.78 and 1.81 at ln 10 + 4 for r = 6.1, 11.9, 23.3.
- So a standard deviation ratio of 0.96 to 0.99 coexists with a tail 1.4 to 2.8 times too heavy. The change turned a
  conservative border (lab, small radii) into an anti-conservative one at every radius.
- At r ≥ 11.9 both forms are inflated about equally, so part of the excess is the border itself (the derivative filters
  see the reflected image), not the normalisation.

The same shows downstream:

| | writer's operator | lab's operator |
|---|---|---|
| background visible peaks with evidence ≥ 6 nats, density at the border / interior, bands 0–3 | 0.95, 2.98, 2.36, 1.78 | 0.13, 0.58, 2.53, 2.06 |
| answered objects on neither box nor site that lie within 8 px of the border (5.5 % of the area) | 20 of 88 | 7 of 74 |
| false points with centre within 1 px of the border (1.4 % of the area) | 13 of 163 | 3 of 142 |
| boxes touching the border found, of 104 | 91 | 84 |

- Of the 14 new border points in the writer's own sheet (`writer/work/border_new_false.png`), 10 sit on the two
  outermost rows (0, 1, 510, 511) and all 14 within 6 px of the border. I see a body cut by the frame in five or six,
  as the writer says; the others are on nothing.
- In f0197 the change alone raises the false points from 2 to 6 (7 in the delivered operator), and in f0194 it removes
  the frame's only answer (`writer/work/ev_c4/errors.csv` against `ev_lab`). So one of the "two frames [that] get no
  answer" of Section 5 is made by this change.
- Inside the delivered operator the change is worth −4 ± 4.0 AP, +2 ± 4.6 AT and +12 ± 6.4 false points
  (84 | 58 | 151 with the lab's border form and the other three changes; `writer/work/ev_w_reflect`, reproduced in
  `rerunB`). With the lab's form the operator finds 85 border boxes and makes 11 false points within 8 px of the
  border; with the writer's, 91 and 21. Alone the change is −9 ± 3.9, +3 ± 3.8, +13 ± 6.8, as the report says.

**Consequences in the text.**
- F5 attributes the border points to bodies: "It also answers on bodies cut by the frame that have no box: 21 of the
  163 false points lie within 8 pixels of the border". By the writer's own look this holds for fewer than half.
- `CHANGES.md` rejects the border-margin variant because "the premise it was built on (a biased null at the border) was
  not supported by the measured standard deviations". The premise is true in the tail.

**What the writer should do.**
- State that Proposition 6 concerns the second moment under independence, withdraw "the most that a stationary
  background law allows" and "the premise … is met on the data", and add the tail table.
- Answer referee M's objection in the text.
- Then either repair the step by the operator's own principle (read the law of A by class of N_in/N, that is, in the
  frame's border zone, instead of over the whole frame), or keep the change and move the cost into F5 and P8 with the
  right cause: a background law that is too heavy on the border rows. The outermost rows hold 8 % of the false points
  on 1.4 % of the area.
- Correct the reason given for rejecting the margin variant.

### 2. White balance and exposure: an invariance asserted, a failure measured, and no entry in the predicted failures

**What the report claims.** After Proposition 1: "the visible statistic does not depend on white balance, exposure or
any invertible mixing of the channels", with the reservation that a recoloured and clipped 8-bit image does not satisfy
the premise. No failure F1–F12 and no prediction P1–P8 concerns colour or exposure.

**What the data say** (`wb/WB.md`; visible image only, rounded and clipped to 8 bits; baseline 80 | 60 | 163).

| Change of the visible image | Clipped pixels | AP n.f. | AT n.f. | false | Difference (AP; AT; false) |
|---|---|---|---|---|---|
| gains R, G, B = 1.08, 1.02, 0.84 | 1.4 % | 85 | 76 | 180 | +5 ± 5.9; +16 ± 6.6; +17 ± 11.4 |
| gains 0.92, 1.00, 1.16 | 0.9 % | 87 | 69 | 173 | +7 ± 5.7; +9 ± 5.8; +10 ± 10.7 |
| gains 1.16, 1.00, 0.92 | 3.1 % | 82 | 98 | 232 | +2 ± 9.8; +38 ± 17.4; +69 ± 29.5 |
| all channels × 1.30 | 8.3 % | 100 | 66 | 168 | +20 ± 7.0; +6 ± 5.1; +5 ± 9.9 |
| all channels × 0.60 | 0 | 77 | 62 | 165 | −3 ± 3.8; +2 ± 2.4; +2 ± 7.3 |
| tone curve, exponent 0.7 | 0 | 92 | 62 | 161 | +12 ± 7.5; +2 ± 6.8; −2 ± 11.5 |

- The proposition itself is exact: on real-valued images the gain changes V by at most 1.7e-4.
- Rounding to integers alone, with no clipping, changes V by up to 2.5 nats (mean 0.02 to 0.06 per frame).
- The first row is the gain that the lab's referee P applied to the morning frames of the lab's operator, here applied
  to all frames (P: 90 | 61 | 142 → 86 | 73 | 144; `lab/reports/REVIEW_P_3.md` §2.5). The writer's digest lists it under the predicted failures for May
  (`REVIEWS_DIGEST.md`, section 6), with P's remark that May's camera will not have January's white balance.
- With the first gain the morning AT boxes not found go from 41 to 56; with the third, noon false points go from 32
  to 112.
- These effects are as large as or larger than the grey display (+10 AT) and the 12-pixel offset (+11 AT), which the
  report does list.

**What the writer should do.**
- Replace the sentence after Proposition 1 by what holds: invariance for real-valued images, lost on 8-bit images
  through rounding and clipping in the weakest colour direction, with the measured sizes.
- Add the failure to Section 6 with its derivation (the whitening stretches the direction in which coding errors are
  largest) and a prediction for May. A tone curve is not covered by the proposition at all and should be said so.

### 3. Change 1: the tail shapes installed are those of the lab's operator, not of "this operator"

**What the report claims.** Table 2: the eight shapes are "maximum likelihood on peaks on no site, registered frames,
the lab's script on the statistics of this operator". `CHANGES.md` presents the change as the correction of "a constant
with a wrong source".

**What was done.** The lab's estimator was run on the lab's cache `fin2`, the statistics of the lab's delivered
operator (`writer/work/CONSTANTS_PROVENANCE.md`, section 1). The writer's operator has other statistics, because
change 4 alters the ring statistic at the border.

**What the estimator gives on the writer's own operator** (`tailshape/TAILSHAPE_C.md`; candidate tables of
`writer/work/run_w2`, verified equal to `candidates()` of the operator; 185 registered frames; bootstrap over frames).

| List | Estimate on the writer's operator | In `PARAMS` | Bootstrap s.d. |
|---|---|---|---|
| V band 3 | 1.09 | 1.10 | 0.007 |
| Th band 1 | 1.07 | 1.08 | 0.009 |
| Th band 3 | 1.08 | 1.09 | 0.007 |
| the other five | as in `PARAMS` | | 0.006–0.010 |

- On the writer's operator the estimator returns the lab's original thermal values (1.11, 1.07, 1.02, 1.08), the ones
  change 1 replaced.
- Each step of 0.01 is about one bootstrap standard deviation: the estimator cannot tell the two sets apart.
- So change 1 repeats, for the delivered operator, the error it corrects, and the source stated in Table 2 is wrong.
- The report also omits what the writer's digest records of this constant: the lab's referee found that it is a strong
  lever (all shapes at 1.00 or at 1.10 give 129 or 227 false points) and that its spread with one session left out is
  up to 0.10 (`REVIEWS_DIGEST.md`, section 4).

**What the writer should do.**
- Either estimate the shapes on the delivered operator (which undoes the thermal part of change 1 and moves V band 3),
  or keep the values and state their true source.
- In both cases give the uncertainty of the shapes and the sensitivity of the answer to them. On the training frames
  the two thermal steps are worth −2 ± 1.4; −1 ± 1.0; +1 ± 2.2 on the lab's operator (change 1 alone) and nothing on
  the delivered one: with the lab's shapes it gives 80 | 61 | 164, two frames changed (`rerunB/REPORT_B.md`).
- Treat c alike or say why not: c was iterated on the final operator, the shapes were not, the priors were not.

### 4. Proposition 12 (invariance to the calibration of the candidates) is false for the step as executed

**What the report claims.** If h is increasing and affine on [τ, ∞), τ the tail level of the list of object statistics,
replacing every M_j by h(M_j) changes no z_j and no L_j. The proof ends: "The weighted fit of (4) uses the same ranks
and ratios, with weights that are unchanged."

**The flaw.** The second pass (`fit_law_w`) has its own tail level, defined on the cumulated background weights. The
objects at the top have weights near zero, so this level lies lower in the list than τ. Its excesses then reach into
the region where h is not affine.

**Check** (`own/prop_inv_check.py`, 55 frames of `run_w2`; h the identity above τ and a compression by 0.3 below).
- The weighted tail level is below τ in 55 of 55 frames.
- The largest change of a log-odds is 1.75 nats (median over frames 0.61); among objects with |L| < 5 it is 0.40.
- Eight objects change side of the threshold.

**What the writer should do.** Restate the proposition with h affine above the lower of the two tail levels (the proof
then goes through), and weaken the sentence that follows it accordingly: the candidate mixture enters through the order
of the objects and through the shape of their statistics over a wider upper part of the list than the top 30 %.

### 5. Constants and choices labelled "convention" that the lab reached on error counts

The report says that only two constants are of kind S (the censored share, the number of passes). The lab's files show
more (`constants_history/CONSTANTS_HISTORY.md`; I read every passage cited below).

| Constant or choice | Writer's kind | What the lab's files show |
|---|---|---|
| tail of a list = top 30 % | C | fixed after the top-10 % form lost on counts, "185/182 against 153/133" (`FINAL_REPORT_round2.md:702-704`); the lab concedes "the tail constants (top 30%, 30% censored) were reached by the count" (`RESPONSE_2.md:87`). Same evidence as for the censored share, which the writer labels S |
| exponential shape of the number of mines | C | chosen on the operator's count of answers on mine-free composites, 388 against 153 (`lab/work/STATE.md:337-341`). The report's text says so; the table says "convention" |
| thermal annulus 1.3r–2r | C | the wider surround was measured (326 against 317) and refused under the rule "at a dev count not above the present one" (`FINAL_REPORT_round2.md:728-746`) |
| form of the palette scalar | C | the palette-position alternative was refused on counts twice (`FINAL_REPORT_round2.md:723-727`: "14 more morning AT misses: the hot plastic bodies of the morning profited from the stretched hot end of our scalar"; `FINAL_REPORT.md:803-804`). The writer's grey-arc run (+10 AT, nine in the morning) repeats this measurement |
| reading window r_b/3 | C | kept after a referee's count with a wider window (`RESPONSE_1.md:102-105`) |
| σ_t = 2 px | G | the lab reclassified it as a convention (`RESPONSE_1.md:53`) |

Structural choices that the table does not list at all, each adopted on counts by the lab:
- the sum of the edge and line fields (errors 422 → 328, `lab/work/STATE.md:33-34`);
- objects reported at the founder (`FINAL_REPORT.md:808-817`);
- the posterior gate of the spacing law in place of a test (`lab/work/STATE.md:394-402`);
- the spacing law itself and candidates as units: the lab's round-2 report counts them among four decisions that
  "selected what is in the operator" by "looking at a dev count" (`FINAL_REPORT_round2.md:684-686`).

**What the writer should do.** Relabel these, add the structural choices to the table or to a list beside it, and
correct the sentence that only two constants were reached on the count. The sentence "No estimation script reads an
error count" is true and can stay.

### 6. Change 3 (number of mines integrated out): the proof is valid; the account around it is incomplete

Proposition 13 is correct and `_integrate_mu` computes it (I checked the formula, the bound and the code; `s28`
reproduces). The change is justified as the repair of a step that did not compute what the account said. Four things
are missing or overstated.

- **"Proportional".** The text after the proposition and F8 say the probability "is proportional to E[μ | z]". The
  proposition gives a lower bound, not a proportionality.
- **The prior.** The integration is over the exponential prior, which the report itself rejects by 95 nats and whose
  shape the lab chose for the behaviour of the plug-in at the mode. Once μ is integrated that reason is gone, and the
  report does not say what now justifies the shape.
- **The lab's instruments were not repeated**, although the lab chose this very step on them. I repeated them
  (`minefree/MINEFREE.md`; the composites are rebuilt exactly, and the lab's operator reproduces the lab's numbers).

| | lab's operator | writer's operator | writer's without change 3 |
|---|---|---|---|
| composites without boxed mines: answers; frames with an answer (of 217) | 146; 31 | 172; 36 | 168; 33 |
| composites with 1–3 boxes kept (93 AP, 293 AT) | 32 \| 31 \| 99 | 31 \| 30 \| 123 | 33 \| 30 \| 114 |
| training frames | 90 \| 61 \| 142 | 80 \| 60 \| 163 | 86 \| 62 \| 156 |

  - Change 3 barely alters the behaviour on frames without mines (172 against 168 answers). The fear that it removes
    the lab's "empty frame" property is not borne out.
  - On few-mine composites it adds 9 false points, the figure the lab's referee M had measured (+9 ± 3.1,
    `REVIEW_M_3.md:146-148`). The writer quotes M's training triple and not this.
  - With the writer's operator and the lab's border form, without change 3, the composites still give 167 answers in
    32 frames: most of the rise from 146 comes from changes 1 and 2, which move the training counts by two units at
    most.
- **The evidence for "one scale across frames" is two frames** (f0195 and f0191). In f0195 the best object is not on a
  box, so there the higher score is no gain. The `s26` table compares the lab's operator with the delivered one, which
  differs by all four changes; the comparison that isolates change 3 is not shown.

**What the writer should do.** Correct "proportional"; say what the exponential shape rests on after the change; report
the three rows above; give the `s26` table in full.

### 7. Evidence that does not show what the sentence claims

- **Rim (Assumption 4).** The report: "At the centre of the 534 boxes …, the visible ring alignment at the radius of
  the box is at a median of 11.7 standard deviations of the background, above 5.2 for nine boxes in ten and above 3 for
  all." `s20` takes the maximum over three radii and a 7×7 window. That maximum at random background positions has a
  median of 1.8 s.d., and 9 % of them exceed 3 (`border/BORDER_NULL.md`, part 3). At the centre pixel and the nearest
  radius, as the sentence reads, the boxes have a median of 5.8, a 10 % point of 1.6, and 77 % above 3. The assumption
  still holds (0.2 % of background positions reach the boxes' 10 % point), but the sentence overstates it about twofold
  and names the wrong statistic. With the delivered border form the median is 11.6 and the share above 3 is 0.998.
- **Offset (Assumption 2, Section 3.7).** "Within 2 pixels … in 127 frames (63 %)", "4.1 pixels", "3.7 pixels" are the
  numbers of the lab's operator: the stored `registration_lab.csv` is byte-identical to `s08` run on
  `lab/operators/final`. The writer's operator gives 124 frames (61 %), 4.2 px and 3.6 px (`rerunA/REPORT_A.md`).
- **Object law (Assumption 9).** The report gives one bin (stated 0.49, observed 0.48 on a box or a site). The script
  prints seven. Against a box or a site: 0.09 → 0.05, 0.28 → 0.21, 0.49 → 0.48, 0.70 → 0.75, 0.88 → 0.86, 0.98 → 0.92.
  Against boxes, on which the test is counted: 0.49 → 0.26, 0.70 → 0.55, 0.88 → 0.63, 0.98 → 0.90. For the largest band
  a stated 0.97 is observed at 0.60 (10 objects). The whole table belongs in the report.
- **False points "on a site without a box" (74 of 163).**
  - I looked at 24 of the 74 (`crops/site_00.png`, `site_03.png`): all show a compact body or a hot spot at the
    projected position, so the claim holds on the sample.
  - Seven of the 74 are on the two "probable" sites that the lab added to its layout from the answers of an earlier
    operator; for those the label is circular (`rerunA/REPORT_A.md`, part c).
  - Four of the 89 "on no site" are in frames that have no layout.
- **Grey display (Proposition 2, F3, P7).** "A grey display of the same scene costs ten AT boxes" is the result for one
  hypothetical display, grey proportional to the arc length of the palette, which the report itself says the data
  cannot confirm. The difference is +10 ± 5.5. F3 and P7 should be worded as conditional on that hypothesis.
- **"No more than before at noon (2 of 483)"** (F2) is true against the lab's operator; this operator misses 1 at
  baseline.

**What the writer should do.** Correct each sentence to what the script computes, and run `s08` on the delivered
operator.

### 8. "On the outline of a disc both fields point along the radius" is wrong for the line field on an edge

After Proposition 3 the report says that by part (ii) both fields are radial on the outline of a disc. For a disc
bounded by an edge, g'' vanishes on the outline while g'/ρ does not, so by the report's own condition the principal
axis of S there is tangential; it is radial only at about one derivative scale to either side, and only if ρ exceeds
that scale.

Check on synthetic step-edge discs with the operator's functions (`own/disc_line_field.py`; alignment at the centre):

| Disc radius (px) | 2.5 | 3.9 | 6.1 | 9.5 | 14.9 |
|---|---|---|---|---|---|
| edge field | +4.97 | +4.95 | +4.95 | +4.95 | +4.97 |
| line field | −1.70 | +0.42 | +1.94 | +3.11 | +3.01 |

- For the smallest mines bounded by an edge, the line field votes against the rim and removes a third of the summed
  alignment. On a thin ring both fields agree (edge field +3.3 to +4.4, line field +4.9 to +5.0).
- This bears on F1: the report explains the small-mine failure by "any compact dot answers"; for an edge-bounded disc
  of 2 to 4 px there is also a loss.

**What the writer should do.** Correct the sentence, state the case of an edge, and add the loss to F1.

### 9. Predicted failures: one contradiction, one misattribution, several obvious omissions

- **P3 against F11.** F11: the number of false points on mines without a box "cannot be predicted from January". P3:
  "the number of false points per frame is not below the January value of 0.75". P3 is not derived; one of its three
  parts is declared unpredictable two pages earlier.
- **F5** attributes the border points to bodies cut by the frame (finding 1).
- **Missing, and known to the writer through the digest or shown above:**
  - white balance, exposure and tone of the visible image (finding 2);
  - the heavy background tail on the border rows (finding 1);
  - shadows: the digest records that every small pale January mine has a cast shadow a body-width long and that a May
    noon has none (`REVIEWS_DIGEST.md`, sections 2 and 6). The report introduces the line field as the detector of "a
    shadow [that] follows the outline" and never asks what the statistic loses without one;
  - the thermal reading is taken in the candidate's own band only, so a thermal signature wider than the visible body
    is read as silent (the lab's case of the cold metal disc, digest section 2);
  - the spacing iteration cycles in 6 of 189 frames within its six passes (digest section 3); the report describes the
    iteration as running "until the set of anchors is stable";
  - frames without mines: January has none; I measured the composites (finding 6), 0.79 answers per frame.
- **Several predictions cannot fail.** P1, P4 and P5 are directional statements that hold for almost any detector.
  Where the report has a number (the border, the thermal-silent morning, the spacing law) the prediction should carry
  it.

### 10. Claims of the lab adopted without a check

The report marks most of these as not repeated, which is correct practice; they still carry weight in the argument.

| Claim | Where used | Status |
|---|---|---|
| the lab's layout (sites) | Assumptions 9, 10, 12; F11; 21 constants | geometry checked in-sample; 48 views looked at, half show nothing. I add: 24 of the 74 false points on sites looked at, all show a body |
| one session left out: 91 \| 68 \| 151 | Section 4, the only out-of-sample evidence on the constants | measured on the lab's operator, not on this one; not repeated after four changes |
| covering a quarter of each box: 75 % → 44 % of AP found | F6 | lab's operator; not repeated |
| implanted yellow discs | F7 | referee's run on the lab's operator; not repeated |
| σ_t = 2 px from the resolution | Table 2 | not measured |
| more than half of the spread of the priors of a is noise | Section 4 | not re-measured |
| a pale stone answered at noon | Section 5 | not checked |
| priors, spacing laws, law of ln cv | Table 2 | estimated with the lab's operator, not re-estimated; the report says so |

**What the writer should do.** Repeat at least the session-left-out count on the delivered operator, since it is the
report's only statement about constants off the frames they were fitted on.

### 11. Smaller points

- **Numbers.**
  - False points within 8 px of the border: 20 in Section 3.4 and Section 7, 21 in Sections 5 and 6. The delivered
    operator has 21; 20 is change 4 alone.
  - Time and memory: 5.7 s and 383 MB in the report; the organiser measured at most 5.0 s and 418 MB.
  - Section 7: "away from the border the two operators differ by one box and one false point". It is one box and two
    false points (135 against 133 at 8 px or more from the border).
  - Section 7: changes 3 and 4 "raise the false points … by about two standard errors". Change 3 is +13 ± 4.3, three
    standard errors.
  - "About 3,080 candidates": the mean is 3,072.
  - Proposition 5 gives Var A for one field; the predicted standard deviations of Section 3.4 use twice that (two
    fields assumed uncorrelated). Say so.
- **Steps of the code not in the text** (none changes a conclusion): the weighted law's tail level and its conditions
  (W ≥ 5, r ≥ 3); the score −20 for frames with fewer than 5 objects; no offset when fewer than 5 visible peaks; the
  pre-selection of 2,400 maxima; the starts of the two EM runs; the cap of the hard-core distance and the seed in the
  simulated null of ln cv; the fallback and the floor (−30) of the spacing evidence; the background law of an anchor
  computed without itself.
- **`ring_alignment` caches the transform of the all-ones image per FFT size, not per image shape.** Harmless in the
  sandbox (one frame per process) and in the writer's runs (one shape per process); wrong if two image shapes with the
  same padded FFT size are processed in one process.
- **The failure figure** is said to be "chosen by a fixed rule"; the rule for panel (b) excludes three frames by name.
- **The morning AP share of boxed views (13 %)** rests on five sites, by the writer's own layout notes.
- **The block bootstrap** resamples blocks of ten consecutive frames, but one flight shows the same mines throughout a
  session; the standard errors are likely too small.

### 12. The changes: were they chosen on the targets?

No, with one declared exception.

- The stored runs give the sequence (`writer/work`, by time): change 3 alone (06:57), the operator with changes 1–3
  and the lab's border (07:09, 84 | 58 | 151), with the arc form (07:11, 80 | 60 | 163), with the margin variant
  (07:15, 84 | 61 | 166), then the ladder. Each change was evaluated once.
- The margin variant was refused on training counts, and `CHANGES.md` says so.
- With the four switches off the code gives the lab's answer in every frame; my re-run of `s15` is identical to the
  stored ladder, and of `s16` to the stored transforms.
- The organiser's diff against the lab's operator shows the four changes and nothing else; all four are listed in
  `CHANGES.md` and in Section 7 with their reasons and measured effects.
- The complete operator was scored with the lab's border form and with the writer's before the ladder was written
  (07:09 and 07:11). The form kept has more false points (163 against 151) and fewer AP misses (80 against 84), so the
  counts do not show a selection; the report could still say that both were seen.
- Change 2 (c = 2.83) follows from the stated definition: the ratio is 2.826 at c = 2.83. It hardly depends on c
  (2.828 to 2.824 for c from 2.5 to 3.48), so "fixed point" claims little, and the report could say so. With the lab's
  c the delivered operator gives 79 | 59 | 167 (−1 ± 1.7; −1 ± 1.0; +4 ± 1.8).

Changes 2 and 3 are justified as made. Change 1 is not (finding 3). Change 4 corrects a real defect of the account but
replaces it by a step whose stated property is not the one needed (finding 1).

## What I checked and found sound

- **Reproduction.** All scripts run. Every stored output is reproduced exactly (answers identical in 217 of 217
  frames for both operators; evidence, pattern, border and layout tables identical). The organiser's outputs equal the
  writer's `ev_final` in every frame. The error count equals the organiser's for the three rounds.
- **Proofs.** Propositions 1, 2, 3 (as a statement about tensors), 4, 5, 7, 8, 9, 10, 11, 13, 14 and 15 and Lemma 1
  are valid; Proposition 6 is valid as mathematics and insufficient for its use (finding 1); Proposition 12 is false
  as stated (finding 4). The steps, kernels, constants and clips in the text match `model.py` except as noted.
- **Arithmetic.** The counts by class, size, session, stage and label all add up to the totals.
- **Candour.** The report states that Assumptions 7 and 12 fail, that the score depends on size, that the exponential
  prior is rejected, that the spacing law is a January law, and what the writer did not re-measure.
