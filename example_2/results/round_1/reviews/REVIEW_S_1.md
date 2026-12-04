# Review S (domain specialist), round 1

Scope: the lab's model of the images and of what is sought, read as someone from humanitarian demining and the
remote sensing of mines would read it. Proofs, numbers and rules are left to the other referees. I started from the
organiser's run (`organiser_runs/round_1/`: 149 AP missed, 128 AT missed, 45 answers on no box) and did not re-run
the delivered operator except for one check (§2.4). This is round 1: there is no earlier reply to start from.

Everything below was measured on the 217 January frames by scripts in `reviews/S1_*.py` (list in §6). The gains I
quote are **diagnoses on the same frames**, not validated rules. One caution applies to every class-by-session
number, mine and the lab's: the field holds 21 physical mines, so a cell such as "metal AT, morning" is two objects
seen fifty times, not fifty mines.

## 0. Summary

The report is honest about what it does not solve, and its two central choices are the ones the field would make:
every quantity relative to the frame, and no thermal sign or magnitude carried from one session to another (inert
simulants need not even follow the published crossover times of live mines). The display is close to linear with a
long hot tail, not histogram-equalised (§4 of this review), so its affine thermal model holds inside a frame.

Where the model departs from what the field knows, most consequential first:

1. **The layout.** The model says mines are "closer to other mines than a random point". The field lays mines at
   measured intervals, and these frames show it: equal spacing with a hard core. The operator's position evidence is
   built the other way round and adds about 0.2 nats to a missed mine that sits at the pattern's spacing from a
   found one, where the measured odds are sixty times those of the far field.
2. **The thermal statistic against the physics of metal and plastic.** Massive metal bodies are *cold* at noon,
   over an area larger than the body. The report reads this as "the thermal image shows nothing" and the operator
   gives these mines zero thermal evidence, although its own error catalogue writes "thermal cold disc".
3. **Which sensor can see which mine is physics, not chance**: size against the thermal camera's resolution, paint
   against the season's ground, mass against the hour. The mixture charges every mine for being silent in a sensor
   that could not have seen it. The report's cause for the morning metal AT misses (rim in shadow) is half right:
   the rim wholly in shadow is found, the rim crossed by the shadow's edge is not. In May the camouflaged types
   change.
4. **The two images are not registered to the precision the fusion assumes.** Real, frame by frame, larger than the
   evidence window for small mines in three noon and afternoon frames out of four, but I measured its cost and it
   is small (about 9 errors).
5. **Scale**: one height per frame fixes the admissible radii; four false alarms are objects too large to be a mine.

## 1. What the field knows that bears on these frames

Sources and provenance are in `reviews/S1_literature.md` (text of papers and manuals only; no dataset page opened).

- **Thermal sign and form by material** (Janssen et al. 1996, surface-laid mines over 24 h): apparent contrast of
  about ±5 K, lost only for minutes at crossover; metal bodies have the largest swing; *the top of a painted metal
  mine reads colder than its side all day* (emissivity ≈ 0.9 plus cold sky on a horizontal top), a plastic top reads
  warmer than its side by day, and *the top-to-side contrast of one mine is as large as the mine-to-ground
  contrast*. So the expected signature is a disc for plastic, a rim or a cold top for metal, and never the same
  sign for all types at one hour.
- **Thermal mass.** A steel AT mine or a cast bounding mine lags the ground by hours; dry thatch has almost no
  inertia and heats in minutes. At a January noon the straw is the hot phase and the heavy bodies are the cold one.
- **Pixels on target.** The thermal camera has 336 × 256 detectors over 45°: 1.25 / 2.5 / 3.75 / 5 cm per native
  pixel at 5 / 10 / 15 / 20 m. An AP mine of 6–12 cm spans 1.2–2.4 native pixels at 20 m, under the blur. Survey
  practice (NPA trials in Bosnia, Johnson criteria: 1.5 resolution elements to detect, 3 to classify, 6 to
  recognise) found 7–15 cm items invisible in thermal at 15 m with a comparable ground sample.
- **How analysts decide.** By regular outline and size at the known ground sample, by unnatural uniform colour, and
  by **repetition: the same kind of object at regular spacing**. Below classification resolution the decision
  rests on context, not on the object.
