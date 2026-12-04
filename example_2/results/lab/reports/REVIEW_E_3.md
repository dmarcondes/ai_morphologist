# Review E (evidence), round 3

Reviewer E. My mandate:
- re-run the code and re-measure the claims;
- re-estimate the constants as the report says they were estimated;
- judge the mines found and missed against the frames and the targets;
- check the rules.

**What I read:**
- `reports/FINAL_REPORT.md` in full;
- `reports/RESPONSE_2.md`;
- the round-2 replies, my predecessor's `REVIEW_E_2.md` and `REVIEW_E_2_reply1.md` first;
- `reports/HISTORY.md` and `work/STATE.md` (round 3);
- `work/r3/` (pipeline, tables, runs, final assembly);
- `operators/final/`;
- the organiser's run `organiser_runs/round_3/`.

**How the work was done.**
- Seven helpers re-ran what is mostly computing. Each wrote one file:
  - `reviews/E3_repro_results.md`: reproduction, evaluation, determinism;
  - `E3_const_results.md`: the forty constants of kind E;
  - `E3_crops_results.md`: every error, tiled;
  - `E3_spacing_results.md`: the spacing law and the prior on the number of mines;
  - `E3_stress_results.md`: four altered-input rows and the implants;
  - `E3_trace_results.md`: about 330 numbers of the report traced to files;
  - `E3_minefree_results.md`: the mine-free composites by ladder step.
- Their scripts are `reviews/E3_*.py`, and each number below names the file that holds it. Nothing was written into the lab.
- I checked the helpers' key numbers against the lab's tables, and read `hyper.py`, `model.py` and the gate and ladder tables myself.
- **I looked at every error tile of the organiser's run myself**:
  - 151 missed boxes on 8 sheets and 142 answers on no box on 8 sheets (`reviews/E3_sheets/`);
  - 40 control tiles of found boxes;
  - ids M001–M151 and F001–F142 are in frame order, joined to round 2's ids (`reviews/E3_crops_errors.tsv`).

## Verdict in brief

**What is solid.**
- Everything I re-ran reproduces. The organiser's 90 / 61 / 142 equals the lab's run of the delivered file bit for bit, and an evaluator written from `PROBLEM.md` agrees in every frame.
- All forty constants of kind E come out of the lab's code exactly. The four altered-input rows I re-ran, and the thermal-implant row, reproduce to the answer. The leave-one-session-out test reproduces line by line.
- The operator reads neither `meta` nor `id`, and it is deterministic.
- The rebuttal's twelve commitments were built and measured, with the partial exceptions in §11. The report says plainly that round 3 did not lower the January count.
- What round 3 did achieve also stands: the object-level posterior is calibrated against physical mines (except in its lowest bin, §6).

**Where the account is weak.**
1. **The report presents its gains off the dev frames in a better light than its own tables support** (finding 1).
   - "The operator can say that a frame is empty": on the mine-free composites it makes 146 answers on no box. Round 2 made 149 (−3 ± 34).
   - In the morning these answers rose from 79 to 123. That rise is not on mines: it comes from frames where one real, unboxed mine makes the frame's fit believe in many.
   - Held out against held out, round 3 is +10 ± 13 against round 2. On five degraded thermal renderings it misses 20–38 more AT mines.
2. **The prior on the number of mines with its mode at zero is a choice, not an estimate** (finding 2).
   - The January counts that supply its mean reject its shape by 96 nats (43 after allowing for how frames were selected).
   - The alternative it was judged against was measured on an older configuration.
   - Its cost shows on the images: AT mines that are among the brightest objects of their frame are scored −9 to −12 above 40 m, and three frames get no answer.
3. **The stated decision rule was applied in one direction** (finding 3).
   - An instrument showing harm refused model R and the two illuminants.
   - It did not refuse the registration or the exponential prior, whose instruments show harm of 3–4 standard errors.
4. **32 of the 151 misses are within 0.5 of the threshold, and many of them are plain in both images** (finding 4). About half the answers on no box changed between rounds while the total stayed the same.
5. **Some statements of the report are contradicted by its files, or are numbers with no script behind them** (finding 6).
   - Among them is the same "mean that is a mode" error that was conceded last round.
   - Another is a quoted guard figure that is the worst of 20 random draws. That one is in the lab's favour.

---

