# Review E (evidence), round 1

Reviewer E. Mandate: re-run the code, re-measure the claims, re-estimate the constants as the report says they
were estimated, judge the found and missed mines against the frames and the targets, check the rules.
Material: `reports/FINAL_REPORT.md`, `reports/HISTORY.md`, `work/` (notes, scripts, tables, runs), `operators/final/`,
and the organiser's run `organiser_runs/round_1/`. This is round 1: there are no earlier replies to start from.
My scripts are in `reviews/E1_*`; each finding names the one that produced its numbers. I looked myself at every
error tile of the organiser's run (277 misses, 45 false answers, `reviews/E1_crops.py`, 30 sheets of 12 tiles
with the visible and thermal crops side by side), at 24 control tiles of found mines, and at full frames where a
tile was not enough (`reviews/E1_frameview.py`). Files cited under `/tmp/` are scratch outputs; the script named
beside each regenerates them.

## Verdict in brief

The numbers are honest and reproducible: everything I re-ran gives the report's numbers to the last digit
(finding 8). The constants are not tuned on the targets, and their stated origins mostly hold up when re-estimated
from the data, with the exceptions in finding 5. The weak part is the account of the errors. Two failure modes
that I can name and reproduce are absent from the report. The first costs about 20 dev misses, and both are risks
for May:

1. the per-frame mixture **collapses to "no mines"** in frames with few mines, and the operator then answers
   nothing even when the mines are the strongest objects in the frame;
2. a **flat thermal image** (and, untested, probably a partly saturated one) gives evidences of millions of nats
   and confident false answers.

Of the 277 misses, 124 are clearly visible objects, and several groups of them have no stated cause (finding 2).
Several claims that errors are "out of reach" are not shown either: "nothing tells these targets from stones" (the
dots) and "nothing in the images separates them from boxed mines" (the false answers).

---

## 1. The per-frame mixture collapses in frames with few mines (not in the report)

**What I found.** In 5 of the 217 frames (f0164, f0191, f0192, f0195, f0196) the EM of §4.5 converges to
a_V = a_Th = 1, the solution with no mine population. Every candidate then gets the same log-odds
ln(π_b/(1−π_b)) ≈ −3.6, the operator answers nothing, and all 12 mines of those frames are missed
(`reviews/E1_em_collapse.py`, output `/tmp/revE_me/em_frames.csv`). In two neighbours, f0194 and f0197, the fit
does not collapse fully, and they lose 8 of their 9 AT mines and give 2 false answers. In all, f0191–f0197 lose 18
of 23 AT mines.

**The mines were found by the statistic and lost by the mixture.** In f0196 (`reviews/E1_inside_f0196.py`) the
four AT mines are bright white blobs of 7–9 px in a uniform grass frame. The two strongest band-0 visible
candidates *of the whole frame* are two of these mines (u_V = 10.4 and 9.1 nats; the next is 7.7). Their log-odds
is −3.63, the same as every other candidate's, because a = 1 makes the evidence count for nothing. f0195 behaves the
same way (a mine at u_V = 8.4, top of band 1 is 8.8). The top u_V of each collapsed frame is 8.8–11.7 nats.

**It is a few-mine effect.** By number of boxes per frame:

| boxes in frame | frames | recall | frames with a_V > 0.5 |
|---|---|---|---|
| 1–3 | 23 | 0.73 | 4 |
| 4–5 | 38 | 0.79 | 2 |
| 6–8 | 52 | 0.90 | 0 |
| 9+ | 104 | 0.84 | 0 |

With 4 mines among ~3,000 candidates, the likelihood gain of a mine component is presumably too small to beat
the prior, and the fit settles on "no mines" (I have not traced the EM path). The report never mentions this. It files these misses under "dots (78)",
explained as "below 4 px the typical target is no stronger than the frame's strongest dot … nothing tells these
targets from stones and straw tips" (§5.2, §6.2 b). For these frames that is false: the visible statistic puts
them at the top. A plain |DoG| blob response also ranks most of the missed AT mines of f0191–f0197 within
the top 10, often 1st or 2nd, among the hundreds to thousands of local maxima of their frame
(`reviews/E1_blobrank.py`; a few rank 27–660 at a mismatched scale). For the noon and afternoon AP dots the same
response does not separate them (median rank 71–205), so there the report's claim may well hold.

