# Reviewer P — reply to the response to round 1

Read: `reports/RESPONSE_1.md`, the three other reviews, and the scripts and tables they cite where my own findings touch theirs. New numbers below come from `reviews/P1r_checks.py` (run on the organiser's outputs, the lab's `errors_final3.tsv` and `cands_final3.pkl`, and my session layouts in `/tmp/revP/map/`).

In short: the response takes up nearly everything I raised, and I accept it. I withdraw three things of my own that the other referees' measurements or the lab's own table refute (§1). One thing still stands against a commitment as it is written: **the law C5 proposes to use for a missing mine is not the law the missing mines follow** (§2, C5). And I add two facts the response asks for (§3).

---

## 1. What I withdraw or correct in my own review

1. **§1.6, "motion blur leaves the ring statistic nothing to hold" (f0194, f0197) — withdrawn.** E §1 and M §1 are right and I was wrong about the cause. In the lab's own table the four missed mines of f0194 carry u_V = 5.5–7.8 nats, and the five strongest visible candidates of the frame that lie in a box are the frame's strongest (7.2–14.1); in f0197 the in-box candidates hold five of the six largest u_V of the frame (6.0–8.1) while the fit ends at a_V = 0.76 and the frame's two answers are thermal blobs. The statistic held; the mixture lost them, as in the five frames with a = 1. The frames are blurred (that is in the image), but the blur is not why the mines are missed. With it goes the reason for **P5.2**: I accept that it is built only if something remains after C1.
2. **§2.5 and P5.1, "the remedy is a wider window for small mines, not a registration step" — withdrawn as written.** I measured ranks of thermal blobs, S measured the operator: the two-pass shift gives 147 / 111 / 55, the window widened to 6 px gives 145 / 113 / 78 (S §2.4), and E finds that pairing the two maxima adds about 1.3 answers per frame. S's estimator (anchored on the objects the visible image answers alone) is not the cross-correlation my helper tried, and it works where that one did not. I accept the order of the response: C4 with C3, then what is left for mines under 6 px. What I keep is only the measurement itself, as the yardstick for "what is left": among the 49 missed AP plastic mines at noon, 24% have one of the frame's twenty strongest thermal blobs within 12 px at the blob's own size, against about 5% at random places and 2% in the lab's geometry.
3. **P5.3, the sun's direction — withdrawn.** I had not measured it; S did (§4: coherent only in the morning, absent on AP mines, present on 15 of 24 morning false alarms, the common hot side mostly the registration shift). Accepted.
4. **§1.3, "22 of 41 false answers are on a physical mine" — stands, with a qualification I should have given.** By how often the site is boxed in its session: 12 of the 22 are on sites boxed in 7 to 51 frames (morning 5: 4 answers; morning 18: 3; morning 9, noon 15, afternoon 5, 17, 20: one each), and 10 are on sites boxed in only 2 to 4 frames (morning 16: 6 answers, boxed in 4 of 49 views; morning 22: 2, boxed in 3; noon 20: 2, boxed in 2). For the second group "a mine without a box" rests on two to four boxes; E's question (a marker boxed by mistake a few times?) is not excluded by the layouts for those 10, only made less likely by E's and S's own reading of the object in f0006 / f0071 / f0072 as a mine. C11 should report the two groups apart.
5. **§1.1, the count of non-circular bodies.** S reads noon 15 as "a disc with three plugs seen from above" (§2.2); I described it as two-lobed when small. It is a round body. The firm figure is **58 of 254** (square, rectangle, irregular), not "58–85" as the response's correction table now has it; the 27 misses of noon 15 belong to C3 (the cold disc), not to C9.

## 2. My findings and proposals against the response

**§1.1 Errors per physical object; non-circular bodies; noon 15; morning 12.** Accepted in the correction table (with the figure of point 5 above), in C11 (catalogue by object, evidence against size for the twenty objects), C3 (cold bodies read at their own extent, one-sided evidences) and C9. E §2 and S §2.2 found the same objects independently. Nothing stands.

**§1.2 and P1, the spacing law — accepted as C5; one part of C5 as written does not hold.**