## 1. Round 3 is indistinguishable on dev, no better held out, and mixed off dev; the report's summary leans the other way

**What the numbers say.** All rows are reproduced or traced. For the first two:
- the reproduction is in `E3_repro_results.md`;
- the composites are in `work/r2/tables/tests_final_r3.md` and `tests_final_r2.md`, reproduced by `E3_spacing_results.md` §6 and `E3_minefree_results.md`.

| | round 2 | round 3 | difference |
|---|---|---|---|
| dev, at the threshold | 91 / 62 / 138 | 90 / 61 / 142 | +2 ± 12.8 |
| dev, misses at 138 answers on no box | 153 | 152 | **−1** (the report says +0.8: see below) |
| held out (each session answered by numbers from the other two) | 108 / 76 / 116 | 91 / 68 / 151 | +10 ± 13.3 |
| mine-free composites, answers on no box (morning / noon / afternoon) | 149 (79 / 33 / 37) | 146 (**123** / 2 / 21) | −3 ± 34 |
| few-mine composites (1–3 boxes kept) | 28 / 23 / 102 | 32 / 31 / 99 | AP +4 ± 1.7, AT +8 ± 3.7 |
| five degraded thermal renderings (rank, saturation over 30%, constant, two camera renderings) | | | AT +20 to +38, each beyond 2 s.e. (`harness_pairs_final_r3.txt`) |
| visible image covered at the mines (73 frames) | 91 / 157 / 29 | 96 / 181 / 27 | +27 ± 9.6 |

The matched-point difference: the lab's `cmp` reads misses at 138 answers on no box on a grid with 0.2 steps and gets +0.76. Read exactly, it is 152 against 153 (−1), which agrees with the report's own §6.2 (`E3_repro_results.md` item 6). This changes no conclusion.

**What the report says.**
- §0 lists "what round 3 changed … off the dev frames". The first item reads: "the operator can say that a frame is empty: 146 answers on composites without boxed mines, in 31 frames where round 2 answered in 79."
- That counts frames, not errors. In the count of `PROBLEM.md` the mine-free composites are unchanged: 146 against 149.
- §6.4 gives the per-session rates of round 3 (1.64 / 0.02 / 0.36) but not round 2's (1.05 / 0.40 / 0.63). So the reader cannot see that **the morning rose by 56%** while noon and afternoon fell.

**Why the morning rose** (`E3_minefree_results.md`). The ladder of §7, run on the mine-free composites, gives these morning answers on no box:

| step | 0 | 1 | 2 (tail shape) | 3 (object posterior) | 4–6 | 7 (exponential prior) | 8–10 (final) |
|---|---|---|---|---|---|---|---|
| morning answers on no box | 79 | 91 | 133 | 260 | 261–267 | 130 | 123 |

- The exponential prior removes almost all noon and afternoon answers (55 → 3, 66 → 20), but only half the morning ones.
- The rise is not on mines. Answers on unboxed mines are 42 in both rounds. Answers on no mine went from 30 to 67.
- Ten morning composites still contain real, unboxed mines. There the frame's own fit settles on many mines: 39.9 in f0058, against 12.8 on the unaltered dev frame. These ten frames carry 106 of the 123 answers, and 66 of the 67 answers on no mine sit in frames that also have an answer on an unboxed mine.
- So one convincing object drags weak ones over the threshold with it. That is a property of the frame-level fit. A May frame with a few visible mines among clutter is exactly the case where it acts.

**What is real.**
- The object posterior is calibrated against physical mines (0.49 → 0.51, 0.70 → 0.77; `calib_final5.txt`, traced).
- Noon and afternoon empty frames are now left empty.
- The spacing law's guard against patternless anchors works better than the report says (finding 5).

**What I would do.**
- Rewrite §0's paragraph on what changed off dev, row by row as in the table above, with round 2's per-session mine-free rates next to round 3's. Say that the morning rose, and why.
- Report as a model fact the mechanism by which one strong object raises the fitted number of mines and admits weak objects. Measure it with implants: one strong disc plus clutter in an otherwise empty frame, counting answers on no box.

## 2. The prior on the number of mines: the data that give its mean reject its shape, and the comparison was made on another configuration

**What the report says** (§4.8): "We keep the mean and drop the shape: the exponential law is the maximum-entropy law of a positive number with a given mean, and its mode is zero." The alternative is "the Gamma law fitted to the sites in view … gave 388 answers on composites without boxed mines".

