# Review M, round 2 — reply to the rebuttal (`reports/RESPONSE_2.md`)

I have now read the rebuttal and the reviews of E, P and S. Section numbers are those of `REVIEW_M_2.md`; R-numbers
are the director's commitments. Counts are *AP missed / AT missed / false answers*. Three checks were run for this
reply on the lab's stored runs and cached candidates (`reviews/m2r_matched.py`, `m2r_checks.py`, `m2r_qpred.py`;
outputs `/tmp/revM2/matched.txt`, `reply_checks.txt`, `qpred.txt`).

**First, faults of my own review, found by reading the others.**

1. **§8, the recolouring test: rounding is not harmless.** I wrote "rounded and not clipped: 30 / 21 / 46" against
   33 / 20 / 46, on every third frame. E ran all 217 frames: rounded and not clipped 97 / 61 / 151, clipped and not
   rounded 102 / 75 / 169, against 91 / 62 / 138. Clipping is the larger part and rounding is a real second one
   (+13 false answers); my 73 frames could not show it. E's table supersedes mine, and it strengthens R5 b (the
   general form) against R5 a.
2. **§12, "a mine silent in the visible image is not priced out".** True of what I measured (boxes whose visible
   evidence is weak and positive) and false of the case that matters, a mine with no visible reading at all: the
   price is a median 6.4 nats (P §2.3; confirmed, `reply_checks.txt`). I withdraw the sentence in that generality.
   January could not show me the case, because a January box is a mine seen in the visible image (S §3.2 c). See (f)
   below.
3. **§6, §7, numbers taken from a defective layout.** "842 times a site in view has no box, about 660 without an
   object above 0.05" counted S's eight sites with no object under them: the figures are about 500 (471 with S's margin) and about 300. My
   table of §2 used the same labels, so I recomputed it with the eight sites removed: nothing moves (delivered law,
   candidates 0.49 → 0.84, objects 0.49 → 0.56; margin corrected, candidates 0.49 → 0.60, objects 0.48 → 0.23). The
   finding of §2 stands on the repaired instrument. "45% of the false answers are detections of mines" is a lower
   bound (S: four morning mines never boxed).
4. **§4.2, the null of the regularity gate.** I used uniform points. E's null of non-overlapping points is the
   right one for objects and is worse for the gate (52–97% pass).
5. **§10** called the answer of f0043 "equipment", after the report. S shows a person.

## Finding by finding

| my finding | the answer | my position |
|---|---|---|
| §1 decisions inside the noise | conceded (§0.1); rule replaced; R1 a | **accepted**; one sentence of mine corrected (a) and two cautions on the new rule (b) |
| §2 calibration by two errors; the maximum | conceded (§0.2); R2 | **accepted**; three cautions on R2 (c) |
| §3 model R; the energy term | conceded (§0.4); R4 | **accepted**; one number added (d) |
| §4.1 the law's null holds | used in 2.2 | — |
| §4.2 the gate is not a test | conceded (§0.3); R6 a, b | **accepted** |
| §4.3 the joint law of two anchors | declined (2.6) on P's measurements | **accepted as deferred** (g) |
| §4.4 edge; §4.5 removals, Prop. 9, spread | R6 c, d, e | **accepted** |
| §5 fusion; registration not measured | conceded (§0.10); R7 a | **accepted**; R7 b needs care (e) |
| §6 the unit through every prior; c | conceded (§0.12); R3 | **accepted** |
| §7 boxes and mines; no shifted threshold | agreed (2.4) | **accepted**; the statement for §0 and §9 is the right one |
| §8 propositions and statements | all accepted (§1) | **accepted** |
| §8 recolouring | conceded (§0.6); R5 | **accepted**; one caution on R5 a (h) |
| §9 constants; tail constants reached by the count | accepted (§1; R2: test of exponentiality, censored count from the fit) | **accepted** |
| §10 errors | R8, R9, R10, R12 | **accepted** |
| §12 thermal-alone mines | — | **withdrawn by me** (fault 2); what follows from it is in (f) |

