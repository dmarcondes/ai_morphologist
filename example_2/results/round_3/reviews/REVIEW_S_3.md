# Review S (domain specialist), round 3

Scope: the lab's model of the images and of what is sought, read as someone from humanitarian demining and the
remote sensing of mines reads it. Proofs, numbers and rules are left to the other referees. I started from the
organiser's run (`organiser_runs/round_3/`: **90 AP missed, 61 AT missed, 142 answers on no box**), from my
predecessor's review as corrected in the reply (`REVIEW_S_2_reply1.md` §9) and from the lab's report. I looked at
every one of the 293 errors on contact sheets (`reviews/S3_E_sheets.py`, which reproduces the organiser's counts
in 217 of 217 frames) and at every physical mine of the field at its largest view (`reviews/S3_catalogue.py`).
The operator was re-run only for two diagnostics (flowers implanted in the visible image; the thermal offset
forced), each checked to reproduce the organiser's answers first (§7). Everything measured is on the 217 January frames; where I say what May will do, it is a
forecast from the field, tagged as such.

## 0. Summary

Round 3 is honest work: every commitment built, two of the lab's own withdrawn on the evidence of its own
instruments, and a report that says plainly that the count did not move. Read from the field, the operator now
sits about where a careful interpreter without the laying plan would sit on these January frames, and what is
left in January is mostly not a matter of better evidence (finding 2). What I find consequential is elsewhere:

1. **The model has no place for natural things that are vivid, compact, numerous and alike** (§3.1). I implanted
   small flower heads (4 cm, yellow, nothing in the thermal image) in the visible image of 73 January frames and
   ran the delivered operator. Ten per frame: **730 of 730 are answered as mines, at a median log-odds of 13**,
   above the operator's own small mines (1.8). A hundred per frame: none is answered and **the mines are lost
   instead: AP missed 31 → 113 of 124, AT missed 17 → 61 of 470**. White heads do nothing; with the yellow at 40%
   of its chroma, as a compressed video would deliver it, 515 of 730 are still answered, and the effect goes at
   about 20%. The cause is the
   model's own statement M2 ("the rim is among the stronger structures of the frame") read through a colour
   metric that stretches the frame's weakest colour direction. Whether May's field carries such things nobody
   in the lab can know; an unmown spring sward usually does. No instrument of round 3 covers it.
2. **Half of the missed boxes are lost at the threshold, not in the ranking, and their places among the answers
   are taken by real mines without a box** (§3.2). 46 of the 151 missed boxes outrank every object of their
   frame that is on no mine, and 78 have at most two above them. For these the lab can and should claim "out of
   reach of evidence": what separates them from the answers that count as false is the annotators' bar, which
   changes by session.
3. **Every one of the 217 frames holds a boxed mine, and the round-3 prior prices the opposite** (§3.3). The
   operator's own posteriors say that three frames are probably empty; the operator's best object lies in a box
   in 215 of 217 frames. The lab presents the choice as "invent mines in empty frames" against "miss weak
   ones"; the statement the set supports is a third one: *at least one*.
4. **The January thermal display never left the camera's low-contrast regime in the morning and afternoon**
   (§3.4): about 110 of 256 levels occupied, the full range only in 17 noon frames. The lab's camera instrument
   is therefore a forecast for the sunlit May sessions, not for a dewy morning, and it is applied to an image the
   camera had already rendered.
5. **The thermal form of a mine is set by the sun's height** (§3.5): at a low sun the warm part is the sunward
   flank (a crescent), the cold part is the body plus its thermal shadow. M3 says neither; §9 of the report
   quotes my predecessor's forecast for May as "weaker and of mixed sign", which is not what was forecast.
6. **Registration is nearly used up** (§3.6): with the offset of every frame forced to the one the boxes give,
   the operator makes 81 / 62 / 144. At most nine AP mines are left in it, and "one vector per frame" (M7) is
   itself only roughly true.

Changes I would make are in §4: a population of natural clutter that the frame itself reveals, and the flower
implants as a standing instrument; the frame conditioned on holding a mine; the camera instrument split into
base and detail and matched to the display's regime; the "out of reach" statement written with its evidence; and
corrections to M3 and §9.

Much of what I tested did not hold or was already settled by others; §5 lists it.

## 1. What became of round 2's findings and proposals (Reviewer S)

Status of each item as my predecessor left it after the reply.

