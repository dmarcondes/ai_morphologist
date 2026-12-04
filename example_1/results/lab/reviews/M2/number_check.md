# Number check: FINAL_REPORT.md (round 2) against the lab's logs and the organiser's run

Reviewer M, round 2. A bounded check. Scripts: `reviews/M2/cmp_organiser.py` (organiser outputs against the lab's run),
`reviews/M2/derived_checks.py` (small recomputations from logs), `reviews/M2/ast_compare.py` (code of `operators/final` against
`work/r2/op_F`, with docstrings and comments ignored). All of them read the lab and write nothing to it. Paths below are relative to
`work/r2/` unless another path is given.

## 1. Organiser run against the lab's FINAL run

| item | organiser (`organiser_runs/round_2/`) | lab (`out_FINAL/*.pkl`, `eval_FINAL.txt`) | verdict |
|---|---|---|---|
| images compared | 152 npz | 152 entries in 38 pkl | - |
| answered regions per image | 78 regions, all at or above region_threshold 0 | same count in every one of the 152 images | confirmed |
| region centroids (ndi.center_of_mass of region_labels) and scores | max abs difference 0 px, 0 | | confirmed (identical) |
| `mc` rows per image, and rows at or above mc_threshold | same length in every image; 1306 answered | same; 1306 (= 648 on paint + 658 away in eval_FINAL) | confirmed |
| `mc` values (y, x, score) | max abs difference 0 | | confirmed (identical) |
| mc_threshold, region_threshold | identical in all 152 images | | confirmed |
| totals | 5 missed / 14 false / 0 / 2 (w12, w13) | 5 / 14 / 0 / 2 ['w12', 'w13']; 30 regions on priors (organiser npz: 30 as well) | confirmed |
| errors per woman (missed, false), 38 women | `errors_by_woman.csv` | parsed from the MISS/FALSE lines of eval_FINAL | confirmed, 0 women differ |
| errors per image (logs/*.json against eval_FINAL lines) | | | confirmed, 0 images differ |
| time / memory | median 47.5 s, max 85.3 s (w37), peak 1319 MB, one process per woman | median 43.8 s, max 95.0 s, maxrss 1.18 GB (4 processes at a time) | not compared as equal (different conditions); see D5 |

The operator hash in the organiser README was not reproduced (its hashing method is not stated). `ast_compare.py`: the code of
`operators/final/*.py` is identical to `work/r2/op_F/*.py` once docstrings and comments are ignored. The only difference is the
two-line guard (`if __name__ == 'operator': from _operator import *`). That confirms §9 ("the code of op_F plus the guard line"),
although the file mtimes of particles.py, temporal.py (00:30) and operator.py (01:11) are later than the "frozen 23:33" of §9.
`errors_F.txt`, cited in §5, was written at 23:25, before the FINAL run (01:11 to 01:19). Its MISS/FALSE identities, places and
scores agree with eval_FINAL.

## 2. Report claims against files

Verdicts: C = confirmed; D = differs (report X, file Y); N = no source found. "r1" = round-1 operator copy.

| # | § | claim | report | source | file | verdict |
|---|---|---|---|---|---|---|
| 1 | 0 | target regions missed / false / women missed / false women | 5 / 14 / 0 / 2 (w12, w13) | eval_FINAL.txt | 5 / 14 / 0 / 2 ['w12','w13'] | C |
| 2 | 0 | regions on priors | 30 | eval_FINAL.txt | 30 | C |
| 3 | 0 | round 1 as delivered | 4/15/0/3 | k24_rules.txt; organiser CHANGES_FROM_round_1.md | 4/15/0/3 (both) | C |
| 4 | 0 | round 1 regions on priors | 34 | sweep/K20_frontend.txt (s_base) | 34 | C |
| 5 | 0, 4.5 | FINAL identical to X1d | every region, every answer | cmp_FINAL_X1d.txt | 78/78 regions, 1306/1306 mc, max dscore 0 | C |
| 6 | 0, 4.3 | sealed-test bootstrap: missed regions | 7.9 (90 % 4–12) | k19_score_F.txt E | mean 7.9, 5 % 4, 95 % 12 | C |
| 7 | 0, 4.3 | false regions | 22.1 (13–32) | k19_score_F.txt E | 22.1, 13, 32 | C |
| 8 | 0, 4.3 | false women | 3.2 (1–6) | k19_score_F.txt E | 3.2, 1, 6 | C |
| 9 | 0, 4.3 | women missed: 90 % interval of 0/19, of 30 | 0.146; up to 4.4 | k19_score_F.txt E | (0.000, 0.146) → 0.0 to 4.4 | C |
| 10 | 0 | margins w18, w09, w03, w31 | 0.13, 0.23, 0.32, 0.42 | k19_score_F.txt B | 0.13, 0.23, 0.32, 0.42 | C |
| 11 | 0 | the three recalibrations moved this many regions | 5, 9, 17 | k24_rules.txt (K6, K21, K15) | K6 +3−2 = 5; K21 (+2−3)+(+1−3) = 9; K15 (+2−1)+(+7−7) = 17 | C |
| 12 | 0 | ... all "regions of score below 1.5" | all < 1.5 | k24_rules.txt | K6: all 5 < 1.5. K21: 5 of 9 ≥ 1.5 (w02 CC 3.17/6.83, w08 CC 2.12, w14 MLO 17.61/20.33). K15: 5 of 17 ≥ 1.5 (w13 CC 2.05, w17 MLO 1.94, w25 MLO 8.22/5.32, w34 CC 3.74) | D |
| 13 | 0, 2.10 | pairs registered / unregistered | 34 / 42 of 76 | k10_measure_x1.txt | eps 1: same woman 34 of 76 | C |
| 14 | 0 | targets dismissed by time | w08 CC (old), w09 CC (registered), w34 CC (old) | k9_frame_X1d.txt, k9_log_X1d.txt | same | C |
| 15 | 0, 4.4 | fine answers away from paint that are calcium | 8–23 % | k18_tab_x1.txt B | fine 0.08 / 0.23 | C |
| 16 | 2.5 | T^× removes, tissue | 0.38, n = 50 | k15_tab.txt | TISSUE n 50, removed 0.38 | C |
| 17 | 2.5 | T^× removes, calcium | 0.07, n = 14 | k15_tab.txt | CALCIUM n 14, removed 0.07 | C |
| 18 | 2.5 | adoption rule met (≥ 2× and ≥ 15 %) | met | k15_tab.txt | 0.38 ≥ 2·0.07, 0.38 ≥ 0.15 | C |
| 19 | 2.5 | labelled fibre crossings (K18) "most keep their score" | most | k15_tab.txt tiles | of 7 crossings: 3 unchanged (2, 3, 23); 4 lowered (33: 4.1→−0.9, 39: 6.4→4.9, 40: 5.5→2.7, 41: 4.8→0.9) | D |
| 20 | 2.6 | ln G(10), six fine cells | −8.0 to −9.2 | k24_loo_x1.txt | −7.98 … −9.23 | C |
| 21 | 2.6 | exponential understates the tail | 2- to 7-fold | k24_loo_x1.txt (derived) | e^(lnG+10) = 2.2 … 7.5 | C |
| 22 | 2.6 | exponential, own b, at ln 7 (without / with targets) vs bound | 1.58, 2.08 vs 0.86 | k21_calib_x1.txt | 1.58, 2.08, bound 0.86 | C |
| 23 | 2.6 | spread of ln b between images; sampling part | 0.04–0.13; 0.02–0.11 | k21_front_x1.txt C | sd 0.040–0.127; sampling 0.023–0.106 | C |
| 24 | 2.6 | b(T0) plateau: −20 % from 3 to 4, then within 8 % up to 6 (octave 0) | 20 %, 8 % | cites STATE.md K6; also k21_front_x1.txt B | STATE l.459 says so; k21_front_x1 (octave 0): b(3)/b(4) 1.17–1.26, but b(5)/b(4) = 0.906 (T15), b(6)/b(4) = 1.367 (T8, n 53) | C (STATE) / D (k21_front_x1) |
| 25 | 2.6 | pooled shape, women without targets, at ln 7 | 0.37 ± 0.10 (bound 0.86) | k21_calib_x1.txt | 0.37, SE 0.10, bound 0.86 | C |
| 26 | 2.6 | same at S ≥ 0; at S ≥ 4 | 3.66 (6); 0.08 (0.11) | k21_calib_x1.txt | 3.66 (6.00); 0.08 (0.11) | C |
| 27 | 2.6 | women with targets at ln 7 | 0.92 ± 0.23 | k21_calib_x1.txt | 0.92, SE 0.23 | C |
| 28 | 2.7 | bodies per image away from paint, 16 unpainted images | 0.9 | k1_objects_x1.txt | 0.9 | C |
| 29 | 2.7 | of E's 26 unanswered strokes ≥ 1.5 mm: answered / by one answer / with body | 14 / 14 / 18 | k1_objects_x1.txt | 26; 14; 14; 18 | C |
| 30 | 2.7 | strokes ≥ 1.5 mm: one / several / none | 132 / 11 / 15 of 158 | k1_objects_x1.txt | 132, 11, 15 of 158 | C |
| 31 | 2.7 | spread of ln area ratio over 70 pairs, body / extent | 0.60 / 0.40 | k9_size_b2.txt | 0.595 / 0.397, n 70 | C |
| 32 | 2.8 | pair correlation: < 1 mm, 10–15, 20–25, 40–50 mm | 3.5, 1.45, 1.25, 1.03 | k21_R_x1.txt A | 3.48, 1.45, 1.25, 1.03 | C |
| 33 | 2.8 | answered groups with m = k; of them in target regions | 8 of 46; 6 | k21_R_x1.txt B | 46 groups, m = k in 8. The list gives 6 in targets; the file's own summary line says "in target regions 35, m = k in 8" | C (list; file inconsistent with itself) |
| 34 | 2.8 | SUP 20 | 5/12 | sweep3/K20_round2.txt | 5/12/0/2 | C |
| 35 | 2.9 | nipple estimates: median difference; > 10 mm; prominence < 5 mm | 0.8 mm; 5; 2 (w19 MLO) | k7_nipple.txt (derived_checks.py) | 0.80; 5; w19 MLO recent and prior | C |
| 36 | 2.9 | w21 MLO prior off by | 192 mm | k7_nipple.txt | 191.8 | C |
| 37 | 2.9 | N_T | 9225 | derived; temporal.register | (30/2)²·41 = 9225 | C |
| 38 | 2.9 | NFA ≤ 1: own pairs / foreign rate | 34 of 76 / 9.1 % of 2812 | k10_measure_x1.txt | 34 / 0.0910 (256) | C |
| 39 | 2.9 | NFA ≤ 0.1 | 19 / 1.85 % | k10_measure_x1.txt | 19 / 0.0185 | C |
| 40 | 2.9 | NFA ≤ 0.01 | 11 / 0.25 % | k10_measure_x1.txt | 11 / 0.0025 | C |
| 41 | 2.9 | NFA ≤ 0.001 | 5 / 0.04 % | k10_measure_x1.txt | 5 / 0.0004 | C |
| 42 | 2.9 | NFA overstates the false rate by | 2.5 to 11 | derived | 11.0, 5.4, 4.0, 2.5 | C |
| 43 | 2.9 | foreign pairs at NFA ≤ 1 without the hard core | 40 % | no work/r2 file; STATE.md l.287 | "40 % of other-women pairs" | C (STATE only) |
| 44 | 2.9 | σ of matched component (bootstrap) | 0.84 (0.76–0.97) | k22_mix_x1.txt "all" | 0.84 (0.76–0.97) | C |
| 45 | 2.9, 3 | RES = 2 mm is the quantile; chance within 2 mm | 0.94 (0.88–0.97); 0.02 | k22_mix_x1.txt | 0.94 (0.88–0.97); 0.020 | C |
| 46 | 2.9, 3 | measured rotations to 15° (w14 CC); shifts 1.6–18 mm | 15°; 1.6–18 | k9_measure_b2.txt | w14 CC −15°; shifts of the 18 pairs registered beyond chance 1.6–18.3 mm | C |
| 47 | 2.10 | groups reaching the registered rule: in targets / dismissed | 16 / 1 | k9_log_X1d.txt | 16 / 1 | C |
| 48 | 2.10 | w09 CC: k, old, P_e, new, gone | 4, 4, 7·10⁻⁵, 0, 0 | k9_log_X1d.txt | 4, 4, 7.1e-05, 0, 0 | C |
| 49 | 2.10 | outside targets reaching / dismissed | 13 / 3 | k9_log_X1d.txt | 13 / 3 | C |
| 50 | 2.10 | `old` against other women / own prior | 0.26 % of 2331 / 7.9 % of 63 | k9_chance_x1.txt | 0.0026 (6 of 2331) / 0.079 (5 of 63) | C |
| 51 | 2.10 | `stable` other / own | 1.0 % / 3.2 % | k9_chance_x1.txt | 0.0099 / 0.032 | C |
| 52 | 2.10 | groups dismissed by time rules (7, listed) | w08 CC, w09 CC, w34 CC, w25 CC, w38 CC, w38 MLO, w30 CC | k9_log_X1d.txt, k9_frame_X1d.txt | same 7 | C |
| 53 | 2.10, 3 | without registered rule; without frame rules | 4/17/0/3; 4/15/0/3 (w30) | sweep3/K20_round2.txt | REGISTERED=False 4/17/0/3; FRAME never 4/15/0/3 incl. w30 | C |
| 54 | 2.11 | b3 forward outside targets, ≥ 1 mm², NFA ≤ 0.01 | 0 of 30 (of 32; 2 w18 pieces) | k10_new_b3.txt | NEW 0/32; NEW′ 2/32, the two starred w18 pieces | C |
| 55 | 2.11 | b3 reversed | 1 of 34 | k10_new_b3.txt | 1/15 + 0/19 = 1/34 | C |
| 56 | 2.11, 3 | Q_NEW | 1.5/65 = 0.023 | k22_qnew.txt; temporal.py | 0.0231; Q_NEW = 1.5/65 | C |
| 57 | 2.11 | final cache counts | 0 of 37, 1 of 40 | k10_new_x1.txt | NEW table: 0/37, 1/40. NEW′ table (the one-to-one clause, the convention of row 54): 2/37 (the two w18 pieces), so 0 of 35 after the same exclusion | C (NEW) / D (convention of #54) |
| 58 | 2.11 | w18 CC / MLO areas, score, n tested | 7.96 / 9.09 mm², 0.13, n = 8 | k9_log_X1d.txt; k22_qnew.txt | 7.96, 9.09, 0.13; n 8 → +0.13 | C |
| 59 | 2.11, 3 | Clopper–Pearson 90 % | 0.0008–0.072 | k22_qnew.txt | 0.0008 – 0.0720 | C |
| 60 | 2.11 | w18 score over that interval | 1.59 to −0.36 | k22_qnew.txt | n 8: −0.36 .. +1.59 | C |
| 61 | 2.11, 3 | Q_NEW doubled → w18 missed | 7/14/1/2 | sweep3 Q_NEW=3.0/65 | 7/14/1 ['w18']/2 | C |
| 62 | 2.11, 3 | false-new at 0.3–1 mm², forward / reversed | 2/10, 2/12 | k10_new_b3.txt | 2/10, 2/12 | C |
| 63 | 2.11 | under 0.3 mm² | 8/42, 16/53 | k10_new_b3.txt (NEW table) | 8/42, 16/53 | C |
| 64 | 2.12 | band share | f ≤ 0.45 | none | no file gives it. k13_measure_C3.txt band shares (count of tests, possibly another definition) reach 0.63 | N |
| 65 | 3 | W_SE 3; 7 (r1) | 12/56/2/12; 8/11/2/2 | sweep/K20_frontend.txt | same | C |
| 66 | 3 | G₁ 0.7; 1.4 (r1) | 6/14/1/3; 12/17/4/3 | sweep/K20_frontend.txt | same | C |
| 67 | 3 | H₁ 1.0; 2.0 (r1) | 5/19/0/2; 3/14/0/2 | sweep/K20_frontend.txt | same | C |
| 68 | 3 | H₀ "within ±1" (r1) | within ±1 (no change implied) | sweep/K20_frontend.txt | only 2.0 and 3.0 swept (±0.5): H0 2.0 → 3/14/0/2; 3.0 → 4/15/0/3 | D |
| 69 | 3 | lengths shorter; longer (r1) | 7/19/0/4; 5/23/0/8 | sweep/K20_frontend.txt | LS_small 7/19/0/4; LS_large 5/23/0/8 | C |
| 70 | 3 | T₀ 3.5; 5 (r1) | 4/15/0/4; 5/21/0/4 | sweep/K20_frontend.txt | same | C |
| 71 | 3 | skin margin 1.5; 3 (r1) | 4/18/0/4; 4/13/0/2 | sweep/K20_frontend.txt | same | C |
| 72 | 3 | round-1 mask window 21; 45 (r1) | 3/13/0/2; 3/18/0/4 | sweep/K20_frontend.txt | same (round-1 MASK_WIN 31) | C |
| 73 | 3, 4.2 | leave-one-woman-out | 5/15/0/2; extra w12 MLO 0.49 | k24_loo_eval.txt | 5/15/0/2; + w12 MLO (2554,3071) 0.49 | C |
| 74 | 3 | b₀ range; τ range | 0.52–1.06; 0.02–0.07 | k24_loo_x1.txt; particles.B_PRIOR | 0.519–1.063; 0.020–0.071 | C |
| 75 | 3 | b₀ interval; τ intervals reaching 0 | ±0.01 (oct 0), ±0.02 (oct 1); 3 cells | k24_loo_x1.txt | oct 0 ≤ ±0.011; oct 1 −0.024…+0.018; τ lower bound 0 in (0,T8), (1,T8), (1,T15) | C |
| 76 | 3 | ln G(10) intervals | ±0.4 … ±0.9 | k24_loo_x1.txt | half-widths 0.43, 0.45, 0.32, 0.92, 0.50, 0.58; (0,T30) ±0.32, (1,T8) −0.69/+1.14 | D |
| 77 | 3 | KMIN 4 | 8/12/1/2 | sweep3 | 8/12/1/2 | C |
| 78 | 3 | R 15; 30 | 10/6/2/2; 5/18/0/3 | sweep3 groups.RLOC | same | C |
| 79 | 3 | D_ZONE 4; 8 | 5/15/0/3; 5/13/0/2 | sweep3 | same | C |
| 80 | 3 | SUP 10; 20; CLEAR 7; 14 | 5/15; 5/12; =; 5/15 | sweep3 | 5/15/0/2; 5/12/0/2; 5/14/0/2 (one region moved); 5/15/0/2 | C |
| 81 | 3 | RES 1.5; 3 | 5/15; 5/16/0/3 | sweep3 | 5/15/0/2; 5/16/0/3 | C |
| 82 | 3 | T_MAX; A_MAX | = | sweep3 (10, 20; 10, 30) | all 5/14/0/2 | C |
| 83 | 3 | EPS_GROUP 0.1; 10 | =; 4/14 | sweep3 | 5/14/0/2; 4/14/0/2 | C |
| 84 | 3 | EPS_NEW 0.001; 0.1 | =; 5/18/0/3 | sweep3 | same | C |
| 85 | 3 | ALPHA_E 0.001; 0.05 | 5/15/0/3; = | sweep3 | same | C |
| 86 | 3 | S_TRACE −4; −2 | 6/15/0/3; = | sweep3 | same | C |
| 87 | 3 | A_NEW 0.5; 2; FAC | 5/15/0/3; =; = | sweep3 (FAC 2, 4) | same | C |
| 88 | 3 | Q_NEW half | = | sweep3 Q_NEW=0.75/65 | 5/14/0/2 | C |
| 89 | 3 | TOL_T 10; 20; RHO 0.5; SD_S, Z_INC | 4/14; 5/13; 4/14; = | sweep3 | 4/14/0/2; 5/13/0/2; 4/14/0/2; SD_S 2.9/4.9, Z_INC 1.28/2.33 all = | C |
| 90 | 3 | TOL_V 15; 25 | =; 5/13 | sweep3 | 5/14/0/2 (w34 region moved); 5/13/0/2 | C |
| 91 | 3 | E_SINGLE ¼; 1 | 6/12/0/2; 5/20/0/4 | sweep3 | same | C |
| 92 | 3 | E_NEW ¼; all ¼; all 1 | 7/14/1/2; 8/12/1/2; 5/20/0/4 | sweep3 | same | C |
| 93 | 3 | MU_MAX; RHO_MIN | = | sweep3 (0.5, 2; 1, 3) | all 5/14/0/2 | C |
| 94 | 3 | switches: no new body; frame always; view pairs many-to-one; exams many-to-one | 7/14/1/2; 5/13/0/2; 5/16/0/2; 7/11/0/1 | sweep3 | same (operator.ONE_TO_ONE; temporal.ONE_TO_ONE) | C |
| 95 | 3 | K3 without (δ kept) | 5/14/0/3 | eval_Fdelta.txt | 5/14/0/3 | C |
| 96 | 3 | rows scoring better than adopted | six: SUP 20, D_ZONE 8, TOL_V 25, TOL_T 10, RHO 0.5, EPS_GROUP 10 | sweep3 | also TOL_T 20 (5/13/0/2), a row of the same table. Switches FRAME always 5/13/0/2 and OLD_NIPPLE 4/14/0/2 also score better | D |
| 97 | 4.1 | misses (w01 MLO, w03 MLO, w08 CC, w09 CC, w11 MLO); false 10 + 4 | as listed | eval_FINAL.txt | same; w12 ×3 + w13 = 4 | C |
| 98 | 4.1 | prior regions on paint | 20 of 30 | k19_score_F.txt C | on paint 20, off 10 | C |
| 99 | 4.2 | round 1 (all/odd/even) | 4/15/0/3, 3/5/0/0, 1/10/0/3 | k24_rules.txt | same | C |
| 100 | 4.2 | K14 | 4/16/0/3, 3/6/0/0, 1/10/0/3 | k24_rules.txt | same | C |
| 101 | 4.2 | K7; K11 views | = | k24_rules.txt | no change | C |
| 102 | 4.2 | K1–K4 | 7/17/1/4, 4/4/0/0, 3/13/1/4 | k24_rules.txt | same | C |
| 103 | 4.2 | K8–K10 | 8/13/1/2, 7/3/1/0, 1/10/0/2 | k24_rules.txt | same | C |
| 104 | 4.2 | K11 exams | 5/14/0/3, 4/3/0/0, 1/11/0/3 | k24_rules.txt | same | C |
| 105 | 4.2 | frame rules only unregistered | 4/14/0/3, 4/3/0/0, 0/11/0/3 | k24_rules.txt | same | C |
| 106 | 4.2 | K6 | 4/15/0/2, 4/4/0/0, 0/11/0/2 | k24_rules.txt | same | C |
| 107 | 4.2 | K21 | 5/13/0/2, 4/4/0/0, 1/9/0/2 | k24_rules.txt | same | C |
| 108 | 4.2 | K15 (final) | 5/14/0/2, 4/7/0/1, 1/7/0/1 | k24_rules.txt | same | C |
| 109 | 4.2 | regions in/out: K6; K21; K15 | 3/2; 3/6; 9/8 | k24_rules.txt | 3/2; 3/6; 9/8 | C |
| 110 | 4.2 | false regions odd vs even: end; in between | 7 vs 7; 3 vs 11 | k24_rules.txt | 7/7 (K15); 3/11 (K11 exams, frame) | C |
| 111 | 4.2 | first registered rule dismissed | w15, w17, w03; a woman missed | k24_rules.txt K8–K10 | − w15 MLO, − w17 MLO, − w03 CC; women missed 1 | C |
| 112 | 4.2 | w08 CC registration NFA before / after K21 | 0.60 → 2.31 | no work/r2 file; STATE.md l.518 | 0.60 → 2.31 | C (STATE only) |
| 113 | 4.3 | true-region quartiles; number < 0.5 | 2.8 / 5.5 / 8.0; 6 | k19_score_F.txt A | 2.8 / 5.46 / 8.03; 28 of 34 ≥ 0.5 | C |
| 114 | 4.3 | false-region quartiles; maximum | 0.63 / 0.77 / 1.32; 3.09 (w34 CC) | k19_score_F.txt A | 0.63 / 0.77 / 1.32; 3.09 w34 CC | C |
| 115 | 4.3 | true / false at ≥ 1, 2, 3, 5 | 28/5, 27/2, 24/1, 20/0 | k19_score_F.txt A | same | C |
| 116 | 4.3 | margins w01 … w11; nine above 5 | 2.07, 2.79, 2.81, 3.09, 3.37, 4.36; 9 | k19_score_F.txt B | same; 9 (5.48 … 19.19) | C |
| 117 | 4.3 | women without targets: w13, w12, w36, w32, w38; 14 none | 2.05, 0.63, −0.29, −0.30, −0.60; 14 | k19_score_F.txt B | same | C |
| 118 | 4.3 | threshold −0.3; 0; 0.2; 0.5; 1.0; 2.0 | 5/20/0/4; 5/14/0/2; 7/12/1/2; 11/12/3/2; 11/5/4/1; 12/2/4/1 | k19_score_F.txt D | same | C |
| 119 | 4.3 | priors off paint per exam; recent without targets | 10 (0.26); 4 in 19 (0.21) | k19_score_F.txt C | 10 (0.26); 4 in 19 (0.21) | C |
| 120 | 4.4 | answers on / away from paint | 1306: 648 / 658 | eval_FINAL.txt | 648 / 658 | C |
| 121 | 4.4 | found fractions, all strokes, 8 classes (round 1) | 0.00(0.01) 0.06(0.20) 0.33(0.57) 0.44(0.58) 0.55(0.66) 0.69(0.71) 0.88(0.84) 1.00(0.83), n 30 | k1_objects_x1.txt | identical; n 30 | C |
| 122 | 4.4 | design strokes (943) | 0.01/0.06/0.35/0.48/0.55/0.74/0.90/1.00 | k1_objects_x1.txt | identical | C |
| 123 | 4.4, 5.3 | 15 unanswered ≥ 1.5 mm: in targets; no grain (−9); under threshold | 4; 6; 9 | k1_objects_x1.txt | inreg 1: 4; best S −9.0: 6; others 9 | C |
| 124 | 4.4 | own / promoted; per stratum | 972 / 334; 155(125)/156(109); 398(190)/69(4); 419(176)/109(43) | r2_members_X1d.txt | identical | C |
| 125 | 4.4 | strokes found with promotion; promoted off paint outside | 114→192 of 387; 349→382 of 943; 65 of 69 | r2_members_X1d.txt | identical; 69 − 4 = 65 | C |
| 126 | 4.4 | calcium share fine / body (counts) | 0.08/0.23 (299); 0.68/0.91 (449) | k18_tab_x1.txt B | identical | C |
| 127 | 4.4 | per image away from paint: bodies, fine (r1); unpainted | 2.5, 0.7 (5.6); 0.9, 0.5 (2.4) | k1_objects_x1.txt | identical | C |
| 128 | 4.5 | 16-row trim: regions; answers unchanged | 77 of 78; 1288 of 1306 | cmp_Ftrim_Fscratch.txt | match 77 (Fscratch 78); match 1288 (Fscratch 1306) | C |
| 129 | 4.5 | count under trim | 4/14/0/2 | cmp_Ftrim_Fscratch.txt | no count in the file and no eval of out_Ftrim (the file shows + w08 CC 4.23 and w34 CC moved to (2881,1642)) | N |
| 130 | 4.5 | time median / max; memory ("single process", "four at a time") | 44 s / 95 s; 1.18 GB | cites run_FINAL.log, cmp_Fscratch_X1d.txt | cmp_FINAL_X1d (4 processes in parallel): 43.8 / 95.0 s, 1.183 GB. The cited cmp_Fscratch_X1d: 66.9 / 145.7 s, 1.235 GB. Organiser (one process per woman): 47.5 / 85.3 s, 1319 MB | D |
| 131 | 5.1 | w01 MLO: strokes; NFA_reg; found on CC at | 3; 21; 2.07 | errors_F.txt; k19_score_F.txt | 3; 21; 2.07 | C |
| 132 | 5.1 | w01 MLO body area | 2.3 mm² | k5_round_x1.txt C | 2.28 | C |
| 133 | 5.1 | w01 MLO: target rank in band; better disc NFA | 2nd of 103; 0.54 | k13_detail.txt (U1); k13_transfer.txt B | 2 of 103; top NFA 0.535 (that band counted 130 discs) | C |
| 134 | 5.1 | w03 MLO: found on CC at; nipple distances; NFA_reg | 0.32; 105.6 vs 55.9; 0.01 | k19; k13_look_b3.txt; errors_F.txt | 0.32; 105.6, 55.9; 0.01 | C |
| 135 | 5.1 | w08 CC: found on MLO at; three within 1.4 mm; NFA_reg | 2.79; k 3 r 1.4; 1.5 | k19; errors_F.txt | same | C |
| 136 | 5.1 | w08 CC "single-image score" | 4.23 | k9_frame_X1d.txt; k21_R_x1.txt; errors_F.txt | single-image score 1.62 (k9_frame, k21_R list). 4.23 is the final score with the pair ("score without the time rules 4.23" in errors_F; sweep3 + w08 CC 4.23) | D |
| 137 | 5.1 | w08 answered under trim, EPS_GROUP 10, TOL_T 10, RHO 0.5, round-1 nipple, frame rules off | answered in each | cmp_Ftrim; sweep3 | + w08 CC (2806,1210) in each | C |
| 138 | 5.1 | `old` on own prior at k = 3 | 40 % | k9_chance_x1.txt | 0.400 (4 of 10) | C |
| 139 | 5.1 | w09 CC: found on MLO at; k; score; P_e | 0.23; 4; 1.93; 7·10⁻⁵ | k19; errors_F.txt; k9_log | 0.23; 4; 1.93 (k9_log single-image 1.87); 7.1e-05 | C |
| 140 | 5.1 | w09 CC member area before → after | 0.08 → 1.29 mm² | k10_grown_b3.txt | 1.29 found; 0.08 not found in any work/r2 file checked | N (0.08) |
| 141 | 5.1 | "shrunk" fires on (reversed) | 5 of 34 | k10_grown_b3.txt | area 1–99, NFA ≤ 0.01, reversed: 34, grown 5 | C |
| 142 | 5.1 | q90 of abs ln ratio over 70 bodies; edge height | 1.2–2.0; 0.89 | k9_size_b2.txt | over the 70: area 1.61, extent 1.53, mass 1.79 (1.21–2.01 only across size subsets); edge height 0.89 | D (range) / C (0.89) |
| 143 | 5.1 | w11 MLO: found on CC; disc; band NFA | 4.36; 3 objects in 1.4 mm at ≥ −3; 0.79 | k19; k13_measure_C3.txt | 4.36; k 3 r 1.4 s −3.0; log10 −0.10 = 0.79 | C |
| 144 | 5.1 | unrelated bands as significant; rank by fine detail | 1 in 7; 3rd of 55 | k13_measure_C3.txt null; k13_detail.txt | 0.149 at NFA_band ≤ 1 (0.097 at ≤ 0.5); 3 of 55 | C |
| 145 | 5.2 | w12 CC/MLO alone; lifted to | 0.19, −0.33; 0.63 | errors_F.txt | same | C |
| 146 | 5.2 | w12 CC (3320,2846): score; old of 3; P_e | 0.13; 2; 0.11 | errors_F.txt; k9_log | 0.13; old 2; 1.1e-01 | C |
| 147 | 5.2 | w23 CC/MLO lifted pair; alone | 1.35; −0.32 | errors_F.txt | 1.35; CC −0.32 (MLO −0.09, not stated) | C |
| 148 | 5.2 | w23 CC (2466,1165): score; new of k | 0.88; 9 of 11 | errors_F.txt | 0.88; new 9, k 11 | C |
| 149 | 5.2 | w13 CC: score; marks; r; border; rank | 2.05; 9; 5.6 mm; 4 mm; 2nd highest false | errors_F.txt; k19 | same | C |
| 150 | 5.2 | w02 MLO: score; marks; painted strokes (w02, w13) | 0.66; 7; 0 | errors_F.txt | same | C |
| 151 | 5.2 | pectoral corner density ratio | 0.56 | k14_zones_x1.txt | 0.56 (0.50–0.63) | C |
| 152 | 5.2 | w09 CC (1812,1464): score; marks; without counterpart | 0.90; 6; 5 | errors_F.txt | 0.90; k 6; new 5 | C |
| 153 | 5.2 | w17 MLO: score; strictly registered; with counterpart | 0.18; yes; none | errors_F.txt | 0.18; NFA 0.0069 ≤ 0.01; old 0 | C |
| 154 | 5.2 | weak mark absent from the other exam | q = 0.79–0.84 | none | not found in work/r2 or STATE.md | N |
| 155 | 5.2 | w14 MLO: score; painted; NFA_reg | 0.63; 4; 44 | errors_F.txt | same | C |
| 156 | 5.2 | w28 CC: score; objects; new; border | 0.65; 12; 8; 9 mm | errors_F.txt | same | C |
| 157 | 5.2 | w25 MLO: score; strokes; target length; SUP 20 | 1.25; 13; 31 mm; gone | errors_F.txt; k22_sup.txt; sweep3 | 1.25; 13; 31.4 mm; − w25 MLO at SUP 20 | C |
| 158 | 5.2 | w34 CC: score; lesion group; NFA_reg; distance; alone; area factor | 3.09; (1767,1648) 1.20; 1.2; ≈ 310 px; −0.01; 4 (da 1.38) | errors_F.txt; k9_frame; k12_measure_x1.txt | 3.09; (1766,1647) 1.20; 1.2; 313 px; −0.01; da 1.38 = ×3.97 | C |
| 159 | 5.2 | false regions by kind | 6 + 2 + 2 + 3 + 1 = 14 | eval_FINAL.txt | 14, same identities | C |
| 160 | 5.3 | non-isolated tiny strokes; AUC | 311 of 466; 0.48 (0.45–0.51) | k18_iso2.txt | 311 of 466; 0.479 (0.447–0.512) | C |
| 161 | 5.3 | strokes < 0.3 mm found | 14 of 518 | eval_FINAL.txt | 14/518 | C |
| 162 | 5.3 | isolated 1–3 px above control q95 | 7 % | k18_iso2.txt | 0.070 (1 px), 0.073 (2–3 px) | C |
| 163 | 5.3 | isolated ≥ 4 px: n; share; medians | 29; 28 %; 1.62 vs 1.18 | k18_iso2.txt | 29; 0.276; 1.62 vs 1.18 | C |
| 164 | 5.3 | isolated tiny strokes answered | 2 of 195 | k18_iso_x1.txt | 2 of 195. §1.2 says "155 isolated" (k18_iso2, inside the mask): two different sets | C |
| 165 | 5.3 | 0.3–1 mm strokes found at | 0.33 to 0.55 | k1_objects_x1.txt | 0.33 / 0.44 / 0.55 | C |
| 166 | 5.3 | fine tissue tiles by kind | 7 crossings, 6 segments, 2 blobs | k18_tab_x1.txt C | 7, 6, 2 | C |

Counts: 166 rows (many hold several numbers). **C = 152.** Two of these (43, 112) are sourced only in STATE.md, not under work/r2.
**D = 10** (rows 12, 19, 24, 57, 68, 76, 96, 130, 136, 142; rows 24, 57 and 142 are part confirmed, part different, and count as D).
**N = 4** (rows 64, 129, 140 for the 0.08 mm², 154). The checked rows cover: every sensitivity row of §3; every error count of the variant,
ablation and step rows; all calibration bounds; all registration rates; all time-rule counts; Q_NEW with its interval and the w18 score
range; the margins; the quartiles; the bootstrap; and the found fractions.

## 3. Sensitivity rows of §3: on which operator they were measured

**On the FINAL operator** (`sweep3/K20_round2.txt`: frozen copy `work/r2/op_F` with the cached grains `gr_x1`, so downstream constants only):
KMIN (the only part of "radii, thresholds, k ≥ 3"), R (groups.RLOC), D_ZONE, SUP, CLEAR, RES, T_MAX, A_MAX, EPS_GROUP, EPS_NEW, ALPHA_E,
S_TRACE, A_NEW, FAC, Q_NEW, TOL_T, RHO, SD_S, Z_INC, TOL_V, E_SINGLE, E_NEW, all three E together, MU_MAX, RHO_MIN; the switches REGISTERED,
NEW_BODY, FRAME_RULES never/always, operator.ONE_TO_ONE (views), temporal.ONE_TO_ONE (exams). Also swept there but not reported in the
table: E_PAIR (0.25, 1: no change), temporal.R_LOC (15, 30: no change), RHO 2.0 (=), OLD_NIPPLE (4/14/0/2, cited only in §5.1).
On final code, but as separate runs rather than sweeps: "K3 without" (`eval_Fdelta.txt`) and the leave-one-woman-out re-estimate of
b₀, τ, G (`k24_loo_eval.txt`). That second one is not a sensitivity to a moved value.

**Only on the round-1 operator** (`sweep/K20_frontend.txt`, base 4/15/0/3): W_SE, G₁, H₁, H₀ (±0.5 only, not ±1), lengths L, T₀, skin margin
(MARGIN_MM), and the *round-1* mask window (MASK_WIN 31 → 21, 45). The final mask's own constants (window 5 px, hole 1 mm², L_SAT 4000,
clipped set 5 mm) were not swept on either operator. Also swept on round 1 but not in the table: RB (16, 36: no change; RB = 24 is in the
final detect.py) and B_RATIO (a round-1 constant that the final code does not have).

**Not swept at all**: ring of T^× and arm angles (stated); G₀ (stated); landmark levels (stated); group radii and thresholds (only KMIN was
moved, but the row reads as if the whole row had been swept); families and MC threshold, half-height (class C, "—"); the final front end as a
whole (T₀, W_SE, G₁, H₀, H₁, L, margin were never moved on the final operator with K6/K21/K15 in place); the seed level TB = 4, N_OCT, and the
mask constants above (not in the table).

## 4. Constants with a value in §2 against `operators/final/*.py`

| § | name (code) | report | code | verdict |
|---|---|---|---|---|
| 2.1 | dead border row/column (detect.field) | < 0.5 % tissue, or saturated outnumber | `tc >= 0.005*n` and `tc > bc` | equal |
| 2.1 | breast threshold, window (breast_mask, FINE_MASK) | 5×5 mean > air + 40 | `uniform_filter(a, 5) > bgv+40` | equal |
| 2.1 | HOLE_MM2 | 1 mm² | 1.0 | equal |
| 2.1 | L_SAT | 4000 | 4000 | equal |
| 2.1 | BODY_MAX_MM (clipped-set box) | 5 mm | 5.0 | equal |
| 2.1 | MARGIN_MM (+ one SE) | 2 mm + B | 2.0, `dsk < MARGIN_MM + w*f*px` | equal |
| 2.1 | N_OCT; grid alignment | 4 octaves; multiples of 16 px | 4; q = 2**N_OCT = 16, ABS_GRID | equal |
| 2.2 | G₁, G₂ | 1, 2 px | gaussian_filter 1.0, 2.0 | equal |
| 2.2 | MAD factor; level classes | 1.4826; 24 | 1.4826; nb = 24 | equal |
| 2.3 | W_SE | 5 px | 5 | equal |
| 2.4 | H₁, H₀ (values in §3) | 1.5, 2.5 | 1.5, 2.5 | equal |
| 2.5 | LS | 8, 15, 30 px | (8.0, 15.0, 30.0) | equal |
| 2.5 | Feret directions | 4 | 4 (morpho.py) | equal |
| 2.5 | ring radii; directions (_RING, _ANG) | 4–6 px; 24 | (4, 5, 6); 0–345° step 15 | equal |
| 2.5 | arm-2 / l₃ separations (_SEP); cap | 60°, 30°; ≤ W(p) | ≥ 60, ≥ 30; `minimum(g, W)` | equal |
| 2.6 | T0 | 4 | 4.0 | equal |
| 2.6 | sampling constant; b̂ | 1.44; median/ln 2 | 1.44; median/log(2) (floor 0.25, not in report) | equal |
| 2.6 | G_STEP | 0.5 | 0.5 | equal |
| 2.6 | N ≥ 30 (b₀); 20 grains; 8 px from paint | estimation constants | not in the operator (table estimation, r2_tables.py; not checked) | n/a |
| 2.6, 2.7 | N_CELLS; MC_THRESHOLD | 7; ln 7 | 7; log(7) | equal |
| 2.7 | TB (seed) | W ≥ 4 | 4.0 | equal |
| 2.7 | ring area step | half the perimeter | `max(2, L/2)` (floor 2 px, not in report) | equal |
| 2.7 | CROFTON | π/4 | 0.785398… | equal |
| 2.7 | G0 | 3 | 3.0 | equal |
| 2.7 | body existence | S_G = (G* − G₀)/b_G − ln N ≥ 0 | `(G-G0)/b - log(N)`; gmin = G0 + b ln N | equal |
| 2.7 | half-height resolution | ½ | `dyn < W/2`; 0.5 in body.select | equal |
| 2.7 | DELTA_COARSE | "removed" (δ = 3.45) | still defined = 3.45, used only if COARSE != 'body'; COARSE = 'body' | inactive, not removed |
| 2.8 | D_ZONE | 6 mm | 6.0 | equal |
| 2.8 | RADII | 7 radii 1–8 mm | (1, 1.4, 2, 2.8, 4, 5.6, 8) | equal |
| 2.8 | THS | −3 … 12 step 1.5 (11) | 11 values −3 … 12 | equal |
| 2.8 | KMIN | 3 | 3 | equal |
| 2.8 | RLOC | 20 mm | 20.0 | equal |
| 2.8 | NFA multiplier | n(s)·7·11 | `ns*len(radii)*len(ths)` | equal (code also caps P_g's area ratio at 0.5; not in report) |
| 2.8 | SUP; CLEAR | 15; max(10, r) mm | 15.0; `max(CLEAR, r)`, 10.0 | equal |
| 2.8 | local null | binomial | null = 'bin' (default; the 'cox' option with C2 is unused) | equal |
| 2.9 | RES | 2 mm | 2.0 | equal |
| 2.9 | hard core | 2·RES = 4 mm | thin(d = 2*RES) | equal |
| 2.9 | LEVELS | ln 7, 0, −1.5 | (log 7, 0.0, −1.5) | equal |
| 2.9 | rotation step; A_MAX; T_MAX | 1°; 20°; 15 mm | range(−20, 21); 20; 15.0 | equal |
| 2.9 | N_T; levels factor | 9225; ×3 | (2 T_MAX/res)²(2 A_MAX+1); `nfa *= len(LEVELS)` | equal |
| 2.10 | EPS_GROUP | 1 | 1.0 | equal |
| 2.10 | S_TRACE | −3 | −3.0 | equal |
| 2.10 | ALPHA_E | 0.01 | 0.01 | equal |
| 2.10 | P_c cut; π estimate | > ½; (u_R+½)/(u_R+u_Q+1) | `pc > 0.5`; (uR+0.5)/(uR+uQ+1.0) | equal |
| 2.10 | λ neighbourhood (R_LOC) | 20 mm | 20.0 | equal |
| 2.10 | TOL_T; RHO | 15 mm; 1 mm | 15.0; 1.0 | equal |
| 2.10 | old NFA_match cut | ≤ 1 | `nfa <= 1.0` | equal |
| 2.10 | SD_S | 3.9 | 3.9 | equal |
| 2.10 | Z_INC | 1.64 (also §3) | 1.645 | rounding difference |
| 2.11 | EPS_NEW | 0.01 | 0.01 | equal |
| 2.11 | A_NEW | 1 mm² | 1.0 | equal |
| 2.11 | FAC | 3 | 3.0 | equal |
| 2.11 | like-body radius | 15 mm | T_MAX = 15.0 | equal |
| 2.11 | Q_NEW | 1.5/65 | 1.5/65 | equal |
| 2.11, 2.13 | E_NEW; score | ½; −log₁₀(n·Q_NEW/(E_NEW/2)) | 0.5; same expression | equal |
| 2.12 | TOL_V | 20 mm | 20.0 | equal |
| 2.12 | NFA_pair | f·τ·(1 − ln τ) | `ab - log10 f - log10(1 + ab ln 10)` (same) | equal |
| 2.13 | E_SINGLE; E_PAIR | ½; ½ | 0.5; 0.5 | equal |
| 2.13 | single-view penalty | log₁₀(2/E_SINGLE) | log10(len(names)/e1), = log10(2/0.5) with two images | equal |
| 2.13 | REGION_THRESHOLD | 0 | 0.0 | equal |
| 2.13 | MU_MAX; promoted score | 1; ln 7 − ln μ | 1.0; `MC_THRESHOLD - log(mu1)` | equal |
| 2.13 | RHO_MIN | 2 mm | 2.0 | equal |

Leftovers in the code: `particles.S_OBJ = ln 12` (round-1 host threshold, unused in the final path) and `DELTA_COARSE` (inactive).

## 5. Discrepancies only

- **D1 (§0, also §6 K15).** "The three recalibrations ... moved 5, 9 and 17 regions *of score below 1.5*". The counts are right. But 10 of the 26
  regions moved by K21 and K15 score ≥ 1.5: w02 CC 3.17/6.83, w08 CC 2.12 (a target lost), w14 MLO 17.61/20.33, w13 CC 2.05 (entered),
  w17 MLO 1.94, w25 MLO 8.22/5.32, w34 CC 3.74 (`k24_rules.txt`).
- **D2 (§5.1 w08 CC).** "single-image score 4.23". The single-image score in `k9_frame_X1d.txt` and `k21_R_x1.txt` is 1.62. 4.23 is the final
  score with the view pair (`errors_F.txt`: "score without the time rules"; sweep3).
- **D3 (§3, H₀).** "within ±1 (r1)". Only 2.0 and 3.0 (±0.5) were swept, and H₀ 2.0 changes the count, 4/15/0/3 → 3/14/0/2.
- **D4 (§3 text, §6).** "six rows score better" (SUP 20, D_ZONE 8, TOL_V 25, TOL_T 10, RHO 0.5, EPS_GROUP 10). TOL_T 20 (5/13/0/2) also
  scores better and is in the same table. So do FRAME_RULES always (5/13/0/2) and OLD_NIPPLE (4/14/0/2).
- **D5 (§4.5).** Time and memory: 44 s / 95 s / 1.18 GB are from `cmp_FINAL_X1d.txt` (4 processes in parallel), not "single process". The cited
  `cmp_Fscratch_X1d.txt` gives 66.9 s / 145.7 s / 1.235 GB. The organiser measured median 47.5 s, max 85.3 s, peak 1319 MB.
- **D6 (§4.5).** The count under the 16-row trim, 4/14/0/2, has no source (no eval of `out_Ftrim`).
- **D7 (§2.5).** "most [labelled fibre crossings] keep their score". 3 of 7 keep it. 4 are lowered, 2 of them below the answer level (`k15_tab.txt`).
- **D8 (§3).** ln G(10) intervals "±0.4…±0.9". The file gives ±0.32 (0,T30) up to −0.69/+1.14 (1,T8).
- **D9 (§5.1 w09).** "90th percentile of |ln ratio| 1.2–2.0 over 70 matched bodies". Over the 70 the values are 1.53–1.79. 1.21–2.01 is the range
  across size subsets (`k9_size_b2.txt`).
- **D10 (§2.11).** "on the final cache 0 of 37 and 1 of 40". This comes from the NEW table, while the b3 figures (0 of 30 of 32) come from NEW′ with
  the w18 pieces excluded. Under that convention the final cache gives 0 of 35 forward (NEW′ 2/37).
- **D11 (§2.6).** The T₀ plateau "within 8 % up to 6" matches STATE.md. But `k21_front_x1.txt` gives b(5)/b(4) = 0.906 (0,T15) and
  b(6)/b(4) = 1.367 (0,T8).
- **D12 (§2.12).** "f ≤ 0.45": no source. The K13 band shares reach 0.63 (`k13_measure_C3.txt`; the definition may differ).
- **D13 (§2.10, §3).** Z_INC is reported as 1.64; the code has 1.645. This is rounding.
- **No source found:** q = 0.79–0.84 (§5.2); w09 CC member's prior area 0.08 mm² (§5.1); D6; D12.
- **Item 3:** the whole front end (W_SE, G₁, H₀, H₁, L, T₀, margin, mask) was moved only on the round-1 operator. The final mask's constants
  were never swept. Group radii and thresholds were not swept (only KMIN).
- **Side notes (not report errors):** `k21_R_x1.txt` contradicts itself (list: 6 m = k answers in targets; summary line: 8). `errors_F.txt`
  predates the FINAL run (its content agrees). Operator file mtimes are later than the "frozen 23:33" of §9, but the code is unchanged apart
  from the guard line.
