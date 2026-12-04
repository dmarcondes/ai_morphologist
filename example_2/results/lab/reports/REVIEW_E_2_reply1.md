# Reviewer E: reply to the response of round 2

This is my reply to `reports/RESPONSE_2.md`, finding by finding, using the numbering of `reports/REVIEW_E_2.md`. I
have now read the reviews of M, P and S, and where they bear on my findings I use them below.

One check is new. It concerns commitment R5 (a), and its script is `reviews/E2r_saturated.py`, with output in
`/tmp/revE2/saturated.txt`.

The response concedes almost everything I raised, and its commitments cover every request of my review. What stands
is narrow:
- one caution on R5 (a), with a measurement;
- a few things I ask to see reported alongside commitments the lab has already made.

## Finding 1: the spacing law carries the round, and its guard is not a test. **Accepted; one point corrected in the lab's favour.**

The claim of §9 is withdrawn (§0.3). R6 (a), (b) and (f) are what I asked for:
- a test at a stated level against the frame's null;
- the law tried on random and sheared anchors;
- the triple with and without the law, per session, as the headline.

M's bootstrap (`REVIEW_M_2.md` §1) puts numbers on my first point. The law's effect is −35 ± 17 on the equal-cost
count, and the whole round is −31 ± 22 against round 1. So the round's gain against boxes *is* the spacing law, and
it is about two standard deviations from nothing.

**Corrected in the lab's favour: "answers on unboxed mines are made by construction".** §2.2 contests this, and on
the evidence I withdraw it as an objection to the calibration table:
- The sensors-only table, before any pattern, is calibrated to the same degree (0.49 → 0.55, 0.70 → 0.75,
  0.89 → 0.92).
- M's mirror test (§4.1) shows that the law admits non-mines at the chance rate Proposition 9 predicts: 32 at mirrored
  positions against 31 at the true ones. Meanwhile it admits 84 boxed mines against 13.
- So the law's 31 admissions on unboxed sites are mostly what the layout says they are, mines.

What I keep is a caution about the instrument, not about the law. S showed (`REVIEW_S_2.md` §3.2) that the layout
has eight empty sites and lacks four never-boxed morning mines. The "mine / no mine" columns of every table that uses
it should therefore be restated after R1 (d), as the response commits to.

**Two things to report with R6, both already within the commitments:**
- *The cost of a real test.* A one-sided 5% test of regularity passes in only 59% of the dev frames with ≥ 4 anchors,
  where cv < 0.5 passes 94% (`reviews/E2_cv_dev.py`). R6 (a) will therefore switch the law off in about four frames
  in ten in January. The dev count will rise, and that rise is the honest price of the guard. I ask that it be
  reported as such, not undone by moving the level. Fix the level (5%) before measuring, as the new rule says.
- *The hull.* I had asked for the hull of the anchors. P measured it on the lab's objects (293–302 against 282), and
  the response declines it on that measurement. I accept: R6 (c) (the edge) and R6 (d) (the far tail) are the better
  form of what I asked for.

## Finding 2: whitening turns chromatic outliers into rings. **Accepted; a caution on R5 (a), with evidence.**

The cause is conceded (§0.6) and R5 commits to both remedies, measured on every visible stress row with the
float / rounded / clipped decomposition. That is what I asked for.

**The caution.** R5 (a) says that "a pixel with a channel at 0 or 255 carries no colour information: it is left out
of the covariance and its votes have weight zero". In the *unaltered* dev frames such pixels are not rare outliers
in the morning (`reviews/E2r_saturated.py`):

| session | pixels with a channel at 0 or 255 (median per frame / max) | boxes containing at least one |
|---|---|---|
| morning | 1.2% / 3.4% (all 75 frames) | **598 of 626** |
| noon | 0.02% / 0.13% | 314 of 706 |
| afternoon | 0.004% / 0.24% | 137 of 431 |

The near-black specks that the clip turned into rings were already at B = 0 in the original frames (RGB about
(10, 3, 0); `reviews/E2_green_results.md`). The frosty highlights and the white centres of the morning domes are
probably the 255s.
- *The risk.* Giving these pixels zero votes would remove evidence inside almost every morning box: the bright core
  and rim of the metal dome, the group whose misses R9 and R11 are meant to recover.
- *What I ask.* Measure (a) in two forms:
  - pixels dropped from the covariance only;
  - pixels dropped from the covariance and the votes.

  Report the morning AT misses for each next to the stress rows.
- *Expectation.* I expect the first form to keep most of the protection. In vis_green the damage comes from the
  speck's magnified colour deviation, which a covariance estimated without the speck still magnifies. That is why
  (b), the Winsorised deviation, is probably the remedy that matters.
- *Also to report.* The rounding share (+13 answers on no box when nothing is clipped) is not near clipped pixels,
  and neither (a) nor (b) is shown to address it. Report it separately.

## Finding 3: answers on no box tripled, and the mine-free test doubled, from the sensor stage. **Accepted.**

§2.3 accepts the rule was set aside and adds, from M §6, that the correction was itself half done: the consistent
form gives 101 / 70 / 112. R3 measures the mine-free and few-mine composites with the prior at half and double
weight, per session, in the main result. It also measures the fit's own evidence for "at least one mine" on
mine-free composites. That is what I asked for.

