# Review S, round 1: reply to the rebuttal

Read: `reports/RESPONSE_1.md` and the reviews of M, E and P. The rebuttal accepts my findings and turns each
proposal into a commitment (C1 b, C3, C4, C5, C6, C8, C11). I accept those answers. Below, finding by finding,
what I accept, and **three statements of my own review that I correct**, because the rebuttal now rests on them:
the shadow cause (§3 here), the display being affine (§2), and the scalar as a cause (§2). One new check was run
for this reply (`reviews/S1_F_rimphase_size.py`).

## 1. Layout (my 2.1, change 1) → §0.9, C5: accepted

C5 is the model I asked for: the spacing law read from the frame's own anchors, nil with few anchors or irregular
spacing, no "3.1 AT sizes" imported. Two things from the other reviews strengthen the "nothing imported" part:

- P found that the mines were laid again for each session (session layouts match no better than random point
  sets). The May layout is therefore new; only a law read in the frame can hold.
- The spacing in AT sizes already differs between the January sessions: median nearest-neighbour distance 3.23 s
  in the morning, 2.89 s at noon, 3.75 s in the afternoon (`reviews/S1_results_C.md`, C3 a).

One consequence the lab should have in view when it applies its adoption rule. P's layouts show that a mine in
view carries a box in 13% of the morning AP cases. A spacing law that works will answer mines in their slots,
boxed or not, and in the morning most small ones are not. P's one-pass band already shows it (morning: 32 more AT
mines found and 13 more answers on no box; over the three sessions, 11 of the 27 new answers on no box in
registered frames are on a physical mine). The equal-cost dev count can then
reject a law that is right about the field. C11's split of the third count is what makes C5 judgeable; I ask that
the adoption of C5 be stated with that split, per session, as the rebuttal's general rule already promises.

## 2. Thermal statistic (my 2.2, change 2) → §0.10, §1, C3: accepted, with two corrections of mine

*What stands, now measured twice.* Extent and sign. P, independently: the metal AP mine of noon ("noon 15", never
found) is among the 20 strongest thermal blobs of its frame in three of four examples at its own size and place,
and at rank 300–1000 in the operator's geometry. C3 builds both parts and M's level-set competitor; the adoption
rule (smaller spread over the renderings at no worse a count) is the right one.

*Correction 1: the scalar is not a cause I can maintain.* I gave the compression of the cold end as one of four
reasons for the blindness to cold metal. M re-measured the lab's table on arc length: "colder" for noon metal AP
moves from 15% to 23% only. P found blob contrasts on the lab's scalar no weaker than on a fitted one. And M's
arc-length rendering costs the delivered operator 16 AT mines, nearly all in the morning (152 / 144 / 45),
because the hot mines profit from the stretched end. So: the slope does vary by a factor 3–8 (M's measurement and
mine agree), but it is
not where the cold metal is lost, and "arc length" is a statement of the model, not a gain. I withdraw that reason
and that part of change 2 as a remedy. A practical point for C3: the one-sided evidences already stop hot and cold
departures from being ranked against each other, which is the harm the compression could do. The scalar and the
one-sided reading should therefore be measured separately, or the effect of one will be credited to the other.

*Correction 2: I did not show that the display is affine.* The rebuttal (§2.1, and C3: "assumed affine within a
frame on S's measurement") uses my sentence "the affine model holds inside a frame" against M. My measurement was
the histogram of the palette position: flatness 0.7–0.85, no saturation, a long hot tail. That excludes a fully
equalised (rank-like) display. It does not establish an affine one: a partly equalised display of a more skewed
scene gives the same histogram, the camera's documented default is of that partly equalised kind
(`reviews/S1_literature.md` §3), and in the morning frames the hot end reaches the top of the palette while the
cold end stops at 0.30 of it (`S1_results_A.md`, A1), which a plain min–max stretch would not do (unless the
morning is a third rendering, as M says, in which case the histogram says nothing either way). My sentence was too
strong and I withdraw it. M's premise stands as a possibility; the lab's commitments already answer it (the
rendering tests of C2, the level-set competitor of C3). What should change is the wording: affine within a frame
is an assumption guarded by C2, not a fact measured by S.

*The metal AT mine in the morning.* I reported the thermal ring as an observation, not a remedy; P's count agrees
(the dome has a usable thermal blob in 18% of its views). Nothing is asked.

## 3. Which sensor can see which mine (my 2.3, changes 3 and 6) → §0.7, C1 b, C8: accepted, with one correction of mine

*C1 b* (zero inflation, q_Th by radius band, q_V per frame) is what I proposed. Two remarks.

- P's table (an answer made by the thermal image alone is right 76% of the time, 23% outside the morning)
  qualifies my change 3 and I accept the qualification: silence of the *visible* image is the case to make cheap
  only where the pattern expects a mine. The rebuttal's plan (it must come out of C1 and C5, P's table is the test)
  is right.
- M and E showed that the fit collapses in frames with one to three mines. A q per band and per sensor will not be
  identifiable there either. The optics give a constraint that costs no January number: q_Th cannot decrease with
  the radius band (more pixels on target, never less signal). I offer it as a shape constraint for C1 d.

*Correction 3: the shadow cause. The lab's original account stands; my "half right" does not.* I wrote that a rim
wholly in shadow is found (0.73) and a rim crossed by the shadow's edge is not (0.20), and the rebuttal entered
this in its table of corrections (§1, row "§6.2 a"). P showed that the metal dome is found large and missed small.
I therefore stratified my table by size (`reviews/S1_F_rimphase_size.py`; recall, n in brackets):