| round-2 item (as corrected in the reply) | what the lab did in round 3 | status |
|---|---|---|
| §3.1, change 1: warm and cold as two exclusive thermal states, after registration | R7 b built as proposed and in the order asked: **+44 ± 18.1, worse**; as alternatives noon:15 17 → 12 missed views at +10 ± 6.5 morning AT. Not adopted, with a diagnosis (shared rim term) that the lab tested | **built, refuted as proposed.** The expectation "modest in January" was too kind. §3.5 gives the physics of the cold case that the form lacked; I do not ask for another build |
| §3.1: one sign per mine per session; the sign follows lightness **at noon** | §2 of the report carries it, but as "the sign follows the body's lightness" without "at noon" | carried; the reply's precision (three sessions, three rules) is lost in one sentence. Small |
| change 5: a rendering test built from the camera; rendering first among the unfinished items | R1 c built (plateau equalisation, linear share, warm area, detail filter); it leads §0 and §9; in §11 it is fifth of nine | **done.** §3.4 adds which regime January's display was in and what the test therefore forecasts |
| §3.2, change 2: eight sites with no object; the inventory; the annotators' rule | R1 d: layout repaired by a stated rule that reproduces the eight; 11.5 sites in view; 470 views without a box; two never-boxed morning places entered as probable; three slips named; P(box \| AT in view) = 0.98 | **done**, as asked, including the corrected 11.54 |
| §3.2 d: the annotator law is worth nothing in the rule | §6.2: no shift, with the triple along the threshold | done. §3.2 below says what this means for the claim "out of reach" |
| §3.3, change 4 (as corrected): the edge of the plot is membership of the main group; a third population | main group built and adopted (at least 4 anchors, linked at 3 spacings); honest far tail; third population built at 8·10⁻⁴ per mine, changes no answer, left at frequency zero. The person of f0043 was refused under the 5% test and is answered again (+9.7) under the probability of a pattern | **built; the object it was built for is still an error**, and the report says so. §3.1 shows that a third population at a January frequency is the wrong form, not the wrong idea |
| §3.3: heights above 20 m | §2 states them; the group got worse (15 → 21 misses) through the prior with its mode at zero | carried; see §3.3 |
| §3.4, change 6: finish the ungated registration | R7 a built and adopted; within 2 px of the box-based offset in 70% of frames | **done.** §3.6 measures what is left |
| §3.5, change 3: a size-selected lightness extremum for small pale mines | R10 built: finds 31 small views, +67 ± 20 answers on no box; not adopted | **built, closed**; the stated expectation (3–8 background dots per frame) is what happened |
| change 7: report corrections (withdrawn figure, the person, heights, "near crossover", the annotator law) | all made | done |
| reply, correction 1: the rank row is not a forecast of the May display | the lab uses the camera rendering | done |
| reply, correction 3: May morning, "unknown hour, low sun likely"; §6 forecast (grass, flower heads, dew, overshoot) to be carried as forecast | §9 carries cover and the display; it gives my predecessor's thermal forecast as "weaker and of mixed sign"; flower heads and dew are not in §9 | **partly.** §3.5 restates the forecast by session; §3.1 turns "flower heads" from a remark into a measurement |

## 2. What the field knows that bears on this round

Sources: `reviews/S1_literature.md`, `reviews/S2_literature_may.md`, and `reviews/S3_literature.md` (this round;
papers, manuals and application notes only, no dataset page opened; every fact tagged opened / snippet / recall /
computed).

- **How frames come to be in such a set.** Published campaigns extract frames from passes over the seeded plot
  and label "targets that could be identified in the images" (opened, `S2_literature_may.md`); a frame without
  a label is normally not kept (field practice, not a source). The January set agrees: no frame of 217 is
  without a box.
- **Clutter the literature names for small surface targets**: leaves, stones and plant parts; shadows and soil
  texture; ground-control markers; rocks (opened: Qiu 2023, Nikulin 2018 and two 2026 campaign papers). In
  meadow surveys of late spring, sunlit groundcover, stones and molehills end thermal detection of small warm
  bodies about three hours after sunrise (opened report; the three hours from a snippet). No mine paper found
  uses the cast shadow as a positive cue, and none reports flowers; that they are AP-sized, round and vivid is
  field experience (my predecessor's §6), now an instrument (§3.1).
- **Low sun** (computed, `S3_literature.md` Q1): below 45° of elevation a sunward flank or chamfer receives 1.7
  to 5.7 times the direct beam of a flat top, and the far side none. In January the sun never passes 30° at this
  latitude; in May it is below 33° for three hours after sunrise and before sunset, at azimuths near east and
  west, and at 70° at noon (shadow 0.37 of the height). Mine tops "much cooler than the sides that have been
  warmed by the sun" is in the modelling literature (Cremer et al. 2002, snippet); "dark lines around the
  surface-laid mines are due to thermal shadows" is in the TNO test-lane imagery (opened).
- **Plastic bodies in a spring morning** (opened, Nikulin 2018): cooler than their surroundings at sunrise,
  rising quickly under direct sun, level with them by midday. A fresh leaf is opaque at 8–14 µm (snippets): a
  body under blades is hidden from both cameras.
- **The thermal camera's display** (opened: the core's product specification and interface document). Factory
  setting: plateau equalisation with a cap on the gain, the frame's middle mapped to mid-scale, a sharpening
  detail filter; the palette is a table of 256 entries applied after the 8-bit gain step. With a cap on the gain
  a scene of small temperature span does not fill the output range. (The drone unit's scene presets may
  override the factory values; theirs are not published.) The detail filter of this family separates
  the image into a base, which the equalisation compresses, and a detail layer, which is added back with its own
  gain (recall, not opened this round).
- **The two cameras** are separate bodies (a thermal core and an action camera, from the campaign paper's text,
  `S1_literature.md`). Lens spacing gives a constant ground offset of a few centimetres; boresight error (4 to
  18 cm per half degree at 5 to 20 m) and the time between the two exposures (about 10 cm at 3 m/s) are larger
  (computed). An action camera's video is 4:2:0: an object of 2–6 px keeps a fraction of its colour contrast
  (recall and arithmetic).

