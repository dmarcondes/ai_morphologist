# Review E (evidence), round 2

Reviewer E. Mandate: re-run the code and re-measure the claims, re-estimate the constants as the report says they
were estimated, judge the found and missed mines against the frames and the targets, check the rules.
Material: `reports/FINAL_REPORT.md`, `reports/HISTORY.md`, `reports/RESPONSE_1.md`, the round-1 reviews and replies
(my predecessor's `REVIEW_E_1.md` and `REVIEW_E_1_reply1.md` first), `work/STATE.md`, `work/r2/` (pipeline,
tables, runs, tests, layouts), `operators/final/`, and the organiser's run `organiser_runs/round_2/`.
My scripts are `reviews/E2_*`, and each finding names the one that produced its numbers. Helpers wrote
`reviews/E2_repro_results.md`, `E2_crops_results.md`, `E2_const_results.md`, `E2_spacing_results.md` and
`E2_green_results.md`, and I checked their key numbers against the lab's files. Scratch outputs are under
`/tmp/revE2/`, and the script named beside each one regenerates it.

I looked at every error tile of the organiser's run myself: 153 missed boxes on 13 sheets and 138 answers on no box
on 12 sheets (`reviews/E2_crops_tiles.py`; ids M001–M153 and F001–F138 in `reviews/E2_crops_errors.tsv`, in
frame order). I also looked at 48 control tiles of found mines and at full frames where a tile was not enough.

## Verdict in brief

**What is solid.** The numbers are honest and reproducible.
- The organiser's 91 / 62 / 138 equals the lab's run bit for bit, and evaluators written from `PROBLEM.md` reproduce
  it frame by frame (finding 8).
- Every constant estimated from the data reproduces to its printed precision (finding 6).
- Every commitment of the rebuttal was built and measured, with the partial exceptions listed in §11.
- Several things the lab says it does not know are now known: the cause of the "green recolouring" cost is found,
  and it is a real exposure for May (finding 2).

**Where the account is weak.**
1. The whole gain of the round against boxes comes from the spacing law. The law is protected for May by a
   "regularity test" that random points pass about half the time, and no test the lab ran exercises it (finding 1).
2. The operator turns isolated chromatic outliers into confident rings (finding 2).
3. Answers on no box tripled, and on mine-free composites they doubled. This comes from the new sensor stage, not
   from the spacing law, and the lab adopted it against its own stated rule (finding 3).
4. Several statements of the report are contradicted by its own files or rest on a figure a referee withdrew
   (finding 5).

---

## 1. The round's gain comes from the spacing law, and the law's guard for May is not a test

**What the numbers say.** The gain is the spacing law's alone:

| operator | AP / AT / no box | sum |
|---|---|---|
| round 1 | 149 / 128 / 45 | 322 |
| round 2, sensors only (before the spacing law) | 118 / 107 / 101 | 326 |
| round 2, final | 91 / 62 / 138 | 291 |

All three rows are reproduced by `reviews/E2_spacing_run.py`, on the lab's own outputs.
- On dev the law applies in 176 of 217 frames. It admits 151 objects and removes 42.
- Of the admitted objects, 86 are boxed mines, 31 unboxed mines and 34 on no mine. Of the removed answers, 14 were
  boxed mines, 9 unboxed mines and 19 on no mine (`reviews/E2_spacing_results.md`).
- The gain is not even across sessions. Noon gains most (AP misses 70 → 48). The afternoon is a net loss against
  boxes (74 → 90; report §7 C5). Morning and afternoon add 18 and 24 answers on no box.
- So the law is what the dev count bought. The leave-one-session-out check confirms it carries over between the three
  January sessions (300 against 291, §6.5).