The response takes the law in full (ratio of densities, no exponent), estimated in the frame as S asks, grown greedily. I accept the greedy form in place of a sampler. What does not hold is the sentence "under *mine*, the law of d/d₀ is the law of nearest-neighbour distances among the frame's own anchors (hard core, mode, spread)", and "the hard core replaces the link level of the object rule". The anchors are not a random sample of the pattern: they are the mines the sensors show well, and the missing ones are mostly the small ones in the gaps. So a missing mine is nearer to its nearest anchor than the anchors are to each other:

| frames with ≥ 5 answers | n | ρ = d/d₀: 5% | 25% | 50% | 75% | 95% | nearer than the smallest answer-to-answer distance of the frame |
|---|---|---|---|---|---|---|---|
| an answer, deleted, to the nearest remaining answer (target-free emulation) | 1,391 | 0.58 | 0.85 | 0.98 | 1.12 | 1.54 | 23% |
| a **missed** target to the nearest answer | 225 | 0.54 | 0.74 | 0.87 | 1.14 | 1.41 | **50%** |
| missed AT | 102 | 0.64 | 0.83 | 0.95 | 1.26 | 1.45 | 37% |
| missed AP | 123 | 0.50 | 0.67 | 0.81 | 0.93 | 1.27 | 60% |

Half of the missed mines, and 60% of the missed AP mines, lie *inside* the hard core that the frame's own anchors would give. A law read from the anchors alone puts little or no density there, and a hard core used as the object rule would merge them into the neighbouring answer. The reason is thinning: d₀ measured on a thinned pattern is larger than the pattern's spacing, and the frame cannot tell by itself how much was thinned. Two ways out, both within what the response already commits to: (i) take for "mine" the law of a *deleted* point, estimated in the frame by deleting anchors at random (first row; target-free), widened on the near side by a factor that is a dimensionless parameter of the model (the January boxes give the 1st and 5th percentiles of ρ at 0.51 and 0.67 over the full pattern, and the three sessions, laid separately, agree: 5–95% of ρ is 0.82–1.31 in the morning, 0.61–1.43 at noon, 0.66–1.40 in the afternoon); (ii) keep the body-overlap rule for "same object" and use the spacing only as evidence. S's caution against importing "3.1 AT sizes" is about a length; a ratio of the frame's own d₀ is not a length, and without one the near side of the law is not identifiable. I ask that C5 report the second and first rows of this table for the operator as it then stands; if they coincide after C1, I am wrong and the in-frame law suffices.

One more datum for C5: my one-pass figure (124 / 83 / 73) used limits read partly from the missed targets (0.55), which is exactly the knowledge the paragraph above says the anchors lack; S's gate (0.4–1.45 of the frame's spacing at level −1: 130 / 97 / 61) did not. The two diagnostics bracket what a one-pass C5 can be expected to give.

**§1.3 and P2, the annotator.** (a) and (c) are accepted as C11, including the law P(box | mine in view) fitted on two sessions and tested on the third; that is the right test and I accept waiting for it before anything enters the operator. On (d), the response says the asymmetry between the sensors "must come out of C1 and C5; P's table is the test". Split by session and by what the answer is on, my table says where that can happen and where it cannot (false answers with u_V < 4 and u_Th ≥ 6 in `errors_final3.tsv`, 18 of them):

| | on a physical mine without a box | not on a mine site | frame not registered |
|---|---|---|---|
| morning | 6 | 3 | — |
| noon | 0 | 1 | — |
| afternoon | 0 | 7 | 1 |

At noon and in the afternoon none of the thermal-made false answers is a mine: they are clutter (the "hole", hot patches), and a corrected far tail of the thermal law (C1) is the right remedy; I accept the response there. In the morning six of nine are real mines the annotators did not box. No law of "mine against background" removes those: C1 (b), by making a one-sensor mine cheaper, and C5, by promoting what stands in the pattern, will both *add* answers of this kind (11 of the 27 new answers on no box in my one-pass run were on such sites). So the response's test will read differently in the two halves of the day, and the count "on a physical mine without a box" should be expected to rise in round 2, not fall. I do not ask for the annotator law in the operator now; I ask that the adoption decisions of C1 and C5, which the response ties to the equal-cost count, be shown with that count split as C11 provides, so that a change that finds real mines is not read as a change that finds clutter, or the reverse.

