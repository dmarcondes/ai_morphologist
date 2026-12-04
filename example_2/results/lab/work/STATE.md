# LAB STATE (keep current; session may be interrupted)

## Round 0 (started 2026-11-28)
- [x] literature agent launched -> work/literature.md (check exists)
- [x] looked at frames (work/fig/a..e.png) and crops (work/fig/crops_*.png)
- [ ] palette inversion (work/lib/palette.py)
- [ ] evaluator (work/scripts/evaluate.py)
- [ ] scale analysis
- [ ] model + operator v1
## Notes
- All Jan lwir frames are colour palette. May may have grey.
- RGB is main cue: mines = smooth compact discs/squares vs textured grass. Thermal: rings/crescents hot, cold disc metal at noon, often invisible.

## Progress log (round 0/1)
- Literature: work/literature.md (thermal native 336x256; ground markers; May green grass; AP 9, AT 12 types).
- Refuted: "mine interior angularly smoother than grass" (work/scripts/angres_test.py) -> mines are high-gradient-energy, concentrically organised.
- Cue power table: work/scripts/cue_power.py (A ring alignment strongest).
- Calibration: POT (peaks-over-threshold) on frame's own peaks, per scale band -> NFA calibrated (v2: 0.82 FA/frame at NFA=1).
- Runs (diagnostic best-total over thr): v1 ~570-610, v2 ~720-790, v3 ~760, v4 (per-band POT, 6 cues sum) 608 @NFA=1.
- Insight: equal-weight sum dilutes A with correlated blob cues C,E,M. Testing combination rules offline on candidate tables (work/lib/ctab.py, work/ctab1.pkl, work/scripts/rules.py).
- operator.py must NOT put its dir on sys.path (shadows stdlib operator) -> load helpers via importlib by path.
- v5 (operators/v5): cues A (colour ring alignment) + Th (thermal contrast+ring); candidates = per-band peaks; null per band
  on the candidate set (rank + POT tail, k0=25); per-frame Lehmann mixture EM -> posterior log-odds; threshold 0 (Bayes);
  object formation by connected components. Result: 450 errors (ap 165, at 195, fa 90). Sweep minimum at thr 0 (calibrated).
- Adding dependent visible cues (C,E,M) to the mixture breaks independence -> FA explode. Sequential residuals also bad.
- TODO: FA categorisation (duplicates/unannotated), local contrast normalisation for A, small bright dots (AP), layout prior, two-pass CLEAN.
- FINAL r1 candidate: operators/final (model.py + operator.py) = v5 detect3 own-band + band-pi mixture + context + overlap
  objects. Dev result: 422 errors (ap_miss 189/399, at_miss 163/1364, fa 70), run work/runs/final_r1. Sweep min ~ thr -1..0.
- Tested and dropped (no gain): C/CI colour contrast as extra cue (finds stones/patches -> FA), local contrast norm,
  signed colour-consistent ring D, cross-band evidence, dense radii, sector closure, unweighted orientation.
- NEXT: variants table (ablation/sensitivity/stress) via work/scripts/run_variant.py -> work/tables/variants.tsv;
  calibration checks; error catalogue (helper agent); report.
- KEY GAIN: second-order (line / squared-Hessian) orientation votes added to the visible orientation field (line_v=True):
  422 -> 328 errors (ap 151, at 134, fa 43). Run work/runs/final_r1b. sigma choices: single sigma=1 kept (no search);
  neighbours 305-363 (work/tables/variants_explore.tsv).
- Tables: work/tables/errors_final.tsv, cands_final.pkl, calibration.txt, thermal_signs.txt; sheets work/fig/errors/.
- Batch (new base) -> work/tables/variants.tsv (running/finished? check BATCH_DONE in work/tables/batch_variants.log).
- NEXT: error catalogue by helper agent (work/tables/error_catalogue.md), report writing.
- FROZEN r1 final (operators/final/model.py): line field on; founder-based objects (no chaining); dev = 316 errors
  (ap 147/399, at 122/1364, fa 47), run work/runs/final_r1c; error table suffix "2" (errors_final2.tsv, cands_final2.pkl,
  calibration2.txt, fig/errors2/). Catalogue by helper (on previous version, 285 misses/43 FA): work/tables/error_catalogue.md.
- Built, measured, NOT adopted (switches default off in model.py): register() thermal shift by cross-correlation
  (316 -> 313..318), square rim statistic (316 -> 353/368, 2.5x time). Registration residual measured: work/tables/reg_offset.txt.
- Batch on frozen model running -> work/tables/variants.tsv (42 runs; BATCH_DONE in work/tables/batch_variants.log).
  DO NOT edit operators/final/model.py while it runs.
- NEXT: write reports/FINAL_REPORT.md (<=15000 words) + supporting tables; final check of operator in clean process (time, memory).
- pkill caution: never put the target script name elsewhere in the same shell command (kills own shell).
- FINAL (frozen 2nd time): context = plug-in update (EM-context was unstable without thermal: 842 errors). Dev: 322 errors
  (ap 149, at 128, fa 45), run work/runs/final_r1d; tables suffix "3" (errors_final3.tsv, cands_final3.pkl, calibration3.txt,
  recall_tables3.txt, error_catalogue_final3.tsv, fig/errors3/). Time 1.7 s/frame, 330 MB.
- Report draft written: reports/FINAL_REPORT.md (placeholders VARIANT_TABLE_PLACEHOLDER, STRESS_TABLE_PLACEHOLDER to fill
  from reports/variants_tables.md = work/scripts/variants_md.py after the batch). reports/HISTORY.md written.
- Batch is resumable (work/scripts/batch_variants.sh skips names already in work/tables/variants.tsv); relaunch until
  BATCH_DONE appears in work/tables/batch_variants.log.
- Experimental: work/exp/model_exp.py (log-image votes) via MODEL_PATH env of run_variant.py; rows exp_* in variants.tsv.
- ROUND 1 DELIVERED (2026-11-28): operators/final (model.py, operator.py), reports/FINAL_REPORT.md (~10.7k words),
  reports/HISTORY.md, reports/variants_tables.md, reports/fig/. Batch complete (work/tables/variants.tsv, BATCH_DONE).
  Dev: 322 errors. Next round (after reviews in reviews/): rebuttal; candidates = phase-conditional contrast law,
  partial rings at the border, zero-inflated mixture (312, needs stress tests), joint four-side square statistic,
  weight cap / multi-scale votes only if derived.

## Round 1 reviews received (2026-11-28) -> rebuttal written: reports/RESPONSE_1.md
- Reviews: reports/REVIEW_{M,E,P,S}_1.md; referee scripts in reviews/; organiser run organiser_runs/round_1 (149/128/45).
- Confirmed by work/scripts/rebuttal_checks.py (work/tables/rebuttal1_checks.txt): degenerate EM (a=1) in f0164,f0191,
  f0192,f0195,f0196; constant thermal -> scores 4.6e6 (beta floor); hole answers have u_V=0.