**Why the report's protection does not hold.** Report §9 says that if May shows another laying pattern, "the
regularity test (cv < 0.5) switches the law off when the answered objects are not regularly spaced". It does not.
- *Random points pass it.* For points uniform in the frame, the nearest-neighbour distance is Rayleigh-distributed,
  with cv = 0.52 on average. The report quotes this number, but the threshold of 0.5 sits right next to it. Uniform
  points pass the test 67% of the time with 4 anchors, 49% with 8 and 36% with 20. Points that may not overlap
  (20 px hard core, a closer model of clutter objects) pass 52–59% of the time, and 70–97% with a 40 px core
  (`reviews/E2_cv_null.py`, `/tmp/revE2/cv_null.txt`).
- *On dev it lets almost everything through.* 94% of the dev frames with ≥ 4 anchors pass cv < 0.5. Only 59% would
  pass a one-sided 5% test of regularity against non-overlapping random points of the same number
  (`reviews/E2_cv_dev.py`). The null 5% quantile of cv is 0.12 at n = 5, 0.23 at n = 8 and 0.30 at n = 12. Even in
  January, the anchors of four frames in ten are not shown to be regular. The law is applied to them as if they were.
- *None of the lab's tests touch the law.* The law needs four anchors.
  - On the few-mine composites it runs in 22 of 194 frames, on the mine-free composites in 4 of 217
    (`reviews/E2_spacing_results.md`).
  - So "on the composites the law rarely applies and changes nothing" (§7 C5) is true, but it is not evidence of
    stability.
  - In the 4 mine-free frames where it did run, the false answers had cv 0.11–0.46 and passed.
  - No test in the report shows what the law does to a frame whose answers carry no pattern, or a different one.
- *Its constants are January answers matched to January boxes.* The two laws (m, σ, η) are read from boxes labelled
  "answered" or "missed" by the sensor stage of the January operator (`work/r2/pipe/hyper_layout.py`; reproduced
  exactly, `reviews/E2_const_results.md`).
  - They are the only constants that, to be estimated, need the operator run and matched to the targets (§6 below).
  - The missed-mine law (η = 0.015) gives an unanswered object that is not about one spacing from an anchor a penalty
    of about −4 nats. It gives an object at the right distance up to +3.
- *Answers on unboxed mines are made by construction.* 31 of the 62 "answers on a physical mine without a box" were
  put there by the law. It places answers where the pattern predicts a mine, so it is no surprise they fall on sites
  of the layout.
  - `PROBLEM.md` defines the boxes as where the annotators *saw* a mine. An answer made by the pattern where the image
    shows too little for a sensor answer is the case most likely to be unboxed.
  - The posterior table of §6.3 is "calibrated against physical mines". Partly this measures that the pattern law
    agrees with the pattern the layout was built from.

**What I would do.**
1. Replace cv < 0.5 by a test of regularity at a stated level, against the null law for the frame's n (computable
   in the frame by simulation, without targets). Report in how many dev frames the law then applies and the triple.
2. Test the law where it can fail. One way: give it the sensor answers of each dev frame, then replace the anchors by
   (a) the same number of non-overlapping random points, and (b) the frame's anchors rotated or sheared to another
   lattice. Count what it admits.
3. Bound the law to the hull of the anchors, which §8.3 already names as missing.
4. Report the triple with and without the law, per session, as the headline. The sensors-only operator is what May
   is guaranteed to get if the pattern does not hold.

## 2. The cost of the "green recolouring" is found: whitening turns chromatic outliers into rings

The report's visible stress test 'vis_green' (an invertible affine map of the colours, then rounding and clipping to
8 bits) moves the triple from 91 / 62 / 138 to 106 / 71 / 192, and §6.4 says "we do not have the cause". It is now
found (`reviews/E2_green_results.md`, scripts `E2_green_*.py`, all 217 frames):

| input | AP / AT / no box |
|---|---|
| original | 91 / 62 / 138 |
| vis_green as the lab builds it | 106 / 71 / 192 |
| same map in floating point, no rounding, no clipping | 91 / 62 / 138 (no answer changes; largest score change 0.012) |
| clipped, not rounded | 102 / 75 / 169 |
| rounded, not clipped | 97 / 61 / 151 |

