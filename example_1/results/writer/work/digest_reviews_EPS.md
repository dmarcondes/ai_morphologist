# Digest of the round-2 reviews E, P, S, the lab's rebuttal and the referees' replies

Sources, all read in full (read-only), in `lab/reports/`: `REVIEW_E_2.md`, `REVIEW_E_2_reply1.md`, `REVIEW_P_2.md`, `REVIEW_P_2_reply1.md`, `REVIEW_S_2.md`, `REVIEW_S_2_reply1.md`, `RESPONSE_2.md`.
The rebuttal also answers referee M (`REVIEW_M_2.md`), which is not digested here; M is quoted only where E, P or S, or the rebuttal's answer to them, cites M.

Key facts for reading this file:
- The delivered operator (`lab/operators/final/`) and `FINAL_REPORT.md` were **not changed** after the reviews (RESPONSE_2 header: "No operator and no report text was changed for this response"; E reply: "`operators/final/` is unchanged").
- Every remedy is a round-3 commitment L1–L20 (RESPONSE_2 §5). **No round 3 was built, so every L is unbuilt.**
- Organiser's run of the delivered operator: 5 / 14 / 0 / 2 (a / b / c / d = target regions missed / false regions / women with targets missed / women without targets answered, on 38 women); false women w12 and w13.

Flags used:
- **[CODE≠REPORT]**: the objection says the code computes something different from what the report says.
- **[BUG]**: a bug in the operator or in a lab script.
- **[CONST-DISPUTED]**: a constant whose origin (estimate vs choice, or chosen on targets) is disputed.

Kinds (as requested): [false claim in report] / [number not reproduced] / [bug in code] / [constant without source or chosen on targets] / [proof gap] / [error case reading] / [proposal] / [domain fact].

---

## Referee E (evidence)

E's scripts are `reviews/E2_*.py` (and `.sh`), outputs in `/tmp/reviewE2/`. E ran the operator only to measure sensitivity, with one constant changed at a time.

### E0. What E found to hold (findings, not objections)
- (a) The organiser's run reproduces the report and the lab's run exactly: 5 / 14 / 0 / 2, false women w12, w13. It matches `eval_FINAL.txt` and E's scorer (`E2_err_list.py`) woman by woman, and is bit-identical to `work/r2/out_FINAL` on all 152 images (`E2_det.py`). Run cost: longest woman 85.3 s, peak 1319 MB (limits 30 min, 4 GB). Tables b₀, τ, G regenerate byte-identically from `k21_front.py`, `k21_shape.py`, `r2_tables.py`. Cache `work/r2/gr_x1` equals a fresh front-end run on four images (`E2_const_fe_grains.py`). Prop. 6′ calibration (0.37 ± 0.10 fine objects per image at S ≥ ln 7, bound 0.86) reproduces, and stays under the bound in every bootstrap resample over women (`E2_const_fe_robust.py`). No rule violation: imports only numpy, scipy, scikit-image, numba; `tools/library/` is empty; no network or learner; no estimating script uses region errors. Adopted round-2 rules were entered before their runs (stage B 19:18, 19:50, 20:15; stage C 21:00, 21:07, 21:31; K6 22:07; K21 22:25; K15 22:44). Of 152 numerical claims: 131 match, 8 differ, 6 not in the file cited, 7 no source (`/tmp/reviewE2/numbers/RESULT.md`). Calcification answers are better than round 1: within 1 mm of the array border 31 → 1; 38 of 48 random answers away from paint read as calcium. The report's reading of each error is accurate (19 errors and 6 margin cases read).
- (b) Positive finding.
- (c) RESPONSE_2 §0 cites "E found no rule broken"; it takes E's count of 21 of 152 numerical claims at fault.
- (d) —

### E1. "0 women missed" rests on rules and counts settled on the women concerned (finding 1)

**E1.1 Four women are found by less than 0.5, two of them by rules built after reading their errors.**
- (a) Best true regions: w18 0.13, w09 0.23, w03 0.32, w31 0.42; next is w01 at 2.07 (`k19_score_F.txt`, organiser outputs). w18 is held by K10, the single-new-body rule (score 0.13 in each view), built for w18 (entry 21:00 names her). Without K10 the count is 7 / 14 / 1 / 2 (`sweep3/K20_round2.txt`). w03 is held by the one-to-one clause K11, entered at 21:07 after run C1 dismissed w03 CC, w15 MLO and w17 MLO, all targets; C1 gave 8 / 13 / 1 (w03) / 2. w09 is held by the MLO region at 0.23, her CC target being dismissed by the registered rule. w31 is held by the view pair alone, her single-view scores being below the allowance. Ledger: `work/r2/k24_rules.txt`.
- (b) [constant without source or chosen on targets] (rules drawn from target errors).
- (c) Accepted (L17, L18). §0 of the report is to name, for each of the four women, what holds her and whether it was entered after reading her. Qualification (RESPONSE_2 §4 point 5): what a target *is* may be learned from the targets (K10 for w18 and the one-to-one count for w03 are such statements). What must not come from the targets is a constant or a level, and those women are to be counted apart.
- (d) Accepted, including the qualification (reply A). E adds that such a rule has no out-of-sample measure. E asks that in L17 w18 and w03 be counted apart **in the prediction of missed women** as well as in the ledger, each given as found in-sample together with the probability of being found if the rule holding her is not credited.

**E1.2 Q_NEW's counting, decided on w18's own images, decides w18.** **[CONST-DISPUTED]**
- (a) Q_NEW = (1 + ½)/(64 + 1) counts a forward false-new rate of 0 of 30 bodies outside target regions. The two bodies called new there are w18's painted ring pieces (CC (1974,1781), MLO (2352,1946)), which were excluded as "truly new" (`k10_new_b3.txt`; report §2.11). Recount by `E2_const_t_qnew.py` (/tmp/reviewE2/const_t/RESULT.md §4), w18 score at n = 8: excluded (as reported) 1.5/65 → +0.13; tested, not new (clause (iii) excludes both, being lucent-centred) 1.5/67 → +0.15; counted as false new 3.5/67 → **−0.22, w18 missed**; final cache instead of b3 1.5/76 → +0.20. E calls the second row the defensible one. But clause (iii) was itself drawn from these rings (entry 21:00: "seen on the K10 pair sheets of w18"), and `k10_new.py` printed the in-target column, with w18's target body marked new, before A_NEW and EPS_NEW were entered.
- (b) [constant without source or chosen on targets].
- (c) Accepted. RESPONSE_2 §2 corrects Q_NEW to 1.5/67 (w18 at 0.15) and says clause (iii) came from w18's rings. L6 replaces Q_NEW with a size-dependent false-new rate q, estimated on design material in both directions, with w18's ring pieces counted as the rule counts them. A_NEW as a bin edge is dropped. Weighted Bonferroni by size rank, weights 1/(i(i+1)). w18 is reported under the old and the new score. The lab states that 64 to 67 design bodies cannot give a margin.
- (d) Accepted (reply A: "what came from w18 as a level (Q_NEW's counting, clause (iii)) is to be replaced (L6)").

**E1.3 The margins are smaller than the operator's own turnover; the report's "below 1.5" is false.**
- (a) The report says the three front-end recalibrations "moved 5, 9 and 17 regions of score below 1.5". Those are all regions moved. Below 1.5 the counts are 5, 4 and 12. The others include true regions moving between 3.2 and 20, and the false w13 entering at 2.05 (`k24_rules.txt`; numbers check row 8). Score changes of true regions under 3 between runs of the same rules (K6, K21, K15, leave-one-out tables, 16-row trim) have s.d. 0.54, with heavy tails (`E2_const_t_pred.py`).
- (b) [false claim in report].
- (c) Accepted and withdrawn as one of three statements "false in substance" (RESPONSE_2 §0). Correction table: below 1.5 the counts are 5, 4, 12. M adds that ten of the 26 regions moved by K21 and K15 score ≥ 1.5, including a true region at 2.12 and w13 at 2.05.
- (d) Accepted (reply summary: the withdrawal of the "below 1.5" turnover is "the right one").

**E1.4 The prediction cannot produce a missed woman.**
- (a) The §4.3 bootstrap reproduces exactly (7.9 / 22.1 / 0 / 3.2), but its P(≥ 1 missed woman of 30) is exactly 0 because none was missed in-sample. Adding the measured run-to-run score changes to each margin gives P(≥ 1 missed of 30) = 0.22, which is optimistic since regions lost outright are left out. A Jeffreys estimate from 0 of 19 gives 0.375 (`/tmp/reviewE2/const_t/pred.txt`). The report says the interval of 0/19 "reaches 4.4 of 30" yet heads its prediction "0". E: one or more missed women should be expected on 30 women with targets.
- (b) [false claim in report] (prediction headed "0" from a model that cannot miss).
- (c) Accepted. RESPONSE_2 §0 item 4: "I accept that at least one should be expected" (E 0.22–0.375; M expects one to three). L17: the prediction is computed from perturbed margins and from the binomial on the in-sample count, both printed. Each region is printed with its range over leave-own-woman-out tables, trim variants, T₀ ± one step with its tables, and G₀ ± 0.5.
- (d) Accepted (plus the request of E1.1(d) on w18 and w03).

**E1.5 §0's protocol sentence overstates.**
- (a) §0 says rules and constants "were designed on material that holds no region target". §7.3 and the log show four adopted steps designed from target errors on these women: K10 (w18); the one-to-one clause (w03, w15, w17); "frame rules only where unregistered" (w08 CC, w09 CC); EXTENT = 1 (after the size surprise). E asks to strike or qualify the sentence.
- (b) [false claim in report].
- (c) Accepted. RESPONSE_2 §2: §0 must say this, as §7.3 does (L20). From now on, adoption is by a test on design material written first, and the count on the 38 women is reported but does not decide (L18).
- (d) Accepted.

### E2. K14 was not built as committed: the field border is not an edge, and it makes the false woman w13 (finding 2)

**E2.1 The code does not have the margin the report says it has.** **[CODE≠REPORT]** **[BUG]** (relative to the commitment)
- (a) `detect.grains` computes the distance to the breast edge as `distance_transform_edt(np.pad(mm, 1, mode='edge'))` (`operators/final/detect.py` l. 173). Edge padding extends the mask beyond the array, so where the breast runs off the array (chest-wall side of CC, pectoral side of MLO) there is no edge. There, the skin band (2 mm plus one element) does not apply. Only the one-element censor `band[:w]` does: 5·2^k px, 0.35 mm at octave 0. The 6 mm group zone (`operator.D_ZONE`, which reads the same distance) does not apply there either. The round-1 rebuttal committed (K14) to "the same margin at the field border as at the skin line". The report says it was built (§2.1: "No grain is sought within 2 mm of the mask's edge plus one structuring element"; §6 K14: "one margin").
- (b) [false claim in report] + [bug in code] (code ≠ stated rule).
- (c) Accepted and withdrawn as false in substance (RESPONSE_2 §0): "The margin at the field border is one structuring element. The committed margin was not built, and I reported it as built". The correction (§2.1, §6 K14) is to read "one element at the field border". L11: at a cut through the breast without muscle, only the censoring of one element applies, and the 6 mm group zone does not.
- (d) Accepted (reply table row 2).

**E2.2 The false woman w13 is this case.**
- (a) Her only region, CC (3089,56), score 2.05, is nine answers all at 2.95: promoted members, none standing by its own score. They lie 1.1–6.2 mm from the chest-wall column of the array and about 10 mm from the lower skin. On the image they are fibrous texture with nothing calcified (`/tmp/reviewE2/mine/w13_corner.png`, `E2_w13.py`; sheet `/tmp/reviewE2/calc/sheets/S5_unpainted_women_2.png`, tiles 20–28). The lab names the cause itself (`STATE.md` 23:17: "the chest-wall side is not skin: D_ZONE does not apply") but files it as unfinished work, not as a commitment unbuilt. This is the class of round-1 finding 3b.
- (b) [error case reading] + [false claim in report] (built as committed).
- (c) Accepted. L11: the pectoral muscle as an object found in the image (its edge in MLO, the bright posterior band in CC where present), taken out of the field. Removed answers are listed with paint status. w13 is counted apart, since she is design material and also a weighty error.
- (d) **Maintained in part (reply B).** Under L11, nothing removes w13's region unless the muscle construction finds the bright posterior band of her CC view. In E's crop that band is about 2 mm wide (x < 30 px at row 3089), so most of the nine members (1.1–6.2 mm) would lie outside it. E asks that the L11 entry state, before its run, whether the band at w13 CC (3089, 0–30) is muscle by its construction, and if not, that w13 stays a false woman with a named cause. E also notes that L11's test (removed answers lie on paint less often than all answers) is easily met near an edge where paint is sparse anyway (`PROBLEM.md`: bright objects near the skin line were often left unpainted). It should be paired with the rate of group answers within the removed band on design material against the rate elsewhere.

**E2.3 Other traces of the same gap.**
- (a) In CC images, 28 answers lie within 6 mm of the chest-wall column (29 in round 1; `/tmp/reviewE2/calc/counts.md` A5). The round-1 answers at the censoring line x = 3316 (w10 MLO, w27 MLO prior, w38 MLO prior) survived K14 itself (`k14_measure.txt`). They are absent from the final outputs, which E attributed to the later re-gridding and recalibration, not to a margin. K14 did remove the fold answers of w10 and w25, and answers within 1 mm of the array border fell 31 → 1.
- (b) [error case reading].
- (c) Not answered separately; covered by the acceptance of finding 2.
- (d) **E withdraws its own attribution (reply C).** Those answers (and the nipple answer of w36 MLO) are answered within 1 px in runs A3, A5, A6. They have no answer within 398–946 px from B1 on (B3, C3, K6, K21, X1d). They disappeared at the body stage B1, when coarse grains became body seeds only. The same step removed w19 CC's painted calcification and the four sharp bodies of E5.3. So "K14 was credited with work the body stage did". E asks that L10 report the border artefacts that come back if a remedy restores the bodies, and that §2.1 of the report not credit K14 with removing them.

**E2.4 K14's acceptance case, the painted border calcification of w19 CC, is lost in the final operator and unreported.**
- (a) The K14 entry required that the painted border calcification w19 CC_recent (995,3320) be "kept or explained". It was kept at stage A. In the final operator, the calcification at (992,3320), inside the target region, has no `mc` row (`/tmp/reviewE2/calc/sheets/S2_lost_0.3-1mm_1.png`, tile 03; round-1 score 22.1). The report does not mention it.
- (b) [false claim in report] (omission) / [error case reading].
- (c) Accepted. Check 1 (`work/scripts/resp2_checks.py` → `work/r3/resp2_checks.txt`): it is answered at 22.1–22.4 in every stage-A run and has no answer within 19 px from B1 on. It was lost when the body was installed, not by a margin or the re-gridding. To be added to §6 K14 (L20). L10 tests two causes for the bodies lost at B1 (per-image scale b_G vs pooled scale in calcium-rich images; a body cut by the array border, with a test on the visible arc as remedy). w19's is reported.
- (d) Accepted. E verified the check against the run files.