## 3. Findings

### 3.1 Vivid, compact, numerous, alike: a population the model does not have (M2, §4.1–4.2, §4.6, B1)

*What the report says.* M2: "the rim is among the stronger structures of the frame; how strong is estimated."
§4.1: "the whitening is the metric of the frame's colour clutter"; "the weakest colour direction of a frame has
a standard deviation of 2–3 grey levels". §4.6: "mines, if any, are among the largest values" of a list. §8.3:
"nothing in the model lowers the evidence of an object unlike January's clutter" (of the person of f0043). B1:
the ground of a frame is a texture whose statistics the frame supplies.

*What the field knows.* The January ground is dormant: straw, frost, shadow, nearly without colour. A May sward
is not. Flower and seed heads of 3–5 cm, yellowed leaves and litter are compact, often round, of AP size, vivid
against the canopy, at canopy temperature, and they come by the tens or hundreds per frame, all alike and spread
everywhere. An interpreter does not mistake them: what is seen is *many of the same thing, everywhere*, and the mines
of a seeded plot are few, of different kinds, and in rows.

*The instrument* (`reviews/S3_flowers_run.py` → `S3_flowers_results.md`; helper, checked: the control
reproduces the organiser's answers on all 73 frames; example `reviews/S3_flowers_example.png`). Every third
frame; a flower is a disc of 4 cm on the ground (radius AT size/15, at least 1 px), dandelion yellow or clover
white, soft-edged, in the visible image only, placed uniformly at least one AT size from every box. The
delivered operator, unchanged. Control on these frames: 31 of 124 AP and 17 of 470 AT missed, 47 answers on no
box.

| flowers per frame | flowers answered | AP missed | AT missed | answers on no box, not on a flower | frames with no answer |
|---|---|---|---|---|---|
| none | | 31 | 17 | 47 | 0 |
| 10 yellow | **730 of 730** | 21 | 19 | 99 | 0 |
| 30 yellow | 1,773 of 2,190 | 56 | 47 | 98 | 3 |
| 100 yellow | 2 of 7,300 | **113** | **61** | 24 | 4 |
| 300 yellow | 15 of 21,900 | 97 | 47 | 15 | 2 |
| 10 to 300 white | 2 to 7 | 32–36 | 16–22 | 40–44 | 0–1 |

Three readings.

(i) *A few vivid dots are the operator's most confident mines.* At ten per frame every one is answered, at a
median log-odds of 13; the small AP mines of the same frames have 1.8. Nothing in M1–M6 speaks against a yellow
dot: it has a closed regular rim, it is the strongest structure of the frame in the frame's own colour metric,
its thermal silence costs about one nat, and the pattern can refuse an answered object "only as far as the
pattern is certain" (Proposition 9). The answers on no box that are *not* on a flower also double (47 → 99);
I take it that the answered flowers serve as anchors of the pattern, and did not check it.

(ii) *Many vivid dots become the background, and the mines go with them.* At a hundred per frame the lists of
peaks and the surprise weights are estimated on the flowers; the per-frame response is all or nothing (at 30
per frame 56 frames answer every flower and 12 none). All 41 boxed AP mines under 6 px of half-size are then
missed (14 in the control), and the frames from above 25 m lose their AT mines (1 → 29 of 54). §4.6 assumes that
what is not background sits in the censored top of a list, about 36 values; a hundred flowers do not fit there.
B1 holds, and it is the problem: "what is numerous in this frame" is all the model means by background, and
"what stands out of it" is all it means by a mine.

(iii) *It is the colour, not the dot.* White heads of the same size and number change nothing. Yellow lies along
the frame's weakest colour direction, which the whitening stretches to unit variance. The lab knows this
exposure from clipped specks (R5: "a compact spot of 10–19 standard deviations"); the flower is its natural
form. And the lab cannot simply give the direction up: per-channel scaling in place of the full matrix cost 122
errors in round 2 (C10), because the mines of this field are themselves vivid (pink, yellow, blue, pale grey:
`reviews/S3_fig_catalogue_noon.png`).

*Two variants to bound it* (`reviews/S3_flowers2_results.md`; helper; same frames, places and sizes).

| variant | flowers answered at 10 per frame | at 100 per frame: AP missed / AT missed (control) |
|---|---|---|
| yellow at full chroma (above) | 730 of 730 | 113 / 61 (31 / 17) |
| yellow at 40% of its chroma, colour (209, 195, 131) | 515 of 730 | 83 / 30 (31 / 17) |
| yellow at 20% of its chroma, (201, 194, 162) | 103 of 730 | 44 / 24 (31 / 17) |
| full chroma, on frames recoloured towards green by the lab's own `vis_green` | 707 of 730 | 112 / 79 (33 / 19) |

The first two rows after the reference stand for what the camera leaves of a small coloured object: video in
4:2:0 keeps a fraction of the chroma of an object of 2–6 px (§2). At 40% the effect weakens and stays; it goes
at about 20%. At 40% the flowers are answered almost always where they are large (99–100% in frames with an AT
size of 22 px or more, that is at 5 and 10 m) and in 29–41% of the cases from 15 m up: the heights at which a real
flower head keeps its colour are the heights at which the operator answers it. The last row is weak evidence
and I give it as such: a linear recolouring is what Proposition 1 removes, so it shows only that yellow stays an
outlier when the frame's own colours are rotated towards green, not what the colour spread of a living sward
would do to the metric.

*What I do not claim.* That the May field has dandelions: I cannot know, and a mown test plot may have none.
The implants are ideal discs of one colour, identical, on January's colourless ground. What the instrument shows
is a property of the model: its two populations are "the frame's texture" and "what stands out of it", and a
third thing, natural, vivid and numerous, is taken for the second when sparse and for the first when dense,
with the mines paying in the second case. A frame with a few bright pieces of litter, markers, or yellowed
leaves is the same case. My predecessor's third population (people, vehicles, kit; change 4 of round 2) was
built at a frequency estimated in January, 8·10⁻⁴ per mine, and so could change nothing. The frequency of this
population is not a January number. It is read in the frame: §4, change 1.

### 3.2 Half of the misses are lost at the threshold; what stands in their place are mines (§2, §6.2, §8)

*What the report says.* §2: "the target of `PROBLEM.md` is a mine conspicuous enough to be boxed; the operator
estimates the probability of a mine, which is not the quantity counted." §8.1 lists the misses by cause (dome,
cold disc, dots, border, height) with remedies measured and none adopted; §11 lists them as unfinished.

