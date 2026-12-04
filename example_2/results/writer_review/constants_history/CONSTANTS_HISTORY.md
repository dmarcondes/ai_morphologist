# History of the constants of the final operator: were they chosen on error counts?

Scope: every constant or structural choice that `writer/REPORT.tex` Table `tab:constants` (lines 841-877) labels
G, C or E (or leaves without a kind), checked against the lab's files. Paths are relative to
`/lab_writer`. "FR3" = `lab/reports/FINAL_REPORT.md` (round 3, delivered);
"FR2" = `lab/reports/FINAL_REPORT_round2.md`; "FR1" = `lab/reports/FINAL_REPORT_round1.md`; "STATE" =
`lab/work/STATE.md`; "sens5" = `lab/work/r3/tables/sens_final5.txt` (one constant changed on the delivered
operator, nothing re-estimated); "sens3" = `lab/work/r3/tables/sens_final3.txt` (same on the superseded first
assembly). Counts are AP missed / AT missed / answers on no box on the 217 dev frames unless said.

Classifications used (as requested):
- **CHOSEN** = chosen/kept on error counts (quote).
- **OTHER-REASON** = alternatives were measured on counts but the lab states another reason (quote both).
- **SENS-AFTER** = sensitivity measured after the choice.
- **NO-TRACE** = no trace of a search found.

## 0. Rules and statements that frame the whole history

- The lab's own rule: `lab/LAB_PROMPT.md:14` "A step or a constant settled by running the operator against the
  targets was found by search, whatever it is called, and is unexplained, however well it scores."
- Round 1 adopted variants by the dev count: FR1:368-369 "**None of these was chosen by a search on the dev
  targets.** What the dev targets did decide is *which model variants we kept* (§7): each was proposed ... then
  measured, and adopted or not."
- Round 2 rule: FR2:661-662 "a change is adopted if it is the model's statement and lowers the equal-cost count on
  the dev frames without worsening the tests of C2". FR2:684-686 "Decisions taken by looking at a dev count:
  twenty-one ... Four of them selected what is in the operator (candidates as units; the tail of §4.5; the spacing
  law; the unit of the prior, against the count); the others rejected a change."
- Referee M on that rule: `lab/reports/REVIEW_M_2.md:72-74` "'a step settled by running the operator against the
  targets was found by search'. That holds for a rejection as for an adoption. In C3 the model's statement was
  established and then set aside for five errors".
- Round 3 rule: FR3:684-690 (decided "by evidence that speaks of that statement ... Inside two standard errors a
  difference is indistinguishable and decides nothing"); `lab/work/r3/README.md:42` "Do not tune any constant on the
  error counts". FR3:446-447 "No constant was set by searching the count of errors." FR3:679-680 "We move none ...
  choosing among forty-three rows by the count is the search the rules exclude."
- Lab's concessions: `lab/reports/RESPONSE_2.md:87` "the tail constants (top 30%, 30% censored) were reached by the
  count and move the operating point as much as the threshold does: they are not neutral conventions" (accepted by
  M, `REVIEW_M_2_reply1.md:46` "tail constants reached by the count | accepted ... | **accepted**").
  `lab/reports/RESPONSE_3.md:44-48` "**The number of passes of the object law was set by the count** ... 'no constant
  was set by searching the error count' (§0) is not true of it." `lab/work/STATE.md:443` "(5) pass count of the
  object law set by the count".

## 1. Constant by constant