**§1.4 and the scale term of P1.** Accepted as C6: measure first whether the scale can be had from the extents of C9, use it only if it is within a factor 1.25 in 80% of the frames. A fair criterion. Nothing stands.

**§1.5.** See §1, point 2.

**§1.6.** See §1, point 1.

**§2 of my review (what the frames refused).** The response lists them among the things it will not do. Agreed. Two of them are confirmed by others: S finds the display close to linear and no parallax law for the shift; S and E find the shift real but cheap. One nuance: S and M both measure the *slope* of the lab's scalar along the palette as uneven by a factor 3–8, which my rank correlations (0.95–0.99) could not see; my statement "the scalar is not where the errors are" was about ranks of blobs and I do not hold it against C3's arc-length scalar.

**P3, the closed convex outline.** Accepted as C9, with the risk stated by both of us. The six bodies it is for are named in my §1.1; with point 5 above, noon 15 is not one of them.

**P4, design against the objects; the dome.** Accepted as C11 (curves per object) and C8 (the concentricity statistic entered as an alternative with its own background law, radius from C6 or over the grid). I agree with entering it as an alternative rather than as a factor (M §4.4). The caveat of my review stands and the response repeats it correctly: 34% of a morning frame's five strongest maxima are in a box, and the measurement was made with the scale given.

## 3. Two facts the response asks for

1. **The "hole" of f0160–f0163 (C11; S §2.6; M §5.2).** In the afternoon layout the four answers fall on one ground point (they agree within 0.07 AT sizes, about 2 cm): it is a fixed object, not a passing thermal effect. That point is 4.0 AT sizes from the nearest site of the layout (4.3–5.8 from the next three), at the end of the strip, and it is inside the frame in 28 registered afternoon frames (f0160–f0163, f0172, f0173, f0179, f0182–f0190, f0193, f0194, f0196–f0198, f0203, f0206–f0209, f0211, f0212). **It has no box in any of them.** The layouts of the other sessions cannot be asked (they differ, my §2.1). Two consequences. For S's question (a dark body in the sun, perhaps a mine): the annotators never boxed it in 28 views, four of them from 5 m, where every afternoon mine in view carries a box (20 of 20 AP sites, `/tmp/revP/map/visibility.txt`); so by the count it is not a target, whatever it is. For C5: 4.0 AT sizes is about 1.3 d₀ (the afternoon's median spacing is 3.05 AT sizes), inside the band where the pattern expects a mine, so the spacing evidence will *favour* this object; only the one-sensor asymmetry (u_V = 0) can remove it. It is the test case for C1 and C5 together.
2. **The spacing law by session**, boxes only, ρ at 5 / 25 / 50 / 75 / 95%: morning 0.82 / 0.92 / 1 / 1.08 / 1.31; noon 0.61 / 0.81 / 1 / 1.11 / 1.43; afternoon 0.66 / 0.88 / 1 / 1.11 / 1.40. The morning is tighter because its AP mines are almost never boxed (13%), which is the thinning effect of §2 seen from the other side.

## 4. Where this leaves my review

| item of my review | status after the response |
|---|---|
| 1.1 errors are a dozen objects; non-circular bodies | accepted (C11, C9, C3); figure corrected to 58 of 254 |
| 1.2, P1 spacing law in full | accepted (C5); the law for a missing mine and the hard core as object rule contested with the table of §2 |
| 1.3, P2 annotator | accounting and measurement accepted (C11); operator-side law deferred, accepted; the morning half of the one-sensor asymmetry cannot come out of C1 and C5 |
| 1.4 scale | accepted (C6) |
| 1.5, P5.1 thermal window | withdrawn as a change; kept as a yardstick after C3 and C4 |
| 1.6, P5.2 blur and brightness extremum | cause withdrawn; deferral accepted |
| P3 closed outline | accepted (C9) |
| P4 per-object design, dome | accepted (C11, C8) |
| P5.3 sun | withdrawn |
| §2 refuted hypotheses | agreed |