- **Paint is camouflage for a ground.** Sand and tan bodies are made for dry ground, olive and green for
  vegetation. Which types blend is a property of the season.
- **Sun.** At 39° N the sun stands at 12–20° in mid-morning and 29.5° at noon in mid-January, 32–43° and 69° in
  mid-May: shadows of 1.8–4.7 object heights in January, 0.38 at a May noon.

## 2. Findings

### 2.1 The layout: a spacing law, not "nearness" (M5, §4.6)

*What the report says.* M5: a mine is closer to other mines than a random point is. The evidence u_S is minus the
logarithm of the frame area lying nearer to the confident objects than the candidate does; it is largest for the
candidates nearest to a confident object. Its fitted weight is weak (a_S ≈ 0.6–0.7) and it is worth 12 errors.

*What the frames show* (`reviews/S1_results_C.md`; s = median AT box size of the frame):

| | measured | random points |
|---|---|---|
| nearest-neighbour distance, 5 / 50 / 95% | 1.65 / 3.13 / 4.55 s | — |
| spread of nearest-neighbour distances within a frame (coefficient of variation, median) | 0.15 | 0.52 |
| pair density relative to random, at 0–0.5 s / 0.5–1 s / 1–1.5 s / 3–3.5 s | 0.00 / 0.06 / 0.33 / 4.9 | 1 |
| grid orientation (frames beyond their random 95th percentile) | 7.6% | 5% |
| part of the frame the mines occupy (hull area, median) | 5–28% by height | — |

So the mines sit about one metre apart, almost equally spaced, almost never closer than 1.4 s (1st percentile),
and not on an oriented grid. AP mines occupy slots of the same layout; classes are not grouped.

*Why the operator's evidence misses it.* Among the operator's own sub-threshold objects (score −8 to 0), the odds
of being on a not-yet-found mine, by distance to the nearest answered object:

| distance / s | 0–1 | 1–2 | 2–3 | 3–4 | 4–6 | 6–10 | > 10 |
|---|---|---|---|---|---|---|---|
| on a mine / not | 0 / 2,723 | 21 / 11,984 | 119 / 10,016 | 61 / 7,318 | 46 / 12,268 | 3 / 18,524 | 8 / 28,775 |
| odds | 0 | 0.002 | 0.012 | 0.008 | 0.004 | 0.0002 | 0.0003 |

The law is not monotone: zero inside the hard core, a peak at 2–3 s, then a fall of a factor 60 (four nats). u_S
rewards most the wrong end, the hard core, where there is never a second mine. And it is weak where it should be
strong: 227 of the 277 missed mines lie 1.5–4.5 s from an answered object; their u_S has median 1.8 nats
(`work/tables/errors_final3.tsv`), which at the fitted weight (ln a_S + (1 − a_S)·u_S with a_S ≈ 0.65) adds about
+0.2 nats to their log-odds.

*On images.* f0125 (noon, `python reviews/S1_view.py f0125 2`): the four missed AP dots (boxes 0, 2, 3, 5) lie
1.5, 2.6, 1.6 and 2.4 s from found mines, in the gaps between four found AT mines; to the eye they are dots like
other dots, and their place is what marks them. The counter-case is f0206 (afternoon, 16 boxes): the four missed
mines at the top right (y,x ≈ 36,454; 68,497; 95,460; 116,496) are 2.4–3.0 s from each other but 4.1–6.8 s from
the nearest found mine. A single step from the confident objects does not reach such a group; the pattern has to be
grown outwards, and the lab's experience with the refitted context (§4.6) says that growth needs care. Of the
lab's false alarms, the "mines without a box" (f0006, f0071, f0072, f0216) lie 2.5–3.5 s from the nearest box, in
slots, while the pale stone (f0096, f0097) lies 5.3 s away, beyond the 95th percentile of the spacing
(`/tmp/S1/C_false_alarms.tsv`). The layout tells this stone from the unboxed mines; the rim does not.

*How much.* 258 of the 277 missed mines were candidates of the operator; 95 were within 2 log-odds of the
threshold. A crude rule (answer also the objects with score ≥ −1 whose distance to the nearest answer is 1.2–4.5 s
and that are not within 1 s of a stronger one) changes 149 / 128 / 45 to 130 / 97 / 61 when s is replaced by the
median nearest-neighbour distance of the frame's own answers divided by 3.1, that is with a gate of 0.4–1.45 times
the frame's own spacing and no box used. Twelve settings were tried and only the level −1 helps; it is a
diagnosis. A likelihood should do better than a gate; I did not build one.