| metal AT, morning | all | shadow share of the rim < 0.2 | 0.2–0.5 | 0.5–0.8 | > 0.8 |
|---|---|---|---|---|---|
| half-size < 9 px | 0.27 (37) | 0.50 (12) | 0.21 (19) | 0.00 (5) | 0.00 (1) |
| 9–13 px | 0.50 (40) | 0.73 (11) | 0.50 (14) | 0.33 (12) | 0.33 (3) |
| ≥ 13 px | 0.86 (22) | 1.00 (5) | 1.00 (7) | 0.00 (3) | 1.00 (7) |

- Size is the larger factor (0.27 / 0.50 / 0.86), as P says.
- At equal size, recall falls as more of the rim lies in shadow. That is the lab's cause as §6.2 (a) stated it.
- The "found at 0.73 when wholly in shadow" was a size effect: 7 of those 11 views are the large ones. At 9–13 px
  the covered rim (0.33, n = 3) does no better than the crossed one (0.33, n = 12).
- Plastic AT mines are not indifferent either when small: under 9 px their recall falls from 0.93 to 0.77 to 0.73
  with the shadow share (n = 68, 64, 15).

So the row "§6.2 a: half right" should not go into the next report; E's test (review E §6) and P's reading reach
the same conclusion as this table. For C8: removing the illumination direction is still the physical form of the
lab's logarithm test and covers both cases, but my argument that ranking within the phase "addresses a cause the
data do not show" is withdrawn, and with it my change 6 as a replacement. Both remedies are candidates; the cells
are small and the object is one or two mines.

*May* (§0.7): accepted as a forecast; C10 will show what the full whitening does with it.

## 4. Registration (my 2.4, change 4) → C4, §2.5: accepted; my measurement stands against P §2.5

P concludes that there is no common shift at noon, that an estimator recovers it only in the afternoon, and that
the remedy is a wider window. What I measured on the lab's code (`reviews/S1_results_D.md`): the two-pass estimate
is within 2 px of the shift read from the boxes in 67% of noon frames (75% morning, 85% afternoon) and obtains the
whole gain of that shift (147 / 111 / 55 against 147 / 112 / 56); the wider window recovers as many AT mines and
adds 33 answers on no box, and E finds about 1.3 per frame. P's figure for small noon mines (a top-20 thermal
blob for 24% when searched within 12 px, against 2%) has no null, and a 12 px search in a mosaic of hot tufts
finds a blob by chance. The rebuttal's order (register, read at the thermal object's extent, then measure what is
left under 6 px) is right. One limit of mine to repeat: the gain is about 9 errors, so C4 is mainly a precondition
of C3. If the statistic adopted in C3 tolerates a displacement by itself, C4 may be redundant; measure C3 with
and without it.

## 5. Scale (my 2.5, change 5) → C6: accepted; I concede P's measurement

I wrote "s from the confident objects' radii". P measured that those radii are within a factor 1.25 of the body's
size in 11% of frames (the winning ring is often a shadow line or an outer ring). My count of four over-size
answers used the scale of the boxes, which an operator does not have. So the change cannot be built on the present
objects, and C6's order (measure whether the scale can be had from the outlines of C9, adopt only at 80% within
1.25) is the correct form. The spacing is not a substitute: its ratio to the AT size differs by session (§1 here).
What stands is the physical fact only: one height per frame.

## 6. False alarms (my 2.6, change 7) → §2.2, C11: accepted

P's session layouts are the instrument I asked the lab to use, already built: 22 of the 41 false answers in
registered frames lie on a physical mine boxed in other frames. That supports my reading of the discs of f0006,
f0071, f0072 and f0216 against E's count of about four, and it answers E's marker question for those objects. The
hole of f0160–f0163 stays open until C11 checks its place in the layout; I could not settle it and P's files are
no longer on disk.

## 7. What I tried and did not find (my §4), and the forecast for May (my §5)

- The rebuttal declines the sun's direction (P5.3) on my measurement. It stands: in the afternoon the directions
  of the dark side are as coherent as random ones (resultant 0.31 against 0.32), whatever single frames such as
  f0205 show.
- "A histogram-equalised display: no" stands; "the affine model stands" is withdrawn (§2 here).
- For May, one addition from P's finding: the layout itself will be new. Nothing else changes, and nothing about
  foliage can be built without May frames; I do not ask for it.

## 8. Summary of what changes in my review

| statement of my review | status |
|---|---|
| 2.1 layout; change 1 | stands; accepted by the lab (C5) |
| 2.2 cold metal: extent and sign; change 2, one-sided evidence at the thermal extent | stands; accepted (C3); confirmed by P |
| 2.2 the scalar as a cause; change 2, arc length as a remedy | **withdrawn** (M, P) |
| §0 and §4: "the affine model holds / stands" | **withdrawn**; only "not equalised" was shown |
| 2.3 one-sensor mines; change 3 | stands; accepted (C1 b); qualified by P's asymmetry |
| 2.3 "rim covered is found, rim crossed is not"; change 6 as a replacement for ranking within the phase | **withdrawn**; the lab's §6.2 (a) stands at equal size |
| 2.4 registration; change 4 | stands; accepted (C4) |
| 2.5 scale from the objects' radii; change 5 | conceded to P; C6 as posed |
| 2.6 unboxed mines; change 7 | stands; accepted (C11); confirmed by P |
