# N2: numbers of sections 32_groups, 33_time, 34_views_decision traced to script outputs

Scope: `writer/tex/32_groups.tex`, `writer/tex/33_time.tex`, `writer/tex/34_views_decision.tex` (line numbers are those of the
tex files as they are now). I did not read `writer/work/check_numbers_A.md` or `check_numbers_B.md`.

## What was done

- Read the three tex files; the outputs `writer/work/{m_groups.txt, m_groups_final.txt, m_tissue.txt, m_tissue_final.txt,
  minimal_group.txt, minimal_group.log, fig_back1.txt, fig_back1_notes.md, fig_back2.txt, fig_back2_notes.md, m_time.txt,
  m_views.txt, eval_final.txt, data_overview.csv}`; the operator `writer/operator/{groups,temporal,views,operator,detect}.py`;
  `lab/reports/FINAL_REPORT.md` and `FINAL_REPORT_round1.md` (grep for the numbers the text attributes to the lab).
- No script of the writer was run, nothing was written outside `writer_review/`. The only computation: arithmetic in python,
  run from `/tmp` with `PYTHONDONTWRITEBYTECODE=1 python3 -B -c "..."` (scipy.stats `beta`, `math`). Every result of that is marked
  DERIVED with the computation.
- X.txt vs X_final.txt:
  - `m_groups.txt` header (line 1): `runs = .../writer/work/runs/lab; operator = .../writer/work/variants/lab`.
    `m_groups_final.txt` header (line 1): `runs = .../writer/work/runs/final; operator = .../writer/operator`. `diff` of the two
    files: only line 1 differs. All numbers below are cited from `m_groups_final.txt` (the one made from runs/final). They are the
    same in both files.
  - `m_tissue.txt` header: `runs=writer/work/runs/lab`. `m_tissue_final.txt` header: `runs=work/runs/final`. `diff`: only line 1
    differs. Cited from `m_tissue_final.txt`. Same in both.
  - `minimal_group.txt` and `minimal_group.log` (both `runs = work/runs/final`) differ in line 15 (centre position) and in
    the smallest-k tables. The two numbers the text uses (lines 1-2: 152 images, smallest zone 5385 mm2) are the same in both.
- Abbreviations: G = `writer/work/m_groups_final.txt`; MT = `writer/work/m_tissue_final.txt`; MG = `writer/work/minimal_group.txt`;
  FB1 = `writer/work/fig_back1.txt`; FB1n = `writer/work/fig_back1_notes.md`; FB2 = `writer/work/fig_back2.txt`;
  FB2n = `writer/work/fig_back2_notes.md`; T = `writer/work/m_time.txt`; V = `writer/work/m_views.txt`;
  E = `writer/work/eval_final.txt`; DO = `writer/work/data_overview.csv`; LAB = `lab/reports/FINAL_REPORT.md`;
  op/ = `writer/operator/`.
- Conventions:
  - A value given with fewer digits than the output is MATCH when it is the conventional rounding of the printed value. Where the
    printed value ends in 5 exactly at the next digit, the note says so.
  - Woman identifiers (w09, w25, ...) are named in the row of the number they come with. They do not get rows of their own.
  - Index/exponent symbols of pure notation do not get rows: $x_1$, $e_j$, the 2 of a square, $[0,1]$ as the range of a
    probability. The same holds for words like "two views" / "both exams" that name the structure of the problem. Numerals inside
    formulas that encode a constant or a detail of the code (e.g. the $-1$ in $\Bin(n(s)-1,\cdot)$) do get rows and are checked
    against the code. Proof steps get DERIVED rows.

## Rows that are not MATCH

