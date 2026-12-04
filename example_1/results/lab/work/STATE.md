# LAB STATE (update as work proceeds)
- 2026-11-21 start. Literature agent launched -> reports/literature.md
- Scripts in work/scripts, figures in work/fig.
- Data facts: 38 women; 19 positive (w01,02,03,07,08,09,11,14,15,17,18,19,21,23,25(2 regions),27,28,31,34(MLO only));
  pixel 0.07 (most) or 0.065238 mm; shapes 4096x3328 or 3328x2560; regions = circles 8-24 mm diam.
## Plan
1. noise model, calc detector (morphological), 2. group model, 3. suspicion model (form, distribution, time, two views), 4. report.
## 2026-11-21 (after context reset 1)
- Detector v1 = work/lab/det1,det2,det3 (octave DoG z / level-conditional sigma, flank top-hat, rho ridge penalty); candidates cached work/cand3.
  Verdict: bright irregular calcs score low (w02,w03,w11,w21), fibre beads high; clustering baseline base1.py poor (9/39 missed,175 false).
- Direction 2: anamorphosis J=Phi(G1*I) (Phi=int dg/sigma(g)), diameter-opening top-hat T_L (proto9.py, proto10.py view). 45 s per L per image.
  On clean w13 CC_prior: top T objects are soft blobs + fibre crossings (T up to 18) -> T alone not selective; need sharpness (contrast/size) + ridge term.
- evaluation: work/lab/evalreg.py ; tables: work/lab/tab.py

## 2026-11-21 (after context reset 2) — detector v3 "grains" + a-contrario baseline
- Code: work/lab/attr.py (numba union-find: diam_open, area_open, dynamics), det5.py (grains), score.py (a-contrario S per grain,
  cells oct x T8/T15/T30, tail fitted per image), group.py (binomial a-contrario discs; greedy regions), tab3.py (load tables).
- Scripts: work/scripts/run_gr.py <w> (-> work/gr/<w>_<im>.npz), null4.py (-> work/gr_all.npy, gr_S.npy, gr_fits.npy),
  grp1.py (-> work/grp1.pkl), grp2.py (-> work/grp2.txt), viewo.py w im cy cx half out [smin].
- Numbers (null4.py): S>=0: 12.6 grains/img in clean women, stroke recall 0.686; S>=3: 1.8/img, 0.535.
- Group baseline (grp1.py): eps0: 4 targets missed/168 false regions, 0 women missed, 19 false women; eps3: 13/49, women missed w03,w11;
  eps10: 26/5.
- Weak targets: w03 MLO, w09 CC, w11 CC/MLO, w27 MLO, w08, w31 CC, w01 MLO, w18 MLO.
- Tried, not adopted: area-opening cells (no gain), T60 cell (no gain), components of T30>=h0 as objects (merge packed calcs).
- TODO: weak targets one by one; suspicion layers (two-view, temporal, local density, coarse/vascular); operator; report.

## 2026-11-21 (after context reset 3) — detector v4 (bodies) + groups with local null
- Code: work/lab/det6.py (grains + half-contrast bodies, hosts h0..h3), attr.py (+bodies), pipe.py (particles: score, octave merge, absorption),
  group2.py (a-contrario discs, NFA = Ntests*max(P_global, P_local(R=20mm)), radii 2..10 mm, thresholds -3..6), geom.py (nipple), tab4.py.
- Scripts: run_gr6.py (-> work/gr6/), build6.py (-> work/gr6_all.npy, gr6_S.npy), mask16.py (-> work/mask16/), grp6.py tag absorb local dmin
  (-> work/grp6_<tag>.pkl/.txt), tscores.py, flist.py, fsheet.py, temp1.py (temporal probe).
- Variants (missed of 39 / false recents / women missed / false women), eps = -log10 NFA threshold:
  A global null only: eps0 4/191; B +local null: eps0 4/57/0/12; C +zone dskin>=6mm: eps0 4/47/0/10, eps1 8/28/0/6;
  G (+same-octave non-leak host absorption): eps0 4/40/0/10, eps1 7/19/0/6, eps2 14/10/5/3;
  H (+coarser host with S_host>=S): eps0 5/32/0/10, eps1 10/13/2/4.
- Rejected: solidity (useless ~0.96), gray-contrast ratio host/grain (does not separate macro from cluster-in-blob), temporal rule (weak).
- Found: images have a blank header band (12 rows at 0.07 mm, 17 at 0.065, 6 for w21 priors) at top/bottom; field border != array border
  -> false strip regions (w34 MLO y=5 bar pattern, w35 MLO y=15). Fix = detect field, censor at field border (det7).
- TODO: field fix; finer radii/thresholds; macro decision; operator; report.

## 2026-11-21 (after context reset 4) — FINAL PIPELINE assembled in operators/final (morpho, detect, particles, groups, operator)
- Detector v5 = det6 + image field (dead header rows) -> cached grains work/gr7/ (run_gr7.py). Lab pipeline on cached grains: grp7.py
  (tag local same cross dzone null delta) -> work/grp7_<tag>.pkl, gr7_SA_<tag>.pkl. End-to-end: final_run.py w -> work/final_out/, final_eval.py.
- Decisions (all in operators/final): particles = merge + resolution criterion (dyn >= W/2) + absorption by a coarser host ONLY IF the host
  is itself a detected object (S_host >= ln 12, and >= S, non-leaking)  [cross='sig'; found by reading the w08 MLO miss: a tissue blob S=-2.2
  absorbed a real cluster]; size-class prior: coarse particles (oct 2-3) score S-3.45 (octpaint.py: paint says coarse weak particles are
  calcium 6.5x less often); groups: binomial global+local null, radii 1..8 (sqrt2), thresholds -3..12 step 1.5, zone 6 mm;
  REGION_THRESHOLD = log10(2) (NFA <= 1 per woman = 2 recent images); MC_THRESHOLD = ln 12.
- Numbers (grp7 txt files): K eps0 6/24/0/9; Ksig eps0 3/24/0/7; KsigD eps0 4/28/0/6, eps1 9/16/0/4, eps1.5 11/8/1/2; ablations work/ablate7.txt.
- Built, measured, NOT adopted: Cox/negative-binomial local null (disp1.py, disp2.py; KsigC eps0 10/14/1/4 = same curve as Ksig eps1);
  per-class clustering: fine particles c2~1.3 at r<=2 mm on priors, coarse ones hard-core (disp2_fine/coarse.txt).
- Errors read one by one (fview.py -> work/fig/fmiss*.png, ffalse*.png). Missed: w03 MLO (2 calcs in a mass, k=2), w11 MLO (faint),
  w18 CC (single new macro), w09 CC (3 coarse calcs, weak S). False groups by cause: texture/fibre crossings (w02 MLO, w17 MLO, w34 CC, w10 MLO,
  w05 CC, w26 CC, w09 CC), fragments of one macro/eggshell (w35 MLO, w38 CC x3, w18 MLO), vascular (w25 CC, w23 MLO, w12 CC, w28 CC),
  real unmarked groups (w31 MLO, w30 CC, w21 CC+MLO, w34 CC = counterpart of target, w14 MLO x2).
- TODO: final numbers (final_eval.txt after last run), calib7.txt, report reports/FINAL_REPORT.md, deliver.

## 2026-11-21 (after context reset 5) — TIME and TWO VIEWS adopted; operator final; writing the report
- operators/final: + temporal.py (nipple frame; stability rule TOL_T=15 mm: a recent group is stable = no answer when the prior of the same
  view holds within 15 mm a group scoring >= it), + views.py (a-contrario pairs, null = independent views, |nipple distance diff| <= TOL_V=20 mm,
  pair score a+b-log10 f), operator.answer (E_SINGLE=E_PAIR=0.5 per exam; final = max(a-log10(2/E_SINGLE), pair-log10(1/E_PAIR)); REGION_THRESHOLD=0).
