# Review P (Proposer), round 2

Reviewed: `PROBLEM.md`, the 217 frames with their boxes, the organiser's run `organiser_runs/round_2/` (91 AP missed, 62 AT missed, 138 answers on no box), `reports/FINAL_REPORT.md`, `operators/final/`, the lab's tables in `work/r2/`, the round-1 review of my predecessor with its reply, the rebuttal and the three other replies.

How I worked. I drew every miss and every answer on no box of the organiser's run as visible/thermal crops and looked at them before reading the report. I then tested what the crops suggested, each as a measurement on the lab's own objects (`work/r2/runs/final_r2/full.pkl`, labels from the lab's layouts), with four helpers for the long computations and my own scripts for the rest. Scripts are `reviews/P2_*.py`; the helpers' full reports are `reviews/P2_results_{body,pattern,thermal,scale}.md`; figures are `reviews/P2_fig_*.png`; everything else is regenerable in `/tmp/p2/`. A list is in §5.

**In one paragraph.** Round 2 was a real round: the fit can no longer fail silently, the pattern is in the model as a law, and every one of my predecessor's proposals was built or measured. Having looked for the next large gain in the January frames in a dozen places, I report that I did not find it, and most of this review is the list of where it is not (§3), so that round 3 is not spent there. Three things remain. (i) The misses are the next objects in line in their own frames, and what outranks them is, to the eye, not an object at all; the one lead I found for turning that into evidence is a second pass at the frame's own scale, with an honest size of 6 to 27 errors (§2.1, D2). (ii) A box is a mine that shows in the visible image, the operator's own evidence says which, and the decision should be stated for boxes (§2.2, D4). (iii) The sealed test is in May, and the operator answers a mine that only the thermal image shows only at about twice the thermal contrast that January's morning mines have; the cause is two January numbers inside the model (§2.3, D1). The largest gain actually on the table is still the lab's own (two-illuminant colours with the covariance weighting, 21 fewer misses at equal answers on no box); I tried three ways of switching it on without the fragile gate and all three fail (§3, D3).

---

## 1. Were the previous Reviewer P's proposals given a real trial?

I start from the corrected version of that review (`REVIEW_P_1_reply1.md`): motion blur as a cause, the wider thermal window and the sun's direction are withdrawn there and I do not raise them again; the count of non-circular bodies is 58 of 254.

| proposal (round 1) | what the lab did | real trial? |
|---|---|---|
| P1 the frame as the unit; spacing law in full | Built as the two-law spacing law with greedy growth (C5), adopted: 118/107/101 → 91/62/138. | **Yes.** I checked whether the pattern holds more than the lab's ring (displacement repetition, lanes, extent): it does not (§3.1, §3.2). The lab's law has what the pattern has. |
| P1 scale term; §1.4 objects have no size | Scale measured (within ×1.25 in 82–90% of frames); used only as a prior over radius bands (C6): 281 / 270 against 274, 251 with the true scale. | **Half.** The scale was shown to be available and then used for a prior only. No statistic was ever computed *at* the frame's scale. See the next row and D2. |
| P4 the dome (radial symmetry) for the morning metal mine | Entered at all 13 radii as an alternative signature: 335 against 317. The report says "we could only give it all radii, since C6 did not deliver a scale". | **No.** C6 did deliver one: by the lab's own table, within ×1.25 in 95% of morning frames, which are the frames the dome is for. Measured here with the target-free scale (§2.1): the dome puts 26 of the 31 missed morning metal AT boxes among the five strongest maxima of their frame. That it converts into few answers is a second fact, also in §2.1. |
| P4 per-object curves | `site_curves`, §8.1 of the report. | **Yes**, and it is the best table of the report. |
| P2 the annotator: P(box \| mine in view) | Layouts rebuilt, every error accounted (C11). The law was fitted against size and class only (`work/r2/pipe/visibility_law.py`); the rebuttal had committed to "size in pixels **and visible contrast in the frame's units**". Conclusion drawn: "an annotator law does not transfer even within January". | **Half.** With the operator's own visible evidence and radius as covariates the law does transfer (held-out log-loss 0.284 / 0.117 / 0.182 against 0.376 / 0.260 / 0.398 for a constant; §2.2). The lab's conclusion is about size and class, not about an annotator law. Used as a factor it does not lower the count, so the lab's decision not to build it stands, for another reason. |
| P3 closed convex outline | Built by dynamic programming, evaluated **only at the peaks of the ring statistic**, centre not refined (`outline_results.md`); 128/131/57 against 135/120/62. | **For "a freer curve fits clutter": yes** (it beats the ring on 27% of non-mines and 9% of mines). **For squares and border-cut bodies: no**, and the lab says so itself (§8.1): no candidate sits at the centre of such a body, so the outline was never asked the question. |
| P5.2 brightness extremum for the smallest mines | Not built, argued ("one more reading of the same dot"). | Not a trial, but the argument is **mostly right**: over all near-threshold objects tone and blob cues add nothing (§3.3). It is wrong only in f0191–f0197, where a white top-hat at the mines' size ranks every box among the frame's 11 strongest of about 1,000 maxima and the 10 missed ones at ranks 1–8 (`reviews/P2_tophat.py`, size given from the boxes). Ten boxes. |

The lab's way of trying things has one habit that shaped these outcomes: each idea enters as one more alternative signature at all radii and is judged by the total count at posterior ½. Several of my own measurements below failed in exactly that form, so I do not claim the habit hid a large gain. It did hide the two "no"s of the table.

---

## 2. What is in the images that the model does not contain, or has wrong

### 2.1 The misses are next in line in their own frames, and what outranks them is not an object

Three counts on the organiser's outputs (`reviews/P2_missrank.py`, `P2_oracle_n.py`):

- 149 of the 153 missed boxes contain an object of the operator. Its score has median −1.7 nats (quartiles −3.4, −0.9). It is the top unanswered object of its frame for 40 of them and among the top five for 84.
- At noon, 48% of the missed boxes have **no** unanswered non-mine object above them in their frame and 78% have at most two (morning: 18%, median four above; afternoon: 40%; registered frames, 132 misses).
- Nothing is gained by knowing how many boxes a frame holds: answering the top-n objects with n the true number of boxes gives 73 / 66 / 139 (278 against 291). And the posterior is calibrated in each session separately to about ±0.1 (`reviews/P2_calib_session.py`). So the cut is not the problem. The ranking is.

Now look at what does the outranking: `reviews/P2_fig_rivals_morning.png` and `P2_fig_rivals_noon.png` (`reviews/P2_rivals.py`): for six frames each, the missed boxes next to the frame's highest-scoring non-mine objects. In f0036, f0041, f0046, f0048, f0062, f0067 the missed mine is a dark disc with a bright point at its centre, 12–16 px across, complete and round. Nearly every rival beside it (log-odds −1 to −3, visible evidence 1–7 nats) is a piece of the boundary between straw and shadow: there is no closed thing there. At noon (f0118, f0125, f0138, f0151, f0153, f0146) the missed AP mines are compact bright dots and the rivals are rings of 4–12 px laid on bare ground on which the eye finds nothing. The model's object is "a ring of some radius whose alignment ranks high among the frame's rings"; a chance alignment of tuft edges over part of a circle is such an object. The model has no statement that a mine has an inside.

I tried to turn this into evidence in the obvious way and it did not work, and the lab should know that before it tries. Thirteen statistics of the body (colour contrast of disc against annulus, with and without homogeneity; blob responses; a colour step of one sign all round the rim; the weakest quarter of the rim; region solidity and stability; tone extremity; a thermal blob at its own place), each computed at the lab's object and ranked in its frame, were tested on the 825 mines and 43,716 non-mines with sensor log-odds between −6 and +3. The best (a colour blob response) separates as well as the ring evidence does (AUC 0.815 against 0.791; in the morning 0.76 against 0.65) but adds 4.6% in held-out log-loss, and the best total over the threshold is 293 against 281 for the lab's score (`reviews/P2_results_body.md`). The rivals have blobs too, at the radius the lab gives them.

**The one lead: the frame's scale.** All mines of a frame are seen from one height. The upper quartile of the radii of the objects the operator answers, with no target, has ratio 1.00 to the true AT body radius in the median and is within ×1.25 in 93 / 82 / 71% of morning / noon / afternoon frames (`reviews/P2_results_scale.md`; for answered AT mines the object's radius is the body's, median ratio 0.98). With that scale, five fields were computed over the whole frame at that scale only:

| at the frame's AT scale (target-free) | result |
|---|---|
| dome (my predecessor's radial symmetry), missed morning metal AT boxes | **26 of 31 among the frame's five strongest maxima** (25 with the true scale); `reviews/P2_fig_dome_at_scale.png` |
| the same, in the lab's own tail law of a list of peaks | median evidence 6.4 nats at the missed boxes; the frame's strongest maximum outside every box has median 6.1 |
| dome as an alternative to the ring (visible evidence = the larger; no fitted weight), morning frames only | 91 / 53 / 145; best total over the threshold 276 against 282 |
| the same in all frames | 90 / 53 / 173; best total 284–286 (24 more answers on no box in the afternoon) |
| dome as an additive term, weight fitted on the other two sessions | best total **255** against 282 (113 / 74 / 68 against 113 / 77 / 92); the gain is 24 fewer answers on no box, not more mines found |
| fields chosen on the training sessions instead of by me | best total 303–305: worse than the lab |
| any of the five fields, missed AP boxes at AP scale | at most 12% in the top-k |
| dome, missed noon and afternoon AT boxes | 0 of 3 and 0 of 15 in the top-k |

Read honestly: the lab's reason for not trying the dome at a scale does not hold, the dome at the frame's scale does single out the object that carries the most misses, and it then gives that object the evidence of the frame's best clutter, not more (6.4 against 6.1 nats). The 255 was obtained with a field I picked after seeing the first row; the fair version loses. So the size of this lead is between 6 errors (276) and 27 (255), and its second half is a *negative* evidence the model does not have at all: an answered object with no radially organised structure at the frame's AT scale is less often a boxed mine (D2).

(`scripts: reviews/P2_scale_*.py`, `P2_dome_alt.py`, `P2_dome_alt2.py`.)

### 2.2 A box is a mine that shows in the visible image, and the operator's own evidence says which

The report treats "mine without a box" as something the operator cannot know (§8.2) and tested an annotator law against size and class. In the operator's own evidences the two populations are far apart (`reviews/P2_annot.py`; answered objects):

| | morning | noon | afternoon |
|---|---|---|---|
| visible evidence, median: boxed / unboxed mine / no mine | 9.2 / 5.2 / 6.3 | 16.3 / 6.8 / 7.7 | 13.7 / 6.3 / 5.2 |
| AUC boxed against unboxed, by visible evidence | 0.79 | 0.95 | 0.91 |
| the same by the final log-odds | 0.86 | 0.97 | 0.95 |

An unboxed mine looks to the operator like a non-mine, not like a boxed mine: weak in the visible image. On the crops of the 138 answers on no box (`reviews/P2_fig_noboxanswers_{0,1,2}.png`): in f0017, f0018, f0019 and f0021 the answer sits on a bright thermal blob where the visible image shows a faint dark spot among shadows (the site morning:16, answered 16 times and boxed in 4 frames); at 5 m the same mine is plain in the visible image and still has no box (f0071, score 12.8; f0072), so part of the 62 is plain omission that no law of visibility explains. Of the 62 answers on unboxed mines, 31 were below ½ on the sensors and were raised by the spacing law (as were 34 of the 65 answers on no mine). A law P(box | mine) in visible evidence and log radius, fitted on two sessions, beats the constant on the third in all three rotations (`reviews/P2_annot_law.py`; with visible evidence alone it fails in the morning). Two consequences:

- The target of `PROBLEM.md` ("the boxes … are what is sought, and what your errors are counted on") is "a mine conspicuous in the visible image". Thermal evidence and position in the pattern are evidence of a mine, not of a box. That is why the threshold that is right for mines (posterior ½, calibrated, §6.3 of the report) is 9 to 10 errors above the best for boxes, and why every gain in mine-finding since round 1 came with answers on unboxed mines.
- As a multiplicative factor the law does **not** help: P(mine)·P(seen) ≥ ½ gives 123 / 113 / 73 (309) where a plain shift of the threshold to +0.5 gives 113 / 77 / 92 (282). It removes the weak-in-visible boxed mines (the morning metal AT) with the unboxed ones. So I do not ask for an annotator law in the operator. I ask for the decision to be stated for boxes (D4).

### 2.3 A mine that only the thermal image shows (the May case)

`PROBLEM.md` describes May as green grass and tells that grass "can hide [a mine] in part". In January nearly every boxed mine shows in the visible image, and the model has absorbed that as a fact about mines. Three measurements (`reviews/P2_results_thermal.md`, `P2_implant_evidence.py`):

1. *Real mines, visible image covered* (every box covered with texture of the same frame in the visible image only; thermal untouched; 217 frames). Recall: AT 0.34 (morning 0.63, noon 0.10, afternoon 0.18) against 0.95; AP 0.06 against 0.77; 75 frames answer nothing. By the mine's own thermal contrast z (box against its surround, in robust standard deviations of same-size boxes): 0.41 at z 2–4, 0.62 at z 4–8. At noon an AP mine with z between 4 and 8 is found 0 times in 21.
2. *Synthetic round discs in the thermal image, nothing in the visible one* (grey rendering, disc of the frame's AT radius blurred by 2 px, amplitude c in robust standard deviations of the frame's thermal clutter). Answered: 0 of 360 at c = ±2; 3 of 720 at ±4; 18–20% at ±8, 60 of the 65 in frames whose AT radius is 11 px or more; on twelve frames with an AT radius of 5–14 px, 0 of 72 at c = 8, **51% at c = 16, 94% at c = 32**. At AP size, 4 of 2,160. Standing in the pattern (one spacing from a box) changes little: 22% against 18% at c = 8. For scale, January's real morning AT mines have median c = 6.9, noon 0.4, afternoon 3.6. `reviews/P2_fig_implants_f0203.png` shows what c = 4 and c = 8 look like: at 8 the discs are among the plainest round things of the thermal frame.
3. *Where the evidence goes.* (a) The fitted probability that a mine shows in the visible image is at least 0.99 in 96% of the dev frames (median 0.9984, at its clip 0.999 in 22%), so a candidate with no visible evidence pays a median 6.4 nats before the thermal image is consulted. Of the operator's 1,748 answers, 2 have no visible evidence and 39 have less than 2 nats. (b) A plain disc at c = 8 receives a median 5.0 nats of thermal evidence (10–90%: 2.3–7.0). By plain disc-against-annulus contrast at the right radius such a disc is only the 11th strongest of about 850 maxima of its frame: January's thermal clutter is as strong as it is, and what makes it plain to the eye is its round outline at one size, not its amplitude.

What is right in the lab's model: it does shift. At c = 16 the fitted visible show-probability falls to 0.80 and at c = 32 to 0.69; the zero-inflated mixture works as designed. What is a January number: the starting point of that shift (the Beta prior with its mode at 0.9975, the tight prior on a_V), and a thermal statistic that needs twice January's best contrast to speak alone. If May's grass hides bodies that the thermal camera shows, and the annotators boxed them on the thermal image, these are the mines the operator will miss; nothing in the dev count can show it, because in January the lab's own table (§6.3) has the thermal-alone answers of the morning on mines 26 times out of 26 and almost none elsewhere.

### 2.4 Smaller things

- **The thermal background has a direction** (B2 is false for it). The frame-averaged structure tensor of the thermal scalar has coherence above 0.2 in 47% of morning, 17% of noon and 49% of afternoon frames (median 0.20 / 0.15 / 0.19; the visible image: 0.09 / 0.05 / 0.06; `reviews/P2_aniso.py`): streaks of tufts and, in f0182 and f0194–f0197 (two of them the motion-blurred frames), horizontal streaks. A mine's thermal blob is round. I did not turn this into a statistic.
- **Border.** 20 of the 153 misses are boxes on the frame border (recall 0.78 there); the lab knows the cause (no candidate without a full ring) and has not built the remedy.
- **The metadata.** `run(unit)` does not read `time_of_day`. The one frame-level fact the lab needs and cannot test robustly (two illuminants, C8) is tied to it in all 217 frames (D3).

---

## 3. What I expected and the frames refused

Each of these cost a helper or a script. None lowers the count at the operating point; the lab can skip them.

1. **A lattice.** I expected the zig-zag lanes (f0118, f0151, f0206) to predict a vacancy much more sharply than an annulus. Displacement repetition between neighbouring mines beats the lab's wide ring by 0.23 nats per held-out box (noon 0.53, morning 0.01, afternoon 0.03); in a one-pass replacement it gives 299–300 against 298 for the lab's one-pass law (`reviews/P2_results_pattern.md`). My predecessor's refusal of a lattice stands.
2. **The pattern's extent.** False answers do lie more than 1.5 spacings off the strip more often (42% against 10% of true ones), but that is 21 against 148; being inside the hull of the anchors as evidence gives a best total of 293–302 against 282 (`reviews/P2_hull.py`).
3. **Body cues at the lab's object** (§2.1): 293 against 281.
4. **A second ring at the same centre in another band of radii.** Among near-threshold objects, 49% of boxed mines against 3.3% of non-mines have a concentric partner with 3 nats or more. Given the lab's log-odds it adds nothing (held-out log-loss 0.02160 → 0.02145; best total 282 → 282–288; `reviews/P2_concentric.py`).
5. **An annotator factor** (§2.2): 309 against 282.
6. **The number of boxes per frame** (§2.1): 278 with the true number.
7. **A matched filter with the frame's own thermal spectrum.** For synthetic discs and for real AT boxes it ranks no better than plain disc-against-annulus contrast (median rank 12 against 11.5; `reviews/P2_matched.py`).
8. **Choosing the frame's representation by the fit's own objective.** I hoped the objective J of §4.7 could replace the gate of C8. It prefers one-illuminant colours in 85% of the morning frames (two channels carry less evidence than three, whatever the frame): 287–297 against 291 (`reviews/P2_jsel_run.py`, `P2_jsel_an.py`).
9. **Two-illuminant colours as an ungated alternative signature** beside the ring: 96 / 53 / 174 (323), with the covariance weighting 78 / 51 / 182 (311); best totals 288 and 284 against 282 and 279 (`reviews/P2_alt_run.py`, `P2_alt_an.py`).
10. **A gate from the lab's own model of an illumination edge** (strong edges whose log-colour steps are chromatic and collinear): separates the morning from the other sessions with no overlap and no margin (0.077 against 0.076), and inverts under the lab's recolouring test (`reviews/P2_twophase_gate.py`). No better than the lab's bimodality test.
11. **The scale from the spacing.** The spacing is 4.0 / 3.6 / 4.7 AT body sizes in the three sessions; S said so in the reply and it holds.

Taken together: for evidence of the kind the operator uses (a statistic ranked inside the frame, read at a candidate, plus the distance to the nearest answered object), the January frames are close to used up. That is a result of the lab's two rounds, and I think it is worth saying in the report in those words.

---

## 4. What I would do differently, the boldest first

### D1. Build the thermal half as a sensor that can make a mine alone, and judge it with implants

*What.* (a) Replace "a mine shows in the visible image with probability q_V, the same for all mines of the frame, prior mode 0.9975" by a population with three kinds of mine in each frame (shows in both, visible only, thermal only), the shares estimated in the frame with a prior that is not January's q_V. With independent show-probabilities the thermal-only share is (1 − q_V)·q_Th, which a frame of ten visible mines pins near zero; a frame in which grass hides three mines of ten is not describable. (b) Read the thermal body at the frame's scale (D2): a disc of the AT radius and of the AP radii, with the ring alignment at those radii, instead of thirteen radii each ranked against its own clutter. (c) Make the instrument of §2.3 the lab's: the share of thermal-only discs answered against contrast, per size and session, next to the answers per mine-free composite. Today the half-detection contrast is about 16 clutter standard deviations at 10–20 m; the target is the contrast at which a person sees the disc.

*Why it should work, in the images.* January's morning is the one session where the thermal image shows mines, and there an answer made by the thermal image alone was a mine 26 times in 26 (the lab's table). Real morning AT mines keep 63% recall when the visible image is covered, so the thermal evidence is there; at noon, mines with a thermal contrast of 4 to 8 standard deviations of same-size boxes and no visible evidence are found one time in three (AP mines: 0 of 21). A disc at c = 8 is plain in `P2_fig_implants_f0203.png` and gets 5 nats.

*What it costs.* It cannot be tuned on the dev count, where it will add answers on unboxed mines in the morning (§2.2). It needs the implants as its criterion, and the contrast-only ranking (11th of 850) says amplitude will not do it: the statistic must use the round outline at the known size.

### D2. Two passes: fit the frame, read its scale, then test every object against a body of that size

*What.* First pass as now. Then R̂ = the upper quartile of the radii of the answered objects, and a second fit in which (i) radially organised structure at R̂ (the dome) is a second visible evidence with its own law, read at R̂ only; (ii) its absence at an object of AT size counts against the object; (iii) the thermal contrast is read at R̂ and at the AP radii; (iv) the size prior of C6 replaces the free band shares. One number per frame, estimated from the frame.

*Why.* §2.1: the scale is there without targets (93 / 82 / 71% within ×1.25); with it the dome puts 26 of 31 missed morning metal AT boxes in their frame's top five; an additive dome term removes 24 answers on no box at equal misses; the lab's own size law with the true scale is worth 23. The rivals of `P2_fig_rivals_*.png` are rings without a body.

*Risk, stated.* As an alternative to the ring the dome is worth 6 errors, and only if kept to the morning; in the afternoon it adds 24 answers on no box. The 255 is optimistic. I would give this one careful trial inside the mixture (not as a what-if on the final score, which is all I could do) and drop it if the total does not fall below 270.

### D3. Collect the two-illuminant gain with a gate that cannot misfire where it hurts

*What.* The lab's covariance weighting with two-illuminant colours, applied to morning frames, gives 75 / 56 / 149 at the model's threshold and a best total of 261 against 282; at about 90 answers on no box, 100 / 69 misses against 113 / 77 (my re-run of the lab's switches, `P2_alt_an.py`; the lab reports the same). It was rejected because the bimodality test has a margin of 0.013 and a misfire doubles a frame's errors. Three replacements failed here (§3.8–3.10). What is left is plain: require **both** the bimodality test and `time_of_day == "morning"` from the metadata the operator is given and does not read.

*Why.* In the 217 frames the two-phase frames are exactly the 75 morning frames; long cast shadows are a fact of a low sun. With the conjunction the measured harmful misfires (13 afternoon frames under recolouring, 4 under JPEG) cannot happen, and when the bimodality test under-fires in a morning frame the operator is the present one. It is a January rule in part, and I say so: a clear May afternoon with long shadows would be left to the present operator, which is the status quo, not a loss.

### D4. State the decision for boxes

*What.* The report's reliability table gives P(box | posterior): 0.34 at 0.50, 0.58 at 0.69, 0.73 at 0.88. Answer when P(mine)·P(box | mine, this posterior) ≥ ½, with the second factor read from that table (two numbers), or simply report the operator at the threshold where P(box) = ½, about +0.5.

*Why.* §2.2: the unboxed mines are the ones weak in the visible image and are, to the operator, indistinguishable from clutter near the threshold; `PROBLEM.md` counts boxes. It is worth 9 errors alone (282) and 21 more with D3 (261 at +0.75). The lab declined a threshold "read off §6.2" as a January number; the priors of a and q, the number of mines in view and the two spacing laws are January numbers of the same standing, and this one is the model's statement about the thing that is sought.

### D5. Judge statistics by what they detect, not by the dev count

Twenty-one decisions of the round were taken on the dev count, several on differences of 3 to 7 with three sessions as the only independent units, and the count punishes a statistic for finding mines that have no box. The lab already owns mine-free composites; implants (a disc, a square, a dot of the frame's sizes, in each sensor, at graded contrast) give the other half: detection against contrast at a fixed rate of answers on mine-free frames. With that pair, C3 (cold bodies), C4 (registration), C8 and D1 can each be accepted or refused on what they are for, session by session, and the dev count is kept as the final check it should be.

---

## 5. Files

Scripts (all in `reviews/`): `P2_panel.py`, `P2_crops.py`, `P2_rivals.py` (frames, crops of every error, rivals); `P2_missrank.py`, `P2_oracle_n.py`, `P2_calib_session.py` (§2.1); `P2_annot.py`, `P2_annot_law.py` (§2.2); `P2_thermal_*.py` (helper: covered-visible and implant tests), `P2_implant_evidence.py` (set `CC` for the contrast), `P2_implant_view.py`, `P2_matched.py` (§2.3, §3.7); `P2_body_*.py` (helper, §3.3); `P2_pattern_*.py` (helper), `P2_hull.py` (§3.1–3.2); `P2_concentric.py` (§3.4); `P2_scale_*.py` (helper), `P2_dome_alt.py`, `P2_dome_alt2.py` (§2.1, D2); `P2_jsel_run.py`, `P2_jsel_an.py`, `P2_alt_run.py`, `P2_alt_an.py`, `P2_twophase_gate.py` (§3.8–3.10, D3); `P2_aniso.py`, `P2_tophat.py` (§2.4, §1).

Helpers' reports: `reviews/P2_results_body.md`, `P2_results_pattern.md`, `P2_results_thermal.md`, `P2_results_scale.md`. Figures: `reviews/P2_fig_misses_{0,1,2}.png` (the first 144 misses, visible | thermal), `P2_fig_noboxanswers_{0,1,2}.png` (the 138 answers on no box), `P2_fig_rivals_morning.png`, `P2_fig_rivals_noon.png`, `P2_fig_dome_at_scale.png`, `P2_fig_implants_f0203.png`, `P2_fig_thermal_tests.png`.

Limits of this review. Every count that changes the lab's score here is a what-if on the lab's final objects (a term added to the final log-odds, with the spacing law not re-run), not an operator; weights, where there are any, were fitted on two sessions and applied to the third. "Mine without a box" and "no mine" come from the lab's layouts, built from the boxes. The implant tests use the lab's grey arc-length rendering, on which the operator's baseline is 98 / 81 / 128. The covered-visible test may leave some visible structure of the paste. What the eye sees in the rival sheets is my judgement of twelve frames. One number in passing for referee E: my helper recomputes the lab's one-pass spacing law at 94 / 70 / 134, one answer on no box fewer than the 135 reported; I did not pursue it. I did not check the lab's proofs, its reported numbers or its compliance with the rules.