## What still stands, or needs care in the commitments

**(a) Rebuttal 2.1: the two-illuminant colours with the covariance weighting, at matched false answers.** The
director is right that my bootstrap was taken at the threshold and that I had no standard error for the curve. I
computed it (`m2r_matched.py`: both runs thresholded to the same total of false answers inside each bootstrap draw;
difference of misses, variant − final configuration):

| at false answers | 45 | 90 | 138 | 150 |
|---|---|---|---|---|
| both changes (`c12covP2_P_lay`) | −24 ± 25 | −31 ± 16 | −18 ± 12 | −18 ± 11 |
| share of draws below 0 | 0.74 | 0.94 | 0.94 | 0.95 |
| two-illuminant alone | −6 ± 27 | −3 ± 17 | −5 ± 11 | −5 ± 10 |
| covariance alone | −8 ± 16 | −4 ± 9 | −1 ± 10 | +2 ± 9 |

So my sentence "not a gain that the data can show" was too strong for the curve: the combination stands at 1.5 to
1.9 standard deviations at 90–150 false answers, with the same sign in the three sessions at 150 (−20 / −6 / −4),
where at the threshold it was −2 ± 14. It is suggestive and not established, and neither part shows anything
alone. Two things follow for R1 a. A comparison "at 45 answers on no box", which the report quotes throughout, has
a standard deviation of 16 to 27 misses: it is the noisiest point of the curve and should stop being the reference.
And the points of one curve are not independent tests; one pre-stated point (or the area between two) should be
named before R11 is measured.

**(b) The new rule.** "Indistinguishable decides nothing; the model's statement is adopted if its own evidence
supports it and no instrument shows harm" is the rule I asked for. Two consequences should be written with it.
With a standard deviation of about 11, nearly every single change of round 3 will be indistinguishable, so the
count will not police the sum of them: report the final operator against the round-2 operator with its paired
standard error, at the threshold and at one pre-stated matched point, as the one comparison of counts that can
decide. And with a dozen items, one will cross two standard errors by chance; the evidence stated in advance for
each item (as R7 does) is what guards against that, and R4, R9, R10 should each have theirs written before the run.

**(c) R2, the posterior of an object.** (i) Order: in my diagnostic the corrected margin *alone* worsens the
ranking as well as the calibration (157/136 against 145/115 at 45 false answers, 131/100 against 113/77 at 90): the
two repairs are one change, and "with and without each part" must not become a reason to stop after the first.
(ii) The objects of level 3 are formed from the candidates' posteriors (greedy order by log-odds, link level), so
the population an object's maximum is ranked in depends on the fit it corrects; define the grouping by geometry
alone, or say that one pass is taken and show that a second changes nothing. (iii) The number of candidates of an
object grows with its size in pixels (a median of 5–6 for a non-mine near the threshold, 11–15 for a mine, which
is larger); its two laws must be per band, or it is a size prior under another name, to be reconciled with R9.
(iv) A shape per band "pooled over frames" is a January number of kind E: the margin differs by session for the
thermal sensor (0.39 / 0.67 / 0.71 of nominal at 5 nats); it needs the session-out test like the others.

**(d) R4.** For the record, the one number of my helper's table I did not quote: at a strict threshold (12 false
answers on the 73 frames) the derived weight gave 55/41 against 47/35, and at 46 false answers 32/18 against
31/19. Both are inside the noise of 73 frames; the all-frames run of R4 decides, on the matched point of (a).

