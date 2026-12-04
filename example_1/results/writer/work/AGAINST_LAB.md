# The lab's claims against my reading of the code (Step 2)

Source of the claims: `lab/reports/FINAL_REPORT.md` (§1.4 model, §2 propositions, §3 constants). My reading: `work/MODEL_FROM_CODE.md`,
written before. Verdicts: AGREE; FALSE (with what is true); NOT WHAT THE CODE DOES; UNPROVED (kept as an index and measured);
OPEN (I could not settle it; not adopted). "How": P = proof (in REPORT.tex), C = the code, M = a measurement on the training
data (script in `scripts/`, output in `work/`).

## 1. The model

| Lab | Claim | Verdict | How |
|---|---|---|---|
| M1 | field, breast, structures add | AGREE as an assumption on J to first order. The report states a 2 mm + one-element margin "at the field border"; the code censors one structuring element (5 px of the octave) at the border of the crop, which is the field trimmed to a multiple of 16 px (up to 15 px more), and the 2 mm band and the 6 mm zone follow the mask edge only where the breast ends inside the field (`np.pad(mm, 1, 'edge')`). | C (`detect.py` grains); M (`h_body_loss`: w19 CC, a painted calcification within the 12 px excluded at the field border, centre 7 px from it, has no grain) |
| M2 | noise scale depends on the grey level only | PARTLY. Equalisation brings the scale to 1.01 (oct 0) and 1.03 (oct 1) and halves its spread over 5 mm blocks (q95/q05 2.75 -> 1.40 at oct 0, 3.27 -> 1.91 at oct 1), but the remaining scale depends on the place (Spearman -0.23 with level, +0.21 chest-to-nipple) | M (`m_noise.py`) |
| M3 | grain: thinner than 5 px at one of 4 octaves | AGREE as a definition; the size 5 has no derivation (the lab says so) | C |
| M3' | body: a set with a border as sharp as the detector allows | NOT WHAT THE CODE DOES. The code tests the gradient G* = h/e (height over edge width) for rarity among the chains of the image; it never tests the width e. A high soft bump passes, a low sharp body fails (w35 MLO prior: edge 2.45 px, normal, height 12 against 26: no body). | C (`body.py`), M (`h_body_loss`) |
| M4' | tissue grains: one tail G per cell, scale b per image | AGREE as a model; G is estimated on the 76 prior images, so the 76 recent images of the same 38 women are not independent material | C, M (`m_tissue.py`) |
| M5' | one calcification = one object | FALSE in known cases (rims, lucent-centred bodies, large strokes: several objects) | M (`m_paint.py`) |
| M7 | a target is a group of >= 3 objects in a disc of 1-8 mm rare under two nulls | AGREE as the definition the code uses; single bodies need the new-body rule | C |
| M8' | time: an unchanged structure keeps its objects at the same place after one rigid displacement | AGREE as an assumption; "the same place" within RES = 2 mm | M (`m_time.py`) |
| M9 | views: same distance to the nipple within 20 mm, views independent under the null | AGREE as an assumption | M (`m_views.py`) |

## 2. The propositions