| tex:line | phrase | source and value | verdict |
|---|---|---|---|
| 32:31 | "the two target regions (yellow)" (caption, `\src{scripts/fig_back1.py}`) | not printed in FB1. Found in FB1n:18 "Yellow: target regions (2 on this image)"; DO:98 (w25 CC_recent, n_regions = 2); V:20 "w25: CC targets 2" | NOT FOUND (in fig_back1.txt) |
| 32:39 | "(about 1.1 mm)" for the grid of 16 px | MG:15 "grid pitch 1.120 mm" (w09 CC_prior, px 0.07). DO: 122 images have px 0.07 mm (16 px = 1.120 mm) and 30 images have px 0.065238 mm (16 px = 1.044 mm, DERIVED 16 x 0.065238) | SCOPE (1.1 holds for the px-0.07 images; the other 30 images have a 1.04 mm grid) |
| 32:39 | "the largest disc has 201 mm2" (sentence with `\src{scripts/minimal_group.py}`) | not in MG / minimal_group.log. DERIVED: pi x 8^2 = 201.06 (op/groups.py:14, largest radius 8.0) | NOT FOUND (in minimal_group output); DERIVED value 201.06 |
| 33:65 | w25: "P_e = 1.4 x 10^-3" (caption) | FB1:56 "P_e 0.00145" | ROUNDING: the printed value is 1.45e-3; rounding it half-up to 2 s.f. gives 1.5e-3, the text has 1.4e-3. The unrounded value is not printed |
| 33:73 | w25 CC: "P_e = 1.4 x 10^-3" | T:168 "0.00145" | ROUNDING (same as 33:65) |
| 33:107 | "window of 10 mm" (caption, `\src{scripts/fig_back2.py}`) | not printed in FB2. Found in FB2n:31 "(a) J, 10 mm square about the place" | NOT FOUND (in fig_back2.txt) |
| 34:37 | "with tau = 1 the bound is f*, about 0.3 to 0.5 pairs per exam" | f* (the largest beta_B over the tests of an image) is printed by no script. Closest: V:33 f of the 39 candidate pairs (q25 0.274, median 0.314, q75 0.396, max 0.625) and V:34 f of the in-band pairs (max 0.470) | SCOPE (the printed f is beta at the pair's groups, not the maximum over the tests of an image) |
| 34:46 | "more than 5 mm in the others" | V:27 "under 5 mm (incl. 0): 1", so the other 75 images are >= 5 mm. Strictly > 5 is not printed | SCOPE (output gives >= 5, text says > 5) |

There are no MISMATCH rows. The DERIVED rows (recomputed by me, all agree with the text) are in the full table. Their list:
32:11 (77), 32:19/21/23 (proof), 32:35 (>= ln 7), 32:37 (four points), 32:45 (comparisons with the bounds; factor near 100),
33:22 (2.9; 37 women; one in eleven), 33:26 (nu = 1 example), 33:42 (proposition), 33:71 (both gaps), 33:88/93/96 (proof and e),
33:102 (n_t <= 10), 33:111 (0.072; three times), 34:7/14/29/32/35/37/52/56 (identities, 40 mm, 1.5, tallies 9 and 7).

## Full table

### 32_groups.tex

| tex:line | phrase | source and value | verdict |
|---|---|---|---|
| 32:5 | "at 6 mm or more from its edge" | op/operator.py:37 D_ZONE = 6.0; op/operator.py:56 Z = geo['d'] >= D_ZONE | MATCH |
| 32:5 | thresholds {-3, -1.5, ..., 12} | op/groups.py:16 THS = -3.0 + 1.5 j | MATCH |
| 32:5 | "(11 values)" | op/groups.py:16 range(11) | MATCH |
| 32:5 | radii {1, 1.4, 2, 2.8, 4, 5.6, 8} mm | op/groups.py:14 RADII | MATCH |
| 32:5 | "(7 values)" | op/groups.py:14 (7 entries) | MATCH |
| 32:5 | R_loc = 20 mm | op/groups.py:15 RLOC = 20.0 | MATCH |
| 32:9 | P_g = P(Bin(n(s)-1, p_g) >= k-1) | op/groups.py:51 binom.logsf(k-2, ns-1, pg) = log P(X >= k-1) | MATCH |
| 32:9 | P_l = P(Bin(m-1, p_l) >= k-1) | op/groups.py:54 binom.logsf(k-2, m-1, pl) | MATCH |
| 32:11 | NFA = 77 n(s) max(P_g, P_l) | op/groups.py:54,56 max of the two log tails + log10(ns x 7 x 11); 7 x 11 = 77 (python) | MATCH (77 DERIVED = 7 x 11) |
| 32:13 | "Only tests with k >= 3" | op/groups.py:17 KMIN = 3; :50 | MATCH |
| 32:13 | "on scales of 20 mm and more" | op/groups.py:15 RLOC = 20.0 | MATCH |
| 32:19 | "Since NFA >= 77 n(s) P_g" | from eq. 32:11 | DERIVED |
| 32:21 | eps / (77 n(s)) | from eq. 32:11 | DERIVED |
| 32:23 | "the n(s) centres, the 7 radii and the 11 thresholds gives at most eps" | n(s) x 7 x 11 x eps/(77 n(s)) = eps; op/groups.py:14,16 | DERIVED; constants MATCH |
| 32:26 | "if its NFA is below 1" | op/groups.py:88 `if not res[j,0] < eps`, eps = 0.0 on log10 NFA (op/groups.py:77) | MATCH |
| 32:26 | score -log10 NFA | op/operator.py:60 score = -r['lp'] | MATCH |
| 32:26 | "within max(10 mm, r) of c" | op/groups.py:18 CLEAR = 10.0; :95 max(CLEAR, r) | MATCH |
| 32:26 | "within 15 mm of an earlier one is not kept" | op/groups.py:18 SUP = 15.0; :92 kept only if > SUP | MATCH |
| 32:31 | "the 126 objects with S >= -3" | FB1:3 "with S >= -3: 126" | MATCH |
| 32:31 | "the two target regions" | not in FB1; FB1n:18 "(2 on this image)"; DO:98 n_regions 2; V:20 | NOT FOUND (in fig_back1.txt) |
| 32:31 | "the three groups" | FB1:5-7 groups 1, 2, 3 | MATCH |
| 32:31 | -log10 NFA = 13.2 | FB1:5 13.21 | MATCH |
| 32:31 | 4.3 | FB1:6 4.31 | MATCH |
| 32:31 | 3.6 | FB1:7 3.62 | MATCH |
| 32:31 | "tested disc of radius 4 mm" | FB1:5, FB1:8 r = 4.0 mm | MATCH |
| 32:31 | "its 16 members" | FB1:5 k = 16; FB1:36 members 16 | MATCH |
| 32:31 | "with S >= -1.5" | FB1:5 s = -1.5 | MATCH |
| 32:35 | mu_max = 1 | op/operator.py:33 MU_MAX = 1.0; op/groups.py:73 | MATCH |
| 32:35 | mu(t) = max(n_out abs(D cap Z)/abs(Z minus D), m_out abs(D cap Z)/abs((D(c',R_loc) minus D) cap Z)) | op/groups.py:71-72 (the code's denominators are max(A-ar, ar) and max(aR-ar, ar)) | MATCH |
| 32:35 | score max(S, ln 7 - ln max(mu(t), 10^-3)) | op/operator.py:179 | MATCH |
| 32:35 | ">= ln 7" | mu(t) <= 1 gives ln 7 - ln max(mu, 10^-3) >= ln 7 | DERIVED |
| 32:35 | "it adds 334" | MT:39 "promoted (mc >= ln7, own S < ln7) 334" | MATCH |
| 32:35 | "of the 1306 answered calcifications" | MT:39 "answered 1306" | MATCH |
| 32:37 | "Four points separate the code" | the four paragraphs 32:39, 32:41, 32:43, 32:45 | DERIVED (count = 4) |
| 32:39 | "a grid of 16 px" | op/detect.py:17 GRID = 16 | MATCH |
| 32:39 | "(about 1.1 mm)" | MG:15 1.120 mm (px 0.07); 30 images of DO have px 0.065238, grid 1.044 mm | SCOPE |
| 32:39 | "values under 1 mm2 are raised to 1 mm2" (two numerals) | op/groups.py:40,43 np.maximum(..., 1.0) | MATCH |
| 32:39 | "the value is pi r^2" | op/groups.py:27 convolution rescaled by pi r^2 / ker.sum() | MATCH |
| 32:39 | "caps p_g at 1/2" | op/groups.py:44 np.minimum(ar/A, 0.5) | MATCH |
| 32:39 | "more than half of the zone" | same | MATCH |
| 32:39 | "the largest disc has 201 mm2" | not in MG; pi x 8^2 = 201.06 | NOT FOUND (in minimal_group output); DERIVED 201.06 |
| 32:39 | "the 152 training images" | MG:1 "images 152" | MATCH |
| 32:39 | "smallest zone ... 5385 mm2" | MG:2 quantile 0 % = 5385 | MATCH |
| 32:43 | "each of the eleven thresholds" | op/groups.py:16 | MATCH |
| 32:45 | "stay under eps at eps = 1 and 1/4" | G:5 0.316, 0.132; G:6 0.368, 0.184: each < 1 and < 0.25 | DERIVED (comparison) |
| 32:45 | "At scores of 2 or more" | G:4 column ">=2 (bound 0.01)" | MATCH |
| 32:45 | "exceed the bound 0.01 several times over" | G:5 0.026 (2.6 x), G:6 0.079 (7.9 x) | DERIVED |
| 32:45 | "exceeded at every level but the first" | G:7 0.737 < 1; 0.474 > 0.25; 0.342 > 0.1; 0.263 > 0.01 | DERIVED |
| 32:45 | "43 %" of the members at painted calcium | G:13 "members at paint 69/160 = 0.43" (69/160 = 0.431, python) | MATCH |
| 32:45 | "0.011 groups per image at NFA < 1" | G:33 0.011+-0.005 | MATCH |
| 32:45 | "none at NFA <= 1/4" | G:33 0.000+-0.000 | MATCH |
| 32:45 | "in 380 draws" | G:33 "(5/image, 380 runs)" | MATCH |
| 32:45 | "conservative by a factor near 100" | 1 / 0.011 = 90.9 (python) | DERIVED |
| 32:45 | "the 77 n(s) tests" | op/groups.py:56 | MATCH |
| 32:52 | column heads NFA<1, NFA<=1/4, score>=1, score>=2 | G:4 ">0 \| >=log4 \| >=1 \| >=2" | MATCH |
| 32:54 | 0.32 +- 0.10 | G:5 0.316+-0.101 | MATCH |
| 32:54 | 0.13 +- 0.07 | G:5 0.132+-0.067 | MATCH |
| 32:54 | 0.03 +- 0.03 (score >= 1) | G:5 0.026+-0.026 | MATCH |
| 32:54 | 0.03 +- 0.03 (score >= 2) | G:5 0.026+-0.026 | MATCH |
| 32:55 | 0.37 +- 0.08 | G:6 0.368+-0.079 | MATCH |
| 32:55 | 0.18 +- 0.06 | G:6 0.184+-0.064 | MATCH |
| 32:55 | 0.08 +- 0.04 (score >= 1) | G:6 0.079+-0.044 | MATCH |
| 32:55 | 0.08 +- 0.04 (score >= 2) | G:6 0.079+-0.044 | MATCH |
| 32:56 | 0.74 +- 0.13 | G:7 0.737+-0.134 | MATCH |
| 32:56 | 0.47 +- 0.11 | G:7 0.474+-0.111 | MATCH |
| 32:56 | 0.34 +- 0.09 | G:7 0.342+-0.094 | MATCH |
| 32:56 | 0.26 +- 0.09 | G:7 0.263+-0.090 | MATCH |
| 32:57 | 0.42 +- 0.12 | G:9 0.421+-0.123 | MATCH |
| 32:57 | 0.21 +- 0.07 | G:9 0.211+-0.067 | MATCH |
| 32:57 | 0.18 +- 0.06 | G:9 0.184+-0.064 | MATCH |
| 32:57 | 0.03 +- 0.03 | G:9 0.026+-0.026 | MATCH |
| 32:59 | bound 1 | G:4 "(bound 1)" | MATCH |
| 32:59 | bound 0.25 | G:4 "(bound 0.25)" | MATCH |
| 32:59 | bound 0.1 | G:4 "(bound 0.1)" | MATCH |
| 32:59 | bound 0.01 | G:4 "(bound 0.01)" | MATCH |
| 32:60 | 0.011 +- 0.005 | G:33 0.011+-0.005 | MATCH |
| 32:60 | 0 | G:33 0.000+-0.000 | MATCH |
| 32:63 | "over the 38 images of each set" | G:5-9 "(38 images)" | MATCH |
| 32:63 | "0.92 groups per image lie at a target at NFA < 1" | G:8 0.921 | MATCH |
| 32:63 | "0.66 at score >= 2" | G:8 0.658 | MATCH |

### 33_time.tex

| tex:line | phrase | source and value | verdict |
|---|---|---|---|
| 33:3 | "one of two sets of rules" | op/operator.py:105-117 (registered rule when NFA_reg <= EPS_GROUP, frame rules otherwise; FRAME_RULES = 'unregistered' :44) | MATCH |
| 33:5 | "the grid of 16 px" | op/detect.py:17 GRID = 16 | MATCH |
| 33:5 | "within 1 mm of the largest depth" | op/temporal.py:66 dd >= max - 1.0 (mm) | MATCH |
| 33:5 | "On the 76 recent training images" | V:26 n=76 | MATCH |
| 33:5 | "the prominence is never zero" | V:27 "images with prominence 0: 0" | MATCH |
| 33:5 | "its median is 76 mm" | V:26 q50=76.2 | MATCH |
| 33:5 | "its minimum 1.1 mm (w19 MLO recent)" | V:26 min 1.12 mm; V:28 w19/MLO_recent prom=1.12 | MATCH |
| 33:7 | RES = 2 mm | op/temporal.py:141 RES = 2.0 | MATCH |
| 33:7 | "a prior object with S >= -3" (trace) | op/temporal.py:193 S_TRACE = -3.0 | MATCH |
| 33:9 | "three levels {ln 7, 0, -1.5}" | op/temporal.py:192 LEVELS = (ln 7, 0.0, -1.5) | MATCH |
| 33:9 | "no two points closer than 2 RES" | op/temporal.py:215 thin(d = 2*RES) | MATCH |
| 33:9 | "rotation ... of -20 to 20 degrees" | op/temporal.py:143 A_MAX = 20; :165 range(-A_MAX, A_MAX+1) | MATCH |
| 33:9 | "in steps of 1 degree" | op/temporal.py:165-166 integer degrees | MATCH |
| 33:9 | abs(t_y), abs(t_x) < 15 mm | op/temporal.py:142 T_MAX = 15.0; :167 strict < | MATCH |
| 33:11 | NFA_reg = 3 N_T P(Bin(n_r, p) >= m) | op/temporal.py:179 nt x binom.sf(m-1, nr, p) = P(>= m); :232 x len(LEVELS) = 3 | MATCH |
| 33:11 | p = min(1, n_q pi RES^2 / abs(M_q)) | op/temporal.py:178 (the code divides by max(area, 1.0)) | MATCH |
| 33:11 | N_T = (2 x 15 / RES)^2 x 41 = 9225 | op/temporal.py:178 (2 T_MAX/res)^2 (2 A_MAX + 1); T:2 N_T=9225; 15^2 x 41 = 9225 (python) | MATCH |
| 33:18 | w38: "landmarks at the level ln 7" | FB1:45 level 1.946 (ln 7 = 1.9459) | MATCH |
| 33:18 | n_r = 9 | FB1:45 n_r = 9 | MATCH |
| 33:18 | n_q = 7 | FB1:45 n_q = 7 | MATCH |
| 33:18 | "rotation of -7 degrees" | FB1:45 rotation -7 deg | MATCH |
| 33:18 | "shift of 6.9 mm" | FB1:45 abs(t) = 6.90 mm | MATCH |
| 33:18 | m = 7 | FB1:45 m = 7; FB1:46 matched 7 | MATCH |
| 33:18 | RES = 2 mm | FB1:46 "within RES = 2.0 mm" | MATCH |
| 33:18 | residuals "0.1" (smallest) | FB1:46 min of [1.25, 0.27, 1.21, 1.14, 0.14, 0.54, 0.67] = 0.14 | MATCH |
| 33:18 | residuals "to 1.3 mm" (largest) | FB1:46 max 1.25 | MATCH (printed 1.25; half-up gives 1.3; unrounded value not printed) |
| 33:18 | NFA_reg = 3.7 x 10^-10 | FB1:45 3.703e-10 | MATCH |
| 33:18 | "over the 76 pairs of exams" | FB1:37 own pairs 76 | MATCH |
| 33:18 | "the levels 1 and 0.01" | FB1:37; op/temporal.py:197-198 | MATCH |
| 33:18 | "34 pairs are under the first" | FB1:37 NFA_reg <= 1: 34 | MATCH |
| 33:18 | "11 under the second" | FB1:37 <= 0.01: 11 | MATCH |
| 33:22 | "(2 + sqrt 2)^2 / 4 ~ 2.9" | (2 + 1.41421)^2 / 4 = 2.914 (python) | DERIVED |
| 33:22 | "N_T counts cells of 2 mm and 1 degree" | op/temporal.py:178 (2 T_MAX/res)^2 cells of side RES = 2 mm, (2 A_MAX + 1) steps of 1 degree | MATCH |
| 33:22 | "each of the other 37 women" | not printed as a count in T (T:102 "each other woman"); 2812 / 76 = 37 = 38 - 1 (python) | DERIVED |
| 33:22 | "2812 foreign pairs" | T:103 foreign pairs: 2812; 76 x 37 = 2812 (python) | MATCH |
| 33:22 | "0.090 +- 0.005 for eps = 1" | T:104 253/2812 = 0.0900 +- 0.0054 | MATCH |
| 33:22 | "0.017 for eps = 0.1" | T:106 49/2812 = 0.0174 | MATCH |
| 33:22 | "0.0025 +- 0.0009 for eps = 0.01" | T:108 7/2812 = 0.0025 +- 0.0009 | MATCH |
| 33:22 | "(seven pairs)" | T:108 7/2812 | MATCH |
| 33:22 | "at the two levels the operator uses" | op/temporal.py:197-198 EPS_GROUP, EPS_NEW | MATCH |
| 33:22 | "group rule ... NFA_reg <= 1" | op/temporal.py:197 EPS_GROUP = 1.0; op/operator.py:105 | MATCH |
| 33:22 | "new-body rule ... NFA_reg <= 0.01" | op/temporal.py:198 EPS_NEW = 0.01; op/operator.py:142 | MATCH |
| 33:22 | "Of the 76 pairs" | T:5 pairs: 76 | MATCH |
| 33:22 | "34 reach the first level" | T:84 34/76 | MATCH |
| 33:22 | "11 the second" | T:86 11/76 | MATCH |
| 33:22 | "one foreign pair in eleven" | 1 / 0.0900 = 11.1 (python) | DERIVED |
| 33:24 | "NFA_reg <= 1" | op/temporal.py:197 | MATCH |
| 33:24 | "Two statistics" | op/temporal.py:302-311 (A) nu, (B) all members in prior bodies | MATCH |
| 33:26 | edge rule abs(y_i - z_j) - max(rho_i, sigma_j) <= RES | op/temporal.py:273 | MATCH |
| 33:26 | "a single old calcification under a group of three new ones gives nu = 1" | one trace means a maximum matching of size <= 1 (an example, no data) | DERIVED |
| 33:26 | "sigma_j > 0" | op/temporal.py:338 rt > 0 | MATCH |
| 33:28 | "at 2 mm + 5 px or more from the edge" | op/temporal.py:105 geo['d'] >= MARGIN_MM + W_SE q/GRID; op/detect.py:14 MARGIN_MM = 2.0, :11 W_SE = 5, :17 GRID = 16 (q/GRID = px) | MATCH |
| 33:28 | R_loc = 20 mm | op/temporal.py:144 R_LOC = 20.0 | MATCH |
| 33:30 | q_i = pi max(sum (RES + max(rho_i, sigma_j))^2 / abs(Q), local sum / abs(Q_c)) | op/temporal.py:334-335 | MATCH |
| 33:33 | P_A = min(1, min_{j <= nu} e_j) | op/temporal.py:278-283, :336 | MATCH |
| 33:33 | P_B = min(1, pi max(...)) if B, 1 otherwise | op/temporal.py:331, :338-339 | MATCH |
| 33:35 | "P_A = 1 when nu = 0" | op/temporal.py:280 (n < 1 returns 1.0) | MATCH |
| 33:37 | P_e = min(1, 2 min(P_A, P_B)) | op/temporal.py:340 | MATCH |
| 33:42 | P(nu >= n) <= min e_j(q); P(P_e <= alpha) <= alpha (proof 33:44-58) | proof steps checked: {P_e <= alpha} = {P_A <= alpha/2} or {P_B <= alpha/2} follows from 33:37 | DERIVED |
| 33:60 | alpha_e = 0.01 | op/temporal.py:194 ALPHA_E = 0.01; :349 | MATCH |
| 33:60 | "with probability at most 0.01" | same | MATCH |
| 33:60 | "three groups under the rule" | FB1:50, 55, 60 (three cases) | MATCH |
| 33:65 | "three groups, one per row" | FB1:49-64 | MATCH |
| 33:65 | w09: k = 4 | FB1:51 k 4 | MATCH |
| 33:65 | w09: nu = 4 | FB1:51 nu 4 | MATCH |
| 33:65 | w09: P_e = 2.3 x 10^-4 | FB1:51 P_e 0.000233 | MATCH |
| 33:65 | w25: k = 5 | FB1:56 k 5 | MATCH |
| 33:65 | w25: nu = 5 | FB1:56 nu 5 | MATCH |
| 33:65 | w25: P_e = 1.4 x 10^-3 | FB1:56 P_e 0.00145 | ROUNDING (1.45e-3 printed; half-up gives 1.5e-3) |
| 33:65 | w38: "three members" | FB1:61 k 3 | MATCH |
| 33:65 | "on one large prior calcification" | FB1:61 n_old 3, nu 1; FB1:64 traces in window 2, with a body 1, matched 1 | MATCH |
| 33:65 | w38: nu = 1 | FB1:61 nu 1 | MATCH |
| 33:65 | w38: P_A = 0.5 | FB1:61 P_A 0.5 | MATCH |
| 33:65 | w38: P_B = 8.4 x 10^-3 | FB1:61 P_B 0.00841 | MATCH |
| 33:65 | w38: P_e = 0.017 | FB1:61 P_e 0.0168 | MATCH |
| 33:69 | pi = (u_R + 1/2) / (u_R + u_Q + 1) | op/temporal.py:341 | MATCH |
| 33:69 | P_c = P(Bin(n_new + n_gone, pi) >= n_new) | op/temporal.py:342 binom.sf(n_new-1, ...) | MATCH |
| 33:69 | "P_c = 1 when n_new = 0" | op/temporal.py:342 | MATCH |
| 33:69 | "not grown when P_c > 1/2" | op/temporal.py:349 pc > 0.5 | MATCH |
| 33:69 | "The threshold 1/2" | same | MATCH |
| 33:71 | "the landmarks are 4 mm apart" | op/temporal.py:215 d = 2 RES = 4 mm | MATCH |
| 33:71 | "Both gaps" | the two gaps named in 33:71 (selection of the displacement; clustering of tissue traces) | DERIVED (count = 2) |
| 33:71 | "each of the 63 groups" | T:184 recent groups submitted: 63 | MATCH |
| 33:71 | "P_e <= 0.01" | T:186 (nominal 0.01) | MATCH |
| 33:71 | "in 2 of" | T:186 2/2331 | MATCH |
| 33:71 | "2331 tests" | T:184-186 tests: 2331 | MATCH |
| 33:71 | "none of the" | T:192 0/228 | MATCH |
| 33:71 | "228 tests" | T:191 n = 228 | MATCH |
| 33:71 | "passes NFA_reg <= 1" | T:191 | MATCH |
| 33:71 | "grid of 16 px" (abs(Q), abs(Q_c)) | op/temporal.py:105-106, 330 (cells of geo grid, q = 16 px; op/detect.py:17) | MATCH |
| 33:73 | "In the 34 registered pairs" | T:84 34/76 | MATCH |
| 33:73 | "29 groups reach the rule" | T:181 groups at the rule: 29 | MATCH |
| 33:73 | "two are dismissed" | T:181 dismissed: 2 (T:154, T:168) | MATCH |
| 33:73 | w25 CC "13 mm from the nearest target" | T:168 out( 13.4) | MATCH |
| 33:73 | w25 CC k = 5 | T:168 k 5 | MATCH |
| 33:73 | w25 CC nu = 5 | T:168 nu 5 | MATCH |
| 33:73 | w25 CC P_e = 1.4 x 10^-3 | T:168 0.00145 | ROUNDING (1.45e-3 printed; half-up gives 1.5e-3) |
| 33:73 | w09 CC k = 4 | T:154 k 4 | MATCH |
| 33:73 | w09 CC nu = 4 | T:154 nu 4 | MATCH |
| 33:73 | w09 CC P_e = 2.3 x 10^-4 | T:154 0.000233 | MATCH |
| 33:73 | "no new member" | T:154 n_new 0 | MATCH |
| 33:73 | "one of the five targets not found" | E:18 target regions not found: 5; FB2:44 list includes w09 CC | MATCH |
| 33:73 | "A third group has P_e = 0.0099" | T:163 w23 CC_recent P_e 0.0099 | MATCH |
| 33:73 | w23 CC k = 11 | T:163 k 11 | MATCH |
| 33:73 | nu = 4 | T:163 nu 4 | MATCH |
| 33:73 | "seven new members" | T:163 n_new 7 | MATCH |
| 33:73 | "none gone" | T:163 n_gone 0 | MATCH |
| 33:73 | P_c = 0.007 | T:163 P_c 0.007 | MATCH |
| 33:75 | "For the 42 pairs with NFA_reg > 1" | T:88 not registered: 42 | MATCH |
| 33:75 | "tolerance of 15 mm" | op/temporal.py:36 TOL_T = 15.0 | MATCH |
| 33:75 | "Two rules remove a group" | op/operator.py:106-116 (stable, old) | MATCH |
| 33:77 | "within 15 mm of the same place" | op/temporal.py:88, 92 tol = TOL_T | MATCH |
| 33:79 | "one shift t, abs(t) <= 15 mm" | op/temporal.py:121 prior object within tol of member i | MATCH |
| 33:79 | rho = 1 mm | op/temporal.py:37 RHO = 1.0 | MATCH |
| 33:79 | "prior object with S >= -3" | op/operator.py:112 sel = alive & S >= S_GROUP; op/operator.py:36 S_GROUP = -3.0 | MATCH |
| 33:79 | E = D(c, 15 + 3 r_g + rho) | op/temporal.py:114 R = tol + 3 rg + rho | MATCH |
| 33:81 | NFA_match(k) = k m P(Bin(m-1, (k-1) pi rho^2 / A) >= k-1) | op/temporal.py:128 binom.sf(j-2, m-1, min(1, (k-1) pi rho^2/A)), with j = k when old() fires (:137) | MATCH |
| 33:83 | "NFA_match(k) <= 1" | op/temporal.py:137 nfa <= 1.0 | MATCH |
| 33:83 | dS sqrt(k) / 3.9 < 1.645 | op/temporal.py:38 SD_S = 3.9, :39 Z_INC = 1.645, :137 | MATCH |
| 33:83 | "3.9 is the lab's estimate" | LAB:248 "SD_S = 3.9"; lab/reports/FINAL_REPORT_round1.md:236 sigma_S = 3.9 (87 pairs) | MATCH |
| 33:88 | (k/(k-1))^(k-1) NFA_match < e NFA_match | (1 + 1/(k-1))^(k-1) < e (e.g. k = 3: 2.25 < 2.718) | DERIVED |
| 33:93 | "within 15 + r_g + rho of c"; "at most km anchors"; areas k pi rho^2, (k-1) pi rho^2 | proof steps checked; 15 + r_g + rho <= radius of E (15 + 3 r_g + rho) | DERIVED |
| 33:96 | "The rule's threshold is 1" | op/temporal.py:137 | MATCH |
| 33:96 | lab's bound "has the area (k-1) pi rho^2 in all cases" | LAB:248 NFA_match(j) = k m P(Bin(m - 1, (k - 1) pi rho^2/A) >= j - 1) | MATCH |
| 33:96 | "the factor lost otherwise is under e" | as 33:88 | DERIVED |
| 33:98 | "stable in 0.99 +- 0.20 %" | T:239 stable true 23/2331 = 0.0099 +- 0.0020 | MATCH |
| 33:98 | "of the 2331 tests" | T:238 n = 2331 | MATCH |
| 33:98 | "old in 0.26 %" | T:240 old true 6/2331 = 0.0026 | MATCH (this is "old" on all tests; old among not-stable, as applied, is 2/2308 = 0.09 %, T:241) |
| 33:98 | "one or the other removes it in 1.07 %" | T:241 dismissed by either 25/2331 = 0.0107 | MATCH |
| 33:98 | "In the 42 unregistered pairs" | T:88 | MATCH |
| 33:98 | "34 groups reach the rules" | T:237 groups: 34 | MATCH |
| 33:98 | "three are removed" | T:210 (old), T:228 (stable), T:232 (old) | MATCH |
| 33:98 | "one outside any target by stability (w30 CC)" | T:228 w30 CC_recent stable, out | MATCH |
| 33:98 | "one outside by the constellation (w34 CC, NFA_match = 0.040)" | T:232 w34 CC_recent old, out, 0.0396 | MATCH |
| 33:98 | "one inside a target by the constellation (w08 CC: three members of three matched" | T:210 w08 CC_recent k 3, j/k 3/3, old, IN | MATCH |
| 33:98 | w08 NFA_match = 0.0032 | T:210 0.00317 | MATCH |
| 33:98 | "one of the five targets not found" | E:18; FB2:44 list includes w08 CC | MATCH |
| 33:100 | "pass NFA_reg <= 1" | op/temporal.py:197 | MATCH |
| 33:100 | "with probability at most 0.01" | op/temporal.py:194 | MATCH |
| 33:102 | "a strict registration, NFA_reg <= 0.01" | op/temporal.py:198; op/operator.py:142 | MATCH |
| 33:102 | "tested when S >= ln 7" | op/operator.py:143 new_bodies(MC_THRESHOLD), :30 MC_THRESHOLD = ln 7; op/temporal.py:357 | MATCH |
| 33:102 | "area of 1 mm2 or more" | op/temporal.py:195 A_NEW = 1.0; :357 | MATCH |
| 33:102 | "(area within a factor 3)" | op/temporal.py:196 FAC = 3.0; :363 | MATCH |
| 33:102 | "within 15 mm" (like body) | op/temporal.py:142 T_MAX = 15.0; :363 | MATCH |
| 33:102 | Q_new = 1.5/65 = 0.023 | op/temporal.py:199 Q_NEW = 1.5/65 (= 0.023077, python); FB2:3 Q_NEW = 0.023077; LAB:258 "Q_NEW = (1 + 1/2)/(64 + 1) = 0.023" | MATCH |
| 33:102 | "from one such event in 64 trials" (lab) | LAB:258 (0 of 30 forward, 1 of 34 reversed), LAB:262 "one event in 64"; op/temporal.py:199 comment "1 of 64" | MATCH |
| 33:102 | score -log10(n_t Q_new / 0.25) | op/operator.py:145 -log10(nt Q_NEW/(E_NEW/2)), op/operator.py:40 E_NEW = 0.5 | MATCH |
| 33:102 | "0.25 is the share of one image" | op/operator.py:40, 145 E_NEW/2 = 0.25 | MATCH |
| 33:102 | "non-negative, that is, when n_t <= 10" | n_t <= 0.25/(1.5/65) = 10.83; n_t = 10 gives 0.035, n_t = 11 gives -0.0066 (python) | DERIVED |
| 33:102 | "not within 15 mm of an answered group" | op/operator.py:146 groups.SUP = 15.0 | MATCH |
| 33:107 | "window of 10 mm" | not in FB2; FB2n:31 "10 mm square" | NOT FOUND (in fig_back2.txt) |
| 33:107 | "8.0 mm2" | FB2:4, FB2:9 7.96 mm2 | MATCH |
| 33:107 | S = 7.3 | FB2:4 S = 7.34 | MATCH |
| 33:107 | "the nearest trace is 8.5 mm away" | FB2:11 nearest place 8.49 mm | MATCH |
| 33:107 | NFA_reg = 1.3 x 10^-4 | FB2:4 NFA_reg = 0.000133 | MATCH |
| 33:107 | n_t = 8 | FB2:4 nt = 8 | MATCH |
| 33:107 | "-log10(8 Q_new / 0.25)" | FB2:15 "-log10(8 x 0.02308 / 0.25)" | MATCH |
| 33:107 | "= 0.13" | FB2:15 0.132 | MATCH |
| 33:111 | "exact binomial upper limit at 95 % for one event in 64 trials is 0.072" | Clopper-Pearson one-sided 95 % upper = beta.ppf(0.95, 2, 63) = 0.0720 (python); a two-sided 95 % upper would be 0.0840. LAB:262/313 gives the 90 % interval 0.0008-0.072 | DERIVED |
| 33:111 | "three times the value used" | 0.072 / 0.023077 = 3.12 (python) | DERIVED |
| 33:111 | "in the 11 strictly registered pairs" | T:263 images 11 | MATCH |
| 33:111 | "41 bodies are tested" | T:263 bodies tested 41 | MATCH |
| 33:111 | "three are called new" | T:263 called new 3 | MATCH |
| 33:111 | "all three inside target regions" | T:263 of which in a target region 3 | MATCH |
| 33:111 | exchanged: "40 bodies are tested" | T:278 bodies tested 40 | MATCH |
| 33:111 | "one is called new (w10 CC)" | T:278 called new 1; T:266 w10 CC_prior<-recent new 1 | MATCH |

### 34_views_decision.tex

| tex:line | phrase | source and value | verdict |
|---|---|---|---|
| 34:5 | beta(x): "within 20 mm of x" | op/views.py:15 TOL_V = 20.0; :128-130 | MATCH |
| 34:5 | "in band when abs(x(g_A) - x(g_B)) <= 20 mm" | op/views.py:140 | MATCH |
| 34:7 | NFA_pair = f tau (1 - ln tau) | op/views.py:143 ab - log10 f - log10(1 + ab ln 10) = -log10[f tau (1 - ln tau)] with tau = 10^-ab | MATCH (identity checked) |
| 34:7 | "pair score = ... - log10 2" | op/operator.py:138 log10(1/E_PAIR), E_PAIR = 0.5 | MATCH |
| 34:14 | P(...) <= tau (1 - ln tau)/(NM) | area tau/(NM) + integral_{tau/N}^{1/N} tau/(NMu) du = tau(1 - ln tau)/(NM) (proof 34:18 checked) | DERIVED |
| 34:22 | "within 20 mm of nipple distance" | op/views.py:15 | MATCH |
| 34:29 | "at least -log10(2f)" | from 34:32 NFA_pair <= f, minus log10 2 | DERIVED |
| 34:29 | "f <= 1/2 is answered" | -log10(2f) >= 0 iff f <= 1/2 | DERIVED |
| 34:32 | "derivative -ln tau >= 0 and value 1 at tau = 1" | d/dtau [tau(1 - ln tau)] = -ln tau | DERIVED |
| 34:35 | quartile 0.27 | V:33 q25 0.274 | MATCH |
| 34:35 | quartile 0.31 | V:33 median 0.314 | MATCH |
| 34:35 | quartile 0.40 | V:33 q75 0.396 | MATCH |
| 34:35 | "the 39 pairs of candidate groups" | V:32 candidate pairs 39 | MATCH |
| 34:35 | "the 21 pairs in band" | V:32 in the band 21 | MATCH |
| 34:35 | "largest value ... is 0.47" | V:34 max 0.470 | MATCH |
| 34:35 | "All 21 pairs in band have a pair score of 0 or more" | V:37 21 of 21 | MATCH |
| 34:35 | "the smallest is 0.42" | V:36 0.418 | MATCH |
| 34:35 | "nipple distances within 20 mm" | op/views.py:15 | MATCH |
| 34:35 | lab: "f <= 0.45" | LAB:272 "Since f <= 0.45" | MATCH |
| 34:35 | "f reaches 0.47 in band" | V:34 max 0.470 | MATCH |
| 34:35 | "0.63 over all candidate pairs" | V:33 max 0.625 | MATCH (printed 0.625; half-up gives 0.63; unrounded value not printed) |
| 34:35 | "the threshold is 1/2" | 34:29 | DERIVED |
| 34:35 | "a band of 40 mm" | 2 x TOL_V = 40 (op/views.py:130 x +- tol) | DERIVED |
| 34:35 | "more than half of the zone" | 34:29 | DERIVED |
| 34:37 | "with tau = 1 the bound is f*" | tau(1 - ln tau) = 1 at tau = 1 | DERIVED |
| 34:37 | "about 0.3 to 0.5 pairs per exam" | f* printed nowhere; V:33-34 f of the pairs (0.274-0.625; in band max 0.470) | SCOPE |
| 34:37 | "allowance of 0.5" | op/operator.py:32 E_PAIR = 0.5; V:2 | MATCH |
| 34:37 | "the 1406 ordered combinations" | V:93 1406 exams; 38 x 37 = 1406 (python) | MATCH |
| 34:37 | 0.0185 +- 0.0037 | V:94 mean 0.0185 (s.e. 0.0037) | MATCH |
| 34:37 | "1.8 % of the exchanged exams" | V:94 share 0.0178 | MATCH |
| 34:37 | "0.079 per exam" | V:99 mean 0.0789 | MATCH |
| 34:37 | "three of" | V:98 in band 3; V:99 3/38 = 0.0789 (python) | MATCH |
| 34:37 | "38 exams" | V:98 38 exams | MATCH |
| 34:37 | "about four times as frequent" | 0.0789 / 0.0185 = 4.26 (python) | DERIVED |
| 34:37 | "on three cases" | V:98-99 | MATCH |
| 34:42 | w31 single-image score 0.43 | FB2:34 a = 0.432 | MATCH |
| 34:42 | 0.31 | FB2:34 b = 0.307 | MATCH |
| 34:42 | "yellow disc: another group" | FB2:39 MLO_recent #1 (score 0.08, k 4) | MATCH |
| 34:42 | "within 20 mm" | FB2:16 TOL_V = 20 | MATCH |
| 34:42 | "(59.7 mm in both views)" | FB2:32 CC 59.67, MLO 59.70 | MATCH |
| 34:42 | "they hold 0.39" | FB2:33 0.3875 (CC zone); V:51 f=0.387 | MATCH |
| 34:42 | "and 0.27 of the two zones" | FB2:33 0.2736 (MLO zone) | MATCH |
| 34:42 | f = 0.39 | FB2:33 f = 0.3875 | MATCH |
| 34:42 | "final scores -0.17" | FB2:28 -0.17; FB2:34 -0.170 | MATCH |
| 34:42 | "and -0.29" | FB2:28 -0.29 (FB2:34 -0.295, 3 dp) | MATCH |
| 34:42 | "the pair gives 0.42 to both" | FB2:35-37 0.418 | MATCH |
| 34:46 | "at most 8 mm" | op/groups.py:14 largest radius 8.0 | MATCH |
| 34:46 | "one to one, the highest pair score first" | op/operator.py:38 ONE_TO_ONE = True; :133-137 | MATCH |
| 34:46 | "a floor at 10^-3" | op/views.py:130 max(..., 1e-3) | MATCH |
| 34:46 | "prominence found is 1.1 mm" | V:26 min 1.12 mm | MATCH |
| 34:46 | "in one of the" | V:27 under 5 mm (incl. 0): 1 | MATCH |
| 34:46 | "76 recent training images" | V:26 n=76 | MATCH |
| 34:46 | "more than 5 mm in the others" | V:27 gives "under 5 mm: 1", so the others are >= 5 mm | SCOPE |
| 34:50 | "regions of three kinds" | op/operator.py:128-150 (single, pair, new body) | MATCH |
| 34:50 | E_single = 0.5 | op/operator.py:31 | MATCH |
| 34:50 | E_pair = 0.5 | op/operator.py:32 | MATCH |
| 34:50 | E_new = 0.5 | op/operator.py:40 | MATCH |
| 34:50 | "set by the lab by judgement" | LAB:316 "E_SINGLE, E_PAIR, E_NEW \| 1/2 each \| J \| operating point" | MATCH |
| 34:52 | "a - log10 4" | op/operator.py:126, 128 a - log10(2/E_SINGLE) = a - log10 4; V:2 "single final = score - 0.6021" | MATCH |
| 34:52 | "eps = 1/4 in each image ... at most E_single = 0.5" | 2 x 1/4 = 0.5 | DERIVED |
| 34:52 | "exam of one image the final score is a" | op/operator.py:126 e1 = E_SINGLE + E_PAIR = 1, a - log10(1/1) = a | MATCH |
| 34:52 | "log10 2 = -log10 E_pair" | op/operator.py:138 log10(1/0.5) | MATCH |
| 34:52 | "answered when it is 0 or more" | op/operator.py:35 REGION_THRESHOLD = 0.0; :140 | MATCH |
| 34:52 | "built on E_new/2 per image" | op/operator.py:145 | MATCH |
| 34:56 | "the three kinds" | as 34:50 | MATCH |
| 34:56 | "The threshold 0" | op/operator.py:35 | MATCH |
| 34:56 | "1.5 false regions per exam at most" | 0.5 + 0.5 + 0.5 = 1.5 (LAB:276 says the same) | DERIVED |
| 34:56 | "the training data give 16" | E:19 answer regions that found none: 16 | MATCH |
| 34:56 | "in 38 exams" | E:21 women: 38 | MATCH |
| 34:56 | "9 are answered as single groups" | tally of FB2:77-93 "rule single": w02 MLO, w09 CC, w12 CC r2, w13 CC, w14 MLO, w17 MLO, w23 CC r2, w25 MLO r3, w28 CC = 9. V:56 counts 11 false "single" because it uses a different split: there "pair" means made only by the pair (V:60) | DERIVED (tally = 9) |
| 34:56 | "7 through a pair" | tally of FB2 "rule pair": w12 CC r1, w12 MLO, w23 CC r3, w23 MLO, w34 CC, w38 CC, w38 MLO = 7. V:57 gives 5 false "pair" under its pair-only definition | DERIVED (tally = 7) |
| 34:56 | "none as a new body" | FB2n:112 "None of the 16 is a new-body region"; V:58 new: 0 found none | MATCH |
| 34:58 | "a radius of at least 2 mm" | op/operator.py:39 RHO_MIN = 2.0; :73 | MATCH |
| 34:58 | "less one pixel" | op/operator.py:76 d.min()/2 - 1 (px) | MATCH |
| 34:58 | "the threshold given with them is ln 7" | op/operator.py:30, 189 mc_threshold = MC_THRESHOLD = ln 7 | MATCH |

## Counts

Total rows in the full table: 321. MATCH 279, DERIVED 34, NOT FOUND 3, SCOPE 3, ROUNDING 2, MISMATCH 0.
(Counted with python by the first word of the verdict column of the full table. A row marked "MATCH (77 DERIVED = 7 x 11)" counts
as MATCH. The row 32:39 "201 mm2" counts as NOT FOUND, although its value was also derived.)
