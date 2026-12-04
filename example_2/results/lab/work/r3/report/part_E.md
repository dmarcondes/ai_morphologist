## 7. The twelve commitments: what was built, what was measured, what was decided

**The rule** (stated in the rebuttal before any measurement). A change is a statement of the model. It is decided
by evidence that speaks of that statement: the objects it was built for, the calibration at the level where it
acts, the instruments of R1. The dev triple is the outcome, reported with the paired standard error of its
difference (blocks of ten consecutive frames within a session; `work/r3/lab.py: boot`, after M's
`reviews/m2_boot.py`), at the threshold and at the matched point fixed in advance: misses at 138 answers on no
box ("@138"). Inside two standard errors a difference is **indistinguishable** and decides nothing; the
statement is then adopted if its own evidence supports it and no instrument shows harm.

**The one comparison that was to decide the count** (pre-stated): the final operator against that of round 2.
**+2 ± 12.8 at the threshold (AP −1 ± 6.3, AT −1 ± 4.7, answers on no box +4 ± 11.1; by session −7 ± 9.4,
+12 ± 7.3, −3 ± 5.4); +0.8 ± 10.0 misses @138. Indistinguishable.** Resampling physical mines instead of frames:
missed boxes −2 ± 6.1. Round 3 did not lower the count. What it changed is what the score means (§6.3) and what
the operator does off the dev frames (§6.4).

**The ladder** (`work/r3/tables/ladder_inf.txt`, `cmp_*.txt`; at each step every dev-estimated number
re-estimated).

| step | triple | against the step before | @138 |
|---|---|---|---|
| 0. round 2 | 91 / 62 / 138 | | 153 misses |
| 1. R3: unit through every prior; priors on the mines in view | 99 / 69 / 122 | −1 ± 7.4 | +2.9 ± 6.5 |
| 2. R2: tail shape per band | 98 / 64 / 154 | **+26 ± 6.8** | +8.6 ± 6.6 |
| 3. R2: object posterior (§4.9) | 87 / 63 / 166 | 0 ± 12.7 | −5.9 ± 6.4 |
| 4. R8: object at its best visible member | 85 / 62 / 161 | −8 ± 4.5 | −2.3 ± 3.2 |
| 5. R6: main group, laws with tail and edge (round-2 gate) | 83 / 61 / 143 | **−21 ± 10.2** | −10.9 ± 5.7 |
| 6. R6: the test at 5% | 93 / 64 / 141 | +11 ± 8.4 | +11.0 ± 6.4 |
| 7. R3: exponential prior on the number of mines | 96 / 66 / 134 | −2 ± 8.6 | +6.0 ± 4.4 |
| 8. R7 a: registration | 90 / 66 / 148 | +8 ± 10.4 | +0.9 ± 8.9 |
| 9. R6: probability of a pattern in place of the test | 89 / 63 / 146 | −6 ± 6.9 | −7.4 ± 4.5 |
| 10. R8 removed: object at its founder (= final) | 90 / 61 / 142 | −5 ± 3.3 | −2.6 ± 1.5 |

Steps 4 and 6 were adopted and later removed or replaced, each after an instrument spoke (R8, R6 a).

**R1. Instruments.** Built: (a) the bootstrap, by frame blocks and by physical mine; (b) implants
(`work/r3/tests/instruments.py`): a disc at the frame's AT or AP size, in either image, at graded contrast in
units of the local clutter's standard deviation, among the frame's real mines (P); (c) a camera rendering (S):
the January scalar with a warm area over 20 or 40% of the frame, re-rendered by plateau equalisation with a
linear share of 0 or 50%; partial cover (P); (d) the layouts repaired (§2); (e) every number of this report is
in a file (§10). Results in §6.4. **The instruments changed two decisions** (R6 a, R8).