So Proposition 1 holds exactly, and the cost is the clipping and, to a lesser degree, the rounding. The mechanism:
1. In January frames the colours spread about 45 grey levels along brightness but only 2–3 along the colour
   directions. The whitening of §4.1 therefore magnifies a colour change 16–23 times more than a brightness change.
2. Near-black specks of 1–4 pixels, about RGB (10, 3, 0), are mapped to negative values and clipped. A brightness dip
   becomes a strong colour spike.
3. The visible statistic at four such specks of f0090 rises from 7–11 to 20–23 nats.
4. Of the 110 new answers on no box, 83 lie within 3 px of a clipped pixel. For random points the share is 8%.

**Why it matters.**
- This is referee M's objection of round 1: the weakest colour direction is brought to unit variance together with
  its noise. The response answered it with a floor "at the noise variance" that never binds (C10). The relevant
  "noise" is not Gaussian sensor noise but outliers: clipped, saturated or dead pixels, and JPEG chroma blocks.
- The JPEG-40 row (+103 errors) is very probably the same exposure.
- May frames will differ in colour: green grass, a stronger colour spread, other saturation. That is unmeasurable
  here, but the mechanism is general.
- It is also an error that surprised the lab, in the sense of `LAB_PROMPT.md`.

**What I would do.**
- Bound the condition number of the whitening, for example by flooring the eigenvalues at a fraction of the largest,
  read from the frame's colour quantisation, or by Winsorising the whitened colour deviation per pixel.
- Measure it on all the visible stress rows, and per session on dev.
- State the remaining exposure for May in §9.

## 3. Answers on no box tripled, and the mine-free test doubled, from the sensor stage; the stated rule was set aside

- The organiser counts 138 answers on no box against 45 in round 1. They rose in 67 frames and fell in 7
  (`organiser_runs/round_2/ERRORS_VS_round_1.csv`).
- On the mine-free composites the operator gives 149 answers on no box against 81 for round 1
  (`work/r2/tables/tests_final_r2.md`; reproduced by `reviews/E2_spacing_run.py`).
- This comes from the sensor stage (C1), not from the spacing law: 153 answers before the law, 149 after. Per frame
  that is 0.71, and 1.11 in the morning.

The rebuttal's rule was to adopt a change only "without worsening the tests of C2". C1 worsened the mine-free test
and the morning (138 → 155 against boxes, sensors only), and was adopted as a "correction". The report says so in
§6.4, and I credit the candour. But the consequence for May should be stated where the reader looks for it:
- The prior on the number of mine candidates has a floor: the expected number is at least 3.9 candidates, about one
  mine, in every frame (Proposition 8 ii).
- In the 43 mine-free frames where the fit settles at λ ≥ 8, the operator gives 2.4 false answers per frame
  (`reviews/E2_spacing_results.md`; a correlation, not an isolated effect).
- The test sealed in May counts these as errors, whatever their posterior against physical mines.

The threshold sits in the same place. The model's threshold, posterior ½ of a *physical mine*, is 9 errors above the
dev minimum against boxes (282 at +0.5, §6.2). It is a principled choice and the report states it. But `PROBLEM.md`
counts errors on the boxes, and in January one answer in four or five between posteriors 0.4 and 0.95 falls on a mine
without a box. The report should say plainly that the operator is calibrated for a quantity that is not the one
counted.

**What I would do.**
- Measure the prior's effect directly: re-run the mine-free and few-mine composites with the Gamma prior on the
  number of mines at half and double weight, and with a prior that allows zero mines.
- Give the mine-free count per session in §6.1, not only in §6.4.

## 4. The errors, judged on the images

My reading of the tiles, group by group, with the lab's attribution to physical mines (`reviews/E2_crops_errors.tsv`
joins the lab's account; 136 of 153 misses and all 138 answers matched).

