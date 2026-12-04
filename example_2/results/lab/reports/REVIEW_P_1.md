# Review P (Proposer), round 1

Reviewed: `reports/FINAL_REPORT.md`, `operators/final/`, the organiser's run `organiser_runs/round_1/` (149 AP missed, 128 AT missed, 45 answers on no box; the lab's own count is the same).
There is no earlier round, so no reply to start from.

How I worked. I started from the 217 frames with their boxes and the organiser's answers drawn on them, then looked at every miss class and all 45 false answers as crops, and only then read the report and the lab's tables. Three helpers measured what I suspected from the images; I checked their tables and ran the smaller measurements myself. Scripts are in `reviews/P1_*.py`; their outputs and figures are in `/tmp/revP/` (regenerable; a list is at the end). Where a suspicion of mine failed, I say so in §2, so that the lab does not spend a round on it.

One sentence first. The lab's model describes *a candidate*: a ring of some radius whose evidence is compared with the frame's other rings. The images hold three things at a higher level that the model does not contain: **the same few physical objects seen again and again** (the errors are a dozen objects, several of them not circles), **a pattern** (the mines of a frame keep a distance from each other that is the frame's own unit of length), and **an annotator** (a box is a mine that a person saw on the visible image, and half of the lab's false answers are mines that person did not box).

---

## 1. What is in the images that the model does not contain, or has wrong

### 1.1 The 277 misses are about a dozen physical objects, and a quarter to a third of them are on bodies that are not circles

The lab reads its errors box by box and by class (§6). Within a session the box centres of all frames are one rigid layout (similarity fit, median residual 1.7 px; `reviews/P1_map_*.py`, `/tmp/revP/map/RESULTS.md`), so each box can be given the identity of a physical mine. Counted that way (`reviews/P1_sites_misses.py`; 254 of the 277 misses are in the 185 frames that register):

| physical mine (session, site in `/tmp/revP/map/map.png`) | what it is, to the eye | boxed | missed | cumulative share of misses |
|---|---|---|---|---|
| morning 10 | grey metal dome, dark in shadow, bright glint at the centre | 50 | 40 | 16% |
| noon 15 | pale round body with two bumps, two-lobed when small, on pale straw ("AP metal") | 27 | 27 | 26% |
| morning 6 | round plastic AT, concentric rings, dark fuze well | 45 | 23 | 35% |
| noon 1 | pale green **square**, laid as a diamond | 39 | 15 | 41% |
| morning 12 | dark teal **rectangle** in shadow, about 8 × 14 px | 15 | 13 | 46% |
| noon 4 | pale green **rectangle**, about 2 : 1 | 39 | 11 | 51% |
| morning 9 | sand **square** AT with a star top | 51 | 10 | 55% |
| noon 3 | pale disc | 39 | 10 | 59% |
| next six mines | — | | 42 | 75% |

Figures: `/tmp/revP/site_sheets.png` (these eight mines, nine views each, visible and thermal) and `/tmp/revP/site_sheets2.png` (the next fourteen); `python3 reviews/P1_site_sheets.py [next]`.

What the sheets show that the report does not:

- **Three mines carry 35% of the misses, eight carry 59%, fourteen carry 75%.** The error list is a list of objects, each available in 15 to 50 views at every height. That is a much better instrument than 322 tiles: for each object one can see at which size it stops being found and what it then looks like.
- **Every one of these objects is found when it is large and missed when it is small.** Morning 10 is found at 35–40 px (f0001, f0072) and in a few smaller views (f0019), and missed in 40 views of 50, nearly all between 12 and 26 px (f0031, f0038, f0046, f0052, f0058, f0065). Morning 6 is found at 26–42 px (f0008, f0016, f0030) and mostly missed at 12–22 px (f0041, f0046, f0053, f0070). Noon 1 is found at 10–17 px and missed at 5–6 px. The lab says this of "dots" (§5.2); it is true of every body, anti-tank ones included, and it means the statistic, not the object, sets the limit: a person sees morning 10 at 12 px without effort (f0052: a dark disc with a white point in its middle).
- **A quarter to a third of the misses are on bodies whose outline is not a circle.** Among the twenty mines with most misses, by eye: square 29 misses (noon 1, morning 9, afternoon 1), rectangle 24 (morning 12, noon 4), irregular bright blob 5 (afternoon 20): 58 of 254; with the body that reads as two lobes when small (noon 15, 27 misses), 85. The report estimates "about 20 squares, 12–18 small rectangles" (§6.2 d) and treats them as a side issue; M1 ("a closed circular rim") is wrong for at least six of the roughly sixty physical mines of the dev data, and those six are seen in about 160 boxes.
- **Morning 10**, the largest single item (40 misses, the lab's §6.2 a), is in three views out of four the first or second most radially symmetric place of its frame, by a measure that does not depend on contrast (P4 below). The cause the lab names (its rim's rank in a two-phase frame) is right, and a statistic that does not rank by energy does not suffer from it.
- **Morning 12** is a clean example of what the two-sided thermal contrast was built for and does not get: a dark rectangle in the visible image and a *colder* rectangle of the same shape in the thermal one (f0016, f0019, f0030, f0031, f0057), missed 13 times out of 15.
- **Noon 15** is never found. In about half of its views the thermal image shows a round black hole, the coldest thing in the frame and 1.4–1.7 times wider than the box (f0077, f0112, f0124, f0141; also f0107, f0109, f0140; `/tmp/revP/thermal/cold_discs.png`). Measured at its own size and place it is among the 20 strongest thermal blobs of the frame in three of four examples; measured the lab's way (disc of the box's radius at the box's centre) it has |z| of 1.8–3.5 and rank 300–1000 (`/tmp/revP/thermal/RESULTS.md`). This is where "metal reflects the cold sky" of `PROBLEM.md` is in the images, and the operator does not read it.

### 1.2 The mines of a frame are a pattern with its own unit of length; the model uses little of it

M5 says mines are "closer to other mines than a random point". The images say much more. In the frame's own unit d₀ (the median distance from a mine to its nearest neighbour), the nearest-neighbour distance of a mine is nearly a constant:

| ρ = nearest-neighbour distance / d₀ | 1% | 5% | 25% | 50% | 75% | 95% | 99% |
|---|---|---|---|---|---|---|---|
| box centres, frames with ≥ 4 boxes (1,715 boxes) | 0.51 | 0.67 | 0.90 | 1.00 | 1.10 | 1.36 | 1.73 |
| operator's answers on a box, d₀ from its own answers (1,434) | — | 0.71 | 0.92 | 1.00 | 1.09 | 1.41 | 1.84 |
| **missed** targets, distance to the nearest answer (241) | — | 0.55 | 0.74 | 0.88 | 1.16 | 1.39 | 1.56 |
| false answers that are not on a mine (14) | — | 0.69 | 1.12 | 1.53 | 1.93 | 3.34 | 4.77 |

(`reviews/P1_spacing_boxes.py`, `reviews/P1_spacing.py`.) Look at f0048, f0051, f0138, f0206 (`/tmp/revP/panels/`): the mines stand in a strip some 6–9 m long and 2–4 m wide, about one metre apart; nobody laid two mines closer than half that distance, and nobody left a mine alone. Two consequences:

1. **Nearly every missed mine lies in a thin band around the mines already answered**: between 0.55 d₀ and 1.6 d₀ of an answer for 94% of them (5% are closer, under 1% farther). That band is a small part of the frame.
2. The model turns this into u_S = −ln p_S and then multiplies it by (1 − a_S) with a_S ≈ 0.61–0.70 fitted (§4.6, §5.3). With the report's medians, a candidate in a band that covers 15% of the frame (u_S ≈ 1.9) gets ln a_S + (1 − a_S) u_S ≈ −0.43 + 0.35 × 1.9 ≈ +0.2 nats (my calculation from §4.6 and §5.3, not a measurement). The Lehmann form is the wrong likelihood here: a position has a density under each hypothesis, and the ratio of the two densities is the evidence, in full.

I measured the first step of the right form on the lab's own objects (`work/tables/cands_final3.pkl`), changing nothing else (`reviews/P1_context_lr.py`). d₀ = median nearest-neighbour distance of the answered objects; Ω = the part of the frame between 0.55 d₀ and 1.6 d₀ of an answer; every unanswered object in Ω gets L + ln(|frame|/|Ω|) (median +1.3 nats), every unanswered object outside Ω stays unanswered; one pass, frames with fewer than four answers untouched:

| | AP missed | AT missed | answers on no box |
|---|---|---|---|
| lab operator | 149 | 128 | 45 |
| with the band prior, one pass | 124 | 83 | 73 |
| morning | 23 → 23 | 91 → 59 | 24 → 37 |
| noon | 82 → 67 | 9 → 3 | 7 → 10 |
| afternoon | 44 → 34 | 28 → 21 | 14 → 26 |

70 more targets found for 28 more answers on no box, and of those 28, 11 (of the 27 in registered frames) sit on a physical mine that has no box in that frame (`reviews/P1_context_lr_fa.py`; see 1.3). The lab's whole context step is worth 12 errors (§5.4). Two cautions: the band's limits are quantiles I read from these same frames (they are parameters of the layout, to be estimated from the boxes, table above, not from the operator's behaviour), and this is a single pass on frozen objects, not an operator.

### 1.3 A box is a mine that a person saw on the visible image; the model has no annotator

`PROBLEM.md` says it: "the boxes are where the annotators saw one". The session layouts make it measurable, because they tell where each mine is in every frame, boxed or not. A mine site that is inside the frame has a box in this share of frames (`/tmp/revP/map/visibility.txt`; sites boxed in at least two frames):

| | AT size 12–16 px | 16–22 | 22–30 | ≥ 30 | all |
|---|---|---|---|---|---|
| morning, AP | 0/61 | 2/82 | 16/63 | 11/17 | 13% |
| noon, AP | 37% | 62% | 74% | 71% | 62% |
| afternoon, AP (under 12 px: 20%) | 50% | 60% | 88% | 100% | 56% |
| noon, AT | 100% | 100% | 100% | 100% | 100% |
| morning, AT | 82% | 88% | 88% | 75% | 86% |

In all, 842 times a mine is inside a registered frame without a box. So:

- **22 of the operator's 41 false answers in registered frames are on a physical mine that has no box in that frame** (`/tmp/revP/map/false_answers_vs_map.csv`); the report estimates 14 of 45 by eye (§6.3). The same mine is answered again and again: morning site 16, a small metal AP mine boxed in 4 of the 49 frames that show it, gives six of them (f0006, f0026, f0032, f0058, f0071, f0072; score up to 11); morning site 5 is an anti-tank mine with no box in f0066–f0070 and answered in four of them.
- **Answers made by the thermal image alone are where the false ones are** (`reviews/P1_onesensor.py`, on the lab's candidate table):

| answers of the operator | answers | on a box | on no box |
|---|---|---|---|
| visible evidence u_V ≥ 6 | 1,369 | 1,349 | 20 (1%) |
| u_V < 4 and u_Th ≥ 6 ("thermal-made") | 82 | 62 | 20 (24%) |
| u_V < 4, morning | 71 | 61 | 10 |
| u_V < 4, noon and afternoon | 13 | 3 | 10 |

  In the morning the thermal image finds mines a person also boxed (61 against 10). At noon and in the afternoon an answer without visible evidence is false three times in four: the hole with a hot spot (f0160–f0163, u_V = 0), hot patches (f0197, f0213). The annotators drew on the visible image; what only the thermal image shows is, for the count, not a target.
- This bears on the lab's own next step. The zero-inflated mixture (§7, §10.7) lowers the price of a one-sensor answer for both sensors alike. The table says the two sensors are not alike with respect to the *targets*: an answer the visible image makes alone is right 98% of the time, one the thermal image makes alone 76%, and 23% outside the morning.
- The report calls the unboxed mines "out of reach of any operator … unless it learns the annotators' habits" (§6.3). The habit is not arbitrary: it follows size and session as a detection threshold does (table above: from 0% to 65% with size in the morning, from 37% to 74% at noon). That is a law one can write and estimate, and the session layouts give 842 examples of "mine there, no box" to estimate it from.

### 1.4 The operator's objects have no size, and the frame has no scale

The radius of the lab's confident objects (L ≥ 2) is not the size of the mines: twice the 75th percentile of those radii, plus the 4 px of box margin, over the frame's median anti-tank box size, has median 1.58 and runs from 1.15 to 2.14 (5–95%); it is within a factor 1.25 of the truth in 11% of the frames (`reviews/P1_scale_from_answers.py`). The ring that wins is often a shadow line or an outer ring, not the body's edge. So the operator cannot say how large the thing it found is, cannot say that two of its answers are the same kind of object, and cannot use what `PROBLEM.md` gives it for nothing: anti-tank bodies are all about 30 cm, so in one frame they all have the same radius within ±20% (the lab's own `data_facts.txt`), and the frames sit at a few heights (box sizes cluster near 42–46, 24–28, 15–19 and 11–14 px, with a tail down to 6 px: `/tmp/revP/map/scale.txt`). The four bands of §4.4, each a factor 1.6 wide, with a prior π_b per band, are the only place where the frame's scale enters.

### 1.5 For small mines the thermal evidence is looked for in a window smaller than the registration error

The thermal blob of a target sits a median 4.5 px from the box centre (per-frame median; 90th percentile 8.5 px), and the lab reads the thermal evidence within r_b/3 of the visible candidate: 1.7 px for a 5 px mine. For large mines this does not matter, because a disc of 15 px tolerates a shift of 5 (a helper found the lab's geometry as good as a free search there). For small ones it does: for the missed AP plastic mines at noon, the share with a thermal blob among the 20 strongest of the frame is 2% in the lab's geometry and 24% when the blob is taken at its own size within 12 px (`/tmp/revP/thermal/tables.md`, rows `tau_lab` and `s_wide`). In f0151 and f0205 (`/tmp/revP/z_f0151.png`, `z_f0205.png`) the round hot blobs of the mines sit 8–10 px up and to the left of the boxes, at 15 m, where an AP mine is 6–10 px wide.

### 1.6 Smaller things

- **Motion blur.** f0194 and f0197 are smeared horizontally by several pixels (`/tmp/revP/z_f0194.png`): the mines are white streaks 9 × 4 px. A statistic made of orientations on a ring has nothing to hold there; these two frames are 8 of the afternoon's 28 anti-tank misses. The mines of f0194–f0197 (6–10 px, above 20 m) are the brightest compact things of their frames: a plain extremal-region ranking puts them at ranks 1–8 (`/tmp/revP/region/RESULTS.md`).
- **The sun.** In a morning frame all hot crescents open the same way (f0021, f0072: `/tmp/revP/z_f0021.png`) and in an afternoon frame all bodies carry their dark shadow line on the same side (f0205). The direction is one number per frame, estimable from the confident mines; the model's B2 (isotropy) and its unsigned ring forget it.

---

## 2. What I expected and the frames refused

These cost a helper each; the lab can skip them.

1. **One layout for the whole field.** I expected the January sessions to share the mine positions, which would have made a field map a parameter of the model. They do not: each pair of session layouts matches on 5–6 of 18–19 sites, with or without a reflection, exactly what random point sets of the same spacing give (`reviews/P1_map_s1_null.py`, `P1_map_reflect.py`). The mines were laid again for each session. A map built in January says nothing about May, and the operator, which sees one frame in a fresh process, cannot build one. What survives is 1.2 (the spacing law, which holds in all three sessions) and the use of the session layouts as an instrument of the lab (1.1, 1.3).
2. **A regular lattice.** Only the noon layout is close to three lanes; spacing along the strip has a coefficient of variation of 0.5–0.9. The regularity is in the nearest-neighbour distance, not in rows.
3. **The thermal scalar.** I suspected τ = R + G + … of being a poor inverse of the palette at the cold end. It is not: against an independently fitted palette curve its rank correlation is 0.99 in the morning and afternoon and 0.95–0.97 at noon, and blob contrasts computed on τ are no weaker than on the fitted scalar (`/tmp/revP/thermal/palette.png`, `palette_stats.txt`). Item 5 of the lab's §10 is not where the errors are. (The afternoon rendering is indeed a different curve, and six noon frames fit no single curve.)
4. **The thermal footprint as an object of its own size, in general.** Over all targets a free search in size and place does no better than the lab's disc at the box centre (share of targets with one of the frame's ten strongest thermal blobs: 0.38 against 0.42). It matters for small mines (1.5) and for the cold disc of noon 15 (1.1) only. The morning plastic AT mines the operator misses have a top-20 thermal blob in 83–85% of cases *in the lab's own geometry too* (its u_Th there has median 5.7 nats): they are lost by the visible statistic (u_V median 0.9) and the charge ln a_V, not by the thermal one. And the morning metal dome (morning 10) has no usable thermal signature (18% top-20).
5. **A common thermal–visible shift per frame.** It exists in runs of morning frames (spread 1–2.5 px around shifts of 3–8 px, e.g. f0043: (−8, −5) px) and as a steady leftward 5 px in the afternoon, but not at noon, and a cross-correlation estimator recovers it only in the afternoon (`/tmp/revP/thermal/offsets_s_wide.txt`). The lab's `shift10` result (no gain) stands; the remedy is a wider window for small mines, not a registration step.
6. **Level-set regions (component tree) as the missing cue.** A ranking of compact extremal regions of luminance and whitened colour, fixed before looking at targets, puts the lab's found targets at median rank 11 and its missed ones at median rank 50 of about 7,700 regions per frame; adding the top region of each frame to the lab's answer buys one miss for three to four false answers. The dark discs of the frosty morning leak into the shadows. It is good only for the bright blobs of 1.6 and for AP mines at noon and in the afternoon (54% of the missed in the top 20 once log-luminance, which ranks the gaps between blades first, is left out — a change made after seeing the result). `/tmp/revP/region/RESULTS.md`.
7. **Smooth tops.** The lab's refutation (§2.3) holds except where it is not needed: fine-scale variance inside the box is below the frame's 1st percentile for 59% of boxes of 30 px and more, and *above* the 99th for boxes under 12 px (`reviews/P1_flat.py`). A small mine is one of the most contrasted spots of its frame, not a quiet one.

---

## 3. What I would do differently, the boldest first

### P1. Make the frame, not the candidate, the unit of the model: a marked point process

*What.* Replace steps (4)–(6) (mixture on exchangeable candidates, one context update, object rule) by one model of the configuration X = {(xᵢ, rᵢ, shapeᵢ)} of a frame, with density

 p(X) ∝ ∏ᵢ [data likelihood ratio of object i] · ∏ᵢ g(ρᵢ) · 1[no two bodies overlap] · h(radii | frame scale),

where ρᵢ is the nearest-neighbour distance in units of the configuration's own d₀, g is the law of the table in 1.2 against the law of a uniform point (a hard core below 0.5 d₀, a mode at d₀, almost nothing beyond 1.7 d₀), and h says that the anti-tank bodies of one frame share one radius. Maximise by adding and removing objects until no change raises the density (births in the band Ω first; the "multiple births and deaths" of object processes, or plain greedy passes). The answer is the configuration; the score of an object is the log-density lost by removing it.

*Why it should work, in the images.* (i) Table 1.2: a missed mine is 0.55–1.6 d₀ from an answered one in 94% of cases, and the one-pass, promote-only version already moves the count from 149/128/45 to 124/83/73. An iterated version adds what one pass cannot: a mine found in the band extends the band (f0051, f0048: the strip is found from one end to the other), and an answer left alone far from every other pays for it (half of the false answers that are not mines have ρ > 1.6, against 2.6% of the right ones; f0043: the trolley and the person at 22–24 mine sizes from the strip; f0197; f0176). (ii) The scale term turns the fact of 1.4 round: once four anti-tank bodies agree on a radius, a fifth object of that radius in the band is a mine at a much lower visible evidence than a ring of arbitrary radius anywhere, and an object 1.6 times too large is the shadow ring of a mine already answered. (iii) It is the lab's own M4 and M5 written as a density instead of as two afterthoughts, and it removes two things the report apologises for: the exponent a_S that discounts the context, and the object rule of §4.7 with its link level.

*What it costs.* Frames with fewer than four answers have no pattern to read (32 of the 217): there the model must fall back on the data term, as now. The interaction law is estimated on January layouts; all three sessions, laid separately, agree on it, which is the only evidence one can have that May will.

### P2. Model the annotator: answer "mine that a person saw", and score the lab against the mines that are there

*What.* (a) Build the session layouts as a lab instrument (not in the operator): `reviews/P1_map_*.py` does it from the boxes alone in a few minutes and gives, for every frame, where every mine of the session is. (b) Estimate from them the law P(box | mine in view) as a function of things the operator measures in the frame: the body's size in pixels, its visible contrast against the ground in the frame's units, whether it lies in shadow. (c) Decide on P(mine) · P(seen | mine), and say in the report which of the two factors each remaining error belongs to. (d) Make the thermal evidence asymmetric in the model: it raises the probability that an object *seen in the visible image* is a mine; it does not by itself make a target, except where the visible image is degraded and the annotators demonstrably used the thermal one (to be read from the data: the morning's 61 against 10).

*Why.* Table 1.3. In the morning an AP mine above 5 m has a box 2 times in 143; the operator's strongest false answers of the morning (f0071: score 11.3; f0066–f0068: 5.4–7.1) are mines answered correctly as mines. No amount of work on the detector removes them; a visibility factor does, and it is the honest answer to "where a mine is not found, say why the images do not show it". It also protects the lab from its own plan: every improvement of the detector on small mines will, in the morning, produce answers on real, unboxed mines (11 of the 27 new false answers of the band prior are of that kind).

*Risk.* May mornings have no frost; the law must be written in contrast and size, not in "morning". If it cannot be made to transfer, (a) and the bookkeeping of (c) are still worth having: they tell the lab that its false-answer count has a floor near 22, and which 22.

### P3. A closed outline of any convex shape, found by optimisation, in place of the circle

*What.* For each centre, in polar coordinates (φ, r), find the closed curve r(φ) that maximises the sum of the edge and line evidence whose normal agrees with the curve's own normal, under a bound on |dr/dφ| (dynamic programming on the cylinder, one pass per centre on a coarse grid of centres, refined at the best ones). A circle is r = constant; a square, a rectangle at any angle, the two-lobed body and a disc cut by the frame border are other admissible curves. The statistic is the lab's own (mean rim surprise, Prop. 5) evaluated on the best curve, with the frame's null law obtained as now from the frame's peaks. The curve gives the body's extent, hence its size (1.4), its shape (elongation, corners), and a clean interior and exterior for the contrast statistics.

*Why.* 1.1: 58 of the 254 identified misses are on six square, rectangular or irregular bodies (85 with the two-lobed noon 15), each plain to the eye (noon 4 in f0125–f0151: a bright 5 × 10 px bar; morning 12 in f0019: a dark rectangle with straight sides; noon 1: a diamond). The lab's square statistic failed because a square template at fixed orientations responds to any straight grass edge on one side (§6.2 d, §7); a closed curve must be supported all the way round, which is the property the lab already identified as missing ("requires the four sides jointly", §10.3), without committing to four sides. The frame border becomes a segment of the curve with no evidence instead of a broken ring (23 misses, §6.2 e).

*Risk.* More freedom fits more clutter: the null law of the best-curve statistic is heavier than that of a fixed ring, and the gain exists only if the mines gain more than the tufts. That is a measurement the lab's calibration machinery makes in an afternoon.

### P4. Design against the objects, one by one, at the size where each is lost

*What.* With the layouts of P2 (a), make for each of the twenty mines of 1.1 the curve "evidence against size in pixels" from its 15–50 views, and next to it the same curve for the frame's strongest background object. Where the two cross is where that mine is lost; what the mine still shows at that size is what the statistic should measure. Two cases I would start with:

- *Morning 10 (40 misses), the metal dome.* At 12–26 px it is a dark disc with one bright point at its centre and a thin bright rim, in a frame whose gradient energies are ruled by frost against shadow. Its three parts are concentric, and concentricity does not depend on contrast. So I ranked, not the rim's energy within the frame (the lab's w), but the share of the local variance that the radial mean profile explains: S(x, R) = (variance of the ring means over rings of 1 px) / (variance inside the disc of radius R + a noise floor of 2 grey levels), summed over the three colour channels. It is 1 for any radially symmetric body whatever its contrast, and low for a patch of shadow and straw. Measured on all anti-tank targets, with R taken from the frame's scale (0.8, 1, 1.25 times the anti-tank radius, **given from the boxes**: this is a measurement of the cue, not an operator), rank of the target among the frame's local maxima of S, about 1,100 per frame (`reviews/P1_radial.py`, `/tmp/revP/radial_rows.pkl`):

  | anti-tank targets | n | among the frame's 5 strongest | 10 strongest | 20 strongest | median rank |
  |---|---|---|---|---|---|
  | morning metal, **missed** by the operator | 50 | 74% | 80% | 80% | 2 |
  | morning metal, found | 49 | 24% | 24% | 24% | 419 |
  | morning plastic, missed | 41 | 5% | 5% | 5% | 309 |
  | morning plastic, found | 439 | 17% | 25% | 32% | 60 |
  | noon plastic, found | 421 | 60% | 72% | 80% | 4 |
  | afternoon plastic, found | 243 | 51% | 67% | 73% | 5 |
  | all missed anti-tank targets | 110 | 35% | 38% | 40% | 61 |

  The lab's largest single class of misses is the first or second most radially symmetric place of its frame three times in four. The cue is narrow, and I say so: it does nothing for the morning plastic mines the operator misses, and it is not clean alone, since of the five strongest maxima of a morning frame only 34% are in a box (45% of the three strongest; `reviews/P1_radial_top.py`): frosty tufts are rosettes and compete. The views of the metal mines that the operator does find rank low here (they are the large views, and presumably the other metal mine, morning 11, whose top is not symmetric), so the two statistics complement each other rather than repeat each other. It is one more evidence for the frame-level model of P1 (a symmetric object of the frame's anti-tank radius, in the band), not an answer by itself. It also needs the frame's scale, which the operator does not have today (1.4).