**R2. The posterior of an object.** M's two-level table reproduced on the round-2 run: candidates 0.49 → 0.84,
objects 0.49 → 0.59. Then:
- *The margin per band* (§4.6). The labelled shapes exceed 1 in every band and are stable with a session left
  out. On the round-2 objects the step costs +26 ± 6.8 (32 more answers on no box); with the object law above it,
  removing the shapes changes the final operator by −9 ± 5.8 in sample and −6 held out (§6.5): Proposition 10
  absorbs most of it. **Adopted** as the measured law of background peaks.
- *The censored count from the fit*: indistinguishable, calibration not better. Not adopted.
- *Level 3 as committed*, "ranked among the frame's objects of the band": 245 misses @138 against 201 with the
  maximum; a mine seen at 6 px competes in a list of some 150 objects whose tail the mixture cannot estimate.
  **Refuted as committed.**
- *Pooled over the frame*: the ranking of the maximum, under-confident (0.49 → 0.75) because "all objects"
  includes the mines; *with one pass of deconvolution* 0.49 → 0.50, 0.70 → 0.76. **Adopted**: the gate the
  commitment named.
- *Grouping by geometry before the fit* (M): 215–220 misses @138. *The number of candidates of an object as
  evidence*: 1,064 answers on no box (tufts and shadows have as many candidates as mines). *An evidence-only
  statistic with the prior at the object level*: over-confident (0.49 → 0.26). **Refuted or not adopted.**

**R3. The unit through every prior.** Built as M derived it (§4.8). c is defined once (Σ candidate posteriors /
Σ object posteriors, self-consistent at 3.48). The priors of a and q are estimated on one population, the mines
in view, boxed or not: q_V has mean 0.91, not a mode at 0.997. Dev −1 ± 7.4. Composites with the prior at half
and double weight: §6.4. Can the frame say it is empty? Weakly: the gain of the object mixture over "no mines"
is larger on a dev frame than on a mine-free composite with probability 0.98. The session-out test re-estimates
c and the mean number of mines (§6.5).

**R4. Model R for the visible statistic** (`work/r3/tables/modelR_results.md`). Own evidence, for: held-out
likelihood of ring orientations better than ε = 1 in six cases of six; missed views of noon:15 17 → 10, of
morning:10 28 → 24. Count: 92 / 61 / 140, −11 ± 12.1 (@138 −10.3 ± 10.1); held out −21 ± 13.2: indistinguishable,
leaning for. Instrument: **under JPEG at quality 40 it is worse by +25 ± 8.5** on 73 frames (`r4_stress.txt`),
and it loses AT mines in the frames above 25 m (14 → 20). **An instrument named in advance shows harm: not
adopted.** A reader who holds that May's frames are compressed no more than January's would adopt it.
The energy term, with the law of ring means from the frame's rings: +27 ± 10.

**R5. Outliers in the colour metric** (`work/r3/tables/colour3_results.md`). E's decomposition: recolouring in
floating point changes nothing; rounding −2 ± 4.7; clipping +53 ± 12.4. (a) *Pixels at the rails left out of the
moments*: no effect (181 → 178 answers on no box on the clipped set). *And their votes set to zero*: +91 ± 18 on
dev, morning AT misses 48 → 112: 95% of the morning boxes contain a saturated pixel, the mine's highlight.
**Harmful.** (b) *Winsorising the whitened deviation* at the level of the frame's 13 most deviant pixels: clipped
set 181 → 177; dev −9 ± 4.1 with the reference priors, +5 ± 3.3 re-estimated (`remeasure_final.txt`): the 2.2
standard errors were chance. At the 99.9% quantile: 167, at +10 ± 3.4 AP misses. A robust covariance: nothing.
**None adopted: no form removes the exposure it was built for.**