- ROUND 2 COMMITMENTS (must all be built and measured): C1 mixture rebuilt (bg law inside EM, zero-inflated, prior on pi,
  convergence/modes, dependence); C2 tests (few-mine & mine-free composites, 4 thermal renderings, degraded thermal, beta
  floor); C3 thermal statistic (per-frame palette arc length, signed, own extent, level-set competitor); C4 two-pass
  registration; C5 spacing law replacing context (anchors, d0, growth, hard core); C6 frame scale (if estimable);
  C7 ring likelihood ratio (cap derived/removed, orders via covariance); C8 illumination-edge removal in two-phase frames
  + dome concentricity signature; C9 closed convex outline by DP (border, squares); C10 whitening variants;
  C11 session layouts, errors by physical object, unboxed-mine floor, P(box|mine) law across sessions, hole check;
  C12 report corrections, constants table, triple along threshold.
- Order: C2 + C11 first, then C1, C5, C3+C4, C7, C8, C9, C6, C10. Not doing: annotator law in operator, 5 signatures,
  brightness extremum (conditional), sun direction, wider thermal window, absolute colours.

## ROUND 2 (started 2026-11-28, after referee replies reports/REVIEW_*_1_reply1.md)
Extra constraints from replies: unit of mixture = objects merged before the fit (M a); C1 a/b identifiability stated
before fit (M b); tail shape pooled / evidence bounded by what n peaks certify (M c) -> use Bayesian predictive tail;
hierarchical prior likely needed, few-mine composites decide (M d, E); judge C1 as one model on its tables (M e);
palette = known family with black level + gain per frame (M f); spacing law: family stated, thinning, deleted-point law,
keep body-overlap for same object (M g, P); prior on #mines soft, up to 24 sites in view (E); F008 score after C1 (E);
per-session column for each adoption (E); q_Th non-decreasing with band (S); scalar and one-sided reading measured
separately, C3 with/without C4 (S); "affine within frame" is an assumption (S); C10 may reuse reviews/m_whiten.py (M).
Work dirs: work/r2/pipe (new pipeline), work/r2/layout (helper: layouts, account.py), work/r2/tests (helper: test sets,
run_tests.py), work/r2/tables, work/r2/runs.
Helpers launched: layouts (C11 instrument), tests harness (C2).
- C1 status (2026-11-28): object-level units tried in 6 variants (work/r2/pipe/m2.py, m3.py fit(); runs c1_*, c3_*) -> all
  worse trade-off than round 1; cause found by A/B (work/r2/pipe/ab.py): (i) tail scale from ~30 values too noisy (need
  top 30% ~120 values, censored), (ii) evidence pairs must come from ONE place/band (candidate); merging members' evidences
  creates spurious V-Th coincidences; (iii) re-weighting lists by 1-rho (stage B) worsens ranking.
  ADOPTED BASE = candidate-level composite likelihood: m3.fit_cand(stages=1, level2=True) + hierarchical priors
  (work/r2/pipe/hyper3.py -> work/r2/cache/prior_c4_A1L2.pkl), zero-inflated, band-wise q_Th (PAVA), Gamma prior on #mines,
  two starts. Run c4_P: 135/120/62 (no zero-answer frame). Dev operator wrapper: work/r2/op (env R2_CFG=work/r2/cfg/*.json).
- Tests harness ready: python3 work/r2/tests/run_tests.py OPDIR NAME [sets] --nproc N ; baseline tables tests_delivered*.
- Layout instrument ready: work/r2/layout (layout_tools.py, account.py).
- Helpers running (2026-11-28): thermal2 (C3 a,b,c + C4) -> work/r2/tables/thermal2_results.md; visible2 (C7, C8) ->
  visible2_results.md; outline (C9, C6) -> outline_results.md; thermal_ls (C3 level-set competitor) -> thermal_ls_results.md.
  Harness on C1 base running -> work/r2/tables/tests_c1.md. Me: C5 layout (work/r2/pipe/layout.py).
- C5 built (work/r2/pipe/layout.py, hyper_layout.py, eval_layout.py; cfg work/r2/cfg/c5.json): spacing law with growth,
  law by sensor status: c4_P 135/120/62 -> 105/77/88 (46 of 88 on unboxed physical mines). One pass 120/86/85.
- C1 tables: work/r2/tables/calib_c4_P.txt; Weibull tail variant c4_k11 93/82/214 (over-confident) not adopted.
- C11 visibility law across sessions: work/r2/tables/visibility_law.txt -> does not transfer to the morning.
- C10 module ready: work/r2/stats/whiten_var.py (to run when CPU free).
- a=1 no longer a fixed point: with level-2 evidences (mean of positive u >= 1) and Gamma priors (rate > shape - 1).
- C1 correction (mine): the "shown" law was a sub-density (positive evidences start at u_min=-ln(1-p0), not 0).
  m3.em now has P['norm_shown'] (LR = q a exp((1-a)(u-u_min) + u_min)); runs c6_A -> prior_c6_A.pkl -> c6_P:
  131/115/74 (320; at 45 FA 142/138). ADOPTED as the base (correct density). Layout on c6_P: 99/68/104 (271),
  53 unboxed mines + 43 non-mines + 6 unreg. (work/r2/cache/layout_c6_P.pkl).
- M(c): work/r2/tables/resample_u_o3.txt: bootstrap sd of u at u=12: 1.16 (round 2 law) vs 2.48 (round-1 law).
- E: F008 (f0043, y30 x482): L 12.2 (r1) -> 13.3 (C1) -> 10.9 (C1+layout; the bound is ln(eta_ans) = -2.4).
- C2 mine-free split (work/r2/pipe/minefree_split.py): delivered 81 = 21 unboxed mines + 60 other; c1 107 = 42 + 65.
- The level-set helper and the outline helper ended their turns with builds still running (ls_LS1, out1); results
  must be collected by me (SendMessage to resume them when caches exist).
- LOSO (work/r2/pipe/loso.py, tables/loso_o3.txt): priors + spacing law from two sessions, third answered: mixture
  131/118/68, with spacing 103/73/96 (all-frames estimates: 131/115/74 and 99/68/104). No in-sample effect.
- STAGED FINAL OPERATOR: work/r2/final/{model.py,operator.py} (self-contained C1 + C5); check: python3
  work/r2/pipe/check_port.py work/r2/final/model.py 24 -> equal to pipeline (7e-15) with tie_v=true (ties of equal
  log-odds: visible peak first; deterministic). Base runs now: c7_P 131/115/74 (320), + layout 100/69/105 (274).
  operators/round1/ = frozen copy of the round-1 operator (m3 still imports operators/final/model.py: repoint at assembly).
- C9 (helper, tables/outline_results.md): V,C alternative 128/131/57 (316 vs 317), border recall 72->71/93: NOT adopted.
- C6 (helper): scale from Q75 of answered ring radii within x1.25 in 82% (outline 90%) -> bar cleared -> size law built
  (work/r2/pipe/sizelaw.py): c7_S mixture 126/101/80 (307), with spacing 101/66/114 (281 vs 274: worse, afternoon +10).
  Oracle scale (sizelaw_oracle.py): 124/93/77 (294), with spacing 94/57/100 (251). So the scale estimate is the limit.
  Running: sizelaw_ml.py (scale by profile likelihood) -> tables/sizelaw_ml_c7.txt.
- Predictive tail corrected to (1+e/S)^(-r), r = uncensored excesses (flag pred_r in m3; staged model has it):
  c8_A -> prior_c8_A -> c8_P 132/116/71 (319), + layout (layout_c8_P.pkl) 103/71/99 (273). BASE = c8 from now on.
- C6 size law: Q75 scale 281 with spacing; ML scale (sizelaw_ml.py, tables/sizelaw_ml_c7.txt) 95/65/110 (270);
  oracle 251. Scale exact to one radius index in only 44-46% of frames. Decision: not adopted (sign depends on estimator).
- Harness: tests_c1 complete (therm_const 142/296/37; therm_rank 143/247/45; gauss 139/198/57); tests_c5:
  fewmine 30/28/76, minefree 106 (see log). Visible stress sets added to testsets.py (vis_green, vis_lowc, vis_gamma,
  vis_blur, vis_jpeg, vis_log).
- work/r2/pipe/final_run.py MODEL NAME -> full per-frame outputs for the final tables.
- Mode selection now by the MAP objective (map_obj); modes.py: the two starts reach the same fixed point in all 217
  frames (max dL 0.12, no candidate changes side); iterations median 18, max 81 (tables/modes_o3.txt).
- UNIT of the prior on the number of mines: R counts candidates; c = 3.4 answered candidates per answered object
  (work/r2/pipe/cbar.py). mines_rate = 0.399/3.4 = 0.117. Run c10_P: 118/107/101 (326); + spacing (layout_c10_P.pkl)
  82/59/148 (289): 66 unboxed mines, 71 non-mines. Posterior calibrated vs physical mines (0.50->0.55, 0.69->0.78,
  0.88->0.87). ADOPTED (model statement; calibration better; box count worse by 16). BASE = c10.
  Full flags: norm_shown=true tie_v=true pred_r=true map_obj=true mines_rate=0.117, prior work/r2/cache/prior_c8_A.pkl.
- C10 done (base c7): per-channel 189/197/56 (442), with spacing 154/135/81; floored == full (131/115/74). Logs
  work/r2/tables/logs_out/fit_wh_{diag,floor}.log. Full whitening stays.
- Spacing-law bug fixed (a demoted sensor answer kept the 'ans' law): c10_P + spacing = 91/62/138 (291); one pass
  94/70/135; growth without demotion 82/58/163 (tables/layout_variants_c10.txt). Weibull tail re-measured under the
  corrected prior: 83/67/311, over-confident against physical mines too (tables/weibull_c10.txt): rejected.
- STAGED operator run: work/r2/runs/stage1 (final_run.py) = 91/62/138; tables/final_stage1.txt (all report tables),
  account_stage1.*, site_curves_stage1.txt. Time 4.7 s median, 6.9 max. Port check OK (7e-15).
- Report drafts: work/r2/report/part_A_model.md (sections 1-3), part_B_operator.md (section 4; placeholders
  RESAMPLE_R2, RESAMPLE_R1, MAXAV, MAXATH, ITERMED, ITERMAX; fix the sentence on the range of the spacing evidence:
  answered objects -2.27..+3.5, unanswered -4.17..+3.05; admitted 151 (sensor log-odds min -2.8, median -0.9),
  removed 42 (median 0.56, max 2.1): tables/facts_c1c5_c10_P.txt).
- Interim helper numbers (vs c4_P 317): thermal variants V1-V5 323-341 (none better); level sets 343-475; ring LR
  459+; vis2_P2 (dome concentricity alternative) 129/96/71 = 296 (morning 126 vs 144) <- candidate for adoption.
- Two-phase colour coordinates (C8a, S change 6) ported into staged model (PARAMS eta_two=None => off; 0.65 => on):
  cache stP2, runs c11_A/c11_P (tables/twophase_c11.txt): sensors 109/77/121 (307 vs 326); with spacing 81/55/154
  (290 vs 291); at 45/90/150 FA: 148/102, 117/70, 82/55 vs 145/116, 113/77, 87/58. Decision: NOT adopted (no gain at
  the model threshold with spacing; +14 answers on no mine; a switch with unknown behaviour in May). eta_two stays None.
- LOSO final config (tables/loso_c10.txt): held-out 119/109/93 sensors; 103/70/127 (300) with spacing vs 291.
- Sensitivity (tables/sens_c10.txt) done. Harness on staged operator running -> tables/tests_stage1.{log,md}.
- Report drafts in work/r2/report/: part_A_model.md, part_B_operator.md, part_C_constants.md, part_D_evidence.md
  (placeholders in CAPS). Facts for text: afternoon thermal-alone non-mine answers: f0160, f0162 (hole), f0197, 2 in
  f0213. Named frames: 11 missed boxes in f0164/f0191/f0194/f0195/f0197, half-size 3.0-4.7 px, v_V 4.3-7.1 (expected
  maximum of 800 background candidates = 6.7), thermal 0 for 7 of 10; one has no object in its box.
- Still to come: helper reports thermal2 (C3/C4), visible2 (C7/C8b dome D), thermal_ls (C3 competitor).
- visible2 helper report in (tables/visible2_results.md): ring LR 459 (refuted: 'every ring pixel is rim'), no cap 314
  (trade), L3cap = orders through covariance 302 (-15, noon), P2 296, dome D 335, P2D 326. L3cap ported to staged
  model (PARAMS orders='sum'|'cov'); building caches st_cov, st_covP2 -> runs c12cov_*, c12covP2_* ->
  tables/orders_cov_c12.txt (decide by rule vs 291).
- Composite split (pipe/composites_split.py): fewmine delivered 33/31 + 63 (26 on unboxed mines), stage1 28/23 + 102
  (45 unboxed, 57 other); minefree delivered 81 (21 unboxed + 60), stage1 149 (48 + 101).
- Verified facts: per-session no-box split sensors->final: morning unboxed 27->37, no mine 18->26; noon 6->5, 16->12;
  afternoon 7->20, 16->27. Hole f0160-63: sensor L 0.57/0.86/2.48/-3.22 -> final 2.03/-0.50/3.62/-3.52.
  afternoon:16 answered without box 1 -> 9. Whitening floor never binds (min eigenvalue/noise 6.6).
- Draft part_E_commitments.md written (placeholders C3RESULT, C4RESULT, C3TEXT, C4TEXT, C7COV, C7DECISION, C7COVTEXT,
  CONSTROW; fix afternoon sentence: 13 of 24 on unboxed mines, afternoon:16 8 more; fix hole sentence).
- Told thermal2 and thermal_ls helpers to stop tests and write their result files now.
- FINAL OPERATOR INSTALLED: operators/final/{model.py,operator.py} (self-contained; = staged; orders='sum',
  eta_two=None). operators/round1/ = frozen round-1 operator; all analysis scripts repointed to it (sed).
  op_check: 5 s/frame, 0.34 GB, degenerate inputs OK. Final run: work/r2/runs/final_r2 (in progress) ->
  tables/final_final_r2.txt, account_final_r2.*, site_curves_final_r2.txt (stage1 = same operator, tables exist).
- All helper reports in: thermal2_results.md (C3/C4: no variant <= 317; V7 helps noon:15 26->16; registration applied
  45% of frames, 81% within 2 px), thermal_ls_results.md (LS1 invariant but 132/255/88; LS2 134/118/91),
  visible2_results.md, outline_results.md.
- orders 'cov' on final config: sensors 105/101/104 (310), with spacing 85/63/150 (298 > 291) -> not adopted.
  cov + two-phase: sensors 94/76/122, spacing 71/54/164 (289); at 45/90/150: 135/102, 97/66, 73/55 (better curve than
  final 145/116, 113/77, 87/58). Not adopted so far: the two-phase switch is fragile (eta gap 0.641 vs 0.654 between
  sessions; P2b catastrophic). Running: tables/twophase_forced_c13.txt (switch forced on in all frames = misfire cost;
  eta under visible stress transforms) to settle; th2_render_th2_V{2,7}.log (rendering rows of thermal variants).
- Report drafts: work/r2/report/part_{A_model,B_operator,C_constants,D_evidence,E_commitments,F_errors}.md.
  Still to write: section 0 summary; fill placeholders; assemble into reports/FINAL_REPORT.md (keep round-1 report as
  reports/FINAL_REPORT_round1.md); update reports/HISTORY.md; word count <= 15000.
- offsite clusters (tables/offsite_stage1.txt): 19 of 65 no-site answers are 6 repeated never-boxed places.
- REPORT ASSEMBLY: python3 work/r2/report/assemble.py (parts in work/r2/report/part_*.md; placeholders filled in
  assemble.py; V7R env var for the last rendering row) -> reports/FINAL_REPORT.md (14,976 words; limit 15,000).
  NEVER rewrite assemble.py with open(...,'w').write(open(...).read()) (truncates first).
- Two-phase switch settled: forced on everywhere noon 48/3/18 -> 105/4/25, afternoon 22/15/53 -> 53/22/37; under
  vis_green the test fires in 19/75 morning and 13 afternoon frames (tables/twophase_forced_c13.txt). Not adopted.
- Harness on the final operator: tables/tests_stage1.{log,md} complete (same code); re-run on operators/final
  running -> tests_final_r2.{log,md} (must equal stage1 rows). V7 rendering rows running (th2_render_th2_V7.log).
- Remaining: fill V7RENDER; verify tests_final_r2 == stage1; update reports/HISTORY.md; final read of the report;
  final STATE entry. Then done.

## ROUND 2 CLOSED (2026-11-28)
- Delivered: operators/final/{operator.py,model.py} (self-contained; 91/62/138 on dev; 5 s/frame; 0.34 GB) and
  reports/FINAL_REPORT.md (14,958 words; assembled by work/r2/report/assemble.py from work/r2/report/part_*.md).
  Round-1 report kept as reports/FINAL_REPORT_round1.md; round-1 operator frozen in operators/round1/.
- Every commitment C1-C12 built and measured; adopted: C1 (mixture), C5 (spacing law); instruments: C2, C11;
  measured and not adopted: C3, C4, C6, C7, C8, C9; C10 kept full whitening.
- Final tables: work/r2/tables/final_final_r2.txt, tests_final_r2.md (= tests_stage1), account_final_r2.*,
  site_curves_final_r2.txt, offsite_final_r2.txt, sens_c10.txt, loso_c10.txt, calib_c10_P.txt, modes_o3.txt.
- Last measurements: thermal variant renderings (AT missed dev/arclen/rank/gauss): reference 120/135/247/198,
  palette position 136/135/247/198, all four parts 130/132/234/180, level sets 255/246/260/246.
- If a round 3 comes, the most valuable open items (report section 11): robust two-illuminant test (cov + two-phase
  gave 71/54/164 and a better curve), frame scale to one radius step (size law worth ~20), cold-body thermal
  statistic that does not cost the morning, rendering dependence, candidates without a full ring.

## ROUND 3 (opened by the round-2 reviews; rebuttal written 2026-11-28)
- Reviews: reports/REVIEW_{M,E,P,S}_2.md; organiser run organiser_runs/round_2/ (91/62/138, 3.7 s, 329 MB).
- Rebuttal: reports/RESPONSE_2.md. Nothing built for it. Commitments R1-R12 (all must be built and measured):
  R1 instruments (paired block bootstrap s.e. for every difference, at threshold and at matched no-box counts;
     implants per sensor; camera rendering test = plateau equalisation + detail filter + warm soil area; layouts
     repaired: 8 ghost sites out, inventory 12 AT + 9 AP, never-boxed morning mines; every number to a file)
  R2 object posterior: reproduce M's candidate/object reliability table; per-band tail shape; exponentiality test
     and censored count from the fit; level 3 (object max ranked among objects, number of candidates as evidence)
  R3 unit through every prior: lambda = (R + c*4.39)/(1+0.399); priors of a,q weighed for candidates; c defined as
     the M-step quantity (4.4); one population (~11 sites in view); LOSO extended; mine-free/few-mine with prior at
     half/double weight; evidence for "at least one mine"
  R4 Model R for V (contaminated von Mises rim; eps(w), kappa(w), c1(w) per order from box-defined rings, LOSO)
  R5 colour outliers: clipped pixels carry no colour information; Winsorised whitened deviation; all vis stress rows
  R6 spacing law: 5% regularity test by simulation; patternless/sheared anchors test + mirror test; edge
     correction; far tail + foreign-body population; Prop. 9 conditional; headline with/without per session
  R7 thermal: (a) ungated registration on the delivered statistic; (b) warm/cold as two sensors (+extent for cold);
     (c) palette position re-decided
  R8 object at its best visible member; relabel F032/F128/F099
  R9 two-pass frame scale: size prior + dome at R-hat as second visible evidence (one trial)
  R10 size-selected lightness extremum in the two smallest bands (own law and q)
  R11 two-illuminant colours with R4 weights behind bimodality AND time_of_day == "morning"
  R12 report corrections (RESPONSE_2 sections 0 and 1)
- New decision rule: decide by evidence that speaks of the statement (site_curves, calibration at the level where
  it acts, instruments); dev triple reported with paired s.e. per session; inside 2 s.e. = "indistinguishable".
- Declined (with referees' evidence): threshold/annotator factor for boxes; thermal-only prior share; joint
  two-anchor law/lattice/hull; wider window; background law by candidate type; Gamma mine law; items P and S measured.
- Fact re-checked: 20 mines carry 114 of 153 misses (not 125: three NO_SITE rows were counted).
- Order: R1, R3, R2, R6, R8, then R4, R5, R7, R10, R9, R11. Wait for the referees' replies before building.

## ROUND 3 BUILD (started after the referees' replies, reports/REVIEW_*_2_reply1.md)
Additions from the replies (all accepted, to be built/reported with R1-R12):
- M: pre-state ONE matched point (not 45); final vs round-2 operator with paired s.e. at threshold and at that point;
  R2: margin + level 3 are one change; object grouping by geometry alone; number-of-candidates laws per band;
  per-band shape gets session-out test; R7b only on top of level 3; exclusive thermal states = one three-way
  variable, LR = (1-qw-qc) + qw LRw + qc LRc; report 6.4 nats (price of visible silence) as a convention and run
  implants under both forms; say the 31-34 non-mines admitted by the spacing law are its chance rate; R5a: keep a
  stress row whose outliers are not at the rails (rounding-only, JPEG) and measure on frames as given.
- E: R6a level fixed at 5% before measuring, cost reported as price of the guard; R5a in two forms (covariance
  only; covariance + votes) with morning AT misses; rounding share reported separately; mine-free rate per session
  and per height class (S's >25 m frames apart); list M117,M120,M121,M122,M125,M126,M137 in R10/R6d evidence; F128 =
  target slip; does the level-set generator put a candidate on M152 and border misses; number of seam answers.
- P: R9 two halves apart (dome present raising / dome absent lowering); implants among real mines, curve before and
  after R3, partial cover of the visible body (recall vs covered fraction); word refusals as "indistinguishable".
- S: mines in view (lab definition) 11.54 sd 4.65 without the 8 empty sites (13.49 sd 5.81 with); two never-boxed
  morning places "probable", two morning + one noon mine unaccounted; R6d on membership of the main group (anchors
  linked at 3 d0; minimum size of main group); thermal sign statement per session; May hour unknown, low sun likely.
PRE-STATED before any measurement of round 3:
- Matched point for every comparison of curves: misses at 138 answers on no box (the round-2 operator's count).
  The one comparison of counts that can decide: final round-3 operator vs round-2 operator (final_r2), paired block
  bootstrap (blocks of 10 consecutive frames within session), at threshold and at 138.
- R6a: regularity test at the 5% level against non-overlapping random points; level not to be moved.
- Evidence stated in advance: R4: held-out likelihood of ring pixels under model R; reliability tables; visible
  stress rows; R9: evidence and found views of morning:10 (and other morning AT metal), the over-size answers
  F096,F108,F109,F112,F118,F124,F126,F133, afternoon answers on no box (harm P saw), halves apart; R10: ranks/found
  among the ~22 small-mine views (E's ten boxes of f0191-f0197, S's 11 afternoon + 5 noon) and E's seven bright AP
  views; answers on no box added; fitted q of the dot sensor in frost ~ nil. R7: thermal evidence and missed views
  of noon:15; morning AT misses within s.e.; thermal implants; camera rendering. R11: views of morning:10, :6, :12;
  matched point 138; misfire under recolouring/JPEG in morning frames.
PLAN: work/r3/ (model.py = staging operator with infer(T,...) from cached candidate tables; lab.py = cache, run,
evaluate, bootstrap). Helpers: H1 layouts repair; H2 instruments (implants, partial cover, camera rendering); then
statistics helpers (model R, colour outliers, thermal, dot/dome fields) once the interface exists.
- R3 infrastructure: work/r3/model.py (staging; infer(T,...) from cached candidate tables; round-2 flags reproduce
  118/107/101 | 91/62/138 in 4 s for all frames), lab.py (build/run/errors/matched/boot/compare), labels.py, calib.py
  (two-level reliability, M's table reproduced: candidates 0.49->0.84, objects 0.49->0.56), hyper.py + chain.py
  (all E-kind estimates in order: cand priors on the SITES population, c, object priors, spacing laws), quick.py.
  Cache 'base' = round-2 statistics. H1 done: work/r3/layout (repaired; 8 ghost sites out, 190/191 probable).
- R2 findings so far: label-free censored-ML tail shape k = 0.99-1.06 in every band (exponential in the estimable
  range; 5-8% of V lists reject k=1, 15% of small-band Th lists); labelled (non-mine, uncensored) k: V 1.01/1.03/
  1.04/1.10, Th 1.11/1.07/1.02/1.08 (stable with a session left out) -> tables/tailshape_base.txt.
  Level 3 per band (objects ranked within band): ranking much worse (245 misses at 138 vs 201). Level 3 pooled over
  the frame + geometry grouping: 215-220. Pooled + round-2 grouping (by candidate log-odds): 198-201 = same ranking,
  under-confident (0.49->0.75) because the list law is that of all objects, mines included; ONE-PASS DECONVOLUTION
  (law re-estimated with weights 1-rho) calibrates: sensors 0.48->0.57, 0.70->0.80; with labelled shapes 0.49->0.50,
  0.70->0.76 (run u_e: sensors 108/101/112; final 93/64/141; at 138: 157 misses vs 153 round 2).
  Number of candidates as independent evidence: catastrophic (1064 answers on no box; 0.49->0.09) -> refuted.
  Censored count from the fit: indistinguishable, calibration not better. Second deconvolution pass: same misses at
  138, +13 answers at threshold.
- REFERENCE CONFIG ref3 (work/r3/cache/cfg_ref3.pkl; run ref3): R3 unit through every prior on the sites population
  (c=3.19), object level = pooled level 3 + round-2 grouping + one-pass deconvolution, labelled per-band tail shapes,
  place=visible, spacing3 (5% regularity test, main group, 2-lognormal laws by border class). sensors 108/101/112,
  final 93/64/141; vs round 2: +7 +- 14 at threshold, +4 +- 10 misses at 138. Object reliability (final): 0.49->0.54,
  0.69->0.79, 0.89->0.91. Quick tool: python3 work/r3/quick.py CACHE RUN place='"visible"' obj_group='"L"'
  obj_nlaw=null obj_deconv=1 'tail_shape={"V":[1.01,1.03,1.04,1.10],"Th":[1.11,1.07,1.02,1.08]}'.
- R6 measured on ref3 (tables/r6_ref3.txt): gate cv<0.5 -> 5% test: law applies in 116 instead of 184 frames, +7 +- 9.8
  (price of the guard); law with test vs none: -23 +- 18 (morning -28 +- 16, noon -7 +- 6, afternoon +12 +- 5);
  random non-overlapping anchors: test passes in 10 frames, result = no-law operator (322 vs 321); under the old
  gate it applies in 114 frames and wrecks (390, 71 boxed mines removed); mirror test: 21 non-mines admitted vs 18
  at true positions, boxed 7 vs 61; edge classes: -3 +- 1.5, admissions near border unchanged (5/13, 7/14, 49/114);
  foreign body: no effect on dev; in f0043 the law is silent (main group has 3 anchors < 4): person stays at 14.1.
- model.py now: states inactive in a band (no positive evidence) have LR 1 (use_active); peak_table skips fields
  that are zero in a band; em accepts act (per-candidate activity) and piw (size prior). lab.build accepts
  (T, names, aux).
- Helpers running: H2 instruments (implants, partial cover, camera rendering -> work/r3/tests, tables/instr_*),
  H3 model R (tables/modelR_results.md), H5 thermal (tables/thermal3_results.md), H4 colour outliers
  (tables/colour3_results.md), H6 dot sensor + dome cache (tables/dot3_results.md, dome3_results.md).
  README for helpers: work/r3/README.md. Composite caches building: base_minefree, base_fewmine.
- TODO me: R3 composites with prior at half/double weight + evidence for any mine; mixture ladder with s.e.
  (r2 -> R3 -> R2 -> R8 -> R6); LOSO extended; R9 inference (two-pass scale, size prior, dome sensor at k-hat with
  halves apart); R11 (two-illuminant with R4 weights, gate bimodality AND time_of_day=="morning"); final operator
  assembly (self-contained), full harness + instruments, report.
- LADDER (tables/ladder_inf.txt; base statistics; each step with priors re-estimated; vs round 2):
  0 r2 91/62/138 (@138: 153 misses); 1 R3 priors 99/69/122 (-1 +- 7; @138 +2.9 +- 6.5); 2 +tail shape 98/64/154
  (+26 +- 7 alone); 3 +object level 87/63/166 (reliability 0.50->0.49, 0.69->0.79, 0.89->0.91); 4 R8 visible
  placement 85/62/161 (-8 +- 4.5); 5 R6 new laws 83/61/143 (-21 +- 10; vs r2 -4 +- 13, @138 -7.7 +- 9.5); 6 +5% test
  93/64/141 (+11 +- 8.4 = price of the guard); 7 foreign body: no change.
- Object-level variants refuted/not adopted (all measured): per-band lists (245), geometry grouping (215-220),
  evidence-only statistic with prior at object level v_lr (220, over-confident 0.49->0.26), per-band + deconvolution
  v_pb (229), number of candidates as evidence (1064 answers), censor-from-fit (indistinguishable), 2nd deconv pass
  (same misses, +13 answers). Size law at candidate level + level 3: 197 misses @138 (heterogeneous prior breaks the
  list law); at candidate level with 'max' objects it helps (207 -> 190).
- Helper results in: H6 dot sensor (tables/dot3_results.md): finds 19/50 noon + 12 afternoon small views but +67 +- 20
  answers on no box, +53 +- 19 at threshold, +27.8 +- 12 misses @138, q in frost 0.27 (not nil) -> NOT adopted.
  Dome cache 'dome' built (tables/dome3_results.md; site 110 median rank 2). H3 model R (tables/modelR_results.md):
  held-out likelihood beats eps=1 in 6/6; mR +7 +- 9 (@138 +7.8 +- 10), LOSO tables +1 +- 10 (@138 +2.4 +- 11);
  site 110 28->24 missed, 215 15->11; energy variant +27 +- 10 worse. Model R weights ported to model.py
  (weights='R'; c1 tables in PARAMS) -> candidate for adoption (statement supported, count indistinguishable).
  Thermal interim: th_reg +5 +- 12 (@138 -2.2 +- 9.4); th_wc (two exclusive states) +49 +- 21 WORSE; th_wc_alt +17 +- 16.
- model.py: two_gate='morning' + eta_two (meta passed to candidates); scale pass (khat, dome sensor, size law on
  objects via P['scale']); state_clamp. Running: r9 trial (tables/r9_runs.log), composites (r3_composites_ref3.txt),
  builds mRp, mR_two.
- DECISIONS SO FAR (round 3; rule = statement's own evidence + instruments; count with paired sd):
  * Prior on the number of mines: Gamma(6.16,0.534) at object level gives 388 answers on mine-free composites (1.79 per
    frame; round 2: 149) -> replaced by the exponential prior with the January mean (shape 1, rate 1/11.54: mode at
    zero; the January flights always kept >= 4 mines in view, a fact of the flights): mine-free 153, few-mine
    32/30/99 (recall 0.77/0.83/0.87), dev 96/66/135 (-1 +- 8.6 vs Gamma). tables/r3_composites_ref3.txt.
    Gain statistic: P(dev frame > mine-free composite) = 0.96 (composites contain unboxed mines).
  * R9 inside the mixture (tables/r9_runs.log): dome sensor at k-hat: site 110 28->24 missed (evidence 6.7 nats) but
    +28 +- 14 misses @138 (raise-only +28 +- 12; lower-only +44 +- 18); size law on objects over-confident (+135
    answers); size law at candidate level + level 3: 197 vs 157 @138; with round-2 objects 207 -> 190. NOT adopted.
  * R7 (tables/thermal3_results.md): (a) ungated registration: within 2 px in 71% of frames, median error 1.4 px vs
    4.0; dev +5 +- 12, @138 -2.2 +- 9.4; site 106 10->7, 314 6->4; zero readings barely move (79/63% vs 82/65%: a
    reading is 0 when below the list, not because of the window) -> ADOPT (statement supported, no harm; ported:
    model.registration, P['register']). (b) exclusive warm/cold states: +63.5 +- 17.6 WORSE (shared ring term; with
    signed ring terms still +29 +- 13); as alternatives +5.6 +- 9.9, noon:15 15->12, morning AT 48->56. (c) palette
    position: morning AT +13 +- 5.1. NOT adopted.
  * R4 model R weights: adopt (held-out likelihood, sites 215 17->10, 110 28->24; g_mR vs g_base +8 +- 12.5, @138
    +5.5 +- 9.4; loses +-2 views at several afternoon sites, AT in frames above 25 m 14->20). Stress rows pending.
  * R11 (model R + two-illuminant, gate bimodal AND morning): g_two vs g_mR +5 +- 10, @138 -3.1 +- 9.6; sites 106
    8->3, 112 10->2, 110 24->29; answers on no box +12 +- 4.6. Misfire test pending (caches mis_*).
  * R10 dot sensor NOT adopted (see above). R5 pending (H4). Instruments baseline for final_r2 done
    (tables/instr_final_r2_{implants,cover,cam}.md): camera plateau equalisation AT missed 181-190 (arclen 81);
    partial cover AP recall 0.73 -> 0.44 at 25%; thermal AT implant half-detection at 13 clutter sd.
- Near-final config flags (quick.py): place="visible" obj_group="L" obj_nlaw=null obj_deconv=1 tail_shape={...}
  mines_prior=[1.0,0.0867] layout3={"foreign":0.0008}; statistic caches: fin (weights R + register; statcfg_fin.pkl),
  fin_two (+eta_two 0.65, two_gate morning), fin_lo (LOSO c1 tables), mis_* (misfire), str_* (stress).
  Scripts ready: ladder.py, r6.py, r3_composites.py, loso.py, sitecurves.py, calib.py.
- LATE DECISIONS (22:45):
  * R4 model R weights: NOT adopted after all: under JPEG-40 (pre-stated instrument: visible stress rows) it is worse
    by +25 +- 8.5 on 73 frames (tables/r4_stress.txt: as given +4 +- 7, lowc +2 +- 9, blur +5 +- 8, green -1 +- 6);
    dev indistinguishable (+8 +- 12.5; @138 +5.5 +- 9.4); held-out likelihood supports it; sites 215 17->10, 110
    28->24; loses AT in frames above 25 m (14 -> 20). Derived form reported; weights 'cap' kept. LOSO with model R
    statistics (run on fin_lo): 99/75/132 (306) vs 92/61/140 (293): +13 +- 5.9 (tables/loso_g_fin.txt).
  * R11 two-illuminant (gate bimodal AND morning) on model R + registration: 84/63/144 vs 92/61/140: -2 +- 11; @138
    -3.7 +- 10; sites 106 7->2, 112 11->1, 110 22->27; misfire (tables/r11_misfire.txt): clipped recolouring fires in
    19 morning frames: 1/29/10 -> 1/29/18; JPEG fires in 74: 25/90/62 -> 26/72/58. NOT adopted (mixed evidence on its
    own target objects, count indistinguishable). Must re-measure on the final statistics for the report? (optional:
    cache with weights cap + register + eta_two) -> do if time: 'fin2_two'.
  * R5 (tables/colour3_results.md): A1 rails out of moments: dev -5 +- 5, stress green_both 181 -> 178 answers on no
    box (no effect); A2 zero votes near rails: +91 +- 18 on dev (morning AT 48 -> 112): harmful; B1 cap at 13-px level:
    dev -9 +- 4.1 (priors re-estimated -6 +- 4.0), stress 177 (no effect); B2 cap at 99.9%: stress 167, dev AP +10 +- 3.4;
    B3 robust covariance: nothing. NOT adopted: no variant removes the exposure. (helper still filling jpeg rows)
  * R6 on model-R stats (tables/r6_g_fin.txt): to be re-run on final statistics (fin2).
  * Foreign-body term: no effect anywhere (+0 +- 0); the person of f0043 is refused by the far tail when the law
    applies; keep foreign=0 in the final operator (report as built, no evidence).
- FINAL STATISTICS = delivered V (cap weights) and Th + ungated registration: cache fin2 (statcfg_fin2.pkl) building,
  with fin2_minefree, fin2_fewmine. FINAL INFERENCE flags: place visible, obj_group L, obj_deconv 1, obj_nlaw null,
  labelled tail shapes, mines_prior [1.0, 0.0867], spacing3 with level 0.05 (foreign 0).
  Then: quick -> cfg_final; r6.py; r3_composites; loso.py (cache fin2 for both); calib; sens; final operator file;
  port check; harness all sets; instruments; account; report.
- FINAL ASSEMBLY (2026-11-28 night -> 11-29): clean operator staged in work/r3/final/op/ (scripts in work/r3/final/, never
  next to operator.py); port checks exact (port_check.py infer / cand; build_cache.py: fin3 == fin2 in 217 frames).
  First final ('test at 5%', run final3 = delivered file run r3_test5, operator kept in operators/r3_test5/):
  90/66/148; vs round 2 +13 +- 16.4, @138 +10.2 +- 12.0. Its tables: *_final3*, *_r3_test5*.
  Measured on it: sens_final3, loso_final3 (+23 +- 8.9; by family loso_parts_final3: spacing laws +16 +- 4.8),
  passes_final3 (object-law passes: 1 = convention; 2-3 calibrated too, +18/+27 answers), remeasure_final (R5/R9/R10/
  R7b/R7c under the final inference: all worse or nothing), R11 on final statistics (g_two2: +29 +- 12.7, +36 +- 8.3
  answers on no box; views 106 5->2, 112 11->1, 110 31->27) -> not adopted; model R held out 306 vs 327 (-21 +- 13.2).
  HARNESS FINDING: round 3 with the 5% test loses more than round 2 under thermal re-rendering (cam_20_0 +38 +- 14.3;
  therm_rank AT +28 +- 10.2). Instrument ladder (ladder_instr_*.txt): the 5% test costs +53 +- 16.1 (cam) / +50 +- 16.5
  (rank); exponential prior AT +27 +- 7.3 / +23 +- 6.8 (sum indistinguishable). Dev frames (all patterns) pass the 5%
  test in 117 of 189 frames with a main group: low power.
  REPLACED the test by the posterior probability of a pattern (model.pattern_probability; hyper.pattern_law; chain
  stage D0; layout3 gate='bayes', pat: ln cv Normal by size class <6 / >=6, null by simulation, LR cap 400, prior 1/2;
  spacing laws from all frames with a main group). Also fixed: null simulation now depends on its cache key only
  (h in whole px) - before, results could depend on the order of frames in a process.
  NEW FINAL = cfg_final4 (run final4; delivered file run final_r3): 89/63/146; vs final3 -6 +- 6.9 (@138 -7.4 +- 4.5);
  vs round 2 +7 +- 13.5 (@138 +2.8 +- 10.1); held out (order-dependent sim) 315 vs 327: -12 +- 7.8, @138 -12.8 +- 4.2;
  cam_20_0 -20 +- 8.7; therm_rank -25 +- 10.4; random anchors 342 vs no law 329 (test: 335); person of f0043 answered
  again (9.65; P(pattern) 0.958). Suites running: work/r3/final/suite{1,2,3}.sh (tables *_final4*, *_final_r3*).
  Report parts in work/r3/report/part_{0,A,B,C,D1,D2,E,F}.md (assemble script still to write); needs the new numbers.
- SECOND CHANGE AFTER THE INSTRUMENTS (2026-11-29 ~02:15): R8 (object at its best visible member) REMOVED. After the
  registration it earned nothing on dev (founder: -5 +- 3.3 against it with the chain re-estimated, run pl_founder
  90/61/142) and the implants showed harm: thermal-only AT discs at 32 clutter sd found 0.56 with R8, 0.77 at the
  founder (round 2: 0.76); a weak visible clutter peak inside the object's extent moved the answer off the disc.
  'vlink' (visible member only if linked) is in between (0.68; dev -1 +- 1.6). cover_100 ladder: position step
  AT +12 +- 4.7. FINAL = cfg_final5 (= cfg_pl_founder; run final5; delivered file run final_r3): 90/61/142.
  Superseded operators: work/r3/final/superseded/{test5,visible}/ ; their runs r3_test5, r3_visible; tables *_final3*,
  *_r3_test5*, *_final4*, *_r3_visible*. Suites relaunched (suite1-3.sh) for final5: tables *_final5*, *_final_r3*.
  Other findings on the visible-placement operator (final4), expected to carry over, to re-read on final5:
  therm_q16 86/53/230 (round 2: 91/57/150): 63 answers on no box in f0193, f0195, f0196 (thermal-only dots answered:
  the price of visible silence is 2.9 nats, was 6.4); cover_100 ladder: exponential prior AT +91 +- 19.5, registration
  AT +14 +- 4.7 (visible answers are clutter when the mines are covered); Gamma prior few-mine 26/20/168 vs exp 32/31/98.
  Decision kept: exponential prior (trade stated in the report). Report parts need all final numbers again.
- ROUND 3 CLOSED (2026-11-29). Delivered: operators/final/{model.py,operator.py} (self-contained; = work/r3/final/op/;
  cfg_final5; 1.8 s per frame, 0.37 GB; order-independent) and reports/FINAL_REPORT.md (14,977 words by wc -w),
  assembled by work/r3/report/assemble.py from part_{0,A,B,C,D1,D2,E,F}.md with the values of fills.py.
  reports/FINAL_REPORT_round2.md = the round-2 report (regenerated from work/r2/report); reports/HISTORY.md has the
  round-3 section. Final operator: 90/61/142 (round 2: 91/62/138): +2 +- 12.8, @138 +0.8 +- 10.0 (indistinguishable);
  objects calibrated (0.49 -> 0.51, 0.70 -> 0.77); held out 91/68/151 (+17 +- 8.3); harness/instruments in
  work/r2/tables/tests_final_r3.md, work/r3/tables/{harness_pairs,instr,ladder_instr,cfg_on_sets,gate_tests}*.
  Three assemblies were made in this round (test5 -> visible -> final); the two changes after the first came from the
  instruments (ladder_instr on cam_20_0/therm_rank/cover_100; implants). Known weaknesses stated in the report: prior
  with mode at zero (few/weak mines; cover_100 AT +91 +- 19.5), therm_q16 (226 answers on no box), person of f0043
  answered again, held-out optimism 17, statistics unchanged (seven statements built, none adopted).
  If a further round comes: read reports/REVIEW_*_3*.md first; candidates the evidence left closest: R4 (model R
  weights; refused on JPEG-40), R11 (two illuminants; refused on +36 answers on no box), a Bayes switch for the prior
  on the number of mines (field vs empty), a law for level-set persistence (border mines), simpler spacing laws
  (they carry the held-out cost).

# ROUND 4 (opened 2026-11-29 by the reviews of round 3)
- Reviews read in full: reports/REVIEW_{M,E,P,S}_3.md; organiser run organiser_runs/round_3/ = 90/61/142, longest 4.6 s.
- Rebuttal written: reports/RESPONSE_3.md (nothing built; four claims checked on our files:
  work/r4/checks/response3_checks.py -> response3_checks.txt). Waiting for the referees' replies before building.
- Main concessions: (1) object posterior calibrated on average, NOT by size (at 0.5: bands 0/1 0.69/0.70, bands 2/3
  0.21/0.10); (2) decision rule applied one way and used as a veto over ~20 instruments; (3) summary leaned (mine-free
  morning 79 -> 123; held out +10 +- 13); (4) exponential prior is a convention, data reject its shape by 96 nats,
  every frame has a box; (5) pass count of the object law set by the count; (6) Beta priors: "mean" is a mode AGAIN
  (hyper._moments); (7) priors of a = estimator noise + 3 sessions; (8) other sensor read in own band only (95 of 151
  misses have thermal exactly 0); (9) M1 states model R, operator computes min(w,5); R4 stress rows were on 73 frames;
  (10) superseded-assembly numbers quoted; (11) four round-2 debts undone (ln rho spread R6e, R9 over-size answers,
  R4 all-frame rows, R1b dot + per-session); (12) half the misses are lost at the cut (S, P): "out of reach" statement.
- COMMITMENTS Q0-Q12 (RESPONSE_3 section 3), each with own evidence + ONE named instrument + count at threshold and
  at the matched point (now misses at 142 answers on no box):
  Q0 debts of round 3; Q1 rule amended and applied to round-3 adoptions; Q2 object posterior by size (table by band,
  size-conditional null, fixed point, mu integrated; instrument: mine-free composites); Q3 number of mines (exp /
  field law | at least one / + empty share eps, mu integrated; instrument: few-mine composites + dev frames <= 3
  boxes; strong discs in empty frames); Q4 two-band reading (noon:15, noon AP; instrument: therm_q16); Q5 one thermal
  scalar for grey and palette displays (arclen row must equal dev); Q6 spacing law (P1 from the law itself, joint ML
  fit, drop 2nd component of unanswered law, fixed point of anchors and P1, anchor tests over 20 draws + clustered
  clutter + flowers, second distance measured -> joint law only if AUC >= 0.7); Q7 January numbers (priors over
  sessions without estimator noise, Beta stated by mode and mean, c from delivered objects = 2.96, tail shapes
  re-estimated and re-judged); Q8 model R decided (5 visible stress rows on 217 frames, eps/kappa on compressed
  frames; adopt with exposure or out of M1); Q9 "many alike" (S's flower implants as standing instrument; one trial
  of kinds: >= 5 objects of one band with agreeing whitened colour, share of mines read from the pattern, weighted
  out of list laws); Q10 ring may leave the frame (normalised arc, no reflected border; border misses, seam answers);
  Q11 instruments (camera rendering in camera's order + display regime, per-channel gain row, strong discs in empty
  frames, best-cut floor vs boxes and mines); Q12 report (section 0 row by row, out-of-reach statement, 32 near
  misses, M3 and May forecast by session, corrections).
- Declined: similarity registration (S's evidence), generator of May from bodies (P D1), frame-level cut and local
  colour metric (P D2/D4), another cold-body build, list per band, JPEG lattice term, height-dependent mean, shifted
  threshold.
- Order: Q0, Q1, Q11, then Q3, Q2, Q7, Q6, then Q5, Q4, Q10, Q8, Q9; harness + instruments on a candidate final
  operator BEFORE writing the report.