*A caution from the field.* Metre-spaced regularity belongs to a test plot. Doctrinal rows are 4–6 m apart along
the row; scattered mines have no pattern. The evidence must therefore be estimated in the frame and vanish when the
frame's confident objects show no regular spacing. It must not import "3.1 s".

*It is probably how the boxes were drawn.* The report suspects that the annotators boxed dots "helped by knowing
where the mines lie". The dots are below classification resolution (§1), so position is the likely way.

### 2.2 The thermal statistic against the physics of metal and plastic (M3, §1, §4.3)

*What the report says.* §6.2 (b): "the thermal image shows nothing for 81% of noon AP metal"; §1: noon is "where
targets show least". The statistic is |disc(r) − annulus(1.3r–2r)| plus a rim-orientation term, at the radius of the visible
candidate, on a scalar R + G + B·clip(…).

*What the frames show.* Signed radial profile of the thermal image around each box, in units of the frame's robust
spread, relative to the ring at 3–4 r (median; `reviews/S1_results_A.md`, figure `/tmp/S1/A_profiles.png`):

| class, session | n | 0–0.5 r | 0.5–0.9 r | 0.9–1.3 r | 1.3–2 r | 2–3 r |
|---|---|---|---|---|---|---|
| AT plastic, morning | 459 | +2.90 | +1.91 | +0.30 | +0.06 | −0.03 |
| AT metal, morning | 92 | +0.82 | +1.04 | +0.16 | +0.06 | −0.05 |
| AP plastic, morning | 24 | −0.68 | −0.21 | −0.05 | +0.01 | +0.05 |
| AT metal, noon | 52 | −1.86 | −1.02 | −0.47 | +0.05 | 0.00 |
| **AP metal, noon** | 54 | **−1.52** | **−1.41** | **−1.17** | **−0.80** | −0.21 |
| AT plastic, noon | 393 | −0.26 | +0.05 | −0.20 | −0.13 | −0.07 |
| AT plastic, afternoon | 253 | +1.75 | +1.33 | +0.83 | +0.33 | +0.09 |

This is the textbook pattern: plastic shells hot after sunrise, heavy metal bodies cold at noon, plastic AT at
crossover at noon (its quartiles straddle zero), everything warm again later. The metal AP mine at noon is not
"nothing": three quarters of them are colder than their surround by more than half the frame's spread, and the cold
reaches twice the body's radius (body, cooled thatch around it and the camera's blur).

*On images.* f0077 box 8 and f0107 box 8 (noon, metal AP, a disc with three plugs seen from above): the blackest
spot of the thermal neighbourhood is centred on the mine, with a cool halo
(`python reviews/S1_crop.py out.png f0077:m8:x:40 f0107:m8:x:40`). The operator gave f0077 box 8 u_V = 6.2 and
u_Th = 0.45 nats, log-odds −3.2. The lab's own catalogue (`work/tables/error_catalogue.md`) writes "thermal cold
disc" for about fifteen of these misses and files them as "clear". Read at the box centre with the operator's own
window and band, **none** of the 55 noon metal AP boxes reaches 3 nats of thermal evidence, with or without
re-registration (`reviews/S1_results_D.md`, D2); the best candidates on the 33 missed ones have a median u_Th of 0.0,
and 20 of the 33 had u_V ≥ 6.

*Why the statistic is blind there.* Four reasons, each from the physics:

- **Extent.** With a cold area out to 2 r, the disc and its own annulus are both cold and their difference is
  small. A contrast of the disc of radius 2 r against 2.6–4 r is significant on the cold side (p < 0.01 in the
  frame's own field) for 45% of the missed noon metal AP mines, against 18% for the disc against its own annulus
  (the operator's geometry) and about 1% at random places.
- **Sign.** At noon the clutter is one-sided: sunlit straw tips can only be hotter than the mat (the display's
  histogram has a long hot tail and no cold one; §4 of this review). Taking the absolute value ranks a cold disc among hot tufts,
  where it is ordinary, instead of among cold places, where it is nearly alone.
- **The scalar.** Along the palette, the lab's scalar advances at 0.44–0.76 of its mean rate over the cold two
  thirds (black–purple–red) and at 1.2–2.0 over the hot third (red–yellow–white) (`S1_results_A.md`, A0): a cold
  departure counts two to four times less than a hot one of the same length on the palette. The blue channel
  carries the cold end and the scalar leaves it out there.
- **One weight for all mines.** See 2.3.

*The metal AT mine in the morning.* By eye, in the low frames, it shows a thin warm ring with a cool centre,
concentric with the visible body: f0030 box 12 (`S1_crop.py out.png f0030:m12:x:40`), and the lab's tiles M011,
M015, M018, M026, M029, M090, M092, M095. That is Janssen's cold metal top and warm side. I could not confirm it in
aggregate: the median profile has the centre only slightly below the 0.5–0.9 r ring (0.82 against 1.04), and a
coarse ring-minus-both-sides contrast is significant for 10% of these boxes (2% of the missed ones). The found and
the missed metal AT mines of the morning differ by thermal evidence (median u_Th 7.1 against 0.1) at nearly equal
visible evidence (6.6 against 4.5). I report the ring as an observation to be measured at the rim's own radius
after registration, not as a remedy.

*On the report's remark that its frames contradict the published account of January noon.* At noon 79% of the
metal AT boxes are significant by one of three signed contrasts, against 55–56% of the same class in the morning
and the afternoon. The low fitted weight of the thermal evidence at noon is partly made by the statistic.

### 2.3 Which sensor can see which mine (M6, §4.5, §6.2 a and c, §8.1)

*What the report says.* Each mine's evidence in sensor k is Exp(a_k) with one a_k per frame. A mine silent in one
sensor pays ln a_k ≈ −1 to −2 nats. The zero-inflated mixture, which removes this charge, was built, gained ten AT
mines, and was set aside because it lowers the price of a one-sensor answer.

*What the field knows.* Silence in one sensor is decided by three physical facts that can be read in the frame:

- **Size against thermal resolution.** Share of boxes with any significant thermal contrast: 35% for half-size
  under 6 px, 68% for 6–12 px, 78% above. The operator's thermal evidence on plastic AP mines at noon and in the
  afternoon, and on metal AP mines at noon, has median 0.0–0.1 nats *whether the mine is found or missed*
  (`S1_results_D.md`, D1): the found ones are found by the visible image alone, at 14–17 nats, and each has paid for
  a sensor that cannot resolve it.
- **Paint against the ground** (`reviews/S1_results_B.md`, B3; body colour against its surround in CIELAB):

  | body colour | n | found | median colour difference ΔE |
  |---|---|---|---|
  | yellow, pink/peach | 306 | 1.00 | 27–42 |
  | white / pale | 415 | 0.92 | 23 |
  | blue / teal AT | 96 | 0.98 | 30 |
  | green / olive AP plastic | 111 | 0.96 | 19 |
  | green / olive AT metal | 81 | 0.57 | 9.7 (lightness difference 0.6) |
  | sand / tan / grey AP | 143 | 0.41–0.48 | 7.5 |
  | dark AP | 4 | 0.00 | 15 |

  The mines missed in the visible image are the ones painted for this ground: sand and tan bodies on dry straw,
  and the olive steel AT body, whose lightness equals that of its ground. That is what the paint is for.
- **Mass against the hour** (2.2).

*The report's cause for the morning metal AT misses, made precise.* §6.2 (a) says the rim lies in shadow and ranks
low in a two-phase frame. The morning frames are indeed two-phase, all 75 of them and no other (`S1_results_B.md`,
B1). On the surround (1–2 r) the phase does not matter: mines are in shadow no more often than the ground is (0.33
against 0.32), and for sunlit surrounds the rim contrast of found and missed mines is the same. On the rim itself
(shadow share of the ring 1.0–1.4 r, `reviews/S1_E_rimphase.py`) it does matter, for two classes:

| shadow share of the ring | < 0.2 | 0.2–0.5 | 0.5–0.8 | > 0.8 |
|---|---|---|---|---|
| metal AT, recall (n) | 0.68 (28) | 0.45 (40) | 0.20 (20) | 0.73 (11) |
| plastic AP, recall (n) | 0.88 (8) | 0.30 (10) | 0.14 (7) | — |
| plastic AT, recall (n) | 0.92 (125) | 0.91 (253) | 0.92 (99) | 0.67 (3) |

So the two-phase ground is involved, as the lab says, but the failing case is not the rim that lies in shadow
(found at 0.73): it is the rim that the shadow's edge crosses. Ranking the rim within its phase (§10, item 1)
serves the first case; the second needs the edge of the shadow itself removed. The field's tool for that is the
physics of the light: a shadow edge is a change of illumination, not of material, and across it log-RGB steps by
one vector common to the frame (sun plus sky against sky alone), which the frame's two phases give. Plastic AT
mines are indifferent because the thermal image carries them (median u_Th 8.9 on the found ones). The metal AT mine has nothing else
to fall back on: a steel body near its crossover (median u_Th 0.1 on the missed), painted to the lightness of its
ground. What it keeps is a glossy dome with a highlight, the right size, and a place in the layout (23 of the
missed morning AT mines are within 1 log-odds of the threshold, 17 more within 2). With two metal AT mines in the
field, these 99 boxes are the same one or two objects among the same tufts; the table is an indication.

*May.* §8.1 says that by Proposition 1 the visible statistic "does not see" the ground turning green. The
proposition is about recolouring a frame; the season recolours the ground and leaves the mine. The 323 green or
olive boxes (18% of the targets, among them the AP plastic type found at 0.96) move towards the camouflaged side
and the 534 sand, tan and grey ones move out of it. I could not measure this: January has no foliage (the few green
pixels are dark blades, Lab ≈ 33, −7, 4, and against them only the dark bodies come closer than to the straw). It is
a forecast from what paint is for, and it means that a_V fitted as one number per frame will sit between two
populations.

### 2.4 Registration of the two images (§1, §4.4)

*What the report says.* Residual of a median 3.2 px; evidence window r_b/3 justified by it; a cross-correlation
shift measured at 320 errors and not adopted.

*What I measured.* The thermal content sits a frame-common vector away from the boxes: median 2.2 px in the
morning, 4.5 at noon, 5.1 in the afternoon (there about 5 px to the left), changing by 2–5 px between consecutive
frames and unrelated to height. It is a property of the rig and of the moment (two video streams sampled apart),
not a parallax law. The window is 1, 2, 3, 8 px for the four bands, so the offset exceeds the window of the frame's
AP band in 77% and 76% of noon and afternoon frames, and of its AT band in 43% and 62%. On images: f0188 box 7 and
f0185 box 5 (afternoon, faint rings the tone of the ground, half-size 6): the warm blob is centred on the left edge
of the box (`S1_crop.py out.png f0188:215:433:24 f0185:m5:x:40`).

*What it costs: little.* Re-running the lab's code with the thermal statistic translated (`reviews/S1_D_run.py`;
the unshifted re-run reproduces 149 / 128 / 45):

| variant | AP missed | AT missed | no box |
|---|---|---|---|
| delivered | 149 | 128 | 45 |
| shift taken from the boxes (diagnosis) | 147 | 112 | 56 |
| lab's cross-correlation shift | 149 | 120 | 51 |
| two-pass, no box: shift that best aligns the thermal statistic with the objects the visible image alone answers | 147 | 111 | 55 |
| no shift, thermal window widened to 6 px | 145 | 113 | 78 |

The lab's estimator is accurate when it fires (93% within 2 px) but its gate leaves 59% of frames unshifted; the
two-pass estimate gets the whole gain. The gain is AT plastic in the afternoon and morning; AP mines gain nothing,
because their thermal signal is absent, not displaced. I expected this to be the first finding and it is the
fourth. It still should be built: the fusion assumes a geometry that three frames in four do not have, and any
better thermal statistic (2.2) will be read at the wrong place without it.

### 2.5 Scale (M4)

One height per frame fixes the sizes: AT radius 0.39–0.63 s, AP 0.14–0.50 s (5–95%), AT sizes within a frame
varying by 13%. Frame scales fall in groups (peaks near 18, 27, 43 px, nothing at 32–36). The operator learns a
proportion per band but admits any radius anywhere. Four of the 45 false alarms have a candidate radius of
0.81–0.91 s (F003 f0014, F011 f0060 "grass tuft, r = 23 px", F038 and F039 f0197): objects 50 cm across where an
AT mine is 30. A smaller point than the others; cheap.

### 2.6 The false alarms, as a specialist reads them

- I agree that the green disc of f0006 / f0071 / f0072, the olive disc with a strap of f0216 and the object cut
  by the border in f0217 are mines without a box, and add the layout evidence of 2.1. Frame f0030 has another at
  y,x ≈ 211,157: a small white round object with a compact hot spot, between boxed mines, unboxed; and three more
  compact hot spots of the same kind (40,117; 320,246; 74,384) where I can make out nothing in the visible image
  (`S1_crop.py out.png f0030:211:157:28 f0030:40:117:28`). In the morning frames the count of "answers on no box"
  has a floor that an operator which finds the boxed mines cannot go under.
- The "dark hole with a hot spot" (f0160–f0163): a shaded cavity in thatch on a January afternoon should read
  cool; a compact, sharply bounded hot blob of AP size over a dark spot is what a dark body in the sun gives, and
  the spot lies 3.7–3.9 s from the nearest box, inside the range of the spacing. A cavity's higher apparent
  emissivity could also give a few kelvin. I cannot settle it from one frame; the lab can, by checking whether
  other sessions carry a box at that place in the constellation.
- The boxed "metal AP" of f0160–f0168 (a pale smooth lump, no thermal trace; f0161 box 5) and the unboxed pale
  objects of f0095–f0097 cannot be told apart by anything on the object. Position is what separated them for the annotators.

## 3. Changes I would make

Each is a statement of the model with its parameters read in the frame; none needs a January constant.

1. **Replace "nearness" by the frame's spacing law.** For a candidate, d = distance to the nearest confident
   object. Mines: the law of d is the law of nearest-neighbour distances among the frame's confident objects (a
   hard core, a mode, a spread: three numbers, or a kernel estimate when there are enough objects). Background: the
   area law the lab already computes. Evidence = logarithm of the ratio. With fewer than about four confident
   objects, or a spread like that of random points (0.5), the ratio is flat and the evidence is nil. *Reason:*
   mines are laid at intervals and analysts find the hard ones by the gap in the pattern; measured here as a
   factor 60 in odds between 2–3 s and beyond 6 s, and as 19 AP and 31 AT mines for 16 answers with a crude gate.