**What the files say.**
- *Goodness of fit* (`E3_const_results.md` §2, the repaired layout, 185 registered frames). There are 4 to 21 sites in view, mean 11.54, and no frame below 4.
  - Under the exponential mixing law, 28% of frames would hold 0–3 mines (52 of 185 expected).
  - The Gamma(6.16, 0.534) the lab rejected fits the counts better by **95.8 nats**.
  - Part of the "never below 4" is selection: a frame is registered only when at least 3–4 of its boxes match the map, and 23 unregistered frames have 1–3 boxes. Even with those frames censored, or with the law truncated at 4, the Gamma is better by 43–102 nats.
  - The maximum-entropy argument holds only when the mean is all one knows. Here the data give more than the mean.
- *The comparison.* The 388 and the few-mine 26 / 20 / 168 come from the earlier configuration `ref3`. Changing only the prior in the delivered model (`E3_spacing_results.md` §5):

| prior on μ | dev | mine-free composites (answers) | few-mine composites |
|---|---|---|---|
| exponential (delivered) | 90 / 61 / 142 | 146 in 31 frames | 32 / 31 / 99 |
| Gamma(6.16, 0.534) | 87 / 55 / 147 (−4 ± 8.3) | 332 in 93 frames | 28 / 22 / 158 |

  On dev the two are indistinguishable. On the composites the trade is 186 answers on no box on the mine-free frames, against 13 misses and 59 answers on no box on the few-mine frames.
- *On the images* (my tiles, sheets `miss_07`, `miss_08`).
  - The AT plastic mines of f0191–f0197 are compact white blobs on uniform grey, among the brightest objects of their tiles. Round 2 also missed them, but now they score **−4 to −12.7**: M130 −12.0, M135 −9.2, M136 −11.0, M137 −12.7.
  - f0164, f0191 and f0195 get no answer at all, and the "frames from above 25 m" group went from 15 to 21 misses (`error_groups_final_r3.txt`).
  - The report gives this cause itself (§8.1 e).
- *Off dev.*
  - On the ladder run on the set where the visible image is covered at the mines, this step alone costs AT +91 ± 19.5 (`ladder_instr_cover_100.txt`).
  - Under the camera rendering it costs AT +27 ± 7.3.
  - The report states both.

**My judgement.** The choice is defensible as a statement about May, where empty frames are possible (the launch point of f0043, heights above 40 m). But it is not "estimated from the data", and §5 lists the number of mines as kind E with "the exponential form is the model's". By `LAB_PROMPT.md` a constant whose form the data reject, chosen because of its effect on a test set, is a convention chosen against a test count.

**What I would do.**
- In §4.8 and §5, call the shape a convention, and give its fit to the January counts and the trade measured on the delivered model (the table above).
- The lab's own unfinished item, "a Bayes switch for the prior (field vs empty)", is the form that follows from the data:
  - a Gamma for frames over the field, with the parameters January gives;
  - a point mass at zero with a stated prior share for frames off the field.

  Then the only January-free number is that share, and its effect can be priced on the composites.

## 3. The decision rule was applied in one direction

The rule, stated before measuring (§7): a statement is "adopted if its own evidence supports it and no instrument shows harm". Against that rule:

| statement | own evidence | instrument showing harm | decided |
|---|---|---|---|
| R4 model R weights | held-out likelihood 6 of 6; noon:15 17 → 10; morning:10 28 → 24; dev −11 ± 12.1; held out −21 ± 13.2 | JPEG-40 +25 ± 8.5, on **73 frames only**, one of five visible stress rows (`r4_stress.txt`; the commitment was all frames) | refused |
| R7 a registration | offset found within 2 px in 70% of frames; dev +8 ± 10.4 | answers on no box +14 ± 6.9 on dev; **visible image covered: +28 ± 7.2** (AT +14 ± 4.7; `ladder_instr_cover_100.txt`) | adopted |
| exponential prior | mine-free composites against a Gamma measured on another configuration (finding 2) | few-mine AT +8 ± 3.7 against round 2; covered AT +91 ± 19.5; camera AT +27 ± 7.3 | adopted ("a trade") |
| R11 two illuminants | target views 47 → 30 | +36 ± 8.3 answers on no box on dev | refused |

