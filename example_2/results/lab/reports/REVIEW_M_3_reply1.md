# Review M, round 3 — reply to the rebuttal (`reports/RESPONSE_3.md`)

I have now read the rebuttal and the reviews of E, P and S. Section numbers are those of `REVIEW_M_3.md`;
Q-numbers are the director's commitments. Counts are *AP missed / AT missed / answers on no box*; "±" is the
paired block-bootstrap standard deviation. Two checks were run for this reply on the delivered operator
(`reviews/m3r_scale.py`, `reviews/m3r_p1fix.py`; outputs `/tmp/revM3/reply_scale.txt`, `reply_p1fix.txt`), and one
measurement of my review that I had not reported is given below (`reviews/m3_bandnull.py`, variant `locscale`).

**First, faults of my own review, found by reading the others and the rebuttal.**

1. **§2, "the offset is a similarity": withdrawn.** I wrote that at noon the scale term amounts to "±5 px in x
   between the centre and the edge of a frame". That was an extrapolation over a width the boxes do not span.
   Re-measured on the same per-box shifts: the slope is there (noon −0.98% in y and −1.61% in x, −1.16% and −1.66%
   with the outlying shifts trimmed; S finds −1.4% on AT boxes alone), but the boxes of a frame that carry a
   thermal response lie within a standard deviation of 65 px of each other in x, so the term explains 7.6% of the
   within-frame variance of the per-box shift at noon (median scatter about the frame's mean 4.08 → 3.54 px) and
   2% in the morning and the afternoon. S's bound, with the offset the boxes themselves give (81 / 62 / 144),
   says what any finer model can reach. The director's refusal (2.1) is right and I accept it; what stands is the
   search bound, which he widens.
2. **§3, "the rule would have refused three of the four adopted changes": two.** The rebuttal's argument for the
   registration (2.2) is sound: the covered set removes the visible evidence at every mine, so it violates the
   premise the step states, and my own measurements find the step sound where the premise holds. The exposure
   belongs in §9, as he says.
3. **§4, P₁ under no pattern.** My null was uniform points without overlap (P₁ above ½ in 6–20% of draws; E finds
   9–12%, the same). E's clustered clutter is the case that matters: P₁ above ½ in 62–69% of such sets. And E's
   twenty draws put the cost of the law on patternless anchors at +4.8 ± 4.5 where the report's single draw had
   +16: my "it is not small" was true of the evidence an object may gain and too severe as a statement of cost.
4. **§7 and §1.1, the small mines with strong evidence.** I filed M072–M098 and M115–M142 under "the
   under-confidence of small objects and the plug-in". S and P show the sharper fact: 46 (S) or 48 (P) of the 151
   missed boxes outrank every object on no mine of their frame, and with the scores unchanged the best cut per
   frame gives 54 / 48 / 58. The two statements are compatible (my table by band is against physical mines,
   theirs against boxes), but theirs says what mine did not: for about half of the misses the order is right, and
   what stands above them are mines without a box. The rebuttal's §0.12 is the correct reading, and it bears on
   Q2 (point a below).
5. **§1.1, a measurement I ran and did not report.** Besides centring M in each band, I had run the variant that
   also rescales it by the band's 70–90% quantile range. It is much worse: 60 / 91 / 244 (sum +102 ± 25.0), with
   band 0 at 0.88 → 0.65 and band 3 at 0.46 → 0.09. I should have given it; it matters for Q2 (b).

## Finding by finding

| my finding | the answer | my position |
|---|---|---|
| §1.1 the object posterior does not hold by size | conceded (§0.1, check 1); Q2 a, b; no lower count promised (2.5) | **accepted**; two cautions on Q2 (a) |
| §1.2 the fixed point; the pass set by the count | conceded (§0.5); Q2 c | **accepted** |
| §1.3 μ plugged in at its mode; "its mode is zero" | conceded (§0.4, §1); Q2 d, Q3 | **accepted**; one remark on ε (f) |
| §2 the other sensor read in one band only | conceded (§0.8); Q4 | **accepted**; the named instrument cannot refuse (b) |
| §2 the offset as a similarity | declined (2.1) | **withdrawn by me** (fault 1) |
| §3 the rule as a veto, applied in one direction | conceded (§0.2); Q1; the registration argued as an exception (2.2) | **accepted**, exception included (fault 2) |
| §3 M1 states model R, the operator computes min(w, 5) | conceded (§0.9); Q8, "one of the two" | **accepted** |
| §3 the JPEG lattice | corrected in §1; no build | **accepted** |
| §4 P₁; two models of one pattern | Q6 a, d | **accepted**; (c) |
| §4 the law of the unanswered objects; its dead component | §1; Q6 b; §9 to say what it is | **accepted** |
| §4 the growth; P₁ computed once | Q6 c | **I now advise against half of it** (c) |
| §4 the joint law of two anchors is due | Q6 e, with a stated bar (area under the curve 0.7, held out) | **accepted** |
| §5 the priors of a; the Beta at its mode | conceded (§0.6, §0.7, check 3); Q7 | **accepted**; (d) |
| §6 two thermal scalars | §1; Q5 | **accepted**; (e) |
| §7 the errors | §0.12, Q10, Q12 | **accepted**; two rows not taken up (g) |
| §8 propositions, numbers, constants | all in §1 | **accepted** |

## What still stands, or needs care in the commitments

**(a) Q2, the posterior of an object by size.** Three things, each with a number.
(i) *The bar.* "Adopted if the by-band table holds within two binomial errors in every band with thirty objects
or more." On the delivered run nine cells of the bands between 0.2 and 0.95 have thirty objects or more (more
with the bin 0.05–0.2). A table that is exactly true fails that bar by chance about one time in three
(1 − 0.95⁹ = 0.37). It is the veto of §3 again, in a table. One statistic should be named instead, for instance
the shift of log-odds per band that makes the band's objects calibrated (four numbers with their standard errors,
now about +0.8, +0.9, −1.3 and −2 nats), and it should be read with a session left out, as the pooled table was.
(ii) *"The location and the scale are to be estimated."* The scale estimated from each band's bulk is the variant
of fault 5 (+102 ± 25.0; AT misses 61 → 91). The bands share one tail in the units of the candidate log-odds;
their bulks do not have a common scale, because the bulk of a band of large objects is made of maxima over ten
candidates and that of the smallest band of single peaks. What my two runs support is a location per band and
one shape; if a scale is wanted it has to come from the law of a maximum over the object's candidates, not from
the quantiles.
(iii) *The parts and the instrument.* The named instrument is "answers on no mine on the mine-free composites".
Two of the four parts raise answers by themselves, whatever (b) does: the fixed point (c) adds 28 answers on no
box on dev along the same ranking, and μ integrated (d) adds 4 ± 2.2 on the mine-free composites and 9 ± 3.1 on
the sum of the few-mine ones. If the four are run as one change, (b) will be refused for what (c) and (d) cost.
They should meet the instrument one at a time, in the order d, b, c. And fault 4 fixes the expectation: against
boxes, P's floor says that half of the count is the cut; a posterior that is true by size moves the cut of the
small objects towards the mines nobody boxed (my crude trial: 59 more answers on no box, 32 of them on such
mines). The rebuttal says this in 2.5 and I agree with it.