- *Noon 15 (27 misses), the pale two-lobed body with the cold hole.* Visible evidence is weak by nature (pale on pale); the thermal object is large, round, cold and off-centre. It needs the thermal blob taken at its own size and place (1.5) and a model in which a strong, round, *cold* thermal object next to a weak visible one is a metal body — the physics `PROBLEM.md` gives — rather than "u_Th in the band of the visible radius".

*Why.* The per-object table is the shortest description of what remains: fourteen objects for three quarters of the misses. A statistic that recovers one of them at one more octave of size recovers twenty to forty boxes at once, and the views tell beforehand whether it can.

### P5. Smaller, cheap

1. Read the thermal evidence of a candidate within a fixed distance of about 12 px (the 90th percentile of the measured shift is 8.5 px) and at the thermal blob's own radius when the visible radius is under about 6 px (1.5).
2. For frames whose anti-tank bodies are under about 10 px, and for blurred frames (a frame whose gradient energy is much lower along one axis than the other: f0194, f0197), add the brightness extremum of a compact region as a visible evidence; there it ranks the mines first (1.6). Not elsewhere (§2.6).
3. Estimate the sun's direction per frame from the confident mines (the side of the hot crescent, the side of the shadow line) and use the signed first harmonic on the ring as evidence for the others: a raised body has its shadow away from the sun, a hole towards it, which is the "top surface" the report says it cannot measure (§6.3). I have not measured this one; f0021, f0072 and f0205 are where to look first.