**Further points.**
- The posterior gate that replaced the 5% test was chosen after the camera and rank-rendering rows showed the test's cost. Those rows are then quoted as evidence for it (−19 ± 8.6, −24 ± 10.6), so they are no longer independent checks of it. The independent evidence is the dev frames (−6 ± 6.9) and the held-out test (−13 ± 7.5): favourable, not decisive.
- My predecessor had asked that the price of the test "be reported as such, not undone by moving the level". The level was not moved; the gate was replaced. I accept that this is a different statement of the model, and finding 5 shows that it guards better than reported. But the report should say that the instruments that motivated the replacement are not evidence for it.

**What I would do.**
- Either apply the rule as stated (the registration would then be refused on the covered set, or the covered set argued not to be an instrument for it), or state the exception and its reason in §7.
- Run model R's stress rows on all 217 frames, as committed, before it is refused a second time.

## 4. The errors, judged on the images

My reading of all 293 tiles. Counts by group are the lab's (`error_groups_final_r3.txt`), and I agree with its grouping except where stated.

### 4.1 Misses (151)

- **Persistence.** 128 of round 2's 153 misses are still missed, 25 are now found and 23 are new (`E3_crops_results.md` §4).
- **(a) Near the threshold, plain in both images.** 32 misses have an answer within 0.5 of the threshold (19 within 0.25), so the misses are not far from the answer. Examples:
  - **M033** (f0044, AT plastic, −0.014, new): a dark disc with a bright hot body inside its box.
  - **M062** (f0077, −0.038), **M097** (−0.20), **M113** (−0.27), **M066** (−0.23): the noon cold AP metal disc. A pale disc with a rim in the visible image sits over a plainly *cold* disc in the thermal image: both sensors show it.
  - **M110** (−0.003), **M094** (−0.031), **M127** (−0.037), **M006** (−0.022), **M030** (−0.031).

  These are not out of reach, and several were found in round 2. Their fate turns on the operating point and on the frame-level fit, not on evidence the images lack. §6.2 shows the price of moving the threshold. What is missing is a statement, per error, that at −0.5 these mines are found and what that costs.