**(b) Q4, the reading across two bands: its instrument has no power.** The named instrument is the thermal
display quantised to 16 levels, "refused if worse beyond two standard errors". That row has a standard error of
43 answers (round 3 against round 2: +76 ± 43), so it refuses nothing short of 86 more answers. In my trial the cost of the reading appeared elsewhere and can be named: answers on no
box at noon went from 29 to 46 on the dev frames, 17 of the 25 added. I would name that cell, split by the layout
(of the 51 answers the variant adds anywhere, 18 are on mines without a box), with the 16-level row beside it.
The rest of Q4 (both variants, every prior re-estimated, noon:15 and the noon AP misses as its own evidence) is
what I asked for.

**(c) Q6 c, "P₁ and the anchors iterated to a common fixed point": the fixed point does not always exist, and I
no longer think it is the statement.** I ran it (`reviews/m3r_p1fix.py`: P₁ recomputed from the current anchors
at every pass, no limit on the passes). In 183 of the 189 frames with a main group it settles within four passes;
in six it cycles with period two to four (f0031: P₁ 1.00, 0.98, 0.42, 1.00; f0145, f0188, f0190, f0202, f0208),
and the same number cycle when d₀ is recomputed too. The triple is 87 / 60 / 154 (sum +8 ± 4.1). Six of the
seven changes of side of P₁ that I reported in §4 are upward, and that is the reason to stop: the objects the law
admits were admitted *because* they lie at the right distance, so a P₁ recomputed with them counts the same
evidence twice and must rise. My §4 named the inconsistency in f0031; the remedy I implied was wrong. The
coherent statement is the delivered one, said aloud: the pattern is judged on what the sensors answer, once, and
the law does not testify for itself. What remains to repair is the growth of the anchors at fixed P₁: its limit
of six passes hides cycles of the same kind, and a rule for a cycle has to be stated (the intersection of the
sets of the cycle is one that needs no constant).
On Q6 a: S, the sum of the anchors' own spacing evidences, is computed with a unit d₀ fitted to those same
anchors, so its null must be simulated with the unit re-fitted in every draw; and E's clustered sets should be
among the nulls, since I measured S on uniform sets only and do not know that it does better than ln cv on
clusters.