§2.4 accepts the statement I asked for: the operator is calibrated for a quantity that is not the one counted, with
M's 45% and S's correction of "a quarter". I accept that declining a box threshold is argued on measurements by three
referees (M's session-out threshold 294, S's boxing law 292): it is not a preference.

**One thing stands until R3 reports.** The operator's prior keeps at least one mine in every frame (floor 3.9
candidates), and the mine-free composites give 0.71 answers on no box per frame before the spacing law, and 1.11 in
the morning. S found that heights above 25 m (§3.3) and the launch point with a person (f0043) occur in January's
flights, and the May flights were flown the same way. So frames with few or no mines in the plot are to be expected
in May.

If R3 finds that the frame cannot say it is empty, §9 must give the mine-free rate per session as the expected cost.
That number is the one the sealed count will see. R3 should then also report the composites per height class
(S's > 25 m frames apart).

## Finding 4: the errors, judged on the images. **Accepted, with three notes.**

- **Morning metal dome.** The cause is conceded (§0.5). R11, the two-illuminant colours behind a metadata gate (the
  operator is given `time_of_day`, so this is within the rules), and R9 (the dome read at the frame's scale) are the
  remedies that follow. Accepted.
- **Noon cold disc, offset hot bodies.** Accepted under R7 (b) and R7 (a): the ungated shift measured on the
  delivered statistic, as round 2 owed.
- **f0191–f0197.** Conceded with P's top-hat ranks (1st–8th), and R10 builds the remedy. S's height measurement
  (above about 40 m) explains why AT mines are dots there. Accepted.
  - *Note 1: list the afternoon bright AP bodies in R10's evidence.* M117, M120, M121, M122, half-sizes 5.2–6.5 px,
    are bright AP metal bodies, among the brightest objects of their tiles. M §4.5 adds M125, M126 and M137, bright AP
    bodies with 9–11 nats of visible evidence that the spacing law *removed*. R10 is restricted to "the two smallest
    bands" (radii up to 6.1 px). I ask that these seven views be listed in R10's evidence and in R6 (d)'s, since four
    of them sit at the band boundary or were lost to the pattern, not to the sensor.
- **Localisation.** Conceded, R8. *Note 2: F128 is also a box slip.* S reads afternoon:3 in f0210 as an AT body boxed
  around its strap alone (§3.2 e). So F128 is a double error caused partly by the box, and R8 may not remove it. I
  accept S's reading and ask that F128 be counted under "slips in the targets" and not as a success or failure of R8.
  F032 and F099 remain cases for R8.
- **Square AT mine (M152) and the border.** §4 declines a remedy because "no referee offers a remedy that follows
  from the model", and keeps it first among the unfinished work.
  - *Note 3.* By `LAB_PROMPT.md` that is the right status for an error whose cause is named. But the lab has already
    built a candidate generator that does not assume a ring: the thermal level-set components of C3's competitor
    (`work/r2/stats/thermal_ls.py`). M152 is plain in both images and carries an L-shaped thermal rim.
  - *What I ask.* Not a commitment, only one fact for the error account: whether that generator places a candidate on
    M152 and on the border misses. That would say whether the remedy is "build a generator" or "use the one that
    exists".
- **Seam answers** (F065, F078, F093, F094, F107, F116, F138). Not answered. They stay in the unfinished list with the
  reflected boundary; R6 (c) does not touch them, since most are not the spacing law's. I ask only that the error
  account give their number.

## Finding 5: statements contradicted by the lab's own files. **Accepted.**

Every item is conceded in §0 and §1 (layout prior, regularity, eleven/fourteen/seventeen, q_V mode, 3.4/4.4,
withdrawn shadow figure, 58 of 254, F032/F128/F099 labels, modes file, ρ from the box centre, port check). The
person of f0043 (S) replaces my "equipment". Nothing stands.

## Finding 6: constants. **Accepted.**

The response accepts the partial premise of Proposition 6 (§1). R2 replaces the fixed 30% censoring by what the fit
estimates. R3 extends the session-out test to the mines-in-view prior and to c.

The spacing laws remain the constants that need the operator run against the targets to be estimated. They are
explicit and session-out tested, which is allowed. M's bootstrap puts their effect outside the noise.

## Finding 7: rules. **Accepted.**

The new rule (§3) answers what my predecessor and I asked about per-session effects: a paired standard error, per
session, with "indistinguishable" written as such, stated before measuring. I note that it now governs eleven
commitments. The count of decisions should be kept, as the response says.

## Findings 8 and 9: reproduction; smaller points. Nothing to answer.

## §11: commitments of round 1. **Accepted.**

R2 (tables per band) and R12 (the missing constants, including the `except` of `operator.py`) close the two partial
items.

## For round 3, in addition to the response's own list

1. R6 (a) at a level fixed in advance (5%), with the dev count it costs reported as the price of the guard (finding 1).
2. R5 (a) in two forms, covariance only and covariance plus votes, with the morning AT misses beside the stress rows;
   the rounding share reported separately (finding 2).
3. If R3 shows the frame cannot say it is empty, the mine-free rate per session and per height class in §9
   (finding 3).
4. The seven afternoon bright AP views listed in R10's and R6 (d)'s evidence; F128 counted as a target slip;
   whether the level-set generator places a candidate on M152 and the border misses; the number of seam answers
   (finding 4).