- **(b) Morning:10 metal dome (28 of 50 views).** Crisp grey domes with a bright centre and a full rim, some at 13 px half-size (M018, M019, M051), with the thermal image flat. The report's account (§8.1 a) stands: cause named, three remedies measured, none adopted. My predecessor's correction of the shadow figure is now in the report.
- **(c) Above 25 m (21).** See finding 2. The report's cause is right. What it does not say is that these AT mines are the brightest compact objects of their frames, so a remedy is not "out of reach".
- **(d) Border and large bodies.**
  - M152 (round 2's square AT mine) is now found.
  - But **M150** (f0217, AT plastic, 20 px half-size, cut by the left border, plainly visible with a thermal crescent; −0.72) is a new miss of the same kind.
  - 19 misses touch the border. The level-set check shows that the existing generator puts a component on 15 of the 19. The report's remedy ("use the generator that exists, with a law for its persistence") follows, and is unbuilt work.
- **(e) Afternoon bright AP metal.** M117 (−0.11), M118 (−0.30), M119, M114, M151: bright white irregular bodies, among the brightest objects of their tiles. M125 of round 2 is now found. Status as in the report (§8.1 e lists the seven views asked for).
- **(f) Small noon AP plastic (noon:1, 2–5 px).** Tiny bright dots among similar straw tips and stones, with a thermal image that does not resolve them. I accept the report's account.
- **(g) Morning:12 dark AP disc in frost shade (10 of 15).** Plain to the eye. R11 would find all but one, at the cost stated.
- **(h) Three box slips** (f0014, f0044, f0048): M007, M032 and M038 are boxes on no mine. I agree with S and the lab.

### 4.2 Answers on no box (142)

- **Persistence.** 72 of round 2's 138 persist. **70 are new**, and 53 of the 66 that went away are still answered just below the threshold (`E3_crops_results.md` §4). So at equal totals about half the set turned over: the answers between log-odds 0 and 1 are a churn of the margin. This is what §6.2 shows, now seen object by object.
- **(a) Unboxed mines in the morning.**
  - The most confident answer of the run, **F059** (f0072, 14.34), is a compact hot body with a small dark visible feature, at the unboxed site morning:22. The morning:5 and morning:16 answers (F054 12.3, F057 11.2, F053 10.9, F051 9.2) look like the boxed views of the same objects.
  - 43 of the 64 morning answers on no box are on unboxed or probable mines (`E3_crops_results.md` §3).
  - These are detections that the count of `PROBLEM.md` calls errors. The report says so (§8.2).
- **(b) The person of f0043** (F030, 9.71) and F031 (7.48) in the same frame. The report says nothing in the model lowers it. Under the posterior gate the law can take at most 3.1 nats here (confirmed: P₁ = 0.955).
- **(c) Noon pale stones and dots.**
  - Noon answers on no box rose from 18 to 29, and **23 of the 29 are new**. They are pale compact stones and straw knots, 21 of them on no site.
  - The report gives the reason (§8.3): the old gate refused them as off the pattern; P₁ is now low in their frames. This is the price of a more honest gate, and it should be in §0 next to its gains.
- **(d) A persistent place below an AT metal mine.** F002, F061 and F062 (f0007, f0072, f0073): a dark speck 16–20 px below a found AT metal mine, with a hot streak in the thermal image. It is the "morning place … 1.0 AT from morning:2" of `account_final_r3_offsite.txt`. It could be part of the mine (a fuze or strap) or a separate object; the frames do not tell me which.
- **(e) Afternoon.** Dark rings and dots at the unboxed afternoon:16 (12 answers) and warm patches on no site.

## 5. The spacing law: its guard is better than the report says; its blind spot is clustered clutter

`E3_spacing_results.md`; the lab's `gate_tests` re-run on copies reproduces exactly.

- **"Anchors moved to random places: +16 ± 4.5" is one draw.** It is seed 1, and the ± is a bootstrap over frames.
  - Over 20 draws the cost against no law is **+4.8 ± 4.5** (range −1 to +16): the quoted draw is the largest of the 20.
  - Replacing only the main group by hard-core uniform points gives −1.2 ± 5.0.
  - With patternless anchors the law is close to inert: mean P₁ 0.24, at most 0.4 nats taken on average.
  - **In the lab's favour.** The report should quote the mean over draws.
- **False-pattern rate.**
  - On uniform hard-core point sets P₁ > ½ in 9.3% of sets (11.7% after the main-group selection), against 5.4% for the 5% test.
  - On **clustered** point sets (two or three tight clusters, σ = 20 px) P₁ > ½ in 62–69%, and the 5% test passes in 45–55%. Neither gate distinguishes clustered clutter from a laid pattern.
  - So a May frame whose answered objects are a few clumps of clutter would have the law applied with confidence. I ask for this case among the anchor tests.
- **P₁ means.** The report's "mean 0.64 on dev, 0.21 random" averages over all 217 frames, counting frames without a main group as 0. Over the 189 frames with a group the dev mean is 0.73.
- **The 5% test passes in 115 of 189 frames** under the delivered anchors (the report says 117; 116 in the lab's final3 table).
- **f0043 under the test** is −10.64 with the delivered laws. The report's −17.18 is from the final3 assembly.
- **The afternoon is still a net loss** (+7 ± 2.2); the report says so.

## 6. Statements of the report contradicted by its files, or without a script

All are from `E3_trace_results.md`, `E3_const_results.md`, `E3_repro_results.md` and `E3_spacing_results.md`.

1. **§5: "q_V mean 0.906, sd 0.143"; object q "mean 0.926".**
   - `hyper._moments` builds Beta(1 + mk, 1 + (1 − m)k), whose *mode* is the across-frame mean m. Beta(3.90, 1.30) has mean 0.750 and sd 0.174. The object prior's mean is also 0.750.
   - This is the error conceded in round 2 ("q_V mean 0.997 was a mode") repeated in the new prior. The across-frame averages are also weighted by mines in view, which §5 does not say.
2. **§5: "c = 3.48 … self-consistent".**
   - It is the fixed point of the chain's stage B, which uses round-2 objects (`object_level='max'`). On the delivered operator's objects the same ratio is **2.96**.
   - With c = 2.96 the count is 92 / 59 / 142 (+0 ± 2.9): harmless, but not the operator's fixed point.
3. **§4.6: the tail shapes "of the final statistics".**
   - They were estimated on cache `base`: round-2 statistics, without the registration.
   - On the delivered statistics two thermal bands are 1.08 and 1.09, not 1.07 and 1.08.
   - The session-out spread (up to 0.10) is wider than the pooled intervals (±0.012).
4. **The spacing laws are not the maximum-likelihood fit of the model they enter.**
   - A joint fit of the class-weighted two-component law gains 6.0 nats with the same seven parameters.
   - For unanswered boxes the second component is not identified, and PARAMS holds one (log-normal at ρ ≈ 0.20, weights 0.0011 / 0.0005 / 0.0071) that §4.10 does not report.
5. **§6.3: "objects are calibrated to within about 1.5 binomial errors of each bin from 0.05 to 0.95".** The bin 0.05–0.20 (0.09 → 0.07, n = 2,334) is 3.4 errors off.
6. **§7 R6 b: "with the test +6 ± 2.4; sheared 112 / 100 / 125".** These figures are in the uncited `gate_tests_final3__soft1.txt`. The cited files give +5 ± 2.6 and 112 / 100 / 121.
7. **§7 R2: "M's table reproduced: objects 0.49 → 0.59".** The cited `calib_base_r2.txt` and `STATE.md` say 0.56. The 0.59 of §6.3's round-2 column comes from ladder step 0.
8. **§8.3: "the foreign-body term would take 2.6 more" in f0043.** It is in no file; the only measurement, under the test, is 5.7.
9. **§4.8: "9% do not show in the visible statistic" against "−2.9 nats".** −2.9 nats is 5.5% (median fitted q_V 0.945); 9% is the across-frame mean of the fitted q_V (the prior's mode, item 1).
10. **§6.1: "1.8 s per frame (at most 2.1 s; 0.37 GB)".** The organiser measured a median of 3.0 s, a maximum of 4.6 s and 363 MB. Far inside the limits; the report should quote the organiser's numbers.
11. **"Frames from above about 25 m" has three definitions**, giving 14, 20 and 21 frames (§2 / §8.1 / §6.4). §6.4's "from above 25 m 0.15" uses the 20.
12. **A cited file does not exist**: `instr_final_r3_founder_implants.md` (§7 R8). The data are in `instr_r3_visible_founder_implants.md`.
13. **Numbers with no producing script (rule 3).**
    - Some numbers exist only in `STATE.md` or `HISTORY.md`: 245 / 201, 215–220, 1,064 (level 3 and number of candidates), "14 → 20" (model R above 25 m), "197 @138" (R9), round 2's −6.4 nats.
    - Some are in no file: "random points 0.36–0.52", "37 decided / 26 not", "some 150 objects".
    - Some tables have no script that writes them: `op_check_final_r3.txt`, `modelR_results.md` (§10 names `modelR_fit.py`, which writes another file), `passes_final3.txt`, `offsite_origin_final_r3.txt`, `r4_stress.txt`, `r11_misfire.txt`, `r9_runs.log`.
14. **Smaller points.**
    - The "final5 = final_r3" equality of §10 holds at the threshold; scores differ by up to 0.034.
    - HISTORY rows 37, 44 and 53 carry superseded values.
    - The few-mine composites at half and double prior weight were measured (32 / 30 / 110, 33 / 31 / 83) but not reported.

## 7. Constants: re-estimated as the report says

`E3_const_results.md`. The lab's chain re-run on copies reproduces every PARAMS value. Independent code reproduces the priors, the pattern law and the mean number of mines. For each constant, what estimating it needs:

| constant (numbers) | needs |
|---|---|
| tail shapes (8) | the operator's peak lists matched to the layout (non-mine peaks): **operator run matched to the targets** |
| priors of a, q, candidate level (8) | per-frame ML on the candidates matched to boxes and layout sites: **operator run matched to the targets** |
| object priors (4) | the same on objects: **operator run matched to the targets** |
| spacing laws "answered" / "missed" (14) | boxes classed by whether the operator answered them: **operator run matched to the targets** |
| law of ln cv on a pattern (4) | the operator's own anchors, no boxes; supervised only by the premise "every dev frame is a pattern" |
| mean number of mines (1) | the layout, built from the boxes; no operator |
| c (1) | a fixed point of the operator's own fit, no targets (of a different configuration, §6.2) |

**The constants I cannot re-estimate without running the operator against the targets:** the tail shapes, both sets of priors and the two spacing laws, 34 of the 40. That is permitted (explicit parameters estimated with targets), and the leave-one-session-out test measures their optimism:
- it reproduces exactly: **91 / 68 / 151, +17 ± 8.3**;
- by family, the spacing laws give +9 ± 4.3.

Of the forty numbers, only the spacing laws lose on their own when held out. They are also the numbers that are not the maximum-likelihood fit (§6.4).

## 8. Off the dev frames: what I re-ran

`E3_stress_results.md`: the delivered operator on all 217 frames, with the lab's transform code.

| row | report | re-run |
|---|---|---|
| thermal quantised to 16 levels | 86 / 53 / 226 | 86 / 53 / 226 |
| JPEG quality 40 | 128 / 125 / 137 | 128 / 125 / 137 |
| camera: warm 20%, plateau, linear share 0 | 109 / 210 / 98 | 109 / 210 / 98 |
| recoloured to green and clipped | 100 / 67 / 170 | 100 / 67 / 170 |
| thermal implants, AT size, c = 4 / 8 / 16 / 32 | 0.01 / 0.25 / 0.66 / 0.77 | identical |

**One mechanism the report does not name.**
- Under the 16-level display, the 61 answers on no box in f0193, f0195 and f0196 are confident: median score 3.4, 25 of them at 5 or more.
- They lie far outside the laid field (median 272 px from any box).
- 42 of them are candidates scored −4 to −14 on the unaltered frames.
- In a frame where nothing is strong, the quantised plateaus give compact thermal objects. The object law, which ranks objects against the frame's own list, then turns the strongest of these into confident answers.
- It is the mirror image of finding 1's "one strong object drags others in": the frame-level fit sets its own scale, and it can be set by clutter.

## 9. Rules

- **Operator.** It reads only the two images.
  - 24 fresh single-thread runs on 8 frames are bit-identical to the organiser's, with the true `meta` and with a `meta` that raises when read.
  - There is no file or network I/O.
  - Time and memory are far inside the limits; there were no crashes.
  - R11, the only step that would have read `time_of_day`, was not adopted.
- **Targets.**
  - No constant was found by a search of the count. 34 constants are estimated with the operator run against the targets: permitted, explicit, and held-out tested.
  - The prior's shape (finding 2) and the posterior gate (finding 3) were chosen after measuring on test sets built from the dev frames. They are stated as such, but the report calls the first an estimate.
- **Rule 3.** The numbers of §6.13 have no script that writes them.
- **Dataset.** I found no network code in `work/r3/` (grep for HTTP clients and URLs). The report states that no May frame was seen.

## 10. What became of my predecessor's findings (`REVIEW_E_2.md`, as replied in `REVIEW_E_2_reply1.md`)

| round-2 finding | status in round 3 |
|---|---|
| 1. The spacing law carries the round; its guard is not a test | **Done, then replaced.** The 5% test was built at the fixed level and its price reported (+17 ± 7.4 on dev). It was replaced by the posterior probability of a pattern after the instruments. Anchor tests, mirror test and with/without per session are reported (§7 R6). The guard is better than reported (finding 5); clustered clutter defeats it; the afternoon loss stands (+7 ± 2.2). |
| 2. Whitening turns chromatic outliers into rings | **Built and measured, not remedied.** R5 a was built in both forms I asked for: covariance only (no effect) and with votes (+91 ± 18, morning AT 48 → 112, harmful). Winsorising was built. The rounding share was reported (−2 ± 4.7). The exposure remains (recoloured and clipped +44 ± 11 against dev; JPEG +97 ± 24), as §9 says. |
| 3. Answers on no box tripled; the frame cannot say it is empty | **Partly.** The prior was changed and measured at half and double weight. But the mine-free count is unchanged against round 2 (146 against 149), the morning is up 79 → 123, and few-mine misses are worse (finding 1). Mine-free rates by session and height are in §6.4. |
| 4. Errors on the images | **Dome**: cause corrected (withdrawn figure removed), three remedies measured, 28 misses (27). **Noon cold disc**: 14 of 27 (15). **f0191–f0197**: lightness extremum built (R10), not adopted; the views now score −4 to −12 and three frames are empty (worse). **Afternoon bright AP**: seven views listed; M125 found, the rest missed. **Placement (F032 / F128 / F099)**: R8 built and removed; M030 and the strap found; M129 / F099 still both errors. **F128 as a target slip**: done. **Level-set generator on M152 and the border**: answered (15 of 19; M152 now found, but M150 is a new border miss). **Seam answers**: counted (11 within 12 px). |
| 5. Statements contradicted by the files | **Corrected**, but the q-prior "mean" error recurs in the new prior (§6.1). |
| 6. Constants | **Reproduced**, and LOSO extended to all forty. New points in §6.2–6.4. |
| 7. Rules; per-session effects | **Done.** Paired s.e. by session for the decisive comparison and the law; 37 decisions counted. The rule's application is uneven (finding 3). |
| Reply additions 1–4 (5% level fixed; R5 a in two forms with morning AT; mine-free per session and height; the seven views, F128, level sets, seams) | All four reported, except that the mine-free rates are in §6.4 rather than §9. |

## 11. The commitments of `RESPONSE_2.md`: built and measured?

| commitment | built | measured | note |
|---|---|---|---|
| R1 a paired block bootstrap, by frame and by mine | yes | yes | everywhere |
| R1 b implants: disc and dot, each sensor, per size and session | partly | partly | thermal discs at AT and AP size and visible discs at AT size; no visible AP or dot row; session only for the visible morning |
| R1 c camera rendering | yes | yes | the detail filter is in the code but not mentioned |
| R1 d repaired layouts | yes | yes | §2 restated |
| R1 e every number to a file | mostly | — | exceptions in §6.13 |
| R2 margin per band, exponentiality test, censored count, level 3, number of candidates | yes | yes | level 3 as committed refuted; pooled form adopted; some numbers only in STATE (§6.13) |
| R3 unit through every prior, c to a file, one population, LOSO with c and mean, composites at half and double weight, evidence for "at least one mine" | yes | yes | c is a fixed point of another configuration (§6.2); few-mine half and double weight measured but not reported |
| R4 model R, all frames, with the visible stress rows | yes | partly | stress rows on 73 frames only; refused on one of them (finding 3) |
| R5 a, b with the decomposition | yes | yes | none adopted |
| R6 a test at 5% | yes | yes | replaced (finding 3) |
| R6 b random and sheared anchors; mirror test | yes | yes | random anchors quoted on one draw, the worst of 20 (finding 5) |
| R6 c edge | yes | yes | border loss not repaired, stated |
| R6 d far tail; third population | yes | yes | no effect; f0043 answered again |
| R6 e Prop. 9 conditional; ln ρ spread where the afternoon loses | statement yes | spread **not found** | afternoon still +7 ± 2.2 |
| R6 f with and without, per session | yes | yes | in §6.1 and §7, not in §0 |
| R7 a registration | yes | yes | adopted despite the covered-set harm (finding 3) |
| R7 b, c warm/cold states; palette position | yes | yes | not adopted |
| R8 best visible member; relabels | yes | yes | removed on the implants |
| R9 two-pass scale, dome at k̂ | yes | yes | the over-size answers named in advance (F096 and others) **not reported** |
| R10 lightness extremum | yes | yes | not adopted |
| R11 two illuminants behind the conjunction | yes | yes | the JPEG misfire (fires in 74 of 75 morning frames) is not reported; S's limit is not in §9 |
| R12 corrections | yes | — | with the recurrences of §6 |

The round is complete in the sense of `LAB_PROMPT.md`, except:
- R6 e's ln ρ spread;
- R9's named over-size answers;
- R4's all-frame stress rows;
- R1 b's dot and per-session cells.

Each of these is small, and none is reported as impossible.

## 12. What I ask for in round 4

1. **§0 restated** with the off-dev rows of finding 1, round 2's per-session mine-free rates included. Also the mechanism by which one strong object raises the fitted number of mines, measured with implants in empty frames (findings 1 and 8).
2. **The prior on the number of mines stated as a convention**, with its fit to the January counts and the trade measured on the delivered model. Or better: field-or-empty as a two-component prior whose only January-free number is the share of empty frames (finding 2).
3. **The decision rule applied as stated, or its exceptions argued**: the registration on the covered set; model R on all frames under every visible stress row (finding 3).
4. **For each of the 32 misses within 0.5 of the threshold**, what the image shows and what in the fit keeps it below. For the high frames, the fit's λ against the brightness rank of the boxed objects (finding 4).
5. **Clustered clutter among the anchor tests**, and the random-anchor cost as a mean over draws (finding 5).
6. **The corrections of §6**, every table with a script that writes it, and the organiser's time and memory.