2. **Make the thermal evidence signed, at the body's thermal extent, on the palette's own arc length.** Two
   one-sided evidences, each a tail under the frame's law of that sign; the surround starting where the cold or
   warm halo ends (compare radii up to 2 r of the visible candidate, as the profiles show for metal at noon and
   plastic in the afternoon); the scalar as position along the palette (monotone in R and G, blue down-weighted
   because it is blurred by the colour coding, `reviews/S1_A_palette.py`). *Reason:* metal is cold when plastic is
   warm; the clutter of a sunlit thatch is one-sided; read at the box, the present statistic gives none of the 55 noon metal AP mines three nats.
3. **Let the mixture say which sensor could have seen the mine.** Adopt the zero-inflated form the lab built, with
   the visibility probability of the thermal sensor depending on the radius band (resolution), and that of the
   visible sensor fitted per frame (the share of types painted for this ground). *Reason:* silence caused by
   optics or by paint is not evidence against a mine. The lab's objection, that this cheapens one-sensor answers
   in clutter, is answered by change 1: a one-sensor object is then admitted only where the pattern expects a mine.
4. **Register before fusing**: the two-pass estimate of 2.4 (the visible image's confident objects tell where the
   thermal image sits), then the present window. *Reason:* a per-frame offset of 4–5 px between two video streams;
   measured gain 17 AT for 10 answers; needed for change 2 to be read at the right place.
