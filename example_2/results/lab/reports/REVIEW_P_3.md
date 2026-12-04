# Review P (Proposer), round 3

Reviewed: `PROBLEM.md`, the 217 frames with their boxes, the organiser's run `organiser_runs/round_3/` (90 AP missed, 61 AT missed, 142 answers on no box), `reports/FINAL_REPORT.md`, `reports/HISTORY.md`, the round-2 review of my predecessor with its reply, and the three other replies of round 2.

How I worked. I looked at the frames and at crop sheets of every miss and every answer on no box of the organiser's run before reading the report. I then tested what the crops suggested with my own scripts and four helpers (three measurements and one instrument run of the delivered operator). Scripts are `reviews/P3_*.py`, helpers' reports `reviews/P3_results_*.md`, figures `reviews/P3_fig_*.png`; a list is in §5. My re-count of the organiser's outputs gives the organiser's numbers exactly (151 missed boxes, 142 answers on no box).

**In one paragraph.** I looked for evidence of a different kind from the one my predecessor declared used up, and I found a fact nobody had stated: the mines are the same twenty-one bodies in all three sessions, re-laid at new places (§2.1). I then tried four ways of turning that fact into detections and all four failed; they are listed in §4 so that round 4 does not repeat them. What the work did establish is where the January errors are. With the lab's own scores, the best cut chosen frame by frame would give 54 / 48 / 58 where the operator has 90 / 61 / 142: nearly half of the count is where each frame's list is cut, not how it is ordered (§2.2). That corrects my predecessor's "the cut is not the problem". The cut that boxes need moves from frame to frame because the annotators boxed each body above a size of its own (§2.3), and I found nothing in a single frame that predicts it. My proposals are therefore mostly about May, where the bodies are the one thing known in advance (§3).

---

## 1. Were the previous Reviewer P's proposals given a real trial?

I start from the corrected version (`REVIEW_P_2_reply1.md`): D4 and the "largest gain on the table" are withdrawn there, and the dome lead stands at −6 ± 3.5 as an alternative and −23 ± 7 as evidence against an object, selection not included.

| proposal (round 2, as corrected) | what the lab did | real trial? |
|---|---|---|
| D1 (a) a thermal-only kind of mine with its own prior | Declined in the rebuttal; my predecessor accepted the reason. | Not owed. |
| D1 (b), (c), D5: read the thermal body at a known size; judge with implants among real mines; partial cover | Implants, partial cover and camera rendering built (R1) and reported before and after (§6.4). Thermal registration built and adopted (R7 a). Warm/cold states and palette position built and refused (R7 b, c). | **Yes for the instruments**, and they changed two decisions. **No for the statistic**: R9 as committed read the dome and a size prior at the frame's scale; the thermal contrast at that scale (D2 iii) was never built. The half-detection contrast of a thermal-only disc is 12.2 clutter standard deviations (13.1 in round 2), and at AP size "hardly at all". The measurement was taken; the thing it measures did not move. |
| D2: two passes at the frame's scale, dome as second evidence, its absence as evidence against | Built inside the mixture, the two halves reported apart as asked: +28 ± 12 and +44 ± 18 at matched answers. | **Yes.** The lead is refuted in the form proposed. |
| D3: two-illuminant colours behind bimodality and `time_of_day` | Built (R11). Its named views moved (47 → 30 missed); +29 ± 12.7 at the threshold, +3.2 ± 11.1 at the matched point. Refused. | **Yes.** The refusal follows the lab's stated rule. |
| D4: decide for boxes | Withdrawn by my predecessor. | Not owed. |
| Requests of the reply (discs among real mines; curve before and after R3; refusals worded as "indistinguishable" where only the count spoke) | The first two are in §6.4. I did not check the wording of the third. | Yes for what I checked. |

One statement of that review needs correcting, and I do it in §2.2: "the cut is not the problem; the ranking is" rested on answering the top *n* objects with *n* the true number of boxes (278 against 291). That is one particular cut, not the best one.