**E2.5 The report misattributes w10's exit.**
- (a) §0 says the round-1 false woman w10 is gone "for reasons stated in advance (a fold and the clipped border)". The ladder (`k24_rules.txt`): after K14 w10 is still false (MLO (757,2483) 0.25); K6 removes her (0.22); K21 brings her back (0.16); K15 removes her again. She left with the same front-end turnover that brought w13 in.
- (b) [false claim in report].
- (c) Accepted (check 6: "E's account is the record"). §0 to be corrected (L20).
- (d) Accepted.

**E2.6 The committed margin, measured, is not free; the grain margin and the group zone are two different things at a cut.**
- (a) Final operator with one line changed (pad with False) so the field border is an edge for both the skin band and the 6 mm zone (`E2_sens_fieldedge.py`, `/tmp/reviewE2/sens/RESULT.md`). The count goes 5 / 14 / 0 / 2 → **6 / 14 / 0 / 1**: the w13 region and false woman disappear; the w19 CC target is lost (its calcifications lie at the chest-wall edge, 2.5 mm from the array border; w19 is still found by MLO); a weak false region appears (w12 MLO, 0.42). Of 43 answered calcifications within 6 mm of the array border, 29 are removed, 8 of them on paint. The 6 mm zone was justified by skin calcium, and at a cut there is no skin. E asks: do not adopt this run on its count; derive and build the two exclusions separately (element censoring for grains; no skin-calcium zone for groups); report removed answers with paint status.
- (b) [proposal] + [domain fact].
- (c) Accepted. Not adopted on its count: RESPONSE_2 §6 lists "the field border padded as an edge (6 / 14 / 0 / 1)" among values it will not move to. L11 builds the two separately.
- (d) Accepted. L11 "takes the position I argued", with the gap of E2.2(d).

### E3. Constants re-estimated as the report says (finding 3; `/tmp/reviewE2/const_fe/RESULT.md`, `/tmp/reviewE2/const_t/RESULT.md`, scripts `E2_const_fe_*.py`, `E2_const_t_*.py`)

**E3.1 b₀, τ per cell (class E)**: reported 0.519…1.063 and 0.02…0.07. Re-estimated byte-identical; b₀ ±0.6 % (octave 0), ±1.7 % (octave 1); τ's interval reaches 0 in three cells. Verdict: reproduced. (b) finding (holds). (c)/(d) —.

**E3.2 G per cell (E)**: ln G(10) −8.0…−9.2. Byte-identical. The stopping rule (20 grains → 10 / 40) moves octave 0 by ±0.1 and octave 1 by up to 0.7. Reproduced, but the octave-1 tail is fragile. (b) finding. (c)/(d) —.

**E3.3 T₀ = 4 is not given by its stated source.** **[CONST-DISPUTED]**
- (a) The report says T₀ = 4 is the "start of the plateau of b(T₀)". On the final cache there is no plateau: b falls to about 5 and then rises. The same reading gives 3.75–5, and 4.5 fits octave 0 better. The report's "within 8 % to 6" comes from the superseded b3 cache (on x1, cell (0,T8) is 1.37 at 6). 4 is also the round-1 value.
- (b) [constant without source or chosen on targets] / [number not reproduced].
- (c) Accepted. T₀ is class J until L14. L14: the smallest threshold at which the exponential law of the excess is not rejected at 0.05 in any cell, on the final cache, with tables re-estimated, installed as estimated. §6: T₀ will not be moved to 4.5 for its count (M: 4 / 11 / 0 / 2).
- (d) Accepted.

**E3.4 Prop. 6′ calibration**: 0.37 ± 0.10 (bound 0.86) reproduces. Bootstrap 0.18–0.58; under the bound in 100 % of resamples at ln 7 and in 83 % at S ≥ 4. (b) finding. (c)/(d) —.

**E3.5 K15 adoption rule**: 0.38 (n 50) vs 0.07 (n 14) reproduces. Paint serves as the calcium label; the 14 come from 7 women (5 from w15); the rule is met in 90 % of bootstrap resamples. Verdict: reproduced, fragile. (b) finding. (c) RESPONSE_2 §4.2: K15 was adopted by a rule on design material ("exchanged seven false regions for seven"). (d) —.

**E3.6 RES = 2 mm: a prior value relabelled as an estimate.** **[CONST-DISPUTED]**
- (a) Reported as the 0.94 quantile of the matched component, σ 0.84. The file gives these for "all 401 answers outside targets", while §1.2 and STATE quote the "211 painted" row (σ 0.83, 0.95). 2.0 was hard-coded at 20:00 (k9_measure, K8 entry), before the fit at 00:12. The fitted σ follows the registration's own tolerance (σ 0.64 / 0.84 / 1.18 for 1.5 / 2 / 3 mm). Quantile level 0.90 → 1.8 mm, 0.99 → 2.55 mm.
- (b) [constant without source or chosen on targets] + [false claim in report].
- (c) Accepted: "RES is a prior value checked afterwards: class J until L4". L4: RES at the 0.95 quantile of the matched component, with the registration's tolerance iterated to a fixed point, installed as estimated.
- (d) Accepted ("the estimators named in L4, L5 and L14 are the ones I asked for").

**E3.7 Q_NEW (E)**: 1.5/65. The counts reproduce (≥ 1 mm² rows), but see E1.2. The report's "0 of 37" on the final cache is 2/37 (0/35 without the w18 pieces). Verdict: reproduced; decides w18. **[CONST-DISPUTED]** (b) [false claim in report] for "0 of 37". (c) Accepted (2 of 37; 0 of 35); L6. (d) Accepted.

**E3.8 A_NEW = 1 mm² is a pre-set bin edge, not an estimate.** **[CONST-DISPUTED]**
- (a) Reported false-new rates 2/10, 2/12. Re-run on b3: 2/9, 2/12; on x1: 1/12, 0/9. 1 mm² is a pre-set bin edge; w18's bodies pass any A_NEW up to 7.9. The source gives rates by bin, not the value, so it is in effect J.
- (b) [constant without source or chosen on targets] / [number not reproduced].
- (c) Accepted: A_NEW is a pre-set bin edge (J); L6 removes it in favour of q(size).
- (d) Accepted.

**E3.9 FAC = 3 is not reproduced and uses target-region bodies.** **[CONST-DISPUTED]** **[BUG]** (lab script)
- (a) Reported (J): ln 3 ≈ twice the spread 0.60. `k9_size.py` crashes on the current code. On regenerated pairs the spread is 0.39. 10 of its 70 pairs are bodies inside target regions; without them the spread is 0.385, not 0.60 (also finding 7).
- (b) [number not reproduced] + [bug in code] (script) + [constant without source or chosen on targets].
- (c) Accepted ("`k9_size.py` no longer runs"). L16: FAC is recomputed without bodies in target regions, `k9_size.py` is repaired, and FAC stays J where not estimated.
- (d) Accepted.

**E3.10 T_MAX 15 mm, A_MAX 20°: circular, the search is capped at the bound it justifies.** **[CONST-DISPUTED]**
- (a) Reported (E): "measured shifts 1.6–18 mm, rotations to 15°". `k9_measure` re-runs to 13 pairs (not 18), max 12.4 mm, 7°. Its search is capped at 15 mm / 20°, so the measurement is censored by the bound it justifies, and "18 mm" is a vector length. With a 20 or 30 mm search, the lab's own runs put 6 of 33 and 8 of 32 registered pairs beyond 15 mm.
- (b) [constant without source or chosen on targets] / [number not reproduced].
- (c) Accepted. Class J until L4. L4: the bound is doubled until the largest shift and rotation among pairs registered at NFA ≤ 0.01 stop changing, installed as estimated.
- (d) Accepted.

**E3.11 Registration false rates, frame-rule null rates (§2.9, §2.10)**: identical, reproduced. (b) finding. (c)/(d) —.

**E3.12 TOL_T 15 mm, RHO 1 mm: the round-1 commitment to fit them by a mixture was not met, and they decide a target.** **[CONST-DISPUTED]**
- (a) The round-1 values were not re-estimated by the lab. E's predecessor asked (reply, point E) for a matched + chance mixture estimator for both; the lab fitted it for RES only. TOL_T 10 or RHO 0.5 recovers the missed target w08 CC at 4.23 (finding 4).
- (b) [constant without source or chosen on targets] (commitment not met).
- (c) Accepted: "a commitment unmet, not reported as such". L5: a mixture of matched and chance components on the unregistered design pairs, "installed as estimated, whatever E's rows say of 10 and 20 mm". §6: TOL_T = 10 and ρ = 0.5 will not be adopted for bringing w08 CC back.
- (d) Accepted.

**E3.13 TOL_V 20 mm, CLEAR 10 mm (T)**: round-1 values, not re-run. CLEAR has no estimator ("size of a target"), so it cannot be re-estimated. (b) [constant without source or chosen on targets]. (c) No specific answer for TOL_V/CLEAR beyond L16 ("every constant"). (d) —.

**E3.14 Constants that cannot be re-estimated by definition (J)**: SUP 15 mm, R 20 mm, W_SE, G₁, H₀, H₁, G₀, the lengths, the ring of T^×, the landmark levels, EPS_*, ALPHA_E, E_*. (b) [constant without source or chosen on targets] (J by declaration). (c) R stays J and is named in §0 (answer to M). W_SE, H₁, H₀ go to L15; G₀, the ring of T^× and the landmark levels go to the L16 sweep. (d) — (see also E-R5 on the E_* allowances).

**E3.15 Constants in the code but not in §3.**
- (a) TB = 4 (bodies only for W ≥ 4), RB = 24 px (body window), GRID = 16 px, SMIN = −4, the dead-row test (0.5 % live, air + 40, saturation 4090), the ring thickness (half a pixel of area), and the 8 px paint exclusion used by every design-material estimator.
- (b) [constant without source or chosen on targets].
- (c) Accepted. L16 adds TB, RB, GRID, SMIN, the ring thickness and the 8 px paint exclusion to §3, and sweeps "the mask and dead-row constants".
- (d) Accepted.

**E3 overall reading**: RES, T_MAX, A_MAX were chosen first and checked afterwards; FAC and A_NEW are not what their sources give; TOL_T and RHO were left at round-1 values though they decide a target; T₀ is not set by the plateau described. E states that none was tuned on region counts, but all are presented as estimates and are choices. Requests: reclass RES, T_MAX, A_MAX, A_NEW, FAC, T₀ as J or estimate them as stated; fit TOL_T, RHO; add the missing constants. (c) Accepted (L4, L5, L14, L16). L16: RES, T_MAX, A_MAX, A_NEW, FAC and T₀ are J wherever L4, L6, L14 do not estimate them. (d) Accepted: "installed as estimated, whatever the rows say" is the right condition.

### E4. Sensitivity: the report's reading of its own sweep is wrong, and the front end was never swept on the final operator (finding 4)

**E4.1 The reading under the §3 sweep table is false.**
- (a) The table reproduces row by row. But the report says that of the constants that score better than the adopted value, "each is a difference of one or two regions of score below 1.5". Three of them recover the missed target w08 CC with a region of score 4.23: EPS_GROUP 10, TOL_T 10 mm, RHO 0.5 mm (`sweep3/K20_round2.txt` l. 45, 51, 53). RHO 0.5 also restores the CC group of w34's lesion at 3.63 in place of the false rim region. FRAME_RULES 'never' does both (4 / 15 / 0 / 3). TOL_T 20 and FRAME_RULES 'always' (both 5 / 13 / 0 / 2) also score better and are not among the six listed. So w08 CC is missed because of the frame rule `old`, whose constants TOL_T, RHO were disputed in round 1 and not re-fitted.
- (b) [false claim in report].
- (c) Accepted. RESPONSE_2 §2: nine rows score better, not six (add TOL_T 20 and frame rules `always` at 5 / 13 / 0 / 2, and the round-1 nipple at 4 / 14 / 0 / 2), and three of them recover w08 CC at 4.23. L1, L5. Frame rules `never` (4 / 15 / 0 / 3) is to be reported beside L1 (§4.6).
- (d) Accepted.

**E4.2 The front end was swept only on a copy of the round-1 operator; swept on the final operator it is steep and decides women.**
- (a) §3 gives the sensitivity of W_SE, G₁, H₁, H₀, the lengths, T₀, the mask and the margin on the round-1 operator, which has a different middle. E ran the final operator from the images, one constant at a time, tables left as delivered (`E2_sens_*.py`, `/tmp/reviewE2/sens/RESULT.md`). The base run reproduces the organiser bit for bit. Rows:
  - W_SE 4 px → 6 / 13 / 2 / 4 (w08, w11 missed; w12, w13 no longer false; w06, w10, w20, w36 now false).
  - W_SE 6 px → 8 / 12 / 2 / 1 (w08, w11 missed; w13 no longer false).
  - H₁ 1.0 → 8 / 9 / 2 / 2 (w03, w11 missed; w12 no longer false; w38 now false).
  - H₁ 2.0 → 3 / 11 / 0 / 3 (w12 no longer false; w10, w35 now false).
  - T₀ 3.5 (tables unchanged) → 4 / 14 / 0 / 4 (w13 no longer false; w32, w36, w38 now false).
  - T₀ 4.5 → 5 / 15 / 0 / 3 (w36 now false).
  - G₀ (never swept) 2.5 → 4 / 14 / 0 / 2 (w08 CC found); 3.5 → 3 / 15 / 0 / 2 (w01 MLO, w08 CC found).
  - Ring of T^× (never swept) 3, 4, 5 px → 5 / 14 / 0 / 3 (w30 now false); 5, 6, 7 px → 5 / 13 / 0 / 4 (w26, w36 now false).
  - Landmark levels ln 7, 0 → 5 / 14 / 0 / 2.
  - Skin margin 1.5 / 3 mm → 5 / 13 / 0 / 2; 5 / 15 / 0 / 2.
  - Field border as edge (pad False) → 6 / 14 / 0 / 1.
  - R 15 mm → 10 / 6 / 2 / 2 (w03, w31 missed, as the lab reports).
  - Q_NEW 3/65 → 7 / 14 / 1 / 2 (w18 missed, as the lab reports).

  No run crashed; the longest woman took 104–217 s CPU, at most 1.26 GB. Reading: one pixel of W_SE either way, or H₁ 1.0, misses two women; T₀ 3.5 or the T^× ring one pixel outward doubles the false women; G₀, never swept, decides two of the five missed targets (w01 MLO, w08 CC). "The count is flat in most constants and steep in four places" (§3) undercounts. E says these rows show fragility and are not values to adopt (G₀ = 3.5 must not be adopted for 3 / 15 / 0 / 2).