**Misses (153).**
- **Morning metal AT dome (morning:10, 27 of 50 views missed).**
  - *What the tiles show.* Many of these are crisp grey domes with a bright centre and a complete rim, of 11–13 px
    half-size, lying *wholly* inside the blue shadow phase: M019 and M020 (13.2 px, scores −1.24 and −2.34), M050
    (11.5 px, −0.21), M054 (13.2 px, −0.04), M025, M028. The thermal image is flat or shows a faint ring.
  - *What the report says.* §8.1 (b) attributes these to "the rim crossed by the edge of a shadow in most views (S §2.3:
    recall 0.20 when crossed, 0.73 when wholly in shadow)".
  - *Why that does not stand.* Referee S withdrew that figure in the reply (`REVIEW_S_1_reply1.md`, correction 3): it
    was a size effect. At equal size, recall falls with the *share* of the rim in shadow, and a fully shadowed rim at
    9–13 px does no better (0.33) than a crossed one. The tiles agree with the corrected version, not with the
    report's. A rim wholly in shadow is lost in this operator too.
  - *Remedy.* The two-phase coordinates of C8, which recovered 9 of these views on the sensors alone, are the relevant
    remedy; the report is right that they are the largest gain left.
- **Noon cold metal AP disc (noon:15, 15 of 27).** M066–M069 are pale grey discs of 9–11 px with sharp rims over a
  plainly *cold* thermal disc, missed at −0.7 to −2.4. M071–M074 are smaller views of the same object. The cause is
  stated and three remedies were built (C3). I agree with the report's status: cause known, remedy not good enough.
- **Morning dark discs over a cold spot (morning:12 and AP plastic in shadow).** M008–M010, M049, M051–M053: plain to
  the eye. Status as in the report.
- **Morning metal AP and plastic AT with a strong hot body offset from the visible object.** M004 and M006 (AP metal),
  M030, M039 and M046–M048 (AT plastic): the hot blob is the strongest local thermal object, partly outside the box.
  M030 scores −6.6 with a strong hot blob inside its box. The report files these under (a)/(d). Two of them are a
  different, fixable error, described under "Answers on no box" below.
- **Afternoon small AT plastic, f0191–f0197 (M132–M141).** They are bright compact blobs of 4–5 px half-size on
  uniform grey ground, among the brightest objects of their tiles.
  - *The report's position.* §6.3 declines a brightness-extremum evidence for them as "one more reading of the same
    dot" and does not measure it.
  - *The evidence against.* My predecessor measured that a plain |DoG| response ranks most of the missed AT mines of
    f0191–f0197 within the top 10 of their frame (`reviews/E1_blobrank.py`).
  - *Status.* An unbuilt remedy with evidence that it would work: unfinished work by the lab's own definition, not a
    size limit. Note also that the "11 mines in five frames" of §6.3 are mostly AT plastic mines, seen small, not AP
    dots.
- **Small noon AP dots (M077–M110, 2–5 px).** Here the report's cause holds: tiny bright or dark dots among similar
  straw tips and stones, and a thermal image that does not resolve them. I would not ask for more than the report
  gives.
- **Afternoon bright AP metal (M117, M120, M121, M122).** These are bright white irregular objects, among the brightest
  of their tiles, missed at −4.6 to −0.02. This is one of my predecessor's four groups: 11 of 46 missed against 15.
  The report attributes nothing new to them; the outline of C9 did not help.
- **Border and non-circular bodies.**
  - 20 of the 153 missed boxes touch the frame border, against 4% of found boxes.
  - M152 (f0215) is a square AT mine of 29 px half-size, plain in both images, with an L-shaped thermal rim, missed at
    −3.35. It is the largest object missed in the dev set.
  - The report's diagnosis (§8.1: the candidates assume a centre with a complete ring) is right.
  - The figure "58–85 misses on non-circular bodies" (§1) should be 58 of 254, as P corrected it in the reply.

