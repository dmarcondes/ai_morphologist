# Review S (domain specialist), round 2

Scope: the lab's model of the images and of what is sought, read as someone from humanitarian demining and the
remote sensing of mines reads it. Proofs, numbers and rules are left to the other referees. I started from the
organiser's run (`organiser_runs/round_2/`: **91 AP missed, 62 AT missed, 138 answers on no box**) and did not
re-run the operator; where an object's radius or evidence was needed I used the lab's own run file
(`work/r2/runs/final_r2/full.pkl`, which re-counts to 91 / 62 / 138). I read the previous round's replies first
and start from my predecessor's corrected positions (`REVIEW_S_1_reply1.md` §8), not from the first review.

Everything below was measured on the 217 January frames by scripts in `reviews/S2_*` (list in §7). I looked at
every one of the 153 misses and 138 answers on no box (contact sheets, `reviews/S2_E_sheets.py`). The gains I quote
are **diagnoses on the same frames**. Round 1's caution holds: the field holds 21 mines, so a cell such as "metal
AT, morning" is two objects seen fifty times.

## 0. Summary

The round did what the rebuttal promised, my predecessor's proposals included, and reports each result whichever
way it fell. The spacing law (C5) is what the field does with a laid pattern, read in the frame as asked, and it
is the gain of the round. Where the model still departs from what the field knows, most consequential first:

1. **The thermal statement is too weak to be read.** M3 says the body differs from its surround "with either
   sign, or not at all". The field says what sets the sign and the form: the sunlight the body absorbs, its mass,
   and its shape. The frames show it: at noon each mine keeps one sign through the whole session, and the sign
   follows the body's lightness (rank correlation −0.68 over 18 mines). Of the largest groups of misses, one is a cold body
   that the statistic still cannot read (noon:15) and two are bodies that this physics says will be silent
   (morning:10, morning:12). The remedy of C3 failed the lab's rule for a reason the same physics explains. For May the same physics predicts warm bodies on a cool
   canopy, and a display that the camera will render differently: of the lab's unfinished items, the rendering
   comes before the cold body.
2. **What is sought.** The instrument that stands for "the physical mines" has eight sites with no object under
   them. They carry 345 of the 816 "mines in view without a box", they are why the annotator law "does not
   transfer", and the field's inventory (21 mines) shows which objects the instrument cannot know. With them
   removed the annotators' rule is simple, is the field's own (pixels on target), and transfers between sessions.
   It is worth nothing in the answer rule (292 against 291), so the operator is right as it is; the report's
   account of its errors is what changes.
3. **Things that are neither ground nor mine.** The operator's most confident false answer (f0043, log-odds 11.1,
   "equipment" in the report) is a person seen from above. The spacing law cannot take more than 2.3 nats from an
   object eight spacings outside the plot, although no box in 1,647 lies more than 2.4 spacings from another.
   Twenty-one frames were taken from above 20 m.
4. **Registration** still costs the same few mines (and a double error); C4 was measured only with a strict
   gate.