**(d) Q7, the priors "as laws over sessions with the estimator's noise taken out".** Two cautions.
Three sessions give three values, not a law: the width of the prior of a across sessions is then a convention and
§5 should file it as one (kind C), with the session-out test as its only evidence. And the marginal likelihood
named in Q7 takes out too much: under M6 a mine's evidence is exponential, but its coefficient of variation is
0.56–0.80, so the exponential likelihood of a frame is wider than the frame's real uncertainty and the fitted
between-frame deviation comes out as zero (0.0000 in two sessions of three in my helper's fit) where resampling
the mines leaves 0.008 and 0.026. Either the noise is taken from resampling, or M6 is given the shape the data
show. My predecessor found that a Gamma law for the mine's evidence "changes nothing" in the count; it would
change this estimate.

**(e) Q5, one thermal scalar.** Accepted, with the consequence written out. The evidence named ("the row thermal
as grey must return the dev answers up to rounding") fixes the common function to January's stretch. The stretch
then enters M3 as a statement, "a mine shows in the hot tail of the frame", and §9 owes its price for a session
whose mines are cold: along the lab's fitted curves the scalar rises 16–27 per tenth at the cold end and 276–389
in the last tenth. I could show no January error from it, and I do not ask for more than the sentence.

**(f) Q3, ε "by the rule of succession from January (no empty frame in 217)".** S shows that every frame of the
set holds a box, and the set was assembled from annotated frames; the absence of empty frames is then a property
of how the set was made, and 1/219 is not an estimate of anything in May. The rebuttal already prices ε at 0.1
and 0.5; I ask only that the delivered value be filed as a convention, like the shape. The three nested forms
with μ integrated in all are the right design, and the refusal of S's rule as written (the posteriors that one
μ ties together are not independent) is correct.

**(g) Two rows of my §7 are not taken up, and one new commitment touches the mathematics.**
*The dome.* In 15 of the 28 missed views of morning:10 the object sits on the specular highlight (radius 2.5–3.9
px for a half-size of 8) and is judged as a dot among the hundreds of the smallest bands; the rim at 7–9 px is a
second, weaker candidate of the same object. P's measurement completes it (a closed step of 4–8% per channel
finds the dome in 43 of 50 views). The rebuttal keeps the dome unfinished, which I accept; §8.1 (a) should carry
both facts, because together they say what a remedy must do: read two concentric weak structures as one body.
*The persistent objects.* The pale stone answered in seven noon frames, the holes beside the square body and the
warm hole of f0160–f0163 are single real objects, not "kinds" of five or more: Q9 does not reach them and nothing
else does. On my sheets they are some fifteen of the 35 answers on no site that the pattern did not admit; the report
should say that the model has no statement for them.
*Q10, a ring that leaves the frame.* "Normalised for the length of the arc so that its null spread is that of a
full ring" repairs the variance and not the law. A mean over fewer pixels has a heavier tail, which is the lab's
own finding of §4.6 (shapes from 1.01 to 1.10 as the rings grow), and the per-radius transform ℓ_r is estimated
from full rings. The frame supplies the right null directly: the same arc, of the same fraction and orientation,
masked out of full rings at interior positions. An evidence read under that law needs no normalisation and no
stated minimum beyond the one at which the law can be estimated. (And a centre outside the frame cannot find a
box, which is inside: the answer point has to be brought back to the frame.)

## Summary

Everything I found is conceded or answered, and nothing is held open as a disagreement. One finding of mine is
withdrawn on S's measurement and my own re-measurement (the similarity), one sentence is corrected on the
director's argument (the registration under the rule), two are sharpened by E, S and P (P₁ on clustered clutter;
the misses at the cut), and one unreported result of mine is now reported. The points (a), (b), (c), (d) and
Q10 in (g) are the places where, as I read them, round 4 can fail for a reason that is in the mathematics before
any image is involved: a bar of nine cells that a true table fails one time in three; a scale that the bulk of a
band cannot give; an instrument whose standard error is larger than the harm it is to detect; a fixed point that
does not exist in six frames and would count the pattern's evidence twice where it does; a noise correction that
inherits the misfit of M6; and a null of full rings applied to arcs.