*What the frames show.* For every missed box I took the best row the operator returns in it, and counted the
rows of the same frame that score higher and lie on no box and on no site of the repaired layout
(`reviews/S3_missrank.py`):

| | missed | no non-mine object above it | at most two above | more than ten above |
|---|---|---|---|---|
| all | 151 | **46 (30%)** | **78 (52%)** | 33 |
| AP | 90 | 31 | 51 | 14 |
| AT | 61 | 15 | 27 | 19 |
| noon:15 (cold metal AP) | 14 | 8 | 12 | 0 |
| noon:1 (pale plastic AP, 3–4 px) | 15 | 3 | 7 | 1 |
| morning:10 (metal dome) | 28 | 4 | 10 | 9 |
| morning:6 | 4 | 3 | 4 | 0 |

Half of the missed boxes are, in their frame, among the three best objects that are not answered and not on a
mine. The operator ranks them above the clutter. They fall just below ½ (51 of the 151 have a best score of −1 or
more), while over the set the operator already gives as many answers as there are boxes (1,754 for 1,763), 72 of
them on physical mines that have no box in that frame. On the sheets these 72 are what the layout says they are
(`reviews/S3_fig_fa_afternoon_01.png`: afternoon:16, a white dot with a dark rim and a warm blob beside it,
unboxed in twelve frames in which the operator answers it; morning:5 in f0066–f0070, the strongest thermal
object of its frame; morning:16, seventeen times).

So for about half of the misses the field's verdict is: **the images do tell them from clutter, and the operator
does; what they are confused with is other mines.** Which of two faint mines the annotator boxed is a matter of
the annotator's bar, pixels on target, which my predecessor showed to sit at three different rungs in the three
sessions (noon boxed dots, afternoon from about 9 px, morning from 12–16 px). No evidence read in the frame can
recover a bar that the frame does not show, and three referees measured that a fitted bar is worth nothing
(292, 294 and 309 against 291). The lab's rules ask it to show, for an error it calls out of reach, "that
nothing in the images tells it from a right answer". For this half the showing is available and the report
does not make it: these errors are listed in §8.1 under physical causes with remedies "not adopted", and in §11
as unfinished. The physical causes are real (they are why these mines are faint), but the residual error is the
exchange with the unboxed mines.

The other part is different, and it is where evidence is missing: morning:10 (9 of its 28 misses have more than
ten non-mine objects above them), the views from above 25 m and the collapsed frames (§3.3), the border.

### 3.3 Every frame of the set holds a boxed mine (§4.8, §6.4, §8.1 e)

*What the report says.* §4.8: with the exponential prior "'no mines' is admitted". §6.4: "a prior with its mode
at zero does not invent mines where there are none, and does not find weak ones where there are some. We chose
not to invent; a reader who is sure that every May frame is over the mines should prefer the Gamma law." §8.1 e:
in f0164, f0191 and f0195 "nothing is individually convincing and the operator answers nothing".

*What the set shows* (`reviews/S3_atleastone.py`).

- No frame of the 217 is without a box (1 to 16 boxes; 23 frames have three or fewer). Even the frame taken at
  the launch point, with the person and the vehicle (f0043), is in the set with three mines along its lower
  edge. If one frame in 70 of the population were empty, the chance of seeing none in 217 would be under 5%.
- The operator's highest-scoring object lies in a box in **215 of 217 frames** (the exceptions: f0195, where the
  second is, and f0197).
- Yet the operator's own posteriors, taken as it takes them (independent), say that three frames are empty with
  probability above ½ (f0164: 0.52; f0191 and f0195: 0.999), and that 2.6 frames of the 217 are empty in
  expectation.