**Answers on no box (138).** The lab's layout puts 62 on physical mines without a box, 65 on no mine, 9 in
unregistered frames and 2 "second answers in a box". My reading:
- **On unboxed physical mines.** The highest-scoring are the morning:16 AP metal (F062 at 12.8; F001, F004, F063,
  F064, F066 at 4.5–8.8), a dark-green ringed disc with a hot crescent, boxed in 4 of the 49 frames that show it. Then
  morning:5 (F055–F060 at 5–9.4, a dark disc with a strong hot body, boxed in 44 frames). These look like the boxed
  views of the same objects. Many lower-scoring morning answers (F007, F008, F010, F013–F020, F037–F039) are compact
  hot blobs with a small dark visible feature at the rarely boxed AP metal sites morning:16/18/21. They are the
  mirror image of the misses M004 and M006, which are boxed.
- **Two of the "answers on no box" are found mines answered 3–4 px outside their box, on the thermal blob.**
  - F032 (f0041, score 2.80) is 4 px from the box of the missed M030. The lab's account files it "on no mine".
  - F128 (f0210, 4.60) is 3 px from the box of the missed M148. The account files it as a "second answer in a box",
    but it is the only answer of that mine.
  - F099 (f0187) is 12.6 px from the box of the missed M129 (3 px half-size), on that mine's offset hot body.
  - So two to three mines are counted as two errors each because the object takes the position of its founder, and
    the founder was the thermal peak.
  - *Remedy.* Place an object at its best visible member when it has one, or at the centre of its extent. Correct the
    labels in §6.1 and §8.3.
- **The equipment of f0043 (F033, 11.06) and its neighbours F034 and F035.** As the report says (§6.3): nothing in the
  model lowers it.
- **Frame border and seam.** F065, F078, F093, F094, F107, F116 and F138 lie within a few pixels of the border.
- **Noon pale stones and objects** (F073, F079, F081) **and noon small ringed dots** (F080, F082, F083, near the
  rarely boxed noon:20 AP metal).
- **Afternoon gravel dots in f0195–f0197** (F109–F114) and warm patches (F086, F087, the "hole").

## 5. Statements of the report that its own files contradict, or that rest on withdrawn figures

1. **§2: the layouts are "an instrument of analysis only, never in the operator".** The prior on the number of mines
   in view, Gamma(5.39, 0.399), is the law of the layout's sites in view (`work/r2/tables/mines_in_view.txt`;
   reproduced, `reviews/E2_const_results.md`). It is in `PARAMS`. The layouts are built from the boxes. The sentence
   should say what enters the operator from them.
2. **§9: "the regularity test switches the law off".** See finding 1.
3. **§6.5: "eleven numbers … each estimated on two sessions".** `loso.py` re-estimates 14: the priors of a and q, and
   both spacing laws. It does *not* leave out the mines-in-view prior or the 3.4, both taken from all three sessions.
   §5 lists 17 numbers of kind E. LOSO's chain run on all frames gives 91 / 62 / 137, not 138
   (`reviews/E2_const_results.md`). Small, but the text should match the script.
4. **§5: "q_V mean 0.997".** That is the across-frame mean. The prior Beta(8.95, 1.02) puts its *mode* there; its
   mean is 0.897. q_V sits at its clip 0.999 in 190 of the 193 frames used, so the prior's weight of 8 pseudo-counts
   comes from three frames.
5. **§5: "3.4 candidates per mine … from the fit alone".** It is the third number `cbar.py` prints. The docstring
   defines the ratio as the first number, which is 4.0–4.4 in every run. And it is a fixed point of the final
   configuration: runs fitted with the old rate give 3.30–3.32, and only fits that already use 3.4 return 3.4. The
   sensitivity rows (2 and 5) show this does not matter, but "measured" overstates it.
6. **§8.1 (b): the shadow-crossing cause** rests on S's withdrawn figure (finding 4). **§1: "58–85"** should be P's
   corrected "58 of 254".
7. **§6.1 and §8.3: "2 are second answers in a box".** One is; the other (F128) is the only answer of a missed mine.
   F032, filed "on no mine", is the third case (finding 4).
8. **§4.7: "no run reaches the iteration cap (median 21, maximum 77)"** and "the two starts end at the same fixed
   point in all 217 frames".
   - `work/r2/tables/modes_o3.txt` gives maxima of 73 and 68.
   - The starts agree to |ΔL| < 0.01 in 111 frames; in the others they differ by up to 0.35, with no candidate
     changing side.
   - The substance holds; the wording does not.
