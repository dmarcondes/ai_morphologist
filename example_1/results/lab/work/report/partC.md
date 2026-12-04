
## 3. Constants

Classes: **E** estimated from the images without any target (priors, tissue grains, registered pairs); **T** estimated with the paint or the regions; **C** follows from a count or a proof; **J** a choice: unexplained by the model, whatever it scores. Intervals are 90 % bootstrap intervals over women. "Sens." gives the count (missed/false/women missed/false women) when the constant is moved on **the final operator** [`sweep3/K20_round2.txt`; adopted: 5/14/0/2], or, for the front end, on **a copy of the round-1 operator** [`sweep/K20_frontend.txt`; base 4/15/0/3], because a front-end constant changes the cached grains and the tables estimated on them. "=" means no change. A first sweep of the round-2 constants ran on a superseded operator and is not reported; two rows (SUP, CLEAR) first ran with a harness fault that returned empty answers, and were re-run.

| constant | value | class | how set; interval | sens. |
|---|---|---|---|---|
| W_SE (disc B) | 5 px | J | "thinner than five pixels"; no derivation (K21) | 3: 12/56/2/12; 7: 8/11/2/2 (r1) |
| G₁ | 1 px | J | blur of the detector | 0.7: 6/14/1/3; 1.4: 12/17/4/3 (r1) |
| H₁, H₀ | 1.5, 2.5 | J | economy (Prop. 4: no detection lost for H₀ ≤ T₀) | H₁ 1.0: 5/19/0/2; 2.0: 3/14/0/2; H₀ within ±1 (r1) |
| lengths L | 8, 15, 30 px | J | must exceed the calcification | shorter 7/19/0/4; longer 5/23/0/8 (r1) |
| T₀ | 4 | E | start of the plateau of b(T₀) (§2.6) | 3.5: 4/15/0/4; 5: 5/21/0/4 (r1) |
| skin margin | 2 mm | J | | 1.5: 4/18/0/4; 3: 4/13/0/2 (r1) |
| mask window; hole; L_SAT; clipped set | 5 px; 1 mm²; 4000; 5 mm | J | resolution of the skin line; noise against air; full scale; largest body | round-1 window 21: 3/13/0/2; 45: 3/18/0/4 (r1) |
| b₀, τ per cell | 0.52–1.06; 0.02–0.07 | E | 76 priors; b₀ ±0.01 (octave 0), ±0.02 (octave 1); τ intervals reach 0 in three cells [`k24_loo_x1.txt`] | leave-one-woman-out: 5/15/0/2 |
| G per cell | table | E | 76 priors; ln G(10) −8.0…−9.2, intervals ±0.4…±0.9 [`k24_loo_x1.txt`] | same run |
| ring of T^×, arm angles | 4–6 px; 60°, 30° | J | outside a grain thinner than B; a bend allowed | not swept |
| families; MC threshold | 7; ln 7 | C | count of tests | — |
| G₀ (floor of sharpness tail) | 3 | J | | not swept |
| half-height resolution | ½ | C | Rayleigh–Sparrow (Prop. 7) | — |
| radii, thresholds, k ≥ 3 | §2.8 | J | lexicon's group; union bound pays | KMIN 4: 8/12/1/2 |
| R (local null) | 20 mm | J | cannot be derived (§2.8) | 15: 10/6/2/2; 30: 5/18/0/3 |
| D_ZONE | 6 mm | J | periphery | 4: 5/15/0/3; 8: 5/13/0/2 |
| SUP; CLEAR | 15; 10 mm | J; T | size of a target (median diameter 16.7 mm, `facts.txt`) | SUP 10: 5/15; 20: 5/12; CLEAR 7: =; 14: 5/15 |
| RES | 2 mm | E | 0.94 quantile (0.88–0.97) of the matched component, σ = 0.84 mm (0.76–0.97) [`k22_mix_x1.txt`] | 1.5: 5/15; 3: 5/16/0/3 |
| T_MAX; A_MAX | 15 mm; 20° | E | measured shifts 1.6–18 mm, rotations to 15° [`k9_measure.py`] | = |
| landmark levels | ln 7, 0, −1.5 | J | NFA × 3 | not swept |
| EPS_GROUP | 1 | J | false registration rate measured 9.1 % (§2.9) | 0.1: =; 10: 4/14 |
| EPS_NEW | 0.01 | J | false rate 0.25 % | 0.001: =; 0.1: 5/18/0/3 |
| ALPHA_E | 0.01 | J | level of Prop. 10(a) | 0.001: 5/15/0/3; 0.05: = |
| S_TRACE | −3 | C | lowest score of the group tests | −4: 6/15/0/3; −2: = |
| A_NEW; FAC | 1 mm²; 3 | E; J | false-new rate of bodies of 0.3–1 mm² 2/10, 2/12 (§2.11); spread of log area | A_NEW 0.5: 5/15/0/3; 2: =; FAC: = |
| Q_NEW | 1.5/65 | E | 1 of 64; interval 0.0008–0.072 [`k22_qnew.txt`] | half: =; double: 7/14/1/2 |
| TOL_T, RHO, SD_S, Z_INC (frame rules) | 15 mm, 1 mm, 3.9, 1.64 | T | round 1 (§2.10); no mixture fit: used on unregistered pairs only | TOL_T 10: 4/14; 20: 5/13; RHO 0.5: 4/14; SD_S, Z_INC: = |
| TOL_V | 20 mm | T | 14 of 17 target pairs within it (`tv7.txt`) | 15: =; 25: 5/13 |
| E_SINGLE, E_PAIR, E_NEW | ½ each | J | operating point (§4.3) | E_SINGLE ¼: 6/12/0/2; 1: 5/20/0/4; E_NEW ¼: 7/14/1/2; all ¼: 8/12/1/2; all 1: 5/20/0/4 |
| MU_MAX; RHO_MIN | 1; 2 mm | C; J | one expected false member; matching tolerance of `PROBLEM.md` | = |