The mine-free composites, on which the choice of the prior turned, are a referee's instrument for a population
that January does not show. The price was paid on populations it does show: frames with one to three boxes
(23 of 217: 8 / 5 / 1 now against 6 / 3 / 5 in round 2, on 48 boxes), the composites with one to three boxes
(12 more misses of 386, 17 frames unanswered), the views from above 25 m (15 → 21 misses), and every degraded
rendering (20 to 38 more AT misses).

The report offers two choices, the Gamma law of January's sites (mode 9.7 mines; 388 answers on mine-free
composites) or the exponential law (mode zero). The statement that the field and the set support is neither
"about ten mines" nor "perhaps none". It is: *this frame is in the set because somebody saw a mine in it.* Its
exact form on the operator's own output: with p_j the posteriors, the probability that the frame is empty is
P₀ = Π(1 − p_j), and the posterior of object j given at least one mine is p_j/(1 − P₀). In all but five frames
P₀ is below 0.01 and nothing changes. On the organiser's outputs this rule gives **89 / 60 / 142**: the best
object of f0164 and of f0191 is answered and is in a box; in f0195 two objects tie and neither is answered.
Two boxes: I do not offer it for the January count. I offer it because the collapse to "no mines" is the
operator's failure mode wherever the evidence is weaker than January's, by the report's own tables, and this
statement puts a floor under it at a bounded price: about one answer in a frame that is truly empty (where the
posteriors are small the conditional ones sum to little more than one), and only when one object dominates.
Its price on the mine-free composites should be measured before it is adopted; the Gamma law cost 1.8 answers
per frame there.

A related fact that the prior ignores: the number of mines in view follows the height. A registered frame has 6
sites in view at 5 m (AT size above 45 px), 11 at 10 m, 14 to 19 between 15 and 25 m. The prior has one mean
(11.5) for all. The lab's sensitivity row says the mean matters little (half: −7 ± 5.2; double: +6 ± 6.0), so I
only note it.

### 3.4 The display of the thermal camera: which regime January was in (§2, §4.1, §6.4, §9)

*What the report says.* §2: "a display: per-frame gain and a palette, three renderings in January". §6.4: a
camera's plateau equalisation, applied to the January scalar with a warm area added, costs 86 to 156 AT mines,
nearly all in the frosty morning. §9 gives this as the forecast for May.

*What the frames show* (`reviews/S3_agc.py`: histogram of the palette position of every frame, with the lab's
own `palette_position`).

| session | levels occupied (of 256), median | frames under 128 levels | frames at 240 or more | where the median pixel sits in the occupied range |
|---|---|---|---|---|
| morning | 112 | 59 of 75 | 0 | 0.23 |
| noon | 185 | 0 of 83 | 17 | 0.25 |
| afternoon | 111 | 49 of 59 | 0 | 0.22 |

In the morning and the afternoon the display uses under half of its range, the bottom third of the palette is
empty, and the middle of the frame sits a quarter of the way up what is used: a bulk and a long hot tail, not
an equalised histogram. That is what this camera family does with a scene of small temperature span: the gain
reaches its cap before the range is filled (§2). In that regime the mapping is as close to linear as this
camera gets, and a mine keeps its excursion in proportion. Only at noon, the session with the widest span
(sunlit straw against shade), is the range filled, in 17 frames of 83.

Consequences, in the order they matter.

- **The sunlit May sessions will be in the regime January shows least.** Bare soil and thatch 10–25 K above a
  transpiring canopy (my predecessor's forecast, which I share) is a span several times January's: the range
  will be full and the equalisation at work in every frame. The lab's camera instrument is the right kind of
  forecast for May's noon and afternoon. A dewy May morning, a small span, will be gain-limited like January's
  morning, and the instrument's worst row (morning AT 42 → 124–190) should not be read as its forecast.
- **The instrument re-renders a rendered image**, and it applies its detail filter to the equalised output. In
  the camera the order is the other way: the detail layer is taken from the signal before the gain step and
  added back after the base is compressed (recall; §2). A mine of a few native pixels lives mostly in the
  detail layer. The instrument therefore lets the equalisation crush exactly the part the camera protects, and
  86 to 156 is, I believe, an upper bound. §4, change 3 states the variant.
- **The regime can be read in each frame** (levels occupied, the position of the median): it is a parameter of
  the image's formation that the model could state instead of "three renderings in January".

What I looked for and did not find: a ring of the opposite sign just outside the rim of large bodies, which the
sharpening filter should leave and which would have been a signature robust to the rendering. Measured on the
large noon views (`reviews/S3_halo.py`), it is at most 0.6 clutter standard deviations against cores of 1.4 to 9,
and of the expected sign in four of the nine bodies. The eye's impression on `S3_fig_catalogue_noon.png` (noon:10,
noon:17) does not survive the measurement.

### 3.5 The thermal form of a mine is set by the sun's height (M3, §2, §8.1 b, §9)

*What the report says.* M3: "the body differs from its surround in apparent temperature, with either sign, by an
amount that can be nil". §9: "S's forecast is that May's contrasts are weaker and of mixed sign at an unknown
hour."