9. **§4.9: "for every box, ρ to the nearest anchor".** The script measures from the box centre. Measured from the
   anchor the law is (0.000, 0.118, 0.104) against (0.004, 0.123, 0.103), which is immaterial.
10. **Port check.** `check_port.py` compares the final operator with a fresh run of the development pipeline (7e-15).
    It does not compare with the cached runs from which the priors were estimated.
    - Those runs order candidates differently.
    - Through the tie rule of the rank calibration, their evidences differ by up to 0.034 nats, and their candidate
      log-odds by up to 0.21.
    - No candidate and no object changes side of 0.
    - Harmless, but the claim of equality is to the pipeline, not to the runs.

## 6. Constants: re-estimated as the report says, without running the operator against the targets where possible

`reviews/E2_const_results.md` (scripts `E2_const_*.py`): the lab's scripts re-run on copies give byte-identical
tables, and independent code gives the same numbers.

| constant | report's origin | re-estimate | needs the operator matched to the targets? |
|---|---|---|---|
| prior of a_V, a_Th | ML per frame on the targets' evidences, across frames | Gamma(9.06, 107.24), Gamma(1.30, 5.51): reproduced. Choosing the target candidate without any fit (largest U_V + U_Th in the box): a_V Gamma(9.08, 107.6), unchanged; a_Th Gamma(1.43, 6.34) | yes: target = best-L object of a fitted run (c8_A, fitted with no prior; no circularity) |
| prior of q_V, q_Th | same | reproduced; q_V Beta(8.45, 1.07) with the fit-free choice; see §5.4 on mode and mean | yes, as above |
| mines in view | sites in view per registered frame | mean 13.49, sd 5.81 → Gamma(5.39, 0.399), reproduced with my own projection of the sites. By session: (7.49, 0.452), (7.27, 0.614), (4.50, 0.391) | no operator; uses the boxes through the layouts |
| candidates per mine | from the fit | 3.38 on the final fit; 3.30–3.32 on fits with the old rate; a self-consistent number (§5.5) | no boxes; needs the operator's own fit |
| spacing laws (m, σ, η), answered and missed | ρ of boxes to sensor anchors | reproduced exactly from c10_P and from the final operator | **yes**: "answered" = a sensor anchor in the box. These cannot be re-estimated without running the operator against the targets |
| tail of a list: top 30%, at least 40 values; 30% censored | conventions; "up to 0.3 m mines cannot move it" | over the 1,736 lists of the 217 frames, no visible list has more in-box peaks in its tail than it censors (thermal: 8–13% of small-band lists do, inflated by peaks inside large boxes). But 40% of the in-box peaks in a tail lie in its *uncensored* part, about 4% of the values the scale is estimated from (`reviews/E2_tail_censor.py`) | no |
| cv < 0.5; 4 anchors | conventions; "random points give 0.52" | the 0.52 is right (Rayleigh); the inference drawn from it is not (finding 1) | no |
| other conventions (s_ref, band pseudo-count, link, EM starts and stop, clips) | conventions with sensitivities | cannot be re-estimated from the data; the sensitivities in §6.6 are the lab's | — |

Proposition 6 (i) says θ̂ "does not depend on the values of up to m − r mines" if mines are the largest values. In
January about 40% of the mines' tail values are not among the largest, so they enter the scale. This makes the
evidence slightly conservative. The count claim holds; the premise holds only in part.

The constants that cannot be re-estimated without running the operator against the targets are the two spacing laws
and, more weakly, the priors of a and q. The operator's dev count depends on them most (finding 1). LOSO is the right
check, and it costs 9 errors.

## 7. Rules

- **Operator.** It reads only the two images: no `meta`, no `id`, no file. My helper checked this live with a unit
  that raises if `meta` or `id` is read, and with a false May/noon `meta`; the output is the same
  (`reviews/E2_repro_noleak.py`).
  - It is deterministic (10 frames in fresh single-thread processes, bit-identical, twice).
  - Time is at most 3.7 s and memory 329 MB in the organiser's run.