**(e) R7 b, "S's account and M's are the same mechanism; this form removes it".** They are two mechanisms. S's:
two alternatives inside one sensor are re-ranked together at level 2, and every warm mine loses about ln 2 of
evidence; that acts on mines, at candidate level, and two separate sensors remove it. Mine (§2): more statistics
give more candidates per object, and the maximum over them inflates the posterior of *background* objects; that
acts at object level, and a third sensor with its own peaks increases it. So R7 b removes S's cost and adds to
mine unless level 3 (R2) is in place when it is measured; the order of §5 has R2 first, and R7 b should be judged
only on that configuration. Second, "two exclusive thermal states as two sensors" is two statements. Two sensors
that are independent given "mine" let a mine show in both with probability q_warm·q_cold; exclusive states are one
three-way variable (warm, cold, silent) with likelihood ratio (1 − q_w − q_c) + q_w·LR_w + q_c·LR_c. S's physics
(one sign per body per session) is the second form, and it is the one whose cold share can be fitted to nil.

**(f) Rebuttal 2.5, the prior of q_V.** I agree that a share of thermal-only mines cannot be estimated from
January and I do not ask for one. What stands is what the present number is. With the January prior replaced by a
flat one, the dev result does not move at all (92 / 63 / 136 against 91 / 62 / 138; 147/115, 116/79, 91/63 along
the curve; the same reliability table; `m2r_checks.py qflat`), and the price of a candidate with no visible
reading goes from 6.4 to 6.9 nats, the value of the clip at 0.999 (in one frame in twenty the fit then lets q_V fall below 0.17, and no answer
changes). So the January estimate is inert, and the
price is set by a mode at the boundary and a clip: it is not something the frame or January measured, and E adds
that the prior's weight comes from three frames. The lab's own device for a parameter known from few
observations is the predictive value (Proposition 6). Applied to q_V under a flat prior it gives a price of
2 nats and 91 / 58 / 147 (`m2r_qpred.py`): among the answers with less than 2 nats of visible evidence, seven more boxed
morning mines, three more unboxed ones and twelve more on no mine, seven of them in the afternoon; +5 on the
equal-cost count, inside the noise. I do not ask for its adoption on that; January cannot decide it either way. I ask that §5 and §9 of the
report state the 6.4 nats as a convention of the fit and not as an estimate, and that P's implants (R1 b) be run
under both forms, since that instrument, not the dev count, speaks of this statement.

**(g) Rebuttal 2.6, the joint law of two anchors.** P measured the neighbouring ideas on the lab's objects
(displacement repetition: 0.23 nats per held-out box and no change of the count; the hull: no gain), which is
better evidence than my argument from the geometry of a ring. I accept the deferral and the order (the far tail
and the edge first). The report should then say what my §4.1 implies: the 31–34 non-mines the law admits are its
chance rate, a floor of the law as it is, not a defect awaiting a remedy.

**(h) R5 a, saturated pixels given no weight.** In the lab's recolouring row the outliers are produced by the
clipping and therefore sit exactly at 0 or 255: R5 a will remove that row's cost by construction, and the row
will no longer measure the exposure E and I described (a deviation of a few grey levels along the weakest colour
direction, from whatever cause). Keep a row whose outliers are not at the rails: E's rounding-only variant already
is one (97 / 61 / 151), and the JPEG row another. And measure R5 a on the frames as given: 1.1% of the morning
pixels have a channel at 255 and 35% of the morning answers on boxes lie within 2 px of one
(`reviews/m2_saturation.py`); a rim that passes through a highlight loses those votes.

## Summary

Everything is accepted as answered. One sentence of mine is corrected on the director's objection (a: the
combined change of C7 and C8 is at 1.5–1.9 standard deviations at matched false answers, not nothing), one
finding is withdrawn on P's measurement (§12, the thermal-alone mine) and three numbers are corrected on E's and
S's. Nothing is held open as a disagreement. Points (b), (c), (e), (f) and (h) are the places where, as I read
them, the commitments can fail for a reason that is in the mathematics before any image is involved: a rule under
which the count no longer polices the sum of changes; a level 3 defined on objects that depend on the fit; a
third sensor added before the maximum is repaired; a price of 6.4 nats that is a clip; and a test that a remedy
passes by construction.