**R6. The spacing law** (`r6_final3.txt`, `gate_tests_final3__final4.txt`, `ladder_instr_*.txt`,
`cfg_on_sets_final3__final4.txt`, `gate_tests_final3__final5.txt`).
- (a) *The test at 5%*, as committed, level fixed in advance and not moved. The law then applies in 117 frames
  (round-2 gate: 186); price on dev +17 ± 7.4. Its price off dev was found by the instruments: with the thermal
  image re-rendered as a camera would, the operator with the test lost 38 ± 14.3 more than round 2 had, and the
  ladder run on that set puts **+53 ± 16.1 on the test alone** (+50 ± 16.5 on the rank rendering): with fewer
  anchors the test cannot reject randomness. **Built, measured, and replaced** by the posterior probability of
  a pattern (§4.10). Against the test: dev −6 ± 6.9 (@138 −7.4 ± 4.5); camera rendering −19 ± 8.6; rank
  rendering −24 ± 10.6; visible image covered −30 ± 12.1; held out LOSO_GATE; composites unchanged.
- (b) *Anchors without a pattern* (final operator unless said). Anchors moved to as many random non-overlapping
  places: 122 / 99 / 123 against 116 / 98 / 114 without the law (+16 ± 4.5; P₁ has mean 0.21); with the test,
  +6 ± 2.4; with the round-2 gate and the laws of the test, 133 boxed mines removed. Anchors sheared and
  staggered into another pattern: 103 / 87 / 138 (with the test 112 / 100 / 125). M's mirror test (unanswered
  objects mirrored through the centre): 30 non-mines admitted against 31 at the true positions, 7 boxed mines
  against 69: **the non-mines the law admits are the chance rate; its mines are real.**
- (c) *The edge.* One weight for all border classes: +1 ± 0.9, and the same admissions of unanswered boxed mines
  near the border (3 of 11, 7 of 15; measured with the test). The border loss M measured is not repaired: there
  the mines lack candidates, not prior. Kept as the model's statement.
- (d) *The far tail and the foreign body.* Under the test the person of f0043 was refused (+12.8 → −17.2); under
  the probability it is answered again (+9.7; §8.3): **the remedy of round 3 for this object did not survive the
  replacement of the test.** The round-2 law removed 14 boxed mines that the sensors answered; the present one
  removes 6. S's third population (8·10⁻⁴ per mine): built; no answer changes on dev; not in the operator.
- (e) Proposition 9 is conditional (§4.10). By session the law is worth −30 ± 14.0, −12 ± 6.0, +7 ± 2.2: **the
  afternoon is still a net loss**.
- (f) *With and without the law*: 116 / 98 / 114 without, 90 / 61 / 142 with: −35 ± 15.4 at the threshold;
  NOLAW_MATCHED misses @138. It admits 92 mines for 31 non-mines.

**R7. The thermal sensor** (`work/r3/tables/thermal3_results.md`, `th3_pairs.txt`).
- (a) *Registration*, ungated, on the delivered statistic: §4.4. Count +8 ± 10.4, @138 +0.9 ± 8.9; answers on no
  box +14 ± 6.9; missed views of morning:6 9 → 5, of afternoon:14 6 → 4, of noon:15 17 → 15, of morning:10
  28 → 31. **Adopted**: the statement is M7, the offset is found, the count indistinguishable.
- (b) *Warm and cold as exclusive states*, each one-sided with its own lists and q, likelihood ratio
  (1 − q_w − q_c) + q_w LR_w + q_c LR_c (M), on top of the object level and the registration: **+44 ± 18.1; @138
  +63.7 ± 14.7: worse.** Noon:15, the site it was built for, goes from 17 missed views to 21; the morning loses
  28 ± 16.6 AT mines. Diagnosis, tested with a signed rim term (still +29.2 ± 11.2 @138): the two states share
  the rim term of Th, and the exclusive form charges a warm mine for the cold evidence of its own rim. As
  alternatives inside one sensor: noon:15 17 → 12; +12 ± 15.8; morning AT misses +10 ± 6.5, beyond the one
  standard error stated in advance as the limit. **Not adopted.**
- (c) *Palette position* in place of τ: exclusive +6 ± 18.6 against the same form with τ; alternatives
  −12 ± 16.1, morning AT +13 ± 5.1. **Not adopted.** M's argument (the reference owes morning mines to the
  stretched hot end of an arbitrary scalar) is confirmed as a fact and does not make the palette position
  better: the morning's warm bodies are where τ is steep.

