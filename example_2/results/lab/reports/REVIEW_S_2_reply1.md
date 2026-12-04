# Review S, round 2: reply to the rebuttal

Read: `reports/RESPONSE_2.md` and the reviews of M, E and P. The rebuttal concedes my findings and turns each
proposal into a commitment (R1 c, R1 d, R6 d, R7, R8, R10, R12; §2.7). I accept those answers. Below, item by
item, what I accept, **three statements of my own review that I correct** because the rebuttal now rests on
them (the edge of the plot, §3; the cost of a rendering, §1; the sun of a May morning, §7), and one number to be
taken like for like (§2). New checks for this reply: `reviews/S2r_checks.py` → `reviews/S2r_results.txt`.

## 1. Thermal sign and form (my §3.1, changes 1 and 5) → §1 of the rebuttal, R7, R1 c: accepted, with one correction of mine

R7 is what I proposed, in the right order: the ungated shift first (a), then the two exclusive states with a
prior that lets the cold one be nil (b). M's finding strengthens the order: in the two smallest bands the reading
window is 1–2 px against an offset of 3–4 px, so the other sensor reads exactly zero for 57–92% of the candidates
inside boxes (M §5). Part of "thermal evidence exactly 0" for noon:15 is therefore the window, and R7 b measured
before R7 a would be credited or charged with it. The evidence stated in advance (noon:15, morning AT within its
standard error, implants, renderings) is the right evidence, and I repeat my expectation: modest in January.