*What the frames show.* `reviews/S3_fig_crescents_f0057.png` (six AT mines of one morning frame) and
`reviews/S3_fig_catalogue_morning.png` (every morning mine at its largest view): in the frosty morning, by eye, none of the twelve AT mines is a
filled warm disc. Ten are an arc or a ring on the rim and two a cluster of warm spots; in f0057 four of the six
are crescents opening the same way, with the visible shadow on the opposite side. (My radial-profile script
cannot adjudicate this: its centre search locks onto the arc.) Round 1 of the lab's report noted the crescents and my first predecessor
measured the hot side opposite the shadow in 46% of morning views against 25% by chance. The field's reason is
arithmetic (§2): at a sun of 10–20° the flank receives three to six times the beam of the top, and the top of a
smooth body also reflects the cold sky. At noon (30°) the dark light bodies are warm discs, the pale ones
neutral, the two metal ones cold; in the afternoon most are rings again (`S3_fig_catalogue_afternoon.png`).
The operator's thermal statistic reads rings and arcs through its second term, and the morning plastic AT mines
are found at 97%, so this is not a January error. It is a statement the model lacks, and it matters for two
things.

- *The cold body* (§8.1 b, §11 item 2). On `reviews/S3_fig_miss_noon_04.png` and `S3_fig_miss_noon_03.png` the
  cold hole of noon:15 is wider than the body in every large view. At a sun of 30° a body of height h shades
  1.75 h of ground, and the field's reading of a cold area wider than its body is the cold top *plus its
  thermal shadow* ("dark lines around the surface-laid mines are due to thermal shadows", §2): its extent then
  goes with the body's height and the sun, not with its radius, and it lies to one side. I offer this as the
  likely reason why "read cold at twice the radius" fitted in part and failed as a rule; I did not measure the
  side on which the hole lies. For the lab's decision: at a May noon (70°) the shadow is 0.37 h
  and this case shrinks to the body; it returns in the first and last hours of the day, when on a green canopy
  the thermal shadow coincides with the visible one (a leaf follows the shade within seconds, §2). I would not
  build for it again.
- *The forecast.* §9's sentence is not my predecessor's forecast, which after the reply was: by day, warm
  bodies on a cool canopy, one sign for the frame; in the morning session, the analogue of the January morning.
  With this round's sources, by session:

| May session | sun | bodies | background | display |
|---|---|---|---|---|
| morning (1–3 h after sunrise) | 10–33°, from the east; shadows 5.6 to 1.5 heights | dew until the tops dry; light plastic crosses from cold to warm within about an hour of direct sun, sunward flank first; filled metal bodies stay cold | canopy near air temperature, quiet | small span: gain-limited, as January's morning |
| noon | 70°; no shadows | dry tops warm, discs not crescents; metal lagging | canopy cool; bare soil and thatch as hot as the mines or hotter, in patches | full range, equalised |
| afternoon | 33–10°, from the west | all warm, metal included; light plastic falls back 1–2 h before sunset, west flank last | as noon, cooling | full range |

  The sign is mostly one (warm) by day. What is "mixed" is the morning and the metal bodies. What is new
  against January is the hot, patchy background at noon and the absence of shadows: every visible rim of a
  small pale mine in January has a cast shadow a body-width long beside it (sun at most 30°), and at a May noon
  it has none. No January frame shows a mine without its shadow.

### 3.6 Registration: what is left (M7, §4.4, R7 a)

*What the report says.* The offset is found within 2 px of the box-based one in 70% of frames; adopted; "for
small mines the sensors are fused weakly".