Read as a whole: the count is flat in most constants and steep in four places. The scale of the thin object (W_SE, G₁) sets the operating point of the front end; R sets how much texture passes; the allowance trades the two error kinds along one curve; and Q_NEW, E_NEW decide w18. Several rows score better than the adopted value (SUP 20, D_ZONE 8, TOL_V 25, TOL_T 10, RHO 0.5, EPS_GROUP 10). None was moved: each is a difference of one or two regions of score below 1.5, and §4.2 shows such regions change with every recalibration.

Switches [`sweep3/K20_round2.txt`]: without the registered rule 4/17/0/3 (w38); without the new-body rule 7/14/1/2 (w18 missed); frame rules never 4/15/0/3 (w30), always 5/13/0/2; view pairs many-to-one 5/16/0/2; matching between exams many-to-one 7/11/0/1; coarse grains kept with the round-1 prior ("K3 without") 5/14/0/3 [`eval_Fdelta.txt`].

## 4. Results on the 38 women

In-sample throughout: every woman's errors have been read, in both rounds.

### 4.1 The four error kinds [`eval_FINAL.txt`]

Target regions missed: 5 of 39 (w01 MLO, w03 MLO, w08 CC, w09 CC, w11 MLO). False regions on recent images: 14 (10 on women with targets, 4 on women without). Women with targets missed: 0 of 19. Women without targets answered: 2 of 19 (w12, w13). On the prior images, which hold no targets by construction and are not scored, the operator answers 30 regions in 38 exams, 20 of them on paint.

### 4.2 How the count was reached, rule by rule [`k24_rules.txt`]