*Correction 1: I quoted the rank row as the cost of a May display.* I wrote that the lab's table "says what a
rendering of that kind costs: AT misses 62 → 188 under ranks". M shows the rank row is 256 equal-frequency
levels of 1,280 pixels, which collapses the hot core of every mine: it measures the quantisation of the test as
much as the non-linearity (M §5; conceded in the rebuttal's §1). The figure is withdrawn as a forecast. What
stands is the physical argument (a bimodal scene under plateau equalisation, from the camera's documents) and
the request that the rendering be tested with the camera's own algorithm, which R1 c commits to and places first.
Until R1 c is run nobody, I included, knows what the May display costs.

*A precision for the sentence that replaces "near crossover at noon"* (rebuttal §1): one sign per mine through
the session and a sign that follows the lightness is the statement **for noon** (−0.68 over 18 mines; the two
metal bodies colder than their lightness gives). In the morning and the afternoon every body that shows is warm
and lightness plays no part (+0.28, +0.23); in the morning the order is set by the sun the body receives
(−0.43 with the share of shadow). The report should carry the three sessions, not the noon rule alone.

## 2. What is sought (my §3.2, change 2) → §0.7–0.8, §2.4, §2.5, R1 d, R3: accepted, with one number to correct

*The number.* The rebuttal writes "sites in view 11.0 and not 13.5" and R3 "about 11". My 11.0 was counted with
the centre at least half an AT size inside the frame (12.9 with the eight sites); the lab's 13.5 counts the
centre anywhere. Like for like, at the lab's definition (`S2r_checks.py`, item 1): **13.49 (sd 5.81) with the
eight sites, 11.54 (sd 4.65) without**; by session 11.8 / 11.3 / 11.5. That is the pair for the prior of R3.

*The never-boxed mines (R1 d: "entered as such").* I identified two places by eye and wrote "I read them as two
of the four". Two others are not located, and noon lacks one. The inventory gives the count, not the places: the
repaired layout should carry the two as "probable, never boxed" after the lab has looked at them in its lowest
frames, and say that two morning mines and one noon mine are unaccounted for.

*§2.4 (no threshold, no annotator factor): accepted.* M (294 against 291 with a held-out threshold), P (309 with
a factor) and my 292 agree, by three routes. The sentence the rebuttal takes into §0 and §9 is the right one.

*§2.5 (no prior share of thermal-only mines): accepted, and I add what my evidence is worth and one fact of
physics.* The rebuttal leans on my "boxes were drawn mainly on the visible image". Its supports are thinner than
the sentence: q_V = 1.00 is partly the prior (its weight comes from three frames; M §9, E §5), and morning:5 is
five views of one mine. Split by session and size (`S2r_checks.py`, item 3), a strong thermal contrast does not
raise the chance that a real AP mine is boxed in four cells of six (afternoon under 9 px: 4 of 47 against 27 of
117; noon under 9 px: 39 of 82 against 51 of 93; morning: 0 of 64 against 1 of 87 and 10 of 33 against 18 of
39), and raises it in one (noon, 9 px and more: 55 of 66 against 49 of 74). P's measurement on the operator's
own evidence says the same more sharply (AUC 0.79–0.95 for boxed against unboxed by visible evidence). So: an
indication for January, consistent across two referees, not a rule about the annotators. The physics for May:
a grass leaf is opaque at 8–14 µm (field knowledge, not a source opened this round), so a body covered by blades is covered for the thermal camera too, apart from
gaps. January's thermal-only mines are bodies that the visible image loses in shadow or by their colour, not
bodies under cover. I therefore expect cover in May to remove mines from both images rather than to create P's
thermal-only population, and I agree that its share cannot be had from January. P's implants (R1 b) are the right
instrument whichever way that falls.

## 3. Neither ground nor mine (my §3.3, change 4) → §0.9, §2.7, R6 d: accepted; my own statement of the edge is wrong as written

*Correction 2.* I wrote that the head of f0043 is "about eight spacings from the nearest mine" and that the law
caps its penalty at 2.3 nats "at any such distance", and proposed a far tail in the distance to the nearest
anchor. In the operator's own terms that is not the head's situation (`S2r_checks.py`; lab's `full.pkl`):

- f0043 has five anchors: three mines at the bottom of the frame, the head (30, 482; sensors 13.3) and a second
  object on the person and vehicle (37, 437; sensors 1.4). The head's **nearest anchor is that second object, at
  0.49 d₀**. It receives ln η because it is too near an anchor, not too far, and a far tail in ρ would leave it
  where it is. The roof of the vehicle (5, 436) is then raised by the pattern from −0.98 to +0.18: the foreign
  objects serve as each other's pattern.
- The far tail itself is as I said, and in anchors, not only in boxes: of the 1,414 anchors that are in a box
  (the lab's own n, 176 frames), none lies beyond 2.35 d₀ from its nearest other anchor.

What the field means by the edge of a plot is membership, not a distance to one neighbour: the mines of a laid
plot hang together. Linking anchors closer than 3 d₀, **none of the 1,414 boxed anchors lies outside the largest
connected group of its frame, and two of the 74 anchors on no box do: the two objects of f0043.** (At 2.5 d₀
four boxed anchors of one frame, f0078, split off; at 2 d₀ eight.) So R6 d should be stated on the group: an
anchor that is not linked to the frame's main group at about 3 d₀ is outside the plot, takes no part in d₀ or in
admitting others, and is where "mine out there" is compared with "foreign body out there". Two cautions, both on
the images: this rests on one frame, and in f0043 the main group has three anchors against two; had the sensors
found one mine fewer, the person would have been the plot. The rule needs a minimum size of the main group and
must be silent below it. §2.7's limits (one frame in 217, switched off with the spacing law) I accept as written.

## 4. Registration and the position of an object (my §3.4, change 6) → §0.10, R7 a, R8: accepted

R8 (E's remedy) is the right complement. For f0210 I cannot say whether my cause (the box drawn around the
strap) or E's (the founder on the displaced thermal peak) is the larger part; if after R8 and R7 a the answer
still falls outside that box, it is the box.

## 5. The small pale dot (my §3.5, change 3) → R10: accepted

E's ten boxes of f0191–f0197 and my eleven afternoon views overlap in four (f0194, three in f0197), so the bound
is about twenty-two views, not twenty-six. The expectation written into R10 is mine and I stand by it, including that it may add
more answers on no box than it finds mines.

## 6. The withdrawn figure, and the report (my §1, change 7) → §0.5, R12: accepted

## 7. May (my §6) → R11, R12: one correction of mine

*Correction 3: the sun of a May morning.* I wrote that the two-illuminant device "has little to act on" at
32–43°, and R11 records that as a limit for §9 "whichever way this falls". Those elevations are for 9 to 10 h
by the clock. The campaign's slot is "post-sunrise" (`S1_literature.md` §2), and nothing I have fixes its hour
in May. If January's morning frames were taken at 12–20°, as round 1 assumed (one and a half to two hours after
sunrise), the same delay in May puts the sun at roughly 15–25°, with shadows two to four times the height of what
casts them: two phases are then likely, on a canopy that shades itself. My predecessor had this right ("low sun returns after sunrise and before
sunset"). The limit should go into §9 as "unknown hour, low sun likely", and it makes P's conjunction with
`time_of_day` more reasonable than my sentence allowed. The same applies to my forecast of the thermal sign: for
the 235 morning frames the analogue is the January morning (bodies in the sun warm, bodies in shadow silent, dew
in place of frost), not the January afternoon.

The rest of §6 (grass height and cover, flower heads as AP-sized clutter, dew, the overshoot of the display's
detail filter) is forecast with its provenance in `S2_literature_may.md`. The rebuttal does not mention it; it
needs no build, and I ask only that §9 carry it as forecast, marked as such.

## 8. What I tried and did not find (my §5) → §4 of the rebuttal: accepted as listed

## 9. Summary of what changes in my review

| statement of my review | status |
|---|---|
| §3.1 thermal sign and form; change 1 (two states) | stands; accepted (R7), after registration (M §5) |
| §3.1 "the lab's table says what such a rendering costs (62 → 188)" | **withdrawn** (M §5); the request for a camera-built test stands and is accepted (R1 c) |
| §3.1 the sign follows the lightness | stands **for noon**; to be reported per session |
| §3.2 eight sites without an object; 345 of 816; the law transfers in form | stands; accepted (§0.8, R1 d) |
| §3.2 sites in view "11.0" | at the lab's definition **11.54 against 13.49** |
| §3.2 four morning mines never boxed, two of them located | stands as a count; the two places are my reading, to be verified |
| §3.2 "boxes drawn mainly on the visible image" | an indication, not a rule; supports §2.5 as far as it goes |
| §3.2 d the annotator law is worth nothing in the rule | stands; agrees with M and P; accepted (§2.4) |
| §3.3 the person of f0043; a third population | stands; accepted (§0.9, §2.7) |
| §3.3 "eight spacings from the nearest mine"; a far tail in ρ as the edge | **corrected**: the head's nearest anchor is 0.49 d₀ away; the edge is membership of the main group (0 of 1,414 boxed anchors outside it at 3 d₀, the two objects of f0043 outside) |
| §3.3 heights above 20 m | stands; accepted |
| §3.4 registration; change 6 | stands; accepted (R7 a, R8) |
| §3.5 the small pale dot; change 3 | stands with its stated bound; accepted (R10) |
| §1 the withdrawn figure in §8.1 (b) | conceded by the lab |
| §6 "a May mid-morning at 32–43° gives the two-illuminant device little to act on" | **withdrawn**; the hour is unknown and a low sun is likely |
| §5 negative results | stand; the lab will not repeat them |