**R8. Where an object is.** Built: the object at its best visible member. Before the registration: −8 ± 4.5.
After it the cause is mostly gone, as the commitment anticipated: M030 (E's F032) and the strap of afternoon:3
(F128, a slip of the target by S's reading) are found with either placement, M129 (F099) with neither; with the
chain re-estimated the founder's position gives 90 / 61 / 142 against 89 / 63 / 146, −5 ± 3.3. And the implants
showed harm (`instr_final_r3_founder_implants.md`, `instr_r3_visible_implants.md`): of 292 thermal-only discs at
32 clutter standard deviations the operator found 56% with R8 and 77% at the founder; any visible peak inside
the object's extent, however weak, moved the answer off the disc. On the transformed sets
(`cfg_on_sets_final4__final5.txt`) the founder's position gives −22 ± 6.0 with the visible image covered,
+2 ± 3.3 under the camera rendering and +8 ± 3.3 under the rank rendering, the one reading against it. **Built,
measured, removed.**

**R9. The frame's scale, used once properly.** Two passes: k̂ from the answered objects of the first; in the
second, a dome statistic (radially organised lightness) read at k̂ only is a second evidence of the visible
sensor (`dome3_results.md`, `r9_runs.log`). Own evidence: morning:10 missed 28 → 24. Count: +28 ± 14 @138; P's
halves apart: dome present raising only +28 ± 12, dome absent lowering only +44 ± 18. The size prior in place of
the free band shares: 197 misses @138 against 157 (a prior that differs between candidates breaks the list law
of §4.9). Re-estimated under the final inference: +19 ± 15.0, @138 +22.5 ± 14.2. **Not adopted.**

**R10. The small bright body.** A size-selected lightness extremum as a third sensor in the two smallest bands
(`dot3_results.md`). Own evidence: it finds 19 of 50 small noon views and 12 afternoon ones, among them M117,
M125 and M126. Cost: +67 ± 20 answers on no box; re-estimated +57 ± 15.6, @138 +27.7 ± 12.6; its fitted q in
frost is 0.27, not nil. **Not adopted**: S's expectation (3–8 background dots per frame at the level of the
median missed mine) is what happened.

**R11. Two illuminants** behind the conjunction (bimodality and `time_of_day == "morning"`); the colours of
round 2's C8. On the final statistics (`quick_g_two2.txt`, `cmp_final3__g_two2.txt`): 86 / 63 / 184,
**+29 ± 12.7** (answers on no box **+36 ± 8.3**); @138 +3.2 ± 11.1. Its target views, the evidence named in
advance: missed views of morning:6 5 → 2, of morning:12 11 → 1, of morning:10 31 → 27: all for it; its objects
stay calibrated. Of the 33 answers on no box it adds in the morning, 12 are on mines without a box and 18 on no
site. Misfire (`r11_misfire.txt`): on recoloured-and-clipped morning frames the test still fires in 19 and gives
1 / 29 / 18 against 1 / 29 / 10. **Not adopted**: the views are for it and the matched point is indifferent,
but at the operator's threshold the count is against it beyond two standard errors, through answers of which
most are on no mine; and it is the only step that would read the metadata. The closest refusal of the round.

**R12. The report.** §1 carries the corrections, §5 the missing constants, §2 the heights, the annotation and
S's thermal sign, §8 our errors against M's and E's tables. P's sentence, which we said we would write if R2–R11
bore it out: **for evidence of the kind this operator uses, the January frames are close to used up.** Seven
statements about the statistics were built with their evidence named in advance; four moved their target views;
none moved the count outside its noise in its favour.

**Decisions.** 37 statements were decided in round 3: 11 adopted (unit; population of the priors; exponential
prior; tail shape; object law; its deconvolution pass; probability of a pattern; main group; tail of the spacing
law; edge classes; registration), 26 not, among them two we had committed to and built: the test at 5% and the
position of R8. R4–R11 were re-measured on the first assembly (test and R8 in place); neither change touches the
statistics.