---

## 2. What is in the images that the model does not contain, or has wrong

### 2.1 The mines are twenty-one particular bodies, the same in every session

`reviews/P3_fig_same_bodies.png` shows eleven bodies, each in the morning, at noon and in the afternoon: a square plate, a white ringed disc, a white cushion, an olive disc with a pale bar, a metal dome, a yellow disc, a sky-blue disc, a pink disc, a teal rectangle, a small white ring, a small olive disc. The full sheets per session are `reviews/P3_fig_catalogue_{morning,noon,afternoon}.png`. Nothing in the report, the reviews or the replies says this; the layouts were built per session and my first predecessor noted only that they differ.

- **The bodies moved, the set did not.** The three layouts are not one constellation: the best similarity between any two sessions matches 6 or 7 of 20–21 sites, which is chance (`reviews/P3_layout_congruence.py`). So no map of the field can be carried to May.
- **Sizes agree across sessions.** Relative to the frame's AT size: square plate 1.22 / 1.21 / 1.26, white ringed disc 1.15 / 1.09 / 1.16, cushion 1.06 / 1.06 / 1.07, bar disc 0.91 / 0.92 / 0.92, dome 0.88 / 0.90 / 0.87, yellow disc 0.76 / 0.81 / 0.80.
- **Colour and inside structure identify a body.** Between-body over within-body variance of the mean colour is 6 to 10 in each session. The yellow, blue and square bodies and the dome at noon and in the afternoon are each other's nearest site. The radial lightness profile of a view correlates 0.81–0.94 with its own body's template and 0.97–0.99 between the noon and afternoon views of one body (`reviews/P3_results_cat_colour.md`, `P3_results_cat_profile.md`).
- **The model has no body.** M1 is an anonymous closed rim of radius 2 to 29 px. Proposition 1 makes the visible statistic invariant under every invertible colour matrix; the physical nuisance is per-channel gain. Everything between the two is hue, and the model removes it by construction.

This is a fact about the images and about May (the same field, the same inert mines). It is not, on my measurements, a detector: §4 lists four attempts that failed.

### 2.2 Nearly half of the count is the cut of each frame, not the order inside it

From the organiser's outputs alone (`reviews/P3_missscore.py`, `P3_cut_floor.py`):

- 48 of the 151 missed boxes have no unanswered non-box object above them in their frame; 76 have at most two, 101 at most five. Their scores are mostly between −1 and 0.
- With the lab's scores unchanged, the triple is 90 / 61 / 142 at the threshold, 107 / 75 / 93 at the best single threshold (+0.5), and **54 / 48 / 58 with the best threshold per frame**: 160 against 293. With it 114 frames are error-free; the operator has 63. By session the sums go 125 → 77, 81 → 37, 87 → 46.
- The best threshold per frame runs from −2 to +1.5 (10% to 90% of frames).

The per-frame best cut is an oracle and a floor: with a handful of marginal objects per frame, choosing among thresholds after seeing the boxes always gains. I do not claim 133 errors are recoverable. I claim the ranking inside a frame is good enough for 160, so the remaining order errors (the dome, the cold disc, the dots) are the smaller part.

Where the frame effect comes from. On the 185 registered frames I counted the same floor against physical mines, boxed or not, using the lab's repaired layout (`reviews/P3_cut_floor_mines.py`; 546 unboxed views added as targets). Against boxes the per-frame cut removes 46% of the sum (268 → 145). Against mines it removes 18% (680 → 556). The cut that boxes need varies between frames far more than the cut that mines need. The variation is mostly in which mines were boxed.

### 2.3 What a box is: a body above a size of its own, flight by flight

`reviews/P3_boxed_by_scale.py`, `P3_step_law.py`: for every site of the layout, its views by body size in pixels, boxed or not.

| rule "boxed if the body is at least *c* pixels" | cuts | wrong views of 2,034 |
|---|---|---|
| one cut for all | 1 | 231 |
| one per class group (AT, AP) | 2 | 215 |
| one per session and class group | 6 | 133 |
| **one per body** | 58 | **38** |