5. **Tie the radius bands to the frame's scale.** s from the confident objects' radii; a size law for AT and AP
   relative to s in place of four free proportions. *Reason:* nadir view at one height; removes the over-size
   answers and concentrates the prior where a mine can be.
6. **In two-phase frames, remove the illumination edge instead of ranking within the phase.** When the frame's
   blue chromaticity is bimodal (all morning frames, no other), take e = the difference of the two phases' mean
   log-colours and compute the orientation field on log-RGB with the component along e removed; elsewhere leave
   the image as it is. *Reason:* the shadow of a tuft is an illumination edge with one colour signature per frame;
   the misses are the rims it crosses (recall 0.20), not the rims it covers (0.73). The lab's logarithm (§7:
   morning 138 → 124, afternoon worse) is the first half of this; the projection and the restriction to two-phase
   frames are the other half.
7. **Report the unboxed mines with their place in the layout** (2.1, 2.6), so that the floor of the third error
   count is known.

## 4. What I tried and did not find (so the lab need not)

- *Cast shadows as a sign of a raised body.* Their direction is coherent only in the morning (resultant 0.60
  against 0.30 for random directions), they are weak (0.1–0.3 of the frame's spread of luminance), AP mines do not
  show them (agreement 0.29–0.39 against 0.25 by chance), and 15 of the 24 morning false alarms carry one on the
  right side too. Not a separator here. They will be shorter still at a May noon.
- *A hot side pointing at the sun.* In f0030 every plastic AT mine carries its hot crescent on the same side. Over
  all frames the common direction is mostly the registration offset; a remainder survives in the morning (0.64
  against 0.38).
- *A mine as a thermally flat disc in a textured thatch.* No: boxes are among the most textured places (median
  93rd percentile of local spread). This agrees with the lab's refuted "smooth top".
- *A histogram-equalised display.* No: flatness 0.7–0.85, no saturation, long hot tail. The affine model stands.
- *An offset proportional to height (parallax).* No.
- *The phase of the surround (1–2 r) as the cause of the morning misses.* No effect at that scale; the effect is at
  the rim (2.3).

## 5. What to expect in May, from the field

- Sun at 69° at noon: no two-phase ground and almost no shadows; low sun returns after sunrise and before sunset.
- A transpiring canopy stays within a few kelvin of the air and is smoother than thatch at the scale of a tuft;
  bare soil and every dry body in the sun run hot. The hot clutter moves from many small tufts to few large
  patches, that is from the AP bands to the AT bands. The per-band laws will follow; the one-sided reading of
  change 2 matters more.
- The five metal types (17% of the January boxes) will lag: cold against sunlit surroundings through late morning
  and noon. This is the signature the present statistic cannot read.
- The camouflaged types change (2.3). Foliage hides part of a rim; published recall falls slowly up to about 20%
  cover and steeply after.
- The published account of this kind of campaign puts May noon at height last. For a learned detector; but its
  reasons (crossover of the plastic bodies, sub-pixel AP mines in thermal) are in these frames already.

## 6. Scripts and outputs

| what | script | output |
|---|---|---|
| frame and crop viewers (boxes, organiser's answers) | `reviews/S1_view.py`, `reviews/S1_crop.py` | `/tmp/S1/view_*.png`, `c*.png` |
| literature notes with provenance | helper | `reviews/S1_literature.md` |
| thermal profiles, contrasts, palette, display, offset | `reviews/S1_A_palette.py`, `S1_A_main.py`, `S1_A_summary.py`, `S1_A_shift.py` | `reviews/S1_results_A.md`, `A_tables.txt`, `A_targets.tsv`, `A_profiles.png` |
| illumination phases, cast shadows, body colours | `reviews/S1_B_compute.py`, `S1_B_report.py`, `S1_B_explore.py` | `reviews/S1_results_B.md`, `B_targets.tsv` |
| matching check, scale, layout, sub-threshold candidates, layout rule | `reviews/S1_C_common.py`, `S1_C_c1.py` … `S1_C_c5.py` | `reviews/S1_results_C.md`, `C_*.tsv` |
| re-runs of the lab's code with the thermal statistic translated | `reviews/S1_D_run.py`, `S1_D_analyze.py` | `reviews/S1_results_D.md`, `D_variants.tsv` |
| shadow share of the rim against recall, morning | `reviews/S1_E_rimphase.py` | printed |

The matcher of `S1_C_common.py` reproduces the organiser's counts on all 217 frames; the re-implementation in
`S1_D_run.py` reproduces 149 / 128 / 45 and the lab's own `shift10` row. The helpers' results were checked against
the images at the frames cited above. The four result files are copied next to the scripts as `reviews/S1_results_A.md` … `_D.md`; the rest of
`/tmp/S1/` is scratch that the scripts regenerate.
