# A transparent operator for surface-laid mines in paired visible / thermal drone frames

Round 2 report. Operator: `operators/final/` (`operator.py`, `model.py`; self-contained, numpy and scipy only).
Rebuttal with the twelve commitments this round had to build: `reports/RESPONSE_1.md`. Round-1 report:
`reports/FINAL_REPORT_round1.md`; round-1 operator: `operators/round1/`. History: `reports/HISTORY.md`. Every number
comes from a script named beside it or in §10; all are measured on the 217 January frames we were given (1,763
boxes: 399 AP, 1,364 AT). No May frame was seen.

## 0. Summary

**The model.** In every frame the ground is a texture whose statistics are estimated from the frame itself. A
mine is a compact object bounded by a closed regular rim: in the visible image the rim is an edge or thin line,
strong for that frame, whose normal points along the radius; in the thermal image the body differs from its
surround, with either sign, or not at all. Each fact is measured as a tail probability under the law of the
frame's own candidates. The candidates are a mixture of background and mines; a mine may be silent in a sensor;
the number of mines in view is small. Mines were laid in a regular pattern, so the distance from a mine to the
nearest other mine, in units of the frame's own spacing, has a narrow law. The operator answers the objects whose
posterior probability of being a mine is at least ½.

**The operator.** (1) Whitened colours; a thermal scalar. (2) An orientation field weighted by the surprise of
its energy; its radial alignment on rings of 13 radii (statistic V); the same on the thermal scalar plus a
disc-against-annulus contrast (Th). (3) Candidates: local maxima of each statistic in four bands of radii.
(4) For each list of peaks, a law that states what the list can certify. (5) Each candidate's evidence calibrated
on the candidates of its band. (6) A zero-inflated two-population mixture with priors, fitted per frame.
(7) Overlapping candidates merged into objects. (8) The spacing evidence; threshold at posterior ½. Steps 4–8
are new in this round.

**Result on the dev frames.** **91 of 399 AP mines missed, 62 of 1,364 AT mines missed, 138 answers on no box**
(round 1: 149 / 128 / 45). Of the 138, the layout of the field that referee P reconstructed places 62 on a
physical mine that has no box in that frame and 65 on no mine. No frame is left unanswered (five in round 1).
Along the threshold the equal-cost count is lowest at 282 (log-odds +0.5) and is 291 at the model's threshold
(§6.2); at the number of answers on no box of round 1 the gain is small (141 / 109 missed against 149 / 128). The
posterior is calibrated against physical mines (0.50 → 56% mines, 0.69 → 77%, 0.88 → 89%; §6.3), not against
boxes. With every dev-estimated parameter estimated on two sessions and applied to the third: 103 / 70 / 127
(§6.5). Time 5 s per frame, memory 0.34 GB.

**What the round found.** Every commitment was built and measured (§7). Two changed the operator: the rebuilt
mixture (C1) and the spacing law (C5); two are instruments (the tests, C2; the layouts, C11). Seven were built,
measured and not adopted, each with its numbers: a thermal statistic in ten variants (C3), registration (C4), a size law from the frame's scale (C6), the
ring likelihood ratio (C7, refuted), the two-phase frame and the dome (C8), a free closed outline (C9), other
colour coordinates (C10). A recurring result: changes that improve the sensors alone (by 13 to 34 errors) stop
paying once the spacing law is in, because the pattern already finds the same mines. Writing the proofs exposed
three errors of our own in the new mixture (§7, C1 f); correcting the last one made the posterior true for mines
and *raised* the count against boxes by 16.

**What is not solved** (§8, §11). Mines smaller than about 4 px of half-size, whose evidence equals that of the
strongest clutter; the metal AT mine of the frosty frames (27 of 50 views missed, 40 in round 1); the cold metal
body at noon, which our thermal statistic still cannot read (cause shown, three remedies built, none good enough);
mines cut by the border and non-circular bodies; a thermal rendering other than January's (AT misses triple under
a rank rendering); six never-boxed objects that sit where the pattern expects a mine; and an object unlike January
clutter, which gets the highest confidence the operator gives.