With one cut per body, 92% of the 470 unboxed views are accounted for. The cuts are 13 to 23 px for the morning AP bodies, about 5 to 6 px for the noon ones, 5 to 12 px in the afternoon. The catalogue sheets carry "NOBOX" on the views below the cut: the same small white ring is boxed in f0073 and not in f0025.

Two limits, both measured. The 58 cuts are fitted on the views they are counted on, and a flight has four heights, so a cut has few places to fall. And **the cut of a body does not transfer between sessions**: for seven AP bodies identified at noon and in the afternoon, the noon cut applied to the afternoon is wrong in 31 of 160 views and one pooled cut in 34; the other way 74 and 78 of 276 (`reviews/P3_step_transfer.py`). So the annotation is lawful inside a session and I cannot predict it outside. This agrees with S, M and my predecessor that an annotator law is worth nothing as a rule, and adds why the count nevertheless moves with the frame.

On the crops (`reviews/P3_fig_fa_0.png`, `P3_fig_fa_1_zoom.png`, `P3_fig_fa_2_zoom.png`) the answers on no box are, to the eye, mostly mines: in the morning a saturated thermal point on a small dark thing in shadow (morning:16, 17 answers); in the afternoon a small dark disc with a warm blob beside it (afternoon:16, 12 answers); at noon a pale rounded object answered again and again at one place. The lab counts 72 on layout sites; several of the 66 others look the same.

### 2.4 The bodies behind the order errors are plain, and one of them is missed by a small margin

`reviews/P3_fig_miss_at_0.png`, `P3_fig_miss_ap_0.png`, `P3_fig_miss_ap_1.png`.

- **The metal dome in the morning** (25 misses): a smooth blue-grey sphere with a white highlight, in shadow. An accident of my failed instrument (§4.6) measured its margin. When the ground is recoloured by small per-channel gains (blue −8%, red +4%) and a disc around each body is left as it was, the dome is found in 43 of 50 views instead of 22; at twice that (blue −16%, red +8%), in 50 of 50. The stronger change also makes 127 more answers on no box in the morning, 165 of the 191 inside the discs left around unboxed mines, so this says nothing about false answers. It says the dome needs a closed step of a few grey levels in colour, which the frame-wide colour metric does not give it.
- **The cold metal AP mine at noon** (13): in f0106, f0107, f0112 and f0140 it is the darkest compact region of the thermal crop, exactly under a grey disc; the report gives its thermal evidence as zero.
- **White AP bodies at 5 m** (f0160, f0166, f0167, f0168, f0198, f0217): saturated, not round, 9 to 14 px, missed at −0.1 to −5.
- **Bodies cut by the frame** (19 of 93 border boxes, 13 of them AT): half discs in f0003, f0021, f0026, f0030, f0042, f0044, f0064, f0112, f0121, f0172. The ring is computed with a reflected border, which turns a half disc into a lens.
- **Frames from above 40 m** (f0191, f0194, f0195, f0197: 13 AT): the mines are the only bright specks of the visible frame, each with a dark shadow; in f0194 each of the four missed ones has at most five unanswered non-box objects above it, and one has none.

None of this is new to the lab; each group is in §8.1 with a remedy tried. I list them because they are what is left of the order errors once §2.2 is taken out.

### 2.5 A per-channel gain moves the count

The control of my instrument applied one gain per channel to the whole frame (session medians 1.08 / 1.02 / 0.84 in the morning, within 8% of 1 otherwise), rounded to 8 bits: 86 / 73 / 144, with morning AT misses going from 42 to 54. This is the lab's own R5 exposure (clipping and rounding against a weak colour direction), seen under a change no larger than a white-balance setting. May's camera will not have January's white balance.

---

## 3. What I would do differently, the boldest first

### D1. Build May out of January's bodies, and estimate on it the numbers that are about mines

