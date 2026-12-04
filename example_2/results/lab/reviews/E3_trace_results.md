# E3 trace: the numbers of reports/FINAL_REPORT.md (round 3) set against the lab's files

Reviewer E helper. The lab was only read, nothing in it was modified. Scripts: `reviews/E3_trace_files.py`, which checks that the files and scripts named in §7 and §10 exist. Scratch, including the helper scripts that re-derive some counts read-only, is in `/tmp/revE3/trace/`. In paths below, T/ means `work/r3/tables/`. The four full tables (Parts A–D) are appended at the end. They cover about 330 numeric claims, grouped where a number repeats.

## A. Discrepancies and numbers not found, most important first

1. **§6.3 item 2: "Objects are calibrated to within about 1.5 binomial errors … from 0.05 to 0.95."** This is false for the bin with the most objects. T/calib_final5.txt has the 0.05–0.20 bin at 0.09 → 0.07 with n = 2,334, which is about 3.4 binomial errors (2.5–4.2 allowing for rounding). The 0.60–0.80 bin, 0.70 → 0.77 with n = 98, sits right at 1.5.
2. **§7 R6 (b): "with the test, +6 ± 2.4" and "(with the test 112 / 100 / 125)".** Both numbers come only from the uncited T/gate_tests_final3__soft1.txt:5,7. The cited T/gate_tests_final3__final5.txt:3–7 (and __final4) give **+5 ± 2.6** and **112 / 100 / 121**. T/r6_final3.txt:17–19 gives a third version: random anchors 335 against 329 (+6, no standard error) and sheared **112 / 102 / 125**. The test configuration therefore exists in three versions, apparently before and after the fix to the null simulation (STATE.md:400). The report mixes them.
3. **§7 R2: "M's two-level table reproduced on the round-2 run: … objects 0.49 → 0.59".** The reproduction file T/calib_base_r2.txt:12,20 and STATE.md:280 say **0.56** (sensors 0.49 → 0.56, final 0.50 → 0.56). The value 0.59 is the step-0 row of T/ladder_inf.txt:2 (0.50 → 0.59), a different run of round 2 on the repaired layout. The "round 2, final" column of §6.3 (0.24 / 0.59 / 0.81 / 0.92) also comes from ladder_inf.txt:2 and not from the cited calib_final5.txt; calib_base_r2.txt gives 0.23 / 0.56 / 0.77 / 0.89. Two "round-2 calibrations" exist and the report does not say which one it uses.
4. **§8.3: "S's third population … would take 2.6 more and not change the answer" (f0043).** Not found in any file. The foreign body was measured only under the 5% test, where it moved the person from −17.18 to −22.87, i.e. 5.7 more (r6_final3.txt:11). STATE.md:379 says "no effect anywhere; keep foreign=0". No run with the foreign body exists on the final (P₁) configuration.
5. **§4.8: "of the mines in view … 9% do not show in the visible statistic", next to "ln(1 − q_V) is −2.9 nats (median)".** The −2.9 nats corresponds to the median fitted q_V = 0.945 (T/modes_final_r3.txt:6), i.e. **5.5%**. The 9% is the prior mean (q 0.906, chain_pl_founder.txt), and ln(0.094) = −2.4. The sentence mixes two quantities.
6. **One cited file does not exist.** `instr_final_r3_founder_implants.md` is cited in §7 R8 (l.812) and in HISTORY.md row 54. The file that exists is T/instr_r3_visible_founder_implants.md, headed run `final_r3_founder`. It holds the 56% / 77%.
7. **Numbers held only in work/STATE.md or HISTORY.md, with no run output found:**
   - §7 R2: 245 against 201 misses @138, 215–220, 1,064 answers on no box. Partial support: calib_t4.txt has 0.49 → 0.75 and calib_v_lr.txt has 0.49 → 0.26.
   - §7 R4: "AT mines above 25 m 14 → 20".
   - §7 R9: "size prior … 197 misses @138 against 157". This is only in STATE.md:345. The one size-prior row in r9_runs.log (d_size, which is the size law on *objects*) gives 201, so it is a different variant.
   - §4.8: round 2 "−6.4 nats" (STATE.md:251, 417, as M's value).
   - §6.4: q16 "Sixty-one of them … (round 2: 15)". This is derivable only by summing the per-frame run files; STATE.md:416 has the superseded 63 / 230.
8. **Not found in any file:**
   - §4.10 "random points have [median cv] 0.36 to 0.52" (computed only at run time; a rough re-simulation gives 0.20–0.33 for 3–4 anchors).
   - §7 "37 statements were decided … 26 not" (the 11 adopted items listed do count to 11).
   - §7 R2 "a list of some 150 objects".
   - §6.4 "through the 8-bit rounding of the test" (the mechanism behind polarity inversion).
   - §0/§12 "four moved their target views" is a judgement. It can be reconstructed as R4, R9, R10, R11.
   - §7 R10 "3–8 background dots" is a quotation from S, which is fine.
9. **§6.4: "inverting its polarity changes two answers".** The totals move by 2, but the per-frame files differ in 4 frames (f0023, f0045, f0161, f0213).
10. **§6.4: "With the Gamma law … the operator gives 26 / 20 / 168 … and 388".** These are the ref3 configuration (T/r3_composites_ref3.txt), not the final operator. ref3's own exponential row is 32 / 30 / 99 and 153, against final5's 32 / 31 / 99 and 146. The trade is priced across two configurations.
11. **§9 "costs up to 156 AT mines in a frosty morning".** 156 is the all-session AT cost of cam_40_0. The morning share is 148 (instr_final_r3_cam.md). Also in §9, "half rate at 12 clutter sd" holds for AT-size discs only; AP-size discs never reach half (>32).
12. **§8.1 (e): "E's seven bright AP views … M137".** T/final_final_r3.txt:71 has M137 as AT plastic, 3.9 px, v_V 5.1, and M126 at v_V 7.7. Either the label-to-box mapping or the "bright AP" description is wrong for these two.
13. **§8.1 (c) uses R10's older cost (+67 answers, against ref3).** §7 R10 gives the re-estimated +57 ± 15.6.
14. **"Frames from above about 25 m".** §2 and §8.1 say 21 (error_groups_final_r3.txt:1). The composites' height class (r3_composites.py, AT size < 13 px) has 20 frames. Two definitions are used under one name.
15. **§7 R6 (a): "the law then applies in 117 frames".** r6_final3.txt agrees, but gate_tests_* and ladder_inf.txt step 6 say 116 for the same configuration.
16. **§6.4 implants table:** the "thermal, AP size, c = −16" cell is left blank, although it was measured (0.10, instr_final_r3_implants.md). §6.4 also reports the few-mine composites with the prior at half and double weight nowhere, although they are in the file (r3_composites_final5.txt:9–10: 32/30/110 and 33/31/83; the commitment was R3).
17. **§10: "final5 and final_r3 give the same answers on all 217 frames".** This is true at the threshold (cmp_final5__final_r3.txt: +0 ± 0.0), but at the matched point the two differ by +0.6 ± 0.7 misses, so the scores are not identical.

Everything else in §0, §4.4, §4.8, §4.10, §6.1–§6.5, §7 (every ladder cell included), §8 and §9 matches its file, directly or by stated arithmetic. The §6.4 table is byte-identical to T/harness_table_final_r3.md.

## B. Files and scripts of §7 and §10

Every script named in §10 and §7 exists: operators/final/, work/r3/{chain,hyper,sens,calib,tailshape,lab,loso,ladder,quick,r6,r3_composites,model}.py, work/r3/final/{port_check,op_check,registration_eval,modes,final_run,final_tables,boot_sites,harness_pairs,ladder_instr,loso_parts,loso_r2,gate_tests,cfg_on_sets,remeasure,error_groups,offsite,levelset_check}.py, work/r3/stats/, work/r3/layout/account.py, work/r3/tests/{instruments,run_instruments}.py, work/r2/tests/run_tests.py, work/lib/evalmines.py, reviews/m2_boot.py, and `lab.py: boot` (lab.py:95).

Every output named exists except **instr_final_r3_founder_implants.md** (see A.6).

Grepping each script for its output name gives the following.

**Written by the named script** (by an explicit path or by a NAME pattern):
- registration_final_r3, modes_final_r3, tailshape_CACHE, calib_RUN, chain_NAME (chain.py and quick.py), sens_CFG
- final_RUN (final_tables.py), boot_sites_A__B, cmp_A__B (lab.py:146)
- work/r2/tables/tests_NAME.md (run_tests.py), instr_NAME_{implants,cover,cam}.md (run_instruments.py:147)
- harness_pairs_final_r3, r3_composites_CFG, ladder_instr_SET, loso_CFG, loso_parts_CFG, ladder_TAG (= ladder_inf), r6_CFG
- gate_tests_A__B, cfg_on_sets_A__B, remeasure_final, error_groups_RUN, ACCOUNT_offsite, levelset_check_RUN
- account_final_r3.* (account.py, prefix given in suite1.sh:9)
- mines_in_view / visibility_repaired (work/r3/layout/)
- th3_report, th3_pairs, colour3_results, dome3_results, dot3_results (work/r3/stats/*_report.py)
- quick_g_two2.txt, by stdout redirect in queue2.sh:11

**No producing script found** (written by hand, or by redirect from an unrecorded command):
- **op_check_final_r3.txt**: op_check.py only prints, and no recorded redirect was found.
- **modelR_results.md**: §10 names modelR_fit.py, but that script writes modelR_fit.txt and not modelR_results.md.
- **passes_final3.txt**: listed under §4 with calib.py, which does not write it.
- **thermal3_results.md**: a hand summary.
- **offsite_origin_final_r3.txt**: offsite.py writes only *_offsite.txt.
- **r4_stress.txt**, **r11_misfire.txt**, **r9_runs.log**.
- Several report values are hard-coded in work/r3/report/fills.py, with comments naming their source tables (e.g. LOSO_GATE from loso_final4_pairs.txt, which is the visible assembly and not final5).

## C. Internal consistency

| quantity | places | values | verdict |
|---|---|---|---|
| anchors at random | §7 R6 b, §9; gate_tests_final3__final5:12,15 | 122 / 99 / 123 against 116 / 98 / 114, +16 ± 4.5 (P₁ mean 0.21) | consistent in the report. **HISTORY.md row 53 says "+14 ± 3.6"**, the final4 value (gate_tests_final3__final4:12,15: 123 / 98 / 122). HISTORY was not updated to final5 |
| same, with the test | §7 R6 b | +6 ± 2.4; sheared 112 / 100 / 125 | **differs from the cited files** (+5 ± 2.6; 112 / 100 / 121) and from r6_final3 (112 / 102 / 125); see A.2 |
| admissions of the law | §4.10 "69 boxed, 23 without a box, 31 non-mines; removes 6, 3, 23"; §7 R6 f "92 mines for 31 non-mines"; §8.1 f "removes 6 … admits 69"; mirror test "30 against 31, 7 boxed against 69" | gate_tests_final3__final5: true 69/23/31, removed 6/3/23; mirrored 7/7/30 | **consistent** (69 + 23 = 92). M's request to state "31–34 non-mines = chance rate" is met in R6 b |
| person of f0043 | §0, §7 R6 d, §8.3 | sensors +12.8, final +9.7, under the test −17.2, P₁ 0.955, ln(1 − P₁) = 3.1 | consistent (gate_tests_final3__final5). "2.6 more" not found (A.4) |
| headline | §0, §6.1, §6.2, §6.4, §6.5, §7, §9, HISTORY 55, STATE:424 | 90 / 61 / 142; +2 ± 12.8; @138 +0.8 ± 10.0; held out 91 / 68 / 151, +17 ± 8.3 | consistent. §6.4 gives ± 13.1 from the harness blocks and says why |
| spacing law, with against without | §6.1, §7 R6 f | −35 ± 15.4; −47.9 ± 11.7 @138 | consistent |
| recall under cover | §0, §6.4, §9 | AP 0.75 → 0.44, AT 0.96 → 0.93 | consistent (instr_final_r3_cover.md) |
| recall, few-mine composites | §6.4 | 0.75 / 0.83 / 0.87 (round 2: 0.78 / 0.87 / 0.89) | matches the file; STATE:341 has the ref3 values 0.77 / 0.83 / 0.87 |
| few-mine cost | §0 "12 more boxes of 386"; §6.4 AP +4, AT +8 against round 2 | 12 = 4 + 8, against round 2 | consistent. **HISTORY row 44** says the exponential prior "costs 12 misses on few-mine composites"; against the Gamma law the step costs 17 (6 + 11: 32/31 against 26/20) |
| tail shapes after the object law | §7 R2 −9 ± 5.8 in sample, −6 held out; §6.5 304 (284) | sens_final5:8 | consistent in the report; **HISTORY row 37 says "−1 ± 9.0 after"** |
| M's table, objects | §7 R2 0.59; §6.3 round-2 column 0.59 / 0.81 | STATE:280 and calib_base_r2: 0.56 | see A.3 |
| mine-free composites | §0, §4.8, §6.4, HISTORY 44 | 146 (31 frames), Gamma 388, round 2 149 | consistent. STATE:341 has the ref3 value 153 |
| registration | §4.4 70%, median 1.4 px; HISTORY 47 70% | STATE:346 71% (helper, ref3) | report consistent with registration_final_r3.txt |
| R5 Winsorising, re-estimated | §7 R5 "+5 ± 3.3 re-estimated" (remeasure_final) | STATE:376 "priors re-estimated −6 ± 4.0" | different runs; the report matches its cited file |
| R7 b exclusive states | §7 +44 ± 18.1, @138 +63.7 ± 14.7; alternatives noon:15 17 → 12, +12 ± 15.8, morning AT +10 ± 6.5 | STATE:349–350 +63.5 ± 17.6; alternatives +5.6 ± 9.9, 15 → 12, AT 48 → 56 | STATE holds the helper's earlier values; the report holds remeasure_final / thermal3_results |
| R10 | §7 +57 ± 15.6 (re-estimated); §8.1 c and HISTORY 50 +67 | dot3_results / remeasure_final | §8 and §7 quote different versions (A.13) |
| ladder | §7 table steps 0–6 = ladder_inf.txt; steps 7–10 from cmp_ladder_inf_6__g_base, cmp_g_base__final3, cmp_final3__final4, cmp_final4__final5 | all cells match | STATE:317–321 agrees for steps 0–6. Step 6 applies in 116 frames there, against R6 a's 117 |
| R11 misfire | §7 R11 "1 / 29 / 18 against 1 / 29 / 10" | r11_misfire.txt | matches, but it was measured on the model-R + registration statistics (STATE:369–371) and not on the "final statistics" named in the same paragraph. The JPEG misfire (fires in 74 of 75) is not reported |
| report length | STATE:421 "14,977 words" | wc -w now gives 14,980 | trivial |

## D. Word count

`wc -w reports/FINAL_REPORT.md` = **14,980**, under the 15,000 limit by 20 words.

## E. Commitments (RESPONSE_2 §3) and the referees' additions: where they are built and measured

| item | where in the report | measurement file(s) | status |
|---|---|---|---|
| R1 a paired block bootstrap, by frame and by mine | §7 rule; §6 preamble | lab.py:95 boot; cmp_r2_final_r2__final_r3.txt; boot_sites_r2_final_r2__final_r3.txt (−2 ± 6.1) | built, measured |
| R1 b implants (disc **and dot**, each sensor, per size **and session**) | §6.4 Implants | instr_final_r3_implants.md | partly: thermal discs at AT and AP size, visible discs at AT size only. No visible AP or dot row; session only for the visible morning (7.6) |
| R1 c camera rendering (plateau, linear share, detail filter, warm area) | §6.4 table, Camera rendering; §7 R1 | instr_final_r3_cam.md, harness_pairs_final_r3.txt | built. The detail filter is in instruments.py:47 but not mentioned in the report |
| R1 d layouts repaired | §2 | mines_in_view_repaired.txt, visibility_repaired.md | built |
| R1 e every number to a file | §10 | — | mostly. Exceptions in A.7, A.8 and B |
| R2 M's table, margin per band, exponentiality test, censored count, level 3, number of candidates | §4.6, §4.9, §6.3, §7 R2 | calib_base_r2.txt, tailshape_base.txt, ladder_inf.txt, sens_final5.txt, calib_t4 / v_lr | built. Level 3 and the number of candidates are backed only by STATE (A.7); M's table value is in doubt (A.3) |
| R3 unit through every prior, c to a file, one population, LOSO with c and mean number, composites at half and double weight per session, evidence for "at least one mine" | §4.8, §6.4, §6.5, §7 R3 | chain_pl_founder.txt (c = 3.48), r3_composites_final5.txt (155 / 129; 0.978), loso_parts_final5.txt | built. Few-mine composites at half and double weight are measured but not reported (A.16) |
| R4 model R, energy term, visible stress rows, all frames | §3 M1, §7 R4 | modelR_results.md, r4_stress.txt (73 frames only), loso_*.txt | built. Stress rows on 73 frames, not all frames as committed; "AT above 25 m" is STATE-only |
| R5 a / b with E's decomposition | §7 R5 | colour3_results.md, remeasure_final.txt | built |
| R6 a test at 5% | §4.10, §7 R6 a | r6_final3.txt, ladder_instr_*.txt | built, measured, replaced |
| R6 b random and sheared anchors, mirror test | §7 R6 b, §9 | gate_tests_final3__final5.txt | built (A.2 for the "with test" values) |
| R6 c edge | §7 R6 c | r6_final3.txt §2 | built |
| R6 d far tail, foreign body, 14 boxed mines | §4.10, §7 R6 d, §8.3 | r6_final3.txt, gate_tests_final3__final5.txt | built; the "2.6" figure in §8.3 has no source (A.4) |
| R6 e Prop. 9 conditional; **spread of ln ρ per frame or session where the afternoon loses** | §4.10, §7 R6 e | gate_tests (by session) | conditional statement made. The ln ρ spread analysis is **not found** |
| R6 f with and without the law, per session | §6.1, §7 R6 f | gate_tests_final3__final5.txt:15 | built |
| R7 a, b, c | §4.4, §7 R7 | registration_final_r3.txt, th3_report.txt, thermal3_results.md, th3_pairs.txt, remeasure_final.txt | built |
| R8 best visible member; relabel F032 / F128 / F099 | §4.9, §7 R8 | ladder_inf step 4, cmp_final4__final5.txt, instr_r3_visible_founder_implants.md (cited under a wrong name), final_final_r3.txt | built, measured, removed |
| R9 two passes, dome at k̂, size prior; evidence: morning metal AT views, **over-size answers F096…**, count | §7 R9 | dome3_results.md, r9_runs.log, remeasure_final.txt | built. The over-size answers (F096, F108, …) are **not reported**; 197 is STATE-only |
| R10 lightness extremum | §7 R10, §8.1 c | dot3_results.md, remeasure_final.txt | built |
| R11 two illuminants behind the conjunction; views; matched point; misfires (recolouring **or compression**); S's limit into §9 | §7 R11 | quick_g_two2.txt, cmp_final3__g_two2.txt, r11_misfire.txt | built. JPEG misfire not reported; S's limit (now "unknown hour, low sun likely") is **not in §9** |
| R12 report corrections, constants, heights, f0043, thermal sign, errors table, P's sentence | §1, §2, §5, §8, §7 R12 | — | done |
| M: one pre-stated matched point; final against round 2 at the threshold and @138 | §7 rule and "the one comparison" | cmp_r2_final_r2__final_r3.txt | done |
| M: margin and level 3 as one change; geometry grouping, or one pass with proof that a second changes nothing | §4.9, §7 R2 | passes_final3.txt (no producing script), STATE | done. §4.9 shows a second pass changes the answers (+18 / +27) and keeps one pass "as a convention" |
| M: number-of-candidates laws per band | §7 R2 | model.py obj_nlaw (per band); 1,064 from STATE only | built; no table |
| M: per-band shape gets a session-out test | §4.6, §6.5 (tail shapes −4 ± 4.3), §7 R2 | tailshape_base.txt, loso_parts_final5.txt | done |
| M: R7 b only on top of level 3; three-way variable | §7 R7 b | thermal3_results.md, remeasure_final.txt | done |
| M: 6.4 nats as a convention; implants under both forms of the q_V prior | §4.8, §6.4 (row "flat predictive prior") | instr_final_r3_qpred_implants.md, sens_final5 | done (−6.4 itself is STATE-only, A.7) |
| M: 31–34 non-mines are the chance rate | §7 R6 b | gate_tests_final3__final5.txt | done |
| M: R5 a keeps a row whose outliers are not at the rails (rounding, JPEG); measure on frames as given | §7 R5 (rounding −2 ± 4.7; zero votes on dev +91 ± 18, 95% of morning boxes saturated) | colour3_results.md | done for rounding and dev. No JPEG row for R5 in the report |
| M: evidence for R4, R9, R10 written before the run | STATE "PRE-STATED"; §7 "own evidence" | STATE.md:263–274 | done |
| E1: R6 a level fixed, cost given as the price of the guard | §7 R6 a (+17 ± 7.4) | r6_final3.txt | done |
| E2: R5 a in two forms, with morning AT misses; rounding share separate | §7 R5 | colour3_results.md | done |
| E3: mine-free rate per session and per height class **in §9** | §6.4 (1.64 / 0.02 / 0.36; above 25 m 0.15) | r3_composites_final5.txt | measured, but placed in §6.4; §9 gives only 0.67 / 0.38 |
| E4: the seven bright AP views in R10 / R6 d evidence; F128 as target slip; level-set on M152 and border misses; seam answers | §8.1 e, §7 R8, §7 R10 (M117, M125, M126), §8.3 ("eleven answers within 12 px of the border") | final_final_r3.txt, levelset_check_final_r3.txt, account_final_r3 | done; M137 / M126 description doubtful (A.12) |
| P: R9 halves apart | §7 R9 (+28 ± 12 raising, +44 ± 18 lowering) | r9_runs.log | done |
| P: implants among real mines; curve **before and after R3** | §6.4 | instr_final_r3_implants.md, instr_final_r2_implants.md | among real mines: done. Before and after R3 alone: not found (only round 2 against final, plus the q_V form) |
| P: partial cover, recall against fraction | §6.4, §0, §9 | instr_final_r3_cover.md | done |
| P: hull, annotator factor and ungated alternative worded as "indistinguishable" | — | — | not found (the words do not appear in the report) |
| P: one-pass spacing count 134 against 135 | — | — | not found |
| S: mines in view 11.54, sd 4.65 | §2, §4.8 | mines_in_view_repaired.txt:20 | done |
| S: two never-boxed places "probable"; two morning and one noon unaccounted for | §2, §8.2, §8.3 | account_final_r3.md | done |
| S: R6 d on membership of the main group, with a minimum size | §4.10 (3 × median nearest-anchor distance, ≥ 4 members) | r6_final3.txt, sens_final5 (group ≥ 6) | done |
| S: thermal sign stated per session | §2 | — | partly: §2 states the noon rule (−0.68) as general and gives the morning 96% warm. S's afternoon +0.23 and "noon only" are absent |
| S: May hour unknown, low sun likely; May forecast marked as forecast | §9 ("at an unknown hour"; "S's forecast") | — | partly: "low sun likely" not found |
| S: R10 bound about 22 views | §7 R10 (19 of 50 noon, 12 afternoon) | dot3_results.md | reported on a different base |

---

## Appendix: full tables (Parts A–D, as written by the four tracing passes; each passed spot-checks)

Correction to Part C's R9 row: the 201 in r9_runs.log (d_size) is the size law on objects, a different variant from the candidate-level size prior. So 197 is STATE-only, not "differs".


---

### Part A: number tracing for FINAL_REPORT.md §0, §4.4, §4.8 (two paragraphs), §4.10 (three parts), §6.1, §6.2, §6.3

Paths are relative to /lab. "T/" = work/r3/tables/.

#### Discrepancies and not-found (most important first)

- "Objects are calibrated to within about 1.5 binomial errors of each bin ... from 0.05 to 0.95" | §6.3 item 2, l.551 | T/calib_final5.txt:18: bin 0.05–0.20, n=2334, 0.09 -> 0.07. Binomial SE = sqrt(0.09·0.91/2334) = 0.0059; gap ≈ 0.02 gives ≈ 3.4 SE (2.5–4.2 SE allowing for rounding). Bin 0.60–0.80: 0.07/sqrt(0.21/98)=0.07/0.046 = 1.5 SE, right at the limit. Other bins are ≤ 1.3 SE | the headline calibration claim does not hold for the bin with the most objects, which is inside the stated range.
- "of the mines in view, boxed or not, 9% do not show in the visible statistic" | §4.8 l.341–342 | T/modes_final_r3.txt:6: median fitted q_V = 0.945, so 1 − q_V = 5.5% (= e^−2.90, the "−2.9 nats" in the same sentence). 9% matches only the prior mean q = 0.906 (T/chain_pl_founder.txt:1, per-frame ML on mines in view, hyper.py), and ln(1 − 0.906) = −2.36 nats, not −2.9 | the sentence joins two different quantities: −2.9 nats corresponds to 5.5%, not 9%.
- "random points have 0.36 to 0.52" | §4.10 l.420 | no table holds it. It is computed only at run time by model.null_lncv (operators/final/model.py:393). An indicative re-simulation (/tmp/revE3/trace/E3_nullcv.py; frame shape assumed 512×640 or 480×640, h = 10–30 px) gives a median cv of 0.36–0.53 for n ≥ 5, but 0.20–0.33 for n = 3–4 | for the n < 6 class (34 frames) random points can sit well below 0.36. The range is unsupported by any output.
- Round 2 "−6.4" nats, the price of visible silence | §4.8 l.340 | only in work/STATE.md:251 and :417, as referee M's value. No table computes it. work/r2/tables/final_final_r2.txt:64–66 gives q_V 1.00; r2 hyper tables give "shrink to 0.998" (work/r2/tables/hyper_th2_V7_0.txt:3), and ln(0.002) = −6.2 | weakly sourced. The value would need q_V ≈ 0.9983.
- Round 2 column of the §6.3 table (0.28→0.24, 0.50→0.59, 0.69→0.81, 0.88→0.92) | §6.3 l.542–546 | the cited T/calib_final5.txt does not hold it. Matches T/ladder_inf.txt:2 (row "0 round-2 operator"). Note: T/calib_base_r2.txt:19–22 holds different values (0.28→0.23, 0.50→0.56, 0.69→0.77, 0.88→0.89), and nothing documents what that run is | wrong file cited; two candidate "round 2" calibrations exist.
- "Four moved the views they were built for" (of seven statements) | §0 l.47 | the seven are confirmed as reports/HISTORY.md rows 45–51 (R4, R5, R7 b, R7 c, R9, R10, R11; also FINAL_REPORT l.104). Which four "moved the views" is a judgement over §7 that no single file supports. Not checked further (belongs to §7).
- "forty January-estimated numbers" | §0 l.59 | consistent with report l.484 and l.656 and work/r3/report/part_C.md:42. Not traced to a file that counts the constants | internal consistency only.
- Side note (outside my lines, affects §0 "three high-altitude dev frames"): the AT-size < 13 px rule (work/r3/r3_composites.py:14) gives **20** frames (T/r3_composites_final5.txt:1 "(20)"; my run /tmp/revE3/trace/E3_high.py lists them, f0164 included at 12.4 px). The report says "Twenty-one" (l.108, l.898). The three frames f0164, f0191 and f0195 are in the set.
- Minor, §4.4: the code also sets t = 0 when the visible image has fewer than 5 peaks (operators/final/model.py:201). The "Step" paragraph does not state this rule.
- Minor, §6.1 timing: 1.8 s / 2.1 s / 0.37 GB come from T/op_check_final_r3.txt:8, which covers 7 sample frames. The harness tables (work/r2/tables/tests_final_r3.md:8) give "max s 7.01" on dev (runs not alone on the machine). Consistent with "alone on this machine".

#### Full table

| # | claim (quoted, short) | report line | file:line | status |
|---|---|---|---|---|
| 1 | "both over 13 radii" | 13 | operators/final/model.py:30 (radii 2·1.25^0..12) | matches |
| 2 | "90 / 61 / 142" (final triple; repeated l.35, 503, 508, 527) | 24 | T/final_final_r3.txt:4; T/cmp_r2_final_r2__final_r3.txt:2 | matches |
| 3 | "round 2: 91 / 62 / 138" | 24, 505 | T/cmp_r2_final_r2__final_r3.txt:1; work/r2/tables/final_final_r2.txt:4 | matches |
| 4 | "sensors alone 116 / 98 / 114" (these are round 3 sensors) | 25, 503 | T/final_final_r3.txt:2; T/sens_final5.txt:1 | matches |
| 5 | "+2 ± 12.8 at the threshold" | 25, 507 | T/cmp_r2_final_r2__final_r3.txt:3 | matches (harness_pairs gives ±13.1, acknowledged at l.565) |
| 6 | "+0.8 ± 10.0 misses at equal answers on no box" | 26 | T/cmp_r2_final_r2__final_r3.txt:4 | matches |
| 7 | "72 are on physical mines that have no box" | 27, 509 | T/final_final_r3.txt:4 | matches |
| 8 | "objects at 0.49 are mines 51% ... 0.70, 77%" | 31 | T/calib_final5.txt:20–21 | matches |
| 9 | "(round 2: 59% and 81%)" | 32 | T/ladder_inf.txt:2 | matches (not in calib_final5) |
| 10 | "53 ± 16 more errors under a re-rendered thermal image" (also l.427) | 36 | T/ladder_instr_cam_20_0.txt:8 (+53 ± 16.1, test at 5%, cam_20_0); HISTORY.md:102 | matches |
| 11 | "146 answers on composites without boxed mines, in 31 frames" (also l.184) | 38 | T/r3_composites_final5.txt:2; work/r2/tables/tests_final_r3.md:10 | matches |
| 12 | "round 2 answered in 79" | 39 | work/r2/tables/tests_final_r2.log:19 (149 answers in 79 frames) | matches |
| 13 | "misses 12 more boxes of 386" | 39 | T/harness_pairs_final_r3.txt:3 (32/31 vs 28/23); work/r2/tables/tests_final_r3.md:9 (AP 93, AT 293) | derived-matches: (32+31)−(28+23)=12; 93+293=386 |
| 14 | "three high-altitude dev frames get no answer" | 40 | T/final_final_r3.txt:52, 55, 56, 60 (f0164, f0191, f0195: 0 answers); E3_high.py: AT size 12.4, 9.2, 6.7 px (<13) | matches |
| 15 | "Seven statements" | 45 | reports/HISTORY.md:105–111 (R4, R5, R7b, R7c, R9, R10, R11) | matches |
| 16 | "Four moved the views" | 47 | — | not found as a count (judgement over HISTORY rows 45–51) |
| 17 | "86 to 156 AT mines of 1,364" | 52 | T/harness_pairs_final_r3.txt:18–21 (AT set−dev +149, +102, +156, +86); work/r2/tables/tests_final_r3.md:8 (AT 1364) | matches (range over the four plateau sets; cam_0_100 control +25 excluded) |
| 18 | "nearly all in the frosty morning" | 52 | T/instr_final_r3_cam.md:7–10 (morning AT 182, 139, 190, 124 vs dev 42: 140 of 149, 97 of 102, 148 of 156, 82 of 86) | derived-matches |
| 19 | "JPEG at quality 40 ... costs 97 ± 24 errors" | 53 | T/harness_pairs_final_r3.txt:16 (+97 ± 23.8) | matches |
| 20 | "half rate at 12 standard deviations" | 54 | T/instr_final_r3_implants.md:17 (warm 12.2, cold 12.4), :28 (slot 12.3) | matches |
| 21 | "AP recall falls from 0.75 to 0.44 and AT recall from 0.96 to 0.93" | 55 | T/instr_final_r3_cover.md:7–8 (0.750→0.444; 0.964→0.928) | matches |
| 22 | "quantised to 16 levels produces 226 answers on no box" | 55 | T/harness_pairs_final_r3.txt:11; work/r2/tables/tests_final_r3.md:17 | matches |
| 23 | "forty January-estimated numbers" | 59 | report l.484, l.656; work/r3/report/part_C.md:42 | not found in a file count (internally consistent) |
| 24 | "91 / 68 / 151: 17 ± 8.3 worse" | 60 | T/loso_final5.txt:4; T/loso_final5_pairs.txt:2–3 | matches |
| 25 | "Held out against held out, round 3 answers more ... ranks the same" | 60–61 | T/loso_final5_pairs.txt:7–8 (+10 ± 13.3, no box +35; @138 −4.6 ± 11.1) | matches (qualitative) |
| 26 | "person of f0043 ... still answered" | 49 | T/final_final_r3.txt:63 (final 9.71); T/gate_tests_final3__final5.txt:16 | matches |
| 27 | "within r_b/3 px: 1–2 px in the two smallest bands" | 230 | operators/round2/model.py:227 (round(radii[1]/3)=1, round(radii[4]/3)=round(1.63)=2) | derived-matches |
| 28 | "against an offset of 4 px" / "against 4.0 px with no registration" | 231, 241 | T/registration_final_r3.txt:5 (|t*| median 4.0) | matches |
| 29 | "|t| ≤ 10 px", "fewer than 3 such objects, t = 0" | 234–236 | operators/final/model.py:38 (smax=10, min_answers=3) | matches (extra rule: <5 visible peaks → t=0, model.py:201) |
| 30 | "202 frames with at least 3 boxes" | 240 | T/registration_final_r3.txt:5 | matches |
| 31 | "within 2 px in 142 frames (70%)" | 240 | T/registration_final_r3.txt:5 | matches |
| 32 | "median error 1.4 px" | 241 | T/registration_final_r3.txt:5 | matches |
| 33 | "falls by only 2–3 points (0.82 → 0.79 ...)" | 243–244 | T/th3_report.txt:2–3 (band 0: 0.82→0.79; band 1: 0.65→0.63; ref3 vs th_reg) | matches |
| 34 | "smallest of the 400 peaks of its list" | 245 | operators/final/model.py:37 (peak_max=400) | matches |
| 35 | "two starts end at the same point in every frame" | 338 | T/modes_final_r3.txt:1–2 | matches |
| 36 | "at most 36 iterations" | 338 | T/modes_final_r3.txt:4 | matches |
| 37 | "a_V between 0.067 and 0.126" | 338 | T/modes_final_r3.txt:5 | matches (range) |
| 38 | "a_Th between 0.08 and 0.32" | 338 | T/modes_final_r3.txt:5 (0.081–0.321) | matches |
| 39 | "q_V between 0.91 and 0.96 (5%–95%), never at its clip" | 338–339 | T/modes_final_r3.txt:6 (0.906–0.964; clip in 0 frames) | matches |
| 40 | "ln(1 − q_V), is −2.9 nats (median)" | 339–340 | T/modes_final_r3.txt:6 (−2.90) | matches |
| 41 | "In round 2 it was −6.4" | 340 | work/STATE.md:251, :417 only | not found in a table (q_V 1.00 in work/r2/tables/final_final_r2.txt:64; hyper "shrink to 0.998" gives −6.2) |
| 42 | "9% do not show in the visible statistic" | 342 | T/chain_pl_founder.txt:1 (prior q mean 0.906 → 9.4%) | differs from the median fit: 1 − 0.945 = 5.5%, which is the −2.9 nats value (see Discrepancies) |
| 43 | "Thermal silence costs 0.8 to 1.2 nats by band" | 342–343 | T/modes_final_r3.txt:7–10 (−0.77, −0.82, −1.04, −1.17) | matches |
| 44 | "at least 3.9 mine candidates" (round 2) | 345 | reports/RESPONSE_2.md:79 ("floor 3.9") | matches |
| 45 | "mean 11.5, sd 4.65" | 346 | T/mines_in_view_repaired.txt:20 (11.54, sd 4.65) | matches |
| 46 | "mode at 9.7 mines" | 346 | derived from #45 | derived-matches: θ = 4.65²/11.54 = 1.874; mode = 11.54 − 1.874 = 9.67 |
| 47 | "gave 388 answers on composites without boxed mines" | 346–347 | T/r3_composites_ref3.txt:2 | matches (ref3 configuration) |
| 48 | "(round 2: 149)" | 347 | work/r2/tables/tests_final_r2.log:19; T/harness_pairs_final_r3.txt:4 | matches |
| 49 | "With it the composites give 146 answers" | 348–349 | T/r3_composites_final5.txt:2, :6 | matches |
| 50 | "189 dev frames with a main group" | 415 | T/chain_pl_founder.txt:7 ("in 189 frames"); 34+155=189 | matches |
| 51 | "N(−2.46, 1.16) for n < 6 (34 frames), N(−1.71, 0.60) for n ≥ 6 (155)" | 416 | T/chain_pl_founder.txt:6; operators/final/model.py:56 | matches |
| 52 | "median cv of 0.09 to 0.18" | 417 | derived from #51 | derived-matches: e^−2.46 = 0.085, e^−1.71 = 0.181 |
| 53 | "random points have 0.36 to 0.52" | 417 | — (model.null_lncv, run time only) | not found (grepped "0.36", "0.52", "random points", "null cv" in work/r3, STATE, HISTORY, variants_tables); indicative sim gives 0.36–0.53 for n ≥ 5 only |
| 54 | "Answered boxes (n = 1,504): core LN(0.008, 0.072), wide LN(−0.013, 0.333) with weight 0.52, 0.53, 0.44" | 417–418 | T/chain_pl_founder.txt:7 (0.52, 0.533, 0.443) | matches |
| 55 | "Unanswered boxes (n = 188): LN(−0.116, 0.277); median ρ 0.87" | 419 | T/chain_pl_founder.txt:8 | matches |
| 56 | "cv < 0.5, which half of all random point sets pass" | 422 | T/r6_final3.txt:20 (random anchors under the cv < 0.5 gate applied in 117 frames vs 186 with true positions) | derived-roughly: 117/217 = 0.54, 117/189 = 0.62; sim median random cv ≈ 0.45–0.5 for n ≥ 8 |
| 57 | "the test passes in 117 of the 189" | 424 | T/r6_final3.txt:4 ("applied in 117 frames") | matches |
| 58 | "with a degraded thermal image ... passes in 85, operator loses 53 ± 16" | 425 | T/ladder_instr_cam_20_0.txt:8 (applied in 85 frames; +53 ± 16.1) | matches |
| 59 | "P₁ exceeds ½ in 139 frames and its mean is 0.64" | 427 | T/gate_tests_final3__final5.txt:11 | matches |
| 60 | "anchors moved to random places its mean is 0.21" | 428 | T/gate_tests_final3__final5.txt:12 | matches |
| 61 | "η = 0.10" (round 2) | 430 | operators/round2/model.py:49 (ans eta=0.103) | matches |
| 62 | "farthest of 1,504 answered boxes is at ρ = 2.5" | 431 | T/chain_pl_founder.txt:7 (max 2.47) | matches |
| 63 | "admits 69 boxed mines, 23 mines without a box and 31 non-mines, and removes 6, 3 and 23" | 434 | T/gate_tests_final3__final5.txt:11; T/final_final_r3.txt:77 (removed 6, admitted 69) | matches |
| 64 | §6.1 table, sensors row 116/98/114; 22/77/56, 62/2/29, 32/19/29 | 503 | T/final_final_r3.txt:2–3 | matches |
| 65 | §6.1 table, final row 90/61/142; 19/42/64, 50/2/29, 21/17/49 | 504 | T/final_final_r3.txt:4–5 | matches |
| 66 | §6.1 table, round 2 row 91/62/138; 21/44/67, 48/3/18, 22/15/53 | 505 | T/cmp_r2_final_r2__final_r3.txt:1 | matches |
| 67 | "Spacing law against none: −35 ± 15.4 at the threshold" | 507–508 | T/gate_tests_final3__final5.txt:15; T/sens_final5.txt:44 (+35 ± 15.4, sign reversed) | matches |
| 68 | "−47.9 ± 11.7 misses at the matched point" | 508 | T/sens_final5.txt:44 (+47.9 ± 11.7, none − law) | matches (sign reversed) |
| 69 | "finds 26 AP and 37 AT boxes more and adds 28 answers on no box" | 508–509 | T/final_final_r3.txt:2, :4 | derived-matches: 116−90=26; 98−61=37; 142−114=28 |
| 70 | "66 on no site of the layout ... 4 in frames that could not be registered" | 510–511 | T/final_final_r3.txt:4 | matches (72+66+4=142) |
| 71 | "35 of them at eleven places answered in several frames" | 510 | T/offsite_origin_final_r3.txt:8–9 (8 places/19 answers; 3 places/16 answers) | derived-matches: 8+3=11; 19+16=35 |
| 72 | recall AT plastic 0.98 [0.97], AT metal 0.83 [0.83], AP plastic 0.81 [0.82], AP metal 0.69 [0.67] | 511–513 | T/final_final_r3.txt:22–25 | matches |
| 73 | "Three frames get no answer (f0164, f0191, f0195)" | 513 | T/final_final_r3.txt:52, 55, 56, 60 | matches |
| 74 | "1.8 s per frame (at most 2.1 s; 0.37 GB)" | 514 | T/op_check_final_r3.txt:8 | matches (7 sample frames) |
| 75 | §6.2 table rows +3 ... −1 (all triples, splits, sums) | 520–527 | T/final_final_r3.txt:9–16 | matches (all 8 rows; the "beside a boxed mine" and "second in box" columns are 0 and omitted) |
| 76 | "lowest near +0.5 (275), 18 below the model's threshold" | 529 | T/final_final_r3.txt:13–14 | derived-matches: 293−275=18 |
| 77 | "in round 2 it was 9 below" | 530 | work/r2/tables/final_final_r2.txt:13–14 (282 at +0.5, 291 at 0) | derived-matches: 291−282=9 |
| 78 | "between log-odds 0 and +1 ... 72 answers on no box, 25 of them on mines without a box, to find 58 boxes" | 530–531 | T/final_final_r3.txt:12, 14 | derived-matches: 142−70=72; 72−47=25; (90+61) vs (119+90): 209−151=58 |
| 79 | "At 138 answers on no box the operator misses 90 / 62 (round 2: 91 / 62)" | 533 | T/final_final_r3.txt:20 | matches |
| 80 | "185 registered frames" | 537 | work/r3/layout/README.md:129; T/chain_pl_founder.txt:1 | matches |
| 81 | §6.3 table, candidates column (0.10→0.39 ... 0.97→0.99) | 542–547 | T/calib_final5.txt:2–7 | matches |
| 82 | §6.3 table, objects sensors-only column | 542–547 | T/calib_final5.txt:10–15 | matches |
| 83 | §6.3 table, objects final with n (2,334; 358; 154; 98; 106; 104) | 542–547 | T/calib_final5.txt:18–23 | matches |
| 84 | §6.3 table, per-session final column | 542–547 | T/calib_final5.txt:18–23 | matches |
| 85 | §6.3 table, round 2 column 0.28→0.24, 0.50→0.59, 0.69→0.81, 0.88→0.92 | 543–546 | T/ladder_inf.txt:2 | matches, but in another file than the cited calib_final5 (calib_base_r2.txt:19–22 differs: 0.23, 0.56, 0.77, 0.89) |
| 86 | "Candidates are not calibrated (0.49 → 0.86)" | 549 | T/calib_final5.txt:4 | matches |
| 87 | "within about 1.5 binomial errors ... (0.04 at n = 154) from 0.05 to 0.95" | 551–552 | T/calib_final5.txt:18–22 | differs: 0.04 = sqrt(0.25/154) is correct, but the 0.05–0.20 bin is ≈ 3.4 SE off (0.02 / 0.0059) |
| 88 | "In round 2 the same table read 0.50 → 0.59 and 0.69 → 0.81" | 552 | T/ladder_inf.txt:2 | matches |
| 89 | "morning ... 0.93 at 0.69, n = 41", "afternoon ... 0.2–0.4 ... (0.19)" | 555–556 | T/calib_final5.txt:21, :19 | matches |
| 90 | "share on a boxed mine ... 0.32, 0.54, 0.68" | 557–558 | T/calib_final5.txt:20–22 (parenthesised) | matches |
| 91 | "over-confident by 0.2" | 558 | derived from #90 | derived-roughly: 0.49−0.32=0.17, 0.70−0.54=0.16, 0.88−0.68=0.20 |

Helper scripts used (light, read-only on the lab): /tmp/revE3/trace/E3_nullcv.py (re-simulates null_lncv for assumed frame shapes), /tmp/revE3/trace/E3_high.py (AT-size < 13 px frame list).

---

### Part B: number tracing, FINAL_REPORT.md §6.4 (lines 562-652) and §6.5 (lines 654-672)

All cited files exist. Paths are relative to /lab. T = work/r3/tables/.

#### Discrepancies and not-found (most important first)

- "inverting its polarity changes two answers" | §6.4 l.590 | The per-frame tables work/r2/runs/final_r3/therm_arclen_frames.tsv and therm_arclen_inv_frames.tsv differ in **4 frames**: f0023 (+1 answer, +1 FA), f0045 (+1, +1 FA), f0161 (-1, -1 FA), f0213 (+1, AP missed 2->1). The net change is +2 answers and the totals move by 2 (AP -1, FA +1: 85/79/136 -> 84/79/137), but at least 4 answers changed | "two answers" holds only as a net or aggregate figure; at the frame level it understates the change.
- "through the 8-bit rounding of the test" | §6.4 l.590 | No file states this mechanism. T/polarity_check_r3_visible.txt:1 is the closest: it covers the final4 operator only, on 25 frames, and gives a largest thermal-statistic difference of 9.18e-02 with the candidate table differing in 25/25 frames. It does not mention 8-bit rounding (grepped "polarity", "rounding", "8-bit" in work/, STATE.md, HISTORY.md, variants_tables.md). The text exists only in work/r3/report/fills.py:20 | The explanation of the effect is not backed by any file.
- Gamma-law composite figures "26 / 20 / 168 ... 388" | §6.4 l.616-617 | These match T/r3_composites_ref3.txt:9,3, but ref3 is the earlier reference config (work/STATE.md:294), not the final operator. ref3's own exponential row is 32 / 30 / 99 and 153 (r3_composites_ref3.txt:5,12). The final's exponential figures are 32 / 31 / 99 and 146 (r3_composites_final5.txt) | The Gamma vs exponential trade is priced across two configurations. The difference is small (1 AT, 7 answers), but the report says "the operator gives".
- Implant table, "thermal, AP size" row at c = −16 left blank | §6.4 l.632 | T/instr_final_r3_implants.md (AP random, c = −16): share 0.10 (29/292) was measured. The blanks at c = 4 and −8 are cells that were not run | A measured cell is omitted. Minor.
- q16: "Sixty-one of them ... (round 2: 15)" | §6.4 l.596-597 | Not in any table file as a single number. The only text source, work/STATE.md:416, gives the superseded final4 values (230; 63). Derived from the per-frame runs, see rows 24-25 | Matches, but only by derivation.

No numeric value in §6.4 or §6.5 was found to differ from its source file.

#### Full table

| # | claim (quoted, short) | report line | file:line | status |
|---|---|---|---|---|
| 1 | harness_pairs gives "± 13.1" | 565 | T/harness_pairs_final_r3.txt:2 (+2 +- 13.1) | matches |
| 2 | "lab.py gives ± 12.8" | 565 | T/cmp_r2_final_r2__final_r3.txt:3 (sum +2 +- 12.8); work/STATE.md:425 | matches |
| 3 | Whole table, rows 569-587 (19 rows: triples, sums, round-2 triples, "r3 − r2 ± SE") | 567-587 | T/harness_table_final_r3.md:1-21 (byte-identical, diff empty); source T/harness_pairs_final_r3.txt:2-20 (each row checked against its set: dev, therm_*, cam_0_100/20_50/40_50/20_0/40_0, vis_*) | matches |
| 4 | Row sums = AP+AT+FA; "r3−r2" = sum − round-2 sum | 569-587 | arithmetic over all 19 rows | derived-matches (all 19, e.g. 90+61+142=293; 293−291=+2) |
| 5 | Arc length "costs 18 ± 7 AT mines" | 589 | T/harness_pairs_final_r3.txt:5 (set−dev AT +18 +- 7.3); 79−61=18 | matches / derived-matches |
| 6 | "(+7 ± 11 on the sum)" | 590 | harness_pairs:5 (+7 +- 11.2); 300−293=7 | matches |
| 7 | polarity "changes two answers" | 590 | arclen 85/79/136 vs inv 84/79/137 (harness_pairs:5,8); per-frame tsv: 4 frames differ | differs (net +2 answers, 4 frames changed; see top) |
| 8 | "through the 8-bit rounding of the test" | 590 | none (only fills.py:20) | not found |
| 9 | Normal scores 76, ranks 152, sat30 166, constant 187 AT mines | 590-591 | harness_pairs:7,6,10,9 (+76 +- 20.7, +152 +- 36.5, +166 +- 32.9, +187 +- 29.4); e.g. 137−61=76, 213−61=152, 227−61=166, 248−61=187 | matches |
| 10 | Plateau equalisation "86 to 156" | 592 | harness_pairs:20,18,17,19 (cam_40_50 +86, cam_20_50 +102, cam_20_0 +149, cam_40_0 +156) | matches (range of the four non-control cam sets) |
| 11 | "sums inside two standard errors" against round 2 (thermal and cam rows) | 593 | harness_pairs: largest ratios q16 67/44.5=1.5, cam_20_50 35/19.3=1.8, sat30 25/14.7=1.7 | derived-matches |
| 12 | Five most degraded: "20 to 38 more AT mines (each beyond 2 SE)" | 594 | harness_pairs: rank +25±8.4, const +22±7.4, sat30 +38±6.6, cam_20_0 +20±6.8, cam_40_0 +36±12.6 (the five largest AT-miss sets: 248, 227, 217, 213, 210; all ratios ≥2.86) | derived-matches |
| 13 | "6 to 18 fewer answers on no box" | 595 | same rows, no box −17, −12, −18, −6, −15 | derived-matches |
| 14 | q16 "226 answers on no box (round 2: 150; +76 ± 43)" | 596 | harness_pairs:11 (+76 +- 43.2) | matches |
| 15 | Visible: contrast halved +8 ± 10 | 599 | harness_pairs:13 (+8 +- 9.9) | matches |
| 16 | gamma +19 ± 14 | 599 | harness_pairs:14 (+19 +- 13.9) | matches |
| 17 | blur +45 ± 15 | 599 | harness_pairs:15 (+45 +- 14.5) | matches (rounding) |
| 18 | logarithm +60 ± 15 | 599 | harness_pairs:17 (+60 +- 14.6) | matches |
| 19 | recoloured +44 ± 11 | 599-600 | harness_pairs:12 (+44 +- 11.0) | matches |
| 20 | JPEG +97 ± 24 (64 AT mines) | 600 | harness_pairs:16 (+97 +- 23.8 ; +64 +- 17.0) | matches |
| 21 | Visible rows inside 2 SE on the sum against r2 | 600-601 | harness_pairs:12-17 (max 32/19.6=1.6) | derived-matches |
| 22 | "AP misses fall in every row (by 6 to 26)" | 601 | harness_pairs:12-17 AP −6, −19, −26, −12, −21, −14 | derived-matches |
| 23 | no box rises under gamma and log "+38 ± 8, +40 ± 12" | 602 | harness_pairs:14,17 (+38 +- 8.2; +40 +- 12.0) | matches |
| 24 | q16 "Sixty-one ... in f0193, f0195, f0196" | 596-597 | work/r2/runs/final_r3/therm_q16_frames.tsv rows f0193/f0195/f0196 fa = 19, 27, 15 | derived-matches (19+27+15=61; column total fa=226) |
| 25 | "(round 2: 15)" | 597 | work/r2/runs/final_r2/therm_q16_frames.tsv fa = 5, 7, 3 | derived-matches (5+7+3=15; column total 150) |
| 26 | "from above 40 m" | 597 | report §2 l.111 (f0190–f0197); work/frames_summary.txt AT size 9.2/7.7/6.9 px | matches |
| 27 | "pays 2.9 nats ... where it paid 6.4" | 598 | work/r3/report/part_B.md:176 (−2.9, round 2 −6.4); work/STATE.md:417; ln(1−0.9466)=−2.93 from instr_final_r3_implants.md q_V | matches / derived-matches |
| 28 | Mine-free composites: 146 answers, 31 frames, 0.67/frame | 605 | T/r3_composites_final5.txt:2; work/r2/tables/tests_final_r3.md (146; 0-ans 186 → 217−186=31) | matches |
| 29 | "(round 2: 149 in 79 frames)" | 605-606 | work/r2/tables/tests_final_r2.md:10 (149; 0-ans 138); tests_final_r2_details.md:21-23 (34+26+19) | derived-matches (217−138=79) |
| 30 | by session 1.64 / 0.02 / 0.36; above 25 m 0.15 | 606 | r3_composites_final5.txt:2; tests_final_r3_details.md (123/75, 2/83, 21/59) | matches |
| 31 | 42 / 5 / 83 / 16 | 607 | r3_composites_final5.txt:2 | matches (sum 146) |
| 32 | "0.38 answers on no mine per mine-free frame" | 608 | 83/217 | derived-matches (0.382) |
| 33 | Morning AP mine boxed "13% of the time" | 609 | T/visibility_repaired.md:13 (morning AP 29/223 (0.13)) | matches |
| 34 | Prior half weight 155, double 129 | 609 | r3_composites_final5.txt:4,5 | matches |
| 35 | Few-mine set: 194 frames; 93 AP, 293 AT | 611 | work/r2/tables/tests_final_r3.md (fewmine 194, 93, 293) | matches |
| 36 | 32 / 31 / 99; round 2 28 / 23 / 102 | 611 | harness_pairs:3; r3_composites_final5.txt:8; tests_final_r2.md:9 | matches |
| 37 | AP +4 ± 1.7, AT +8 ± 3.7 | 612 | harness_pairs:3 | matches |
| 38 | "outside two standard errors" | 612 | 4/1.7=2.35; 8/3.7=2.16 | derived-matches |
| 39 | recall 0.75 / 0.83 / 0.87; 17 frames without an answer | 612-613 | r3_composites_final5.txt:8; tests_final_r3_details.md (0.754/0.833/0.868) | matches |
| 40 | round 2 recall 0.78 / 0.87 / 0.89; (9) | 613 | work/r2/tables/tests_final_r2_details.md:9-11 (0.785 [51/65=0.7846], 0.871, 0.894); tests_final_r2.md:9 (0-ans 9) | matches |
| 41 | Gamma law "mode 9.7 mines" | 616 | T/mines_in_view_repaired.txt [boxed]: shape 6.160, rate 0.5340 → (6.160−1)/0.5340=9.66; part_B.md:182 | derived-matches |
| 42 | Gamma: "26 / 20 / 168" and "388" | 616-617 | T/r3_composites_ref3.txt:9,2 | matches (but ref3 config, not final; see top) |
| 43 | Exponential: "32 / 31 / 99 and 146" | 617-618 | r3_composites_final5.txt:2,8 (ref3's exponential row: 32/30/99, 153) | matches (final5) |
| 44 | Camera AT +27 ± 7.3, no box −23, sum +7 ± 11.4 | 619 | T/ladder_instr_cam_20_0.txt:8 (+7 +- 11.4 (AT +27 +- 7.3)); no box 98−121=−23 | matches / derived-matches |
| 45 | Rank AT +23 ± 6.8 (sum +3 ± 10.8) | 619 | T/ladder_instr_therm_rank.txt:8 | matches |
| 46 | Visible fully covered "AT +91 ± 19.5" (twice: l.620, 646) | 620, 646 | T/ladder_instr_cover_100.txt:8 | matches |
| 47 | Implants: 73 frames, 292 discs per cell | 624 | T/instr_final_r3_implants.md (all cells 73 / 292) | matches |
| 48 | thermal AT row 0.01/0.25/0.66/0.77/0.22/0.66; 12.2 (cold 12.4) | 629 | instr_final_r3_implants.md (AT random rows, half-detection line) | matches |
| 49 | round-2 row 0.01/0.18/0.63/0.76/0.15/0.58; 13.1 (cold 14.1) | 630 | T/instr_final_r2_implants.md (AT random) | matches |
| 50 | qpred row 0.02/0.37/0.72/0.83/0.33/0.75; 10.3 (cold 10.6) | 631 | T/instr_final_r3_qpred_implants.md (AT random) | matches |
| 51 | thermal AP row "0.01 / 0.14 / 0.24; above 32" | 632 | instr_final_r3_implants.md (AP random +8/+16/+32; "warm all >32") | matches (the measured c=−16 value 0.10 is omitted) |
| 52 | visible AT row 0.00 / 0.19 / 0.74; 11.8 (morning 7.6) | 633 | instr_final_r3_implants.md (visible AT random; "warm all 11.8; warm morning 7.6") | matches |
| 53 | "half rate at 12 clutter sd" | 635 | 12.2 (row 48) | matches |
| 54 | "q_V falls from 0.95 to 0.76" | 636 | instr_final_r3_implants.md q_V med 0.9466 (c=0) → 0.7607 (c=+32) | matches |
| 55 | Predictive form: "visible silence then costs 1.6 nats" | 637 | instr_final_r3_qpred_implants.md q_V med 0.7897: ln(1−0.7897)=−1.56 | derived-matches |
| 56 | "finds the discs at 10 standard deviations" | 637 | qpred half-detection 10.3 | matches |
| 57 | "76 answers on no box where the operator makes 43" | 637-638 | qpred c=0 FA 76; final_r3 c=0 FA 43 | matches |
| 58 | qpred on dev "80 / 49 / 248 (+84 ± 17.7)" | 638 | T/sens_final5.txt:20 | matches (implants md does not hold it; sens_final5 does) |
| 59 | Cover AP recall 0.75, 0.44, 0.28, 0.23, 0.23 | 642 | T/instr_final_r3_cover.md (0.750, 0.444, 0.282, 0.226, 0.226) | matches |
| 60 | Cover AT recall 0.96, 0.93, 0.83, 0.70, 0.61 | 642 | same (0.964, 0.928, 0.826, 0.700, 0.615 [289/470=0.6149]) | matches |
| 61 | Round 2 AP 0.73, 0.44, 0.28, 0.21, 0.27; AT 0.96, 0.92, 0.83, 0.72, 0.67 | 643 | T/instr_final_r2_cover.md (0.734, 0.444, 0.282, 0.210, 0.266; 0.957, 0.917, 0.830, 0.723, 0.666) | matches |
| 62 | AP "loses two fifths of its recall with the first quarter" | 644-645 | (0.750−0.444)/0.750=0.41 | derived-matches |
| 63 | Fully covered: +27 ± 9.6; AT +24 ± 9.7 | 645-646 | harness_pairs:26 (cover_100) | matches |
| 64 | ladder cover 217 frames; registration AT +14 ± 4.7 | 646-647 | ladder_instr_cover_100.txt:1,9 | matches |
| 65 | "probability of a pattern gives back 30 ± 12.1" | 648 | T/cfg_on_sets_final3__final4.txt:3 (cover_100 difference −30 +- 12.1) | matches (sign reversed as "gives back") |
| 66 | "founder's position 22 ± 6.0" | 648 | T/cfg_on_sets_final4__final5.txt:3 (cover_100 −22 +- 6.0) | matches |
| 67 | Camera: morning AT misses "from 42 to 124–190" | 650 | T/instr_final_r3_cam.md (dev morning 42; cam morning AT 182, 139, 190, 124) | matches (non-control sets) |
| 68 | noon AT 2–3, afternoon 21–25 "against 2 and 17" | 651 | instr_final_r3_cam.md (noon 3/3/2/2; afternoon 25/21/25/21; dev 2, 17) | matches |
| 69 | "forty numbers of kind E" | 656 | report §5 table l.462-480: 8+4+4+1+1+4+4+14=40; work/r3/report/part_C.md:42 | derived-matches |
| 70 | LOSO table rows morning/noon/afternoon/all (12 triples, 310, 293) | 660-663 | T/loso_final5.txt:1-4 | matches |
| 71 | "higher by 17 ± 8.3 (@138 +12.6 ± 5.6)" | 665 | T/loso_final5.txt:4; T/loso_final5_pairs.txt:3-4 | matches (310−293=17) |
| 72 | round 2 "by 9, with seventeen numbers" | 666 | reports/FINAL_REPORT_round2.md:628,631 (300 vs 291); report l.94 / part_A.md:29 (seventeen) | derived-matches (300−291=9) |
| 73 | Parts: spacing +9 ± 4.3; priors and c 0 ± 5.1; mean number −1 ± 0.9; tail shapes −4 ± 4.3; object priors −6 ± 3.7 | 666 | T/loso_parts_final5.txt:3-7 | matches |
| 74 | "eighteen numbers with the law of the pattern" | 666 | §5 table: spacing laws E(14) + law of ln cv on a pattern E(4) | derived-matches |
| 75 | "parts do not add up to the whole" | 666 | 9+0−1−4−6=−2 vs +17 | derived-matches |
| 76 | half / quarter weight 314 and 318 | 666 | loso_parts_final5.txt:9,10 | matches |
| 77 | Without tail shapes 304 held out (284 in sample) | 666 | loso_parts_final5.txt:11 | matches |
| 78 | r2 re-run 108 / 76 / 116; r2 report 103 / 70 / 127, same sum | 668-669 | loso_final5_pairs.txt:5; T/loso_r2_vs_r3.txt:1; FINAL_REPORT_round2.md:628 | matches (both 300) |
| 79 | r3 − r2 held out +10 ± 13.3; AP −17 ± 9.5, AT −8 ± 4.9, no box +35 ± 13.3; @138 −4.6 ± 11.1 | 670-671 | loso_final5_pairs.txt:7-8 | matches |
| 80 | "finds 25 more boxes and answers 35 more times" | 671 | 17+8=25; no box +35 | derived-matches |
| 81 | "indistinguishable" at equal answers | 671 | loso_final5_pairs.txt:8 (−4.6 +- 11.1, share below 0 0.67) | matches |

Note: the harness table lists the camera rows in the order cam_0_100, cam_20_50, cam_40_50, cam_20_0, cam_40_0 (work/r3/final/harness_table.py:9-10). Each label was checked against its triple in harness_pairs and instr_final_r3_cam.md, and they agree.

---

### Part C: FINAL_REPORT.md §7 (lines 682-852), number trace

Files are in work/r3/tables/ unless a path is given. All cited files exist except `instr_final_r3_founder_implants.md` (cited at line 812 and also in HISTORY.md #54). Its content is in `instr_r3_visible_founder_implants.md` (headed "run `final_r3_founder`") and `instr_final_r3_implants.md`.

#### Discrepancies and not-found (most important first)

- "The size prior in place of the free band shares: 197 misses @138 against 157" | R9, l.823 | r9_runs.log: d_size final "at 138: ... (201 misses)" (d_size is the size law on objects, +135 answers on no box). 197 appears only in work/STATE.md:345 ("size law at candidate level + level 3: 197 vs 157 @138"). colour3_quick_B1.txt has an unrelated 197. 157 matches modelR_runs.txt:1 (ref3). | The cited table does not hold 197. The number is backed only by the running log, and the one table that exists for the size prior says 201.
- "Anchors sheared and staggered ... (with the test 112 / 100 / 125)" and "with the test, +6 ± 2.4" | R6 b, l.776-777 | Cited gate_tests_final3__final5.txt:5,7 and gate_tests_final3__final4.txt give 112/100/121 and "+5 +- 2.6". r6_final3.txt:20 gives 112/102/125 (random 335 vs 329 = +6, no SE). The report's values appear only in the uncited gate_tests_final3__soft1.txt:5,7 (112/100/125, +6 +- 2.4). | These are older numbers for final3. STATE.md says the null simulation was later fixed to be order-independent. The cited files hold the post-fix values.
- "objects 0.49 → 0.59" (M's two-level table reproduced on the round-2 run) | R2, l.725 | calib_base_r2.txt:12 objects sensors-only 0.49 -> 0.56 and :20 final 0.50 -> 0.56. STATE.md:280 "objects 0.49->0.56". Only ladder_inf.txt step 0 has "0.50->0.59", and HISTORY.md:99 has "round 2: 0.59". | The reproduction file says 0.56. The report quotes the ladder's step-0 value, with 0.49 in place of 0.50.
- "245 misses @138 against 201", "215–220", "1,064 answers on no box", "0.49 → 0.75", "evidence-only ... 0.49 → 0.26" | R2, l.731-739 | No table holds them. They are only in STATE.md:286-291,322-324 and HISTORY.md:98. Partial support: calib_t4.txt:12 has 0.49 -> 0.75 and calib_v_lr.txt:12 has 0.49 -> 0.26. | They cannot be traced to a run output.
- "it loses AT mines in the frames above 25 m (14 → 20)" | R4, l.752 | Only STATE.md:352,368. Not in modelR_results.md, r4_stress.txt or any table. | STATE-only.
- "37 statements were decided ... 11 adopted ..., 26 not" | Decisions, l.848-850 | No file lists or counts the 37 or the 26. The 11 named adopted items do count to 11. The text also appears in work/r3/report/part_E.md:167. | Cannot be checked against a file.
- "S's expectation (3–8 background dots per frame ...)" | R10, l.829 | Not in any work/ table, STATE or HISTORY (it is probably from a referee review, which I did not read). | Not found.
- "a list of some 150 objects" | R2, l.732 | Not found in work/ (grepped "150 objects", "~150", "about 150"). It appears only in part_E.md. | Not found.
- "(R6 a) The law then applies in 117 frames" | l.767 | r6_final3.txt:4 says 117 (matches). The post-fix gate_tests_* "true positions" say 116 frames, and ladder_inf.txt step 6 says 116. | Minor: two versions of the same run exist.
- "and 12 afternoon ones" | R10, l.827 | dot3_results.md:24 (group table): afternoon small missed by ref3, found by dot = 10. dot3_results.md:27: afternoon found ref3 14 / dot 26, and 26 − 14 = 12. | Derived-matches under one reading, ambiguous under the other.
- Note (not an error): R2 "removing the shapes changes the final operator by −9 ± 5.8" matches sens_final5.txt:8. HISTORY.md #37 says instead "−1 ± 9.0 after [the object law]". The two files are inconsistent with each other.

#### Full table

| # | claim (quoted, short) | report line | file:line | status |
|---|---|---|---|---|
| 1 | final vs round 2 "+2 ± 12.8; AP −1 ± 6.3, AT −1 ± 4.7, no box +4 ± 11.1; by session −7 ± 9.4, +12 ± 7.3, −3 ± 5.4" | 693-694 | cmp_r2_final_r2__final_r3.txt:3 | matches |
| 2 | "+0.8 ± 10.0 misses @138" | 694 | cmp_r2_final_r2__final_r3.txt:4 | matches |
| 3 | "missed boxes −2 ± 6.1" (physical mines) | 695 | boot_sites_r2_final_r2__final_r3.txt:4 | matches |
| 4 | ladder 0: 91/62/138, 153 misses | 703 | ladder_inf.txt:2 | matches |
| 5 | ladder 1: 99/69/122, −1 ± 7.4, +2.9 ± 6.5 | 704 | ladder_inf.txt:5-6 | matches |
| 6 | ladder 2: 98/64/154, +26 ± 6.8, +8.6 ± 6.6 | 705 | ladder_inf.txt:9-10 | matches |
| 7 | ladder 3: 87/63/166, 0 ± 12.7, −5.9 ± 6.4 | 706 | ladder_inf.txt:14-15 | matches |
| 8 | ladder 4: 85/62/161, −8 ± 4.5, −2.3 ± 3.2 | 707 | ladder_inf.txt:19-20 | matches |
| 9 | ladder 5: 83/61/143, −21 ± 10.2, −10.9 ± 5.7 | 708 | ladder_inf.txt:24-25 | matches |
| 10 | ladder 6: 93/64/141, +11 ± 8.4, +11.0 ± 6.4 | 709 | ladder_inf.txt:29-30 | matches |
| 11 | ladder 7: 96/66/134, −2 ± 8.6, +6.0 ± 4.4 | 710 | cmp_ladder_inf_6__g_base.txt:2-4 (not in ladder_inf.txt, whose step 7 is the foreign body) | matches |
| 12 | ladder 8: 90/66/148, +8 ± 10.4, +0.9 ± 8.9 | 711 | cmp_g_base__final3.txt:2-4 | matches |
| 13 | ladder 9: 89/63/146, −6 ± 6.9, −7.4 ± 4.5 | 712 | cmp_final3__final4.txt:2-4 | matches |
| 14 | ladder 10: 90/61/142, −5 ± 3.3, −2.6 ± 1.5 | 713 | cmp_final4__final5.txt:2-4 | matches |
| 15 | R1 warm area 20 or 40%, linear share 0 or 50% | 720-721 | instr_final_r3_cam.md:5-10 (sets cam_20/40_0/50) | matches |
| 16 | R2 candidates 0.49 → 0.84 | 724 | calib_base_r2.txt:4 | matches |
| 17 | R2 objects 0.49 → 0.59 | 725 | calib_base_r2.txt:12,20 (0.56); STATE.md:280 (0.56); ladder_inf.txt:2 (0.50->0.59) | differs (file value: 0.56 in the reproduction table) |
| 18 | tail shapes +26 ± 6.8 | 727 | ladder_inf.txt:9 | matches |
| 19 | "32 more answers on no box" | 727 | ladder_inf.txt:4,8 | derived-matches: 154−122=32 |
| 20 | removing shapes −9 ± 5.8 in sample | 728 | sens_final5.txt:8 | matches |
| 21 | −6 held out | 728 | loso_parts_final5.txt:9,11 | derived-matches: 304 (tail shape 1 held out) − 310 (all held out) = −6 |
| 22 | Level 3: 245 vs 201 @138 | 731 | STATE.md:286; HISTORY.md:98 | not found in tables (STATE/HISTORY only) |
| 23 | "some 150 objects" | 732 | — | not found (grepped "150 objects", "~150", "about 150") |
| 24 | pooled 0.49 → 0.75 | 734 | calib_t4.txt:12; STATE.md:288 | matches (run identity t4 inferred) |
| 25 | deconvolution 0.49 → 0.50, 0.70 → 0.76 | 735 | calib_u_e.txt:12-13 (sensors-only objects); STATE.md:289-290; HISTORY.md:99 | matches |
| 26 | geometry grouping 215–220 | 737 | STATE.md:287,322; HISTORY.md:98 | not found in tables (STATE/HISTORY only) |
| 27 | 1,064 answers on no box | 738 | STATE.md:291; HISTORY.md:98 | not found in tables (STATE/HISTORY only) |
| 28 | evidence-only 0.49 → 0.26 | 739 | calib_v_lr.txt:12; STATE.md:323 | matches |
| 29 | c self-consistent at 3.48 | 742 | chain_final3.txt:2-3 | matches |
| 30 | q_V mean 0.91 | 743 | chain_final3.txt:1 (state 0 q mean 0.906) | matches (rounded) |
| 31 | "mode at 0.997" (round-2 prior) | 743 | not found as 0.997 (instr_final_r2_* have q_V med 0.997x) | not found exactly (context only) |
| 32 | R3 dev −1 ± 7.4 | 743 | ladder_inf.txt:5 | matches |
| 33 | gain, probability 0.98 | 745 | r3_composites_final5.txt:13 (0.978) | matches |
| 34 | model R: six cases of six | 749 | modelR_results.md:117 | matches |
| 35 | noon:15 17 → 10; morning:10 28 → 24 | 749-750 | sites_g_base.tsv vs sites_g_mR.tsv (215: 17→10; 110: 28→24); STATE.md:352 | matches |
| 36 | 92/61/140, −11 ± 12.1, @138 −10.3 ± 10.1 | 750 | cmp_final3__g_fin.txt:2-4 | matches |
| 37 | held out −21 ± 13.2 | 750 | loso_modelR_vs_final.txt:3 | matches |
| 38 | JPEG-40 +25 ± 8.5 on 73 frames | 751 | r4_stress.txt:1,6 | matches |
| 39 | AT above 25 m 14 → 20 | 752 | STATE.md:352,368 | not found in tables (STATE only) |
| 40 | energy term +27 ± 10 | 754 | modelR_results.md:150,193 (+27 +- 10.0) | matches |
| 41 | recolouring in floating point changes nothing; rounding −2 ± 4.7; clipping +53 ± 12.4 | 757 | colour3_results.md:158,204 | matches |
| 42 | rails out 181 → 178 | 758 | colour3_results.md:126-127 (green_both) | matches |
| 43 | zero votes +91 ± 18; morning AT 48 → 112 | 759 | colour3_results.md:48,215 (+91 +- 18.2) | matches |
| 44 | 95% of morning boxes have a saturated pixel | 759 | colour3_results.md:30 (598/626, 95.5%) | matches |
| 45 | 13 most deviant pixels; 181 → 177 | 760-761 | colour3_results.md:19,128 | matches |
| 46 | dev −9 ± 4.1 with reference priors | 761 | colour3_results.md:50,154 | matches |
| 47 | +5 ± 3.3 re-estimated | 761 | remeasure_final.txt:15 | matches |
| 48 | "2.2 standard errors" | 762 | — | derived-matches: 9/4.1 = 2.20 |
| 49 | 99.9% quantile: 167; AP +10 ± 3.4 | 762 | colour3_results.md:129,53 | matches |
| 50 | test at 5% applies in 117 frames; round-2 gate 186 | 767-768 | r6_final3.txt:3-4 | matches (gate_tests_* and ladder_inf say 116 for the test) |
| 51 | price on dev +17 ± 7.4 | 768 | r6_final3.txt:7 | matches |
| 52 | lost 38 ± 14.3 more than round 2 (camera) | 769 | harness_pairs_r3_test5.txt:9 | matches |
| 53 | +53 ± 16.1 on the test alone; +50 ± 16.5 rank | 770 | ladder_instr_cam_20_0.txt:8; ladder_instr_therm_rank.txt:8 | matches |
| 54 | against the test: dev −6 ± 6.9 (@138 −7.4 ± 4.5) | 772 | cmp_final3__final4.txt:3-4 | matches |
| 55 | camera −19 ± 8.6; rank −24 ± 10.6; covered −30 ± 12.1 | 772-773 | cfg_on_sets_final3__final4.txt:1-3 | matches |
| 56 | held out −13 ± 7.5 (@138 −13.1 ± 4.3) | 773 | loso_final4_pairs.txt:13-14 | matches |
| 57 | composites unchanged | 773 | cfg_on_sets_final3__final4.txt:4 (+0 ± 1.3) | matches |
| 58 | random anchors 122/99/123 vs 116/98/114, +16 ± 4.5; P₁ mean 0.21 | 775-776 | gate_tests_final3__final5.txt:11,13,16 | matches |
| 59 | with the test +6 ± 2.4 | 776 | gate_tests_final3__soft1.txt:7 (+6 ± 2.4); cited gate_tests_final3__final5.txt:7 (+5 ± 2.6) | differs (cited-file value: +5 ± 2.6) |
| 60 | round-2 gate, 133 boxed mines removed | 776 | r6_final3.txt:20 | matches |
| 61 | sheared 103/87/138 | 777 | gate_tests_final3__final5.txt:14 | matches |
| 62 | sheared with the test 112/100/125 | 777 | gate_tests_final3__soft1.txt:5; cited gate_tests_final3__final5.txt:5 = 112/100/121; r6_final3.txt:18 = 112/102/125 | differs (cited-file values: 112/100/121 or 112/102/125) |
| 63 | mirror: 30 non-mines vs 31; 7 boxed vs 69 | 778-779 | gate_tests_final3__final5.txt:12,15 | matches |
| 64 | edge one weight +1 ± 0.9 | 780 | r6_final3.txt:10 ("with − without −1 ± 0.9") | matches (sign reversed) |
| 65 | border admissions 3 of 11, 7 of 15 | 781 | r6_final3.txt:13-14 | matches |
| 66 | f0043 +12.8 → −17.2 | 783 | r6_final3.txt:11 (12.82, −17.18) | matches |
| 67 | answered again +9.7 | 784 | gate_tests_final3__final5.txt:17 (9.71) | matches |
| 68 | round-2 law removed 14 boxed; present one 6 | 785-786 | final_final_r3.txt:77-78 | matches |
| 69 | third population 8·10⁻⁴; no answer changes | 786 | r6_final3.txt:5,9 | matches |
| 70 | by session −30 ± 14.0, −12 ± 6.0, +7 ± 2.2 | 787 | gate_tests_final3__final5.txt:16 | matches |
| 71 | 116/98/114 vs 90/61/142: −35 ± 15.4 | 789 | gate_tests_final3__final5.txt:10-11,16; sens_final5.txt:44 | matches |
| 72 | −47.9 ± 11.7 @138 | 790 | sens_final5.txt:44 (+47.9 ± 11.7, no law minus final) | matches (sign reversed) |
| 73 | admits 92 mines for 31 non-mines | 790 | gate_tests_final3__final5.txt:11 (69/23/31) | derived-matches: 69+23=92 |
| 74 | R7a +8 ± 10.4, @138 +0.9 ± 8.9; no box +14 ± 6.9 | 793-794 | cmp_g_base__final3.txt:3-4 | matches |
| 75 | views: morning:6 9→5, afternoon:14 6→4, noon:15 17→15, morning:10 28→31 | 794-795 | sites_g_base.tsv vs sites_final3.tsv (106, 314, 215, 110) | matches |
| 76 | R7b +44 ± 18.1; @138 +63.7 ± 14.7 | 797-798 | th3_pairs.txt:1; cmp_th_reg__th_wc.txt:3-4 | matches |
| 77 | noon:15 17 → 21 | 798 | sites_th_reg.tsv (17) vs sites_th_wc.tsv (21) | matches |
| 78 | morning loses 28 ± 16.6 AT | 799 | th3_pairs.txt:2 | matches |
| 79 | signed rim +29.2 ± 11.2 @138 | 799 | cmp_th_reg__th_wcs.txt:4; th3_pairs.txt:21 | matches |
| 80 | alternatives noon:15 17 → 12; +12 ± 15.8; morning AT +10 ± 6.5 | 801 | sites_th_wc_alt.tsv (12); th3_pairs.txt:5-6 | matches |
| 81 | palette exclusive +6 ± 18.6 | 803 | th3_pairs.txt:13; cmp_th_wc__th_pal.txt:3 | matches |
| 82 | palette alternatives −12 ± 16.1, morning AT +13 ± 5.1 | 804 | th3_pairs.txt:17-18 | matches |
| 83 | R8 before registration −8 ± 4.5 | 808 | ladder_inf.txt:19 | matches |
| 84 | founder 90/61/142 vs 89/63/146, −5 ± 3.3 | 811 | cmp_final4__final5.txt:1-3 | matches |
| 85 | 292 discs at 32 sd: 56% with R8, 77% at founder | 812-813 | instr_r3_visible_implants.md:13 (0.56, 164/292); instr_r3_visible_founder_implants.md:10 and instr_final_r3_implants.md:13 (0.77, 225/292) | matches (cited instr_final_r3_founder_implants.md does not exist) |
| 86 | transformed sets: covered −22 ± 6.0, camera +2 ± 3.3, rank +8 ± 3.3 | 815-816 | cfg_on_sets_final4__final5.txt:1-3 | matches |
| 87 | R9 morning:10 28 → 24 | 821 | sites_d_dome.tsv (24); sites_ref3.tsv / sitesel_ref3.txt (28) | matches |
| 88 | +28 ± 14 @138; raise-only +28 ± 12; lower-only +44 ± 18 | 821-822 | r9_runs.log (d_dome +28.3 ± 13.8; d_raise +28.1 ± 12.3; d_lower +44.3 ± 17.9); cmp_d_ref__d_dome.txt:4 | matches |
| 89 | size prior 197 vs 157 @138 | 823 | STATE.md:345 only; r9_runs.log d_size = 201 misses @138; 157 = modelR_runs.txt:1 ref3 | differs / not found in table (table value 201) |
| 90 | re-estimated +19 ± 15.0, @138 +22.5 ± 14.2 | 824 | remeasure_final.txt:9-10 | matches |
| 91 | R10 19 of 50 noon views | 827 | dot3_results.md:23,27 | matches |
| 92 | 12 afternoon ones | 827 | dot3_results.md:27 (26 − 14 = 12); :24 (10) | derived-matches (26−14=12); ambiguous |
| 93 | M117, M125, M126 found | 828 | dot3_results.md:141,145,146 | matches |
| 94 | +67 ± 20 answers on no box | 828 | dot3_results.md:155,163 (+67 ± 19.9) | matches |
| 95 | re-estimated +57 ± 15.6, @138 +27.7 ± 12.6 | 828 | remeasure_final.txt:4-5 | matches |
| 96 | fitted q in frost 0.27 | 829 | dot3_results.md:172 (morning 0.275) | matches |
| 97 | S's expectation 3–8 dots | 829 | — | not found in work/, STATE, HISTORY |
| 98 | R11 86/63/184, +29 ± 12.7, no box +36 ± 8.3; @138 +3.2 ± 11.1 | 833-834 | cmp_final3__g_two2.txt:2-4; quick_g_two2.txt:1 | matches |
| 99 | views morning:6 5→2, morning:12 11→1, morning:10 31→27 | 835 | sites_final3.tsv vs sites_g_two2.tsv; sitesel_final3/g_two2.txt | matches |
| 100 | objects stay calibrated | 836 | quick_g_two2.txt:3 (0.49->0.46, 0.70->0.70, 0.88->0.88) | matches (qualitative) |
| 101 | 33 morning answers on no box added: 12 on mines without a box, 18 on no site | 836-837 | account_g_two2.md vs account_final3.md §1-2 (morning) | derived-matches: 102−69=33; (17−16)+(25−20)+(16−10)=12; 39−21=18 |
| 102 | misfire fires in 19; 1/29/18 vs 1/29/10 | 838 | r11_misfire.txt:2 | matches |
| 103 | seven statements built, four moved their target views | 845-846 | STATE.md (round 3 closed: "seven statements built, none adopted") | derived-matches: R4, R5, R7b, R7c, R9, R10, R11 = 7; target views moved: R4, R9, R10, R11 = 4 |
| 104 | 37 decided, 11 adopted, 26 not | 848-850 | — (11 named items count to 11) | not found (no file enumerates 37 / 26) |

---

### Part D: FINAL_REPORT.md §8 (lines 854-935) and §9 (lines 937-967), traced

Paths are relative to /lab/work/r3/tables/ unless given otherwise. Helper scripts: /tmp/revE3/trace/partD_high.py (lists the missed boxes in the frames from above 25 m; it loads the final_r3 run read-only), /tmp/revE3/trace/partD_counts.py (counts over account_final_r3_answers.tsv and _objects.tsv).

#### Discrepancies and not-found (most important first)

- "S's third population (a foreign body, 8·10⁻⁴ per mine) would take 2.6 more" (f0043) | §8.3 l.934 | **not found.** Grepped "2.6", "2.6 more", "2.6 nats", "-2.6" over work/r3 (tables, report), work/STATE.md and reports/HISTORY.md. The only "-2.6" hits are unrelated @138 differences. The foreign body was measured only under the 5% test: −17.18 → −22.87, so 5.7 more (r6_final3.txt:11). STATE.md:379-380 says "Foreign-body term: no effect anywhere ... keep foreign=0 in the final operator". No file has a foreign-body run on the final (P₁) configuration | an unsourced number in the paragraph about the round's best-known false answer.
- "Of E's seven bright AP views ... M117, M122, M126 and M137 lower" | §8.1(e) l.900-902 | final_final_r3.txt:71 maps M137 to f0195 box 2, **at_plastic, half-size 3.9, v_V 5.1**. That is not an AP body and not bright. M126 (l.70) has v_V 7.7. Reviewers describe M125/M126/M137 as "bright AP bodies with 9–11 nats" that the law *removed* (reports/REVIEW_E_2_reply1.md:108, REVIEW_M_2.md:274-275). But the file's round-2 values for M126 (−3.62) and M137 (−2.78) are sensor-negative, and neither is in the round-2 "removed 14" list (final_final_r3.txt:78) | the M-label to box mapping for M126/M137 may be wrong, or the report's "AP" label is wrong for M137. The "lower" ordering itself matches (−2.77, −3.87, −3.33, −12.71 are all below −0.3).
- "a camera that equalises its display costs up to 156 AT mines in a frosty morning and almost nothing later in the day" | §9 l.952-953 | +156 is the all-session AT difference of cam_40_0 against dev (harness_pairs_final_r3.txt:20; 217 − 61 = 156). The morning share is 190 − 42 = **148**, noon 0, afternoon +8 (instr_final_r3_cam.md:9 against r2:dev l.12) | minor: 156 is attributed to the morning when it is the total.
- "A thermal-only mine is answered at half rate at 12 clutter standard deviations" | §9 l.951-952 | holds for **AT-size** implants only: warm 12.2, cold 12.4 (instr_final_r3_implants.md:17). AP-size thermal-only implants never reach half rate (">32" warm, ">16" cold; l.40) | qualification missing.
- R10 "finds a third of them at 67 more answers on no box" | §8.1(c) l.893 | +67 ± 19.9 is measured against ref3 (cmp_ref3__dot.txt:3; dot3_results.md:156). §7 R10 (report l.828) gives the re-estimated value +57 ± 15.6. "A third" is approximate: 19/50 noon views = 0.38, all listed views (45−14)/(96−14) = 0.38 (dot3_results.md:23,25) | minor: §8 uses the older, un-re-estimated cost.
- "Mostly AT plastic seen at 3–5 px" | §8.1(e) l.898 | derived (partD_high.py). Of the 21 misses in the 21 high frames, 14 are AT plastic and 11 of them are at 3.5–5.2 px half-size (f0191–f0197). The other 3 AT plastic (f0050/51/53) are 6.4–8.2 px, 2 are AT metal and 5 are AP | "mostly" rests on 11/21; this group definition has no table in any file.
- Remedy view counts in (a), (b), (d) use baselines other than the final operator: morning:10 R11 31→27 (final: 28), noon:15 R7b 17→12 (final: 14), morning:12 R11 11→1 (final: 10) (sitesel_final3.txt:7-10, sitesel_g_two2.txt, thermal3_results.md:135) | consistent with "R4–R11 were re-measured on the first assembly". Note only: "12 instead of 17" is read against 14 in the same sentence.
- "the strongest thermal object of its frames, unboxed five times" (morning:5) | §8.2 l.919 | no table. The wording comes from reports/REVIEW_S_2.md:254-255 (S's reading). "Unboxed five times" matches account_final_r3.md:35 (5 answers, f0043 f0066–f0070) | the qualitative attribution is not in a file.
- morning:10 "thermal 1.0" | §8.1(a) l.882 | sitesel_final5.txt:2 gives 1.05, which rounds to 1.0 or 1.1 | trivial.

#### Full table

| # | claim (quoted, short) | report line | file:line | status |
|---|---|---|---|---|
| 1 | "Missed boxes (151)" | 860 | error_groups_final_r3.txt:16; account_final_r3.md:12 | matches |
| 2 | slips 3 / 3 / 3 (f0014, f0044, f0048) | 864 | error_groups_final_r3.txt:3; account_final_r3.md:190-192 | matches |
| 3 | border 93 / 19 / 20 | 865 | error_groups_final_r3.txt:4 | matches |
| 4 | above 25 m (21 frames) 163 / 21 / 15 | 866 | error_groups_final_r3.txt:1,5; partD_high.py lists 21 frames | matches |
| 5 | morning:10 41 / 25 / 25 | 867 | error_groups_final_r3.txt:6 | matches |
| 6 | noon:15 26 / 13 / 14 | 868 | error_groups_final_r3.txt:10 | matches |
| 7 | noon:1 37 / 15 / 13 | 869 | error_groups_final_r3.txt:9 | matches |
| 8 | morning:12 15 / 10 / 10 | 870 | error_groups_final_r3.txt:7 | matches |
| 9 | morning:6 41 / 2 / 4 | 871 | error_groups_final_r3.txt:8 | matches |
| 10 | other AP <4 px 28 / 15 / 12 | 872 | error_groups_final_r3.txt:15 | matches |
| 11 | other AP 4–6 px 98 / 16 / 19 | 873 | error_groups_final_r3.txt:11 | matches |
| 12 | other AP >6 px 164 / 9 / 13 | 874 | error_groups_final_r3.txt:13 | matches |
| 13 | other AT 1,054 / 3 / 5 | 875 | error_groups_final_r3.txt:12,14 | derived-matches: 8+1046=1054; 1+2=3; 1+4=5 |
| 14 | column sums | 862-875 | error_groups_final_r3.txt:16 | derived-matches: boxes 1763, missed 151, round 2 153 |
| 15 | "Thirty-three of the sixty sites" | 877 | account_final_r3.md:174; partD_counts.py (60 site rows, 33 with a miss) | matches |
| 16 | "four of them carry 67 of the 127 misses that fall on a site" | 877-878 | account_final_r3.md:132,182 | derived-matches: 28+15+14+10=67; 127 on a site |
| 17 | recall 0.46 below 4 px; 0.83 at 4–6; 0.91–1.00 above | 878 | final_final_r3.txt:26-32 | matches |
| 18 | border 0.80 against 0.92 | 878-879 | final_final_r3.txt:33 | matches |
| 19 | morning:10 28 of 50; 27 in round 2 | 881 | account_final_r3.md:136; account_final_r2_repaired_objects.tsv:2 | matches |
| 20 | morning:10 visible 5.7, thermal 1.0 nats | 882 | sitesel_final5.txt:2 (5.72, 1.05) | matches (rounding) |
| 21 | R11 finds four more, +36 answers on no box | 883-884 | sitesel_final3.txt:7 (31) vs sitesel_g_two2.txt:2 (27); cmp_final3__g_two2.txt:3 (+36 ± 8.3) | derived-matches: 31−27=4 |
| 22 | R9 finds four | 884 | sites_d_dome.tsv (110: 24) vs sites_ref3.tsv (28); dome3_results.md:29 | derived-matches: 28−24=4 |
| 23 | R4 finds four, fails under compression | 884-885 | modelR_results.md:173 (28→24); r4_stress.txt:6 (+25 ± 8.5 vis_jpeg) | derived-matches |
| 24 | noon:15 14 of 27 | 887 | account_final_r3.md:138 | matches |
| 25 | noon:15 visible 7.7, thermal zero | 887-888 | sitesel_final5.txt:4 (7.73, 0.00) | matches |
| 26 | R7b alternatives: 12 instead of 17; +10 ± 6.5 morning AT | 888-889 | thermal3_results.md:135 (17 th_reg, 12 th_wc_alt); th3_pairs.txt:6; thermal3_results.md:116 | matches (baseline th_reg=17, not final 14) |
| 27 | noon:1 15 of 39, median missed 2.7 px | 891 | account_final_r3.md:137 (2.739) | matches |
| 28 | "other AP below 6 px": 31 | 891-892 | error_groups_final_r3.txt:11,15 | derived-matches: 15+16=31 |
| 29 | R10 finds a third, 67 more answers on no box | 893 | dot3_results.md:23,25,156; cmp_ref3__dot.txt:3 | derived-matches (approx.): 19/50=0.38; +67 vs ref3 (re-estimated +57 in §7) |
| 30 | morning:12 10 of 15, 6.4 px, visible 5.8, no thermal | 895-896 | account_final_r3.md:139 (6.362); sitesel_final5.txt:5 (5.78, 0.00) | matches |
| 31 | R11 finds all but one (morning:12) | 896 | sitesel_final3.txt:9 (11) vs sitesel_g_two2.txt:5 (1) | matches |
| 32 | above 25 m: 21; 15 in round 2 | 898 | error_groups_final_r3.txt:5 | matches |
| 33 | "Mostly AT plastic seen at 3–5 px" | 898 | partD_high.py: 14/21 AT plastic, 11 at 3.5–5.2 px | derived-matches (marginal) |
| 34 | f0164, f0191, f0195: operator answers nothing | 899-900 | final_final_r3.txt:55,56,60 (0/0); partD_high.py nanswers 0 | matches |
| 35 | round 2 answered there | 900-901 | final_final_r3.txt:55,56,60 ([2/1/0],[2/1/0],[3/1/1]) | matches |
| 36 | M125 now found | 901 | final_final_r3.txt:69 | matches |
| 37 | M120, M121 log-odds −0.1, −0.3; visible 10.9, 10.5; thermal zero | 901-902 | final_final_r3.txt:66-67 | matches |
| 38 | M117, M122, M126, M137 lower | 902 | final_final_r3.txt:65,68,70,71 (−2.77, −3.87, −3.33, −12.71) | matches; but M137 is at_plastic 3.9 px (see discrepancies) |
| 39 | level set: 15 of 19 missed border boxes, 72 of 74 found | 903-904 | levelset_check_final_r3.txt:1-2 | matches |
| 40 | M152 4.5 nats cold side | 904 | levelset_check_final_r3.txt:5 (4.48) | matches |
| 41 | M152 now found | 905 | final_final_r3.txt:72; levelset_check_final_r3.txt:5 | matches |
| 42 | 13 of the 19 border misses are AT | 906 | levelset_check_final_r3.txt:3 | matches |
| 43 | law removes 6 (round 2: 14), admits 69 | 908-909 | final_final_r3.txt:77-78 | matches |
| 44 | 153 missed then; 25 now found; 23 found then missed now | 911 | final_final_r3.txt:34; error_groups_final_r3.txt:16 | matches; derived 153−25+23=151 |
| 45 | "no group by more than four boxes except (e)" | 913 | error_groups_final_r3.txt:3-15 | derived-matches: changes 0,−1,+6,0,−1,+2,0,−2,+3,−3,−4,−2 |
| 46 | answers on a mine without a box: 72 | 915 | account_final_r3.md:25; final_final_r3.txt:4 | matches |
| 47 | 64 on boxed-elsewhere sites, 8 on two never-boxed morning places | 917 | account_final_r3.md:18-20,25,36-37 | derived-matches: 38+26=64; 4+4=8 |
| 48 | morning:16 17, afternoon:16 12, noon:20 7, morning:18 6, morning:5 5 | 918-919 | account_final_r3.md:31-35 | matches |
| 49 | morning:5 "strongest thermal object of its frames" | 919 | reports/REVIEW_S_2.md:255 only | not found in tables (S's statement) |
| 50 | "half of all answers on no box" | 919 | 72/142 (account_final_r3.md:12,25) | derived-matches: 0.51 (72/138 = 0.52 registered) |
| 51 | 66 on no site; round 2: 54; 4 unregistered | 921 | account_final_r3.md:22-23; account_final_r2_repaired.md:22 | matches |
| 52 | 35 on 11 places answered in two or more frames | 923 | account_final_r3_offsite.txt:3-4 | derived-matches: 19+16=35; 8+3=11 |
| 53 | one object in eight noon frames, 5.5 AT sizes from nearest site | 923-924 | account_final_r3_offsite.txt:10 | matches |
| 54 | inventory: three mines not in the layout (two morning, one noon) | 924-925 | work/r3/layout/out/repair.txt:107; work/r3/layout/README.md:35 | matches |
| 55 | by session 19 / 21 / 26 | 926 | account_final_r3.md:22; offsite_origin_final_r3.txt:2-4; partD_counts.py | matches |
| 56 | noon had 12 in round 2 | 926 | account_final_r2_repaired.md:22 | matches |
| 57 | of 21 noon: sensors alone 15; round 2 answered 4; pattern probable in 5 frames | 926-928 | offsite_origin_final_r3.txt:3 | matches |
| 58 | eleven within 12 px of border, four on mines without a box; round 2 twelve | 929-930 | final_final_r3.txt:80-81; partD_counts.py (11: 3 a_unboxed + 1 a_probable) | matches |
| 59 | f0043 most confident false answer of round 2 | 932 | account_final_r2_repaired.md:63 (11.06, highest answer on no box) | matches |
| 60 | f0043 sensor +12.8, final +9.7 | 932-933 | final_final_r3.txt:63; gate_tests_final3__final5.txt:16 | matches |
| 61 | under the test refused (−17.2) | 933 | gate_tests_final3__final5.txt:8; r6_final3.txt:11 | matches |
| 62 | P₁ = 0.955; ln(1 − P₁) = 3.1 nats | 933-934 | gate_tests_final3__final5.txt:16 | derived-matches: ln(0.045) = −3.10; 12.82−9.71 = 3.11 |
| 63 | foreign body 8·10⁻⁴ per mine | 934 | work/STATE.md:360 ({"foreign":0.0008}) | matches |
| 64 | foreign body "would take 2.6 more" | 934 | none; r6_final3.txt:11 gives 5.7 more under the test | not found (grepped "2.6", "2.6 more", "-2.6", "2.6 nats" in work/r3, STATE.md, HISTORY.md) |
| 65 | forty January numbers (§5) | 943 | FINAL_REPORT.md §5 kind-E counts | derived-matches: 8+4+4+1+1+4+4+14 = 40 |
| 66 | one session left out: +17 ± 8.3 | 943 | loso_final5.txt:4 | matches |
| 67 | half the answers on no box are mines without a box | 945-946 | account_final_r3.md:25 | derived-matches 72/142 |
| 68 | thermal-only mine at half rate at 12 clutter SD | 951-952 | instr_final_r3_implants.md:17 (12.2 / 12.4) | matches for AT size only (AP >32) |
| 69 | equalising camera up to 156 AT mines in a frosty morning | 952-953 | harness_pairs_final_r3.txt:20 (+156, all sessions); instr_final_r3_cam.md:9 (morning 190 vs 42) | differs (file: 156 is the total; morning part 148) |
| 70 | quantised display produces false answers | 953-954 | harness_pairs_final_r3.txt:11 (therm_q16 226 no box) | matches |
| 71 | quarter covered: AP 0.75 → 0.44, AT 0.96 → 0.93 | 956-957 | instr_final_r3_cover.md:7-8 (0.750→0.444; 0.964→0.928) | matches |
| 72 | JPEG quality 40: 128 / 125 / 137 | 958 | harness_pairs_final_r3.txt:16 | matches |
| 73 | above about 40 m it may answer nothing | 961 | final_final_r3.txt:56,60 (f0191, f0195: no answers); "frames with no answer: 3" l.52 | matches (third empty frame is f0164) |
| 74 | composites: 0.67 answers per frame, 0.38 on no mine | 962 | r3_composites_final5.txt:2 | derived-matches: 146/217=0.67; 83/217=0.38 |
| 75 | random anchors 122 / 99 / 123 vs 116 / 98 / 114 without the law | 965 | gate_tests_final3__final5.txt:10,12 | matches |
| 76 | sheared and staggered 103 / 87 / 138 | 967 | gate_tests_final3__final5.txt:13 | matches |

Cited files: all exist. r6_final3.txt holds only the foreign-body result under the 5% test (final3), not under the final operator. Round-2 group numbers come from the round-2 column of error_groups_final_r3.txt. The other round-2 numbers come from work/r3/tables/account_final_r2_repaired*.