- **Targets.** No constant was settled by a search of the error count.
  - Four selections in the operator were made by looking at a dev count; §7 states 21 decisions.
  - The spacing laws and the priors are explicit parameters estimated with targets (finding 6). That is permitted, and
    LOSO measures the optimism (9 errors).
  - The per-session effect my predecessor asked for "for each adoption" is given for C1 and C5 as wholes, not for the
    sub-decisions.
- **Dataset and literature.** Nothing new since round 1. I found no network access in the lab's code
  (`grep` of `work/` for URLs and HTTP clients), and the report says no May frame was seen. My predecessor's note on
  the literature helper's reading of the campaign papers stands as recorded.

## 8. Reproduction: everything I re-ran reproduces

- **Organiser and lab.** The organiser's 217 outputs are bit-identical to `work/r2/runs/final_r2` and `stage1`, rows
  and thresholds included (`reviews/E2_repro_compare.py`).
- **Evaluation.** Four readings of the matching rule and maximum bipartite matching give 91 / 62 / 138 frame by frame
  (`reviews/E2_repro_eval.py`, `E2_crops_eval.py`). No answer lies in the 0–2 px band, so the tolerance rule decides
  nothing.
  - The lab's `evalmines.py` uses a square ±2 px tolerance where `PROBLEM.md` says 2 px; on these outputs it makes no
    difference.
  - The per-session split 21/44/67, 48/3/18, 22/15/53 matches.
  - The threshold table of §6.2 matches at every row I checked (−1, −0.5, +0.5, +1, +2).
- **Tables.** The C2 rows for the dev frames, the few-mine composites (28 / 23 / 102) and the mine-free composites
  (149) are reproduced from the composites regenerated with the lab's own `testsets.py`
  (`reviews/E2_spacing_run.py`). So are the spacing-law facts (176 frames, 151 admitted, 42 removed). The
  constants are covered in §6.
- **Statements I could not verify.** The thermal rendering and other visible stress rows were not re-run, except
  vis_green (106 / 71 / 192, reproduced).

## 9. Smaller points

- Recall by boxes in the frame (`work/r2/runs/final_r2/report.txt`) is 0.81 for 1–3 boxes against 0.94 for 6–8. The
  few-mine gap my predecessor found is narrowed, not closed. No frame is left unanswered.
- §6.3's "no thermal evidence for seven of the ten" small afternoon AT mines matches the tiles: the thermal image there
  is nearly uniform. But the visible image is not uninformative (finding 4).
- The 19 answers at "six never-boxed places" (§8.3) lie 2.8 to 7.8 AT sizes from the nearest site. "About one
  pattern spacing from a mine" fits four of the six places.

## 10. What became of my predecessor's findings (`REVIEW_E_1.md`, as corrected in `REVIEW_E_1_reply1.md`)

| round-1 finding | status in round 2 |
|---|---|
| 1. The mixture collapses in few-mine frames | **Fixed.** No frame without an answer. f0164 and f0191–f0197 answer 1–9 candidates (`modes_o3.txt`). The few-mine composites give recall 0.78 / 0.87 / 0.89 with 1 / 2 / 3 boxes. The reply's soft prior read from the layouts was built. Cost: more answers on no box on the composites (finding 3). The request to compare each C1 variant on the named frames and composites was met for the base configuration only (`tests_c1.md`). |
| 2. 124 clearly visible misses, four groups without a cause | **Partly.** Noon AT metal 6 → 0 missed. Noon AP metal 33 → 20, morning AP plastic 15 → 11, afternoon AP metal 15 → 11. A catalogue by physical object exists (§8.1). For the morning metal dome the stated cause rests on a withdrawn figure (finding 4). |
| 3. False answers; F008; the hole | **Done as asked.** The count is split by the layout. F008's score is reported (11.1) and the report says nothing lowers it. The hole is answered in 2 of 4 frames. "Out of reach" is withdrawn. |
| 4. Flat thermal: huge scores | **Fixed.** A constant thermal image gives 103 / 226 / 97 with no runaway scores. The three degraded-thermal tests are in §6.4. |
| 5. Constants | **Done.** All corrections were made; the palette constants and k₀/k₁ are gone or reclassified. New constants in round 2: finding 6. |
| 6. Offset hypothesis refuted | Correctly reported (§1). |
| 7. Rules; per-session effect of adoptions | **Partly.** Decisions are counted (21) and LOSO measures the optimism. The per-session effect is given for C1 and C5 as wholes. |
| 8. Reproduction and wording | All wording corrections were made, except those that new text re-introduced (finding 5). |
| 9. Score scale under collapse; thermal-sign table | Moot (no collapse). The signed profiles were replaced by per-object evidence tables (§8.1). |