*What the sheets show.* The displaced warm blob is still the commonest thing on the tiles of small missed mines
that have a thermal signature at all: noon:3 and noon:4 (`S3_fig_miss_noon_03.png`, #86–#90: the blob sits on
the corner of the box, scores −1.0 to 0.0), afternoon:14 (#130–#132), morning:6 (#2–#5), and the same
displacement on the answered-but-unboxed afternoon:16 (`S3_fig_fa_afternoon_01.png`).

*What it is worth* (`reviews/S3_reg_results.md`; helper, on a copy of the operator with a hook that forces the
offset; unforced it reproduces the organiser's answers in 217 of 217 frames).

| offset | AP missed | AT missed | on no box |
|---|---|---|---|
| the operator's own | 90 | 61 | 142 |
| forced to the box-based offset of each frame | 81 | 62 | 144 |
| none | 94 | 67 | 135 |

With the offset the boxes themselves give, fourteen boxes are gained (eleven AP, one per site over thirteen
sites) and six lost (three of them morning:10). **At most nine AP mines are left in registration**, and that is
an optimistic bound: the reference is fitted on the boxes. The reference is also not sharp. Computed from the
AP boxes alone and from the AT boxes alone it agrees within 2 px in 22 of 68 frames, and it moves by 2 to 5 px
between consecutive frames. I tested the one refinement my field would try first, a difference of
magnification between the two images, on the offsets of single AT boxes (`reviews/S3_warp.py`; 273 boxes with a
clear thermal peak in 58 frames): the scale term changes sign between sessions (+2.9%, −1.4%, −0.3% along x) and
leaves the scatter of the boxes of one frame where it was (2.94 → 2.92 px). The scatter is not a warp. So M7,
"one offset vector per frame", is itself only roughly true, as the field expects of two separate cameras whose misalignment is boresight and timing, not lens spacing (§2).
My reading: the lab's registration has taken most of what a single vector can give; a finer model of the
misalignment is worth single figures in January. I would spend nothing more here.

### 3.7 Smaller things, each on images

- **Persistent objects off the pattern.** The object answered in eight noon frames 5.5 AT sizes from the nearest
  site (`reviews/S3_fig_fa_noon_02.png`, #229, #231–#234) is a pale, flat, angular body of about 9 cm: a stone
  or a marker by its outline, not one of the round or boxed bodies of the catalogue. The four answers 8 AT sizes
  from noon:17 (#236–#239) are a hole: dark in the visible image, warm in the thermal one, as a cavity is on a
  cold day. Beside morning:2 two pits of 5 cm, one AT size from the mine, are answered in f0007 and f0072 (scores
  0.03 and 3.2). Stones, holes and markers are in the literature's list (§2) and in `PROBLEM.md`'s; they are few,
  the same from frame to frame, and nothing but a third population can hold them (§4, change 1).
- **q of the visible sensor common to the bands** (§4.8) is a January fact. On a dormant mat every body lies on
  top. In a sward of 10–20 cm an AP body of 3–6 cm lies under the canopy and an AT body of 8–13 cm reaches it:
  cover acts by the body's height against the grass, so in May the visible sensor will be silent for small
  mines far more often than for large ones. Those mines will mostly have no box either. I ask only that §9 say
  it, since the partial-cover instrument covers every box by the same fraction.
- **The frames from above 40 m** (f0190–f0197) still carry 13 of the 61 AT misses, in four frames. Their mines are
  smeared streaks of about 12 × 5 px, the brightest things of their frames; their best scores are −2.3 to −12.7
  (`reviews/S3_fig_miss_afternoon_03.png`). The cause is the prior (§3.3), as the report says, not the smear,
  as round 1 settled.

## 4. Changes I would make

Each is a statement of the model whose parameters are read in the frame or are dimensionless.

1. **A population of natural clutter that the frame reveals, and the flower implants as a standing instrument.**
   (a) Add the implants of §3.1 (graded number, colour and saturation, visible image only) to the harness of
   R1, next to the composites and the renderings, and report every later change on them. (b) State the third
   population as the field sees it: *many objects of one appearance, spread over the frame without regard to
   the pattern*. Appearance is what the operator already has for each object (its radius and its mean colour in
   the frame's whitened coordinates); "many alike" is a cluster in those coordinates among the frame's strongest
   objects, whether the sensors answer them or not (at a hundred per frame they do not), and its members'
   positions are uniform where the mines' are not. The mixture then has a
   component whose size is estimated in the frame, zero in every January frame and large in a frame of
   flowers. (c) Estimate the law of each list of peaks with the members of that population weighted out, as
   §4.9 (4) already does for the mines among the objects, so that a hundred flowers cannot set the tail against
   which a mine is judged. *Reason from the field:* §3.1; and it is the form my predecessor's third population
   needed. *Evidence to name in advance:* flowers answered and mines lost at 10, 30, 100 per frame; the person
   and the vehicle of f0043 (two objects, not "many": I expect no help there, and say so); the dev count
   unchanged, since no January frame has such a cluster. *Caution:* in this field three pink AT bodies and two
   grey ones are near twins (`S3_fig_catalogue_morning.png`), so "alike" needs a number of at least four or
   five before it speaks, and the pattern must be allowed to overrule it.
2. **Condition the frame on holding a mine.** In the form of §3.3 (the operator's posteriors divided by
   1 − P₀), or as the same statement inside the object mixture. *Reason:* frames enter such a set because a
   mine was seen in them; 217 of 217 here; the operator's best object is in a box in 215. *Measure:* the
   mine-free composites (the price, about one answer per empty frame at most), the few-mine composites and the frames above
   25 m (the gain), and the degraded renderings, where the collapse costs AT mines. *Expectation, stated in
   advance:* two boxes on the dev frames; its worth is under weak evidence.
3. **The camera instrument in the camera's order, and the regime named.** Split the January scalar into a base
   (a Gaussian of about three native pixels) and a detail layer; add the warm area to the base; equalise the
   base alone; add the detail back with a gain of 1 to 2. Report it beside the present rows, and report every
   row by the display regime of the frame (levels occupied) as well as by session. *Reason:* §3.4: the camera
   protects small detail from its own equalisation, and January's morning and afternoon were never in the
   equalising regime, so the present rows mix a forecast with an artefact of the test. This tells the lab
   whether item 5 of its unfinished list is the first risk for May or a smaller one than it now reports.
4. **Write the "out of reach" statement where it holds, and stop listing those errors as unfinished.** For the
   78 boxes of §3.2 and the 72 answers on mines without a box: the table of §3.2, the three measurements of a
   fitted bar, and the per-session rungs. Keep as unfinished what is lost in the ranking: morning:10, the border,
   the heights. *Reason:* the lab's own rule; and a reader of §8 and §11 now takes the dots and the cold disc
   for problems of evidence, which for half of their views they no longer are.
5. **In the model and the report.** M3 to say what sets the form: at a low sun the sunward flank and the
   thermal shadow, at a high sun the top (§3.5). §9 to carry the forecast by session in place of "weaker and of
   mixed sign", the absence of shadows at a May noon, and cover by the body's height against the sward. §2 to
   say "at noon" where the sign follows the lightness, and to give the display's regime. §4.4 to say that at
   most nine AP mines remain in registration (§3.6).

I propose nothing for the visible statistic itself, for the cold body, or for the small pale dot: each had its
trial in this round or the last, and the field has no further cue for them that I could show on these frames.

## 5. What I tried and did not find, or found already settled (so the lab need not)

- *A halo of the opposite sign around large bodies from the camera's sharpening* (§3.4): not measurable.
- *A finer registration.* Bounded at nine AP mines by the box-based offset; a magnification term between the two
  images explains none of the box-to-box scatter (§3.6).
- *The sun's direction as evidence* (the common side of the crescents and shadows): withdrawn by P in round 1 on
  my first predecessor's measurement (coherent only in the morning, absent on AP mines). The crescents of §3.5
  are a statement about form, not a proposal to revive it.
- *Motion smear as the cause of the misses above 40 m*: settled in round 1 (the candidates carry strong visible
  evidence); the sheets agree.
- *A lattice in place of the spacing ring*: P measured in round 2 that it adds 0.2 to 0.5 nats at noon and
  nothing elsewhere; the mines were laid again for each session (P, round 1), which the catalogue confirms (the
  same bodies stand at different mutual distances in the three sessions). I did not repeat it.
- *Identifying the persistent noon object from another session's layout*: not possible, for the same reason.
- *The mean number of mines tied to the height* (§3.3): true of the field, worth nothing by the lab's own
  sensitivity row.

## 6. What to expect in May, from the field (additions)

- The table of §3.5, by session.
- Natural clutter of AP size, vivid and numerous, if the sward carries it: §3.1 is what the operator does with
  it. Seed heads and white flowers are harmless by the same instrument.
- Cover by height: small mines under the canopy, large ones at it (§3.7). Most covered AP mines will have no
  box; the operator will be judged on the AT mines and on the AP mines an annotator could see.
- The display: full range and equalisation by day, small span after sunrise (§3.4).
- The annotators' bar is as unknown as it was (§3.2); an operator that answers mines will again be charged for
  the ones nobody boxed.
- Frames with no mine: January has none in 217 (§3.3).

## 7. Scripts and outputs

| what | script | output |
|---|---|---|
| frame and crop viewer on the organiser's round-3 answers and the repaired layout | `reviews/S3_view.py` | `/tmp/S3/view/` |
| table and contact sheets of all 293 errors; reproduces 90 / 61 / 142 and every frame's counts (helper) | `reviews/S3_E_sheets.py` | `reviews/S3_errors.tsv`, `S3_E_index.md`; sheets in `/tmp/S3/E/` (regenerated by the script); five kept as `reviews/S3_fig_miss_*.png`, `S3_fig_fa_*.png` |
| every physical mine at its largest view, by session | `reviews/S3_catalogue.py` | `reviews/S3_fig_catalogue_{morning,noon,afternoon}.png`, `S3_fig_crescents_f0057.png` |
| flowers implanted in the visible image, delivered operator unchanged (helpers) | `reviews/S3_flowers_run.py`, `S3_flowers2_run.py` | `reviews/S3_flowers_results.md`, `S3_flowers_frames.tsv`, `S3_flowers_example.png`, `S3_flowers2_results.md` |
| rank of each missed box among the non-mine objects of its frame | `reviews/S3_missrank.py` | printed table (§3.2) |
| boxes per frame; the operator's probability that a frame is empty; the answer given at least one mine | `reviews/S3_atleastone.py` | printed (§3.3) |
| histogram of the thermal display per frame | `reviews/S3_agc.py` | printed table (§3.4) |
| radial thermal profile around large bodies | `reviews/S3_halo.py` | printed (§3.4) |
| the operator with the offset forced (own, box-based, none), on a copy with a hook (helper) | `reviews/S3_reg_run.py`, `S3_reg_hook.diff`, `S3_reg_analyse.py`, `S3_reg_oracle_check.py` | `reviews/S3_reg_results.md`, `S3_reg_frames.tsv` |
| a magnification term in the offsets of single boxes | `reviews/S3_warp.py` | printed (§3.6) |
| literature of this round, with provenance (helper) | — | `reviews/S3_literature.md` |

The helpers' results were checked: each run of the operator reproduces the organiser's answers before anything
is changed; the error table reproduces the organiser's counts frame by frame; I read the sheets, the catalogue
and the flower example myself. Cautions on my own numbers: the flower implants are ideal (§3.1); the
"non-mine objects" of §3.2 are defined by the lab's layout, an instrument built from the boxes, and in the 32
unregistered frames by the boxes alone; the display's regime is inferred from histograms of a palette position
and from the camera family's documents, not from the camera's settings, which I do not have; the forecast of
§3.5 has no published measurement of a mine on green grass behind it.
