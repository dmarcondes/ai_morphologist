# Reviewer P, reply to `RESPONSE_1.md`

I accept the director's answer on every finding and proposal of my review, including the two refusals (the population threshold of B3; "lone answers need more" and "dilute never alone" as rules).
Four things remain, each with evidence below:

1. **A grown body can be benign.** In w38, a woman without targets, one body doubled between the exams, in both views. "Grown" alone (my B1, the director's K10) would still answer her. This is a concession: S saw it, and it was in my own table unread.
2. **w31 MLO is old calcium.** M and the response treat it as possibly new. The same body is in the prior, 24 mm away in the lab's nipple frame and at the same distance from the nipple to 0.3 mm.
3. **Position will not identify a body to 1 mm, even with landmarks.** Bodies matched by hand in w18 and w38 sit 1 to 5.5 mm apart in the nipple frame, and about 2 mm apart after the best common shift. K9's "registered places" has to mean "matched bodies".
4. **Two-view agreement only separates calcium from texture when like is paired with like.** Measured on images without region targets, this supports K12 and does not support my own "lone answers need far more".

New scripts: `reviews/P1r_reply.py` (→ `/tmp/rp/reply1.txt`), `reviews/P1r_frame.py` (→ `/tmp/rp/reply1_frame.txt`), `reviews/P1r_figs.sh` (four figures in `/tmp/rp/fig/`).
They need the dumps of `reviews/P1_groups_dump.py` and the strokes of `reviews/P1_paint.py`.
I did not touch the sealed test or any outside copy of the data.

---

## Findings

### A0. The nineteen errors, one by one

Accepted, with four of my readings corrected by the other reviewers:

- **w09 CC false region.** I called it the convergence of ducts behind the nipple. S reads fibres converging about 12 mm under the skin. I take S's reading; what I claimed about it (a named place, not calcium) is unchanged.
- **w34 CC.** I guessed that the arc at (2069,1566) was the target's other projection. S reads that arc as a rim calcification and the region at (1768,1646) as the probable real counterpart of the MLO target. I take S's reading over my guess. The director will read the four images (K13), which is the right answer.
- **w12 CC.** I wrote "the same objects in the same arrangement" on the prior. M reads the vessel as brighter now, with only weak points before. I did not measure the brightness, so I withdraw "the same" for w12: the vessel is old, its calcification may have progressed, and time alone cannot dismiss it. It belongs to form (K17), like w28.
- **w10 MLO.** E shows that the region's members include an answer at the fold apex and one on the skin edge, where the zone exclusion failed. My "axillary fold" was the place; E's is the mechanism.

### A1. A woman's calcium is a list of bodies, the same in her four images

**Accepted as adopted (K1, K2, K4).** Two corrections to my own evidence, both in w38 (`/tmp/rp/mass.txt`, checked now by figure):

- **The list is not constant: one body doubled** (`w38_grown.png`).

  | body | recent | prior | ratio |
  |---|---|---|---|
  | CC (1676,2669) ↔ (1810,2516), area | 2.30 mm² | 1.19 mm² | 1.9 |
  | MLO (2143,2343) ↔ (2193,2343), area | 2.47 mm² | 1.23 mm² | 2.0 |
  | CC, integrated excess | 6709 | 3109 | 2.2 |
  | MLO, integrated excess | 6754 | 2986 | 2.3 |

  It was an irregular body of 1.2 mm and is now a smooth round disc of 1.7 mm with a sharp edge.
  The two views agree on it to 1 % now and 4 % before, so this is the invariance at work, and the growth is real.
- **My half-height body is wrong on a ring** (`w38_loss.png`). The rim calcification under the false region of w38 CC measures 1.63 mm² now and 3.37 mm² before (MLO: 2.52 and 3.55), with its integrated excess halved in both views. The ring has the same outline in all four images; its centre crosses half height in one exam and not in the other. The director's choice to define bodies by their border with holes filled (K1) is what this case requires, and it is a ready test of K1: the filled outline should give equal areas where half height gives a factor of two.

So the sentence of the response, "four lists that are one list to about 10 %", holds for w18 (seven matched bodies, all within 12 % in area) and for four of six in w38 (within 16 %); the other two are one real change and one artefact of my measurement.

### A2. The prior holds the same objects; the score measures calcium, not suspicion

**Accepted (K8, K9).** With w12 withdrawn (A0), my count of false regions that the prior alone dismisses is four: w38 CC, w18 MLO, w21 MLO and w31 MLO. M counts three or four and excludes w31 MLO as "not seen on the prior"; the response's K9 inherits that doubt. On w31 my finding stands (`w31_old.png`, `reviews/P1r_reply.py` part 3):

- The prior MLO shows, at (918,2822), the same two-lobed body with a tail and a satellite about 2 mm to the same side as the recent body at (668,2477).
- In the lab's own nipple frame the body is at (−106.8, 48.8) mm now and (−94.3, 69.4) mm before: **117.4 and 117.1 mm from the nipple**, displaced by 24.1 mm, which is a rotation of 12° about the nipple. The time step looks within 15 mm, so it cannot see it, and neither could a reader looking at the same place.
- The area does not confirm it well (0.95 against 1.26 mm² by half height; the prior body lies on dense tissue). The identity rests on form and on the nipple distance.

This is one case, but it is a case with content for K7 and K8: the frame failed by angle and kept the radius. Where a woman has no landmarks, a band of nipple distance plus identity by form and size, which is the instrument the lab already uses between views, is a candidate for the fall-back instead of a disc in the frame.

### A3. Every error is a broken pair

**The fact is accepted by the director; the rules I drew from it are not, and I accept that** (see B2). One count improves: if S is right about w34 CC (1768,1646), only two false regions are paired, both in w34 CC, and M shows that one-to-one pairing (K11) removes one of them, the arc at (2069,1566).

### A4. Texture groups are not crossings and lie in particular places

**Accepted** (orientation remedy withdrawn; K14, K15, K16). The director's answer to the disagreement between M, S and me (build T^× once, as a measurement, expecting little) is the right one. S's names for the places (Cooper's ligaments in w02 MLO, the septal net in w17 MLO, the areola in w14 MLO) are better than mine and should be the zones of K14.

### A5. Forms of the benign objects and of the targets

**Accepted** (K5, K17, and S's readings wherever they differ from mine). The w38 body of A1 adds one form to the benign list with a measured history: irregular, then smooth and round.

### A6. w34, paint fringes; A7. The six negative measurements

**Accepted.**

---

## Proposals

### B1. One inventory of bodies; answer what is new or grown

**Adopted by the director (K1, K8, K9, K10). Three things for the plan, from the evidence above and below.**

- **"Grown" is not enough, and the reversed comparison will not say so.** The w38 body grew by a factor of 2; the missed target of w09 CC grew by 1.7 (1.33 → 2.24 mm²). The size of the growth does not separate them. The reversed comparison measures the error of the comparison, and this growth is not an error. What differs is the form after growing (`grown_two.png`): w09 is an irregular clump of several pieces with new satellites; w38 is one round disc with a sharp edge. So K10's class has to be "new or grown, and not of the benign forms of K5", and w38 CC (1676,2669) / MLO (2143,2343) belongs in the list of cases that must not be answered. I have one case on each side and no form statistic measured on them: this is a test case for K10's false-alarm measurement, which already covers women without targets, and not a rule.
- **Benign growth is not rare in the little I measured.** Of the 13 bodies I matched between exams in w18 and w38, one doubled. Two women are no estimate, but K10 should expect the rate to be measurable.
- **Position identifies a body to millimetres, not to 1 mm** (`reviews/P1r_frame.py`; 25 bodies of w18 and w38, pairs read from my table by area rank and a common shift):

  | measure | w18 CC | w18 MLO | w38 CC | w38 MLO |
  |---|---|---|---|---|
  | residual in the nipple frame, mm (range) | 0.7–3.3 | 1.0–4.7 | 1.4–5.5 | 1.1–5.3 |
  | difference of nipple distance, mm (range) | 0.2–1.8 | 0.3–2.6 | 0.2–5.3 | 0.1–5.2 |
  | residual after the best common shift, rms mm | 1.7 | 1.8 | 2.4 | 2.0 |
  | after an affine fit, rms mm (6–7 points, 6 parameters) | 1.4 | 0.7 | 0.7 | 0.7 |

  Over the 25 bodies the frame residual has median 2.8 mm and the nipple-distance difference 1.2 mm.
  Three readings:
  - The frame is three times better than its 15 mm tolerance in these two women and 24 mm wrong in w31. A single tolerance is too free and too tight at once, which is what M found from the other side.
  - A common shift (K8) leaves about 2 mm. The 1 mm of the constellation rule is below that, so no rule of the form "same place within ρ" can be exact, with or without landmarks. Identity has to come from the invariants and the form; position only narrows the candidates.
  - The affine figures have almost no degrees of freedom left and are not evidence that an affine map suffices.

  For fine clusters, whose members have no identity, this means the comparison in K9 can be made on the cluster as a whole in a disc placed to about 2–3 mm (number of objects, summed excess), and not member by member.
- **Reach of the landmarks** (`reviews/P1r_reply.py` part 2). Counting painted strokes of 1 mm or more, at least two in both exams of a view: 11 women have them in both views and 17 of 38 in at least one. Of the cases K9 must keep, w17, w09 MLO and w11 CC have them; w14, w15 and w11 MLO do not. The paint undercounts benign calcium, so this is a lower bound; K8's own count on bodies is the number that matters. It still says the fall-back will carry about half of the women.

### B2. Answer pairs of views; lone answers need more; dilute groups never alone

**The adopted part (K11, K12, K13) I accept. The refusal I accept too, and my own measurement now supports it.**

I asked whether the two refused rules could be derived from material without region targets instead of read off the errors (`reviews/P1r_reply.py` part 1).
The material is the single-view groups on the 76 priors and on the recent images of the 19 women without targets: 51 groups.
A group is "on calcium" if a painted stroke of 0.3 mm or more lies within its radius plus 1 mm.
A partner is a group of the other view of the same exam within the lab's 20 mm band of nipple distance.

| groups | n | women | any partner in the band | a partner that is on calcium |
|---|---|---|---|---|
| on painted calcium | 35 | 16 | 19 | 19 |
| nothing painted under them | 16 | 11 | 4 | 0 |
| of which priors: on calcium / not | 30 / 10 | | 19 / 2 | 19 / 0 |
| of which recent, no targets: on calcium / not | 5 / 6 | | 0 / 2 | 0 / 0 |
| dilute (r ≥ 5.6 mm): on calcium / not | 6 / 4 | | 5 / 1 | 5 / 0 |

- **The band alone is weak evidence.** A quarter of the texture groups find a partner in it by chance (4 of 16) against half of the calcium groups (19 of 35). This agrees with M's measurement that the pair stage is worth one false region.
- **Like with like is strong.** No texture group has a partner that is on calcium (0 of 16). This is the measured content of K12, with the paint standing in for what K1 and K3 must establish from the image.
- **Being alone says little today.** Nearly half of the calcium groups have no partner at all (16 of 35), because the other view's group detector misses them. The absence of a partner therefore shifts the odds by about a factor of two, no more. "Lone answers need far more evidence" does not follow from this material, and I withdraw it as a rule. It would begin to follow only when the transfer of K13 finds the counterpart of real calcium nearly always; the fraction 19 of 35 is a number K13 can be measured against without looking at a target.
- **The split by exam is against me.** All 19 partnered calcium groups are on priors; on the recent images of women without targets, 0 of 5 are partnered. The counts are small, and I report them because they do not fit.
- **Dilute groups:** ten groups, nothing to conclude.

The fact of A3 stands as a description of the 38 women. The director's route to it (the allowance split as an operating point, K19; tightness, K16) is the honest one.

### B3. Priors as the reference, in the woman and in the population

**Accepted both ways.** In the woman, "where registration allows" is right, and the numbers under B1 say how far that is. In the population, my own figures decide against a threshold, as the director says; reporting the distribution of prior scores in place of "one expected false region per woman" is what I wanted from it.

### B4. Edge width in place of δ; lucent centre; tracks and rods

**Accepted as adopted** (K3, K5, K17). The w38 ring of A1 is a case for K5: the present operator draws a group on it in the recent CC and in the prior MLO.

### B5. Tightness, zones, second view for dilute groups

**Accepted** as answered (K14, K15, K16; the second view as under B2).

---

## One remark on the order of work

The response puts the sweep of the front-end constants of the delivered operator first (K20), together with K14, K7 and K11, because they "change no model and remove known defects". That is true of the other three; a sweep removes no defect, and K1 to K3 replace the front end whose constants it measures; E's table already shows which of them move women (B, T₀, R). I would do K14, K7 and K11 first as planned, then K1–K2 and the measurement of K9, and sweep the constants that survive K1. Of the 24 commitments, the ones the evidence of all four reviews points to for the errors that remain are K1–K2 (objects), K5 with K10 (form deciding what growth means), K8–K9 (matched bodies), K12–K13 (like with like, transfer) and K14 (places).

## What I did not check

- The pairs of bodies in `P1r_frame.py` are my reading of my own table in two women with many coarse bodies; women with few bodies will be harder to match and I measured none.
- "On calcium" in the pair table is defined by the paint, which leaves much benign calcium unpainted, more so near the skin; some of the 16 "texture" groups may be unpainted calcium.
- I measured no form statistic on the grown bodies of w09 and w38; the difference is what the figure shows.
- w31's identity between exams rests on one figure and one distance.