- (b) [false claim in report] (sensitivity attributed to the final operator) + [constant without source or chosen on targets] (W_SE, H₁, G₀, ring).
- (c) Accepted, with **one point of method contested** (RESPONSE_2 §4 point 1). The tables b₀, τ, G are estimated from the front end's grains, so changing W_SE, H₁ or T₀ while keeping the tables scores new grains against the old null. At T₀ = 4.5, E finds 5 / 15 / 0 / 3 with delivered tables, and M finds 4 / 11 / 0 / 2 with re-estimated tables (`reviews/M2/t0_final.md`). So E's rows are "an upper bound of the fragility". The lab does not contest the conclusion: w03, w08 and w11 hang on W_SE and H₁ until shown otherwise. L15: first find which members of w03, w08, w11 lose their score and why. Then derive admissible intervals from the detector (W_SE from the point spread on the sharpest edges and the octave tiling; H₁, H₀ from the noise dynamics through the front end). Keep the value if inside the interval, else install the derived value with its tables; otherwise J, named in §0 as the constants those three women depend on. L16: every row with tables re-estimated, including G₀, the ring of T^×, the seed level, mask and dead-row constants, landmark levels and group radii. L10: G₀ swept on the final operator and estimated (L14 estimator) or classed J. §6: G₀ 3.5, H₀ 2.0 and T₀ 4.5 will not be adopted for their counts.
- (d) **Reply D: the point of method is "half right".** E accepts that the rows measure the delivered operator under a perturbation, not a re-fitted model, and that L16 is the right experiment. E **does not accept "upper bound"**: at T₀ = 4.5 with delivered tables E's run changes 5 regions and moves 2 (false +3, −2), while with re-estimated tables M's run changes 9 (`reviews/M2/t0_final.md` §0). M's run also shows w08 CC flips because its CC pair's registration NFA goes 1.47 → 0.84 → 11.4 at T₀ = 4, 4.5, 5 against ε = 1. Re-estimation changed the direction but not the turnover. E asks that L16 report per row the number of regions changed and the women whose diagnosis changes, not only the four counts.

**E4.3 w08 CC is "a strong target group (4.23) removed by a coarse rule whose own constants were never re-estimated", not "a knife edge".**
- (a) As stated.
- (b) [error case reading].
- (c) Contested on the number: w08 CC is 1.62 alone (single-image score, dismissed by `old`, `k9_frame_X1d.txt` line 1) and 4.23 with its pair (check 5). Removed by a coarse rule: L1, L5.
- (d) **E accepts the correction (4.23 is with its pair, 1.62 alone).** What stands is how many unrelated constants decide it: in the lab's sweep TOL_T 10, RHO 0.5, EPS_GROUP 10 and frame rules `never`; in E's sweep G₀ 2.5 and 3.5; in M's run T₀ 4.5 with re-estimated tables; in the lab's check the 16-row trim. All act through one threshold, ε = 1 on the registration NFA, and one coarse rule, `old`. E agrees with the L1, L3, L5 order.

### E5. Calcifications against images and paint (finding 5; sheets in `/tmp/reviewE2/calc/sheets/`, `E2_calc_counts.py`, `E2_calc_sheets.py`)

**E5.1 Recall is better than the report says; §4.4 compares unlike quantities.**
- (a) Recall of painted strokes on delivered outputs (answer within 4 px; `counts.md` A1), round 1 → round 2, all 1330 strokes, by diameter: < 0.2 mm .01 → .01; 0.2–0.3 .20 → .18; 0.3–0.5 .57 → .57; 0.5–0.7 .58 → .60; 0.7–1 .67 → .66; 1–1.5 .71 → .75; 1.5–2.5 .84 → .92; ≥ 2.5 .83 → 1.00. 24 strokes lost, 45 gained; none of 1.5 mm or more lost. Answers within 6 px of paint: 685 of 1522 → 664 of 1306. The report (§4.4) says the operator "finds fewer small strokes than round 1" (0.3–0.5 mm: 0.33 against 0.57) and calls it "the price of the corrected tail". That compares round-2 objects without promoted members against round-1 answers with them. Like with like, nothing below 0.7 mm was lost overall; inside target regions recall rose (0.3–0.5 mm: 0.63 → 0.70), outside it fell slightly (0.46 → 0.41). Of the 20 lost strokes of 0.3–1 mm (sheet S2), about 15 read as visible small calcifications.
- (b) [false claim in report].
- (c) Accepted ("more favourable than my report and I had them wrong"); L19 recomputes recall like with like, inside and outside targets.
- (d) Accepted.

**E5.2 Answers away from paint are mostly calcium; the lab's reading predates the final operator; one soft mass contradicts §2.7.**
- (a) 48 random answers > 6 px from paint, 12 per score band, half recent, half prior (sheet S3). By band (answers in band): [ln 7, 4) (357) 6 calcium / 5 unclear / 1 tissue (soft blob); [4, 8) (199) 9 / 1 / 2 (fibre crossings); [8, 15) (65) 11 / 1 / 0; ≥ 15 (21) 12 / 0 / 0. Weighted, about 410–580 of the 642 answers away from paint are calcium, and roughly 60–230 are not, almost all below S = 8. The lab's estimate (44–64 % calcium, §4.4) was read on the superseded run C3. In the four unpainted women (32 answers, sheet S5), 13 read as calcium and 19 not: 9 are the promoted members of w13's false group, the rest fibre crossings, segments and soft blobs. One is a large soft bright mass in w13 MLO_recent (2311,1292), answered as a calcification at 3.21, with a border as wide as itself. This is confusion C4, which §2.7 says the body test meets.
- (b) [false claim in report] (§4.4 reading on a superseded run; §2.7 claim on C4) + [error case reading].
- (c) Accepted (L19: reading redone on the final operator). L10: "The claim that the body test meets confusion C4 is withdrawn until the soft mass answered at 3.21 in w13 MLO (2311,1292) is measured".
- (d) Accepted.

**E5.3 Evident coarse calcifications are unanswered, four sharp bodies have no row; the §5.3 explanation is wrong.**
- (a) Ten strokes of 1.5 mm or more have no answer (sheet S1). About eight read as evident calcium: three linear rod-like stretches in w15 (CC_recent, CC_prior); the two dense lobulated bodies of w26 MLO_prior; a dense oval body in w03 MLO_prior; dense oval bodies in w35 CC_prior and w35 MLO_prior. Five have no `mc` row at all: w03 MLO_prior (1968,958), w26 MLO_prior (1871,1766), w35 CC_prior (2584,3199), w35 MLO_prior (3483,3043), and the soft w26 CC. Four of the five are sharp-bordered dense bodies of 1.7–2.1 mm, exactly the object M3′ defines. §5.3 explains strokes without a grain as "broad soft strokes or paint off the object", which is wrong for these four. E originally said they "produce no grain at any octave".
- (b) [false claim in report] + [error case reading].
- (c) Accepted, diagnosis corrected (check 2; §4 point 3). Each has a stage-A grain within 2–7 px, score −2.8 to −6.3. From B1 on the nearest row is 38–142 px away, so the body test refuses them. Cause unknown. L10: test (i) the image's own scale b_G against the pooled scale in calcium-rich images, and (ii) a body cut by the array border. The remedy follows the cause (pooled shrunk scale as K6 did for b; a test on the visible arc). Four of the five are on priors (design material). The ten unanswered strokes ≥ 1.5 mm are to be read one by one.
- (d) **E withdraws "no grain at any octave"**; the finding stands as corrected, and L10's two candidate causes are the right tests (see E2.3(d) / reply C). *Cross-reference, not judged*: S's reply §3 lists w35 MLO prior (3482,3043) and w35 CC prior (2584,3199) among "lucent-centred cases" for L8.

**E5.4 One calcification is still several objects (K2 fails for rims).**
- (a) The w34 CC false region (2069,1566) is a single eggshell rim of about 2.5 mm counted as four objects (`k = 4`, `/tmp/reviewE2/err/25_*`). The w38 eggshells stay several bodies (report §2.7). The lobulated target body of w01 MLO carries two answers inside one paint stroke (`/tmp/reviewE2/err/01_*`). E asks that rims be reported as an open failure of K2, not only of K5.
- (b) [error case reading] + [false claim in report] (K2 "one object per calcification").
- (c) Accepted (L8: pedestal and lucent centre; joined fragments around a lucent centre are one object before groups; false-join rate ≤ 0.05 on prior painted strokes). RESPONSE_2 §0 item 2: M5′ is false in three forms.
- (d) Accepted.

### E6. The errors one by one: four additions (finding 6; `/tmp/reviewE2/err/`, `E2_err_*.py`)
- (a) The list matches `errors_F.txt` to 0.6 px and the report's readings are accurate. Additions:
  - **w28 CC (2184,128)**, false, 0.65: the row of specks is visible fainter at the same place in the prior. The pair registers at NFA 0.005, yet 8 of 12 members are called new, so the registered rule fails on an old linear group. It belongs in §5.2.
  - **w09 CC**, missed: the growth is visible (largest body plainly larger and denser than its prior trace), so nothing says "out of reach".
  - **w34 CC (2069,1566)**: one rim, four objects.
  - **w11 MLO**, missed: a faint tight cluster of fine specks visible a few px from the paint, agreeing with the K13 rank (3rd of 55).
- (b) [error case reading].
- (c) Accepted (w28 CC added to §5.2 in the corrections table).
- (d) Accepted.

### E7. Protocol (finding 7)

**E7.1 Late entries cannot be dated.**
- (a) The K12 entry is stamped 00:33, but `k12_measure_x1.txt` was written at 00:20:51 and `eval_K12.txt` at 00:29:48. The K5 "round body" entry (01:05) follows `k5_round_x1.txt` (00:54). The K13 entries (01:05, 01:16) follow `k13_detail.txt` (00:59) and `k13_transfer.txt` (01:07). The lab notes three stamps "ran ahead of the clock by about a quarter of an hour". For these entries only file order shows order. None of these steps is installed.
- (b) [false claim in report] (protocol dating) / protocol.
- (c) Accepted. L18: each entry is a file written before its run, carrying the output of `date` and the hash of the operator code.
- (d) Accepted.

**E7.2 `k9_size` (FAC and the "size is not stable" surprise) includes 10 bodies inside target regions** among its 70 pairs. Without them the spread is 0.385, not 0.60. **[CONST-DISPUTED]** (b) [constant without source or chosen on targets]. (c) Accepted (L16 recompute; L18: no estimator reads target material). (d) Accepted. *Note: P's reply §6 adds that P's own spreads come from the lab's same 70 matched bodies and so are not design material either.*