## 11. The commitments of `RESPONSE_1.md`: built and measured?

| commitment | built | measured | note |
|---|---|---|---|
| C1 (a) background law inside the fit, weights 1 − ρ; GPD tail; second background component | yes; a Weibull tail in place of the GPD | yes (125/118/98; 83/67/311; c1_bg2 no change) | GPD as committed was not built; Weibull stands in for it |
| C1 (b) zero inflation | yes | yes | adopted |
| C1 (c) prior on π | yes (Gamma from layouts) | yes | the prior is in the operator (finding 5.1) |
| C1 (d) convergence, fixed-point proof, two starts, per-frame a, q, π every run | yes | yes (`modes_o3.txt`, `report.txt`) | the per-frame parameters are in `fit.pkl`; run reports give medians only |
| C1 (e) tail dependence | not built | measured (five candidates) | the reason is given; acceptable |
| C1 tables: own-peaks table by band at 4–12 nats | in part | pooled by sensor up to 8 nats (§6.3) | not by band; 12 nats only in `report.txt` |
| C2 few-mine and mine-free composites, renderings, degraded thermal | yes | yes | the composites do not exercise the spacing law (finding 1) |
| C3 thermal: palette position, one-sided, own extent; level sets | yes | yes | not adopted |
| C4 registration | yes | yes | not adopted; "registration with the round-1 statistic alone, ungated" not measured (stated) |
| C5 spacing law, one pass against growth, split of new answers, stability | yes | yes | stability "on the composites" is vacuous (finding 1) |
| C6 frame scale; size law | yes | yes | not adopted |
| C7 ring LR, cap, covariance | yes | yes | not adopted |
| C8 two-phase frame; dome | yes | yes | not adopted |
| C9 closed outline | yes | yes | not adopted |
| C10 colour coordinates, three runs | yes | yes | the floor never binds; the real exposure is outliers (finding 2) |
| C11 layouts, catalogue by object, split of no-box answers, P(box \| mine), remedies for E's four groups | yes | yes | two mislabelled answers (finding 4) |
| C12 corrections, constants tabulated, triple along the threshold | yes | — | the 4096 histogram bins, the rank epsilon and the background-density pseudo-count and smoothing of the spacing law are not in §5 |

The round is complete in the sense of `LAB_PROMPT.md`: every commitment was built and measured, and the two that were
built in another form (GPD as Weibull, the tables pooled by sensor) say so.

## What I ask the lab to report in round 3

1. A real test of regularity for the spacing law (at a level, against the frame's null), and the law measured on
   anchors without a pattern or with another pattern. Headline the triple with and without the law, per session
   (finding 1).
2. A bound on the whitening's magnification of weak colour directions or of outliers, measured on the visible stress
   rows (finding 2).
3. The effect of the prior on the number of mines on the mine-free and few-mine composites, measured directly. The
   mine-free count per session in the main result (finding 3).
4. The cause of the morning-dome misses re-stated on the corrected shadow table; a brightness evidence for f0191–f0197
   built and measured; objects placed at their visible member; the mislabelled answers corrected (finding 4).
5. The corrections of finding 5.