**Why it matters for May.** Frames from 5 m show few mines, and the report says nothing about the distribution
of mines per frame in May. A frame with one to five mines has, in the dev data, about a 1 in 10 chance of going
silent. The design premise "never use a January number where the frame can supply its own" fails exactly where
the frame cannot supply its own, because it has too few mines to estimate a.

**What I would do.** (i) Report the per-frame a, π and the collapse rate as a diagnostic in every run. (ii) Give
a_k a prior whose law is estimated across the dev frames, a hierarchical model (estimating the parameters of an
explicit model from the data is allowed). Or bound the mine component away from a = 1 using its across-frame law.
Or, when the fit collapses, fall back to the number-of-false-alarms reading of u that §4.4 already computes.
(iii) Test it on few-mine frames built from the dev frames: crop or mask frames so that they hold 1–3 mines, and
report recall and false answers. The mine-free composites of §5.1 are the same kind of test for zero mines.

## 2. 124 of the 277 misses are clearly visible objects; the report explains only some of them

The lab's own catalogue, carried over by position from an earlier operator
(`work/tables/error_catalogue_final3.tsv`), files 124 misses (45%) as "clear: a distinct regular object". The
report states that the head of the lab looked at about 70 misses. I looked at all 277. My reading agrees with
"clear" for most of these 124, and I would add most of the 41 morning AT-plastic misses (finding 6). What §6.2
does not explain, from the tiles:

- **Noon AT metal (5 misses: M158, M164, M165, M167, M190).** A clean grey disc with a sharp rim and a distinct
  *cold* thermal disc (metal reflecting the sky, as `PROBLEM.md` says), at L between −0.12 and −1.25: under the posterior ½ by less than 1.3 nats. These are
  textbook cases of the model's M1 and M3.
- **Noon AP metal (33 missed of 55).** Pale grey cylinders or small rectangles with a dark core (M115–M118, M120–M125,
  M139–M141, M172, M174, M186), very often over a *cold* thermal patch, plainly visible in the visible image. The
  report's thermal-sign table says 81% of these show "neither" sign. Its z measures the box against the frame's
  noon mottle, which the tiles show is about as strong; the cold patch itself is clear.
- **Afternoon AP metal (M206–M213).** Bright white objects of 10–14 px, among the brightest compact objects of
  their tiles, at L from −0.06 to −6.7.
- **Morning AP plastic (M009, M011, M013–M015, M025, M029, M094, M095).** Dark discs in shadow over a cold thermal
  spot. §1 notes that small plastic AP mines are cold in the morning, but nothing uses it.

None of these is a "dot", and none is out of reach on the evidence of the images. The squares and rectangles of
§6.2 d cover some of them; the rest have no stated cause.

**Few physical objects.** The errors are concentrated on a handful of physical mines seen again and again in
consecutive frames: the morning metal AT dome in f0018–f0070, the noon AP cylinder in f0106–f0111, the bright
AT plastics of f0191–f0197. The report says that the dev data hold few distinct objects (§1) but counts errors
and recall over boxes only.

**What I would do.** Catalogue the final operator's own errors, not those of an earlier version mapped by
position, and give for each class of error the number of distinct physical objects behind it. Treat the four
groups above as unfinished work in the sense of `LAB_PROMPT.md`, with a cause and a remedy each.

## 3. False answers: "14 mines without a box" is over-counted, and "out of reach" is not shown

My reading of the 45 false answers (`/tmp/revE_crops/false_01..04.png`):