---

## 4. Files

Scripts (all in `reviews/`): `P1_panel.py`, `P1_crops.py`, `P1_overview.py` (frames, crops); `P1_map_*.py` (session layouts, visibility, value against the errors; helper); `P1_sites_misses.py`, `P1_site_sheets.py` (errors per physical mine); `P1_spacing.py`, `P1_spacing_boxes.py`, `P1_context_lr.py`, `P1_context_lr_fa.py` (spacing law and band prior); `P1_onesensor.py` (answers by sensor); `P1_scale_from_answers.py`; `P1_thermal_*.py` (palette, blobs, shifts; helper); `P1_region_*.py` (extremal regions; helper); `P1_flat.py`; `P1_radial.py`, `P1_radial_top.py` (radial symmetry).

Outputs (in `/tmp/revP/`, regenerable): `panels/f*.png` (all frames with boxes and answers), `m_*.png`, `fa.png` (misses and false answers as crops), `site_sheets*.png`, `z_*.png`; `map/RESULTS.md`, `map/map.png`, `map/maps.pkl`, `map/visibility.txt`, `map/false_answers_vs_map.csv`; `thermal/RESULTS.md`, `thermal/tables.md`; `region/RESULTS.md`.

Limits of this review. The numbers of 1.2 and 1.3 rest on the lab's candidate table of run `final_r1d` and on layouts built from the boxes; shapes in 1.1 were judged by eye on the sheets; the gains quoted for the band prior are on the 217 development frames, with limits read from those frames. I did not check the lab's proofs, its reported numbers or its compliance with the rules.