5. **The small pale dot.** Thirty-eight of the 91 missed AP mines are local extremes of lightness that an
   interpreter marks at once. A size-selected lightness extremum is not the statistic the operator lacks (it
   ranks the missed mines worse than the operator's own score in the morning and at noon), but in the afternoon
   it ranks 11 of 33 missed small mines first in their frame, where the report says nothing separates them.

Most of what I tested this round did not hold, and §5 lists it: a sign shared by the frame, "dark and warm" as
the mark of a body, a core-and-rim reading of the metal dome, discrete heights for the scale, the annotator law
in the answer rule, and two tests for the person of f0043.

## 1. What became of round 1's findings and proposals (Reviewer S)

Status of each item as my predecessor left it after the reply (withdrawn items included).

| round-1 item (as corrected in the reply) | what the lab did | status |
|---|---|---|
| 2.1, change 1: a spacing law read in the frame, not "nearness" | C5 built and adopted (118/107/101 → 91/62/138); the unit is the frame's own d₀, no length imported; adoption reported with the split of the third count per session, as the reply asked | **done.** What remains is its far tail (§3.3) and the instrument it is judged with (§3.2) |
| 2.2, change 2: cold metal read at its extent, one-sided | C3 built in seven variants plus level sets, each part measured apart as the reply asked; none adopted; the cause is conceded (§1 item 10, §8.1 c) | **open**: noon:15 is still missed in 15 of 27 views. §3.1 gives the physics the variants lacked |
| 2.2: the scalar as a cause, arc length as a remedy (withdrawn in the reply) | measured anyway as part (a): 132/136/55 | closed, as withdrawn |
| "the display is affine" (withdrawn in the reply) | §4.1 now says "G_f increasing" and Proposition 2 is limited to affine changes of τ | closed |
| 2.3, change 3: which sensor could have seen the mine | zero inflation adopted, with the constraint offered in the reply (q_Th non-decreasing with the band) | **done.** The fitted q_V = 1.00 is itself a statement about the targets (§3.2) |
| 2.3: "rim crossed is missed, rim covered is found", change 6 (withdrawn in the reply, §3) | C8 built on the physical form (illumination vector); not adopted, for a reason I accept (a switch that misfires under recolouring) | closed. **But §8.1 (b) of the report still quotes the withdrawn figures** ("S §2.3: recall 0.20 when crossed, 0.73 when wholly in shadow"). The reply showed that 0.73 was a size effect and asked that this row not enter the next report; at equal size recall falls with the shadow share, which is the lab's own cause. To be corrected |
| 2.4, change 4: register before fusing | C4 built with a 5% gate (applied in 45% of frames); not adopted; "not measured: an ungated version, and registration with the round-1 statistic alone" | **open, small** (§3.4) |
| 2.5, change 5: scale (conceded to P in the reply) | C6: the scale can be had to ×1.25 in 82–90% of frames; size law worth 20 errors with the true scale, nothing with the estimated one | **open**; I tested the field's one idea for it and it fails (§5) |
| 2.6, change 7: mines without a box, the floor of the third count | C11: layouts as an instrument, every count split | done; the instrument has a defect (§3.2) |
| forecast for May | §9 of the report | extended in §6 |

## 2. What the field knows that bears on this round

Sources: `reviews/S1_literature.md` (round 1) and `reviews/S2_literature_may.md` (this round; text of papers and
manuals only, no dataset page opened; every fact tagged opened / snippet / recall / computed).

- **What sets the thermal sign of a surface body by day.** The balance of absorbed sunlight against convection and
  storage: ΔT grows with solar absorptance (the complement of the visible albedo, for paints and plastics), falls
  with thermal mass early in the day, and for a painted metal top is lowered further by the cold sky it reflects
  (Janssen et al. 1996: top colder than side all day for metal, top warmer than side for plastic by day; the
  top-to-side contrast as large as the mine-to-ground contrast). So bodies of one field do not cross over
  together: dark light shells first, pale and heavy ones last.
- **Who draws a box.** Published campaigns label "targets that could be identified in the images … rather than
  every item known to have been placed" (Melton et al. 2026); interpretation is graded anomaly / identifiable /
  uniquely identifiable by pixels on target (about 35 px for a thermal anomaly, 125 px for an identifiable RGB
  object; Baur and Nitsche 2025, snippet); for objects of a few pixels the dominant label error is the missing
  box, and knowledge of the layout decides the marginal cases (Baur et al. 2020, snippet). Johnson's ladder
  (1.5 / 3 / 6 resolution elements for detection / classification / recognition) is the scale on which an
  annotator's strictness is expressed.
- **The inventory.** 21 mines: 12 anti-tank (10 plastic, 2 metal) and 9 anti-personnel (6 plastic, 3 metal)
  (`S1_literature.md` §4, from the text of the campaign paper; `PROBLEM.md` gives the 21).
- **What else is in a survey frame.** The launch point: people, a vehicle, cases; markers and flags. In a winter
  thermal scene a person is the hottest object in view, and a head seen from nadir is a warm disc 15–25 cm across.
- **The camera's display** (FLIR application notes, opened): plateau histogram equalisation gives grey levels in
  proportion to the area a temperature range occupies; a small hot object above a large hot area is squeezed into
  the few levels above it; a detail-enhancement filter adds overshoot around small contrasted objects. Order is
  preserved, spacing is not, and the mapping changes with the scene's mix.

## 3. Findings

### 3.1 The thermal sign and form of a mine are properties of the body (M3, §2, §4.3, §8.1 b–d)

*What the report says.* M3: the body differs from its surround "with either sign, by an amount that can be nil".
§2: at noon the scene is "near crossover (metal bodies read cold, as a surface reflecting the sky)". §6.3: "the
frame says the thermal image is worth least at noon, as crossover predicts". The statistic is |disc − annulus| at
the visible candidate's radius plus a first-order ring vote; a mine's two sensors are independent given that it
shows.

*What the frames show.* Signed contrast of every box against its own annulus, in units of the frame's clutter
(`reviews/S2_C_*.py`, `S2_results_C.md`; z₁ is the lab's geometry, "showing" is |z| ≥ 2.5):

| | morning | noon | afternoon |
|---|---|---|---|
| frames in which all showing plastic mines have one sign | 67 of 73 (all warm) | 19 of 68 | 45 of 45 (all warm) |
| frames in which the metal majority sign differs from the plastic one | 0 of 58 | 32 of 43 | 0 of 28 |

At noon the frames are mixed, and the mixture is not noise: **each physical mine keeps its sign through the
session.** Among the ten plastic AT mines, noon:10, 12, 13 and 14 are warm in 97–100% of the views in which they
show (median z₁ +5 to +9), noon:6, 8 and 16 are warm in 0–5% of them (z₁ −1.8 to −3.0), and noon:5 and 11 are
cool to neutral; the same with and without the shift (`reviews/S2_H_noonsign.py`). What separates the groups
is in the visible image: the warm ones are the dark bodies (CIELAB lightness 61–77), the cold and neutral ones
the pale bodies (75–87). Over the 18 noon mines, the rank correlation between the body's lightness contrast and its
thermal contrast is **−0.68** (p < 0.01; `reviews/S2_G_*.py`, figure `reviews/S2_fig_noon_albedo_thermal.png`).
The two metal bodies (noon:15, noon:17) lie below the trend of the plastics: colder than their lightness alone
gives, which is their mass and their sky-facing top. In the morning and the afternoon the correlation is absent
(+0.28, +0.23, not significant): there every body that shows is warm.

So the January noon is not "the frame near crossover". It is a field in which the dark light bodies have crossed
and the pale and the heavy have not, as the heat balance says. On one image: f0107 (`python reviews/S2_view.py
f0107`): the dark ringed AT bodies are warm discs, a pale plastic AT body and the black-disc metal AT mine are
cold, and the missed metal AP mine (box 8) is the blackest spot of its neighbourhood.

*Why it matters for the errors.* Three of the four largest groups of misses are bodies on the cold or silent
side, and they are three different cases:

- **noon:15, metal AP, 15 of 27 views missed** (`reviews/S2_fig_noon15.png`, all fifteen): in the visible image
  a disc the tone of the straw; in the thermal image a black hole centred on it, wider than the body, in most
  of the fifteen tiles the darkest thing in the window. The report agrees on the cause (§8.1 c).
- **morning:10, metal AT, 27 of 50 missed** (`reviews/S2_fig_morning10.png`): thermally silent in most views;
  see "form" below.
- **morning:12, a dark rectangular plastic body, 10 of 15 missed**: it lies in the shadow between tufts and reads
  as cold as that shadow. Here I agree with the report that the thermal image does not tell it from its ground:
  dark-and-cold is what a shaded gap is (in the morning, 29% of the background's compact dark spots are cold and
  5% warm; `S2_results_G.md`).

*Why C3 failed its rule, and a form that should not.* The one-sided evidences were entered as alternatives inside
one thermal sensor (the larger of "warm" and "cold" counts, §4.6). Every background candidate then draws twice,
the calibration of §4.6 takes about ln 2 from every warm mine, and the morning, where all mines are warm, pays
(AT missed 92 → 103; `work/r2/tables/thermal2_results.md`). The physics says something stronger than "either
sign": a body is warm or cold for the session, and in a morning or an afternoon frame the cold state is empty.
That is two exclusive states with frame-level frequencies, which the mixture of §4.7 can already express as two
sensors, each with its own list, law and q. Where no mine is cold, the q of the cold state is fitted near zero (it needs a prior of its own: that of q_Th has
mean 0.63) and the cold readings cost the warm mines nothing; at noon both states are populated and each is ranked in its own tail. I did
not build this; §4 change 1 states it.

*What I tested and must not oversell.* Two tempting shortcuts fail (§5): a sign shared by the frame is worth at
most 0.7 nats, because the clutter of this statistic is two-sided (share of warm among the background's extremes
0.49–0.69); and "dark and warm" as a mark of a body against clutter holds only in the morning (+2.0 to +3.9
nats, but 67 of its 74 boxes are two mines) and does not transfer.

*Form: the metal AT mine of the morning, and a remedy that is not one.* On `reviews/S2_fig_morning10.png` and
`S2_fig_morning10b.png` (the 27 missed views of morning:10) the eye finds, in about a quarter of the tiles, a cool
core with a warm rim or warm spots around it (f0034, f0036, f0057, f0059, f0061, f0062): Janssen's cold metal top and warm
side, which a disc-against-annulus contrast averages to nothing. I measured it at the rim's own radius with the
displacement searched and a null treated the same way (`reviews/S2_F_ring.py`): rim-minus-core exceeds the
frame's 95th percentile in 26% of the 50 views of morning:10 (8% beyond the 99th), against 12% (4%) for the disc
statistic and 5% by chance; among the 31 missed metal AT boxes of the morning it is 16% and none. Twice the
disc, and no remedy: the ring is plain where the body is large (the found views f0001, f0017, f0019, f0056 in
`reviews/S2_fig_metal_ring.png`, half-size 11 px and more) and is gone below about 10 px, where the rim is
narrower than one native thermal pixel; in three views out of four this body gives the thermal camera nothing. That agrees with
round 1's count, and "metal" is not the reason: the other metal AT mine, morning:11, of nearly the same lightness,
is as warm as the plastics and is found. What orders the bodies in the morning is the sun they receive: over the
545 views of the twelve AT mines the thermal contrast falls with the share of shadow at the mine's place (rank
correlation −0.43; across the twelve mines −0.51, p = 0.09; `reviews/S2_H_shadow.py`), and morning:10 and
morning:7, the two weakest, are the two most shaded (0.47 and 0.53 against 0.09–0.46). A body in the shadow of a
tuft at a sun of 12–20° stays at the temperature of the frost. For morning:10 the visible image is all there is: a
smooth pale dome with a highlight, to the eye the most regular object of its frame, whose rim surprise sits below
the frost's (§8.1 b). The lab's C8 is the right line of work for it.

*May.* The same balance on a transpiring canopy: grass stays within a few kelvin of the air while a dry body in
a 69° sun runs 10–30 K above it (computed and from turf measurements; no published measurement of a mine on
green grass was found: `S2_literature_may.md` §1). Hollow inert bodies lag by minutes, not hours. So the
expectation for May is the sign pattern of the January afternoon (all warm, frame-unanimous), not that of the
January noon, except soon after sunrise and under dew. The cold body, the report's third unfinished item, is a
problem of low sun. What will change instead is the display: bare soil 10–25 K above the grass makes the scene
bimodal, and the camera's equalisation then renders a mine a few levels above the soil mode or lost in the gap
between the modes (§2). The lab's own table (§6.4) says what a rendering of that kind costs: AT misses 62 → 188
under ranks, 189 under saturation. The report lists this fourth (§11); from the physics of the season it is
first.

### 3.2 What is sought: the instrument, the inventory and the annotators' rule (§2, §6.3, §7 C11, §8.2–8.3)

*What the report says.* §2: a registered frame has 13.5 mine sites in view and 8.1 boxes; "842 times a physical
mine is in view without a box". C11: a law P(box | mine in view) fitted on two sessions "does worse than a
constant" on the morning; "an annotator law does not transfer even within January". §8.3: of the answers on no
mine, 19 are six places answered repeatedly; "whether these are mines the annotators never boxed, markers or
holes, we cannot say".

*(a) Eight sites of the layout have no object under them.* Per site, the share of views with a box
(`reviews/S2_A_*.py`, `S2_results_A.md` 2a) falls into three kinds: sites boxed in nearly every view (all AT
mines), sites boxed when large enough (AP mines), and **eight sites boxed in 1–3 frames of the session and in no
other view at any size**: morning:13, 14, 15, 17, 19, 20, 23 and noon:19. At their projected places
(`reviews/S2_fig_ghost_sites.png`: five largest views of each) there is frosty grass, or straw, and in five of
the eight a real AT mine one mine-width away. In 345 views the operator has an object scoring above −2 there in
0–2% of them, where a real AT site of that size is answered 97% of the time. The eleven boxes that created these
sites (`python reviews/S2_view.py crop out.png f0026:m0:x:30 f0040:m9:x:30 f0041:m8:x:30 f0056:m7:x:30
f0144:m8:x:30 f0014:m3:x:30 f0044:m2:x:30 f0048:m3:x:30`) are of two kinds. Eight are boxes of real mines at
or near the frame border (seven within 15 px of it, one in a corner): a box cut by the border is not centred on
the mine, and the frame's geometry is least exact at its edge, so the box falls outside the layout's matching
tolerance and founds a new site one mine-width from the true one (the frames themselves are well registered:
median residual 1–4 px, `work/r2/layout/out/frames.csv`). Three are interior boxes drawn on a shadow or a dark
patch where no other frame shows an object (f0014 box 3, f0044 box 2, f0048 box 3). Displaced copies and slips,
not further mines.

What this changes in the report:

| statement | as reported | with the eight sites removed |
|---|---|---|
| views of a mine in view without a box (centre ≥ 0.5 AT inside) | 816 (842 anywhere) | **471** |
| sites in view per registered frame, all sessions | 12.9 at this margin (13.5 anywhere) | **11.0** |
| the same, morning | 15.9 | 11.3 (noon 10.8, afternoon 10.9) |
| AT mines boxed when in view, morning | 0.67 | **0.98** (534 of 545) |
| annotator law (size, AP/AT), held-out log-likelihood per case, morning / noon / afternoon | −0.99 / −0.55 / −0.42 against a constant's −0.83 / −0.60 / −0.61 | **−0.30 / −0.34 / −0.24** against −0.59 / −0.48 / −0.61 |

(`reviews/S2_H_boxlaw.py`; its first block reproduces the lab's `visibility_law.txt` to the third decimal.) The
"62 answers on a physical mine without a box" are not touched: none of them is on one of the eight sites, and on
the contact sheets they are objects (`reviews/S2_fig_unboxed_mines.png`). The prior on the number of mines in
view (mean 13.5, §4.7) is about 15% too high; its weight is small. The six misses on boxes of these sites
(f0014, f0026 twice, f0042, f0044, f0048) are among the 153, and three of them (f0014, f0044, f0048) are boxes
with no mine in them.

*(b) The inventory says which mines the instrument cannot know.* A layout built from boxes cannot hold a mine
that was never boxed, and the field's inventory gives the count: 12 AT and 9 AP. The afternoon layout is complete
(21 real sites: 12 AT-sized, 9 AP). Noon has 20. **The morning has 17: the twelve AT mines and five AP mines.
Four AP mines lay in the morning field without a box in any of the 75 frames**, and every answer on them is
filed under "no mine". The two places "near morning:1" of §8.3 (11 answers in f0021–f0030, f0058, f0063, f0073;
2.9 and 3.6 AT sizes from the nearest site, that is one spacing) are, on the images, a small dark body with the
strongest warm blob of its neighbourhood and a small pale disc with a shadow, each at the same ground point in
every frame (`reviews/S2_fig_neverboxed_morning.png`). I read them as two of the four. So "65 answers on no
mine" is an upper bound, the posterior table of §6.3 has mines in its "no mine" column, and the report's question
"mines, markers or holes?" has a likely answer for the morning.

*(c) The annotators' rule is the field's rule: pixels on target, and one strictness per session.* With the eight
sites removed (boxed / in view; expected box size in px):

| | < 6 | 6–9 | 9–12 | 12–16 | ≥ 16 |
|---|---|---|---|---|---|
| AT, all sessions | 7/11 | 18/21 | 109/110 | 302/311 | 799/803 |
| AP, noon | 17/73 | 73/102 | 33/50 | 39/50 | 32/40 |
| AP, afternoon | 7/118 | 24/46 | 31/32 | 18/19 | 27/27 |
| AP, morning | 0/62 | 1/89 | 4/37 | 13/18 | 11/17 |

An AT mine in view is boxed (98%). An AP mine is boxed when it has enough pixels, and the three sessions put the
bar at three rungs of the same ladder: the noon annotator boxed dots (72% at 6–9 px), the afternoon annotator
boxed from about 9 px (97%; 5–50% below), the morning annotator from about 12–16 px, where the object can be
recognised and not only seen. That is one law with one parameter per session, which is why it transfers in
form. (Three annotators, or the same people under three kinds of clutter: the mottled frost of the morning hides
a dot that the even straw of noon shows. The frames cannot say which.) Two things in the frames say the boxes were drawn mainly on the visible image: the fitted q_V = 1.00
(§6.3: a boxed mine always shows there), and the AT mine morning:5 in f0066–f0070, hidden in a shadow, the
strongest thermal object of its frame (operator's log-odds 6.8–9.4), unboxed five times
(`reviews/S2_fig_unboxed_mines.png`, second row).

*(d) What it is worth in the operator: nothing, and that should be said.* I fitted P(box | mine, r) on the
operator's own objects of two sessions and answered the third by P(mine)·P(box | mine, r) ≥ ½
(`reviews/S2_H_boxrule.py`): **120 / 73 / 99 (292) against 91 / 62 / 138 (291)**. It moves the operating point
(39 fewer answers on no box, 40 more misses) and gains nothing, because at radii under 3 px the operator's
answers are already right more often than not (under 3.2 px: 54 of 93 on a box; `reviews/S2_H_radius.py`), thanks to the noon
annotator. The lab's decision to leave the annotator out is right. Its stated reason is not: the law transfers;
what does not transfer is the annotator's strictness, which no frame shows.

*(e) Slips in the boxes that count as errors.* Besides the three interior boxes of (a): afternoon:3, an olive AT body
with a white strap, is boxed around the strap alone and labelled `ap_plastic` in f0208 and f0210; the operator's
answer at the centre of the body (log-odds 4.6 in f0210) falls outside the small box and counts twice.
afternoon:14, labelled `ap_plastic`, is an AT-sized ring. The morning has four sites labelled `ap_metal` where
the inventory has three metal AP mines. None of this is the lab's fault; it bounds what "zero error" can mean on
these targets, and the error account of §8 should carry it.

### 3.3 Things that are neither ground nor mine; the edge of the plot; heights above 20 m (§6.3, §8.3, M4)

*The most confident false answer is a person.* f0043, point (30, 482), log-odds 11.1, described in the report as
"the equipment of f0043". At six times magnification (`reviews/S2_fig_f0043_person.png`) it is a person standing
beside a dark-blue vehicle, seen from above: head, shoulders in a dark jacket, an arm, legs; in the thermal image
a human silhouette four AT sizes long, the hottest object of the frame. The answer is on the head: a pale, round,
rimmed, warm disc of AT size. By M1–M4 and M6 it is a mine; only M5, the pattern, speaks against it, and M5 is capped at 2.3 nats. The second answer of the
frame (0.18) is on the vehicle's roof. Every survey has its launch point in some frames; the May test has 880.

I tried the two cheapest statements that could tell a head from a mine, and both fail (§5): the surround of the
head is not an outlier of the frame's colours (a dark-blue jacket in a frame full of blue shadow), and the
warm region of the head, at half its height above the ground, separates from the torso and is no larger than a
mine's. What the field would use is what the report already names as missing: the plot has an edge. Among the
1,647 boxes of frames with at least five, **none lies more than 2.4 spacings from its nearest boxed neighbour**
(99.9th percentile 2.31; `reviews/S2_H_spacing_tail.py`). The head is about eight spacings from the nearest mine. The
spacing law gives an answered object at any such distance ln η = −2.3, because η = 0.10 is the weight of a
component uniform over the frame; a far tail that the data support is worth about ln(1/1,647) ≈ −7. And
because 13.3 − 7 is still an answer, position alone is not enough: the model needs a third population, of things
that are strong in both sensors like a mine and fall anywhere like the background (people, vehicles, kit,
markers), so that for an object far outside the pattern the comparison is "mine out there" against "foreign body
out there", not against grass.

*Heights above 20 m.* `PROBLEM.md` gives 5 to 20 m. The AT box size of a frame follows 231/H + 3.8 px on the
5 and 10 m plateaus (50 and 27 px), and predicts 19 and 15 px at 15 and 20 m, where plateaus are observed at
18–19 and 14.5–15.7 (`reviews/S2_B_*.py`, `S2_results_B.md`). **Twenty-one frames lie below 13 px**, that is
above about 25 m, and f0190–f0197 (5.8–9.8 px) above about 40 m: climbs and descents. In f0197 the whole plot is 60 by
90 pixels. These 10% of the frames carry 22 of the 138 answers on no box and 13 of the 62 missed AT mines. At 6 px an AT mine is what an AP
mine is at 15 m, and the report's size limit (§8.1 a) applies to it. I have no remedy; the report should say
that the range of heights is wider than stated, since the May flights were flown the same way.

### 3.4 Registration (§4.4, §7 C4)

morning:6, a dark disc in the shadow, has seven misses (f0041–f0053, f0067; second and third rows of
`reviews/S2_fig_morning6.png`): in each the warm blob of the mine is there, the strongest of its window, displaced
towards the upper right by up to a radius, and the operator's best object in the box scores −0.03 to
−6.6. In f0041 the answer made on the blob (log-odds 2.8) falls 14.5 px from the box centre: one mine, two
errors. afternoon:14 in f0188 and f0190 shows the same to the left, as round 1 reported. C4 was measured with a
5% gate that leaves 55% of the frames unshifted, although the ungated estimate is within 2 px of the truth in
70% of all frames; the report itself lists the ungated version as not measured. This is a small item (round 1
measured about nine errors) and a precondition of any thermal reading at the body's own extent (change 1).

### 3.5 The small pale dot (§4.2, §6.3, §8.1 a)

*What the report says.* Below about 4 px of half-size the visible evidence equals that of the strongest clutter;
"neither statistic separates these views from background"; a brightness extremum "would be one more reading of
the same dot; not built".

*What the frames show.* Of the 91 missed AP mines, 52 are pale bodies (five lightness units or more above their
surround) and for 38 the body's brightest part is within the top 1% of the 61-pixel window around it
(`reviews/S2_H_paledots.py`; `reviews/S2_fig_noon_dots.png`): white dots on even straw, several with a shadow at
their side, which an interpreter marks at once. I tested the interpreter's cue as classical morphology states
it: a top-hat of the lightness selected by size (thicker than a blade, narrower than four times its scale), both
polarities, each box ranked among the frame's own dots that are on no box (`reviews/S2_F_tophat_*.py`; random
boxes rank 1,374th in the median). Missed boxes under 8 px of half-size:

| | n | top-hat: ranked first / median rank | operator's own score: ranked first / median rank |
|---|---|---|---|
| morning | 31 | 0% / 380 | 6% / 8 |
| noon | 46 | 15% / 10 | 41% / 2 |
| afternoon | 33 | 42% / 4 | 15% / 7 |

Three readings. (i) It is not the missing statistic. In the frost it is useless, and at noon the operator's
score orders the missed mines better than the top-hat does (better in 34 of 46). For the morning and for noon the
report's sentence stands, and I add the measurement to it. (ii) For the afternoon it does not stand: 11 of the 33
missed small mines are the strongest size-selected dot of their frame while the operator ranks between one and
several hundred non-mine objects above them (f0160, f0172, f0187, f0194, f0197 three times, f0198, f0205, f0206,
f0213), and five more at noon. For these sixteen views "nothing in the images tells them from clutter" has not
been shown; the cue exists and the operator does not read it. (iii) At noon the missed small mines are not lost
in the ranking: 41% of them outscore every object of their frame that is on no box, and 65% all but two. They
are lost at the threshold, in frames whose pattern has a slot for them. That is a matter of the prior of a slot
and belongs to the other referees; I report the fact.

## 4. Changes I would make

Each is a statement of the model whose parameters are read in the frame or are dimensionless.

1. **Two thermal states, warm and cold, as two sensors of the mixture.** One-sided statistics (warm: disc above
   annulus; cold: annulus above disc, read also at twice the radius against 2.6–4 r, as built in C3 b and c),
   each with its own lists, its own level-1 law and its own q per frame, in place of the larger of the two inside
   one sensor. *Reason from the field:* a body's sign is fixed by its absorptance and mass under that sun; the
   frames show one sign per mine per session, all warm in the morning and afternoon, both at noon. The cold
   state then costs nothing where it is empty, which is what C3 lacked. *Measure:* noon:15 (15 missed views); the
   morning AT misses must not rise; report under the renderings of §6.4. *Expectation, stated in advance:*
   modest in January (the lab's best variant recovered ten views of noon:15) and smaller in May if the forecast
   of §3.1 holds. Its worth is that the thermal statement becomes one the model can state and test.
2. **Repair the instrument before using it again.** Remove sites that are displaced copies or slips (test: a
   site boxed in fewer than five frames that shows no object at its place in its largest views; and do not
   found a site on a box that touches the frame border, where eight of the eleven boxes behind these sites lie); check each
   session against the inventory (12 AT, 9 AP); restate §2, §6.3, §8 and the prior of λ. *Reason:* in a seeded
   test site the inventory is the ground truth and the boxes are one interpreter's reading of it; 345 of the 816
   "mine views without a box" are views of bare ground, and four morning mines are missing from the layout.
3. **A size-selected lightness extremum as an alternative signature of the visible sensor in the two smallest
   bands**, with its own list law and its own q per frame (the fit will set it to nil in frosty frames, where
   the cue is useless). *Reason:* below classification resolution an interpreter marks a compact pale body by
   its albedo and its size, not by its outline, and Proposition 4 (iii) already says that the ring statistic
   tests no more than "a dot" there. *Expectation, stated in advance:* small and bounded, 11 afternoon and 5
   noon views; at the level of the median missed mine it lets through 3 background dots per frame in the
   afternoon and 8 at noon (`S2_results_F.md`), so the answers on no box it adds must be reported with it.
4. **A third population and an edge to the plot.** (i) Replace the uniform component of the spacing law for
   answered objects by a tail estimated from the anchors of the frame (no box in 1,647 beyond 2.4 spacings), so
   that distance from the pattern counts in full. (ii) Add to the mixture a sparse population with the mines'
   law of evidence and the background's law of position; its frequency is a parameter (in January one frame in
   217 shows a person and a vehicle). *Reason:* people, vehicles and kit stand at the edge of every surveyed plot;
   they are compact, rimmed and warm, and nothing in M1–M6 distinguishes them except that they are not in the
   pattern. *Caution from the field:* in a real minefield an isolated mine exists; this is a statement about a
   laid test plot and must stay switched off with the regularity test, as the spacing law is.
5. **A rendering test built from the camera, and the rendering first among the unfinished items.** Take the
   January thermal scalar, add a warm area of soil over 20–40% of the frame above the level of the tufts, and
   re-render with the documented algorithm (plateau equalisation with a linear share of 0–100%, then an
   unsharp-mask detail filter); run the operator. *Reason:* the ranks and the 30% saturation of §6.4 are
   mathematical extremes; this is the display the camera will produce over a green field with bare patches at a
   May noon, and it tells the lab which of its two invariance routes (palette position, level sets) is worth
   finishing.
6. **Finish C4**: the ungated two-pass shift, measured with change 1. *Reason:* the two images are two video
   streams sampled apart; the displaced blob of morning:6 and of afternoon:14 is on the images.
7. **In the report:** remove the withdrawn figures from §8.1 (b); call the object of f0043 what it is; replace
   "near crossover at noon" by the statement of §3.1; give the range of heights as observed; say of the
   annotator law that it transfers and is worth nothing in the rule.

## 5. What I tried and did not find (so the lab need not)

- *A thermal sign shared by the frame.* Holds trivially in the morning and afternoon (all warm), fails at noon
  (per mine). Because the background's extremes are two-sided, a frame-level sign prior is worth at most +0.7
  nats to a warm candidate and would cost morning:12 and noon:17 more than a nat (`S2_results_C.md` 1d, 1e).
- *"Dark and warm" as the mark of a solid body against canopy clutter.* The clutter side (bright is warm, dark is
  cold) holds in all 75 morning frames (rank correlation +0.35), weakly in the afternoon and not at noon; the
  body side holds only at noon. As evidence it does not transfer between sessions (`S2_results_G.md` item 4).
  What stands is the explanation of §3.1, not a detector.
- *Frost melting along the morning session.* No drift of body lightness or thermal contrast with the frame index
  once size is controlled; the two metal AT mines differ from each other (morning:11 is as warm as the plastics,
  morning:10 shows in 16% of its views), so "metal" is not the variable.
- *Discrete heights for the scale* (my field's one idea for C6). The scale sits on plateaus that drift (the 5 m
  level runs from 41 to 56 px at noon) and there are more than four. Snapping the lab's estimates to levels
  learned on the other two sessions gets the level right in 76–84% of frames, but the value within one radius
  step in only 51–60% (unsnapped 44–55%). Texture cues that need no mines (spectrum, autocorrelation, density
  of maxima) follow the scale inside a session and not across sessions (level right in 19–33% against 19–27%
  for the commonest level). The answers' own spacing does as well as the lab's estimators (level right in 73%)
  and no better (`S2_results_B.md`).
- *The annotator law in the answer rule.* 292 against 291 (§3.2 d).
- *A core-and-rim reading of the metal AT mine of the morning* (§3.1): 26% of its views beyond the frame's 95th
  percentile against 12% for the disc; 15% and none beyond the 99th among its 27 missed views.
- *A size-selected lightness extremum for the small mines* (§3.5): worse than the operator's own score in the
  morning and at noon; of use in the afternoon only.
- *The surround of an answer is ground* (for the person of f0043): the median colour distance of its surround
  is 2.8, exceeded by about 3% of the answers that are in a box. *The warm region an answer sits on is no larger than
  a mine*: the head's is 1.1 radii; 2–8% of the answers in a box sit on larger ones (`reviews/S2_H_surround.py`,
  `S2_H_extent.py`).

## 6. What to expect in May, from the field

In addition to round 1 §5 and to §3.1 above (`S2_literature_may.md`; the tags there say what was opened and what
is recall or computation).

- **Sign and size of the thermal contrast.** Warm bodies on a canopy near air temperature; no published
  measurement on green grass, so this is a heat-balance expectation. Bare soil and sunlit dead thatch become the
  warm clutter, in patches larger than a mine (the per-band laws will follow them; the reading at a candidate's
  own radius will see their edges).
- **The display.** §3.1 and change 5. Also expect overshoot rings around small hot bodies from the detail filter:
  a dark ring is then an artefact of the display, not a halo of the body, and the first-order ring vote will
  respond to it.
- **Grass.** An unmown cool-season sward stands 30–70 cm in mid-May (10–20 cm if mown in April). A light-gap
  estimate hides half to four fifths of a mine's top from nadir at 30–50 cm; published recall falls along a
  sigmoid in cover, slowly up to 20–35%. M1 asks for a closed rim; V is a mean over the ring, so it degrades in
  proportion and not by a cliff, which is the right behaviour; the prior q_V ≈ 1 (a boxed mine always shows in
  the visible image) is a January fact about short dormant grass and about annotators who boxed on the visible
  image.
- **New clutter of AP size** (from field experience, not from a source): flower heads in a May sward, pale or
  yellow, round, a few centimetres across, at canopy temperature. In the visible image they are the pale dot of
  §3.5; the thermal image is what tells a dry plastic body from them at 5–10 m, and nothing does above.
- **Dew** for three to five hours after sunrise: wet surfaces sit near the wet-bulb temperature at emissivity
  0.98, contrast is flat until the low-mass tops dry and warm first. The two-illuminant switch of C8 is a
  January-morning device (sun at 12–20°); at 32–43° in mid-morning it has little to act on.
- **Annotators.** Three January sessions, three bars. Nothing says which bar the May annotators used; the
  posterior of a mine is the right thing to deliver, and the report's sentence that about a quarter of the
  answers between 0.4 and 0.95 will fall on mines without a box is, if anything, low for a morning annotated
  like January's.

## 7. Scripts and outputs

| what | script | output |
|---|---|---|
| frame and crop viewer (boxes, organiser's round-2 answers, layout sites without a box) | `reviews/S2_view.py` | `/tmp/S2/view/` |
| contact sheets of all 153 misses and 138 answers on no box; reproduces the organiser's counts on all 217 frames | `reviews/S2_E_sheets.py` | `reviews/S2_errors.tsv`; sheets in `/tmp/S2/E/` (regenerated by the script) |
| which mines in view get a box: cases, per-site table, montages | `reviews/S2_A_cases.py`, `S2_A_summary.py`, `S2_A_montage.py` | `reviews/S2_A_cases.tsv`, `S2_results_A.md` |
| the boxing law with and without the eight sites; answers by radius; the law in the answer rule; surround and thermal extent of each answer; pale bodies among the misses; shadow against thermal contrast in the morning; the far tail of the spacing | `reviews/S2_H_boxlaw.py`, `S2_H_radius.py`, `S2_H_boxrule.py`, `S2_H_surround.py`, `S2_H_extent.py`, `S2_H_paledots.py`, `S2_H_shadow.py`, `S2_H_spacing_tail.py`, `S2_H_noonsign.py` | `reviews/S2_results_H.txt` |
| scale of each frame, plateaus, the lab's estimators snapped, texture cues | `reviews/S2_B_*.py` | `reviews/S2_results_B.md` |
| signed thermal contrast of every box, sign per frame and per mine, series along the session | `reviews/S2_C_compute.py`, `S2_C_analyse.py` | `reviews/S2_results_C.md` |
| lightness against thermal contrast, mines and background | `reviews/S2_G_compute.py`, `S2_G_analyse.py` | `reviews/S2_results_G.md`, `S2_fig_noon_albedo_thermal.png` |
| size-selected lightness extremum; core and rim of the metal AT mine | `reviews/S2_F_*.py` | `reviews/S2_results_F.md` |
| literature for May, with provenance | helper | `reviews/S2_literature_may.md` |
| figures cited | — | `reviews/S2_fig_*.png` |

The helpers' results were checked against the images at the frames cited, and the tables I rest on were
recomputed or cross-checked: the case table reproduces the lab's `visibility.tsv` (2,387 cases, 816 without a
box) and its `visibility_law.txt`; the matcher reproduces the organiser's 91 / 62 / 138. One caution on my own
numbers: the thermal contrasts of §3.1 are read after a frame-common shift chosen to maximise them, which
inflates the share of "showing" boxes by up to ten points at noon (`S2_results_C.md`, method check); the
per-mine signs are the same without it (`reviews/S2_H_noonsign.py`).