| what I see | answers | ids (mine, `reviews/E1_crops.py`) |
|---|---|---|
| a mine-like object without a box, confidently | 4 | F001, F020, F022 (one dark-green disc with concentric rings and a hot thermal ring or crescent, in f0006, f0071, f0072); F045 (olive dome cut by the bottom border, f0217) |
| plausible but ambiguous (pale or green speck with a hot blob, small ring outline, hot square) | 7 | F007, F010, F011, F021, F023, F038, F044 |
| small dark hole or speck with a hot blob, mostly the same two objects over consecutive frames | 11 | F014–F017, F019 (f0066–f0070, which the lab's catalogue calls "possibly an unannotated mine"); F032–F035 (f0160–f0163); F006, F024 |
| small dark dot, nothing in the thermal image | 2 | F036, F041 |
| pale stone | 3 | F025–F027 |
| thermal mottle, nothing visible | 12 | F004, F005, F012, F013, F018, F028–F031, F039, F040, F043 |
| equipment or a person at the frame edge | 2 | F008, F009 (f0043) |
| frame border, shadow | 3 | F003, F037, F042 |
| duplicate (4 px from a box already found) | 1 | F002 |

(45 in all. The boundaries between "ambiguous", "hole" and "mottle" are my judgement from 48 px tiles.)

So about 4 answers are confidently mine-like and unboxed, not 14. For the dark-green ringed disc, the report says
these are "right answers that the targets count as errors" and "out of reach of any operator that finds the boxed
ones". Neither is shown. The object carries no box in any of the three frames, and the literature review notes
that the scene contains ground markers (`work/literature.md` §0). An object that the annotators consistently left
unboxed is, by `PROBLEM.md`, not what is sought. The lab can check whether this object is ever boxed in another
frame of the flight, and what separates it from the boxed mines (size relative to the AT boxes of the frame,
colour).

**The highest-scoring false answer is equipment.** F008 (f0043, a warm body or person on dark equipment at the
frame edge) has L = 12.25, a posterior of 0.999995. The reliability table of §5.3 is measured on the dev clutter; an object
unlike it (a person, a vehicle, a case, all plausible near the field in May) gets the highest confidence the
operator gives.

**What I would do.** Re-count the 45 with the categories above and give, per category, the number of distinct
objects (two holes give 9 answers). Drop "out of reach" for the unboxed disc unless the lab shows that it is boxed
elsewhere or indistinguishable from a boxed mine.

## 4. Robustness: a flat thermal image makes the operator emit huge scores

With f0019's thermal image set to a constant (all channels 128), the operator answers 15 points, all false, with
scores up to **4.6 × 10⁶**, and loses all 9 AT mines it finds on the real frame (`reviews/E1_repro_results.md`
§4, `reviews/E1_repro_lw128diag.py`). The cause: the tail scale β of `BandLaw` (`operators/final/model.py`, line
189) falls to its 1e-6 floor when the band's peak values are tied. Tied thermal values then turn into evidences
of millions of nats, at spurious peaks along two lines of the frame. All-zero and white-noise inputs are handled
(no answer). A grey thermal rendering is handled (8 answers against 9). §5.5 tests "thermal replaced by white
noise" but not a flat, partly saturated or coarsely quantised thermal image, which is the more likely failure of
an uncooled camera with automatic gain.

**What I would do.** Floor β at a value derived from the quantisation of the statistic (for example the
statistic's change for one grey level). Treat a band whose peaks are tied as carrying no evidence. Add to §5.5:
constant thermal, thermal saturated over 30% of the frame, and thermal quantised to 16 levels.

## 5. Constants re-estimated from the data, without running the operator against the targets

`reviews/E1_const_results.md` (scripts `reviews/E1_const_*.py`, figures `reviews/E1_const_*.png`). For each
constant: what the report says it is, and what the data say.

| constant | report | re-estimate | verdict |
|---|---|---|---|
| radii 2–29.1 px | mine radii from 5 to >20 m | box half-sizes 2.2–32.2 px, median 9.5; none below 2, 0.7% above 29.1 | supported |
| σ_v = 1 px | visible resolution ≈ 1 px | no spectral cutoff (not upsampled); blur ≈ 0.5–0.8 px | supported |
| σ_t = 2 px | thermal native 336 px shown at 640 | spectral knee at 0.264 cycles/px across, 0.248 down: exactly 336×256 upsampled | the premise is confirmed; but 2 px is the native pixel spacing, not the measured thermal blur (≈ 0.8–1.2 px). A convention, not "the resolution". |
| k₀ = 25 | "more than the 21 mines; one of each type" | max 16 boxes per frame, so 25 clears the dev maximum. "One of each" is false: f0048 has 13 AT boxes (11 AT plastic against 10 plastic AT types), and f0102 has 7 AP plastic (6 types). | value safe on dev; justification wrong |
| k₁ = min(150, 0.3 n) | POT convention | n ≤ 400 peaks per band and statistic, so 0.3 n ≤ 120 and **150 never binds** | the sensitivity row "last rank ≤ 250" (322, unchanged) tests nothing; say so |
| bands, factor 1.6 | AT ±20% in a frame, AP/AT 0.25–0.7 | these are the 10–90% ranges; 18% of AT boxes are outside ±20%. The AT boxes of a frame fall in 2–3 bands in 107 of 198 frames. | partly; "the band where mines are is learnt" holds loosely |
| evidence window r_b/3 | registration residual, median 3 px | gives 1, 2, 3, 8 px for the four bands; only band 2 matches the 3.2 px median, only band 3 covers the 7.1 px 90th percentile, and the residual was measured on large targets only | partly; widening it does not help (finding 6) |
| w_cap = 5 nats | "Winsorisation at the top 0.7%" (report) / "rank resolved to ~1/4096" (code comment) | e^−5 = 0.67%: the report is right. The code comment is wrong: 1/4096 would give 8.3, and the weight can actually reach 13.8. | convention, correctly described in the report; fix the comment |
| palette scalar R+G+B·clip((G−160)/60) | an increasing function of the camera value | strictly increasing along independently fitted palette curves for all three sessions; 0% of pixels on flat parts. 160 matches where B starts to rise in two of the three renderings; neither 160 nor 60 is derived anywhere | monotonicity supported; constants undocumented |
| "two renderings in January" | §1, §4.1 | **three**: noon's red leg tops out at R ≈ 193–222, against 242–255 in the morning and 233–239 in the afternoon, with no overlap between frames. `work/palette_A.npy` pools morning and noon, hence its zig-zag. | not supported |
| grey test, threshold 4 | — | no grey frame in January (min mean\|R−B\| = 52) | cannot be re-estimated |
| ring half-widths, annulus 1.3–2r, quantiles 0.90/0.99 of ℓ_r, EM start and priors, link level −2, 5×5 peak filter, 4096 bins, 60 EM iterations, context grid step 4 | conventions | — | cannot be re-estimated from the data; they are conventions, as the report says (most are listed in §4.8; about ten in `model.py` are not, see the results file) |

I traced how the conventions were set. The weight cap 5, the palette constants 160/60, the 4096 bins and the
1.3–2 r annulus are already in `operators/v1/core.py`, before any operator was scored. They were not moved
afterwards. I found no constant settled by a search on the targets, and the report's own disclosure about σ for
the second order is accurate.

## 6. A cause I proposed for the morning AT misses, tested and refuted: the report's account stands

The missed morning AT plastic mines (41 of 480) are dark olive discs with a strong hot patch beside them. The lab's
table gives their best candidate a median u_V of 0.95 against 10.5 for the found ones
(`work/tables/targets_final3.tsv`). I suspected that the visible evidence was being read at the thermal peak,
through the r_b/3 window of §4.4, and missed the disc. A helper tested this (`reviews/E1_offset_results.md`,
scripts `reviews/E1_offset_*.py`; its copy of `detect()` matches the lab's table to 0.005 on all 1,763 targets).
It took the visible maximum inside the box and the thermal maximum in the box enlarged 1.5×, scored them with
the frame's own band laws and fitted mixture, and found:

- even at its best place in the box, the missed plastic mine has little visible evidence: median u_V* = 1.6, and
  6 of 41 reach 3 nats. Its thermal evidence is strong (median 5.8) and the operator's candidate already collects
  it. Found mines: u_V* 9.0, u_Th* 8.9.
- pairing the two maxima lifts only 7 of 41 plastic and 4 of 50 metal morning misses to L ≥ 0, all marginally,
  and 3 of 149 AP misses. Over whole frames it would create about 1.3 new answers per frame outside the boxes.
- the thermal maximum has no consistent direction from the visible one (resultant length 0.11), and lies farther
  than the window from it for found mines as often as for missed ones.

So the window is not the cause. The measurements support the report's own account: the morning visible rim
statistic does not see these discs, though the eye does (§6.2 a, the two-phase background, and §6.2 c, a mine
shown by one sensor only). The metal misses are the mirror case: visible evidence present (median 3.2), thermal
absent (0.6). This strengthens the case for the two remedies the report already names, the phase-conditional
law of gradient energy and the zero-inflated mixture, over any change of registration. The report should say
that the 41 plastic misses belong to (a) as well as (c): they are dark discs in shadow, not only "beige squares".

## 7. Rules

- **Operator.** It reads only its own `model.py`. It does not use `unit["meta"]` or `unit["id"]` and opens no file
  from `data/` (`reviews/E1_repro_results.md` §5). Its answers are sorted by score, at most 975 rows per frame, so
  the `[:5000]` cut never drops an answer. Time ≤ 4.6 s and memory ≤ 330 MB in the organiser's run.
- **Targets.** No constant was fitted to the targets (finding 5). Model *variants* were chosen by their dev error:
  the line vote (422 → 328), founder-based objects (328 → 316) and the plug-in context. The report says so in
  §4.8 and §7. The dev count of 322 is therefore mildly optimistic for a fresh set, by however much these
  selections fitted the dev frames. One point in the stated reason for the plug-in context: the instability it
  avoids (842 errors) appears only when the thermal column is *removed*. With the thermal image replaced by
  noise, the refitted context gives 470, the same as the plug-in (`variants.tsv`: `tf_thermal_noise_emctx`). The
  delivered operator never removes the thermal column, so the plug-in form, 6 dev errors worse, guards against a
  case the operator cannot meet.
- **Dataset and literature.** The literature helper identified the published papers describing this campaign and
  read their text, including the May environment table and the detection results of a trained detector
  (`work/literature.md` §0). It states that no data or annotation file and no Zenodo page was opened; I found no
  trace of network access in the lab's code and cannot verify more. Reading the text of a paper is not a copy
  of the dataset. But `PROBLEM.md` asks for the phenomenon, not methods, and the YOLO results and per-condition
  mAP are methods. The report uses from these papers the mine-type counts, the camera and the remark on January
  noon. The use is disclosed (§9); I note it for the organiser rather than as a breach.

## 8. Reproduction: everything I re-ran reproduces

- **Organiser vs lab.** The organiser's 217 outputs are bit-identical to the lab's run `work/runs/final_r1d`, both
  the answers (1,531) and the full row lists (`reviews/E1_repro_compare.py`).
- **Evaluation.** An evaluator written from `PROBLEM.md` alone (Euclidean 2 px, greedy by score) gives 149 / 128 /
  45, as the organiser does, frame by frame; so do the lab's `evalmines.py` and a maximum bipartite matching. The
  session split 138 / 98 / 86 matches §5.1. No answer lies in the 0–2 px band around a box, so the tolerance rule
  makes no difference here.
- **Determinism.** 9 frames re-run in fresh single-thread processes are bit-identical to the organiser's outputs.
- **Tables.** Every script of §9 that I re-ran on a copy of the lab (`data_facts`, `thermal_signs`, `sweep`,
  `error_table`, `recall_tables`, `calibration`, `catalogue_map`, `reg_offset`, `ring_check`, `minefree`)
  regenerates its output byte- or array-identically (`reviews/E1_tables_results.md`). All 46 rows of §5.4–5.5 equal
  `variants.tsv`, and three variants re-run from scratch (`no_thermal`, `wcap_8`, `k0_15`) reproduce 484, 303
  and 355 with identical predictions.
- **Wording that the outputs do not support** (minor, to correct):
  - §2.2 M5: "never less than 1.4" AT sizes is the 1st percentile; the minimum is 0.81, and 15 boxes are below
    1.4.
  - §1: the afternoon green channel does "not go below 8–15" only at its 1st percentile; its minimum is 0 in 40
    of 59 afternoon frames.
  - §4.3: the target median of A is 2.46–3.8, not 2.5–3.7.
  - §5.1: "1 in 11 morning frames": the only morning answer is on the mirror seam, so 0 of the 11 objects are
    morning ones.
  - §4.8 and §7: `line_vt` and the 328 baseline are in `variants_oldbase.tsv`, not `variants_explore.tsv`.
  - §4.8 says AP/AT 0.25–0.75 where §1 says 0.25–0.7.
  - §5.1 time: "1.6–1.9 s per frame"; the organiser measured 2.5–4.6 s, and the lab's own `summary.txt` gives
    1.7–5.4 s.

## 9. Smaller points

- **The score is not "on the same scale on every frame" when the fit collapses** (finding 1): all candidates get
  the same value.
- **"14 of the 45 are mines"** is quoted in the summary (§0) as a fact; see finding 3.
- **The thermal-sign table (§1)** measures each box against the frame's spread at random places. At noon that
  spread is the grass mosaic, so "81% of noon AP metal show neither sign" understates what the tiles show (finding
  2). A local surround (an annulus of a few box sizes) would be the measure that matches the model's M3.

## What I ask the lab to report in round 2

1. The collapse diagnostic and a remedy for few-mine frames, tested on few-mine composites (finding 1).
2. The final operator's own error catalogue, by distinct object, with a cause for each group of finding 2, and
   the morning plastic AT misses placed under the two-phase background (finding 6).
3. The corrected false-answer count, and evidence for "out of reach" or its withdrawal (finding 3).
4. A floor on β and the three thermal stress tests (finding 4).
5. The corrections of findings 5 and 8 to the text, and the conventions missing from §4.8.
