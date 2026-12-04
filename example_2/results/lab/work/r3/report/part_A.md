## 1. What the referees found in round 2, and what changed

The round-2 report was wrong in the places below; `reports/RESPONSE_2.md` concedes each with its source and commits
to R1–R12. All twelve were built and measured (§7).

1. **Decisions were taken on differences of dev counts whose noise we had never measured** (M): its standard
   deviation is near 11, and most "not adopted" of round 2 meant "indistinguishable". The rule is replaced (§7).
2. **The posterior was calibrated by two errors that cancelled** (M): the margin of the evidence, and the maximum
   over the candidates of an object (§4.9, §6.3).
3. **The regularity "test" of the spacing law was not a test** (E, M). We built a test at the 5% level, found
   what it costs, and replaced it by a posterior probability (§4.10).
4. **"V is a chosen robust score" gave up too much** (M): its orientation part is the first harmonic of a
   likelihood ratio for a contaminated rim, and the cap is a crude form of the derived weight (§4.2, R4).
5. **§8.1 rested on a withdrawn figure** ("0.73 when wholly in shadow" is a size effect).
6. **The cause of the recolouring cost was in our own test**: clipping. In floating point no answer changes;
   the exposure is to outliers in the frame's weakest colour direction (R5).
7. **"The layouts are never in the operator" was false**: the prior on the number of mines comes from them.
8. **The layout was defective** (S): eight sites had no object under them; four morning AP mines were never
   boxed. Repaired (§2).
9. The most confident false answer is **a person**, not "equipment".
10. **The fusion works only for large mines** (M): in the two smallest bands the other sensor's reading is zero
    for most candidates inside boxes; the registration had not been measured on the delivered statistic (R7 a).
11. **The dome had no real trial** (P): we had a usable scale in the morning frames and did not use it (R9).
12. **The unit of the fit was drawn through one prior only, in the wrong form** (M) (R3).

Corrections of fact, all accepted; `reports/RESPONSE_2.md` §1 lists each with its source. Among them: the code
takes the larger of the predictive and the empirical evidence above the tail level; the degenerate point a = 1 is
removed by the prior, not by the structure; "median 0.00" of the spacing law was an identity and Proposition 9
must be conditional on the sensors' answer; seventeen numbers were of kind E, not eleven; "q_V mean 0.997" was a
mode; F128, F032 and F099 are answers to missed mines a few pixels outside their boxes; the tail constants were
reached by the count and are not neutral; the twenty mines with most misses carried 114 of 153, not 125; three
boxes hold no mine.

**What changed in the operator** (each in §4, each measured in §7): the priors of a and q are estimated on the
mines in view, not on the boxes, and weigh as c candidates per mine; the prior on the number of mines has its
mode at zero; the tail of a list has a shape per band; the thermal image is registered to the visible one in
every frame; an object has its own posterior, from the law of the frame's objects; the spacing law is applied
with the probability that there is a pattern, and has an honest far tail and an edge. **What did not change**:
the two statistics V and Th. Seven statements about them were built (R4, R5, R7 b, R7 c, R9, R10, R11); none is
adopted, each for a stated reason.

## 2. The images and the targets

**Sessions and heights.** f0001–f0075 morning, f0076–f0158 noon, f0159–f0217 afternoon. The AT box size runs from
7 to 59 px; height is not given. Twenty-one frames were taken from above about 25 m (AT box below 13 px),
f0190–f0197 from above about 40 m (S).

**The layout, repaired** (`work/r3/layout/`; R1 d). The frames of a session show the same mines again and again;
registering them from the boxes gives the physical sites. Eight sites of the round-2 layout were displaced
copies of border boxes or slips; they are removed by a stated rule, their boxes re-assigned, and two morning
places that were never boxed are entered as probable mines. Sites: 17 / 20 / 21 (the field holds 12 AT and 9 AP
per session: two morning mines and one noon mine are unaccounted for). A registered frame (185 of 217) has
**11.5 sites in view** (sd 4.65) and 8.1 boxes. Of 2,036 views of a site at least half an AT size inside the
frame, **470 have no box**: P(box | AT in view) = 0.98; for AP mines 0.13 in the morning, 0.62 at noon, 0.44 in
the afternoon, rising with size (`work/r3/tables/visibility_repaired.md`; S's table reproduced). **The target of
`PROBLEM.md` is therefore a mine conspicuous enough to be boxed**; the operator estimates the probability of a
mine, which is not the quantity counted, and every count of "answers on no box" below is split with the layout.
Three boxes hold no mine (f0014, f0044, f0048). The layout is an instrument of analysis, with one exception
(§5): the mean number of mines in view is in the operator.

**The visible image.** Straw and dormant grass; the morning is frosty with long blue shadows. At 15–20 m an AT
mine is a disc of 11–15 px with a rim of one or two pixels, an AP mine a dot.

**The thermal image.** A display: per-frame gain and a palette, three renderings in January; native resolution
half the frame's; offset from the visible image by a median 4.0 px (2.2 / 4.5 / 5.1 by session;
`work/r3/tables/th3_shift_accuracy.txt`). Each mine keeps one sign of contrast through a session, and the sign
follows the body's lightness (rank correlation −0.68 over 18 mines, S): plastic AT bodies are warm in the frosty
morning (96%), light metal bodies read cold at noon. No sign and no magnitude holds across sessions.

**The targets.** 1,763 boxes: 1,180 AT plastic, 184 AT metal, 276 AP plastic, 123 AP metal; 93 touch the border.

## 3. The model

*Background.*
- B1. The ground of a frame is a texture whose statistics can be estimated from the frame.
- B2. The texture is isotropic at the scale of a ring.
- B3. On background, what the two sensors show at a place is independent beyond their marginal laws.
- B4. Background objects fall anywhere in the frame.

*Mines.*
- M1 (rim). A mine is bounded by a closed regular rim; across it the visible image changes, as an edge or a thin
  line, along the radius. On a mine's ring a share of the pixels is rim and the rest is contaminated (M's model R).
- M2 (strong for the frame). The rim is among the stronger structures of the frame; how strong is estimated.
- M3 (thermal). The body differs from its surround in apparent temperature, with either sign, by an amount that
  can be nil: a mine may be silent in a sensor.
- M4 (size). Radii between 2 and 29 px.
- M5 (pattern). Mines do not overlap. With a probability that the frame's answers determine, they were laid in a
  regular pattern: then, given the sensors' answer, the distance to the nearest other mine, in units of the
  frame's own spacing, has a narrow law with a tail for the mine whose neighbour is unseen.
- M6 (evidence). Under the background law the tail probability p of a mine's statistic is small:
  p ~ Beta(a, 1), a < 1, when the mine shows.
- M7 (registration). The two images differ by one offset vector per frame.
- M8 (unit). A mine gives several candidates; they are one object, and the object is the unit of the answer.

*What we believed and the data refuted in round 3*: "the number of candidates of an object is evidence" (R2);
"warm and cold are two exclusive readings that share a rim" (R7 b); "a size law sharpens the answer once the
frame's scale is known" (R9); "a bright dot is a small mine" (R10); "a significance test is the gate of the
pattern" (R6 a); "an object is where its best visible candidate is" (R8).