| step (entry in `work/STATE.md` before its run) | all 38 | odd women | even women |
|---|---|---|---|
| round 1 as delivered | 4/15/0/3 | 3/5/0/0 | 1/10/0/3 |
| K14 mask, clipped sets | 4/16/0/3 | 3/6/0/0 | 1/10/0/3 |
| K7 nipple; K11 one-to-one view pairs | 4/16/0/3 | = | = |
| K1–K4 objects | 7/17/1/4 | 4/4/0/0 | 3/13/1/4 |
| K8–K10 registration, registered rule (many-to-one), new body | 8/13/1/2 | 7/3/1/0 | 1/10/0/2 |
| K11 between exams (one-to-one) | 5/14/0/3 | 4/3/0/0 | 1/11/0/3 |
| frame rules only where unregistered | 4/14/0/3 | 4/3/0/0 | 0/11/0/3 |
| K6 shrinkage | 4/15/0/2 | 4/4/0/0 | 0/11/0/2 |
| K21 pooled tail shape | 5/13/0/2 | 4/4/0/0 | 1/9/0/2 |
| K15 T^×, one disc (final) | 5/14/0/2 | 4/7/0/1 | 1/7/0/1 |

Reading. *Objects made the count worse and the operator right*: w18 was answered in round 1 because one body counted as several particles; with objects it can be answered only as what it is, and was missed until K10. w01 MLO (one lobulated body) and w08 CC were lost with the particles and w01 has not come back (§5). *The first registered rule failed its acceptance test* (targets w15, w17, w03 dismissed, a woman missed) and was revised before the next run, from a reading of why: an object is not two. *The three front-end steps (K6, K21, K15) were adopted by rules stated on design material, whatever they would score*, and each moved the regions of low score both ways: K6 3 in, 2 out; K21 3 in, 6 out; K15 9 in, 8 out, none of them named in an entry. The lesson is the one in §0: the regions with scores under 1.5 are decided by the calibration of the front end, not by anything the model says about them. w08 CC was found before K21 and lost after it (its pair's registration NFA went from 0.60 to 2.31, and the frame rule `old` applied).

The protocol and its limits (K24). (i) Rules and constants were designed on priors, women without targets, and paint outside target regions; each entry precedes its run. (ii) The rebuttal promised the effect of each rule on odd- and even-numbered women, "the even ones not having been used for any choice within that rule". The table gives both halves; **the even half was not held out**: I have read all 38 women, in both rounds; no half was kept apart; the acceptance of every step was judged on all 38. The two halves differ more than any rule's effect (false regions 7 against 7 at the end, but 3 against 11 in between), which says the unit of variation is the woman. (iii) Leave-one-woman-out for the estimated tables (b₀, τ, G re-estimated without her two priors, the operator run on her): 5/15/0/2, one more false region (w12 MLO at 0.49) [`k24_loo_eval.txt`]. Constants estimated with targets (TOL_V, CLEAR, the frame-rule constants) are not left out.

### 4.3 Scores, margins, operating point [`k19_score_F.txt`]

*Scores.* The 34 true regions have quartiles 2.8 / 5.5 / 8.0 (six are below 0.5); the 14 false regions 0.63 / 0.77 / 1.32 (maximum 3.09, w34 CC). At score ≥ 1: 28 true, 5 false; ≥ 2: 27 and 2; ≥ 3: 24 and 1; ≥ 5: 20 and 0. The score orders regions, and an ordering is what the organisers' curve will read.

*Margins.* Best true region per woman with targets: w18 0.13; w09 0.23; w03 0.32; w31 0.42; w01 2.07; w08 2.79; w19 2.81; w34 3.09; w27 3.37; w11 4.36; the other nine above 5. Best region of the women without targets: w13 2.05; w12 0.63; w36 −0.29; w32 −0.30; w38 −0.60; the other 14 have no candidate group at all.

*Threshold* (in-sample; shown, not used): at −0.3: 5/20/0/4; at 0: 5/14/0/2; at 0.2: 7/12/1/2 (w18); at 0.5: 11/12/3/2; at 1.0: 11/5/4/1; at 2.0: 12/2/4/1. No threshold gives zero error of either women kind: w13 (2.05) stands above the best region of four women with targets (w18, w09, w03, w31).

*The operating point.* Referee E asked that it be set by a rule from design material. It was not: the allowances are the round-1 convention (½ expected false region per exam for single-view groups, ½ for pairs) plus ½ for the new-body family, stated in the K10 entry before its run. What design material says about it: on the 38 prior exams the operator answers 10 regions off paint (0.26 per exam); on the recent exams of the women without targets, 4 false regions in 19 exams (0.21 per exam); the nulls allow 1.5. The nulls are honoured with room; the false regions that remain are not chance groups: they are real groups of real things (§5.2). By the order of criteria of `PROBLEM.md` (a missed woman weighs most) the point should sit where no woman is missed; in-sample that is any threshold ≤ 0.13, set by w18. I keep 0.

*Prediction for the sealed set* (30 + 30). Bootstrap of women within the two strata, 20 000 draws: missed regions 7.9 (4–12), false regions 22.1 (13–32), women missed 0 (none observed; the 90 % interval of a rate of 0/19 reaches 0.146, i.e. up to 4.4 of 30), false women 3.2 (1–6). This resamples in-sample errors, so it is optimistic to the extent that rules were accepted on these women; the margins say which way it will err: four women with targets sit below 0.5.

### 4.4 Calcifications against the paint

The operator gives 1306 calcification answers on the 152 images: 648 on paint, 658 away [`eval_FINAL.txt`].

*Found fraction of strokes by diameter*, objects alone, no promotion [`k1_objects_x1.txt`] (round 1 in brackets): < 0.2 mm 0.00 (0.01); 0.2–0.3: 0.06 (0.20); 0.3–0.5: 0.33 (0.57); 0.5–0.7: 0.44 (0.58); 0.7–1.0: 0.55 (0.66); 1.0–1.5: 0.69 (0.71); 1.5–2.5: 0.88 (0.84); ≥ 2.5 mm: 1.00 (0.83), n = 30. The operator finds fewer small strokes than round 1 and more large ones. The loss below 0.7 mm is the price of the corrected tail: round 1 answered them with a score that broke its own bound (§2.6). On design strokes only (outside target regions, 943): 0.01 / 0.06 / 0.35 / 0.48 / 0.55 / 0.74 / 0.90 / 1.00. The 15 strokes ≥ 1.5 mm with no answer are listed in the file; four are inside target regions.

*Promotions apart* (referee E) [`r2_members_X1d.txt`]. Of the 1306 answers, 972 stand by their own score and 334 are promoted members. Recent, inside target regions: 155 own (125 on paint), 156 promoted (109 on paint). Recent, outside target regions: 398 own (190 on paint), 69 promoted (4 on paint). Priors: 419 own (176 on paint), 109 promoted (43 on paint). With promotions the strokes found inside target regions rise from 114 to 192 of 387; outside from 349 to 382 of 943. Outside target regions promotion adds almost nothing true: 65 of the 69 promoted answers are off paint.

*Answers away from paint* [`k18_tab_x1.txt`, 45 tiles read by me, strata weighted]. Share of calcium, counting unclear tiles as tissue / as calcium: fine objects 0.08 / 0.23 (299 answers in the population read); objects with a body 0.68 / 0.91 (449). Per image, away from paint: 2.5 bodies and 0.7 fine objects (round 1: 5.6 answers); on the 16 images of the women without paint, 0.9 and 0.5 (round 1: 2.4) [`k1_objects_x1.txt`]. So the goal "no false calcification" is missed by roughly half a fine answer per image that is tissue, and by an unknown but small share of the bodies; and the goal "every calcification" is missed for most calcium under 0.5 mm.

### 4.5 Stability and cost

The installed operator run from the images reproduces the cached run exactly (78 of 78 regions, 1306 of 1306 answers) [`cmp_FINAL_X1d.txt`]. Under a trim of 16 rows of the array (K6's routine test) 77 of 78 regions and 1288 of 1306 answers are the same; the count becomes 4/14/0/2: w08 CC is found under the trim, which is the knife edge described in §5.1 [`cmp_Ftrim_Fscratch.txt`]. Time per woman, single process: median 44 s, maximum 95 s when run four at a time; memory 1.18 GB [`run_FINAL.log`, `cmp_Fscratch_X1d.txt`]. No cache is written in the operator directory; an exception in one image returns an empty answer for that image. Imported under the name `operator` ahead of the standard module, the file lends it its names (one guard line, inert otherwise; same answers on w18 and w23, `final_modeb.txt`).