| constant (value) | writer's kind | what the lab's files show | citation (file:line, short quote) | classification |
|---|---|---|---|---|
| radii 2·1.25^k, k ≤ 12 | G (range), C (ratio) | Denser radii tried in round 1, "no gain"; not varied since. | FR1:353 "the step is a convention (a dense grid gave no gain, `work/lib/feat4.py`)"; HISTORY.md:31 "dense radii \| no gain"; FR3:453 "step and grouping not varied" | OTHER-REASON (dense grid tried; no count quoted; range from box sizes) |
| 4 bands | C | Band-wise calibration introduced in round 1 with a diag. count drop (≈760 → 608); stated reason is an observation of clutter width. Grouping never varied. | HISTORY.md:24-25 "per-cue calibration ... ~760 *diag.*" / "calibration per scale band \| 608 *diag.*"; FR1:710 "the bands after seeing that the clutter beating a 12 px mine was 2–5 px wide"; FR2:426 "bands ... not varied" | OTHER-REASON |
| σ_v = 1 px | G | Alternatives measured on counts before freezing (0.7 px for 2nd order 310, weight 2: 305, vs 328); kept σ = 1 **against** the count, citing resolution. | FR1:370-372 "we kept σ = 1 px ... although σ = 0.7 px for the second order, or a double weight, gave fewer dev errors (310 and 305 against 328 ...)"; STATE:34 "single sigma=1 kept (no search); neighbours 305-363"; `lab/work/tables/variants_explore.tsv:1,3` (L_sl0.7 310, L_wt2 305); sens FR2:427 "*r1*: 0.7 px +2, 1.4 px +45" | OTHER-REASON (kept against the counts) |
| σ_t = 2 px | G | r1 sensitivity only. Lab itself reclassified it as a convention (native sample spacing, not measured blur). | FR2:429 "σ_t \| 2 px \| C \| native thermal sample spacing (1.9 px); *r1*: 1 px −3, 3 px +1"; `RESPONSE_1.md:53` "σ_t = 2 px is the native sample spacing, not the measured blur (0.8–1.2 px): a convention"; `REVIEW_E_1.md:168` "A convention, not 'the resolution'" | SENS-AFTER (note: lab says C, writer says G) |
| w_cap = 5 nats | C | Measured r1 (cap 3: 351, cap 8: 303 vs 322) and r2 (no cap 314 vs 317): kept, "not moved", "a trade". | FR1:517-522 "**The weight cap** (351 / 322 / 303 for 3 / 5 / 8 nats) ... We did not move any constant to its best value"; FR2:797-799 "removing it ... (314) ... a trade, as in round 1; the cap stays as a declared Winsorisation"; FR3:455 "the derived weight flattens at 5–7 nats (§4.2)" | SENS-AFTER / OTHER-REASON (kept against lower counts) |
| ring_hw 0.75; ring_hw_t max(1, 0.15r) | C | r1 sensitivity only (0.5 px: 327, 1.25 px: 315 vs 322); not moved. | FR1:520-521 "the ring half-width (327 / 322 / 315)"; FR3:456 "*r1*: half-width 0.5 px +5, 1.25 px −7" | SENS-AFTER |
| annulus 1.3r–2r | C | A wider surround (2.6r–4r) was built in round-2 C3 and rejected under the count rule ("at a dev count not above the present one"); referee M says C3 was "set aside for five errors". | FR2:431 "a surround beyond the halo (2.6–4 r) reads cold bodies better; built in C3, not adopted (§7)"; FR2:730-731 "(c) *the body at its own extent* (disc of 2r against the ring 2.6r–4r ...): with (b), 135/131/60 (326)" [vs 317]; FR2:745-746 "By the stated rule (smaller spread over the renderings *at a dev count not above the present one*) no variant qualifies; none is adopted (*decision 16*)"; REVIEW_M_2.md:73-74 | **CHOSEN** (kept because the alternative's count was higher) |
| q_tail (0.90, 0.99) | C | r1 sensitivity only (0.95/0.995: −3). | FR1:510 "quantiles of ℓ: 0.95, 0.995 \| 319"; FR3:456 "quantiles −3" | SENS-AFTER |
| peak_max = 400 | C | "computing bound"; r1 sensitivity 250: +5. | FR1:361 "peaks kept per band \| 400 \| computing bound"; FR3:457 "*r1*: 250 peaks +5" | SENS-AFTER |
| 5×5 maxima, disc exclusion | C | Never varied. | FR3:457 (listed, no variation); FR1:259 | NO-TRACE (looked: FR1/FR2/FR3 §5, variants*.tsv, sens*.txt) |
| reading window r_b/3 | C | Origin "registration residual". Widening was measured by referee S on counts (+33 answers on no box) and E; the lab kept the window citing those counts and E's causal finding; round-2 explicit registration rejected on count, "the reading window of r_b/3 stays". | `RESPONSE_1.md:102-105` "it does not hold as a blanket change: S finds 145 / 113 / 78 with the window widened to 6 px (33 more answers on no box), and E finds ... the window is not the cause of the morning misses"; FR2:755-756 "sum −3 to −5, and still above the reference ... Not adopted (*decision 17*); the reading window of r_b/3 stays"; `REVIEW_E_1.md:172` "widening it does not help (finding 6)" | **CHOSEN in part** (kept with counts among the stated reasons) |
| grey test (4 levels) | C | Never exercised on January (0 of 217 frames); never varied. | `REVIEW_M_3.md:362` "No January frame passes the grey test"; `RESPONSE_3.md:90` | NO-TRACE |
| palette scalar R+G+B·clip((G−160)/60) | C | The numbers 160, 60: no trace of variation (code `lab/work/lib/feat.py:11`). The form was kept after the arc-length / palette-position alternative lost on counts (round 2 C3(a) 323 vs 317, decision 16; round 3 R7c "morning AT +13 ± 5.1. Not adopted"). Origin of form: HISTORY says a palette-agnostic scalar because two renderings exist. | HISTORY.md:12-13 "A fitted palette curve was abandoned for a palette-agnostic increasing scalar ... because two rendering variants exist"; FR2:723-727 "(a) *position along the palette* ... Result 132/136/55 (323): ... 14 more morning AT misses"; FR3:803-804 "(c) *Palette position* ... morning AT +13 ± 5.1. **Not adopted.**"; STATE:350-351 | numbers: NO-TRACE; form: **CHOSEN** (kept against the measured alternative on counts) |
| register smax = 10, min_answers = 3 | C | 10 px = "the commitment's", 3 = "the referee's minimum"; bound is reached; no alternative values measured. Round-1 `max_shift` variants measured on counts belong to another (not adopted) registration. | `lab/work/r3/tables/thermal3_results.md:22-26` "(3 is the referee's minimum, `reviews/S1_D_run.py`) ... The bound of 10 px is the commitment's; the observed displacement is ≤ 8 px"; FR3:459 "the bound is reached"; `RESPONSE_3.md:92` | NO-TRACE (for these values) |
| tail_frac = 0.30 (top 30%) | C | Arrived at by the count in round 2: the first form (top 10%) was rejected on a count, then 30% "fixed"; the lab conceded "reached by the count" (accepted by M). Sensitivity later (20%: +4, 40%: −1). | FR2:257 "How the numbers 30%, 40, 70% were arrived at is told in §7 (C1 d)"; FR2:702-704 "(d) *Tail from the top 10% of a list* ... at 45 answers on no box 185/182 against 153/133 ... The top 30% with censoring was then fixed (*decision 5*)"; FR2:684-686 "Four of them selected what is in the operator (... the tail of §4.5 ...)"; `REVIEW_M_2.md:406-407` "It was arrived at by the count"; `RESPONSE_2.md:87`; `REVIEW_M_2_reply1.md:46` | **CHOSEN** (contradicts writer's C) |
| tail_min = 40 | C | Named among "the numbers 30%, 40, 70%" whose origin is C1 d; no count for 40 itself; 25 or 60 change nothing (sens5:4-5). | FR2:257; sens5 "tail at least 25 values ... +0 +- 0.0" | SENS-AFTER (the lab files it with the tail constants of C1 d, but no comparison of the value 40 is recorded) |
| tail_keep = 0.70 (30% censored) | **S** | Lab's own §5 files it C "not moved"; lab conceded it was "reached by the count" in round 2 (C1 d). No recorded comparison of censored shares before fixing; afterwards 10%: −8 ± 4.8, 50%: +37 ± 9.4 (sens5:6-7). Note that on the delivered operator 10% would give the lower sum, so 30% is not the count minimum there. | FR3:461 "censored share \| largest 30% \| C \| 50%: 88/65/177 (**+37 ± 9.4**); 10%: 101/70/114 (−8 ± 4.8): not neutral (M), not moved"; FR2:704; `RESPONSE_2.md:87`; `REVIEW_M_3.md:420` "Conventions not neutral: ... the censored share (10%: 114 answers on no box, 50%: 177)" | CHOSEN (by the lab's concession; writer's S consistent) |
| tail shapes k (V 1.01..1.10; Th 1.11, 1.08, 1.02, 1.09) | E | Estimated by labelled ML; adopted although the step **raised** the count (+26 ± 6.8). Not count-chosen; sensitivity after. | FR3:283-285 "The operator uses the second set: the law of what the model calls background"; FR3:726-729 "the step costs +26 ± 6.8 ... **Adopted** as the measured law of background peaks"; sens5 "tail shapes moved by +0.03 ... +6 +- 7.6" | SENS-AFTER (adopted against the count) |
| s_ref = 2 | C | Sensitivity only (r2 and r3). | FR2:439 "1.5: 91/62/144; 3: 103/66/119"; FR3:464 "1.5: +1 ± 4.1; 3: +6 ± 4.8" | SENS-AFTER |
| priors of a_V, a_Th; q_V, q_Th | E | Estimated by `hyper.py` on mines in view; half/double/tenth weight measured after; the flat Beta(2,2) of M measured and rejected (+84 ± 17.7, with implants). | FR3:465-466; sens5 "candidate priors of a, q at half weight ... +2 +- 4.4"; FR3:631-639 | SENS-AFTER |
| thermal q non-decreasing (q_by_band) | C | Introduced at referee S's request; "free" measured after (+9 ± 4.9). | STATE:83 "q_Th non-decreasing with band (S)"; FR3:470 "free: 100/63/139 (+9 ± 4.9)" | SENS-AFTER |
| unit_c = 2.83 (lab 3.48) | E | Self-consistent fixed point; 2.5/4.5/1 measured after. In round 2 the unit was adopted **against** the count. | FR3:467; FR2:712-714 "We adopted it against the count ... *Decision 6*, the only adoption that raised the count" | SENS-AFTER |
| mean number of mines 11.5 | E | From the repaired layout; half/double measured after. | FR3:468 "repaired layout ... 5.8: 95/65/126 (−7 ± 5.2); 23: 85/57/157 (+6 ± 6.0)" | SENS-AFTER |
| its exponential shape | C ("convention; rejected by the counts of sites by 95 nats") | **Chosen on counts on the composites**: the Gamma law gave 388 answers on mine-free composites, the exponential 153 (146 on final); dev −1/−2 ± 8.6. The lab's stated rationale adds maximum entropy; its referees and RESPONSE_3 say "chosen ... on composites named in advance". See Q1. | STATE:338-341 "Gamma(6.16,0.534) ... gives 388 answers on mine-free composites ... -> replaced by the exponential prior"; FR3:345-349 "gave 388 answers on composites without boxed mines ... With it the composites give 146"; `lab/work/r3/tables/r3_composites_ref3.txt:2,6`; `RESPONSE_3.md:134-135` "Choosing on them is the evidence I committed to, not a search of the error count"; `REVIEW_E_3.md:299` "The prior's shape ... chosen after measuring on test sets built from the dev frames"; `writer/work/REVIEWS_DIGEST.md:149` "It was chosen on composites named in advance" | **CHOSEN** (on instrument counts; contradicts writer's C) |
| band_smooth = 0.25 | C | Sensitivity only. | FR2:444 "0.1: 92/62/138; 1: 88/62/141"; sens5 "band pseudo-count 0.1 ... −4 +- 3.7" | SENS-AFTER |
| EM tol 1e-4, max_iter 300, two starts | C | Two starts introduced in round 2; checked to reach one point; no count variation. | FR3:471 "same point from both starts in 217 frames"; STATE:134-135 | NO-TRACE |
| clips (a ≤ 1; q ∈ [0.02, 0.999]; π ≤ 0.3, 0.5) | C | Never active; never varied. | FR3:471 "no clip active at a fitted point" | NO-TRACE |
| link = −2 | C | Sensitivity only (r1: −4, 0; r3: −1, −3). | `lab/reports/variants_tables.md:29-30`; FR3:472 | SENS-AFTER |
| object priors | E | Estimated; half/double/tenth after. | FR3:473; sens5 | SENS-AFTER |
| passes of the object law = 1 | **S** | See Q2. Lab and referees: set by the count. | FR3:380-381; `RESPONSE_3.md:44-48` | CHOSEN (writer's S consistent) |
| number of mines in the object posterior | -- (integrated, writer) | Lab used the plug-in mode; M measured the integrated form; see Q3. | `REVIEW_M_3.md:146-147` | not a lab constant |
| spacing: min_anchors = 4, link = 3 spacings | C | "3 d₀" and a minimum size come from referee S's reply; 3/6 and 2/4 spacings measured after (6: +5 ± 2.2). | `REVIEW_S_2_reply1.md:77,83` "Linking anchors closer than 3 d₀ ... The rule needs a minimum size of the main group"; FR3:477 "3: no change; 6: **+5 ± 2.2**; 2 spacings: −4 ± 3.0; 4: +5 ± 3.2"; FR2:448 (round-2: "3: 90/62/140; 6: 95/66/134") | SENS-AFTER |
| pattern split = 6 | E (with the cv law) | Default argument of `pattern_law(split=6)`; no alternative found. | `lab/work/r3/hyper.py:119`; STATE:399 | NO-TRACE |
| pattern prior ½; cap 400 | C | Sensitivity after (0.1, 0.25, 0.75; cap 20). The Bayes gate that uses them replaced the 5% test **after instrument counts** (camera/rank renderings), see structural row. | FR3:479; sens5 "spacing: prior 0.75 ... −8 +- 5.9" | SENS-AFTER (values); gate: see below |
| spacing grid 4, bin 0.1, max_iter 6 | C | Numerical; "one pass" measured after (+5 ± 3.4). M: the 6-pass limit binds in 7 frames. | FR3:481; `REVIEW_M_3.md:306` | SENS-AFTER / NO-TRACE (grid, bin) |
| spacing laws ans/miss | E | Estimated by `hyper.py: spacing_laws`; the unreported second component of the miss law measured after (88/61/142 without it). | FR3:480; `RESPONSE_3.md:97` | SENS-AFTER |
| threshold 0 | -- (Prop.) | Bayes rule; L ≥ −1 (lower count, 312) measured in round 1 and not used. | STATE:24 "Sweep minimum at thr 0 (calibrated)"; FR1:523 "The two diagnostic lines show the cost of moving the threshold: −10 errors at L ≥ −1" | SENS-AFTER (kept against a lower count) |

### Structural choices

| choice | writer's kind | what the lab's files show | citation | classification |
|---|---|---|---|---|
| orientation field = sum e + l (first + second order, equal weight) | not tabulated | The line (2nd-order) vote was **adopted on the dev count** (422 → 328, "KEY GAIN"). Equal weight kept although weight 2 gave 305; covariance weighting (round 2 C7) rejected on count (298 > 291). Stated reasons: Prop. 4 and one missed mine; equal weight "would be a search". | STATE:33-34 "KEY GAIN: second-order ... votes added ... 422 -> 328 errors"; HISTORY.md:32; FR1:218-224 "The idea came from an error"; FR1:656 "310, 305, 315 against 328: not adopted, would be a search"; STATE:184 "orders 'cov' on final config ... (298 > 291) -> not adopted"; FR2:802-805 | **CHOSEN** (inclusion and the rejection of `cov` on counts); equal weight: OTHER-REASON |
| thermal statistic Th = two-sided contrast + rim | not tabulated | Round 2 C3: seven alternatives (one-sided, own extent, palette position) rejected under the count rule (decision 16). Round 3 R7b exclusive states "+44 ± 18.1 ... worse", not adopted. Referee M: "set aside for five errors". | FR2:745-746; FR2:727-731 "(b) *one-sided evidences* ... (327)"; FR3:225-226 "the exclusive form was built (R7 b) and is worse"; FR3:796-802; REVIEW_M_2.md:72-76 | **CHOSEN** (kept on counts; round 3 also cites the target site noon:15 getting worse) |
| object placed at its founder | not tabulated | Visible-member placement (R8) adopted (−8 ± 4.5), then removed on dev count and implant counts. | FR3:383-385 "that was built, measured and removed"; FR3:808-817 "the founder's position gives 90 / 61 / 142 against 89 / 63 / 146, −5 ± 3.3. And the implants showed harm ... 56% with R8 and 77% at the founder"; STATE:407-412; HISTORY.md:114 | **CHOSEN** (dev + instrument counts) |
| level-2 calibration of evidences | not tabulated | Runs with and without it exist (c4_A1 342 vs c4_A1L2 322; c4_B 341 vs c4_BL2 413); the lab states a model reason (M §2.5: evidences not Exp(1) on candidates). | `lab/work/r2/runs/c4_A1/report.txt:1` "TRIPLE 154 / 150 / 38 (equal-cost 342)"; `lab/work/r2/runs/c4_A1L2/report.txt:1` "TRIPLE 137 / 121 / 64 (equal-cost 322)"; STATE:92 "ADOPTED BASE = candidate-level composite likelihood: m3.fit_cand(stages=1, level2=True)"; FR2:267-268 "Round 1 ignored this (M §2.5 ...)" | OTHER-REASON |
| one offset vector (registration) | not tabulated (smax, min_answers as C) | Round 1 shift and round 2 gated shift measured on counts and not adopted; round 3 ungated shift adopted with the count "indistinguishable" on the statement and accuracy vs box offsets. Similarity registration declined on S's evidence. | FR1:650 "320 (final operator 322) ... not adopted"; FR2:755-756 (decision 17); FR3:793-795 "**Adopted**: the statement is M7, the offset is found, the count indistinguishable"; STATE:465 "Declined: similarity registration (S's evidence)" | OTHER-REASON |
| spacing law: posterior probability of a pattern (gate) | not tabulated | Replaced the 5% test after instrument counts (camera rendering +53 ± 16.1, rank +50 ± 16.5); referee E: those rows "motivated it". | STATE:394-402 "HARNESS FINDING ... the 5% test costs +53 +- 16.1 (cam) ... REPLACED the test"; FR3:767-773; `writer/work/REVIEWS_DIGEST.md:40` "The camera and rank rows ... motivated it" | **CHOSEN** (instrument counts) |
| spacing law itself; two laws by sensor status; growth | not tabulated | Round 2: spacing law listed among the four count-selected decisions; growth vs one pass measured (105/77/88 vs 120/86/85). One law for all: +34 after. | FR2:684-686; STATE:100-101 "One pass 120/86/85" | CHOSEN (round 2, by the lab's own list) |

## 2. What the writer already knew

- `writer/NOTES_FOR_AUTHORS.md:16`: "The number of passes of the object law (1) and the censored share (30 %) were
  kept on the count, by the report's own §4.9 and §5. ... Declared kind S in REPORT Table 2."
- `writer/NOTES_FOR_AUTHORS.md:17`: the exponential prior "Declared a convention" (on the 95-nat rejection only).
- `writer/work/REVIEWS_DIGEST.md:146-149`: E withdrew "no constant was found by a search" in favour of M (pass set
  by the count); E endorses M's list "the pass, the censored share, the tail shapes, the prior of a pattern" as not
  neutral; "Exponential prior shape: a convention, not an estimate. It was chosen on composites named in advance".
- `writer/work/REVIEWS_DIGEST.md:40`: the posterior gate was motivated by the camera and rank rows.
- The digest does not mention the round-2 concession on tail_frac (`RESPONSE_2.md:87`) nor the round-2 count rule
  that kept the annulus, the Th form and the palette scalar.

## 3. Places where the lab's referees said a constant was tuned on the count

- M, round 2: tail of a list (top 30%, 30% censored) "arrived at by the count" (`REVIEW_M_2.md:406-408`).
- M, round 2: C3 (thermal statistic) "set aside for five errors" under the lab's search rule (`REVIEW_M_2.md:72-76`).
- M, round 3: pass count "set where the count against boxes is lowest" (`REVIEW_M_3.md:131-136`).
- E, round 3: prior shape and posterior gate "chosen after measuring on test sets built from the dev frames"
  (`REVIEW_E_3.md:299`), partly withdrawn for the prior (`REVIEW_E_3_reply1.md:37-40`); E accepts M on the pass
  (`REVIEW_E_3_reply1.md:181-189`).
- M, round 3, "not neutral" (sensitivity, not a claim of tuning): censored share, prior ½ and cap 400, offset bound,
  six-pass growth limit (`REVIEW_M_3.md:420-422`).

## Q1. The exponential shape of the prior on the number of mines

- STATE:338-341: "Prior on the number of mines: Gamma(6.16,0.534) at object level gives 388 answers on mine-free
  composites (1.79 per frame; round 2: 149) -> replaced by the exponential prior with the January mean (shape 1,
  rate 1/11.54: mode at zero; the January flights always kept >= 4 mines in view, a fact of the flights):
  mine-free 153, few-mine 32/30/99 (recall 0.77/0.83/0.87), dev 96/66/135 (-1 +- 8.6 vs Gamma)."
  Source table `lab/work/r3/tables/r3_composites_ref3.txt:2` (388 answers) and `:6` (153 answers), `:8`/`:11`
  (few-mine 26/20/168 vs 32/30/99).
- FR3:345-349: "The Gamma law fitted to the sites in view ... gave 388 answers on composites without boxed mines
  (round 2: 149). We keep the mean and drop the shape: **the exponential law is the maximum-entropy law of a
  positive number with a given mean, and its mode is zero**. With it the composites give 146".
- FR3:615-622: "**The prior on the number of mines is a trade, and the instruments price both sides.** ... 388
  answers on the mine-free ones ... With the exponential law: 32 / 31 / 99 and 146 ... We chose not to invent".
- STATE:418-419: "Gamma prior few-mine 26/20/168 vs exp 32/31/98. Decision kept: exponential prior (trade stated
  in the report)."
- Answer: yes, an operator count was the reason. The record says the Gamma law was "replaced" because of the 388
  answers on mine-free composites, which is a count on an instrument (STATE:338-341). The maximum-entropy argument
  appears only in the report, next to the composite counts (FR3:347-348). The lab later called the shape a
  convention filed as an estimate (`RESPONSE_3.md:36-44`) and defended the choice as made on an instrument named in
  advance, "not a search of the error count" (`RESPONSE_3.md:133-135`). That comparison was made on the
  configuration `ref3`, not on the delivered operator (`RESPONSE_3.md:41-42`). There it was not a dev-count search:
  the dev difference was −1 ± 8.6, which the lab's rule calls indistinguishable.

## Q2. The passages behind the writer's label S

**Passes of the object law = 1.**
- FR3:376-381: "**One pass of (4) is used, and that is a convention**: the statement of the model is the fixed
  point. ... with two or three, ... 18 and 27 more answers on no box (+19 ± 5.5 on the sum). ... we stop at one
  because the count, here, is distinguishable."
- FR3:474: "passes of the object law \| 1 \| C \| none: 104/76/92 (**−21 ± 10.1**); two: 85/58/164 (+14 ± 7.8)".
- `lab/work/r3/tables/passes_final3.txt` (triples 110/80/95, 90/66/148, 94/63/166, 94/61/175 for 0/1/2/3 passes);
  sens3 "a second pass ... +19 +- 5.5"; sens5 "a second pass ... +14 +- 7.8".
- `REVIEW_M_3.md:131-136` ("it was set where the count against boxes is lowest"); `RESPONSE_3.md:44-48`
  (conceded); STATE:443 "(5) pass count of the object law set by the count".
- Caveat: zero passes gives a lower sum (−21 ± 10.1), so "one" is not the count minimum. It is the stop after one
  pass that the count decided. The +19 ± 5.5 comes from the superseded assembly (`REVIEW_M_3.md:129-131`).

**Censored share 30 % (tail_keep 0.70).**
- FR3:461: "censored share \| largest 30% \| C \| 50%: 88/65/177 (**+37 ± 9.4**); 10%: 101/70/114 (−8 ± 4.8): not
  neutral (M), not moved". FR3:676-680 (§6.6: "We move none").
- The writer's sentence "the lab reports that 10% and 50% move the count and kept 30%" (REPORT.tex table row) follows
  FR3:461. `writer/NOTES_FOR_AUTHORS.md:16` cites "§4.9 and §5".
- Stronger basis, which the writer does not cite: FR2:257 and FR2:702-704 (top 10% rejected at "185/182 against
  153/133", then 30% "fixed"), `RESPONSE_2.md:87` "the tail constants (top 30%, 30% censored) were reached by the
  count", accepted by M (`REVIEW_M_2_reply1.md:46`). These passages cover **top 30% (tail_frac) as well**. No file
  records a comparison of censored-share values made before 30% was fixed. On the delivered operator, 10% would
  lower the sum (−8 ± 4.8).

## Q3. Number of mines integrated out; ring statistic at the frame border

**μ integrated.**
- Referee M measured it: `REVIEW_M_3.md:146-148` "On the counts the difference is small and I do not claim more:
  dev 83 / 58 / 150 (−2 ± 4.3; 18 frames change; f0164 is answered), composites with 1–3 boxes 31 / 30 / 110 against
  32 / 31 / 99 (+9 ± 3.1), mine-free composites 150 answers against 146." Script `lab/reviews/m3_mu.py`.
- Lab's answer: conceded and committed, never built. `RESPONSE_3.md:95` "the plug-in at the mode of μ makes every
  score of a frame called empty fall to about −10 ... not on one scale across frames"; Q2(d) `RESPONSE_3.md:205`
  "μ integrated in place of its mode, so that the score has one scale"; Q3 `RESPONSE_3.md:216` "μ integrated in
  all". M accepted (`REVIEW_M_3_reply1.md:45`) and warned that μ integrated "adds 4 ± 2.2 on the mine-free
  composites and 9 ± 3.1 on the sum of the few-mine ones" (`REVIEW_M_3_reply1.md:77-78`). Round 4 stopped after the
  rebuttal (STATE:436-469; `lab/work/r4/` holds only `checks/`). No lab measurement exists.

**Ring statistic at the frame border.**
- Nobody measured it. Proposed by M in round 1 (`REVIEW_M_1.md:330` "partial ring, not built ... it is a
  derivation, not an experiment") and listed by the lab as unfinished (FR1:720 "Border mines (23). Partial-ring
  statistic"). Proposed again by P (`REVIEW_P_3.md:106-110`, D3 "Let a ring leave the frame") and committed as Q10
  (`RESPONSE_3.md:280-282`, "no reflected border"). M commented on the null law but gave no count
  (`REVIEW_M_3_reply1.md:142-147`). The only related measurements are of the seam answers made by the reflected
  padding (`REVIEW_M_3.md:393` "F003 ... and F122 are mirror images made by the reflected padding";
  `REVIEW_M_2.md:422` "six of the 65 lie within one radius of the border") and the spacing law's edge classes
  (FR3:780-782), which is a different step. The arc form in the writer's operator has no counterpart measurement in
  the lab's files.