- Scripts: time7.py (count-based temporal p; not adopted), time8.py (registration error of the nipple frame: 84 % within 15 mm),
  time9.py (Bayes factor stable/new; not adopted, weak), time10.py (stability rule on cache; D table), tv7.py (nipple distance across views),
  tv8.py (pairing on cache; answers(20,15) = the operator's rule), facts.py (-> facts.txt), mcstats.py (-> mcstats.txt), final_eval.py (compares with tv8).
- Numbers: KsigD single-view thr log10 2: 4 missed/22 false/0 women missed/6 false women (work/final_eval_KsigD.txt, final_out_KsigD/);
  + stability: 4/18/0/5 (final_eval_time.txt, final_out_time/); + pairing (cache tv8.txt): 4/18/0/4 (w10,w12,w30,w38). End-to-end run of the
  adopted operator: work/final_out/, final_run.log, final_eval.txt.
- TODO: read final_eval.txt, facts.txt, mcstats.txt; write reports/FINAL_REPORT.md; deliver. Then reviews/ -> one rebuttal, build every commitment.

## 2026-11-21 (after context reset 6/7) — MEMBER RULE, FISHER PAIRS, CONSTELLATION RULE; final run; report being written
- groups.members (MU_MAX=1): particles of a significant group (computed without the stability veto) are answered as calcifications down to
  the lowest threshold t >= s at which the background expected in the disc (estimated OUTSIDE the disc) is <= 1; mc score = max(S, ln12 - ln mu).
- views.pairs: Fisher-corrected NFA_pair = f tau (1 - ln tau) (product of p-values is not a p-value); decisions unchanged (tv8.txt; old tv8_nofisher.txt).
- temporal.constellation / temporal.old (RHO=1 mm, SD_S=3.9, Z_INC=1.645): a recent group whose k members are ALL matched one-to-one in the
  prior under one shift <= 15 mm (NFA_match <= 1) and whose scores have not increased (z < 1.645) is not an answer. Scripts: time11.py (first
  version, matching NOT one-to-one: wrong, kept as history; its part (1) gives the residuals -> rho), time12.py (history), time13.py (the rule on
  cache, sensitivity), time14.py (SD_S). Cache: 4 missed / 15 false / 0 / 3 false women (w10, w12, w38); removes w30 CC (+ its pair w30 MLO), w38 CC 0.67.
- Not adopted: KMIN=2 (grp7_K2, tv8_K2: no gain). Tiny strokes (<0.2 mm, 469 of 1330): nothing in the image under them (tiny1.py, tiny2.py).
  mcmiss.py: why strokes >= 0.3 mm are not answered. members.py, errors.py (errors one by one), readonly_test.txt.
- Archives: final_out_pair (no member rule), final_out_member (+ *_member.txt/log: member rule, no constellation rule: 4/18/0/4).
- Current work/final_out, final_run.log, final_eval.txt, mcstats.txt, members.txt, errors.txt = operator WITH constellation rule (run launched; check).
- TODO: check final_eval.txt agreement with cache (time13.answers); write reports/FINAL_REPORT.md; deliver; then reviews -> one rebuttal.

## 2026-11-21 (after context reset 8) — DELIVERED: reports/FINAL_REPORT.md + operators/final
- End-to-end run of the delivered operator (with constellation rule) confirmed: 4 missed / 15 false / 0 women missed / 3 false women
  (w10, w12, w38); agreement with cache (time13.answers) exact; time median 33 s max 62 s; memory max 1.18 GB (work/final_eval.txt).
- New small scripts: octpaint2.py (delta split-half 2.77-3.81), zonearea.py, nontarget.py (regions on the 19 women without targets:
  7 on 5 women without time rules, 3 on 3 delivered), tv8.py Ksig (no size-class shift: 5/17/1/5).
- Report written in parts work/report/00..90_*.md, concatenated into reports/FINAL_REPORT.md (14.4k words). To change the report: edit the
  part, re-concatenate.
- NEXT: referee reviews appear in reviews/ -> read in full -> ONE rebuttal (correct or contest each error; say what will be done for each
  proposal) -> build and measure every commitment -> report adopted or not. Own list of unbuilt remedies: report section 7
  (morphology of particles, rim filling, alignment test, mark-based group null, view transfer, affine registration, class-J sensitivity).

## 2026-11-21 (after context reset 9) — ROUND 1 REVIEWED, REBUTTAL WRITTEN (reports/RESPONSE_1.md)
- Organiser's run organiser_runs/round_1/: 4/15/0/3, bit-identical to work/final_out. Reviews read in full: reports/REVIEW_{M,E,P,S}_1.md;
  referees' scripts and results in reviews/ (M1/, E_*.py, P1_*.py, S_results/, S_fig/).
- Checks for the rebuttal: work/scripts/resp1.py -> work/resp1.txt (nipple of w21 MLO prior at y=1.4 mm = WRONG; w19 MLO at top border in both
  exams; 31 answers within 1 mm of the array border in 23 images; nine women with a prior region > 3; w09 CC region on the prior 0.71, none recent).
- Common diagnosis accepted: (1) no calcification OBJECT (maxima counted; fragments of rims; body that grows gives fewer points);
  (2) time compared on marks/scores, not calcium (frame unchecked; z-test null mis-centred, centre ~ +4 by selection; 11.9 not reported);
  (3) pairs match a place, many-to-one; (4) "texture" = named anatomy (axillary fold w10, retroareolar w09/w14, Cooper ligaments w02, septa w17)
  + border/fold artefacts; (5) NFA = ordering not count; operating point set by R, T0, B, KMIN, merge radius (class J).
- Withdrawn: alignment rejection, orientation signature, conditional grain null, half-height hole filling, tissue registration, "add an octave".
- Error descriptions corrected: w34 CC (2069,1566) = rim calcification (and pair-lifted); w10 MLO = axillary skin fold; w14 MLO = retroareolar scatter.
- COMMITMENTS K1-K24 (RESPONSE_1.md section 8) — each to be built and measured in round 2, reported adopted or not:
  K1 body (border-defined object, area/mass/edge width/rim); K2 one-object decision geometric, no cross-octave score contest; K3 delta replaced by
  edge width + contrast for calibre; K4 groups count objects; K5 benign single forms (rim, smooth round) give no members; K6 continuous b rule +
  border-trim stability test; K7 nipple frame validity test; K8 registration by matched bodies; K9 measurement of change at registered places
  (targets vs non-target calcium; null from reversed comparison) THEN time decision per object, stability by form; K10 single new/grown body class;
  K11 one-to-one pairing; K12 like-with-like pairs; K13 view transfer (bodies by invariants; cluster-scale statistic; read w34);
  K14 field border margin, unfilled mask (folds), border-touching bodies, named zones; K15 additive reference T^x (measurement);
  K16 group null on marks + nearest-neighbour tightness; K17 vessel and rod (mc yes, group no; not designed on w28); K18 calcification goal
  (size table, stratified reading sheets, 108 isolated tiny strokes, tiny-stroke explanation replaced); K19 score distributions, margins,
  prediction for 30+30, operating point, region/members one disc; K20 sensitivity (front-end class J first; ablations re-run; KsigD check);
  K21 derive R (K-function range on priors) and T0 (threshold stability), state B; K22 constants table (bootstrap intervals, choices, SUP,
  missing constants); K23 report corrections; K24 in-sample protocol (rules frozen in STATE.md from design material = priors, paint,
  women without targets, BEFORE running on recent images; odd/even report; leave-one-woman-out constants).
- Order: K20 front-end sweep, K14, K7, K11 first; then K1-K2; K9 measurement before any new time rule.
- NOT to do: add an octave; discard by size; reject by alignment; lower thresholds for tiny strokes; move a constant to a better-scoring value;
  enter rules read off the 38 women's error counts.
- NEXT: the referees reply to the rebuttal; then round 2 = build K1-K24, new report + operator.

## 2026-11-21 (after context reset 10) — ROUND 2 STARTS. Referees' replies read in full (reports/REVIEW_{M,E,P,S}_1_reply1.md)
Conditions the replies put on the commitments (all accepted; they bind round 2):
- M: K7 not sufficient: frame error on calcium w38 CC 1.1, w18 MLO 3.3, w12 CC 5.2, w28 CC 7.3, w31 MLO 24.1 (valid nipples, 13 deg rotation),
  w21 MLO 181 mm. K8 must allow rotation about the nipple; tolerance = measured error vs distance to nipple; test cases w31 MLO, w21 MLO.
  Six false regions are calcium already on the prior: w18 MLO, w38 CC, w21 MLO, w31 MLO, w12 CC (unchanged), w28 CC (increased).
  K21: R CANNOT be derived (g(r) on priors decays smoothly to ~30 mm; D(c,R) null returns to Poisson at R by construction; when m=k
  P_l=(r/R)^(2(k-1))) -> report this as the result, R stays class J with sensitivity + list of answers with m=k. T0: S independent of T0 under M4;
  plateau of b [3.5,5]; pooled tail SHAPE G from priors: S = -ln N - ln G((T-T0)/b). K6: b shrunk towards the cell's median over priors with
  weight tau^2/(tau^2+1.44^2/N). K9/K10: forward and reversed distributions side by side with n; null = forward change of non-target calcium.
  K13: band statistic also for bands opened by non-target candidates; tests counted over every band opened; warning case w25 MLO (1326,1172).
  K3: AUC by width class 8-24 px and on texture members; reported with K4,K5,K9 on/off. K15 may be reduced. State before computing what a
  derivation may return.
- E: (A) operating point (allowance split) set by a rule stated BEFORE running, from design material only (priors + women without targets);
  (B) the 26 strokes >= 1.5 mm also judged as ONE answer each; K3 with/without: coarse answers on unpainted women (w04,w06,w13,w29) and priors;
  (C) K14 lists every removed answer with score and on-paint status (w19 CC (995,3320) 22.1 on paint at array edge; w35 MLO (3315,3324);
  w21 MLO_prior (2512,8)); (D) member-rule promotions reported separately; (E) TOL_T, rho: mixture estimator (matched + chance) on residuals of
  matched bodies, tolerance = stated quantile of matched component; (F) design material EXCLUDES strokes inside target regions (387 of 1330);
  per rule: motivating/acceptance women and effect on the others; (G) the sentence "No referee found a number contradicted by its log" must not
  reappear; B derived or stated.
- P: benign growth exists: w38 CC (1676,2669)<->prior (1810,2516) 2.30 vs 1.19 mm2; MLO (2143,2343)<->(2193,2343) -> K10 class = "new or grown
  AND not benign form"; w38 body must NOT answer. Rim under w38 CC false region: filled outline must give equal areas (K1 test). w31 MLO old:
  recent (668,2477) <-> prior (918,2822), nipple distances 117.4 vs 117.1, 12 deg rotation -> band of nipple distance + identity by form/size.
  Frame residual on matched bodies median 2.8 mm; rho=1 mm cannot be exact; fine clusters compared as a whole in a disc placed to 2-3 mm.
  Landmarks: 17 of 38 women in >= 1 view. Pairs: 19 of 35 painted non-target groups have a partner (all on calcium); 4 of 16 unpainted (0 on calcium).
- S: w34 CC (1765,1645) IS the lesion's CC view (one body -> three/four in both views): counted false, NOT designed against (with w28 CC);
  positive case for K12; K9 must count objects. w34 rim (CC (2069,1566), MLO (2918,1594), CC prior (1712,1472), MLO prior ~(2595,1508)) =
  negative case for K5/K12. Frame residuals 8-14 mm (CC) even after common shift -> identity by form. Unpainted answers: ~half calcium near edge.
Plan of round 2 (order): [A] K14, K7, K11 (defects, no model change) -> [B] K1-K2 body + K4, K5, K17 form -> [C] K8, K9 measurement, K10, K12, K13
-> [D] K3, K6, K15, K16, K21 -> [E] K19 operating-point rule, K20 sweep, K22, K18 -> [F] final run, K23/K24 report.
Protocol (K24, E's F): design material = priors, women without targets, strokes OUTSIDE target regions. Each rule gets an entry below, with time
stamp, BEFORE it is run on the recent images of women with targets: what it computes, constants and their source, women that motivated it,
acceptance cases. Rules are entered whatever they score.

## 2026-11-21 18:51 — stage [A] rule entries (written while the ladder A1–A6 runs; no A1–A6 result seen yet; A0 seen: reproduces 4/15/0/3/34)
Files: operators/r2/ (working copy), grain caches work/r2/gr_k14{,_0,_f,_fs}, runs work/r2/out_A*, evaluations work/r2/eval_A*.txt.
Ladder: A0 = round-1 front end, old nipple, many-to-one (sanity) | A1 = fine mask | A2 = + clipped border sets | A3 = + ATTACH | A4 = A3 + new nipple
| A5 = A4 + one-to-one (full stage A) | A6 = round-1 front end + new nipple + one-to-one.
- RULE K14a (fine mask): breast = largest component of {5x5 mean > air+40}, holes < 1 mm2 filled. Constants: 5 px (skin line resolution, class J),
  HOLE 1 mm2 (J). Source: the fold answers seen on the images (w10 MLO (636,2380), w25 MLO prior (88,1212), nipple w36 MLO (2272,1308)) are
  2.2–3.5 mm from true air but 4.8–6.8 mm inside the round-1 mask. Motivating women: w10, w25, w36 (E's review §3b). Acceptance: those three
  answers disappear; no painted answer lost.
- RULE K14b (clipped border sets): connected sets of pixels >= L_SAT = 4000 touching the field border with bounding box >= 5 mm are not breast.
  Source: the 31 border answers (k14_list.py), 29 on the edge of the thorax band. Motivating: the 23 images of that list. Acceptance: listed
  answers removed; w19 CC (995,3320) (on paint) kept or explained.
- RULE K14c (ATTACH): the rim of the excluded band = BIG in the thin top-hat: a grain continuing into the band has no dynamics.
  Source: same list. No constant.
- RULE K7 (nipple by prominence of the depth profile): temporal.nipple; validity = prominence. Motivating: w21 MLO prior, w19 MLO, w13 MLO prior
  (S's review, k7_nipple.py). Seen on the four sheets k7_nipple_{0..3}.png: all 152 estimates at the apex of the breast.
- RULE K11 (one-to-one pairs, greedy by decreasing pair score). Motivating: M's harness (4/14/0/3/33). No constant.
## body study started (K1): operators/r2/body.py (chain, rings, sharpest), work/scripts/k1_lib.py, k1_explore.py, k1_stat.py -> work/r2/k1_stat/
First look (w38 priors, design material): painted coarse bodies have G* 10–25 noise units/px with e = h/G* ~ 3.0–3.8 px; bodies of unpainted
grains G* median 2.2 (q90 3.3) at every area.

## 2026-11-21 19:18 — stage [A] measured (work/r2/eval_A{0..6}.txt, work/r2/k14_measure.txt)
| run | what | missed/false/women missed/false women/priors |
| A0 | round-1 front end, old nipple, many-to-one | 4/15/0/3/34 (= delivered) |
| A1 | + fine mask | 4/15/0/2 (w12,w38)/35 |
| A2 | + clipped border sets | 4/15/0/3/35 |
| A3 | + ATTACH (= K14) | 4/16/0/3/33 |
| A4 | + nipple by prominence (K7) | 4/16/0/3/34 |
| A5 | + one-to-one (K11) = stage A | 4/16/0/3/33 |
| A6 | round-1 front end + K7 + K11 | 4/15/0/3/34 (M's harness for K11 alone: 4/14/0/3/33) |
- K14 does what it was built for: fold apex w10 MLO (636,2380), w25 MLO_prior (88,1212) gone; 24 of 31 border answers gone; painted/real border
  specks kept (w19 CC (995,3320), w35 MLO (3315,3324), w21 MLO_prior (2512,8)); nipple answer w36 MLO (2272,1308) remains (needs a zone "nipple").
- SURPRISE, explained: the fine mask moves ~250 answers that are nowhere near the border (A1 vs A0: 142 removed, 103 added). Cause: the crop was
  aligned on the mask's bounding box, so the 2x2 block phase of octaves 1-3 changed with the mask. Marginal coarse answers depend on the phase.
  Remedy built: detect.ABS_GRID (pyramid aligned on multiples of 16 of the field). This is K6's "trim" instability at its source.
- K11 (A5 vs A4): w34 CC pair-raised regions fall (2069,1566) 2.80 -> 0.02; w25 CC (2112,1230) 6.11 -> 3.14 appears as false in A3+: it existed in
  round 1 and was suppressed by a time rule through a prior group 25 mm away; frame changed -> stage C. w21 MLO (3062,1313) stays false with the
  right nipple -> stage C (rotation).
- K20 front-end sweep on the delivered operator: handed to a helper (frozen copy work/r2/sweep/op; result work/r2/sweep/K20_frontend.md).

## 2026-11-21 19:18 — RULE ENTRY, object stage [B] (K1, K2, K3, K4) — written before any run of the operator with objects on recent images
Design material used: priors of w38/w18 (looked at), stroke statistics of k1_look.py over the 38 women's strokes (painted strokes; the 387
strokes inside target regions on recent images are excluded in k1_look.py), the four unpainted women.
- BODY (K1). Chain of a seed = nested components of {J >= t} (octave 0) containing it. Ring sharpness G = dt (pi/4) L / dA (coarea: harmonic mean
  of |grad J| along the level line; pi/4 = Crofton factor of the 4-neighbour perimeter). Body = level set at the sharpest ring; G* its sharpness.
  Constants: ring thickness max(2, L/2) px of area (~0.64 px: one sample of the edge; J), largest body 5 mm (largest painted stroke; T),
  half-maximum for the edge run (C).
- EXISTENCE. Null of G* fitted on the image's own chains: exponential tail above G0 = 3.0 (q90 of noise chains, k1_look; S is independent of G0
  under an exponential tail; sensitivity to be measured), N chains above G0, b = median excess / ln 2. S_G = (G*-G0)/b - ln N; body exists
  iff S_G >= 0 (at most one chain as sharp expected in the image). No constant beyond G0.
- ONE OR SEVERAL (K2). Geometry only: bodies taken by decreasing G*; a seed inside an accepted body belongs to it; a chain stops at an accepted
  body. Grains not in a body: one object per seed (brightest pixel within the grain's own pixel), if resolved (dyn >= W/2). No cross-octave merge
  by score, no absorption by a coarser host.
- COARSE (K3). Grains of octaves 2-3 are seeds only: a coarse object must be a body (sharp border). delta = 3.45 is removed. Families of tests:
  octaves 0-1 x 3 lengths + sharpness = 7 -> mc threshold ln 7 (by the count, not chosen). Variant "without" (particles.COARSE='delta'): coarse
  grains not in a body stay objects with S - 3.45, 13 families.
- GROUPS (K4) count objects (the table of objects replaces the particles; nothing else changes in groups/time/views at this step).
- Motivating: w18, w38 (P's inventories), E's 26 strokes >= 1.5 mm, S's fragment regions, M's w18 flips. Acceptance (reported whatever the
  result): P's inventories; found fraction >= 1 mm; E's 26 strokes as one answer each; w27 MLO several objects; the triples recounted;
  must not lose the targets found in A5. Expected before running: fewer coarse answers away from paint, fragment regions (w38 CC, w12 CC,
  w18 MLO) lose members; risk: targets made of coarse soft grains (w09 CC?) lose members too.

## 2026-11-21 19:50 — B1 measured (work/r2/eval_B1.txt, work/r2/k1_objects_b1.txt; cache work/r2/gr_b1, run work/r2/out_B1)
B1 = stage A + objects (bodies + fine grains, coarse grains seeds only, ln 7): **6 missed / 20 false / 1 woman missed (w18) / 4 false women
(w10, w12, w32, w38) / 40 on priors**. Worse than A5 on the counts; reading of each change:
- w18 (CC, MLO missed; woman missed): the target is ONE body. Round 1 answered it on MLO only because one body counted as several fragments
  (M §2). With objects it can only be answered by a single-body rule (K10). Expected, not a surprise.
- w38 CC (1855,2886) 6.11 / MLO (2742,2298) 6.11 false: eggshell (rim) calcifications. A bright crescent + rim fragments = 3 bodies + free grains
  inside -> "group". Sheet k1_sheet_w38_CC_recent: crescent G 8.6 (area ~236 px), outer rings 5.4, 5.1 (353-506 px), 4.1 (695-784), gmin 6.8.
- w18 MLO_prior ring (2328,2904) split in 5 bodies (G 8-12) although its outer contour is significant (8.8 at 429-626 px, gmin 6.4): greedy
  "sharpest first + stop at bodies" forbids the whole disc. => the object stage lacks "one object = everything inside one sharp outer border".
- w08 CC lost (was (2804,1209) 2.96): to be looked at. New false: w02 CC, w10 MLO (2276,2115), w23 CC, w32 CC, w25 MLO: to be looked at.
- Strokes (k1_objects, objects alone, no member promotion), found fraction new | delivered: 0.2-0.3 mm .12|.18; 0.3-0.5 .45|.53; 0.5-0.7 .52|.56;
  0.7-1.0 .63|.61; 1.0-1.5 .75|.70; 1.5-2.5 .90|.81; >=2.5 1.00|.86. Of E's 26 unanswered strokes >= 1.5 mm, 14 now answered, each by exactly
  one answer. Strokes >= 1.5 mm (158): one answer 120, several 23, none 15. Answers away from paint per image (bodies|fine|delivered):
  unpainted women 1.1|1.7|2.4; priors 2.9|2.1|5.6; recent 3.0|1.8|5.6.
- Ring thickness (work/scripts/k1_ringw.py -> work/r2/k1_ringw.txt): sharpness over 1, 2, 3, 4 adjacent rings gives 39, 40, 39, 41 of 62 strokes
  >= 0.3 mm with a body, similar numbers away from paint: no gain, single rings kept (measured, not adopted).
- K20 front-end sweep: the helper ended, its script work/scripts/k20_all.sh still runs (8 min per variant); table by work/scripts/k20_tab.py.

## 2026-11-21 19:50 — RULE ENTRY, K2 extent ("one object = everything not resolved inside one sharp outer border") — before any run on recent images
Source: the sheets of w18 MLO_prior (ring in 5 fragments) and w38 (eggshells in 3 bodies), P's inventory (areas over four images), M §2.
- EXTENT of a body: continue its chain (not stopped at other bodies) beyond its own edge; the extent is the set at the OUTERMOST ring that is still
  an edge: G >= g2 = G0 + b ln+(nb p0), nb = number of bodies of the image, p0 = N/n = share of the image's chains above G0. Derivation: under the
  null "beyond its edge a body stands on background", the rest of its chain is a background chain, whose sharpest ring exceeds g with
  probability p0 exp(-(g-G0)/b); nb bodies are tested -> at most one false extent per image. No new constant.
- UNRESOLVED: a maximum inside the extent (seed of another body, or a seed held by no body) is part of the object when the dip between it and
  the object's top stays above the half height of the lower of the two over the base of the extent (same half-height criterion as the grains,
  the base now being the extent's own border instead of the thin top-hat's). Bodies in decreasing order of their top.
- An object = a main body + the bodies and seeds unresolved from it inside its extent; its area = filled extent; its score = max S_G of its bodies,
  max S_thin of its grains. Clusters on a soft pedestal stay several objects: (a) the pedestal's border is not an edge, (b) if it is, the
  members are resolved (dips below half height).
- Motivating: w18 MLO_prior ring, w38 CC/MLO eggshells. Acceptance (reported whatever the result): w18 MLO_prior ring one object; w38 eggshells
  one object each and P's areas stable over four images; w27 MLO and w23 MLO (1841,2095) remain several objects; the 12 leaking target regions
  keep their members; strokes >= 1.5 mm with several answers decrease from 23 without the "none" increasing.
- Expected before running: g2 ~ 3-4.5 (nb p0 ~ 1-20), so extents are frequent; risk: calcifications on a sharp-edged dense pedestal (vessel wall,
  skin fold) get a large extent — harmless unless unresolved members merge (they merge only when the dips are shallow).

## 2026-11-21 20:15 — B2 measured (extent at the hierarchical bar g2): work/r2/eval_B2.txt, k1_objects_b2.txt, k9_measure_b2.txt, k9_size_b2.txt, k5_list_b2.txt
- B2 = B1 + extent (g2 = G0 + b ln+(nb p0)) + unresolved merge: **8 missed / 13 false / 1 woman missed (w18) / 4 false women / 28 on priors**.
  New misses: w01 MLO (the lobulated body is now ONE object: a single new body -> K10), w15 MLO (the central bar of the cluster, painted as one
  stroke, is one object; the other dabs are faint -> K13 or nothing). False removed: w10 MLO (2276,2115), w21 MLO, w23 CC, w25 CC, w31 MLO,
  w34 CC (2069,1566), w38 MLO. Strokes >= 1.5 mm: one answer 134 (B1 120), several 9 (23), none 15 (15). Acceptance: w18 MLO_prior ring is one
  object (5 bodies); w38 eggshells are NOT unified (their fragments are resolved by the half-height rule; CC (1855,2886) still answers, 0.40).
- K5 rim form, thin-shell model (body.hollow: rho = centre over weakest rim above base <= 1/2 <=> wall < 2R/5, then hollow >= 0.36 of the area):
  0 shells among 509 objects >= 0.5 mm2 (k5_list_b2.txt). The eggshells of the data have incomplete rims (rho 0.41-0.75, phi <= 0.13).
  Built, measured, recognises nothing: NOT adopted as a rule. The eggshells stay several bodies; left to the time comparison (they are in the priors).
- K9 measurement (k9_measure.py): rotation about the nipple + shift matching the most answers within 2 mm, against the same search on the 37 other
  women's priors: 18 of 76 image pairs register beyond every other woman (m = 3..10); residual of the 95 matched pairs: median 0.96, q90 1.64 mm;
  shifts of the registered pairs 1.6-18 mm (median ~5.5), rotations up to 15 deg (w14 CC), 7 deg (w34 MLO, w38 CC). The other 58 pairs have too few
  common answers to register (m <= 2).
- SURPRISE (k9_size.py): the size of a matched body is NOT stable between exams by any single contour: ln(recent/prior) spread (1.4826 MAD)
  0.60 body / 0.40 extent / 0.52 mass over 70 pairs; bodies >= 1 mm2: 0.19 / 0.22 / 0.28 but q90 of |ln ratio| 1.4-1.5. Cause seen in the list:
  an object has nested sharp contours (core, outer border, pedestal) and which one is "the sharpest"/"the outermost above g2" changes between
  exams (w38 CC body 3.24|3.22 but extent 4.41|18.0; w17 CC body 11.8|2.0). The hierarchical bar g2 is too weak: bodies stand on pedestals more
  often than background chains do. Consequences: (1) extent bar -> gmin (the extent must itself be a body), cache b3; (2) "grown" cannot be tested
  on one body with this spread: K10 will be "new", growth measured and reported.
- RULE ENTRY (20:15): EXTENT = 1 (bar gmin). Same motivating/acceptance list as the 19:50 entry.

## 2026-11-21 20:50 — B3 measured (EXTENT = 1); K8/K9/K10 measured before any rule
- **B3** (work/r2/out_B3, eval_B3.txt): **7 missed / 17 false / 1 woman missed (w18) / 4 false women (w10, w12, w32, w38) / 33 on priors**.
  Missed: w01 MLO, w03 MLO, w08 CC, w09 CC, w11 MLO, w18 CC, w18 MLO. Strokes found <0.3: 16/518, 0.3-1: 338/536, 1-1.5: 91/118, >=1.5: 148/158.
- The 17 false regions read one by one on recent/prior pair sheets (k10_pair.py):
  (a) OLD under a proper matching: w25 CC (4/4 members at a prior place), w38 CC and MLO (eggshell: 3 fragments <-> one prior ring), w12 CC
      (vascular track in the prior), w25 MLO (2 new of ~5, next to the target region), w34 CC (2069,1566) rim;
  (b) groups of sub-threshold dots at fibre crossings / pectoral edge / skin: w02 CC, w02 MLO (place outside the prior field), w10 MLO,
      w17 MLO, w32 CC, w34 CC (2877,1635) -> K16 / K14;
  (c) calcifications not outlined: w14 MLO x2 (painted; prior blurred, pair not registered), w23 CC (vascular chain, new), w28 CC and
      w34 CC (1767,1648) (NOT designed against, S).
- **K8 registration** (temporal.register, k10_measure.py): rotation about the nipple (|a| <= 20 deg) + shift (<= 15 mm per coordinate) maximising
  the recent landmarks with a prior landmark within RES = 2 mm; NFA_reg = N_T P(Bin(n_r, p) >= m), p = 1 - exp(-n_q pi RES^2 / area).
  With raw objects the NFA is INVALID (clusters: 40 % of other-women pairs at NFA <= 1). Landmarks thinned to a hard core (by decreasing S,
  none within 2 RES of a kept one; three levels S >= ln 7, 0, -1.5; NFA x 3): NFA <= 1: 32 of 76 same-woman pairs, 10.3 % of the 2812
  other-women pairs; <= 0.1: 18, 2.2 %; <= 0.01: 12, 0.46 %; <= 0.001: 9, 0.14 %. T_MAX 20 or 30: 33/32 at eps 1 (no gain; kept 15).
  NOTE: at eps = 1 the measured false rate is 0.10, not "<= 1 false registration in all": the NFA bound holds per pair (expected number of
  chance registrations per pair <= eps is conservative x 4-10 at small eps but 10 % of unrelated pairs pass eps = 1).
- Place of an object = centre of the extent of its main body (the seed moves by the body's diameter between exams: w18 MLO disc); counterpart:
  |P_i - P_j| - max(r_i, r_j) <= RES.
- **K9 repetition** (k10_tab.py, k10_resid.py, k9_q.py; registered pairs): answers without counterpart (S >= -3): forward outside target regions
  105/230 (0.46), in target regions 64/101 (0.63), reversed 159/300 (0.53); unregistered frames 0.89/0.84/0.85. At NFA <= 0.001: painted outside
  regions 8/45 (0.18), unpainted 21/39 (0.54). Reversed not-refound rate q by score class [-3, ln 7): 0.836 (n 2362); [ln 7, 8): 0.592 (179);
  [8, 15): 0.574 (68); >= 15: 0.264 (53); at NFA <= 0.01: 0.788, 0.521, 0.500, 0.139. Painted answers after registration: found within
  1/2/4/5/10 mm 0.40/0.69/0.82/0.84/0.96 (chance 0.01/0.02/0.08/0.13/0.41); unpainted 0.16/0.36/0.47/0.52/0.75.
  FINDING: what is not calcium repeats half as often as calcium; a rigid displacement leaves ~20 % of painted answers unmatched at 2 mm; a weak
  answer of one exam is absent from the other more often than not (q ~ 0.55 below S = 15) -> "new" is not testable on weak objects one by one.
- **K10 false-alarm rate, measured first** (k10_like.py, k10_new.py): NEW = nothing at its place AND no like body (area within factor 3, S >= -3)
  within T_MAX, place inside the prior breast. Bodies >= 1 mm2 at NFA_reg <= 0.01: forward outside target regions 0/32, reversed 1/34; the only
  large NEW body forward is w18 MLO (2005,2211) 9.09 mm2 (the target). At 0.01 < NFA <= 1: 8/23 false "new" (w35, w08, w33: residual displacement
  ~6 mm or false registration). Bodies < 1 mm2: 10/52 at NFA <= 0.01. w18 CC (1432,2055) 7.96 mm2 is new by place but a like-sized benign body
  lies within 15 mm; w01 MLO is not registered (NFA 11.9).

## 2026-11-21 21:00 — RULE ENTRIES, stage C (entered before any run of these rules on the recent images)
- **K5, second form (lucent-centred body)**: seen on the K10 pair sheets of w18: a ring of ~2 mm with a dark centre is NEW in both views of the
  recent exam, painted, and NOT outlined; the outlined body is the C-shaped / lobulated one. The thin-shell model of the first form (phi >= 0.36)
  is wrong for these rings (thick wall: phi 0.12-0.13, rho 0.07-0.14). Definition without a constant: the centroid of the filled extent lies in a
  hole of the half-height set {J >= (base + top)/2} (body.hollow -> column lc). Measured BEFORE use (k5_lucent.py, k5_lucent_tab.py): 11 of 325
  objects >= 0.5 mm2 (w18 x6, w10, w25, w33, w37, w38), 0 of the 40 in target regions. Used only in K10 (a new lucent-centred body is not an
  answer); not used on group members. Variant L1 (centroid in the hollow at half depth, rho <= 1/2): 8 objects, 0 in target regions; not used.
- **K9 registered group rule** (temporal.Pair.unchanged; pairs with NFA_reg <= 1): a recent group (disc about its centroid holding its members,
  threshold s) is NOT an answer when (a) it was there: P_e = P(PoissonBin(p_i) >= n_old) <= 0.01, n_old = members at a place occupied by a prior
  trace (S >= -3), p_i = 1 - exp(-lam pi (RES + r_i)^2), lam = max(global, local within 20 mm) density of prior traces; and (b) it shows no more
  new objects than lost ones: P_c = P(Bin(n_new + n_gone, pi) >= n_new) > 1/2, n_gone = prior objects (S >= s) of the disc with no recent trace,
  pi = share of recent among the unmatched objects (S >= s) of the rest of the pair (the pair's own imbalance). No score-increase test in this
  rule (score spread between exams 6.2-6.9, k10_measure: no power; technique confound). Round-1 rules stable/old stay (local, unregistered).
  Constants: ALPHA_E = 0.01 (allowance, stated; sweep in K20), 1/2 = even-odds decision, tie to "changed".
  Motivating: w25 CC (2112,1230), w38 CC/MLO eggshell, w12 CC track. Acceptance (reported whatever the result): must still answer w15, w14, w17,
  w09 MLO, w11, w25 target regions; expected not to dismiss w25 MLO (2534,1151) (2 new of ~5).
- **K10 single new body** (temporal.Pair.new_bodies; pairs with NFA_reg <= 0.01): an answer (S >= ln 7) with a body >= 1 mm2 whose place is in
  the prior breast, (i) no trace at its place, (ii) no like body (area within factor 3) within 15 mm in the prior, not counting those at the
  place of another recent like body (one body is not two, K11), (iii) not lucent-centred. Region score = -log10(n_tested Q_NEW / (E_NEW/2)),
  Q_NEW = (1 + 1/2)/(64 + 1) (false-new rate measured: reversed 1/34 with the one-to-one clause, forward outside target regions 0/30 not counting
  the w18 ring, which is truly new), E_NEW = 0.5 per exam (a third family of tests; E_SINGLE, E_PAIR unchanged). No region within 15 mm of an
  answered group. Growth is not tested (k9_size: the area of one body between exams is not stable).
  Motivating: w18 (the missed woman). Acceptance: w18 CC and MLO answer at the lobulated body; the rings do not; no K10 answer elsewhere
  expected (0/30); P's benign growth w38 CC (1676,2669) must not answer (pair NFA to be reported).
- Run: C1 = B3 + these (operators/r2, cache b3 patched with lc by k5_patch.py). Ablations: operator.REGISTERED=False, operator.NEW_BODY=False.

## 2026-11-21 21:07 — C1 measured; revision of the registered rule ENTERED before run C2
- **C1** (eval_C1.txt, k9_log_C1.txt): **8 missed / 13 false / 1 woman missed (w03) / 2 false women (w10, w32) / 33 on priors**.
  K10: w18 CC (1437,2046) and MLO (1980,2208) answer (score 0.13 each, 8 bodies tested), the rings do not; no other K10 region (w25 MLO new body
  1.19 mm2 lies in an answered target group). Acceptance of K10 met. w38 CC (1676,2669): no answer.
  K9 registered rule (place occupied, many-to-one): 24 groups reached it; dismissed 4 of 10 outside target regions (w12 CC, w25 CC (2112,1230),
  w38 CC, w38 MLO: the four motivating ones) and 3 of 14 in target regions: w03 CC (k 6, old 5, new 1, gone 0, pi 0.51 -> P_c 0.51), w15 MLO
  (13/13 old), w17 MLO (7/7 old). ACCEPTANCE FAILED (w15, w17; w03 woman lost).
- Read on the pair sheets: w15 MLO: a linear (duct) cluster, present and painted in the prior, a bright bar with fewer resolved objects; in the
  recent exam more separate objects. Cause of the failure: "place occupied" is many-to-one: inside a dense cluster every new member lies within
  2 mm of some prior member, so nothing can be new. w17 MLO: the group of the operator there is the large benign bodies (12 mm2) lying inside a
  wide outlined region; the fainter blobs beside them are below the group's threshold.
  FACT (targets): no prior image has an outlined region, while the priors of w03, w15, w17 hold paint at the place of the recent region:
  a cluster that was there before is outlined in the recent exam. "It was there" alone is not "not an answer" (existed: 4 target groups, 4 not).
- **Revision (K11 between exams, one object is not two)**: OLD = the member has its own trace: members inside the extent of a prior body are
  parts of it; the others are paired one-to-one (maximum matching) with the prior traces at their place. GONE likewise. P_e, P_c, pi as before.
  temporal.ONE_TO_ONE = True (False = C1). Expected: w15 MLO kept (more objects than the prior bar holds); w38 eggshell fragments stay old if
  they lie in the prior ring's extent; w17 MLO may still be dismissed (its members are the old bodies): reported whatever the result.

## 2026-11-21 21:14 — C2 measured (one-to-one between exams): work/r2/eval_C2.txt, k9_log_C2.txt, k9_dbg.py
- **C2 = C1 with temporal.ONE_TO_ONE: 5 missed / 14 false / 0 women missed / 3 false women (w10, w12, w32) / 33 on priors.**
  Missed: w01 MLO, w03 MLO, w08 CC, w09 CC, w11 MLO. Against C1: + w03 CC, + w15 MLO, + w17 MLO (targets back), + w12 CC (3320,2846) 0.63 (false back).
- Registered rule: 24 groups reached it; in target regions 14, dismissed 0; outside 10, dismissed 3 (w25 CC (2112,1230) 5/5 old; w38 CC 3/3;
  w38 MLO 3/3: the eggshell fragments lie in the prior ring's extent, as expected). w12 CC: k 3, old 2, P_e 0.11 > 0.01: kept (with three
  members two traces are not evidence enough that the group was there). Expectation of the entry met for w15 (old 9 of 13, new 4, gone 0,
  P_c 0.08: changed) and w38; w17 MLO was expected to stay dismissed and did not: k9_dbg.py w17 shows its group is 7 objects within 1.5 mm
  (the small cluster of the target region, not the old large bodies), ONE faint prior trace (S -2.7) within 0.2 mm of them: under occupancy
  all 7 were "old" by that one trace; one-to-one: old 1, new 6. My reading of C1 for w17 ("its members are the old bodies") was wrong.
- ADOPTED: one-to-one (derivation: an object is one object; C1 reported as the first form). Ablations running: C2noreg (REGISTERED=False),
  C2nonew (NEW_BODY=False), C2delta (particles.COARSE='delta', K3 "without").

## 2026-11-21 21:25 — K16 measured (k16_measure.py -> k16_measure_b3.txt, k16_tab.py -> k16_tab_b3.txt); NOT adopted. Ablations of C2.
- Every single-image group (NFA < 1) of the 152 images: 106 (34 in target regions, 26 on paint elsewhere, 38 off paint, 8 in images without paint).
- **Null on marks** (random labelling: of the M objects of every score (floor -4) in D(c,R), m >= s; the disc holds j, k of them >= s; hypergeometric):
  P_mark <= 0.01 for 10 of 34 target groups and 13 of 46 off-paint groups; the texture groups reject it MORE than the targets (w02 CC -3.6,
  w17 MLO -3.9, w13 CC -3.6 against w11 CC -1.7, w15 CC -1.4). In a dilute texture group the marks are stronger than those around: the
  null on marks does not describe them. Built, measured, not adopted (my item 4 of round 1 is refuted by its measurement).
- **Tightness** (P): tree statistic. Expected number of rho-connected k-subsets of n points under ANY intensity bounded by lam:
  NFA_tree = n k^(k-2)/k! (lam pi rho^2)^(k-1) x (#rho x #thresholds) (Cayley: k^(k-2) spanning trees, each edge <= rho with prob <= lam pi rho^2 / n).
  Tight (NFA_tree < 1): targets 27 of 34; painted non-target 17 of 26; off paint 14 of 38 (design 11/28, check 3/10); no-paint images 1 of 8
  (w31 MLO prior, the old calcifications P named). Dilute weak groups (r >= 4 mm at s <= 0): off paint on design material 16, 1 tight;
  targets 16, 13 tight. So the dilute texture groups hold no tight chain and most dilute targets do.
  NOT adopted as a condition: 7 target groups are not tight (w03 CC +0.29 and w31 CC/MLO are the only regions of their women; w17 CC, w21 CC,
  w25 MLO (2559,936), w02 CC (1517,579)), i.e. "an outlined group is tight" is refuted by the targets; and tight off-paint groups remain
  (w17 MLO (3034,1649) -0.46, w12 CC -0.98, w28 CC -0.31). The image's own over-dispersion c2 (group left out) does not separate either.
- FINDING: off-paint groups with single-image score >= 0.6: 30 in 152 images; the nulls allow 0.25 per image = 38. The texture regions are
  the false alarms the operating point allows (E_SINGLE = 0.5 per exam), not a breach of the null -> K19.
- Ablations of C2: without the registered rule (C2noreg) 5/17/0/4 (w25 CC, w38 CC, w38 MLO back); without K10 and K3 "without": being evaluated.

## 2026-11-21 21:31 — RULE ENTRY: the frame rules of round 1 only where the exams do not register (operator.FRAME_RULES = 'unregistered')
- Seen (k9_frame.py on run C3always = C2): temporal.stable/old (nipple frames, 15 mm) dismiss 6 groups: 2 targets (w08 CC (2806,1210) by old,
  w09 CC (900,194) by stable; both pairs register, NFA_reg 0.6 and 1e-3) and 4 others (w12 CC (1322,2587) 0.09 registered; w21 CC (2553,1386),
  w30 CC (1340,854), w36 CC (2296,805) not registered). This is why w08 CC was lost at B1 and w09 CC missed since round 1.
- Rule (K8 as committed: "registration by matched bodies where the woman has them; the nipple frame otherwise"): where the pair registers
  (NFA_reg <= EPS_GROUP) the registered rule replaces the frame rules: it asks the same question (was it there, has it changed) with the
  places known to 2 mm instead of 15; elsewhere the frame rules stay. No constant. Variant 'never' measured for the record.
- Motivating: w08 CC, w09 CC. Acceptance: no target of C2 lost; the four non-target dismissals stay or are explained. Expected: w08 CC and
  w09 CC answer unless the registered rule finds them there and unchanged (w09's prior holds a painted group at that place: possible).

## 2026-11-21 21:46 — C3 measured: FRAME_RULES = 'unregistered' ADOPTED (operators/r2 default). K13, K10-grown measured, NOT adopted.
- **C3unregistered** (work/r2/out_C3unregistered, eval_C3unregistered.txt, k9_log_C3unregistered.txt): **4 missed / 14 false / 0 women missed /
  3 false women (w10, w12, w32) / 33 on priors**. w08 CC (2806,1210) answers (2.18); nothing else changes. Missed: w01 MLO, w03 MLO, w09 CC,
  w11 MLO. Variant 'never' (eval_C3never.txt): 4/16/0/4 (w21 CC (2554,1386) 1.32, w30 CC (1340,854) 1.10 false; w30 false woman): the frame
  rules still do their work where the exams do not register. Registered rule: 16 target groups reached, 1 dismissed (w09 CC); 11 others, 3 dismissed.
- w09 CC (900,194), pair sheet k10_pair_w09_CC_900_194.png: the group IS in the prior with its 4 members (P_e 7e-5, new 0, gone 0): the rule
  works as derived. What changed is the SIZE of one member: (865,176) 1.29 mm2, its prior trace (1056,268) 0.08 mm2 (S 4.6 -> 10.5).
  K10 "grown" measured before any rule (k10_grown.py -> k10_grown_b3.txt): body >= 1 mm2 whose place is occupied but with no free body of
  like size (factor 3) in the other exam: NFA_reg <= 0.01: forward outside target regions 1/32 (w38 CC (1841,2883), eggshell fragment),
  in target regions 1/4 (w09 CC), REVERSED ("shrunk") 5/34 (four on the w38 eggshells, w17 MLO prior). A calcification does not shrink:
  5/34 is the instability of the size of one body between two exams (as k9_size found). With Q_grown = 5.5/35 = 0.157 per body the allowance
  (n_t Q <= E_NEW/2 = 0.25) admits it only in images with ONE body tested; NOT adopted (it would answer w38 CC's eggshell fragment: a false woman).
  w09 CC stays missed: cause named (growth of one member of an old group), remedy = a size stable between exams, not found (k9_size.py:
  area, extent, mass, height all have q90 of |ln ratio| > 1).
- **K13 view transfer measured before any rule** (k13_measure.py C3unregistered -> k13_measure_C3.txt, k13_C3unregistered.npy). For each answered
  region A, the band |nipple distance - x_A| <= 20 mm of the other view B: 82 regions A, B already answered in the band 47, not answered 35.
  NFA_band = f x NFA of the best disc of B centred in the band (f = share of B's tests in the band, median 0.26). Null measured with the bands
  of the 37 other women: share of bands with NFA_band <= 1: 0.15 recent / 0.12 prior; <= 0.5: 0.10 / 0.09; <= 0.1: 0.04 / 0.03 (the bound
  holds; it is not tight at eps <= 0.1 because the same real groups are met by many bands).
  Targets not answered: w11 MLO: NFA_band 0.79 (disc k3 r1.4 s-3 at (1964,993), in the target region); w01 MLO: nothing in the band (the
  target is ONE body, 2.28 mm2: best disc of the band +1.30 elsewhere); w03 MLO: outside the band (nipple distances 105.6 CC, 55.9 MLO; the
  band's best disc is elsewhere, +2.05); w09 CC is in the band with NFA_band 0.006 but is dismissed by time (above), not by the views.
  Non-targets with NFA_band <= 1: w23 MLO (2668,968) 0.79 (band opened by the false chain w23 CC), w25 prior MLO 0.58. At the allowance
  E = 0.5 per exam (the same as the other families; with one band opened) the transfer answers NOTHING on the 38 women; at 1.0 it answers
  w11 MLO and w23 MLO (one target, one false). NOT adopted: no target is within the allowance. w11 MLO: 3 objects within 1.4 mm at S >= -3,
  one in seven bands of unrelated images holds a disc as significant: the image does not tell it from chance at better odds than that.
- K16 ablations: C2nonew (K10 off): 7/14/1 (w18 missed)/3/33: K10 answers exactly w18 CC and w18 MLO (score 0.13 each).
  C2delta (K3 "without": coarse grains kept with delta = 3.45, 13 families): 6/14/0/4 (w15 MLO lost, w38 false woman; answers away from paint
  955 vs 929, strokes found identical 16/518, 338/536, 91/118, 148/158).

## 2026-11-21 21:50 — K17 (vessel and rod) measured: NOT adopted. Helper H1 (from scratch + 16-row trim) launched.
Scripts: `k10_pair.py` (sheets work/r2/fig/k10_pair_*), `k17_look.py` -> work/r2/k17_look_b3.txt, `k17_line.py` -> work/r2/k17_line_b3.txt.
- What the four "vessel/rod" false regions are, read on the paired sheets (recent | prior):
  - w12 CC (3320,2846): faint tram-track vessel with small dots, present in BOTH exams; pair registered; rule kept it (k 3, old 2, P_e 0.11 > 0.01).
    A vessel's dots are not one-to-one stable above S_TRACE between exams: the registered rule has too few members to reach 0.01.
  - w23 CC (2462,1164): ~20 mm chain of rod-like PAINTED calcifications near the skin, not in the prior; pair not registered (NFA 2.4).
  - w14 MLO (2759,1058), (2386,1298): round punctate PAINTED calcifications; prior not registered (NFA 15). Not vascular: failures of time
    (no registration, frame rules do not reach), not of form.
- Form of the members (k17_look): elongation major/minor >= 3 among bodies >= 0.3 mm2: 0.06 in target regions, 0.07 painted outside,
  0.35 unpainted recent, 0.36 unpainted prior. The w23 chain's members are NOT rods by the body axes (1.1–4.1). Elongated unpainted bodies
  are fibre/vessel-wall segments, already not answered as groups (they are scattered, not grouped).
- Line statistic (k17_line; Λ = max_θ min(arms) − median_θ mean(arms) on J octave 1, 16 directions, L 5 mm; p_line = rank among 3000
  zone points): share with p_line <= 0.05: target-region answers 0.14, painted outside 0.10, unpainted answers 0.14, unpainted below 0.15
  (uniform would be 0.05: every class sits on lines of the tissue 3× more often than a random point — calcifications of ducts lie along ducts).
  Named places: w23 chain 5/10 members <= 0.05 with one direction (7); w12 recent 0/5 (prior 2/2); but w15 MLO TARGET 5/14 <= 0.05, one
  direction (1) for 12/14; w17 MLO false 4/10; w14 (2759) 2/6. => "on a line of the tissue, members aligned" holds for the target w15 MLO
  (a ductal, linear group — the suspicious kind) as much as for the w23 chain. Nothing measured separates a vessel's track from a linear
  ductal group: K17's design condition "must not lose w15" fails for the only statistic that catches w23. NOT ADOPTED (rejecting by alignment
  was excluded beforehand for this reason; now measured).
- What is done for vessels: their calcium is answered in `mc` (every body/grain above ln 7), which the goal asks; they are not withheld
  from the group test, because the images give no sign that tells them. Remaining false: w12 CC, w23 CC named (vessel; chain near skin).
- Helper H1 launched (from scratch SCR vs cache; TRIM16 vs SCR) -> work/r2/K6_trim.md. K20 front-end sweep still running (MARGIN_MM_3.0...).

## 2026-11-21 22:07 — K19 measured; K6/K21 front-end measurements; RULE ENTRY K6 (shrinkage of b) before any run of it
- Evaluation made fast: work/lab/evalreg.py caches the target regions' pixels (work/r2/targets_cache.pkl); same results (checked against
  eval_C3unregistered.txt). r2_run.py now rebinds constants used as default arguments (TOL_V, TOL_T, RHO, RES were frozen in `def f(.., tol=TOL_T)`).
- Round-2 sensitivity sweep running: work/scripts/k20_r2.sh -> work/r2/sweep2/eval_*.txt, table k20_r2_tab.py (frozen copy op_C3, cache b3).
- **K19** (k19_score.py -> work/r2/k19_score_C3.txt; run with every candidate: out_C3all, operator.REGION_THRESHOLD=-9): 19 women with targets
  (39 regions), 19 without. True scores: 0.13 0.13 0.15 0.50 0.50 1.00 ... 19.56 (median 5.8); false: 0.08 ... 0.80, 1.40, 1.87, 3.86 (median 0.62).
  Margins: three women with targets hold on a true region below 0.5 (w18 0.13 = K10; w09 0.15; w31 0.50); three women without targets are
  above 0 (w12 0.63, w10 0.22, w32 0.08), four more within 0.3 below (w13, w35, w36, w06). Priors: 33 regions in 38 exams, 21 on paint, 12 off
  (0.32 per exam; nulls allow 1). Recent false: 6 on paint, 8 off (0.21 per exam; three families allow 1.5).
  Bootstrap over women (30 + 30): missed regions 6 (3–10), false regions 22 (14–31), women missed 0 (rate 0/19, 90 % interval up to 0.146 -> up
  to 4.4 of 30), false women 5 (2–8; 3/19).
- **K21/K6 measurements** (k21_front.py -> work/r2/k21_front_b3.txt):
  A. cells with < 30 grains above T0: octave 0: 0 of 456; octave 1: 0 of 456 (min N 85); octave 2: 2; octave 3: 56. In round 2 only octaves
     0–1 score (coarse objects are bodies): the 30-grain switch of round 1 is never reached. It is removed, not replaced.
  B. plateau: b(T0)/b(4) octave 0: 1.20–1.26 at 3, 1.09–1.11 at 3.5, 0.93–0.96 at 4.5, 0.92–0.97 at 5, 1.02 at 6 (T8: too few);
     octave 1: within 0.96–1.09 over [3, 5]. T0 = 4 is the start of the plateau in octave 0 (b falls 20 % from 3 to 4, then stays within 8 %).
  C. b per cell over the priors: medians 0.52 / 0.64 / 0.76 (octave 0), 0.66 / 0.85 / 1.09 (octave 1); spread of ln b between images
     0.04–0.10, of which sampling (1.44/sqrt N) 0.02–0.09: tau = 0.00, 0.03, 0.05 | 0.03, 0.04, 0.06. b is nearly ONE constant per cell
     for all images (noise-equalised tissue has one tail). Standardised residuals: sd 1.10 (priors), 1.23 (recent); beyond 3: 0.4 %, 2.0 %.
  D. pooled shape of the tail on tissue grains (30 images without paint; priors away from paint): exponential to x = 5 within 15 %
     (octave 0: 0.043 vs 0.050 at 3; 0.0064 vs 0.0067 at 5), heavier beyond (x >= 8: 0.0007–0.0014 vs 0.0003; x >= 10: 15 x); octave 1 T8
     heavier from x = 3 (0.063 vs 0.050; 0.008 vs 0.0025 at 6).
  E. calibration: objects with S >= ln 7 per image: 3.3 on the 30 images without paint, 5.5 on priors away from paint; bound 1. At S >= 8:
     0.6 and 1.3 per image (bound 0.002). Either the far tail of tissue is not exponential, or these are calcifications nobody painted:
     decided by READING them (K18 sheets), not by the paint.
- **RULE ENTRY K6 (continuous rule for b)**, entered before any run: ln b = w ln b_image + (1 - w) ln b0(cell), w = tau^2/(tau^2 + 1.44^2/N),
  b0 and tau per cell from the 76 priors (k6_prior_b.json), N the image's grains above T0 (no switch at 30). Model: ln b of an image
  ~ Normal(ln b0, tau^2), its estimate has sampling variance 1.44^2/N (median of an exponential). Decision stated now: the estimator follows
  from the model, and the model is supported on design material (residual sd 1.10, 0.4 % beyond 3 on priors) -> it is run on all 38 women
  (particles.SHRINK), reported with the answers and regions that flip; adopted unless the run shows a consequence the model does not explain
  (then reported as such). Expected before running: scores move by <= ~0.5 units at the answer level (|d ln b| <= 5 % x 10 units); a few
  marginal calcification answers flip in both directions; regions near threshold (w32 0.08, w18 K10 untouched, w09 0.15) may flip.

## 2026-11-21 22:25 — K6 shrinkage measured: ADOPTED (as entered). K18 reading of answers away from paint. RULE ENTRY K21 (pooled tail shape)
- **K6shrink** (out_K6shrink, eval_K6shrink.txt; k6_compare.py K6shrink C3unregistered): 4 missed / 15 false / 0 women missed / 2 false women
  (w12, w32) / 34 on priors. 68 of 1604 calcification answers leave and 68 enter (median |dS| 0.11). Regions that flip, all with scores <= 0.66:
  recent - w02 CC (2139,918) 0.48, - w10 MLO (756,2483) 0.22, + w09 CC (1807,1467) 0.59, + w12 CC (1322,2587) 0.30, + w12 MLO (2566,2646) 0.30;
  priors +4 −3. As expected in the entry (marginal answers and regions flip both ways; nothing else). Adopted by the entry's rule.
  No shift of b between recent and prior images (k6_shift.py: paired mean/se within ±1.9 in the six cells), so the priors' b0 serves both.
- **K18 reading** (k18_sheet.py: stratified random sample, seed 0, 45 answers away from paint out of 748; sheets work/r2/fig/k18_sheet_{0,1}.png;
  my labels in work/r2/k18_reading.txt, table by k18_tab.py). What I see: FINE objects (no body) away from paint are fibre crossings (7),
  bright fibre segments (9), soft blobs (2), against 3 sharp dots and 2 unclear, at every score including S >= 8 (3 crossings of 4);
  BODIES away from paint are sharp dots/bodies (17 of 24: unpainted calcifications, members of unpainted clusters w25 CC, w27 CC, w28 CC,
  vessel tracks w36 CC prior, w17 CC prior), 3 fibre segments, 4 unclear.
  => (1) the exponential tail understates tissue for the thin top-hat families (crossings and segments reach S >= 8);
     (2) the bound "one false answer per image" cannot be checked against paint for bodies: most unpainted bodies ARE calcium.
- **RULE ENTRY K21, pooled tail SHAPE (M's condition)**, before any run: for the six cells of octaves 0–1, G_cell(x) = share of the tissue
  grains above T0 with normalised excess (T − T0)/b >= x, pooled over the 76 prior images (design material): grains at least 8 px from paint
  and not held by a body (bodies are objects by the sharpness test; their grains are not tissue). b = the image's shrunk scale (K6).
  Score of a grain in the cell: −ln N − ln G(x) (the exponential is the special case G = exp(−x)). G tabulated at step 0.5 up to the last x
  with >= 20 pooled grains; beyond it, continued with its slope over the last two units. Nothing else changes (max over the three lengths, 7
  families, ln 7). Decision stated now: the derived shape is used whatever it scores (K21), provided the calibration it is built for holds
  on material NOT used to fit it (recent images of the women without targets; recent images away from paint): fine objects with S >= s per
  image <= 6 exp(−s) within sampling. Expected before running: fine answers away from paint fall by about half; found fraction of strokes
  0.3–1 mm falls; groups move little (their nulls are empirical densities of objects; only the ranking between cells changes).

## 2026-11-21 22:43 — K21 pooled tail shape measured: ADOPTED (calibration holds on unused material). H1 result. K20 front-end table.
- Implemented: particles.SHAPE / G_SHAPE / ln_tail (operators/r2/particles.py; table from k21_shape.py -> work/r2/k21_shape_b3.txt, k21_G.json).
  ln G at x = 10 (the answer level in octave 0) is −8.0 (T8), −8.8 (T15), −8.9 (T30) against −10 for the exponential: the tissue tail is
  1–2 units of S heavier than the exponential at the answer level, 0 below x = 5.
- **Calibration on material not used in the fit** (k21_calib.py -> work/r2/k21_calib_b3.txt; fine objects >= 8 px from paint, mean per image
  with S >= s, bound 6 exp(−s)):  s = 0: bound 6.00 | 1: 2.21 | ln 7: 0.86 | 3: 0.30 | 4: 0.11
    recent, 19 women without target regions (38 images): exponential 5.97 / 3.00 / 1.45 / 0.66 / 0.32;  K6 5.55 / 2.79 / 1.29 / 0.53 / 0.32;
                                                         shape 2.89 / 0.76 / 0.29 ± 0.09 / 0.13 / 0.05   -> under the bound at every s
    recent, 19 women with target regions (38 images):    exponential 7.34 / 3.74 / 2.11 / 1.37 / 0.84;  shape 4.45 / 1.76 / 0.82 ± 0.25 / 0.21 / 0.11
    priors (fit material, 76 images):                    exponential 7.34 / 3.86 / 2.11 / 0.96 / 0.61;  shape 3.92 / 1.46 / 0.51 / 0.16 / 0.05
  The condition of the entry holds (the count is below the bound: objects are fewer than grains; unpainted calcium is included in the count).
  => ADOPTED as entered. The exponential tail broke its own bound by 1.7–2.5x at ln 7 and 3–8x at S = 4 on every material.
- **Run K21shape** (SHRINK + SHAPE, cache b3; out_K21shape, eval_K21shape.txt): **5 missed / 13 false / 0 women missed / 2 false women
  (w10, w12) / 32 on priors**. Strokes found <0.3: 14/518 | 0.3–1: 320/536 (343) | 1–1.5: 87/118 (90) | >=1.5: 148/158 (148);
  answers on paint 650 (679: −4 %), away from paint 659 (925: −29 %). As expected in the entry (fine answers away from paint fall; I expected
  "by about half": fine + body together fall by 29 %).
  Regions vs K6shrink: recent − w08 CC (2806,1210) 2.12 [NEW MISS; woman still found by MLO 0.35], − w12 CC (1322,2587) 0.30, − w12 MLO
  (2566,2646) 0.30, − w32 CC (2299,2189) 0.15 [w32 no longer false], + w10 MLO (754,2486) 0.16 [w10 false again]; priors −3 +1.
  **Cause of the w08 CC miss, named**: the registration of the CC pair goes from NFA_reg 0.60 to 2.31 (3 landmarks both times) when the
  landmark set changes with the scores; unregistered -> the frame rule 'old' of round 1 dismisses the group (score 1.62) that the registered
  rule called new (n_old 0, n_new 3, P_c 0.007). 14 of 76 recent images change registration state between K6shrink and K21shape (7 each way;
  36 -> 32 registered; C3 32): the registration decision sits at its threshold for a third of the pairs (2–6 landmarks). This is a
  weakness of K8 as built, reported as such; no constant is moved for it.
- **K18 blind check** (k18_tab.py -> work/r2/k18_tab.txt; the reading was made before the shape existed): of the 15 fine tiles read as tissue,
  8 are no longer answers (7 remain: 5 of them fibre crossings/segments with old S >= 4.9); of the 3 fine tiles read calcium, 1 is lost
  (#9 w06 CC, 4.9 -> 1.2); bodies: read C 16 of 17 kept, read T 1 of 3 kept. Stratified estimate (old answers away from paint): fine 8 %
  calcium (15 % with unclear as half), bodies 68 % (80 %), all 44 % (54 %). The shape is a calibration, not a discriminator: inside a cell
  it is a monotone map; it removes the low tail of fine answers, where the reading found only tissue (strata S < 4: 0 of 8 fine tiles calcium).
- **H1** (work/r2/K6_trim.md): from-scratch run of op_C3 = the cached run exactly (82/82 regions, 1604/1604 answers, max |dscore| 0).
  16-row trim (K6 stability test): 81 of 82 regions the same (+ w04 MLO_prior 0.44, − w32 MLO_prior 0.0005); matched region scores move by up to
  0.94 (w28), 0.78 (w15), 0.68 (w14); 61 of ~1600 calcification answers differ (not at the trimmed border: image-wide statistics move).
  From scratch: median 79 s / woman (max 254 s) under load 20–25, max RSS 1.17 GB.
- **K20 front end** (round-1 operator copy; work/r2/sweep/K20_frontend.txt): base 4/15/0/3/34. Class J constants and what moving them does:
  W_SE 3: 12/56/2/12, W_SE 7: 8/11/2/2 | G1 0.7: 6/14/1/3, 1.4: 12/17/4/3 | LS small 7/19/0/4, large 5/23/0/8 | H1 1.0: 5/19/0/2, 2.0: 3/14/0/2
  | T0 3.5: 4/15/0/4, 5.0: 5/21/0/4 | MASK_WIN 21: 3/13/0/2, 45: 3/18/0/4 | MARGIN 1.5: 4/18/0/4, 3.0: 4/13/0/2 | H0, RB, B_RATIO: within ±1.
  => the operating point of the front end is set by W_SE and G1 (the scale of the object) and, less, by LS and T0; none is moved.
- NEXT: K15 measurement (ring arms of the diameter opening); K21 rest (g(r), m = k list); K7 mixture; K22 table; set defaults SHRINK/SHAPE True;
  freeze op_F; from-scratch + trim + sweep on op_F; final operator; report.

## 2026-11-21 22:44 — ENTRY K15 (additive reference T^x: a measurement, with its decision rule), before any number is seen
- Under M1 (attenuations add) a crossing of two fibres of heights a >= b has peak a + b and diameter opening a, so T_L = min(a, b) (M §3).
  The additive reference is a + b. Built on the diameter opening itself (so curved fibres are covered, which P's straight segments H4 did not):
  gamma_L = diam_open(W', H1, L) at the object's octave and best length; ring of radii 4–6 px (octave px; the grain is thinner than W_SE = 5)
  in 24 directions, g(phi) = max of gamma_L over the three radii; arm 1 = max g (the fibre under the grain); arm 2 = max g at >= 60 deg from
  arm 1 (its other side; a bend is allowed); l3 = max g at >= 30 deg from both = height of a SECOND fibre through the place.
  T^x = max(T_L − l3, 0); S^x = the score with T^x in place of T_L (same cell, same b, same G).
- Populations (design material): fine objects (no body, octaves 0–1) with S >= ln 7 under the adopted score; TISSUE = on priors and on recent
  images of women without target regions, >= 8 px from paint; CALCIUM = within 4 px of paint outside target regions; (target regions: reported
  only). Plus the 18 fine K18 tiles (crossing / segment / blob / dot readings, made blind to this).
- Expected: P H4 says l3 has median 0 everywhere; my K18 reading says ~1/3 of fine tissue answers are crossings -> I expect l3 >= T/2 for
  about 1/3 of TISSUE and < 10 % of CALCIUM. Decision: T^x enters the front end (rule, whatever it scores on regions) only if the share of
  answers that T^x removes (S^x < ln 7) is at least twice as large on TISSUE as on CALCIUM AND at least 15 % of TISSUE; otherwise not adopted
  (it would change nothing that the tail shape has not already calibrated).

## 2026-11-21 22:55 — K15 measured: the entry's rule is met -> T^x is BUILT into the front end (rule entry, before any run). K21 rest (R).
- **K15 measurement** (k15_cross.py, k15_tab.py -> work/r2/k15_tab.txt; front end replicated exactly: max |W − T − gamma(peak)| = 0):
  fine answers (S >= ln 7): TISSUE n 50: l3 = 0 in 0.58, l3 >= T/4 in 0.16, l3 >= T/2 in 0.06; removed by T^x 0.38 (19 of 50)
  [recent of women without target regions: 6 of 11]; CALCIUM (paint outside target regions) n 14: l3 = 0 in 0.93; removed 0.07 (1 of 14);
  paint inside target regions n 10: removed 2. AUC calcium over tissue among answers: S 0.50 -> S^x 0.69; at S >= 0 (n 49, 408): 0.634 -> 0.667.
  My expectation (l3 >= T/2 for a third of TISSUE) was WRONG: 6 %; P's H4 is right that the second line is 0 at most places (58–67 %).
  But a second fibre of a quarter of T is enough to take an answer below ln 7 (answers sit within 1–3 units of the threshold), and it does
  so 5 times more often on tissue than on paint. The K18 tiles I read as "crossings" mostly have NO arms in the opening (#2, #3, #23: 0 0 0;
  #33: 12.9/7.1/6.0; #39–41: 1.8–3.8): the fibres I saw are wider than W_SE or below H1; T^x sees thin fibres only.
  Decision rule of the entry (removed share on TISSUE >= 2 x CALCIUM and >= 15 %): 0.38 vs 0.07 -> met. T^x is built.
- **RULE ENTRY K15 build** (before any run): detect.CROSS = True: for every grain with W >= TB (the only ones that can reach the tail T >= T0)
  and each length L: l3 from the ring of gamma_L (radii 4, 5, 6 px of the octave, 24 directions; arm 1 = max, arm 2 = max at >= 60 deg, l3 =
  max at >= 30 deg from both; samples in the excluded band count 0: the band is not a fibre; capped at W); T_L := max(T_L − l3, 0).
  Everything downstream is re-estimated on the new T by the same scripts: N, b per cell, b0/tau (k21_front.py), G (k21_shape.py), calibration
  on unused material (k21_calib.py). Cache gr_x1. Used whatever it scores provided the calibration holds as for K21.
  Expected: the number of fine tissue answers per image stays where the calibration puts it (the tail is re-fitted: fewer grains above T0,
  lower N); painted fine answers rise a little (their rank among tissue improves: AUC +0.03 at S >= 0); regions: small changes both ways.
- **K21 rest, R** (k21_R.py -> work/r2/k21_R_b3.txt): pair correlation of tissue objects on the 76 priors (S >= −3, zone, >= 8 px from
  paint), observed/uniform: 5.1 (0–1 mm), 3.4 (1–2), 2.4 (2–4), 2.0 (4–6), 1.9 (6–8), 1.6 (8–10), 1.5 (10–15), 1.4 (15–20), 1.3 (20–25),
  1.2 (25–30), 1.17 (30–40), 1.05 (40–50); 90 % intervals over images exclude 1 up to 40 mm. NO RANGE: g decays smoothly, as M said.
  => R cannot be derived; R = 20 mm stays a stated choice (class J), sensitivity in the sweep (RLOC 15, 30).
  Groups with m = k (nothing else of score >= s within R; local null = geometry (|D_r|/|D_R|)^(k−1)): 16 of the 63 single-image groups on
  recent images; 9 of the 45 that are answers (w07 MLO, w09 MLO, w14 MLO (2758,1057) [false], w23 CC, w28 CC, w31 CC, w31 MLO, w34 CC
  (1766,1647) [false], w34 MLO); 9 of the 34 in target regions.
- Misses of run K21shape, causes read from the logs: w09 CC (900,194): group of 4 found (1.93), registered (NFA 0.013), all 4 members have a
  trace in the prior (n_old 4, n_new 0) -> "unchanged"; w08 CC: unregistered -> frame rule 'old'; w01 MLO, w03 MLO, w11 MLO: no group.

## 2026-11-21 23:00 — BUG in the sensitivity harness (r2_run.py overrides): sweep2 rows contaminated; fixed
- r2_run.py re-bound function defaults with `d is was`; with small ints, booleans and equal float literals of one module (one constant object
  per compiled module) this re-bound UNRELATED defaults: e.g. temporal.T_MAX=10 also set tol=TOL_T to 10 (both 15.0), NEW_BODY=False set
  combine(time=True) to False (rows no_NEW_BODY = no_REGISTERED = "no time rule at all": 85 false), OLD_NIPPLE=True raised exceptions.
  Rows of work/r2/sweep2 for booleans, T_MAX, and any constant equal to another of its module are NOT valid. Not reported.
- Fix: the constant's defining line is rewritten in the module's source before compilation (import hook in r2_run.py), and the value is
  asserted in the loaded module. Checked on w21: base = C3 run; T_MAX=10 no change; TOL_T=10 gives + w21 CC (2554,1386); NEW_BODY=False no change.
- The round-2 sweep is re-run from zero on the final frozen operator.

## 2026-11-21 23:17 — K15 built and measured: ADOPTED per its entry (run X1/X1d, cache gr_x1). K19 one disc. K22 SUP. K14 zones measured.
- Front end with T^x (detect.CROSS): cache work/r2/gr_x1; re-estimated on it: B_PRIOR (k21_front.py x1 -> k6_prior_b_x1.json), G_SHAPE
  (k21_shape.py x1 -> k21_G_x1.json), written into particles.py by work/scripts/r2_tables.py (the only writer of the two tables).
  b0 0.519/0.639/0.748 | 0.630/0.821/1.063; tau 0.020/0.030/0.050 | 0.071/0.044/0.062.
- Calibration on unused material (k21_calib_x1.txt): fine objects >= 8 px from paint per image with S >= ln 7: 0.37 +- 0.10 on the 38 recent
  images of women without target regions (bound 0.86); 0.92 +- 0.23 on recent images of women with targets; priors (fit) 0.70. Holds.
- Run X1 (eval_X1.txt): **5 missed / 14 false / 0 women missed / 2 false women (w12, w13) / 30 on priors** (K21shape: 5/13/0/2 (w10, w12)/32).
  Strokes found <0.3: 14/518; 0.3–1: 324/536; 1–1.5: 88/118; >=1.5: 148/158; answers on paint 648, away 658 (K21shape: 320, 87, 650, 659).
  As expected in the entry: calcification level unchanged (P's H4 right); regions turn over at the margin both ways:
  gone w10 MLO (754,2486), w14 MLO (2386,1298), w17 MLO (3025,1658), w02 MLO (414,477), w34 CC (2879,1638), (1767,1648);
  new w13 CC (3089,56) 2.05, w23 CC (1987,1229)+MLO (2616,951) 1.35 (pair), w12 CC (1332,2607)+MLO (2566,2646) 0.63 (pair), w17 MLO (1501,1854) 0.18,
  w02 MLO (225,481) 0.66. By the entry (calibration holds) T^x stays in the operator. Every front-end recalibration turns over ~8 marginal
  regions: the region answers below ~1.5 are not stable to the front end. To be said in the report and carried by the K19 prediction.
- Errors of X1 read one by one (work/scripts/r2_errors.py -> work/r2/errors_X1d.txt; tiles r2_view.py -> work/r2/fig/err_X1_{a,b,c}.png):
  w13 CC (3089,56): chest-wall corner of the field, bright wedge with crossing fibres, members 1–6 mm from the array border (the chest-wall
    side is not skin: D_ZONE does not apply), k 9 at s = −3, unregistered. Nothing calcified visible.
  w23 MLO (2616,951): the calcified VESSEL (painted, tram-track pieces), a true calcium group that is not a target; paired with CC (1987,1229),
    a dilute group of weak marks on fibres (single 0.28) at the same nipple distance; the vessel's CC view is (2466,1165) (also an answer, 0.88).
  w12 CC (1332,2607): along a calcified vessel wall (painted at its ends); paired with MLO (2566,2646): three specks in a row, unpainted.
  w17 MLO (1501,1854): one dense round calcification (painted) + six weak marks on fibres; registered, "new 7".
  w02 MLO (225,481): seven answers in a row ALONG THE PECTORAL EDGE (step between muscle and fat), unregistered.
  w09 CC (1812,1464): convergence of ducts/fibres behind the nipple, marks at the crossings (the arms are wider than the thin opening: T^x = T).
  w25 MLO (2599,1100): real calcifications INSIDE a target already answered at (2536,887), 15.5 mm away: a second answer in one target.
  Misses unchanged: w09 CC (registered rule: all 4 members old), w08 CC (unregistered, NFA 1.5 -> frame rule 'old'), w01/w03/w11 MLO (no group).
- K19 "region and members on one disc": the drawn region = disc around the centroid of the members reaching the farthest member (>= RHO_MIN);
  run X1d: same 78 regions, centroids within 0.08 px (clipping). In operators/r2.
- K22 SUP (k22_sup.py -> k22_sup.txt): the 39 target regions have largest diameter 10–31 mm (median 19); painted strokes inside spread over
  > 15 mm in 5 of 39 (w25 x3, w17 MLO, w23 CC; max 27 mm); only two pairs of distinct targets in one image exist (w25: centroids 23.9 and
  36.9 mm apart). SUP = 15 mm can split 5 of 39 targets; a value up to ~23 mm would not merge the two pairs. The estimate would use strokes
  INSIDE target regions, which the protocol excludes, and n = 2 for the other side -> SUP stays class J (15 mm); w25 MLO's second answer is
  its consequence; sensitivity in the sweep (10, 20).
- K14 named zones, measured on design material (k14_zones.py -> k14_zones_x1.txt; 114 images): tissue objects per cm2 relative to the whole
  zone: CC 3.3 / 3.6 / 2.6 / 1.6 / 1.1 / 0.7 at 0–10 / 10–20 / 20–30 / 30–50 / 50–80 / > 80 mm from the nipple (S >= 0: 6 / 6 / 3 / 1.4 / 1 / 0.7);
  MLO 0.7 / 1.5 / 1.8 / 1.9 / 1.4 / 0.76; by depth 1.9 -> 0.65 (CC), 1.6 -> 0.55 (MLO); MLO upper deep corner 0.56.
  The retroareolar zone exists (3–6 x the density). But the single-image groups off paint do NOT gather there: 0 of 15 within 30 mm of the
  nipple (5 % of the area, 13 % of the objects); 1 of 6 (MLO) in the upper deep corner. The local null (R = 20 mm) absorbs the zone's density.
  => zones with their own null: NOT built into the operator (no excess to remove on design material). The pectoral EDGE (a line, w02 MLO)
  and the chest-wall corner (w13 CC) are single cases seen on recent images; a pectoral-line zone needs the muscle's segmentation: NOT built
  (unfinished, named).

## 2026-11-21 23:33 — final operator frozen (work/r2/op_F = operators/r2, state X1d: 5 missed / 14 false / 0 women missed / 2 false women / 30 on priors); measurements on it
- Jobs running: work/scripts/k20_r3.sh (sweep of every downstream constant on op_F, cache x1 -> work/r2/sweep3; table by `k20_r2_tab.py sweep3 k20_r3.sh`);
  work/scripts/final_checks.sh (out_Fall = all candidates, done; out_Fscratch = from the images; out_Ftrim = trim 16).
- K19 on the final run: work/r2/k19_score_F.txt. 34 true regions (median score 5.46), 14 false (median 0.77), 5 missed. Margins of women with targets:
  w18 0.13 (K10), w09 0.23, w03 0.32, w31 0.42, then >= 2.07. Women without: w13 2.05, w12 0.63, then < 0. Bootstrap prediction for 30+30 in the file.
- K24 (ii)/K22: work/scripts/k24_loo.py -> work/r2/k24_loo_x1.txt (b0, tau, ln G(5), ln G(10) per fine cell: value, leave-one-woman-out range, 90 % bootstrap).
  Run with each woman's tables estimated without her (k24_loo.sh -> out_LOO, k24_loo_eval.txt): 5 / 15 / 0 / 2 / 30; + one false region (w12 MLO pair at 0.49).
- Error table corrected: work/scripts/r2_errors.py now takes the single-image groups from operator.analyse -> work/r2/errors_F.txt.
  w34 CC (2069,1566) is NOT a K10 answer: it is the rim group (single 0.59) lifted by the view pair with the MLO target, after the lesion's own CC group
  (1767,1648; 1.20) was removed by frame rule 'old' on an unregistered pair (NFA_reg 1.15).
- K24 (i): work/scripts/k24_rules.py -> work/r2/k24_rules.txt (each rule: counts on all / odd / even women, changes on women named in its entry vs others).
  The even half was NOT held out as promised: the motivating women of the rules lie in both parities. To be said so in the report.
- Time rules in the final run: work/r2/k9_log_X1d.txt, k9_frame_X1d.txt. Frame rules (unregistered pairs only) dismiss w08 CC (TARGET), w30 CC, w34 CC;
  registered rule dismisses w09 CC (TARGET), w25 CC, w38 CC, w38 MLO. Neither the prior of w08 CC nor of w09 CC has a target region (priors carry none).
- K8 on cache x1: work/r2/k10_measure_x1.txt (registered at eps 1: 34 of 76 own pairs, 0.091 of 2812 pairs of different women; at 0.01: 11, 0.0025).
- Frame rules under their null (the recent groups against the priors of the 37 OTHER women; no target used): work/scripts/k9_chance.py -> work/r2/k9_chance_x1.txt.
  'old': 6 of 2331 (0.26 %) against unrelated priors, 5 of 63 (7.9 %) against the own; by k: k = 3: 0.8 % vs 40 %. The NFA_match <= 1 condition is idle
  (every complete one-to-one match has NFA <= 1): the rule is "all members matched under one shift". 'stable': 0.99 % vs 3.2 %; for groups scoring < 0.6
  2.5 % by chance. So 'old' is a specific statement ("these k bodies were there"), and the two targets it and the registered rule remove (w08 CC, w09 CC)
  are not chance matches: the bodies WERE there in the prior and the target still draws a region. Cause named: the model clause "unchanged -> not sought"
  is contradicted by 2 of the 20 target regions whose group reaches a time rule; nothing in the two images of the pair tells these from w25 CC, w38 CC/MLO,
  w30 CC, w34 CC (dismissed, no target). Not a constant to move. Kept as is; reported as the cost of the rule (2 targets) against its gain (ablations in sweep3).

## 2026-11-22 00:00 — K18 rest, K21-R and K18 table on the final cache
- K18 isolated tiny strokes: work/scripts/k18_iso.py -> work/r2/k18_iso_x1.txt (operator's object score: only 3 % of the isolated strokes carry any
  object; 2 of 195 answered, both w21 recent, outside regions) and work/scripts/k18_iso2.py -> work/r2/k18_iso2.txt (thin top-hat in noise units, the
  operator's first measurement): isolated (no other paint within 6 px; 155 inside the mask) AUC 0.52 (0.47–0.57), 12 % above the control 95th percentile
  (E: 11–15 %); not isolated AUC 0.48, 4.5 % above. The excess sits in the isolated strokes of 4 px or more (n 29: 28 % above; AUC 0.58 (0.46–0.69)).
  So: at most about ten real specks among the isolated tiny strokes; thresholds are not lowered for them (entered as not to do).
- K21 R on cache x1: work/r2/k21_R_x1.txt. g(r) of tissue objects on the priors (S >= -3): 3.5 at 0–1 mm, 1.45 at 10–15, 1.25 at 20–25, 1.12 at 30–40,
  1.03 at 40–50 mm: no range; R = 20 mm stays class J. 11 of 63 single-image groups have m = k (pure geometry), 8 of them answers, listed in the file.
- K18 reading re-weighted on x1: work/r2/k18_tab_x1.txt (share of calcium among answers away from paint: fine 0.08–0.23, with a body 0.68–0.91, all 0.44–0.64).

## 2026-11-22 00:12 — sensitivity of the final operator (sweep3), ablations, stability, last commitment items; operator installed

- **K20 round-2 table on op_F**: work/r2/sweep3/K20_round2.txt (k20_r3.sh, k20_r2_tab.py; cache gr_x1, each row = full run of the 38 women with one
  constant's defining line rewritten). Adopted 5/14/0/2/30. Rows that change the counts: E_SINGLE 0.25 (6/12), 1.0 (5/20, 4 false women);
  E_NEW 0.25 (7/14, w18 missed); Q_NEW double (7/14, w18 missed); D_ZONE 4 (5/15, w10), 8 (5/13); views ONE_TO_ONE off (5/16); RLOC 15 (10/6, w03 w31 missed),
  30 (5/18); KMIN 4 (8/12, w31 missed); RES 1.5 (5/15), 3.0 (5/16); S_TRACE -4 (6/15); ALPHA_E 0.001 (5/15); A_NEW 0.5 (5/15); EPS_GROUP 10 (4/14, w08 CC found);
  EPS_NEW 0.1 (5/18); temporal ONE_TO_ONE off (7/11); TOL_T 10 (4/14), 20 (5/13); RHO 0.5 (4/14); OLD_NIPPLE (4/14); TOL_V 25 (5/13).
  No change: E_PAIR, MU_MAX, RHO_MIN, T_MAX, A_MAX, R_LOC, SD_S, Z_INC, FAC, EPS_GROUP 0.1, EPS_NEW 0.001, Q_NEW half, ALPHA_E 0.05, A_NEW 2, S_TRACE -2, E_NEW 1.
- **Ablations (same table)**: no registered rule 4/17/0/3; no new-body rule 7/14/1 (w18)/2; frame rules never 4/15/0/3; frame rules always 5/13/0/2.
- **Harness fault**: SUP and CLEAR are defined on one line of groups.py; rewriting the line for one dropped the other -> NameError in every image -> empty answers
  (rows "37 missed / 0 false"). Those rows are invalid and not reported. Rerun on copies of op_F with sed (work/scripts/k20_r3b.sh): SUP 10: 5/15/0/2/30
  (+ w19 MLO (1229,3086) 0.81); SUP 20: 5/12/0/2/29 (- w02 MLO, - w25 MLO second answer); CLEAR 7: 5/14/0/2/29; CLEAR 14: 5/15/0/2/31. Table regenerated 00:09.
  SUP 20 scores better than the adopted 15 (class J, K22); not moved (protocol: no constant moved to a better-scoring value).
- **From scratch = cache** (work/r2/cmp_Fscratch_X1d.txt): 78/78 regions, 1306/1306 answers, max |dscore| 0; median 66.9 s per woman, max 145.7 s, max RSS 1.235 GB.
- **16-row trim** (work/r2/cmp_Ftrim_Fscratch.txt): 77 of 78 regions matched, 1288 of 1306 answers; w08 CC_recent (2806,1210) 4.23 appears (the missed target),
  w34 CC false region moves. Eval 4/14/0/2. Reading: w08 CC sits on a knife edge: the registration NFA of the pair is unchanged (1.47, unregistered), the
  constellation match of frame rule 'old' completes or not with marginal prior objects. Also found under EPS_GROUP 10, TOL_T 10, RHO 0.5, OLD_NIPPLE, FRAME_never.
- **K3 without (delta kept), on final** (work/r2/eval_Fdelta.txt): 5/14/0/3 (w38 added). With (bodies only, adopted): 5/14/0/2.
- **w08 MLO registration is wrong**: accepted at NFA_reg 0.74 with 2 landmarks; a 3.0 mm2 body is 15.2 mm from its like (k10_new_x1.txt). Conservative consequence
  (a wrong registration makes bodies look new/unmatched, cannot dismiss a group as unchanged unless members match within 2 mm by chance, P_c computed).
- **K20/correction 5 (KsigD)** work/r2/k20_ksigd.txt: at the run's threshold 89 vs 89 regions, 0 images differ; the "14 images" were the cache kept from score 0.
- **K22 RES by mixture** (work/scripts/k22_mix.py -> work/r2/k22_mix_x1.txt): residual after registration (NFA <= 1) = Rayleigh(sigma) matched + Poisson chance.
  Painted answers (211, 22 women): share matched 0.72 (0.62–0.80), sigma 0.83 mm (0.71–1.05); RES = 2 mm is the 0.95 quantile (0.84–0.98) of the matched component;
  bodies >= 1 mm2 (116): sigma 0.76, quantile 0.97; unpainted (170): matched 0.33, sigma 0.95; chance within 2 mm 0.02. Residual table: work/r2/k10_resid_x1.txt.
  TOL_T and RHO (frame rules, unregistered pairs only) keep their round-1 values; no mixture fit made for them (their residual is the nipple-frame error,
  round-1 quantiles); sensitivity above.
- **K7 validity** (work/r2/k7_nipple.txt): prominence vs deepest point: 152 images, median move 0.8 mm; moved > 5 mm in 9, > 10 mm in 5
  (w21 MLO_prior 192 mm, w19 MLO_prior 161, w19 MLO_recent 106, w13 MLO_prior 32, w22 CC_prior 13.5); prominence < 5 mm in 2 images (w19 MLO: 2.2, 1.1 mm).
- **K1 objects on the final cache** (work/r2/k1_objects_x1.txt): found by size (all 1330 strokes): <0.2: 0.00 (469); 0.2–0.3: 0.06; 0.3–0.5: 0.33; 0.5–0.7: 0.44;
  0.7–1: 0.55; 1–1.5: 0.69; 1.5–2.5: 0.88; >= 2.5: 1.00. Strokes >= 1.5 mm (158): one answer 132, several 11, none 15 (listed). Of E's 26 unanswered by the
  round-1 operator: 14 now answered, each by exactly one answer.
- **Operator installed**: operators/final = work/r2/op_F (8 modules, cmp identical); round-1 operator kept in operators/round1. Verification run from the images
  through operators/final started 00:10 (work/scripts/final_verify.sh -> work/r2/out_FINAL).
- Next: read verification; rewrite reports/FINAL_REPORT.md; memory.

## 2026-11-22 00:33 — ENTRY K12 (like with like between views): a measurement with its decision rule, before any number is seen
- K12 had not been built (found while listing the commitments for the report). Measurement: work/scripts/k12_measure.py -> work/r2/k12_measure_x1.txt.
- For every exam (recent and prior) the single-image groups (NFA <= 1) of CC and MLO; for every pair in the band (|nipple distances| <= TOL_V):
  dk = |ln(k_A / k_B)| (objects), dr = |ln(reach_A / reach_B)| (members' reach from the centroid), da = |ln((A_A + 0.1)/(A_B + 0.1))| (total area of the
  members' bodies, mm2). Populations: DESIGN-SAME = pairs of a prior exam with both groups on paint (the same calcium seen twice, as far as paint tells);
  CHANCE = a group of one woman with a group of the other view of ANOTHER woman, same round, in the band (exchange); reported only: pairs with both groups
  in target regions (recent), and the pairs that lift an answer in the final run (w34 CC rim + MLO target, w23, w12, the targets found by a pair).
- Decision rule: a likeness condition enters the pair test (pairs restricted to like groups, NFA_pair multiplied by the chance share of like pairs) only if,
  for one of the three statistics, the share of CHANCE pairs below the 0.9 quantile of DESIGN-SAME is <= 0.5 (the restriction is worth a factor 2).
  Otherwise not adopted and reported. "A pair never raises a benign single form": no handle exists (K5: thin-shell form recognises 0 objects; the
  lucent-centred form is defined on one body and used in K10 only; a group has >= 3 objects) — reported as not buildable on what K5 gave.
- Expected: dk and dr weakly informative (the two views find the group at different thresholds s; a projection changes the reach); da may separate
  coarse benign groups from fine ones. I expect the rule NOT to be met.

## 2026-11-22 00:36 — K12 measured (work/r2/k12_measure_x1.txt); the entry's rule is met by the letter for da; build entered before its run
- Installed operator verified end to end (work/scripts/final_verify.sh, from the images, no cache): 78/78 regions and all calcification answers equal to X1d
  (work/r2/cmp_FINAL_X1d.txt), 5/14/0/2/30 (work/r2/eval_FINAL.txt); median 48 s, max 106 s per woman; 1.236 GB.
- K12 measurement: 0.69 groups per image; pairs in the band: design-same 6 (!), recent on paint outside targets 1, both in targets 16, off paint 6, chance 380.
  Share of chance pairs within the 0.9 quantile of design-same: dk 0.51, dr 0.59, da 0.35 (quantile 0.78). Target pairs within it (reported only): 1.00, 0.94, 0.50.
  So the rule (<= 0.5) is met for da only, on SIX design pairs, and the reported-only target pairs say the design quantile under-covers real pairs (half fall outside).
- The rule was entered; I build it as entered: work/r2/op_K12 = op_F + LIKE: a pair is tested only if |ln((A_a+0.1)/(A_b+0.1))| <= DA_MAX = 0.78,
  and its chance factor f is multiplied by Q_LIKE = 0.35 (valid under the null whatever the power: the share of chance pairs passing is estimated on 380 pairs).
- What the listing of k12_measure says will happen (seen before the run, so not a prediction): the pairs lifting w34 CC rim (da 1.38) and w23 CC/MLO vessel (da 4.46)
  are not like; the w12 pair is like (0.19) and gains 0.46; target pairs not like: w02, w17, w23, w25, w27 (all answered alone). Unknown: pairs now between -0.46 and 0.
- ACCEPTANCE (before the run): adopted iff (i) no target region answered by the final operator is lost, (ii) no woman without targets enters, and (iii) the
  model's account stands: under the model the same group seen twice has like total area — but the target pairs (0.50 within) contradict the size of DA_MAX
  estimated on 6 pairs. If (i)-(ii) hold but the gain is only the removal of unlike false pairs, the step is reported as measured with its counts and NOT
  installed: a constant from six pairs whose power on the targets is one half is not an estimate, and installing it because the count improves would be search.
  [So: K12 is built and measured; installed only if it also FINDS something (a target pair raised above 0 by likeness) without (i)/(ii) failing.]

## 2026-11-22 00:41 — K12 run; Q_NEW interval; promotions apart
- K12 (op_K12, run K12, eval_K12.txt, cmp_K12_X1d.txt): 5/11/0/2/27. Removed: w34 CC rim (2069,1566), w23 CC (1987,1229) + MLO (2616,951) (and 3 regions on priors);
  nothing lost, nobody enters, NOTHING FOUND. By the acceptance written before the run: built, measured, NOT installed. Reason that stands on the model, not
  on the count: a real pair fails the likeness one time in two (target pairs within DA_MAX 0.50, n 16) and then loses its whole lift; one woman in 19 (w31) is
  found only by her pair; so on 30 women with regions the step costs about 30 x (1/19) x 0.5 = 0.8 missed women for about 2-3 false regions fewer — the wrong
  trade for the error that weighs most. DA_MAX rests on six pairs. Unfinished, named: a likeness that survives the two views finding different members
  (compare the bodies both views find, not the totals).
- Q_NEW (work/scripts/k22_qnew.py -> work/r2/k22_qnew.txt): 0.0231, 90 % Clopper-Pearson 0.0008-0.0720; with n_tested 8 (w18) the score 0.13 ranges -0.36..1.59:
  w18's diagnosis is inside the estimate's uncertainty. Stated in the report.
- Member promotions apart (work/scripts/r2_members.py -> work/r2/r2_members_X1d.txt): 972 own, 334 promoted; recent outside targets promoted 69 (4 on paint);
  in targets promoted 156 (109 on paint).

## 2026-11-22 00:52 — ROUND 2 REPORT WRITTEN; operator installed and verified
- `reports/FINAL_REPORT.md` = work/report/partA.md + partB.md + partC.md + partD.md (14,589 words; round-1 text kept as reports/FINAL_REPORT_round1.md).
  Sections: 0 summary, 1 images and model, 2 operator derived (Props 1–13), 3 constants (classes E/T/C/J, intervals, sensitivities with stage),
  4 results (ladder with odd/even, scores, operating point, paint), 5 errors one by one, 6 every commitment K1–K24 with status, 7 corrections /
  unfinished / rules from single errors, 8 provenance, 9 files.
- `operators/final/` = code of work/r2/op_F (state X1d), docstrings updated (AST equal otherwise); run from the images: 5 missed / 14 false /
  0 women missed / 2 false women (w12, w13) / 30 on priors (work/r2/eval_FINAL.txt; identical to X1d, cmp_FINAL_X1d.txt). No cache file in the directory.
- Added for the report: work/scripts/k23_tiny.py -> k23_tiny.txt (119 of 387); k21_R.py section C (K4: groups by k: k = 3: 10 groups, 5 answered,
  3 in targets, 2 not) -> k21_R_x1.txt (sections A, B unchanged).
- K12: built (work/r2/op_K12), measured 5/11/0/2/27, NOT installed (acceptance written before the run).
- Two helper agents check the numbers of the report against the files (read-only); corrections, if any, are applied to work/report/part*.md and the
  report re-assembled.

## 2026-11-22 01:05 — K5 "round or oval dense body" measured; ENTRY K13 fine detail (before its run)
- **K5, the part not yet built** (k5_round.py -> work/r2/k5_round_x1.txt). Form: body >= 1 mm2 (also 0.5), elongation <= 2, not lucent-centred
  (the "filling" column is uninformative: the axes are those of the body, the area that of the filled extent; smoothness is NOT measured).
  The form is the ordinary form of a calcification of that size: 0.71 of the bodies >= 1 mm2 inside target regions (15 of 21), 0.80 / 0.85 of
  painted bodies outside target regions (recent / prior), 0.52-0.53 of unpainted ones. Rule "such an object gives no members" on the 46 answered
  single-image groups of the recent images: takes members from 7 target groups and 2 others; leaves fewer than 3 members in 2 target groups
  (w09 MLO, the only true region of w09: a woman missed, on S's must-not-lose list; w31 CC) and in no false group. At 0.5 mm2: 3 target groups
  (w01 CC too), no false one. REFUTED by its acceptance test; not built into the operator. (w18's body is not of the form: elongation 2.1 / 1.6.)
- **ENTRY K13, statistic of fine bright detail without separated objects** (the part of K13 not yet built; S §3 E). A measurement with its rule.
  Source: M3 (calcium = thin bright detail shorter than L) without the grain step: a cloud of unresolved specks has no separated maxima.
  psi(p) = W'(p) - gamma_L(W')(p) where W' >= H1 (thin top-hat minus its diameter opening at L = 15 px: the thin detail that belongs to no
  structure of extent >= 1 mm), 0 elsewhere; U1(c) = mean of psi over D(c, 1.5 mm); U2(c) = mean of W'+ over the same disc (all thin detail).
  Independent discs = local maxima of U at distance >= 2 rho, centre in the zone. For each target region of the recent images: rank of its
  best disc among the image's independent discs outside target regions, and among those of the band |nipple distance - its own| <= 20 mm
  (the most favourable band a transfer could open). Under "the region is like the rest", P(rank 1 in the band) = 1/(n_band + 1).
  Rule, stated before the run: a transfer by fine detail (answer the band's top disc when it beats every disc of the band, at the level
  measured on the bands of priors) is built ONLY IF a missed target (w01 MLO, w03 MLO, w08 CC, w09 CC, w11 MLO) or w18 CC ranks first in its
  band; otherwise the commitment is reported as measured, with the ranks. Expected: w11 MLO not first (faint; fibre crossings also give psi).
  Constants: rho 1.5 mm (the commitment's 1-2 mm), L 15 px (the middle length of the operator), band 20 mm (TOL_V). No constant is tuned.

## 2026-11-22 01:16 — K13 fine detail measured (ranks); ENTRY of the transfer test and of the null of the statistic (before their runs)
- k13_detail.py -> work/r2/k13_detail.txt (39 target regions of the recent images). U1 (thin detail in no structure >= 1 mm, mean over a
  disc of 1.5 mm): of the 34 regions the operator finds, 26 are FIRST among the independent discs of their band (median 110 discs) and 20 first
  in the whole image; U2 (all thin detail): 10 and 6. The five missed: none first; w01 MLO 2nd of 103, w11 MLO 3rd of 55, w08 CC 5th of 157,
  w09 CC 12th of 90, w03 MLO 24th of 119 (U1). w18 CC: first in its band and in its image (U1); w18 MLO 14th (U1), 2nd (U2).
  SURPRISE: I expected fibre crossings to swamp the statistic; they do not. The amount of structure-free thin detail in a disc marks the
  targets the operator already finds about as well as its groups do, without separating a single object.
- The entry's condition (a missed target or w18 CC first in its band) is met by w18 CC only, which the new-body rule already answers. A
  transfer that answers the band's top disc cannot answer any of the five missed targets (none is first). I build the test and measure it
  outside the operator, as entered; what follows is written before that run.
- ENTRY (test). Per image: independent discs of U1 (local maxima at >= 2 rho, centre in the zone), z = (U - median)/(1.4826 MAD) over the
  image's discs. Null tail G(z): pooled z of the discs of the 76 prior images holding no paint (design material). Transfer: for an answered
  region A, the band |nipple distance - x_A| <= 20 mm of the other view of the same exam; if the band holds no answered region, its top disc
  is answered when NFA = n_band G(z_top) <= 0.5 (the allowance of the other families). Measured: (i) the number of transfers on the priors
  and on the women without targets (false by construction off paint); (ii) on the women with targets: which, in a target region or not.
  Also measured, because the ranks call for it: the top z of an image on priors / women without targets / target regions (is U1 a detector
  on one view?). Decision stated now: the transfer enters the operator only if (ii) answers a target region not otherwise answered with (i)
  within the allowance (0.5 per exam); from the ranks I expect it answers none. A single-view test on U1 is NOT entered in this round
  whatever the table shows: it would be a new family designed after seeing its statistic on the target regions; it is reported as measured.

## 2026-11-22 01:08 — K13 transfer by fine detail: run, REFUTED by its acceptance, not installed; fact-check corrections of the report
- (Clock note: the headers "00:52", "01:05", "01:16" above were written from estimates and run ahead of the clock by about a quarter of an hour;
  `date` at the "01:16" entry read 01:00. The order of the entries in this file is the order of the work.)
- k13_detail2.py -> work/r2/k13d/ (discs of all 152 images); k13_transfer.py -> work/r2/k13_transfer.txt. Null: 29421 unpainted discs of the 76
  priors (z quantiles 0.99: 2.66, 0.999: 3.97).
- B (the entered test). Priors: 11 answers with an empty band on the other view -> 6 transfers (2 on paint), all off target by construction
  (0.16 per exam; allowance 0.5). Recent exams: 18 answers with an empty band -> 2 transfers, w08 CC (3237,1828) and w14 CC (2289,1160),
  NEITHER in a target region; the five missed targets: w01 MLO band top elsewhere (NFA 0.535), w11 MLO 1.54, w09 CC 1.35, w03 MLO 1.59,
  w08 CC band top is the false transfer. As expected from the ranks. DECISION as entered: not installed (no target answered, two false added).
- A (one view, measured only). Top disc of an image at NFA1 = n G(z) <= 0.05: priors 10 of 76 (7 on paint), recent of women without targets
  4 of 38 (2 on paint: w35 MLO, w37 CC; off paint w24 CC, w10 CC), recent of women with targets 18 of 38 (16 in a target region, 1 other
  paint, 1 off paint w03 CC (3045,48)). U1 marks calcium; it does not tell a target from benign calcium: as a family of its own it would add
  four false women. Not entered (as stated before the run); reported as measured and as unfinished work.
- K5 round/oval (k5_round_x1.txt) and K14 pectoral corner (k14_zones_x1.txt) written into the K table of the report.
- Fact-check of the assembled report (two read-only agents): corrections applied in work/report/part{A,B,C,D}.md (counts of the recalibrations
  5/9/17; reading counts 6 segments, 3 unclear; k18_iso2 n 311/155; k10_grown citation; S's coordinates; spread of ln b from the final cache;
  time13.txt; 0/30 = 32 less w18's two ring pieces; false-new rate by area bin; eval_Fdelta citation; k9_size_b2 (k9_size_b3.txt holds only
  a traceback and is not cited); K8 citations; disp1 at r = 1 mm). Backups part?.bak.

## 2026-11-22 01:21 — ROUND 2 CLOSED: report re-assembled after the corrections; operator re-verified
- K13 fine detail and K5 round body are in §6 of the report with their numbers (k13_detail.txt, k13_transfer.txt, k5_round_x1.txt); K14 row
  states the measured pectoral corner (0.56 of the zone's density: a zone null there would not remove a group). Unfinished work (ix) added.
- operators/final/operator.py: ONE line added at its top (if the file is imported under the name `operator` before the standard module is
  loaded, it lends the standard names: `from _operator import *`); source: my own k13 test crashed in that load mode (circular import through
  collections). Inert in every other load mode. Tested: work/scripts/final_modeb.py -> work/r2/final_modeb.txt (w18, w23: same answers as
  X1d). The other seven files are unchanged (cmp with work/r2/op_F).
- Re-run end to end from the images (final_verify.sh): 78 of 78 regions and 1306 of 1306 calcification answers identical to X1d
  (work/r2/cmp_FINAL_X1d.txt); 5 missed / 14 false / 0 women missed / 2 false women (w12, w13) / 30 on priors (work/r2/eval_FINAL.txt,
  identical to the earlier one, kept as eval_FINAL_prev.txt); median 44 s, max 95 s per woman (four at a time), 1.18 GB. No cache file in
  operators/final (a __pycache__ written there by my k13 scripts was removed; run scripts that import it with PYTHONDONTWRITEBYTECODE=1).
- reports/FINAL_REPORT.md = cat work/report/part{A,B,C,D}.md; words by wc -w: see below. work/r2/k9_size_b3.txt holds only a traceback; the
  data are in k9_size_b2.txt (cited).
  words: 14979

## 2026-11-22 05:45 — ROUND-2 REVIEWS RECEIVED; REBUTTAL WRITTEN (reports/RESPONSE_2.md); no operator or report change
- Reviews: reports/REVIEW_{M,E,P,S}_2.md; organiser's run organiser_runs/round_2/ = 5/14/0/2, no crash, 85.3 s, 1319 MB (as the report).
- Checks for the rebuttal (work/scripts/resp2_checks.py -> work/r3/resp2_checks.txt; records only, no image run):
  w19 CC (992,3320) answered 22.1-22.4 through stage A, no answer within 19 px from B1 on (lost with the BODY, not a margin);
  E's four sharp bodies (w03 MLO prior, w26 MLO prior, w35 CC/MLO prior): a grain at stage A (-2.8..-6.3), no row from B1 on;
  k21_R_x1 list: 11 groups m = k, 8 answers, 6 in targets (summary line's second 8 is a print error); w36: no line in the time-rule logs, best recent -0.29;
  w08 CC single 1.62 (4.23 = with its pair); w10 ladder as E says (K14 0.25 still false; K6 out; K21 back 0.16; K15 out).
- Withdrawn statements of the report: K14 "same margin at the field border" (one element only: detect.py l.173 pads with 'edge'); "matching one to one"
  (extent clause is not; code != Prop. 10(a); w38 dismissed for an unproved reason); "moved regions of score below 1.5" (10 of 26 >= 1.5).
- Model changes announced: M8'' (unchanged = counterpart counted once AND no more calcium at the place); M5' extended (pedestal + lucent centre = one object;
  fragments inside one prior extent = one object in time; flat body = aggregate); M3' restated for G* (edge width out); carrier statement; muscle as edge.
- Adoption rule from now on: statement first, null calibrated on design material, direction argued from images; the count on the 38 women is reported, does not decide.
- COMMITMENTS L1-L20 (each: entry file before its run with `date` + operator hash; built, measured, reported whether adopted or not):
  L1 amount at the place (veto of dismissals; kappa = 0.99 quantile of residue in calcium-free design discs; reversed null, 0.95; else M's member growth test)
  L2 traces counted once, extent as unit in time, P_c out, Prop. 10 reproved    L3 level P_e + pi(NFA_reg) replaces eps = 1 and EPS_NEW
  L4 T_MAX/A_MAX uncensored search, RES fixed point, local alignment on matched bodies   L5 TOL_T, rho by mixture on unregistered design pairs
  L6 new body: q(size), weights 1/(i(i+1)) largest first, ring pieces counted as the rule counts   L7 share of new members as a factor (measurement)
  L8 pedestal + lucent centre = one object before groups   L9 height vs width: aggregate counts as several (P's measure on operator's bodies first)
  L10 body: M3'/Prop 7'(b) rewritten, 0.9 vs 1.69 reconciled, G0 swept/estimated, five bodies lost at B1 explained (b_G contaminated? border-cut body?)
  L11 muscle as object + cut = censoring only, zone not at a cut; removed answers listed with paint   L12 carrier: tube at own scale, continuation, strip family
  L13 pair step restated; three likenesses on exchange + prior pairs (>= 0.9 design-same pass, <= 0.5 exchanged, n >= 20)
  L14 T0 by GoF estimator, tables re-estimated   L15 W_SE/H1/H0: cause of steepness on w03, w08, w11; interval from PSF and noise
  L16 sensitivity on the final operator with tables re-estimated, all constants; missing constants; classes corrected; FAC without target bodies
  L17 score ranges (own woman left out, trim, T0 step, G0 +-0.5); prediction that can miss; what holds each margin woman; w11/w03 MLO look-alike count
  L18 protocol (adoption by calibration; dated entry files; ledger in §4.2; no estimator on target material)   L19 recall like with like, re-reading   L20 report corrections
- Will not do: move a constant to a better count (G0 3.5, H0 2.0, T0 4.5, TOL_T 10, RHO 0.5, EPS_GROUP 10, pad False); rules chosen after seeing (P's 90%-on-a-line,
  S's track rule, K12 on its count, M's pair condition on its count); levels from referees' in-sample tables; member-passes-alone gate; size/calibre discard;
  amount creating answers; U1 transfer, noise map, shared profile, correlation matching, thin-line vessel; design against w28 CC, w14 MLO, w25 MLO, w34 CC lesion, w03 MLO.
- Order for round 3: L2, L11, L16, L20, L18 -> L1, L3-L6 -> L8-L10 -> L12 -> L13-L15 -> L7 -> L17, L19.