| Lab | Verdict | Remark |
|---|---|---|
| Prop. 1 (anamorphosis commutes with flat operators) | AGREE | exact in the code too: interpolation and rounding to float32 are non-decreasing maps |
| Prop. 2 (top-hat bounds) | AGREE | proof checked |
| Prop. 3 (stability of dynamics) | AGREE | cited theorem; gives a deterministic statement for a bounded perturbation, noise is not bounded |
| Prop. 4 (selection by dynamics) | AGREE for T_L before the crossing correction | the corrected contrast is evaluated on the ring of each maximum, so T^x(q*) >= T^x(p) is not implied |
| Prop. 5 (length contrasts) | AGREE | |
| Prop. 5' (crossing) | FALSE as stated for the code; true statement proved (report Prop. 6) | With the code's windows (arm 2 at 60 degrees or more from arm 1, third reading at 30 degrees or more from both) the proof needs strips whose arms are each read within one window; crossing angle 60 degrees, not 30. A single strip 3 px or wider is read outside the windows and the correction subtracts its own height (Prop. 6 ii). Measured (`m_cells.py`, `fig_front1.py`): l3 > 0 for 56 % / 33 % / 11 % of the grains with W >= 4 at L = 8 / 15 / 30; in w25 CC 218 of 220 grains that lose 3 units have l3 beside an arm. Effect on objects: 127 fine answered objects with it, 134 without; at the paint 25 = 25 (S >= ln 7), 304 against 325 (S >= -3). Code left as it is. |
| Prop. 6 (shrinkage) | AGREE | normal-normal posterior; 1.44 = 1/ln 2 checked |
| Prop. 6' (<= e^-s per cell; 6/7 at ln 7) | AGREE given G, b and N known; the lab does not say that every answered fine object lies beyond the end of the tables G_SHAPE, on a linear continuation (slope 0.40 to 0.87 against 1 for an exponential): 127 of 127 (`m_cells.py`) | measured away from paint: 0.37 +- 0.10 (recent, women without targets), 0.61 (prior, same), 0.82 +- 0.21 and 0.79 (women with targets) against 0.857; "material that did not enter it" is the recent images of the same women |
| Prop. 7 (half height) | AGREE | definition of the dynamics |
| Prop. 7' (a) coarea | AGREE | the 4-neighbour edge count times pi/4 is the length only in the mean over directions: ratio in [0.785, 1.11] (proved) |
| Prop. 7' (b) half-height line, G* = h/(s sqrt(2 pi)) | AGREE for a straight edge | what follows from it is that G* measures h/e; the lab's reading "sharp border" needs e, which is not tested (see M3') |
| "at most one tissue chain per image passes S_G >= 0" | FALSE as measured | bodies away from paint: 3.2 to 4.7 per image; 1.69 +- 0.47 in the 16 images of the four women without paint (0.69 per image with S_G >= ln 7 against 1/7 under the exponential null). The lab's "0.9" is the count with S >= ln 7. Whether these bodies are unpainted calcium is OPEN (no reading available to me beyond looking at them: fig. in the report) |
| Prop. 8 (groups) | AGREE, first pass only | code caps the area share at 1/2 (anticonservative only for a zone under 2 x disc area) and floors areas at 1 mm2 |
| Prop. 9 (registration) | UNPROVED as stated | (i) with a hard core the prior landmarks are not Poisson; the exact single-disc probability is n_q pi RES^2 / A, not 1 - exp(-.) (corrected, C2); (ii) the binomial tail then needs negative dependence of the occupancies, not proved; (iii) N_T does not bound a continuum. Kept as an index, calibrated on foreign pairs (`m_time.py`) |
| Prop. 10(a) ("was there") | NOT WHAT THE CODE DOES, and the proof fails for it | the code's n_old counts members inside the extent of a prior body, several members on one body, while p_i ignores the prior radii; and "the matching can only lower n_old" bounds the wrong way when extents are added. Replaced (C3) by two proved statistics |
| Prop. 10(b) (exchangeability) | NOT A TEST AT A LEVEL; nearly idle | the threshold 1/2 is a decision at even odds, no error bound. In the lab's run 29 groups reach the rule, five have P_e <= 0.01, four are dismissed (w09 CC, w25 CC, w38 CC, w38 MLO) and P_c decides one: the strongest group of w23 CC (P_e 0.0023, 7 new, P_c 0.007), in a target, kept (`lab_rule.py`). Under the proved test (C3) three have P_e <= 0.01, two are dismissed (w09 CC, w25 CC) and P_c decides the same group (k 11, nu 4, P_e 0.0099, 7 new, 0 gone, P_c 0.007) (`m_time.py`). An earlier version of this line said P_c decided none in the lab's run; that was wrong |
| "The matching is one to one in both exams" | FALSE | one to one only among the objects not inside an extent |
| Prop. 10' (stable) | AGREE | says nothing about changed groups (the lab says so) |
| Prop. 11 (new body) | AGREE (it is a definition of an expectation) | Q_NEW = 1.5/65 from one event; answer iff n <= 10 bodies tested |
| Prop. 12 (pairs) | AGREE; proof completed (lower set) | the remark "since f <= 0.45 every pair passes" is false as a number (f up to 0.470 over the 21 pairs in band, 0.625 over the 39 candidate pairs; `m_views.py`); the true statement: pair score >= -log10(2f), so every pair of groups with NFA < 1 is answered when f <= 1/2 |
| Prop. 13 (members, mu <= 1) | AGREE as a definition | 334 of the 1306 answered calcifications are promoted members; as many away from paint as the others |

## 3. Constants: origin

Classes: E estimated from the data by a stated estimator; D derived (follows from another constant or from a count); J judgement
(no derivation; the report says what the operator's answer depends on). The lab's table (§3) agrees with the code for every
value. Disagreements on the origin:

| Constant | Lab | Mine |
|---|---|---|
| T0 = 4 | "where the scale stops depending on the threshold" | J: the lab's own figures (b falls 20 % from 3 to 4, within 8 % to 6) do not single out 4 |
| RES = 2 mm | 0.94 quantile of a fitted mixture | J: the fit was made on answers of the operator after the constant was in use; matched residuals have median 0.84 mm, q95 1.87 mm, cut at 2 mm by construction (`m_time.py`) |
| N_T = 9225 | count of displacements | D as a count of cells of 2 mm and 1 degree; it does not bound a continuum, and the index is calibrated by measurement: foreign pairs pass NFA_reg <= 1 / 0.1 / 0.01 in 9.0 % / 1.7 % / 0.25 % of 2812 (`m_time.py`) |
| Q_NEW = 1.5/65 | measured "on material without targets" | E on the training women, one event; the same women the rule is evaluated on |
| A_NEW, FAC, TOL_T, RHO, SD_S, Z_INC, TOL_V, CLEAR, SUP, R_LOC, D_ZONE, MARGIN, W_SE, H1, H0, G0, TB, LS, ring radii, landmark levels, E_SINGLE, E_PAIR, E_NEW, ALPHA_E, EPS_GROUP, EPS_NEW, S_TRACE, S_GROUP, SMIN, KMIN, RADII, THS, L_SAT, HOLE_MM2, BODY_MAX_MM | mostly J in the lab's table, some "measured" | J, each with its role in the report; those absent from the lab's table (TB, GRID, SMIN, dead-row test, ring step, landmark levels) are added |
| B_PRIOR, G_SHAPE | estimated on the 76 priors | E; I did not re-estimate them. (Corrected after the review, 2026-11-22: the reason first written here, "the lab's scripts are read-only and the estimate needs the paint", was no reason. The lab's scripts were then run again from the lab's caches, `scripts/lab_estimates.sh`, `work/check_lab_estimates.md`, and give the values in the code for B_PRIOR, G_SHAPE, Q_NEW and SD_S. B_PRIOR uses all grains of the 76 prior images, paint included; G_SHAPE the tissue grains away from the paint; Q_NEW and SD_S are not from the 76 priors, see the report, Sections 3.10 and 4.) |
| "rules designed on material without targets" | claimed for K10, one-to-one, frame rules, EXTENT | FALSE by the lab's own later admission (RESPONSE_2, list A): they came from reading the errors on these women |

## 4. Statements of the lab's report that are false or withdrawn (list A of RESPONSE_2, checked against my runs where I could)

- delivered result: 5 targets missed / 14 false regions / 0 women missed / 2 women false: AGREE (`evaluate.py` on `work/runs/lab`; identical to the organiser's outputs).
- the bootstrap "0 missed women" prediction: withdrawn by the lab; not used.
- "20 target groups reach a time rule": 16 (lab's correction; my log of the lab run: 29 groups reach the registered rule, 16 in targets).
- run time and memory: measured by me on the final operator (`work/runs/final`, internals `time`, `maxrss_mb`).

## 5. Open (not adopted)

- whether the bodies found away from paint are calcium (the body null cannot be checked without a reading);
- whether the rule "was there" would hold on women other than these 38: its false rate on foreign pairs is measured, its power rests on the two groups it dismisses on these women (w09 CC in a target, w25 CC outside);
- every remedy proposed by the referees after the delivery (L1-L20 of RESPONSE_2): none is built, none is adopted here.

## 6. Added after the definitive run (session 3)

| Lab | Verdict | Remark |
|---|---|---|
| Prop. on the rule `old` (constellation, NFA_match <= 1) | PROVED with a different area; threshold idle | the lab's bound uses the area (k-1) pi rho^2, which holds only for members more than rho apart; in general k pi rho^2, a factor under e (report Prop. 15). The disc area A can exceed the breast part it stands for. The threshold 1 bounds nothing: the two groups it removes on these women have NFA_match 0.0032 (w08 CC, three members) and 0.040 (w34 CC). Measured on foreign priors: `old` 0.26 %, `stable` 0.99 +- 0.20 %, either 1.07 % of 2331 tests (`m_time.py`) |
| "the time rules remove tissue groups" | PARTLY | of the 63 groups of the recent images five are removed, two of them in targets (w08 CC, w09 CC), three outside (w25 CC, w30 CC, w34 CC). Without the prior exam: 1 / 4 / 5 / 18 against 0 / 3 / 5 / 16 (`m_notime.py`): the gain of time is w18 (new body) and two false regions, its cost two targets |
| "the second view gains targets" | PARTLY | without pairs: 1 / 3 / 7 / 11 (`m_nopair.py`): the pair finds the two targets of w31 and answers five false regions; 19 of 21 targets with a pair score are found alone as well. Exchanged women: 0.0185 +- 0.0037 pairs outside targets per exam against 0.079 within women (`m_views.py`) |
| group nulls (uniform objects) | FALSE for tissue, conservative under its own null | pair correlation 3.4 under 1 mm, 1.7 at 4-8 mm; relocated objects give 0.011 groups per image at NFA < 1 against a bound of 1 (`m_groups.py`) |
| registration index after C2 | index grows by 1.001 to 1.07, no pair changes side | 34 of 76 pairs at NFA_reg <= 1, 11 at <= 0.01 (`m_time.py`) |