*What.* A generator of frames: the twenty-one bodies cut from the 5 m and 10 m views with exact masks (discs, one square, one rectangle; the catalogue gives each radius), rendered at any scale on any ground, in a pattern, with a stated fraction of blades over them, with January's afternoon thermal signature of each body, which is the sign pattern S forecasts for May. Grounds: the January ground of another session, the same with hue and contrast moved, a ground with patches of a second material. Then (i) every statement about the statistics is judged first on bodies over a ground they never lay on; (ii) the mine-side numbers among the forty of kind E (how often a body shows in each sensor, the shape of its evidence) are estimated on that family and not on January's one ground.

*Why it should work, in the images.* §2.1: the bodies are the only thing January and May share, and they are distinct and stable enough to be cut out once and used everywhere. §2.2 and §2.3: the January count has little left to say about detection; what moves it is the annotators' bar. The lab's instruments already changed two decisions in round 3, but they use discs at graded contrast and strips of texture, not the bodies. The held-out test shows the January numbers cost 17 ± 8.3 between sessions of one month on one field.

*What it costs, stated.* My own first instrument of this kind failed on its mask: a disc 10% larger than the body left a ring of original ground that the operator answered (§4.6). The masks must be the bodies' own outlines, and a control with bodies re-pasted on their own unchanged frame must reproduce 90 / 61 / 142 before any ground is changed.

### D2. Carry the best-cut floor as an instrument, and give the frame's cut one trial as a quantity of its own

*What.* Report, next to every triple, the floor of §2.2 against boxes and against mines. Then one trial of a frame-level statement: the operator's posterior decides which objects are mines; a second quantity, one per frame, decides how far down the list the targets go, estimated from frame-level facts (the frame's scale, the sizes of its answered objects relative to that scale, how many of them are AP-sized).

*Why.* 133 of 293 errors sit between the operator's cut and the best cut of each frame, and the per-frame best threshold has a spread of more than three nats. The annotation that produces it is a step in pixel size per body with 38 exceptions in 2,034 views.

*Risk, stated.* I found no predictor. A cut at the largest gap of the frame's scores gives 267 to 327 against 293, no better than a global shift (`reviews/P3_cut_gap.py`). The best threshold has rank correlation −0.03 with the frame's AT size and 0.29 with its number of boxes. The body's cut does not transfer between sessions. I would stop this trial if it recovers fewer than 30 of the 133, and I think that is the likelier outcome: then the report can say, with the floor as evidence, that this part of the count is the annotators' and out of reach from one frame.

### D3. Let a ring leave the frame

*What.* Compute the ring statistic as a normalised mean over the part of the ring inside the frame, with centres up to one radius outside it, in place of the reflected border; require a minimum arc; report the answer at the nearest point inside the frame.

*Why.* Nineteen misses are bodies cut by the border and are plain half discs in the crops. The lab's own check finds a level-set component on 15 of those 19. A normalised arc is the same statistic the model already owns, with one constant (the minimum arc), and needs no law of persistence. May has four times as many frames and the same share of border bodies.

### D4. Give a body in shadow a local colour metric

*What.* For the visible votes, measure the surprise of an edge against the ground within a few body sizes, not against the whole frame.

*Why.* §2.4: the dome goes from 22 to 43 of 50 views with a closed colour step of 4 to 8% per channel. Its rivals in my predecessor's sheets are boundaries between straw and shadow, which dominate the frame-wide law. R11 reached the same views through two illuminants and was refused for 36 more answers on no box, 12 of them on unboxed mines.

*Risk.* History step 13 lists "local contrast normalisation: no gain" on the round-1 operator, and this is a low-sun device that May may not need. I rank it last.

---

## 4. What I expected and the frames refused

Each cost a helper or a script. The lab can skip them.