**E7.3 `k10_new.py` printed the in-target column** (w18's target body called new) before A_NEW and EPS_NEW were entered. (b) [constant without source or chosen on targets]. (c) Accepted (L18: target columns printed apart, after constants are entered; L6). (d) Accepted.

**E7.4 The "even half" was not held out; the per-rule ledger is not in the report.**
- (a) The report admits the even half was not held out. `k24_rules.txt` lists, per rule, the women named in its entry and the changes on all others, but §4.2 gives only the odd/even table, which by the lab's own admission measures nothing. E asks to put the ledger in §4.2 and state that K10 and the one-to-one clause have no out-of-sample measure.
- (b) [false claim in report] (omission) / protocol.
- (c) Accepted (L18: ledger into §4.2; steps with no measure outside their motivating women named as such).
- (d) Accepted.

### E8. Report numbers: corrections (finding 8; `/tmp/reviewE2/numbers/RESULT.md`, `E2_numbers_recount.py`)
Each is (b) [false claim in report] or [number not reproduced]. (c) all accepted in RESPONSE_2 §2 (to be applied in L20). (d) accepted; E notes the rebuttal's table adds errors E had missed.
1. §0, §4.2, §6 K15: "5, 9 and 17 regions of score below 1.5" → below 1.5: 5 / 4 / 12 (= E1.3).
2. §3: "each better-scoring row is one or two regions of score below 1.5" → false for EPS_GROUP 10, TOL_T 10, RHO 0.5 (w08 CC at 4.23); TOL_T 20 and FRAME 'always' missing (= E4.1).
3. §4.5: "median 44 s, max 95 s, 1.18 GB" cited to `cmp_Fscratch_X1d.txt`, which says 66.9 s / 145.7 s / 1.235 GB. The figures are in `cmp_FINAL_X1d.txt`. Organiser: median 47.5 s, longest 85.3 s, peak 1319 MB. Memory is understated, as in round 1. (c) Times are in `cmp_FINAL_X1d.txt`, run four at a time; the organiser's figures stand.
4. RES: §1.2 and §6 quote the painted-answer fit (σ 0.83, 95 % within 2 mm); §2.9 and §3 quote the all-answer fit (σ 0.84, 0.94 quantile); neither says which sets RES (= E3.6).
5. §2.11: "on the final cache 0 of 37" is the table without the one-to-one clause; under the rule as built it is 2/37 (0/35 without the w18 pieces).
6. §2.9, §3: "rotations to 15° (w14 CC)" and "shifts 1.6–18 mm" are not in `k9_measure_b2.txt` (they come from an early STATE entry). On the final cache w14 CC is −13° and w24 CC registers at 18°.
7. §4.2: "w08 CC's registration NFA went from 0.60 to 2.31" is from superseded caches; final 1.47 (§5.1 says 1.5).
8. §1.2: "20 target groups reach a time rule" has no source; the log shows 16 reaching the registered rule.
9. No source: "f ≤ 0.45" (§2.12); "at most about ten specks" (the file implies about 7); the trim count 4 / 14 / 0 / 2 (only in STATE). (c) f is up to 0.48 on own pairs and 0.61 on exchanged pairs. Every candidate pair passes (32 of 32; 321 of 321 exchanged), "so the step is an allowance, not a test". Specks: about seven. Trim count: only in `STATE.md`.
10. §2.5: "of the fibre crossings I had labelled, most keep their score" → 3 of 7.

Errors the rebuttal adds itself (RESPONSE_2 §2, acknowledged in E reply): H₀ flat "within ±1" → only ±0.5 was run, and H₀ = 2.0 gives 3 / 14 / 0 / 2. w09 CC prior trace "score 4.6" → 3.0, and the prior area 0.08 mm² has no source (M recomputes 0.083). §5.1 w08 CC "single-image score 4.23" → 1.62. §2.7 "0.9 bodies per image off paint on 16 images" → M counts 1.69 ± 0.47 accepted bodies on the same images and 2.70 ± 0.44 on 30 images without paint, against a bound of 1. The lab cannot say what its 0.9 counted (one script will print both, L10), and the body test's level is "nominal". `k21_R_x1.txt`: the summary line's second "8" is a script printing error; the report's "8 of the 46, 6 in targets" is the list.

### E9. Status of round-1 E findings (E's table)
(b) mixed; (c) covered by the items above unless noted; (d) as noted.
- 1 Margins, prediction: **partly addressed** (E1).
- 2 T₀, R, B: R measured as not derivable (accepted as a result); B reclassed J; T₀ plateau unsupported; front end swept only on the round-1 operator; H₀ not moved (correct). **Partly** (E3.3, E4.2).
- 3a Coarse calcium: body built; δ removed; strokes ≥ 1.5 mm answered 0.92–1.00 on outputs (from 0.83–0.84); 14 of 26 answered by one answer each; ten remain unanswered (about eight evident, four sharp bodies without a row). Vascular calcium is answered in `mc` and not withheld from groups (w12, w23 remain false). **Largely addressed**.
- 3b Border/fold/nipple artefacts, w10: **partly; one new error of the same class** (w13) (E2). *E's reply C corrects the cause of the disappearance (body stage B1).*
- 3c Stratified reading away from paint: **addressed** (on a superseded run, E5.2).
- 4 Constants: **partly** (E3).
- 5 Tiny strokes: addressed. The predecessor's 11–15 % above control reproduces as 12 % (`k18_iso2.txt`).
- 6 In-sample selection: **partly** (E7.4).
- 7 Citations: addressed, with new ones (E8).
- 8 Errors one by one: addressed.
- **A (reply) Operating point by a rule from design material: not done, admitted (§0 item 3, §4.3). Not addressed.** See E-R5.
- B (reply) Large strokes as one answer: done (132 of 158 one answer). K3 with/without only as counts on the 38 women (5 / 14 / 0 / 3) and aggregate answers away from paint. **Partly**.
- C (reply) K14 lists removed answers on paint: listed for stage A (`k14_measure.txt`), but w19 CC lost unreported. **Partly**.
- D (reply) Promotions apart: done (`r2_members_X1d.txt`, §4.4).
- E (reply) TOL_T, ρ by mixture: **not addressed** (E3.12).
- F (reply) Design material free of target paint: largely; FAC's pairs include target bodies (E7.2).
- G (reply) "No referee found a number contradicted…": gone.

### E10. Round-1 commitments K1–K24: built and measured? (E's table)
- K1 body: built and measured; four sharp 2 mm bodies get no grain (E5.3, corrected to "no row").
- K2: built; rims still several objects (E5.4).
- K3: built; with/without only on counts and aggregate.
- K4: built.
- K5: built (three forms), not adopted.
- K6: built; 77 of 78 regions under the trim; w08 CC flips.
- K7: built.
- K8: built; 34 of 76 pairs; bounds set circularly (E3.10).
- K9: built; first form failed acceptance on targets, then revised.
- K10: "new" built, "grown" measured; Q_NEW counting decides w18 (E1.2).
- K11: built.
- K12: built late, after freeze; not installed by its pre-stated rule; entry stamp later than its files (E7.1).
- K13: built in two forms, not installed.
- **K14: partly built.** Mask, folds, clipped sets: yes. Same margin at the field border: **no**. Zones measured, not built. The unbuilt part makes w13; built as committed it gives 6 / 14 / 0 / 1 (E2). E: "Every commitment was at least measured except one: the field-border margin of K14. It was neither built nor measured by the lab, and the report states it was built."
- K15: adopted by pre-stated rule (reproduced; fragile).
- K16, K17: not adopted.
- K18: lab reading on a superseded run.
- K19: partly (operating point not set by rule; prediction cannot miss).
- K20: partly (front end only on the round-1 operator).
- K21: R measured not derivable; B reclassed; T₀ claimed but not supported.
- K22: partly.
- K23: report corrections made, with new errors.
- K24: weak form; even half not held out.
- (c) Covered by L1–L20. (d) E reply: L1–L20 cover all requests (L6, L17, L18 for finding 1; L11 for 2; L4, L5, L14, L16 for 3; L15, L16 for 4; L8, L10, L19 for 5; L18 for 7; L20 for 8).

### E-R. Points raised or kept in E's reply (`REVIEW_E_2_reply1.md`) beyond the above
- **E-R1 (reply A)**: count w18 and w03 apart in L17's prediction of missed women, with the probability of being found if the rule holding each is not credited. (b) [proposal]. (c) Not addressed (reply is later than RESPONSE_2). **Open.**
- **E-R2 (reply B)**: L11's entry must state in advance whether the band at w13 CC (3089, 0–30) is muscle by construction, and if not, that w13 stays false with a named cause. L11's paint-share test must be paired with the rate of group answers in the removed band against elsewhere on design material. (b) [proposal]. **Open.**
- **E-R3 (reply C)**: the body stage B1, not K14, removed the round-1 border artefacts (x = 3316 answers of w10 MLO, w27 MLO prior, w38 MLO prior; w36 MLO nipple answer) together with w19's calcification and four evident bodies. L10 should test both kinds and report the artefacts that return. §2.1 should not credit K14. (b) [false claim in report] (credit to K14) + [proposal]. **Open.**
- **E-R4 (reply D)**: L16 must report per row the regions changed and the women whose diagnosis changes. E's fixed-table rows are not an upper bound. (b) [proposal]. **Open.**
- **E-R5 (reply E), round-1 point A, the operating point. Unanswered in RESPONSE_2.** **[CONST-DISPUTED]** The allowances (E_SINGLE, E_PAIR, now E_NEW) are not set by a rule stated in advance from design material. The report admits it (§0 item 3, §4.3), and the rebuttal does not mention it. L18 sets adoption, not threshold position. L13 restates the pair step as an allowance without fixing its size. The allowances decide w18 (E_NEW ¼: 7 / 14 / 1 / 2) and trade the two women errors along one curve (`sweep3/K20_round2.txt`). E asks for a stated rule from design material (e.g. the allowance at which the regions answered on the 76 priors and on recent exams of women without targets stay within a stated rate), or for the three allowances to be classed J and named in §0 as constants on which w18 depends. (b) [constant without source or chosen on targets]. (c) **No answer, no L.** (d) "Still stands". **Open.**
- **E-R6 (reply F)**: E's own corrections. The x = 3316 attribution (C) is withdrawn; "no grain at any octave" is withdrawn; w08 CC 4.23 is with its pair (1.62 alone); check 1 locates w19's loss at B1.

---

## Referee P (proposals)

P's scripts are `reviews/P2_*.py` and `reviews/P2_figs.sh`, with outputs in `/tmp/p2/`. P did not check proofs, numbers or rules. P states that everything in P §1.2, §1.4 and the rule counts of §4.5 was chosen after seeing the 38 women.

### P1. The time rules compare presence, not amount: a suspicious place is an old body that has gained companions (§1.1)
- (a) The time rules dismiss seven groups (report §2.10), four rightly and three wrongly, and the three are the same picture:
  - **w34 CC (1766,1642)**, the lesion's CC view. Prior: one body at (1669,1688), the operator's output there one mark at 11.7. Recent: three answered marks, two passing by themselves, two painted strokes. Dismissed by `old` because NFA_reg = 1.2 > 1.
  - **w34 MLO (2173,1458)**. Prior: one mark at 12.6 at (1803,1419). Recent: four marks, all passing. Registered, "k 4, old 0, new 4", kept and found.
  - **w08 CC (2801,1218)**, missed. Prior: one body with a satellite at (2630,1137), one painted stroke of 0.36 mm², four operator marks (two promoted). Recent: three marks (one promoted), five strokes, 2.80 mm². Dismissed by `old` because NFA_reg = 1.5 > 1.
  - **w09 CC (895,190)**, missed. Prior: lobulated body, small pieces and haze at (1095,282), three strokes 3.42 mm², five marks (two promoted). Recent: elongated body, pieces and a dense two-lobed conglomerate, four strokes 5.00 mm², four marks (two promoted). Registered rule: "k 4, old 4, P_e 7·10⁻⁵, none new, none gone".

  Sources: `then_now.txt` (`reviews/P2_then_now.py`); the lab's `work/r2/k9_log_X1d.txt`, `k9_frame_X1d.txt`, `work/r2/out_FINAL/`; images `/tmp/p2/time/w34_CC_1767.png`, `w08_CC_2801.png`, `w09_CC_888.png`, `/tmp/p2/mass/named_1.png`, `W_w08_CC_recent.png`, `W_w08_CC_prior.png`.

  What P says the model has wrong:
  1. The tolerance of "old" is the size of the cluster it judges. A member is old if it lies in the extent of a prior body, or within RES plus a radius (2–2.7 mm) of a prior object with S ≥ −3. The groups have radius 1–1.4 mm, so P_e = 7·10⁻⁵ at w09 CC says the place was occupied, not that the four members were there.
  2. A weak trace (any prior S ≥ −3) stands for a strong body. At w08 CC the paint goes 1 → 5 strokes and the operator's answers 4 → 3.
  3. The decision turns on a switch at NFA_reg = 1 (w34 MLO kept, w34 CC dismissed at 1.2).
  4. "Grown" was dropped on contour sizes (spread of ln ratio 0.35–0.60, 90th percentile 0.9–1.8). A fixed-window amount (white top-hat of ln(raw+1) by a disc, summed over a disc of radius R at the matched place) has spread 0.26 / 0.21 / 0.20 and 90th percentile 0.56 / 0.52 / 0.34 at R = 2 / 3 / 4 mm over the lab's 70 matched bodies (`/tmp/p2/mass/RESULT.md`, `reviews/P2_mass_*.py`).

  Amount now against then, in benign spreads at R = 2 / 3 / 4 mm (strong marks then → now; strokes then → now):
  - w08 CC missed: +2.0 / +1.7 / +0.6 (2 → 2; 1 → 5).
  - w34 MLO found: +1.9 / +2.0 / +1.2 (1 → 4; 1 → 2).
  - w34 CC dismissed: within the spread (1 → 2; 1 → 2).
  - w09 CC missed: +3.3 at R = 2 on ln, +0.9 on raw, +1.1 to +1.3 at R = 3 and 4, depending on window (3 → 2; 3 → 4).
  - w25 CC (2100,1234), rightly dismissed: +0.1 / −0.1 / −0.4 (`dismissed_amount.txt`) (2 → 3).
  - w34 rim, benign control: within 1.1 (2 → 1).
  - w38 CC body (reported grown, benign): +0.8 / −0.3 / −0.9 (1 → 1).

  Limits: about two spreads, not ten. No single quantity shows all three places. w09 CC is unsettled. w38 CC, w38 MLO and w30 CC were not measured. **The lab's "growth" at w17 (11.8 against 2.0 mm²) compares two different members of a group, not a growth.**
- (b) [domain fact] / [error case reading] (time rule reads presence). The w17 sentence is a [false claim in report].
- (c) Accepted (L1, L3). RESPONSE_2 §0 item 1: "the operator asks whether something was there before, never how much". M8′ is amended (M8″). L1: thresholded amount in S's form (largest amount in the prior zone), level κ from design material, reversed null at 0.95, a veto only. L3: one test at level P_e + π in place of the switch at NFA_reg = 1. P's strong-piece count is measured with its spread; the trace level stays in the member-level rule and is tested in L3. The w17 "growth" is not separately answered.
- (d) **Accepted, with P's own claim weakened and two points standing** (reply §1). The unthresholded amount is not a test: w08 CC ranks 6th of 70 benign pairs at R = 2, and the 90th percentile of the absolute benign ratio is 2.2 / 2.5 / 1.7 spreads. New measurements (`reply_dismissed.txt`, `reviews/P2_reply_dismissed.py`): w30 CC (1348,839), right, unregistered: **+1.6** / +0.9 / +0.1 (three unchanged specks, `R_w30_CC_recent.png`, `R_w30_CC_prior.png`; the +1.6 comes from a bright blob about 2 mm wide passed by a top-hat of radius 2.3 mm). w38 MLO (2302,2666), right: −0.6 / 0.0 / −0.5. w38 CC (1855,2885), right: −1.1 / −0.6 / −1.0. So κ is needed. The thresholded forms agree at w08 CC: +2.7 in ln at R = 2 mm (1 of 52 benign pairs larger), +3.3 at R = 3 mm (3 of 56). Points standing on L1:
  1. **Two zones, two nulls.** RES 2 mm where registered vs the frame tolerance (15 mm) where not need separate reversed nulls and false-veto rates by class of zone. S's registered-pair values (w25 CC −0.48, w38 −1.02, −1.31) used the 15 mm zone and will move towards zero; P's matched-place values are 0 to −0.3 in ln.
  2. **Δ when the prior holds nothing above κ** must be defined before the run, in both directions (P's thresholded sums were zero or negative in 15–36 of 70 benign pairs).

  w34 CC remains the one wrong dismissal with no measured remedy (within spread on P's amount; −0.81 on S's), resting on L3, L4.

### P2. In nine of the fourteen false regions at most one member passes by itself: beads on a carrier (§1.2)
- (a) From `work/r2/out_FINAL/` (`promoted_lines.txt`, `reviews/P2_promoted_lines.py`): at most one member passes ln 7 by itself in 9 of 14 false regions and in 6 of 34 true ones. The nine include all three w12 regions and the w13 region. Eight of the nine are marks on a carrier (the ninth, w17 MLO, is one dense calcification beside strand bits), while five of the six true ones are free grains. Fraction of marks within 0.5 mm of a thin bright line ≥ 5 mm long (construction A / stricter B), with (pass by themselves, promoted):
  - **False regions:** w12 CC (3320,2846) (1, 2) 1.00 / 0.00; w23 CC (1987,1229) (1, 1) 1.00 / 0.00; w28 CC (2184,128) (1, 11) 0.92 / 0.92; w02 MLO (225,481) (0, 7) 0.83 / 0.67; w09 CC (1812,1464) (0, 6) 0.80 / 0.60; w12 CC (1332,2607) (1, 4) 0.75 / 0.25; w17 MLO (1501,1854) (1, 6) 0.17 / 0.17; w13 CC (3089,56) (0, 9) 0.11 / 0.00; w12 MLO (2566,2646) (0, 3) 0.00 / 0.00.
  - **True regions:** w14 MLO (2675,360) (1, 15) 0.88 / 0.06; w03 CC (1209,288) (1, 5) 0.17 / 0.00; w08 MLO (2623,1320) (0, 4) 0 / 0; w11 CC (2514,833) (0, 6) 0 / 0; w02 MLO (1956,524) (1, 8) 0 / 0; w17 MLO (2523,1456) (1, 6) 0 / 0.

  Model error: a promoted member gets a score from the group (Prop. 13) whatever it is, and the group's null assumes independent positions. A strand yields correlated sub-threshold maxima that are not calcium. K17 looked for a line among the members, but the line is in the image under them. Limits: the reading was formed after seeing; under A "¾ on a line" holds for 6 of 9 false and 1 of 6 true, under B "6/10" holds for 3 and 0. Neither reaches w12 MLO or w13 CC, so **both false women stay false**. 25 of 26 texture-region marks have contrast-to-noise ≥ 5.9 (`/tmp/p2/noise/`). Self-correction: `members.txt`'s promoted column is an upper bound, since the operator writes the larger of own and shared score.
- (b) [error case reading] + [proof gap] (independence null of the group test under promoted members on a carrier).
- (c) Fact accepted. As a gate on members it is closed by M §4.2 (requiring a self-passing member gives 7 / 10 / 2 / 1; RESPONSE_2 §6 refuses it). As a carrier it goes to L12.
- (d) Accepted (reply §2). M counts 10 of 14 false and 8 of 34 true; the difference is three non-group answers (w34 CC rim, w18 CC and MLO). New, for L7 (`reply_new_promoted.txt`, `reviews/P2_reply_new_promoted.py`): of 29 recent groups reaching the registered rule, 16 are in targets and 13 outside, and 4 are all old and dismissed (w09 CC in target, three outside). Four-fifths or more new: 10 of 15 remaining in targets, 7 of 10 outside. False promoted groups are called new: w09 CC (1812,1463) six promoted, five new; w17 MLO (1501,1854) six of seven promoted, seven new; w28 CC (2184,127) eleven of twelve promoted, eight of eleven new. Outside targets the share new rises with the share promoted (rank correlation +0.62, n 10; +0.23 in targets; 26 groups with member records). P expects L7 to find no factor, and asks that "new" be counted apart for self-passing and promoted members.

### P3. A large suspicious body is an aggregate: it is not as thick as it is wide (§1.3)
- (a) w01 MLO (1447,2738) is missed: a conglomerate projects as one lobulated body (2.3 mm² as the operator's body in the report, 3.4 mm² as painted), and a body is one object. In CC the same lesion is four or five separate grains and is found (`w01_MLO_T.png`, `w01_CC_T.png`). H = max of ln(raw+1) in a painted stroke minus the median on a ring 2–5 px outside (`height.txt`, `reviews/P2_height.py`). Target vs other strokes, median H and P(H target < H other):
  - 0.3–0.7 mm²: 0.59 (n 77) vs 0.61 (n 153), 0.54.
  - 0.7–1.5 mm²: 0.75 (n 32) vs 0.93 (n 81), 0.64.
  - ≥ 1.5 mm²: 0.81 (n 26) vs 1.38 (n 155), 0.79 (0.79 within the same women).

  Individual values: w01 MLO 0.57; w09 CC 0.76, 0.61; w09 MLO 0.75, 0.50; w08 MLO 0.38; w07 CC 0.34; w11 CC 0.26; w03 CC 0.31. w18's large strokes outside targets 1.26–1.96 (one 0.66); w34 rim prior 1.40, 1.19; w38 body 1.40, 1.32. The w34 lesion: prior body 1.69 (CC), 1.85 (MLO); pieces now 1.08, 0.93 (CC), 1.30, 1.39 (MLO). Limits: measured on the reader's drawing, not the operator's body. 25 of 155 other large strokes also have H < 0.8 (three are prior counterparts of targets w03 MLO, w09 CC, w09 MLO; eleven are on recent images of nine women). Lobulation: 31–46 % of large target strokes vs 5–11 % (`lobes_img.txt`).
- (b) [domain fact] / [error case reading].
- (c) Accepted as a statement of the model, to be measured first on the operator's own bodies (L9: law of height given width fitted on design bodies; below the 0.05 quantile counts as an aggregate of the implied number of grains; lobes under a found partner counted likewise). Expected: w01 MLO, "if its body is as flat on the operator's support as on the drawing (0.57 against 1.3–2.0)".
- (d) **Accepted, P's claim weakened** (reply §3, `reply_height_rank.txt`, `reviews/P2_reply_height_rank.py`). 5 of the 26 large target strokes are below the 0.05 quantile (w11 CC, w07 CC, w08 MLO, w03 CC, w01 MLO), and 10 of 26 are below the 0.10 quantile. w01 MLO sits at 0.041 when the priors of the w03 and w09 lesions are left out of the reference, and at 0.079 when they are in (those three prior strokes have H 0.40, 0.49, 0.55). P asks that the law be fitted with and without priors of women with targets, both reported, and that an aggregate answered on the prior of w09 or w03 not be counted as an L9 false region.

### P4. A calcified vessel is real calcium on a line; at w12 it is a tube (§1.4)
- (a) Three false regions lie on a vessel wall: w23 CC (2466,1165), a chain of rods along about 16 mm (7 of 11 marks pass); w23 MLO (2616,951) (5 of 6); w28 CC (2184,128), twelve marks on one straight 15 mm line, eleven promoted (`/tmp/p2/vessel/site_w28_CC_recent_2184.png`, `site_w23_CC_recent_2466.png`). The model has no carrier object. The vessel built as a long thin line is negative (§4.5). One rule costs no target: ≥ 90 % of the region's marks on one line ≥ 8 mm (construction B) removes w23 CC, w23 MLO and w28 CC, touches 0 of 39 targets, and also removes the benign rim at w34 CC (2069,1566). It was chosen after seeing, among about 120 rule/construction pairs, so it is a hypothesis. At w12 the vessel is a looping band about 1.5 mm wide with two faint walls (`site_w12_CC_recent_1332.png`); the thin-line construction sees fragments of 2–5 mm. Nothing reaches w12.
- (b) [error case reading] + [domain fact].
- (c) L12 (tube at its own scale; continuation against other orientations; strip family only with continuation). Not installing the 90 % rule (§6, "one of about 120, by P's account").
- (d) Accepted (reply §4), with **one point standing**: L12's "pair of thin lines 0.6 to 2 mm apart" is what P tried and found failed. Paired run is 2.9 mm median at vessel sites and 3.7 mm at targets; w28 CC has 2.9 mm paired vs a single 20 mm line; w12 CC (3320,2846) has none. The band residue (0.7–3 mm openings) is untried, and P would build it first. Continuation against other orientations is the right form (P's absolute version stood at 31 % of random discs). w28 CC is an old row of weak marks called new, so it is a case for L3 and L7 more than for L12.

### P5. The two views: what is conserved (§1.5)
- (a) The painted amount agrees between CC and MLO within a factor 2 in 18 of 19 lesions (median ratio 1.03). An image amount agrees in 13 of 19 (range 0.13–4.8); w01 MLO carries 1/4.8 of its CC view (`/tmp/p2/axis/RESULT.md`). K12 compared the operator's member areas, which agree less. Nipple distance differs between views by a median of 8.8 mm; 16 of 19 lesions are within the 20 mm band. w03 is out by 43 mm: its MLO target (1826,1086) cannot be the projection of the CC lesion (`whole_w03.png`); it is one speck and a faint blob.
- (b) [domain fact] / [error case reading].
- (c) Taken into L13: likeness measured on the amount, not member areas. A likeness conditions the pair only if ≥ 0.9 of design-same pairs pass and ≤ half of exchanged pairs do, on ≥ 20 design-same pairs.
- (d) Accepted with a prediction (reply §5): a bound passing 0.9 of true pairs is wider than a factor 2 (extremes 1/7.7 and 4.8), so P expects the amount to fail L13's own rule. Exchanged pairs were not measured.

### P6. What P cannot reach (§1.6)
- (a) w11 MLO (2024,972), five or six faint grains, and w03 MLO. The lab's transfer test found one band in seven of unrelated women as significant as w11's, and P's sharper statistic failed (§4.3). w14 MLO (2759,1058) is round punctate calcium painted and not outlined; P sees no image reason to dismiss it.
- (b) [error case reading].
- (c) The lab does not take "cannot reach": w11 MLO ranks 3rd of 55 in its band. L17 counts how many places of the design material score as w11 MLO and w03 MLO do on every statistic. U₁ in the partner band is declined (§4 point 7).
- (d) Accepted: "a better answer than mine".

### P7. Proposal §2.1: read the third dimension; give each body a depth; an aggregate counts as many
- (a) Measure H and width per body against the height of solid bodies of that width in the same image. A much flatter body is an aggregate, counted in the group test as the implied number of grains, with flatness entering the single-body score. Evidence: w01 MLO 3.4 mm², H 0.57 vs 1.3–2.0 for solid bodies; 0.81 vs 1.38 (separation 0.79); w34 lesion. Aimed at w01 MLO and at the bodies of w09, w08. Limits: drawings; eleven flat large strokes outside targets on recent images; needs §2.2 beside it; first test is to repeat `P2_height.py` on the operator's bodies.
- (b) [proposal].
- (c) L9 (see P3).
- (d) Accepted (see P3(d)).

### P8. Proposal §2.2: compare the place between exams (amount, number of strong pieces), not the members; no switch at NFA_reg = 1
- (a) A fixed disc of 2–4 mm and its counterpart. Compare the §1.1 amount and the number of self-passing members, each against a null spread from the other matched places of the same pair. Unchanged only if both are within spread. Promoted members and S ≥ −3 traces never count as "was there". Where registration is uncertain, widen window and spread instead of switching at NFA_reg = 1. Expected: w08 CC kept; w25 CC still dismissed; w34 CC not promised (amount does not move, count +1 as for w25 CC 2 → 3); w09 CC not promised (3 → 2). Limits: about two spreads on three places; count spread unmeasured; three of four right dismissals unmeasured; w21 MLO prior (lower contrast throughout) breaks the amount and needs exam-level correction; places must be found from the lab's landmarks (correlation failed).
- (b) [proposal].
- (c) Accepted (L1, L3; L1 centres Δ by the pair's median over ≥ 3 matched places for an exam whose contrast differs throughout).
- (d) Accepted, with the two standing points of P1(d).

### P9. Proposal §2.3: one score from evidence by degrees in place of gates tried one at a time
- (a) Enter each partial piece (flatness for size, change of amount, change in strong pieces, fraction on a line, amount agreement between views) as a factor of the group NFA with its own null, adopted because the null is valid and the direction argued, not because it finds a target. Limits: factors are not independent; each null on unrelated material, direction stated before the run.
- (b) [proposal].
- (c) Accepted as the rule of adoption (L18). Factors are multiplied only where independence under the null is measured on exchanged material, otherwise weighted Bonferroni.
- (d) Accepted. Remark: under weighted Bonferroni, a step with a valid null and no power still costs the others. L8 and L12 name positive cases on design material; L1 and L9 do not. S gives L1 one (single strong calcifications outside targets, forward vs reversed), and the priors of w09 and w03 serve for L9, counted apart. **Open as specification.**

### P10. Proposal §2.4: a promoted member must not be explained by a carrier
- (a) Before promoting a member, ask whether the thin bright structure it sits on continues beyond it. A bead on a line ≥ 5 mm is not promoted, or the null is taken along the line. Limits: chosen after seeing; 3 of 9 and 0 of 6 under B; touches w14 MLO under A; w12 MLO, w13 CC not reached.
- (b) [proposal].
- (c) Gate closed (M §4.2); carrier → L12.
- (d) Accepted.

### P11. Proposal §2.5: the vessel at its own scale (a tube)
- (a) For w12, a band 1–2 mm wide, longer than about 10 mm, with two faint parallel walls (opening residue between about 0.7 and 3 mm followed along its length). For w23 and w28, the §1.4 hypothesis. Not built; ranked last.
- (b) [proposal].
- (c) L12 (the tube at its own scale). Expected: the tube is found at w12 CC (1332,2607), not at w12 MLO, so w12 stays a false woman.
- (d) Accepted; see P4(d) on the pair-of-lines construction.

### P12. Were the previous Reviewer P's proposals given a real trial? (§3)
- (a) Bodies (K1, K2): yes (cost w01 MLO and w08 CC; made w18 right). Registration / registered rule / single new body (K8, K9, K10): yes. **"Grown": no**, tried only on a body's contour. **K12 likeness: no**: "had not been built", found while listing commitments; entered 00:33, measured 00:36, run 00:41, bound from six design pairs on member areas; it gave 5 / 11 / 0 / 2 against 5 / 14 / 0 / 2 and "was not installed because it found nothing". "Eight minutes, and the result was better than the operator reported". K13: in part. K5/K17: **no** as a trial (K17 entered four minutes after the previous entry), but P's own vessel-as-line also failed. K16 tightness: a fair measurement of a hard gate (about eleven minutes; seven targets not tight), not tried as a degree. Pattern: ideas tested alone, as hard gates, late, against "loses nothing and finds something". Net count moved 4 / 15 / 0 / 3 → 5 / 14 / 0 / 2.
- (b) [false claim in report] (on K12's reason, as P framed it) / protocol critique.
- (c) "Grown": accepted, no real trial. **K12: contested** (§4 point 2). The reason written before and after the run (`STATE.md` 00:36, 00:41): the bound came from six design pairs; only half of the 16 target pairs pass it; a real pair that fails loses its whole lift; w31 is found only by her pair. Estimated cost about 0.8 missed women in 30 for two or three false regions fewer; S accepts that reason. Accepted from P: K12 was built in the last hour, six pairs are not a measurement, and "finds something" was a hard gate. L13 redoes it. The pattern does not hold for K6, K21, K15, adopted by rules on design material (K15 "exchanged seven false regions for seven").
- (d) **P withdraws** the account of K12's reason and the "better than reported" remark (reply §7). What stands: built in eight minutes on six pairs, and "loses its whole lift" is a hard gate. P accepts the pattern does not describe K6, K21, K15.

### P13. Five routes closed by P's measurements (§4)
- (a) 4.1 noise depending on position: refuted (25 of 26 marks CNR ≥ 5.9). 4.2 fine-detail statistic U1: refuted (w13 false group ranks 1 of 197; w31 CC true group 196 of 254; `reviews/P2_u1_false.py`). 4.3 profile shared along the nipple axis: true partner beats mirror in 9 or 10 of 19; the transferred candidate is top in 5–10 of 38 vs 6.6–7.7 by chance. 4.4 matching a place in the prior by correlation: unreliable in 26 of 27 sites (two best within 0.00–0.07). 4.5 vessel as a long thin line: gap-tolerant path openings with 1.5 mm bridges make w28 one line of 20.2 mm, but with the same settings 70 % of the thin bright set lies on lines ≥ 5 mm and 31 % of random 6 mm discs hold a line ≥ 12 mm; stricter settings lose the track (9.2, then 1.7 mm); tram-track paired run 2.9 mm at vessel sites, 3.7 mm at targets; every simple rule removing 3–4 of 7 vessel regions hits 4–8 of 39 targets. 4.6 amounts with background subtracted: spread 0.46–1.4; body-scale top-hat (0.5–1 mm) 0.49–0.60. 4.7 lobulation of the drawing: weak.
- (b) [domain fact] (negative results).
- (c) Accepted as closed (RESPONSE_2 §6: will not rebuild fine-detail transfer, a noise map by position, a shared profile, matching by correlation, or the vessel as a long thin line).
- (d) Nothing to add, except that L12's pair-of-lines construction repeats 4.5 (P4(d)).

---

## Referee S (domain specialist, breast radiology)

S's helpers and outputs are `reviews/S_results/r2_*.md` and `.csv`, `reviews/S_fig/r2/`, `reviews/S_scripts/r2_*.py`. Literature tags: [O] opened, [A] abstract, [S] snippet, [F] from practice without source. All counts are in-sample on the 38 women.

### S0. What the operator does well (finding)
- (a) Every painted stroke of 1.5 mm or more inside a target has an answer, 22 of 22 (round 1: 20). Of 15 painted groups the readers did not circle, the operator answers only three (T4 of `r2_paint_tables.md`). Nine of the 14 false regions hold no painted stroke at all (T3).
- (b) Positive finding. (c)/(d) —.

### S1. Change is "more calcium at a place", not objects with and without a counterpart (§2.1)
- (a) M8′: a group whose members all have a counterpart is "unchanged" and removed; where the pair does not register (42 of 76 pairs), the frame rules `old` and `stable` decide. Radiology: the reader asks whether there is more calcium than before. Sources: Horvat, RadioGraphics 2019 [O]; Kim, Breast Cancer 2016, "new or increased extent", PPV 54.8 % [A]; Metaxa, Br J Radiol 2019, new 24/54 malignant, progression 8/28 [O]. Growth/densification of particles counts the same [F]. Presence before is not reassurance: malignant calcifications stable for 8–63 months in 24.8 % of one series, "stability is unreliable for exclusion of a diagnosis of malignancy" (Lev-Toaff, Radiology 1994 [A]). Cases:
  - **w09 CC**, missed (`cases/zoom_missed_w09_CC_1.png`, `amount/w09_CC_missed.png`): coarse heterogeneous coalescent calcifications; one member grew from a faint 0.2 mm speck to a dense body of about 1.3 × 0.6 mm; the main conglomerate is larger with new extensions; a third body is larger, now two lobes. The operator calls all four members "counterparted" and removes the group; single-image score 1.93.
  - **w09 CC prior** (`prior/over_01.png`, pos. 5): the same lesion, smaller, **answered at 1.82**.
  - **w09 MLO**: kept at 0.23.
  - **w08 CC**, missed: a conglomerate of three or four coalescent coarse pieces, 1.3–1.5 mm; the prior holds no discrete calcification there; removed by `old` (pair NFA 1.5); "single-image score 4.23".
  - **w34 CC (1767,1648)**: one body on the prior, three or four now; removed by `old`.

  The lab's reason (one body's size not stable, 90th percentile |ln ratio| 1.2–2.0; "grown" fires on 5 of 34 in reversed comparison) is true of the contour, but the reader compares the place. S's test (`reviews/S_results/r2_amount.md`): the amount is the sum over a disc of radius 3 mm of the noise-equalised image's excess over its opening by a 3 mm disc, above a level k. Recent is compared with the largest amount in any disc within 15 mm of the predicted prior place. The null is the reversed comparison, 83 places. Results:
  - Reversed null at k = 4: 95th percentile −0.06, maximum 0.09.
  - At k = 4: w09 CC +0.28 (0 of 83 null values as large), w08 CC +0.18 (0 of 83). At k = 20: 1.15 and 2.11 against a null 95th percentile of 0.03.
  - Lab's unchanged groups outside targets: w38 MLO −1.31, w38 CC −1.02, w25 CC −0.48; `stable` w30 CC −0.86.
  - All 14 false regions ≤ −0.10 at k = 4.
  - Not restored: w34 CC lesion (−0.81; the benign rim is in the search zone), w01 MLO (−0.58), w09 MLO (−0.11).

  Limits: at k = 4 the sum is mostly texture and the margin small (0.18 vs null max 0.09); k = 20 was chosen after k = 4 failed a check. Benign calcium also increases (single strong calcifications outside targets: forward 95th percentile 0.68 vs reversed 0.25), so the sign is to forbid a dismissal, not create an answer.
- (b) [domain fact] + [error case reading] (+ [proposal], see S8).
- (c) Accepted (RESPONSE_2 §0 item 1; L1 in S's form, level κ on design material, not S's k = 20; veto only).
- (d) Accepted. S's condition on a zone mostly outside the prior's breast "is already met by the lab's code (`temporal.py`, `inside` and `inR`)". **S withdraws "single-image score 4.23" for w08 CC (it is 1.62; 4.23 with its pair; S took it from the report).** *Report §5.1 carries the same 4.23-as-single error (RESPONSE_2 §2).*

### S2. Vessels and rods are objects with their own signs, and they progress (§2.2)
- (a) K17 was not adopted ("nothing separates the w23 chain from w15 MLO"; "not rods by their axes"); vessel calcium enters groups. Radiology: BI-RADS 5th ed. [O] "parallel tracks or linear, tubular calcifications clearly associated with blood vessels"; one-wall calcification simulates ductal (Radiology Assistant [O]); large rod-like calcifications are mostly ≥ 0.5 mm, fine linear < 0.5 mm (5th ed. [O]); rods median widest calibre 0.5 mm, range 0.2–3 mm (Graf, AJR 2013 [A]); arterial calcification is a frequent false mark of CAD (Mordang, Med Phys 2016 [A]); it increases with years [F]. Cases:
  - w12 CC (3320,2846) 0.13: tram-track, two lines about 1 mm apart over > 10 mm, a second vessel crossing (`rod/r2_rod_false_w12_CC_2.png`).
  - w12 CC (1332,2607) 0.63: curved tube 1.5–1.8 mm wide with wall plaque and a ring-like bar.
  - w12 MLO (2566,2646) 0.63: two short dashes 0.5–0.8 mm apart in a tubular band; the prior shows only faint specks (calcifying).
  - w23 MLO (2616,951) 1.35: smooth rods 2–4 mm long, 0.5–1 mm wide, tapered, end to end on a track ≥ 14 mm.
  - w23 CC (2466,1165) 0.88: the same chain; 7 of 11 answered points on paint, not circled; the lab counts "9 of 11 new".
  - w36 CC and MLO prior 3.76, 0.10: wall calcification, a woman without target; the prior vessel answered at 3.76.
  - w23 MLO prior (689,2231) 0.85: parallel lines.

  w12 is diagnosed by her arteries alone. S's inference: the prior comparison keeps w36's vessel out (her best recent region is −0.29). Measurement (`r2_rod.md`): eight signs on half-height objects for 83 regions; none isolates the five vessel/rod regions; the best conjunction takes 10 of 39 targets; eight targets have rod share ≥ 0.48. **The lab's "not rods by their axes" was measured on cores** (axes 0.46 × 0.27 mm for a 2.45 mm² body). On whole bodies, three of five w23 MLO members are rods carrying 0.94 of its calcium; CC widths are 0.42 mm median, 0.58 mm max. So the lab's conclusion holds in CC and not in MLO. Parallel object pairs occur in six targets by chance. The line map missed thin walls at the adopted threshold and saturated on tissue at the lab's noise unit.
- (b) [domain fact] + [error case reading] (+ partial [false claim in report]: "not rods by their axes" holds in CC, not MLO).
- (c) Accepted as the object to build (L12). Inference on w36 corrected (§4 point 4): no line for w36 in `k9_log_X1d.txt` or `k9_frame_X1d.txt`. Her vessel is answered on the prior CC at 3.76 and stays below the allowance on the recent exam by its single-image score (best −0.29). Nothing in the model keeps it out; it is 0.29 below threshold, which makes S's point stronger.
- (d) **Accepted; w36 inference withdrawn.** One point stands on L12's wording (see S-R1).

### S3. A conglomerate is several calcifications; the score counts objects and does not rank suspicion (§2.3)
- (a) M5′ ("one calcification is one object") and M7 (≥ 3 objects in a disc of radius ≤ 8 mm). Radiology: coarse heterogeneous "between 0.5 mm and 1 mm and tend to coalesce" (5th ed. [O]), PPV 7–33 % (Burnside 2007, Bent 2010, Park 2019, Metaxa 2019; `r2_lit.md`). A conglomerate is counted as a group [F]; suspicion is ordered by form and change, not count [F]. Cases:
  - w01 MLO missed: a new conglomerate of three or four coalescent lobes, about 2.5 mm; in CC four members, found at 2.07.
  - w11 MLO missed: six to eight fine dots within 1.2–1.5 mm, one object 0.29 mm wide; K13 rank 3rd of 55, not installed.

  Lowest true and highest false scores: w18 CC and MLO 0.13 (new coarse dense body about 4 mm); w09 MLO 0.23 (coarse heterogeneous, grown); w03 CC 0.32 (fine linear branching, V-shaped cast, "the most suspicious form in the set"); w31 CC and MLO 0.42 (three new coarse elongated bodies about 1 mm); w13 CC false 2.05 (fibrous texture, no calcium); w34 CC false 3.09 (fragments of one benign rim). Four of 19 women with a target are diagnosed below 0.5, and both highest false scores are non-lesions.
- (b) [domain fact] + [error case reading].
- (c) Accepted; L1, L6, L7, L9, L12 each give one form evidence; the lab does not promise they order suspicion.
- (d) Accepted, with the L9 caution (S-R3).

### S4. The chest-wall corner and the pectoral edge are not in the model (§2.4)
- (a) K14 did not build the pectoral edge or the CC chest-wall corner (§7.2 iii). Radiology: the pectoral muscle is visible at the posterior CC edge in 24.5–32 % of women (Bassett, Radiology 1993 [A]; Strohbach 2020 [A]); readers do not look for calcifications in the striation [F]. Cases:
  - w13 CC (3089,56) 2.05, false woman: nine weak marks 4 mm from the image border in the posterior corner, on striated tissue brightening toward the corner; no calcium; the prior shows the same tissue and no answer.
  - w02 MLO (225,481) 0.66: a chain along the anterior pectoral edge, outside the prior's field.
  - w31 CC prior (3232,3269) 1.14: marks on the bright boundary 12 mm from the border.

  This concerns two named structures, not a band. Targets lie near borders (w07 MLO 7 mm from one, 10.56).
- (b) [domain fact] + [error case reading].
- (c) Accepted (L11).
- (d) Accepted for the cut; **one point stands on the muscle** (S-R2).

### S5. A lucent-centred or rim calcification is one benign object (§2.5)
- (a) K5: the thin-shell model recognises 0 of 509 objects ≥ 0.5 mm²; lucent centre at half height marks 11 of 325 objects, none of 40 in targets, "used only in the new-body rule". Radiology: rim around a lucent centre is typically benign (BI-RADS; Majithia, Front Oncol 2023 [O]). Fat necrosis starts as an arc, so incomplete rims are the rule. Early fat necrosis can look coarse heterogeneous or pleomorphic (Guirguis, Insights Imaging 2021 [O]), so the sign is the smooth arc around a lucent centre, never size. Cases:
  - w34 CC (2069,1566) 3.09: a crescent of about 200°, 3 mm, lucent centre. Its fragments pair with the MLO target and take its lift (alone −0.01). The highest false score of the run.
  - w27 CC prior (2155,2930) 0.91: one oval of about 3 mm with lucent centre counted as three objects.
  - w26 CC prior (1672,1466) 1.73: two dense lobulated popcorn-like bodies about 2 mm, answered as a group.

  The statistic exists and "is used where it matters least".
- (b) [domain fact] + [error case reading].
- (c) Accepted (L8).
- (d) Accepted; S adds six lucent-centred design cases (S-R3).

### S6. Identity between exams comes from form and landmarks (§2.6)
- (a) The w34 CC lesion group (1767,1648; 1.20) "is removed by the frame rule `old` on a pair that registers at NFA 1.2". The frame places the lesion on the prior's rim calcification, 8–14 mm from its true prior position, a mis-identification a reader would not make: the rim is the landmark [F]. S accepts the K12 measurement (a real pair fails one time in two), but holds that a benign single object should not receive a lift from a pair.
- (b) [error case reading] + [domain fact].
- (c) Accepted (L4: local alignment on the nearest matched bodies, measured by leave-one-out residual vs global alignment; w34 CC is the reading case).
- (d) Accepted. The landmarks must be stable benign bodies, not the particles of the group in question; in w34 CC that is the rim.

### S7. Regions not to design against (§2.7)
- (a) w14 MLO (2759,1058) 0.63, four dense round calcifications painted and not circled, an honest answer. w28 CC (2184,128) 0.65, a row of specks on one line for 14–18 mm beside a dark band, ambiguous. w34 CC (1767,1648), the lesion. w25 MLO (2599,1100) 1.25, a second answer inside a 31 mm target. w03 MLO missed, a hazy density and one speck, not seeable.
- (b) [domain fact] / [error case reading].
- (c) Respected (RESPONSE_2 §6: will not design against w28 CC, w14 MLO, w25 MLO, the w34 CC lesion group, w03 MLO).
- (d) Accepted.

### S8. Change A: before a dismissal (unchanged, old, stable), ask whether the prior holds as much calcium anywhere near
- (a) The §2.1 comparison at k = 20 (in S's units), reversed null, used as a veto on the three dismissals, never creating answers. Void, not positive, if the search zone lies mostly outside the prior's breast (w02 MLO: 6 % of the zone in the breast gave +0.84 at k = 20). Aimed at w09 CC (returns at 1.93) and w08 CC (4.23). Must not lose: dismissals of w38 CC and MLO, w25 CC (2100,1234), w30 CC (all stayed negative). Does not help w34 CC, w01 MLO. In-sample; thresholds not to be taken from S's table.
- (b) [proposal].
- (c) Accepted (L1, level κ = 0.99 quantile of the largest residue in object- and paint-free discs of design material; not k = 20). Fallback: M's member test (rank of ln area ratio, Bonferroni). Expected: w09 CC and w08 CC return; w09 margin 0.23 → 1.26–1.93; dismissals of w38, w25 CC, w30 CC stand. RESPONSE_2 §4 point 8: S's predicted effects recorded as in-sample, nothing adopted on them.
- (d) Accepted ("that is the status I gave them"). The outside-breast condition is already in `temporal.py`. (P adds two points on L1: separate nulls per zone, and Δ when the prior holds nothing above κ.)

### S9. Change B: let a found target in one view lower the bar for its place in the other view
- (a) The lab's K13 fine-detail statistic (§7.2 ix). For coarse conglomerates, count a body's lobes (maxima separated by a saddle) as members when the other view shows them separate. Aimed at w01 MLO (2nd of 103 in its band), w11 MLO (3rd of 55). Must not create the K13 false region (w23 MLO); popcorn benign bodies are lobulated (w26 CC prior), so lobes count only under a found partner. Not tested.
- (b) [proposal].
- (c) The fine-detail statistic is declined (§4 point 7): on the priors 6 of 11 answers facing an empty band transfer and only 2 land on paint; on recent images 2 of 18 transfer, none in a target (`work/r2/k13_transfer.txt`); P's w13 rank 1 of 197 and w31 CC 196 of 254; shared profile 9 or 10 of 19. Lobes under a found partner are taken into L9.
- (d) Accepted; P's ranks "are enough alone". w11 MLO stays missed, and the woman stays found by CC.

### S10. Change C: build the vessel as an object from its lumen and walls; no credit for "new" on it
- (a) Detect a band of near-constant width (1–2 mm) or a pair of continuous thin lines (0.6–2 mm apart, each several mm long) running through the group and beyond on both sides; marks on it are not group members. Separately, a chain of smooth bodies each ≥ 0.5 mm wide and ≥ 2 mm long, end to end over > 10 mm, is rod-like. Aimed at w12 CC (both), w12 MLO, the w23 MLO chain, with w36 CC/MLO and w23 MLO priors as test material. Must not lose w15 MLO and CC, w03 CC, w02 CC, w17 CC (its line track spans 34 mm, the longest of any target). S would not adopt the one rule that happened to separate (track ≥ 10 mm with width/length ≤ 0.2 takes both w23 regions and w28 CC and no target): linear arrangement is suspicious, and under the stricter object rule w15 MLO becomes a 7.3 mm chain of the same thinness.
- (b) [proposal].
- (c) Accepted (L12; RESPONSE_2 §6 declines "the track rule S declines").
- (d) Accepted, with the wording objection S-R1.

### S11. Change D: a lucent-centred body is one object wherever it appears (fragments form no group, take no lift)
- (a) Apply the lucent-centre statistic before groups are counted. Aimed at w34 CC (3.09), w27 CC prior. Must not lose w18 (C-shaped coarse target in a woman with oil-cyst rims) and w23 (target in a lucent zone); the lab's "none of 40 in targets" is to be re-checked by eye on these two.
- (b) [proposal].
- (c) Accepted (L8; w18 and w23 read by eye, w34 CC (2069,1566) reported).
- (d) Accepted.

### S12. Change E: model the CC chest-wall corner and the MLO pectoral edge as edges (structures, not fixed bands)
- (a) Aimed at w13 CC, w02 MLO, w31 CC prior. Must not lose w07 MLO (7 mm from the border), w07 CC, w09 CC, w03 CC.
- (b) [proposal].
- (c) Accepted (L11; must-not-lose list included).
- (d) Accepted for the cut; muscle wording objected (S-R2).

### S13. Change F: use stable benign calcifications as landmarks between exams
- (a) Large bodies present in both exams fix the local alignment before any group is called old. Aimed at the w34 CC lesion. Not tested.
- (b) [proposal].
- (c) Accepted (L4).
- (d) Accepted.

S's order of worth: A (two missed targets, margin of w09), C (five false regions, one false woman), E (one false woman), D (highest false score), B (two missed targets), F (one case).

### S14. What became of round-1 S findings (S §4 table)
(b) mixed. (c) covered by the items above. (d) as S states.
- §2.1/A objects: **half done** (w34 rim still answered at 3.09).
- §2.2/B compare objects between exams: built, **with the fault the reply warned of** ("present before" read as "unchanged", w09 CC); stability by form not built.
- §2.3/§2.7/C δ replaced: done.
- "Answers near the edge almost never on calcium": withdrawn by the predecessor, not revived.
- G name non-lesion places: **partly** (w13 CC a false woman for it).
- §2.4/D pair like with like: likeness measured and declined with an accepted reason; "never raises a benign form" has no handle yet; "narrower band" withdrawn.
- §2.5/F lines only on vessel signs: **open**.
- §2.6/E cluster-scale test steered by the other view: measured, not installed.
- §2.8 w34 CC (1765,1645) is the lesion: **accepted as fact, still removed and counted false**.
- §2.8 no design on w28 CC, w03 MLO unseeable: done.
- §2.9 nipple frame: done (K7).
- "Coarse is not benign": respected.

### S15. What S tested that failed, and S's corrections (S §5)
- (a) Amount at levels 4 and 8 is mostly texture (calcium-free discs median 84 at level 4 vs 0.01 at level 20); level 20 was added after that check failed. Local pairing by correlation picked the wrong prior disc in three of eight figures. Not rescued by the amount: w01 MLO, w34 CC lesion, w09 MLO. Rod/vessel signs: none of eight separates; the half-height object rule floods on weak seeds (w15 MLO became one object of 29.8 mm²) and was amended. Calibre of w23 CC by eye was too high (measured about 0.5 mm). Literature: "rods often ≥ 1 mm" is 4th-edition, wrong for 5th; "sternalis in a few per cent" is wrong (0.01–0.02 %); neither used. No source found for particle growth as "increase", progression of arterial calcification as a reading rule, the order of suspicion by form, the second-look habit between views, registration on benign landmarks, and skin folds/pectoral fibres as mimics; these are marked [F].
- (b) [domain fact] (negative results and self-corrections).
- (c) Taken into §6 of RESPONSE_2 (not rebuilding refuted routes).
- (d) —

### S-R. Points raised in S's reply (`REVIEW_S_2_reply1.md`), not answered by any RESPONSE (they post-date RESPONSE_2)

**S-R1. L12 calls a duct or a strand a carrier: wrong anatomy; a single thin line beyond the marks is what a lesion in a duct looks like.**
- (a) L12 says "a duct or a strand is a thin bright line… Marks on a carrier are the carrier's: no group, no credit for new" and "a line of marks without a carrier is a suspicious distribution, and with one it is a vessel". Anatomy [F]: vascular calcium lies in the wall (two parallel lines with a lucent lumen, or plaques along a tube); suspicious linear calcium lies inside a duct, on its axis, and "linear" and "segmental" distributions follow a duct (M §4.3 says the same). Targets (`reviews/S_results/r2_reply_readings.md` part 3): w15 MLO (7.19), line of coarse irregular segments along a hazy band continuing on the axis; w17 CC (5.96), along oblique thin strands running beyond; w09 MLO (0.23), three bodies in a row inside a density continuing as a band. Measure (`reviews/S_results/r2_rod.csv`), with a line component in the axis prolongation / line span exceeding the group extent by ≥ 5 mm:
  - Target groups (n 39): 29 / 11.
  - False regions (n 14): 14 / 7.
  - Prior regions (n 30): 28 / 17.

  Longest continuations are targets: w17 CC 34.5 mm of line for a 6.9 mm group; w25 CC 26.8 vs 9.7; w02 CC 21.9 vs 10.2; w21 CC 21.3 vs 11.9; w19 MLO 14.7 vs 6.4; w27 MLO 13.1 vs 3.1; w09 MLO 12.1 vs 3.5. Of 10 aligned target groups, 9 have a line in the prolongation, including w09 MLO (0.23, five components) and w31 CC (0.42). Vessels do not stand out: w23 CC 4 components and 25.4 mm, w23 MLO 3 and 16.5 mm, w12 CC (1332,2607) 4 and 15.4 mm. Limits: no control orientation (L12 has one), and the line map keeps mostly bright tracks (deviation D1 of `r2_rod.md`). S asks:
  1. Remove "a duct or a strand" from L12; the carrier is the tube (band 1–2 mm, two lines 0.6–2 mm apart with a lucent strip, or a chain of smooth rods).
  2. Measure continuation on the tube's residue, not the thin-line residue.
  3. Bind "no credit for new" (L7) to the tube only.
  4. Make it a test that no target group loses its members to a carrier, on the ten aligned groups (w09 CC and MLO, w17 CC and MLO, w31 CC and MLO, w08 MLO, w11 CC, w19 CC, w27 CC) and the four of the review (w15 MLO and CC, w02 CC, w03 CC).

  Positive tube material: three plaques of w15 CC at (2140,2899) and (2975,2804) recent and (3159,3137) prior. Untested sign [F]: ducts run toward the nipple.
- (b) [domain fact] + [proposal].
- (c) Not answered (post-dates RESPONSE_2).
- (d) Maintained. **Open.**

**S-R2. L11 takes the pectoral muscle out of the field; in MLO the muscle's area is breast.**
- (a) Anatomy [F]: in MLO the muscle is projected over the upper posterior breast and axillary tail, tissue and lesions are seen through it, and false marks come from the step at its edge. S read all 38 MLO pairs (`reviews/S_fig/r2/muscle/`; `r2_reply_readings.md` part 2):
  - w19 MLO target (2.81): five painted calcifications lie 2–8 mm in front of the muscle's edge, and one, 0.77 mm² at (1232,3085), lies about 5 mm inside the band. Her CC target is the one E's pad-False run loses (2.5 mm from the array border), "so both views of this woman hang on L11".
  - Painted calcium over or at the muscle outside targets: w21 (three strokes about 10 mm inside), w27 (two coarse bodies 2.1 and 4.6 mm² at the margin), w25 (five at the edge), w15 (a row of ten).
  - Lymph nodes over the muscle in w05, w26, w31.

  S asks: find the muscle and treat its edge as the cut (censor one element), keeping the field over the muscle; no group zone from the muscle edge (w19 MLO survives one element, not a 6 mm zone); add w19 MLO to the must-not-lose list and report painted strokes over the muscle that the rule removes. w02 MLO is at the anterior edge near the top, so the edge treatment aims correctly; w07 MLO and w09 MLO are untouched.
- (b) [domain fact] + [proposal].
- (c) Not answered.
- (d) Maintained. **Open.**

**S-R3. L9 rests on "a solid calcification is about as thick as it is wide"; flat is not only aggregate.**
- (a) A rim/eggshell (a shell) and a vascular plaque (a sheet) are flat for their width and single objects [F]. Reading of P's 25 strokes (≥ 1.5 mm², outside targets, H < 0.8; `reviews/S_fig/r2/flat/`; `r2_reply_readings.md` part 1), all 25 / the 11 on recent images:
  - Benign round/oval body: 15 / 5 (lucent centre or rim 8, dense smooth 5, lobulated coarse 2).
  - Vessel-wall plaque (w15 CC): 3 / 2.
  - w09 lesion on prior: 2 / —.
  - No discrete calcification: 3 / 2.
  - Fine-grain cluster (w14 CC): 1 / 1.
  - Faint smooth oval (w11 CC): 1 / 1.

  Three of the five benign bodies on recent images are unchanged on the prior: w18 CC (1307,2077) / prior (1541,2903); w28 MLO (2844,682) / (2632,776); w33 CC (1647,2694) / (1547,2889). w18's body is 3.3 mm from her target. Only one of eleven is an aggregate (w14 CC (1988,1089)). Measurement (`reviews/S_results/r2_flat_outline.md`) on 181 large strokes, solidity and rim (q25 / q50 / q75):
  - Target strokes (26): solidity 0.65 / 0.76 / 0.82; rim 0.00 / 0.06 / 0.15.
  - Flat outside targets (25): solidity 0.69 / 0.88 / 0.95; rim 0.12 / 0.33 / 0.88.
  - Other outside targets (130): solidity 0.86 / 0.94 / 0.96; rim 0.33 / 0.67 / 0.95.

  Rim ≥ 0.65: 11 of 25 flat, 2 of 26 target (both w18's C-shaped body, CC and MLO). Rim ≥ 0.65 or solidity ≥ 0.90: 13 of 15 benign round, 4 of 26 target (w18 twice, w07 CC, w09 MLO (1994,419)). These levels were chosen after seeing. Lobes do not separate (median 1); w26 MLO prior (1871,1765) has two. S asks:
  1. Order L8 and the L12 tube before L9.
  2. State an aggregate as flat *and* irregular with its brightest points inside (a shell is flat, smooth, convex, bright rim).
  3. Report the eleven recent strokes one by one.

  Lucent-centred design cases for L8: w33 CC (1647,2694) and prior (1547,2889), w35 CC prior (2584,3199), w35 MLO prior (1804,3075) and (3482,3043), w36 MLO (2473,443). Alone, L9 would count single benign bodies as several grains, the error round 1 removed (K1, K5).
- (b) [domain fact] + [proposal].
- (c) Not answered (RESPONSE_2 §3.3/L9 already "expected it to pass only together with L1 and L2").
- (d) Maintained. **Open.**

**S-R4. By-product: painted strokes at fixed detector positions in w11 and w14 (paint artefact).**
- (a) `reviews/S_scripts/r2_paint_recur.py`, `reviews/S_results/r2_paint_recur.md`: does a stroke of another woman lie within 4 px of the same (row, col) in an image of the same pixel size and shape? 0.065 mm, 4096 × 3328 (29 images with paint): 338 strokes, 87 recurring, control (partner displaced 50 px) 4. 0.07 mm, 4096 × 3328 (87 images): 903 strokes, 10 recurring, control 14. 86 of the 87 are in w11 and w14: 44 of 75 strokes of w11 and 42 of 96 of w14, in all eight images of each woman; one more in w07 MLO prior. They sit at 17 positions, columns 218–259, rows 1259–2790, median area 0.01–0.03 mm² per image, largest 0.20 mm². They cannot be breast calcifications; the contrast measure does not separate them (`r2_paint_recur_contrast.py`). One is inside a target region: w14 MLO (2677,222), 0.02 mm²; none in w11's targets. w30 MLO prior has a similar column at columns 110–128 matching no other woman. This bears on per-stroke and "on paint" counts for w11 and w14 (the calcification goal, L11's paint test), not on the women's goal. S found no mention in the lab's files or reviews.
- (b) [domain fact] (data/paint artefact).
- (c) Not answered.
- (d) New in reply. **Open.**

**S-R5. Withdrawals/corrections by S**: the w36 inference (S2) and w08 CC "single-image score 4.23" (S1) are withdrawn. The refusal of change B's fine-detail statistic is accepted.

---

## Open at the end

The delivered operator (`lab/operators/final/`) and report (`lab/reports/FINAL_REPORT.md`) are those of round 2, unchanged. RESPONSE_2 concedes nearly everything and answers with commitments L1–L20, and no round 3 exists. **Therefore every item below is NOT fixed in the delivered operator/report.** The delivered result stays 5 / 14 / 0 / 2 (false women w12, w13), and the report still contains the three statements the lab withdrew and every error listed in RESPONSE_2 §2.

### A. Statements in the delivered report that the lab withdrew or conceded false (L20 unbuilt)
1. **[CODE≠REPORT]** §2.1, §6 K14: "2 mm plus one element at the field border as at the skin line" / "one margin". The code (`detect.py` l. 173, `np.pad(mm, 1, mode='edge')`) gives one structuring element (5·2^k px, 0.35 mm at octave 0) at the field border, and the 6 mm `D_ZONE` does not apply there (E2.1).
2. **[CODE≠REPORT]** §2.10: "matching is one to one in both exams". The extent clause of `temporal.matched` is not one to one, so the code is not the rule Proposition 10(a) proves, and w38 is dismissed for an unproved reason (raised by M §1.2; withdrawn in RESPONSE_2 §0; P reply: w38 belongs to L8 before L2).
3. §0, §4.2, §6 K15: "recalibrations moved 5, 9, 17 regions of score below 1.5". Below 1.5 the counts are 5, 4, 12, and ten of the 26 regions moved by K21 and K15 score ≥ 1.5 (E1.3).
4. §0: rules "designed on material that holds no region target". Four steps were drawn from target errors: K10 (w18), one-to-one (w03, w15, w17), frame rules only where unregistered (w08 CC, w09 CC), EXTENT = 1 (E1.5).
5. §0: w10 gone "for a fold and the clipped border". She left with front-end turnover K6 / K21 / K15 (E2.5).
6. §2.1 credits K14 with removing the border artefacts. The body stage B1 removed them, together with w19 CC's painted calcification and four evident bodies (E-R3, E's own corrected finding).
7. §4.3: prediction of missed women headed "0" from a bootstrap that cannot produce a miss. E gives 0.22 (perturbed margins) to 0.375 (Jeffreys, 0/19), and the lab accepts at least one should be expected (E1.4).
8. §3: the reading of the sweep ("six rows… one or two regions below 1.5"). Nine rows score better, and EPS_GROUP 10, TOL_T 10, RHO 0.5 recover w08 CC at 4.23 (E4.1).
9. §3: front-end sensitivities were measured on a round-1 copy and say nothing of the final operator (E4.2). §3: H₀ "within ±1", but only ±0.5 was run, and H₀ 2.0 gives 3 / 14 / 0 / 2.
10. §4.4: "fewer small strokes than round 1" (0.33 vs 0.57) compares unlike quantities; like with like it is 0.57 → 0.57. The away-from-paint reading (44–64 % calcium) was done on superseded run C3; E reads 38 of 48, i.e. about 410–580 of 642, as calcium (E5.1, E5.2).
11. §5.3: strokes without a grain explained as "broad soft strokes or paint off the object". This is wrong for four sharp bodies (w03 MLO prior (1968,958), w26 MLO prior (1871,1766), w35 CC prior (2584,3199), w35 MLO prior (3483,3043)), which have stage-A grains and lose their row at B1 (E5.3).
12. §2.7: the body test meets confusion C4. The claim is withdrawn pending measurement of the soft mass in w13 MLO (2311,1292), answered at 3.21 (E5.2). §2.7: "0.9 bodies per image off paint". M counts 1.69 ± 0.47 and 2.70 ± 0.44 against a bound of 1, and the lab calls the level nominal.
13. §2.7 and K2: "one object per calcification" fails for rims: w34 CC (2069,1566) counted as four objects, w38 eggshells several, w01 MLO lobulated body two answers (E5.4; also M, P, S).
14. §6 K14: the loss of w19 CC's painted calcification (992,3320) (22.1–22.4 at stage A, nothing within 19 px from B1 on) is unreported (E2.4).
15. §5.1: w08 CC "single-image score 4.23", actually 1.62 single and 4.23 with its pair. §5.1: w09 CC prior trace "4.6", actually 3.0; the area 0.08 mm² has no source. §4.2: w08 CC registration NFA "0.60 to 2.31" comes from superseded caches; final value 1.47.
16. §5.2 omits w28 CC (2184,128): an old row called new on a pair registered at NFA 0.005, with 8 of 12 members new (E6).
17. Number corrections not applied (E8): run times cited to the wrong file (§4.5; organiser 47.5 s / 85.3 s / 1319 MB); RES quoted from two different populations; "0 of 37" false new (2 of 37); "shifts 1.6–18 mm, rotations to 15° (w14 CC)" not in `k9_measure_b2.txt`; "20 target groups reach a time rule" (16); "f ≤ 0.45" (0.48 own, 0.61 exchanged; every pair passes, an allowance not a test); "about ten specks" (about seven); trim count only in STATE; "most crossings keep their score" (3 of 7).
18. The lab's "growth" at w17 (11.8 vs 2.0 mm²) compares two different members (P1; not answered separately).
19. "Not rods by their axes" (K17) was measured on cores, and holds in CC but not in MLO (S2; folded into L12).
20. The per-rule ledger (`k24_rules.txt`) is not in §4.2. K10 and the one-to-one clause are not named as having no out-of-sample measure (E7.4).

### B. Constants whose origin is disputed, all still as delivered **[CONST-DISPUTED]**
- **T₀ = 4**: no plateau on the final cache (reading gives 3.75–5; 4.5 fits octave 0 better; "within 8 % to 6" from the superseded b3 cache). Conceded J; L14 unbuilt.
- **RES = 2 mm**: hard-coded at 20:00, fitted at 00:12. σ follows the registration tolerance (0.64 / 0.84 / 1.18); quantile 0.90 → 1.8, 0.99 → 2.55. Conceded J; L4 unbuilt.
- **T_MAX 15 mm, A_MAX 20°**: circular, the search capped at the bound. 13 pairs not 18, max 12.4 mm, 7°; with 20/30 mm search, 6 of 33 and 8 of 32 pairs beyond 15 mm. Conceded J; L4 unbuilt.
- **Q_NEW = 1.5/65**: counting decided on w18's own ring pieces. As installed rule counts, 1.5/67 → w18 +0.15; counted false-new, 3.5/67 → w18 −0.22, missed. Clause (iii) drawn from w18. L6 unbuilt.
- **A_NEW = 1 mm²**: pre-set bin edge; w18 passes any A_NEW up to 7.9. L6 unbuilt.
- **FAC = 3**: its source spread 0.60 includes 10 target-region bodies of 70; without them 0.385. **[BUG]** `k9_size.py` crashes on current code. L16 unbuilt.
- **TOL_T 15 mm, RHO 1 mm**: the round-1 mixture-estimation commitment was unmet. TOL_T 10 or RHO 0.5 recovers w08 CC (4.23 with pair). L5 unbuilt.
- **TOL_V 20 mm, CLEAR 10 mm**: not re-run; CLEAR has no estimator.
- **W_SE, H₁, H₀, G₀, ring of T^×, landmark levels** (J): on the final operator, ±1 px W_SE or H₁ 1.0 misses two women (w08, w11 / w03, w11). G₀ (never swept) decides w01 MLO and w08 CC. T₀ 3.5 or the ring one px outward doubles false women. Method dispute: the lab says fixed-table rows are an upper bound; E denies it (T₀ 4.5: 5 regions changed with fixed tables vs 9 with re-estimated, M). L15, L16 unbuilt.
- **Allowances E_SINGLE, E_PAIR, E_NEW (operating point)**: not set by a rule from design material. They decide w18 (E_NEW ¼ → 7 / 14 / 1 / 2). **Not answered at all in RESPONSE_2; no L** (E-R5).
- **R = 20 mm**: J, steepest constant (R 15 mm → 10 / 6 / 2 / 2, w03 and w31 missed). The lab will name it in §0, which is not done.
- **Constants missing from §3**: TB = 4, RB = 24 px, GRID = 16 px, SMIN = −4, dead-row test (0.5 % live, air + 40, saturation 4090), ring thickness, 8 px paint exclusion (L16 unbuilt).
- **ε = 1 on registration NFA / switch at NFA_reg = 1**: one threshold through which TOL_T, RHO, EPS_GROUP, G₀, T₀ and the trim all decide w08 CC; NFA 1.47 → 0.84 → 11.4 at T₀ 4 / 4.5 / 5. L3 unbuilt.

### C. Model and operator defects conceded, remedy unbuilt
- **Time rule reads presence, not amount** (P1, S1, E6): w09 CC (missed; answered on the prior at 1.82, removed on the recent; woman held at 0.23 by MLO) and w08 CC (missed, 1.62 alone) remain dismissed. L1 (amount veto) and L3 unbuilt. Points standing on L1: two zones need two nulls (P); Δ undefined when the prior holds nothing above κ (P). The w34 CC lesion group (1767,1648; 1.20) is still removed by `old` (NFA 1.2), the frame placing it on the prior rim 8–14 mm off, with no measured remedy (L3, L4 unbuilt).
- **Proposition 10(a) vs code** (`temporal.matched` extent clause; P_c idle): L2 unbuilt. Under the proved count, w38 would return as a third false woman at 0.36 (M, cited in RESPONSE_2).
- **K14 field-border margin unbuilt → false woman w13 CC (3089,56), 2.05** (nine promoted members at 2.95, 1.1–6.2 mm from the chest-wall column). L11 unbuilt. Under L11 as written, w13 is removed only if the CC "posterior band" is found as muscle, and E measures that band at about 2 mm wide, so most members would lie outside it (E-R2). The L11 paint-share test is weak near edges, and S also shows paint artefacts in w11 and w14 that affect it (S-R4). S objects that L11's removal of the muscle area would endanger w19 MLO (painted calcium 5 mm inside the band) and painted calcium in w21, w27, w25, w15 (S-R2).
- **Body stage B1 removes evident calcifications** (w19 CC (992,3320); four sharp 1.7–2.1 mm bodies on priors) along with artefacts. Cause unknown (b_G per image vs pooled; body cut by array border). L10 unbuilt. If remedied, border artefacts may return (E-R3).
- **Rims / lucent-centred bodies as several objects**: w34 CC (2069,1566), highest false score 3.09 (alone −0.01, lifted by pairing with the MLO target); w27 CC prior; w38. L8 unbuilt.
- **Conglomerate counted as one object**: w01 MLO missed. L9 unbuilt. P reply: w01 MLO is only at the edge of L9's criterion (0.041 / 0.079). S reply: flat bodies outside targets are mostly benign shells or plaques (15 of 25 benign round, 3 plaques, only 1 aggregate), so L9 alone would recreate the round-1 error.
- **No carrier/vessel object**: false woman w12 (w12 CC (3320,2846) 0.13, w12 CC (1332,2607) 0.63, w12 MLO (2566,2646) 0.63), w23 CC/MLO, w28 CC; w36's prior vessel at 3.76, recent 0.29 below threshold with nothing in the model keeping it out. L12 unbuilt; the lab itself expects w12 to stay false. Standing objections: L12's pair-of-thin-lines construction already failed (P); "duct or strand" as carrier would dissolve targets (29 of 39 target groups have a line in the prolongation; S-R1).
- **Promoted members on carriers**: 9 of 14 false (P) or 10 of 14 (M) regions with at most one self-passing member; group null assumes independence. L7 and L12 unbuilt. P predicts L7 finds no factor (≥ 4/5 new in 10/15 target and 7/10 non-target groups).
- **New body score depends on one event in 64; w18 margin 0.13** (Q_NEW). L6 unbuilt.
- **Pair step is an allowance, not a test** (every pair passes: 32 of 32, 321 of 321 exchanged; f up to 0.48 / 0.61). It makes 4 of 14 false regions and holds w31 (M, cited). L13 unbuilt. P predicts the amount likeness fails L13's own rule.
- **Two views**: w03's MLO target (1826,1086) lies 43 mm out of the nipple band (P5). w11 MLO and w03 MLO remain unreached. L17 (design-material count) unbuilt.
- **Four women found by < 0.5** (w18 0.13, w09 0.23, w03 0.32, w31 0.42), two held by rules written after reading them (K10 for w18, one-to-one for w03). The ranges, perturbed-margin prediction and §0 naming (L17) are unbuilt. E-R1 asks that w18 and w03 be counted apart in the prediction (not answered).
- **Protocol**: late entries undatable (K12 00:33 vs files 00:20:51, 00:29:48; K5, K13); `k10_new.py` printed target columns before A_NEW and EPS_NEW were entered; `k9_size` used target bodies. The L18 fixes (dated, hashed entries; no estimator reads target material) are unbuilt.
- **Calcification goal**: L19 (recall like with like; away-from-paint re-reading on final) unbuilt. The ten unanswered strokes ≥ 1.5 mm (about eight evident: w15 rods, w26 MLO prior bodies, w03 MLO prior, w35 CC/MLO prior) are not read one by one.

### D. Items left standing by referees after the rebuttal (not conceded or not answered)
- E-R5: the operating point / allowances. Unanswered, no commitment. **[CONST-DISPUTED]**
- E-R4: per-row turnover in L16; E rejects the lab's "upper bound" claim.
- E-R1, E-R2, E-R3 (above).
- P: two nulls by zone and Δ at empty prior (L1); w38 → L8 before L2; fit L9 with and without priors of target women; L12 pair-of-lines already failed; L13 amount likely to fail; weighted Bonferroni costs of powerless steps; L1 and L9 lack named positive cases.
- S-R1 (duct is not a carrier), S-R2 (muscle area is breast; w19 MLO), S-R3 (flat is not only aggregate; order L8 and L12 before L9), S-R4 (paint recurring at 17 fixed detector positions in w11 and w14, 86 of 87 recurring strokes; one in target w14 MLO (2677,222)), none answered.

### E. Disputes resolved during the exchange (for the record, not open)
- w08 CC 4.23 vs 1.62: E and S accept 1.62 single, 4.23 with its pair.
- E5.3 "no grain at any octave": withdrawn by E (grains exist at stage A; the row is lost at B1).
- E2.3 "censoring-line answers went with re-gridding": withdrawn by E (they went at B1).
- P12 K12 "not installed because it found nothing / better than reported": withdrawn by P.
- S2 w36 "prior comparison keeps her vessel out": withdrawn by S.
- Method of E's front-end sweep (fixed tables): E accepts L16 (re-estimated tables) as the right experiment, but **maintains** that its rows are not an upper bound.