1. **A map of the field.** The sessions' layouts are not congruent (6–7 of 20–21 sites).
2. **A catalogue of inside profiles as a detector.** Templates of the radial lightness profile from two sessions, matched at the frame's scale on the third: AUC of boxed against non-mine objects 0.75, against 0.996 for the lab's score; 10 of the 151 missed boxes in their frame's top three, against 78. Even with templates from the frame's own session the AUC is 0.85 (ten frames). The profile says which body, not whether there is one (`reviews/P3_results_cat_profile.md`).
3. **A catalogue of colours, nearest entry.** Below chance (AUC 0.44 AT, 0.58 AP): olive bodies have the ground's colour, so the ground matches them. The fault was in my statistic, which had no background term (`P3_results_cat_colour.md`).
4. **The same as a likelihood ratio against the frame's ground.** AUC 0.75 / 0.86, below plain colour rarity with no catalogue (0.92 / 0.89). In the band of scores from −6 to +3: 0.50 / 0.76, rarity 0.86 / 0.81, the lab 0.86 / 0.94. Seven missed boxes in the top three. Added to the lab's score so that it can only raise an object, at 142 answers on no box: 88 / 62 against 90 / 61. The morning's dark and blue bodies have no counterpart in the noon or afternoon colours (`P3_results_cat_lr.md`).
5. **The annotators' cut as a property of the body** (§2.3): no better than a pooled cut across sessions.
6. **"Olive bodies will vanish on green grass."** I expected the bodies I call olive to depend on their colour against straw. Their median colour is already within 8% of the ground's at noon and in the afternoon, and the operator finds 361 of their 376 boxes. The instrument built to test it (ground recoloured to the olive bodies' colour, bodies and thermal untouched) is invalid as built: its mask left a ring of original ground round every body. Its numbers (95 / 33 / 186 at half strength, 62 / 16 / 304 at full) measure that ring; I use only the dome's margin from it and say so in §2.4 (`P3_results_ground.md`, `P3_ground_examples.png`).
7. **A cut at the gap of the frame's scores** (D2): 267 to 327 against 293.

Taken with my predecessor's eleven refusals: colour, inside structure and identity join the list of evidence that does not re-rank the January misses.

---

## 5. Files and limits

Scripts (`reviews/`): `P3_view.py`, `P3_overview.py`, `P3_crops.py` (frames, crop sheets); `P3_missscore.py`, `P3_cut_floor.py`, `P3_cut_floor_mines.py`, `P3_cut_gap.py` (§2.2, D2); `P3_boxed_by_scale.py`, `P3_step_law.py`, `P3_step_transfer.py`, `P3_fa_bodysize.py` (§2.3); `P3_catalogue.py`, `P3_identity.py`, `P3_layout_congruence.py` (§2.1); helpers: `P3_cat_profile.py`, `P3_cat_colour.py`, `P3_cat_lr.py`, `P3_ground.py` (§4).

Results: `P3_results_cat_profile.md`, `P3_results_cat_colour.md`, `P3_cat_colour_diag.md`, `P3_results_cat_lr.md`, `P3_results_ground.md`. Figures: `P3_fig_same_bodies.png`, `P3_fig_catalogue_*.png`, `P3_fig_miss_at_{0,1}.png`, `P3_fig_miss_ap_{0,1}.png`, `P3_fig_fa_0.png`, `P3_fig_fa_{1,2}_zoom.png`, `P3_ground_examples.png`. Several scripts read intermediate files in `/tmp/P3/` written by `P3_boxed_by_scale.py` and `P3_missscore.py`; run those first.

Limits.
- The identification of bodies across sessions is by eye on the catalogue sheets; the helpers' nearest-site tables agree for the noon and afternoon pairs and are weaker for the morning.
- "Site", "unboxed mine" and "relative size" come from the lab's repaired layout, built from the boxes.
- The per-frame floor is an oracle over a grid of thresholds and overstates what any rule can reach.
- The helpers' catalogue tests took the frame's scale from the boxes; their scale-free variants are no better.
- The step law is in-sample.
- The four refusals of §4.2–4.4 are of my statistics, each chosen before it was run; a better statistic of the same facts is not excluded, but I have none to offer.
- I did not check the lab's proofs, its reported numbers or its compliance with the rules.
