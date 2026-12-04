# N3: every number of 40_constants, 50_failures, 60_changes, 70_results and CHANGES.md traced to a source

Helper N3, 1 process, no heavy computing. Root `/lab_writer`.

## 0. What I did, and conventions

- I read the four tex files and `writer/CHANGES.md` line by line, the operator code `writer/operator/*.py`, the script
  outputs in `writer/work/` (not `check_numbers_A.md` / `check_numbers_B.md`), the scripts where needed, `organiser_run/summary.json`,
  `lab/reports/FINAL_REPORT.md`, `RESPONSE_2.md`, `lab/work/STATE.md`, `lab/work/r2/k21_front_{b3,x1}.txt`, `lab/operators/final/*.py`
  (line counts, md5, two formulas, one comment), `writer/REPORT.aux` / `REPORT.toc` (for the section, proposition and failure numbers
  quoted in CHANGES.md).
- I ran no script of the writer. I wrote and ran only small scripts in `writer_review/n3_scratch/` (nothing written elsewhere):
  - `PYTHONDONTWRITEBYTECODE=1 python3 -I -B peek.py writer/work/runs/final` (reads `runs/final/w25/internals.pkl` read-only: exact T30
    of the w25 CC vessel calcification = 7.0537, exact P_e of the dismissed w25 CC group = 0.0014464);
  - `PYTHONDONTWRITEBYTECODE=1 python3 -I -B derive.py` (all DERIVED values; reads G_SHAPE from `particles.py` by `ast`, no import);
  - `python3 -I -B kmin.py` (Table kmin vs `minimal_group.txt`, 48 cells, output `kmin_cells.txt`);
  - `python3 -I -B tfalse.py` (Table false vs `m_errors.csv`, 16 rows); `python3 -I -B count.py` (verdict counts of this file).
  Also `wc -l`, `md5sum`, `ls`, `grep` on the read-only trees.
- Abbreviations: `w/` = `writer/work/`, `op/` = `writer/operator/`, `40:7` = `writer/tex/40_constants.tex` line 7 (likewise 50, 60, 70),
  `CH:83` = `writer/CHANGES.md` line 83.
- MATCH means the tex value is the correct rounding of the source value at the precision written. DERIVED = I recomputed it in python
  (computation given). "Reading" counts are classifications the writer says are his own reading of the images; no script output
  gives them, so they are NOT FOUND even when consistent with the table.
- Not rowed: pure labels (wNN, CC/MLO, C1-C3, K-numbers, file names such as `k21_front.py`, list item numbers in CHANGES.md:69-72)
  and `\ref` cross-references inside the tex (they carry no numeral in the source). The numbers of report sections, propositions,
  assumptions and failures written out in CHANGES.md are rowed and checked against `REPORT.aux` / `REPORT.toc`.

## 1. Which of X.txt / X_final.txt the report rests on

| pair | headers | what the report uses |
|---|---|---|
| `m_paint.txt` / `m_paint_final.txt` | runs/lab / runs/final | numbers cited (7 %, 24 %, 60-75 %, 1306, 664, 39 targets with a stroke >= 0.3 mm) are identical in both; `m_paint_final.txt` (runs/final) is the matching one. The lab's w12/w13 statement (70:11) uses `m_paint.txt` (runs/lab), as it should |
| `m_groups.txt` / `m_groups_final.txt` | runs/lab (operator variants/lab) / runs/final | bodies identical, only line 1 differs; `m_groups_final.txt` matches (0.13+-0.07, g(r) 3.43 / 1.71) |
| `m_tissue.txt` / `m_tissue_final.txt` | runs/lab / runs/final | bodies identical, only line 1 differs; `m_tissue_final.txt` matches (1.7+-0.5, b 0.49, N 780) |
| `lab_rule.txt` / `lab_rule_final.txt` | runs/lab / runs/final | the lab's rule numbers (dismissed 4, P_e 0.002, 0.0009, 0.0023) are from `lab_rule.txt`; the proved rule numbers (dismissed 2, P_e 2.3e-4, 1.4e-3, 0.0099) from `lab_rule_final.txt`; both used as appropriate |
| `minimal_group.txt` / `minimal_group.log` | both runs/final | Table kmin and the caption's 58 mm match `minimal_group.txt`; the `.log` (centre 104.1 mm) differs in 34 of the 200 cells of its four tables and is not what the report uses |

All other outputs used have a single version; those with a runs header (`m_errors`, `m_time`, `m_cells`, `m_views`, `m_field`,
`m_nopair`, `m_notime`, `minimal_group`, `fig_front1`) name `writer/work/runs/final`. `h_body_loss.txt:1` names the operator copy
`writer/work/variants/lab` (its checks against the saved run print True).

## 2. Rows that are not MATCH (22 rows; there is no MISMATCH and no ROUNDING)

NOT FOUND: 19 rows. SCOPE: 3 rows. (The 59 DERIVED rows are in section 4, each with its computation.)

| tex:line | phrase | source: value | verdict |
|---|---|---|---|
| 50:23 | "within $1\mm$ ... fewer than about $95$ objects" | w/minimal_group.txt:51-52 (NFA<1, 0.9 mm column): k=3 at n=50, k=4 at n=100; no row between | NOT FOUND (the table brackets the change between n=50 and n=100; 95 is printed nowhere) |
| 50:23 | "answered alone only below about $60$ objects" | w/minimal_group.txt:64-65 (NFA<=1/4, 0.9 mm): k=3 at n=50, 4 at n=100 (0.5 mm column: 4 already at n=50) | NOT FOUND |
| 50:43 | "where five or more are needed" | w/minimal_group.txt:50-51 (NFA<1): n=20 -> 4 (3.9 mm) / 6 (7.9 mm); n=50 -> 5 / 7; no 5.1 or 5.6 mm column, no n=44 row | NOT FOUND |
| 50:55 | "the three images I examined" | w/h_body_loss.txt examines five images (w19 CC_recent, w03 MLO_prior, w26 MLO_prior, w35 CC_prior, w35 MLO_prior) | SCOPE: the three borders quoted are w03 MLO_prior, w35 CC_prior, w26 MLO_prior; the other two examined images have 2.47 px (:26) and 3.70 px (:198) |
| 50:58 | "a strip of three pixels or more" | no script output; claim of Proposition cross | NOT FOUND |
| 50:91 | "$b_c/b_{0c}$ lies within $0.91$ and $1.09$ in $90\,\%$ of the training images" | w/m_cells.txt:14, :26, :38, :50, :62, :74 5 % and 95 % quantiles per cell; lowest 5 % quantile 0.909 (oct 1, L=30), highest 95 % quantile 1.085 (oct 0, L=30) | SCOPE: the quantiles are per cell (each cell's 90 % interval lies within 0.909-1.085); no output gives one 90 % figure over images |
| 50:91 | "an error of $5\,\%$ in the scale moves the score at the threshold by $0.25$ to $0.45$" | no script output | NOT FOUND. My recomputation (ln_tail of op/particles.py at the median x* of each cell at S=ln7, w/m_cells.txt:15-75): 0.24-0.44 (b 5 % high), 0.27-0.48 (b 5 % low) |
| 50:107 | "Three of the $16$ answer regions ... of this kind: two along a vessel in the two views of w23 and one in w14 MLO" | 16: w/eval_final.txt:19. The class is the writer's reading; Table false lists 3 rows with failure F12 (w14 MLO, w23 CC k=11, w23 MLO); members at paint 3, 7, 5 (w/m_errors.csv:418, 446, 478) | 16: MATCH. "Three", "two", "one": NOT FOUND (reading of the images, no script output classifies them) |
| 50:113 | "six are a group there (Table kmin)" | w/minimal_group.txt:52 n=100, 3.9 mm: 6; :51 n=50: 5 | SCOPE: 6 is the n=100 row; no row for n=91 (n=50 gives 5) |
| 50:113 | "Six of the $16$ false regions ... (w02 MLO, w17 MLO, w28 CC, and the three of w12)" | writer's reading; Table false lists these 6 rows with F13 | NOT FOUND (reading). "16": MATCH (eval_final.txt:19); "three of w12": MATCH (w/eval_final.txt:7) |
| 60:23 | "for the three reasons given in Section time" | cross-reference; writer/tex/33_time.tex:22 states two reasons explicitly (thinned landmarks not independent; continuum of displacements) | NOT FOUND (no script output; I count two in 33_time.tex:22) |
| 60:23 | "a single strip of three pixels or more" | no script output | NOT FOUND |
| 70:42 | "Six regions lie along one fibre, vessel wall or edge" | writer's reading | NOT FOUND (reading; Table false lists 6 rows with F13) |
| 70:42 | "Three are groups of painted calcifications that the radiologists did not circle" | writer's reading (paint counts w14 MLO 3/4, w23 CC 7/11, w23 MLO 5/6: w/m_errors.csv:418, 446, 478) | NOT FOUND (reading; w38's two regions are also painted and outside any target, so the count of three depends on the classification) |
| 70:42 | "Three are one bright structure counted as three or four objects" | writer's reading; k = 3, 3, 4 at w/m_errors.txt:191, 196, 186 | "Three": NOT FOUND (reading); "three or four": MATCH |
| 70:95 | "a median of $53$ seconds" \src{run_all.py} | run_all output w/runs_final.log:1 holds only "done 38 women"; value at w/m_errors.txt:209 (53 s), w/m_errors.csv:565 (53.2) | NOT FOUND in run_all.py output (found in m_errors output) |
| 70:95 | "at most $153$ seconds" | w/m_errors.txt:209; w/m_errors.csv:566 152.9 | NOT FOUND in run_all.py output (found in m_errors output) |
| 70:95 | "at most $1.2$ gigabytes" | w/m_errors.txt:210 max 1199 MB; w/m_errors.csv:568 1199.4 | NOT FOUND in run_all.py output (found in m_errors output). Note: organiser_run/summary.json "largest_memory_mb": 1293 for the organiser's run |
| 70:95 | "(median $0.8$)" | w/m_errors.txt:210 median 791 MB | NOT FOUND in run_all.py output (found in m_errors output) |
| CH:23 | "reproduces the lab's run on all 152 images (work/runs/replay_lab)" | w/replay_lab.log:1 "replayed 38 women"; no comparison output for replay_lab vs lab in writer/work | NOT FOUND |
| CH:55 | "work/runs/v_c2_regp is identical to work/runs/lab on 152 images" | no comparison output in writer/work (runs/v_c2_regp exists; no cmp file) | NOT FOUND |
| CH:56 | "Errors: 0 / 2 / 5 / 14, unchanged" (C2) | no evaluate output of runs/v_c2_regp in writer/work | NOT FOUND |

## 3. Code constants and literal thresholds that are NOT in the table of constants (40_constants.tex:22-85)

Every one of the 53 rows of the table matches the code (section 4, rows 40:23-40:85; no MISMATCH). Not in the table:

Named constants
- `op/temporal.py:144` `R_LOC = 20.0` (local null of the time rule; the table has only `groups.RLOC`, groups.py:15).
- `op/operator.py:35` `REGION_THRESHOLD = 0.0` (final region score threshold).
- Switches: `op/detect.py:18` `SAT_BORDER = True`, `:19` `ATTACH = True`, `:24` `CROSS = True`, `:25` `BODY = True`;
  `op/operator.py:41` `REGISTERED = True`, `:42` `NEW_BODY = True`, `:44` `FRAME_RULES = 'unregistered'`.
- `op/particles.py:28` `G_STEP = 0.5` appears in the table only inside the G_SHAPE row ("step 0.5"), not as its own row.
- (Not model constants: `op/morpho.py:10` and `op/body.py:17` `CACHE`; `op/body.py:214` `NB = 24`, the column count.)

Literal thresholds and numbers in the code
- detect.py: `:35` air value = mode of `hist[:1000]` and `sat = 4090` (field detection; distinct from L_SAT 4000); `:36` `bgv+40`;
  `:39` `0.005*n` (a live row/column needs 0.5 % tissue pixels); `:52-53` breast mask: `hist[:1000]`, 5x5 mean, `bgv+40`;
  `:64`, `:69` components and holes at half resolution (`[::2, ::2]`, `4*px*px`); `:77` `v[::17]`, `:80` `[::3]` subsampling;
  `:81` class skipped if `h.size < 200`; `:82`, `:84` `1.4826` (MAD factor); `:85` noise-scale floor `1e-3`; `:95` disc `(r+0.25)**2`;
  `:98` `erode=30` and `:154` `max(4, 30//f)`; `:100` Gaussian `1.0` and level smoothing `8.0`; `:101` DoG second scale `2.0`;
  `:103` `me.sum() < 10000`; `:105` 4097 grey levels; `:115`/`:148` grid pitch `q = 2**N_OCT` = 16 (trim of the field);
  `:159` `GRID//2` offset; `:166` 3x3 dilation for the rim; `:180` coarse mask `> 0.99`.
- body.py: `:76` ring area step `max(2, L/2)`; `:94`, `:96` edge = rings with `G >= 0.5*G*`; `:97` `0.761`; `:204`, `:270` at most
  600 rings; `:282` chains under 3 pixels skipped; `:286` `1e-4`; `:308` `ext == 2` bar (unused with EXTENT = 1); `:335`, `:337`
  half-height resolution `0.5`; `:374` fewer than 30 chains -> `b = 0.5`; `:375` floor of the sharpness scale `0.25`; `:396`
  `E.sum() < 9`; `:402` half height `0.5`; `:417` chain cap `1.5*amax_body`; `:433` `eye(2)/12`, `:434` `4*sqrt` (axes).
- particles.py: `:46` slope beyond the table from `g[-5]..g[-1]` over `4*G_STEP` ("last two units"); `:47` exponential `-x` below 0
  (below T0); `:55` empty cell -> `(1, b0)`; `:83` only octaves `<= 1` scored; `:95` resolved grain `dyn >= W/2`.
- morpho.py: `:23` `0.70710678` (diagonal extent).
- groups.py: `:35` initial `9.0`; `:40`, `:43`, `:67` area floors `1.0`; `:44` `pg = min(ar/A, 0.5)` (cap of the global probability)
  and `pl = min(ar/aR, 1.0)`; `:71`-`:72` `max(A-ar, ar)`; `:77` `eps=0.0` (NFA < 1); `:95` clear radius `max(CLEAR, r)`.
- temporal.py: `:50` chest side from 3 border columns; `:59` `prom <= 0`; `:66` rows within `1.0` mm of the maximal depth; `:105`
  object area `d >= MARGIN_MM + W_SE*q/GRID`; `:114` `R = tol + 3*rg + rho`; `:118` area floor `pi*rho^2`; `:123` cost `1e3`;
  `:137` `nfa <= 1.0` (threshold of rule old); `:164` 1-mm shift bins `int(2*T_MAX)`; `:165` 1-degree rotation steps; `:170`
  3x3 smoothing of the vote; `:178`, `:296` area floors `1.0`; `:215` hard core `2*RES`; `:341` `pi = (uR+0.5)/(uR+uQ+1.0)`;
  `:364` `1e-9`.
- views.py: `:33` band fraction floor `1e-3`; `:45` scores floored at `0.0`.
- operator.py: `:76` drawn radius `d.min()/2 - 1`; `:78` drawn radius at least `3.0` px; `:126` single-image exam gets
  `E_SINGLE+E_PAIR`; `:146` new body suppressed within `groups.SUP` (15 mm) of an answer; `:179` `max(mu1, 1e-3)`.

## 4. Full table, by file and line

Counts (the Table kmin row counted as its 48 cells): 528 rows: MATCH 447, DERIVED 59, NOT FOUND 19, SCOPE 3, ROUNDING 0, MISMATCH 0.

### writer/tex/40_constants.tex

| tex:line | phrase | source: value | verdict |
|---|---|---|---|
| 40:3 | "in three classes" (E, D, J) | same sentence lists E, D, J | MATCH |
| 40:5 | "the same $38$ women" | w/eval_final.txt:21 "women: 38" | MATCH |
| 40:5 | "the $76$ prior images away from the paint" | op/particles.py:25 "from the 76 priors", :28-29 "pooled over the 76 prior images (grains away from paint ...)"; lab/reports/FINAL_REPORT.md:176 | MATCH |
| 40:5 | "Three facts" | First/Second/Third in the same paragraph | MATCH |
| 40:7 | "Two origins given by the lab" | T0 and RES discussed in the paragraph | MATCH |
| 40:7 | "The floor $T_0=4$" | op/particles.py:18 T0 = 4.0 | MATCH |
| 40:7 | "higher by $20$ to $26\,\%$ with the floor at $3$ than at $4$" | lab/work/r2/k21_front_b3.txt:10-12 b(3)/b(4) = 1.201, 1.262, 1.214; lab/work/STATE.md:458 "1.20-1.26 at 3" | MATCH. Note: lab/work/r2/k21_front_x1.txt:10-12 (the x1 run that op/particles.py:25 names as the origin of B_PRIOR) gives 1.173, 1.259, 1.213, i.e. 17 to 26 % |
| 40:7 | "lower by $3$ to $8\,\%$ with the floor at $4.5$ or $5$" | k21_front_b3.txt:10-12: 4.5 -> 0.956, 0.932, 0.943; 5 -> 0.972, 0.916, 0.935 (2.8 to 8.4 %); STATE.md:458 | MATCH. Note: k21_front_x1.txt:10-12 gives 0.932, 0.930, 0.937 / 0.962, 0.906, 0.927 (3.8 to 9.4 %) |
| 40:7 | "The tolerance $2\mm$ of the registration" | op/temporal.py:141 RES = 2.0 | MATCH |
| 40:23 | L_SAT 4000 | op/detect.py:20 L_SAT = 4000 | MATCH |
| 40:24 | HOLE_MM2 1 mm2 | op/detect.py:22 HOLE_MM2 = 1.0 | MATCH |
| 40:25 | MARGIN_MM 2 mm | op/detect.py:14 MARGIN_MM = 2.0 | MATCH |
| 40:26 | level classes 24 | op/detect.py:74 level_sigma(..., nb=24) | MATCH |
| 40:27 | N_OCT 4; pixel $2^k$ | op/detect.py:10 N_OCT = 4; :153 f = 2**k | MATCH |
| 40:30 | W_SE 5 px | op/detect.py:11 W_SE = 5 | MATCH |
| 40:31 | H1 1.5 | op/detect.py:12 H1 = 1.5 | MATCH |
| 40:32 | H0 2.5 | op/detect.py:13 H0 = 2.5 | MATCH |
| 40:33 | LS 8, 15, 30 px | op/detect.py:15 LS = (8.0, 15.0, 30.0) | MATCH |
| 40:34 | ring 4,5,6 px; 15 deg | op/detect.py:118 _RING = (4.0, 5.0, 6.0), _ANG = arange(0, 360, 15) | MATCH |
| 40:34 | arms at 60 deg or more | op/detect.py:134 `_SEP[a1] >= 60` | MATCH |
| 40:34 | third reading at 30 deg or more | op/detect.py:135 `_SEP >= 30` (both arms) | MATCH |
| 40:35 | BIG $10^4$ | op/detect.py:23 BIG = 1e4 | MATCH |
| 40:38 | T0 4 | op/particles.py:18 T0 = 4.0 | MATCH |
| 40:39 | B_PRIOR 12 pairs | op/particles.py:22-25: 12 keys (octave 0-3 x 3 lengths) | MATCH |
| 40:40 | G_SHAPE 6 tables; octaves 0 and 1; step 0.5 | op/particles.py:30-40 six keys (0,0)..(1,2); :28 G_STEP = 0.5 | MATCH |
| 40:41 | $1.44$ = $1/\ln2$ | op/particles.py:56 `1.44**2/len(e)` | DERIVED: 1/ln 2 = 1.4427 (python) -> 1.44; the code uses 1.44 |
| 40:42 | floor of b 0.25 | op/particles.py:57 `max(np.median(e)/np.log(2), 0.25)` | MATCH |
| 40:43 | G0 3 | op/body.py:364 G0 = 3.0 | MATCH |
| 40:44 | BODY_MAX_MM 5 mm | op/detect.py:21 BODY_MAX_MM = 5.0 | MATCH |
| 40:44 | rings up to the area $\pi(2.5\mm)^2$ | op/detect.py:187 `int(np.pi*(BODY_MAX_MM/2/px)**2)` | MATCH |
| 40:45 | CROFTON $\pi/4$ | op/body.py:18 CROFTON = 0.7853981633974483 | MATCH |
| 40:46 | TB 4; "$W\ge4$" | op/detect.py:16 TB = 4.0; op/particles.py:84 `cand = W >= TB` | MATCH |
| 40:47 | SMIN $-4$ | op/particles.py:19 SMIN = -4.0; :95 | MATCH |
| 40:48 | N_CELLS 7; "$2$ octaves x $3$ lengths, and the body" | op/operator.py:29 N_CELLS = 7 and comment | MATCH |
| 40:49 | MC_THRESHOLD $\ln7$ | op/operator.py:30 `math.log(N_CELLS)` | MATCH |
| 40:50 | EXTENT 1 | op/detect.py:26 EXTENT = 1 | MATCH |
| 40:53 | S_GROUP $-3$ | op/operator.py:36 S_GROUP = -3.0 | MATCH |
| 40:54 | D_ZONE 6 mm | op/operator.py:37 D_ZONE = 6.0 | MATCH |
| 40:55 | RADII 1 to 8 mm, ratio $\sqrt2$, (7) | op/groups.py:14 (1.0, 1.4, 2.0, 2.8, 4.0, 5.6, 8.0) | MATCH |
| 40:56 | THS $-3$ to $12$, step 1.5, (11) | op/groups.py:16 `-3.0+1.5*j for j in range(11)` | MATCH |
| 40:57 | RLOC 20 mm | op/groups.py:15 RLOC = 20.0 | MATCH |
| 40:58 | KMIN 3 | op/groups.py:17 KMIN = 3 | MATCH |
| 40:59 | SUP 15 mm, CLEAR 10 mm | op/groups.py:18 SUP = 15.0; CLEAR = 10.0 | MATCH |
| 40:60 | MU_MAX 1 | op/operator.py:33 MU_MAX = 1.0 | MATCH |
| 40:63 | RES 2 mm | op/temporal.py:141 RES = 2.0 | MATCH |
| 40:64 | T_MAX 15 mm, A_MAX 20 deg | op/temporal.py:142 T_MAX = 15.0; :143 A_MAX = 20 | MATCH |
| 40:65 | $N_T$ 9225 = $(2\cdot15/2)^2\cdot41$ | op/temporal.py:178 `nt = (2*T_MAX/res)**2*(2*A_MAX+1)`; w/m_time.txt:2 "N_T=9225" | DERIVED: 15^2 x 41 = 9225 (python); equals m_time.txt:2 |
| 40:66 | LEVELS $\ln7$, $0$, $-1.5$; index multiplied by $3$ | op/temporal.py:192 LEVELS; :232 `r['nfa'] *= len(LEVELS)` | MATCH |
| 40:67 | EPS_GROUP 1 | op/temporal.py:197 EPS_GROUP = 1.0 | MATCH |
| 40:68 | EPS_NEW 0.01 | op/temporal.py:198 EPS_NEW = 0.01 | MATCH |
| 40:69 | S_TRACE $-3$ | op/temporal.py:193 S_TRACE = -3.0 | MATCH |
| 40:70 | ALPHA_E 0.01 | op/temporal.py:194 ALPHA_E = 0.01 | MATCH |
| 40:71 | growth $P_c\le0.5$ | op/temporal.py:349 `g['pc'] > 0.5` (unchanged needs P_c > 0.5) | MATCH |
| 40:72 | A_NEW 1 mm2 | op/temporal.py:195 A_NEW = 1.0 | MATCH |
| 40:73 | FAC 3 | op/temporal.py:196 FAC = 3.0 | MATCH |
| 40:74 | Q_NEW $1.5/65$; "one event in $64$" | op/temporal.py:199 `Q_NEW = 1.5/65  # ... 1 of 64` | MATCH |
| 40:75 | TOL_T 15 mm | op/temporal.py:36 TOL_T = 15.0 | MATCH |
| 40:76 | RHO 1 mm | op/temporal.py:37 RHO = 1.0 | MATCH |
| 40:77 | SD_S 3.9; ($1.4826$ MAD) | op/temporal.py:38 SD_S = 3.9 and comment "1.4826 MAD" | MATCH |
| 40:78 | Z_INC 1.645; one-sided $5\,\%$ | op/temporal.py:39 Z_INC = 1.645 | MATCH (value). DERIVED check: norm.ppf(0.95) = 1.6449 (python) |
| 40:81 | TOL_V 20 mm | op/views.py:15 TOL_V = 20.0 | MATCH |
| 40:82 | E_SINGLE, E_PAIR, E_NEW 0.5 each | op/operator.py:31, :32, :40 = 0.5 | MATCH |
| 40:83 | ONE_TO_ONE true | op/operator.py:38 ONE_TO_ONE = True | MATCH |
| 40:84 | RHO_MIN 2 mm | op/operator.py:39 RHO_MIN = 2.0 | MATCH |
| 40:85 | GRID 16 px; pitch of the distance map and of the areas | op/detect.py:17 GRID = 16; :159 `q=GRID*px`, d on that grid; areas via groups.disc_areas on geo grid | MATCH |
| 40:89 | "the $76$ prior images" | op/particles.py:28-29 | MATCH |
| 40:89 | Q_NEW = $(k+1/2)/(n+1)$, $k=1$ in $n=64$ | op/temporal.py:199 comment "1 of 64 ... (k + 1/2)/(n + 1)"; lab/reports/RESPONSE_2.md:89 "one event in 64" | MATCH. Note: the writer's own recount, w/m_time.txt:279 (runs/final), gives forward outside targets 0/41 and reversed 1/40 (1 event in 81 trials) |
| 40:91 | "fewer than three objects or three faint ones" | op/groups.py:17 KMIN = 3 | MATCH |
| 40:91 | "as long as the band fraction is under $1/2$" | op/views.py:46 pair score = a+b-log10 f-log10(1+ab ln10); op/operator.py:138 minus log10(1/E_PAIR) | DERIVED: with a, b -> 0 the pair final is -log10 f - log10 2 >= 0 iff f <= 1/2 |
| 40:91 | "two of the five targets not found were removed by a time rule, one under each set" | w/m_errors.txt:87-88 (w08 CC: old, frame rule), :101 (w09 CC: registered rule); :57 (five) | MATCH |
| 40:91 | w18 "score of $0.13$ on $8$ bodies tested" | w/m_time.txt:255-256 tested 8, score 0.13; w/m_errors.txt:34 | MATCH |
| 40:91 | "negative from $11$ bodies tested" | op/operator.py:145 sc = -log10(nt*Q_NEW/(E_NEW/2)) | DERIVED: nt=10 -> +0.035, nt=11 -> -0.0066 (python) |
| 40:91 | "if Q_NEW is raised by more than $35\,\%$" | same formula, nt=8 | DERIVED: zero at factor 1/0.73846 = 1.354, i.e. +35.4 % (python) |

### writer/tex/50_failures.tex

| tex:line | phrase | source: value | verdict |
|---|---|---|---|
| 50:5 | "found in three ways only" | three ways listed in the same paragraph | MATCH |
| 50:5 | "$\NFA\le1/4$" (answered alone) | op/operator.py:126-128 final = score - log10(2/E_SINGLE), E_SINGLE = 0.5 | DERIVED: final >= 0 iff score >= log10 4 iff NFA <= 1/4 |
| 50:5 | "$\NFA<1$" (twice) | op/groups.py:77, :88 `eps=0.0`, `res < eps` on log10 NFA | MATCH |
| 50:5 | "four of the nineteen" | w/m_errors.txt:17-54 maxfinal_hit < 0.5 for w03, w09, w18, w31 (4); 19 women with targets w/m_paint_final.txt:128 | MATCH |
| 50:5 | "a final score under one half" | the four values 0.13, 0.23, 0.32, 0.42 (w/m_errors.txt:34, 25, 19, 47) are under 0.5 | MATCH |
| 50:5 | w18 new body ($0.13$) | w/m_errors.txt:34, :228-229 | MATCH |
| 50:5 | w09 "one group of three objects" ($0.23$) | w/m_errors.txt:220 k=3, final 0.23 | MATCH |
| 50:5 | w03 ($0.32$) | w/m_errors.txt:19, :216 | MATCH |
| 50:5 | w31 "pair of two groups of three objects" ($0.42$) | w/m_errors.txt:244-245 pair, k=3 each, 0.42 | MATCH |
| 50:10 | "fewer than three objects with $S\ge-3$ ... within $8\mm$" | op/groups.py:17 KMIN=3, :14 max radius 8.0; op/operator.py:36 S_GROUP | MATCH |
| 50:10 | "$\NFA_{\mathrm{reg}}\le0.01$" | op/temporal.py:198 EPS_NEW; op/operator.py:142 | MATCH |
| 50:10 | "a body of $1\mmq$ or more with $S\ge\ln7$" | op/temporal.py:195 A_NEW = 1.0; op/operator.py:143 new_bodies(MC_THRESHOLD) | MATCH |
| 50:10 | "no prior body of like size within $15\mm$" | op/temporal.py:363 T_MAX (15); :196 FAC | MATCH |
| 50:10 | "at most ten bodies tested" | op/operator.py:145 | DERIVED: score >= 0 iff nt <= 10 (nt=10: +0.035; 11: -0.007) |
| 50:13 | "$k\ge3$ in a disc of radius at most $8\mm$" | op/groups.py:17, :14 | MATCH |
| 50:13 | "non-negative only for $n_t\le10$" | as above | DERIVED |
| 50:13 | "reached by $11$ of the $76$ pairs" | w/m_time.txt:86 "NFA_reg <= 0.01: 11/76" | MATCH |
| 50:13 | "a lesion of one or two calcifications" | below op/groups.py:17 KMIN = 3 | MATCH |
| 50:13 | "about one view in seven" | 11/76 | DERIVED: 0.145 = 1/6.9 |
| 50:13 | "three targets are of this kind" | w/target_geometry.txt:3 (w01 MLO k=2), :23 (w18 MLO k=2), :22 (w18 CC r3 = 8.92 mm) | MATCH |
| 50:13 | "two hold fewer than three such objects" | w/target_geometry.txt:43 "t = -3.0: regions with k < 3: 2" | MATCH |
| 50:13 | "in w18 CC three objects need a radius of $8.9\mm$" | w/target_geometry.txt:22 r3_mm 8.92 | MATCH |
| 50:13 | "Both targets of w18 hold one large new calcification" | w/m_time.txt:255-256 new 1 each (A 8.0 and 9.1 mm2) | MATCH |
| 50:13 | "registered at $1.3\times10^{-4}$ and $2.3\times10^{-8}$" | w/m_time.txt:41 1.328e-4, :42 2.312e-8 | MATCH |
| 50:13 | "$n_t=8$ and a score of $0.13$" | w/m_time.txt:255-256 | MATCH |
| 50:13 | "w01 MLO holds two objects" | w/m_errors.txt:61 "S>=-3: 2" | MATCH |
| 50:13 | "$\NFA_{\mathrm{reg}}=21.6$" | w/m_errors.txt:66 21.6; w/m_time.txt:8 21.59 | MATCH |
| 50:13 | "one calcification under $1\mmq$" | op/temporal.py:195 A_NEW | MATCH |
| 50:13 | "more than ten large bodies" | op/operator.py:145 | DERIVED (nt <= 10) |
| 50:18 | "$77\,n(s)$" | op/groups.py:56 `ns*len(radii)*len(ths)`, 7 radii x 11 thresholds | DERIVED: 7 x 11 = 77 |
| 50:18 | "$\ge1$" | op/groups.py:57,88 (log10 NFA < 0) | MATCH |
| 50:20 | "exceeds $1/4$" | E_SINGLE as at 50:5 | DERIVED |
| 50:23 | "$77\,n(s)P_g$" | op/groups.py:51,56 | DERIVED (77) |
| 50:23 | "median area ($18\,800\mmq$)" | w/minimal_group.txt:2 median 18772; :15 zone used 18793 | MATCH |
| 50:23 | "$n(-3)=91$" | w/minimal_group.txt:4 median 91 | MATCH |
| 50:23 | "$n(-1.5)=23$" | w/minimal_group.txt:5 median 23 | MATCH |
| 50:23 | "$n(0)=10$" | w/minimal_group.txt:6 median 10 | MATCH |
| 50:23 | "$n(1.5)=5$" | w/minimal_group.txt:7 median 5 | MATCH |
| 50:23 | "over the $152$ images" | w/minimal_group.txt:1 "images 152" | MATCH |
| 50:23 | "Three faint objects, with scores under $-1.5$" | k=3, threshold -1.5 (groups.THS) | MATCH |
| 50:23 | "one of about ninety" | w/minimal_group.txt:4 n(-3) median 91 | MATCH |
| 50:23 | "within $1\mm$ ... fewer than about $95$ objects" | w/minimal_group.txt:51-52 (NFA<1, 0.9 mm column): k=3 at n=50, k=4 at n=100; no row between | NOT FOUND (the table brackets the change between n=50 and n=100; 95 is printed nowhere) |
| 50:23 | "answered alone only below about $60$ objects" | w/minimal_group.txt:64-65 (NFA<=1/4, 0.9 mm): k=3 at n=50, 4 at n=100 (0.5 mm column: 4 already at n=50) | NOT FOUND |
| 50:23 | "the third strongest calcification" | op/groups.py:17 KMIN = 3 | MATCH |
| 50:23 | "$95\,\%$ of the training images hold more than $70$" | w/minimal_group.txt:4 5 % quantile of n(-3) = 70.6 | MATCH |
| 50:23 | "Three objects with $S\ge0$ are a group within $2\mm$" | w/minimal_group.txt:47-50 (NFA<1, 1.9 mm): k=3 for n<=20; n(0) median 10 (:6) | MATCH |
| 50:32-37 | Table kmin, 48 cells | w/minimal_group.txt:47-53 (NFA<1, uniform) and :60-66 (NFA<=1/4, uniform); columns 1/2/4/8 mm = rho 0.9/1.9/3.9/7.9 | MATCH (48 of 48; cell list in section 4 below) |
| 50:40 | caption "Zone of $18\,800\mmq$" | w/minimal_group.txt:15 18793 | MATCH |
| 50:40 | caption "farthest from its border ($58\mm$)" | w/minimal_group.txt:15 "centre at 58.2 mm" | MATCH (note: w/minimal_group.log:15, an earlier run, says 104.1 mm and differs in 34 cells; the table matches minimal_group.txt) |
| 50:40 | caption "median of $20$ draws" | w/minimal_group.txt:43, :56 | MATCH |
| 50:43 | "Two training targets are lost in this way" | w/m_errors.txt:57 w03 MLO and w11 MLO, no group (:75, :113) | MATCH |
| 50:43 | w11 MLO "three objects with $S\ge-3$" | w/m_errors.txt:110 "S>=-3: 3"; w/target_geometry.txt:15 | MATCH |
| 50:43 | "two of them under $-1.5$" | w/m_errors.txt:111 scores 2.4, -2.2, -2.8 | MATCH |
| 50:43 | "within $1.11\mm$" | w/target_geometry.txt:15 r3 1.11 | MATCH |
| 50:43 | "$n(-3)=93$" | w/target_geometry.txt:15 n(t)=93 | MATCH |
| 50:43 | "the radius needed is $1.4\mm$" | op/groups.py:14 RADII | DERIVED: smallest radius >= 1.11 mm in RADII is 1.4 |
| 50:43 | w03 MLO "three objects with $S\ge-1.5$" | w/target_geometry.txt:7 k=3 at t=-1.5 | MATCH |
| 50:43 | "a disc of $5.1\mm$" | w/target_geometry.txt:7 r3 5.11 | MATCH |
| 50:43 | "$n(-1.5)=44$" | w/target_geometry.txt:7 n(t)=44 | MATCH |
| 50:43 | "where five or more are needed" | w/minimal_group.txt:50-51 (NFA<1): n=20 -> 4 (3.9 mm) / 6 (7.9 mm); n=50 -> 5 / 7; no 5.1 or 5.6 mm column, no n=44 row | NOT FOUND |
| 50:43 | w09 MLO "three objects, final score $0.23$" | w/m_errors.txt:220 | MATCH |
| 50:43 | w31 "three objects each" | w/m_errors.txt:244-245 k=3 | MATCH |
| 50:43 | w31 "$\NFA$ between $1/4$ and $1$ in each view" | w/m_errors.txt:244-245 single finals -0.17, -0.29; w/m_time.txt:229-230 scores 0.43, 0.31 | DERIVED: NFA = 10^-0.43 = 0.37, 10^-0.31 = 0.49 |
| 50:43 | "Of the $39$ training targets" | w/target_geometry.txt:42 | MATCH |
| 50:43 | "seven hold fewer than three objects with $S\ge0$" | w/target_geometry.txt:45 k<3: 7 | MATCH |
| 50:43 | "five fewer than three with $S\ge-1.5$" | w/target_geometry.txt:44 k<3: 5 | MATCH |
| 50:45 | "under $0.3\mm$" | failure statement (threshold of the statement); w/m_paint_final.txt:8-9 class bounds | MATCH |
| 50:46 | "$C\,(1-e^{-\delta^2/8})$" | Gaussian G1 integral (50:49) | DERIVED: C int_0^{d/2} rho e^{-rho^2/2} = C(1-e^{-d^2/8}) |
| 50:46 | "$0.3\mm$ ($4\px$)" | px 0.07 (w/data_overview.csv) | DERIVED: 0.3/0.07 = 4.29 px |
| 50:49 | "$0.90$ at $0.3\mm$" | formula, px 0.07 | DERIVED: 0.899 |
| 50:49 | "$0.64$ at $0.2\mm$" | | DERIVED: 0.640 |
| 50:49 | "$0.39$ at $0.14\mm$" | | DERIVED: 0.393 |
| 50:49 | "$0.23$ at $0.1\mm$" | | DERIVED: 0.225 |
| 50:49 | "$S\ge-3$, needs a contrast of about $6$ noise units at octave 0 in the median image" | w/m_cells.txt:20 oct 0, L=8: median T* at S_c=-3 = 6.030 | MATCH (L=8 cell only; L=15: 7.04 (:32), L=30: 7.92 (:44)) |
| 50:49 | "answered alone at about $10.6$" | w/m_cells.txt:16 oct 0, L=8: median T* at S_c=ln7 = 10.596 | MATCH (L=8 cell; L=15: 11.52 (:28), L=30: 12.52 (:40)) |
| 50:49 | "a noise unit would be $0.19\,\sigma_0$" | robust scale of DoG(1,2) (op/detect.py:100-101) of white noise | DERIVED: sqrt(1/(4pi)+1/(16pi)-2/(10pi)) = 0.189 |
| 50:49 | "$C\ge1.1\,\sigma_0$" | 6 x 0.189 | DERIVED: 1.14 |
| 50:49 | "$C\ge2.0\,\sigma_0$" | 10.6 x 0.189 | DERIVED: 2.01 |
| 50:49 | "$\delta^{-3}$"; "eight times as dense" | | DERIVED: 2^3 = 8 |
| 50:49 | "$7\,\%$ of the strokes under $0.2\mm$" | w/m_paint_final.txt:7 all: 32/469 (0.07) | MATCH |
| 50:49 | "$24\,\%$ of those between $0.2$ and $0.3\mm$" | w/m_paint_final.txt:8 all: 12/49 (0.24) | MATCH |
| 50:49 | "$60$ to $75\,\%$ between $0.3$ and $1.5\mm$" | w/m_paint_final.txt:9-12 all: 0.60, 0.62, 0.66, 0.75 | MATCH |
| 50:49 | "Every training target holds a stroke of $0.3\mm$ or more" | w/m_paint_final.txt:80 "ns3>=1 39" of 39 | MATCH |
| 50:52 | "at octave~1 ($0.7\mm$)" | op/detect.py:11 W_SE=5, f=2, px 0.07 | DERIVED: 5 x 2 x 0.07 = 0.70 |
| 50:52 | "about $6.3$ noise units per pixel" | G0 + b ln N with 50:55 values | DERIVED: 3 + 0.49 ln 780 = 6.263 (w/m_tissue_final.txt:28 median gmin over images 6.24) |
| 50:55 | "$S_\Gamma\ge0$" | op/body.py:420 gmin = G0 + b ln N (S_G >= 0) | MATCH |
| 50:55 | "$b_\Gamma=0.49$" | w/m_tissue_final.txt:27 median b 0.489 | MATCH |
| 50:55 | "$N_\Gamma=780$" | w/m_tissue_final.txt:26 median N 780 | MATCH |
| 50:55 | "$7.2$ for the body to be answered alone" | | DERIVED: 3 + 0.49 (ln 780 + ln 7) = 7.22 |
| 50:55 | "$e=2.51\,\varsigma$" | | DERIVED: sqrt(2 pi) = 2.507 |
| 50:55 | "the three images I examined" | w/h_body_loss.txt examines five images (w19 CC_recent, w03 MLO_prior, w26 MLO_prior, w35 CC_prior, w35 MLO_prior) | SCOPE: the three borders quoted are w03 MLO_prior, w35 CC_prior, w26 MLO_prior; the other two examined images have 2.47 px (:26) and 3.70 px (:198) |
| 50:55 | "median borders of $1.9$" | w/h_body_loss.txt:68 e 1.85 px (w03 MLO_prior) | MATCH |
| 50:55 | "$2.6$" | w/h_body_loss.txt:150 e 2.64 px (w35 CC_prior) | MATCH |
| 50:55 | "$3.2\px$" | w/h_body_loss.txt:110 e 3.18 px (w26 MLO_prior) | MATCH |
| 50:55 | "height needed is about $12$, $16.5$ and $20$" | 6.263 x e | DERIVED: with e = 1.85, 2.64, 3.18: 11.6, 16.5, 19.9 (with the rounded 1.9, 2.6, 3.2: 11.9, 16.3, 20.0) |
| 50:55 | "with a border of $5\px$ it is $31$" | 6.263 x 5 | DERIVED: 31.3 |
| 50:55 | "The grains of octaves $2$ and $3$ are not scored" | op/particles.py:83 `S = np.where(oc <= 1, S, -inf)` | MATCH |
| 50:55 | "Four large painted calcifications" (w03, w26, w35) | w/h_body_loss.md:74 "The four others are large calcifications"; sections :24, :39, :50, :60 | MATCH |
| 50:55 | "$\Gamma^*$ between $3.7$ and $4.9$" | w/h_body_loss.txt:58 G* 3.695 (w03), :172 G* 4.93 (w35 MLO); h_body_loss.md:74 "3.7-4.9" | MATCH |
| 50:55 | "thresholds of $6.0$ to $6.9$" | w/h_body_loss.txt:89 gmin 6.041 (w26), :44 6.916 (w03); h_body_loss.md:74 "6.0-6.9" | MATCH (h_body_loss.txt:1: run with the frozen lab copy writer/work/variants/lab; checks "objects == saved run: True") |
| 50:58 | "ring of radius $4$ to $6\px$" | op/detect.py:118 | MATCH |
| 50:58 | "a strip of three pixels or more" | no script output; claim of Proposition cross | NOT FOUND |
| 50:61 | "largest over three lengths" | op/detect.py:15, op/particles.py:69 | MATCH |
| 50:61 | "$304$ against $325$ at $S\ge-3$" | w/m_cells.txt:128 paint 304 / 325 | MATCH |
| 50:61 | "$25$ against $25$ at $S\ge\ln7$" | w/m_cells.txt:122 paint 25 / 25 | MATCH |
| 50:61 | "about one faint calcification in sixteen" | (325-304)/325 | DERIVED: 0.0646 = 1/15.5 |
| 50:61 | "height $11.4$" | w/fig_front1.txt:41 W 11.43 | MATCH |
| 50:61 | "$T_{30}=9.2$" | w/fig_front1.txt:41 "before crossing correction 9.24" | MATCH |
| 50:61 | "$T^\times_{30}=7.1$" | w/fig_front1.txt:41 T30 7.05 (exact 7.0537 in runs/final/w25/internals.pkl, read by me) | MATCH |
| 50:64 | "within $5\cdot2^k\px$ of the border of the working rectangle" | op/detect.py:164 band of w = W_SE pixels of the octave | MATCH |
| 50:64 | "($0.35$, $0.7$, $1.4$ and $2.8\mm$)" | 5 x 2^k x 0.07 | DERIVED |
| 50:64 | "up to $15\px$ of trimmed field" | w/m_field_notes.md:29 "Trim values span 1..15"; op/detect.py:115, :148 (q = 16) | MATCH |
| 50:64 | "$2\mm+5\cdot2^k\px$ from the skin line" | op/detect.py:161 `dsk < MARGIN_MM+w*f*px` | MATCH |
| 50:64 | "less than $6\mm$" | op/operator.py:37, :57 | MATCH |
| 50:67 | "the value $10^4$" | op/detect.py:23, :166 | MATCH |
| 50:67 | "within the $12\px$ excluded there" (w19 CC) | w/h_body_loss.md:22 "7 + 5 = 12 px from the field border" | MATCH |
| 50:67 | "Fourteen of the $1330$ strokes ... centre in the excluded parts" | w/m_field.txt:348-362 lists 14 strokes in (iii) skin band, (iv) border band or (v) d < 6 mm; :345 n = 1330 | DERIVED: count of the 14 listed rows (7 of them are only in (v), the zone d < 6 mm, not a grain exclusion) |
| 50:67 | "no target centroid does" | w/m_field.txt (d) summary line "centroid d < 6 mm: 0" | MATCH |
| 50:67 | "the $6\mm$ under the skin" | op/operator.py:37 | MATCH |
| 50:70 | "$P_e\le0.01$" | op/temporal.py:194, :349 | MATCH |
| 50:70 | "within $1\mm$" | op/temporal.py:37 RHO | MATCH |
| 50:73 | "two of the $39$ targets" | w/m_errors.txt:252-254 | MATCH |
| 50:73 | "($k=4$, $\nu=4$, no new member)" | w/m_errors.txt:101 | MATCH |
| 50:73 | "(three members of three)" | w/m_errors.txt:88 matched 3/3 | MATCH |
| 50:73 | "two of the five targets not found" | w/m_errors.txt:57 | MATCH |
| 50:73 | "w09 with a final score of $0.23$" | w/m_errors.txt:25, :220 | MATCH |
| 50:76 | "$\NFA_{\mathrm{reg}}>1$" | op/temporal.py:197; op/operator.py:105-106 | MATCH |
| 50:76 | "within $15\mm$" | op/temporal.py:36, :88 | MATCH |
| 50:76 | "$\NFA_{\mathrm{reg}}>0.01$" | op/temporal.py:198 | MATCH |
| 50:79 | "$42$ of the $76$ training pairs are above $1$" | w/m_time.txt:88 "not registered (NFA_reg > 1 or None): 42" | MATCH |
| 50:79 | "$65$ above $0.01$" | w/m_time.txt:86 (11 at or under 0.01) | DERIVED: 76 - 11 = 65 |
| 50:79 | "it removes one group, outside any target (w30 CC)" | w/m_time.txt:228 w30 CC stable, out | MATCH |
| 50:79 | "within $15\mm$" | op/temporal.py:36 | MATCH |
| 50:82 | "more than $20\mm$" | op/views.py:15 | MATCH |
| 50:82 | "$\NFA\le1/4$"; "between $1/4$ and $1$" | as 50:5 | DERIVED |
| 50:85 | "Four of the $19$ training lesions seen in both views" | w/m_views.txt:25 "19 pairs ... within TOL_V=20 mm: 15/19" | MATCH |
| 50:85 | (w03, w07, w15, w19) | w/m_views.txt:8 (-49.7), :9 (+21.1), :14 (-23.0), :17 (-37.9) | MATCH |
| 50:85 | "one of them because the nipple of one view is poorly placed" | w/m_views.txt:27-28 w19 MLO prominence 1.12 mm | MATCH |
| 50:88 | "the spread $3.9$" | op/temporal.py:38 | MATCH |
| 50:88 | "these $38$ women" | w/data_overview.csv (38 women) | MATCH |
| 50:88 | "pixels of $0.07$ and $0.0652\mm$" | w/data_overview.csv px in {0.07, 0.065238} | MATCH |
| 50:91 | "$b_c/b_{0c}$ lies within $0.91$ and $1.09$ in $90\,\%$ of the training images" | w/m_cells.txt:14, :26, :38, :50, :62, :74 5 % and 95 % quantiles per cell; lowest 5 % quantile 0.909 (oct 1, L=30), highest 95 % quantile 1.085 (oct 0, L=30) | SCOPE: the quantiles are per cell (each cell's 90 % interval lies within 0.909-1.085); no output gives one 90 % figure over images |
| 50:91 | "an error of $5\,\%$ in the scale moves the score at the threshold by $0.25$ to $0.45$" | no script output | NOT FOUND. My recomputation (ln_tail of op/particles.py at the median x* of each cell at S=ln7, w/m_cells.txt:15-75): 0.24-0.44 (b 5 % high), 0.27-0.48 (b 5 % low) |
| 50:91 | "one woman with a target left undiagnosed" | w/m_notime.txt:41 | MATCH |
| 50:91 | "four women without a target diagnosed" | w/m_notime.txt:42 | MATCH |
| 50:91 | "five targets not found" | w/m_notime.txt:43 | MATCH |
| 50:91 | "$18$ answer regions without a target" | w/m_notime.txt:44 | MATCH |
| 50:95 | "$0.13\pm0.07$ groups per image with $\NFA\le1/4$" | w/m_groups_final.txt:5 0.132+-0.067 (">=log4") | MATCH |
| 50:95 | "three of these $19$ women are diagnosed" | w/eval_final.txt:17; w/m_groups_final.txt:1 (19 without) | MATCH |
| 50:95 | "about one woman without a target in six" | 3/19 | DERIVED: 0.158 = 1/6.3 |
| 50:98 | "three objects or more" | op/groups.py:17 | MATCH |
| 50:98 | "within $20\mm$" | op/temporal.py:144 R_LOC = 20.0, :339 | MATCH |
| 50:98 | "less than $0.5\,\%$ of the breast" | op/temporal.py:340 pe = 2 min(pa, pb), ALPHA_E = 0.01 | DERIVED: P_B <= 0.005 |
| 50:98 | "less than $6.3\mmq$" | 0.005 x pi x 20^2 | DERIVED: 6.28 |
| 50:101 | "three of them within $2\mm$ pass the test (Table kmin)" | w/minimal_group.txt:47, :49 (n=5, 10; 1.9 mm: k=3) | MATCH |
| 50:101 | "$\nu=1$"; "$|Q_c|\le\pi(20\mm)^2$"; "$P_e=2P_B\le0.01$" | op/temporal.py:330, :339-340 | MATCH |
| 50:101 | "$\pi\sigma^2\le6.3\mmq$" | as 50:98 | DERIVED: 6.28 |
| 50:101 | "A prior calcification of $2.8\mm$ or more" | diameter 2 sqrt(6.28/pi) | DERIVED: 2.83 mm |
| 50:101 | w38 "($k=3$, $P_e=0.017$ and $0.77$)" | w/m_errors.txt:191-192 (k=3, P_e 0.0168), :196-197 (k=3, P_e 0.774) | MATCH |
| 50:101 | "one of the three women without a target who are diagnosed" | w/eval_final.txt:15, :17 | MATCH |
| 50:101 | w34 CC "counted as four objects" | w/m_errors.txt:186 k=4 | MATCH |
| 50:104 | "$1\mmq$ or more" | op/temporal.py:195 | MATCH |
| 50:107 | "Three of the $16$ answer regions ... of this kind: two along a vessel in the two views of w23 and one in w14 MLO" | 16: w/eval_final.txt:19. The class is the writer's reading; Table false lists 3 rows with failure F12 (w14 MLO, w23 CC k=11, w23 MLO); members at paint 3, 7, 5 (w/m_errors.csv:418, 446, 478) | 16: MATCH. "Three", "two", "one": NOT FOUND (reading of the images, no script output classifies them) |
| 50:107 | "Three more ... the two of w38 ... and a second region inside a target of w25" | w/m_errors.txt:193, :198 (3 of 3 members at paint each), :178-179 (11 of 13 at paint; nearest target 0.0 mm, found by region [2]) | DERIVED: 2 + 1 = 3 regions with members at paint |
| 50:113 | "$3.4$ under $1\mm$" | w/m_groups_final.txt:20 global 0-1: 3.43 | MATCH |
| 50:113 | "$1.7$ between $4$ and $8\mm$" | w/m_groups_final.txt:20 4-8: 1.71 | MATCH |
| 50:113 | "A disc of $4\mm$ holds $0.24$ of the $91$ faint objects" | pi 4^2 / 18800 x 91; 91 from w/minimal_group.txt:4 | DERIVED: 0.243 (0.241 with 90 others) |
| 50:113 | "six are a group there (Table kmin)" | w/minimal_group.txt:52 n=100, 3.9 mm: 6; :51 n=50: 5 | SCOPE: 6 is the n=100 row; no row for n=91 (n=50 gives 5) |
| 50:113 | "Six of the $16$ false regions ... (w02 MLO, w17 MLO, w28 CC, and the three of w12)" | writer's reading; Table false lists these 6 rows with F13 | NOT FOUND (reading). "16": MATCH (eval_final.txt:19); "three of w12": MATCH (w/eval_final.txt:7) |
| 50:113 | "at most one is at the paint" | w/m_errors.csv:330, 360, 374, 390, 432, 506 members_at_paint 0, 0, 0, 0, 1, 0 | MATCH |
| 50:116 | "$\NFA<1$"; "within $20\mm$"; "at most half of the zone" | op/groups.py:77; op/views.py:15; DERIVED as 40:91 | MATCH / DERIVED |
| 50:119 | "about four times as often as between women" | w/m_views.txt:99 own 0.0789, :94 exchanged 0.0185 per exam | DERIVED: 4.26 |
| 50:119 | "Five of the $16$ false regions have $\NFA>1/4$ and are answered through the pair only" | w/m_views.txt:60 "false regions made only by the pair: 5" | MATCH |
| 50:119 | "$19$ of the $21$ targets found with a pair score would have been found alone" | w/m_errors.txt:248, :251 | MATCH |
| 50:119 | "two targets that nothing else finds, both of w31" | w/m_views.txt:59 | MATCH |
| 50:122 | "farther apart than $15\mm$" | op/groups.py:18 SUP | MATCH |
| 50:125 | "within $15\mm$" | op/groups.py:92 | MATCH |
| 50:125 | "one training target does (w25 MLO, $313\mmq$)" | w/m_errors.txt:179; w/target_geometry.txt:33 w25 MLO #2 313.3 | MATCH |

### writer/tex/60_changes.tex

| tex:line | phrase | source: value | verdict |
|---|---|---|---|
| 60:3 | "in three places" | writer/CHANGES.md:27, :45, :58 (C1, C2, C3) | MATCH |
| 60:7 | "identical, on the $152$ images" \src{compare_runs.py} | w/cmp_final_vs_c23.txt:1 "152 images compared, 0 differ -> IDENTICAL" | MATCH |
| 60:9 | "$p=1-\exp(-n_q\pi\,\mathrm{RES}^2/|M_q|)$" | lab/operators/final/temporal.py:184 | MATCH |
| 60:9 | "hard core of $2\,\mathrm{RES}$" | op/temporal.py:215 `d=2*RES` | MATCH |
| 60:9 | "On the $76$ pairs" | w/m_time.txt:5 | MATCH |
| 60:9 | "grows by a factor between $1.001$ and $1.07$" | w/m_time.txt:99 ratio old/new min 0.9324, max 0.9992 | DERIVED: 1/0.9992 = 1.0008, 1/0.9324 = 1.0725 |
| 60:9 | "no pair changes side at either level" | w/m_time.txt:100 "status changes at 1 or 0.01: 0" | MATCH |
| 60:11 | "fails for the code in two ways" | two reasons listed | MATCH |
| 60:11 | "$1-\exp(-\lambda\pi(\mathrm{RES}+\rho_i)^2)$" | lab/operators/final/temporal.py:321 | MATCH |
| 60:11 | "the two of Section time" (nu and B) | op/temporal.py:336-339 | MATCH |
| 60:11 | "each at half the level" | op/temporal.py:340 pe = 2 min(pa, pb) | MATCH |
| 60:13 | "(Figure wasthere, third row)" | w/fig_back1_notes.md:76 "Row 3, w38" | MATCH |
| 60:13 | "Of the $29$ groups that reach the rule" | w/lab_rule.txt:32 and w/lab_rule_final.txt:32 "groups at the rule: 29" | MATCH |
| 60:13 | "the lab's rule dismissed four" | w/lab_rule.txt:32 (runs/lab) "dismissed: 4" | MATCH |
| 60:13 | "the proved one dismisses two" | w/lab_rule_final.txt:32 (runs/final) "dismissed: 2" | MATCH |
| 60:13 | "one in each view: three objects" | w/lab_rule_final.txt:29, :31 k=3 | MATCH |
| 60:13 | "three old members of three" | w/lab_rule.txt:29, :31 k 3, n_old 3 | MATCH |
| 60:13 | "$P_e=0.002$" | w/lab_rule.txt:29 0.00213 | MATCH |
| 60:13 | "$0.0009$" | w/lab_rule.txt:31 0.000875 | MATCH |
| 60:13 | "$\nu=1$ in both views" | w/m_time.txt:178, :180 nu 1 | MATCH |
| 60:13 | "$P_e=0.017$ through $B$ in the CC view" | w/m_time.txt:178 P_B 0.00841, P_e 0.0168 | MATCH |
| 60:13 | "$0.77$ in the MLO view" | w/m_time.txt:180 P_e 0.774 | MATCH |
| 60:13 | "from $0$, $2$, $5$ and $14$" | w/eval_lab.txt:1-4 | MATCH |
| 60:13 | "to $0$, $3$, $5$ and $16$" | w/eval_final.txt:16-19 | MATCH |
| 60:13 | "in the four kinds" | eval files list four kinds | MATCH |
| 60:13 | "one more woman ... two more answer regions" | 3-2, 16-14 | DERIVED |
| 60:13 | "Every other output is identical" (two images differ) | w/cmp_final_vs_lab.txt:1-3 | MATCH |
| 60:17 | "No object of the $152$ images" | w/below_t0.txt:1 | MATCH |
| 60:17 | "all $38\,826$ objects" | w/below_t0.txt:1 "objects 38826 ... 0" | MATCH |
| 60:21 | "one structuring element from the working rectangle" | op/detect.py:164 band of W_SE px at each border | MATCH |
| 60:21 | "can leave out $15$ pixels more" | w/m_field_notes.md:29 trims 1..15; op/detect.py:115 | MATCH |
| 60:21 | "and not $2\mm$" | op/detect.py:14 MARGIN_MM (applies to the skin band, :161) | MATCH |
| 60:21 | "since $f\le0.45$" (lab's remark) | lab/reports/FINAL_REPORT.md:272 "Since f <= 0.45" | MATCH |
| 60:21 | "$f$ reaches $0.47$ in the training pairs" | w/m_views.txt:34 in-band pairs max 0.470 | MATCH (note: over all candidate pairs, :33, max 0.625) |
| 60:23 | "Four statements of the lab" | four listed in the paragraph | MATCH |
| 60:23 | "for the three reasons given in Section time" | cross-reference; writer/tex/33_time.tex:22 states two reasons explicitly (thinned landmarks not independent; continuum of displacements) | NOT FOUND (no script output; I count two in 33_time.tex:22) |
| 60:23 | "$1.7\pm0.5$ bodies per image" | w/m_tissue_final.txt:22 NP all 1.688 +-0.472 | MATCH |
| 60:23 | "in the $16$ images of the four women without any paint" | w/m_tissue_final.txt:3 | MATCH |
| 60:23 | "the exponential law allows one" | lab/reports/FINAL_REPORT.md:196 "at most one per image"; op/body.py:411-412 | MATCH |
| 60:23 | "two strips ... two narrow windows" | op/detect.py:134-135 | MATCH |
| 60:23 | "a single strip of three pixels or more" | no script output | NOT FOUND |
| 60:23 | "its threshold of $1$" | op/temporal.py:137 `nfa <= 1.0` | MATCH |
| 60:23 | "three members matched gave $0.003$, $0.04$ and $0.2$" | w/m_time.txt:210 0.00317 (w08 CC), :232 0.0396 (w34 CC), :228 0.198 (w30 CC) | MATCH |
| 60:23 | "in the three training groups where it happened" | w/m_time.txt:210, 228, 232 (the three own groups with j/k = 3/3) | MATCH |
| 60:25 | "Three points" | three listed | MATCH |
| 60:27 | "Two claims" | two listed | MATCH |
| 60:27 | "decides one group of the $29$ ... in the lab's run and in mine" | w/lab_rule.txt:14, :32 and w/lab_rule_final.txt:14, :32 "pe <= 0.01 and pc <= 1/2 (kept by the count): 1" | MATCH |
| 60:27 | "finds two targets that nothing else finds, both in one woman" | w/m_views.txt:59 | MATCH |
| 60:27 | "answers five regions without a target that nothing else answers" | w/m_views.txt:60 | MATCH |

### writer/tex/70_results.tex

| tex:line | phrase | source: value | verdict |
|---|---|---|---|
| 70:3 | "the $38$ training women" \src{run_all.py} | w/runs_final.log:1 "done 38 women" | MATCH |
| 70:3 | "The four kinds of error" | evaluate output, four kinds | MATCH |
| 70:7 | "among the $19$ women with targets" | w/m_paint_final.txt:128 | MATCH |
| 70:7 | $0.13$ (w18) | w/m_errors.txt:34 | MATCH |
| 70:7 | $0.23$ (w09) | w/m_errors.txt:25 | MATCH |
| 70:7 | $0.32$ (w03) | w/m_errors.txt:19 | MATCH |
| 70:7 | $0.42$ (w31) | w/m_errors.txt:47 | MATCH |
| 70:7 | $2.07$ (w01) | w/m_errors.txt:17 | MATCH |
| 70:7 | $2.79$ (w08) | w/m_errors.txt:24 | MATCH |
| 70:7 | $2.81$ (w19) | w/m_errors.txt:35 | MATCH |
| 70:7 | $3.09$ (w34) | w/m_errors.txt:50 | MATCH |
| 70:7 | $3.37$ (w27) | w/m_errors.txt:43 | MATCH |
| 70:7 | $4.36$ (w11) | w/m_errors.txt:27 | MATCH |
| 70:7 | "above $5$ for the other nine" | w/m_errors.txt:18, 23, 30, 31, 33, 37, 39, 41, 44: 5.87, 10.56, 17.72, 10.48, 5.96, 8.03, 15.17, 19.19, 5.48 | DERIVED: 9 women, minimum 5.48 |
| 70:7 | "less than one half in four women" | the four values above under 0.5 | DERIVED |
| 70:7 | "a single group of three objects in one view in w09" | w/m_errors.txt:220 k=3 | MATCH |
| 70:11 | "three among $19$" | w/eval_final.txt:17; m_groups_final.txt:1 | MATCH |
| 70:11 | "In w12 three regions" | w/eval_final.txt:7 | MATCH |
| 70:11 | "$0.63$, $0.13$ and $0.63$" | w/m_errors.txt:130, :135, :140 | MATCH |
| 70:11 | "one group of nine objects, counted at the lowest threshold" | w/m_errors.txt:146 k=9, s=-3.0 | MATCH |
| 70:11 | "answered with $2.05$" | w/m_errors.txt:145 | MATCH |
| 70:11 | "at $3.9\mm$ from the border of the field on the chest side" | w/m_errors.txt:148 field border 3.9 mm, chest-side border 3.9 mm | MATCH |
| 70:11 | w38 "counted as three objects" | w/m_errors.txt:191, :196 k=3 | MATCH |
| 70:11 | "The lab's operator diagnosed w12 and w13" | w/m_paint.txt (runs/lab):105-106 w13 n_ans 1, w12 n_ans 3; :128 "women without 19: answered 2"; w/eval_lab.txt:2 | MATCH |
| 70:11 | "Two other women ... $-0.30$ (w32) and $-0.29$ (w36)" | w/m_errors.txt:48, :52 maxfinal_all | MATCH |
| 70:15 | "Five of the $39$ target regions" | w/eval_final.txt:18, :20 | MATCH |
| 70:15 | "Three are lost because ... too few or too faint ..., and two because a rule of time" | w/m_errors.txt:75, 113, 64 (no group: w03, w11, w01); :87, :101 (old, registered) | MATCH |
| 70:15 | "None of the five holds three objects with $S\ge\ln7$" | w/m_paint_final.txt:82 "n7>=3 0" of 5; w/m_errors.txt:61, 72, 83, 97, 110 (2, 1, 2, 2, 1) | MATCH |
| 70:20 | caption "The five target regions" | w/m_errors.txt:57 | MATCH |
| 70:20 | caption colour classes $S\ge-3$, $S\ge\ln7$, $0\le S<\ln7$, below $0$ | figure legend thresholds (S_GROUP, MC_THRESHOLD) | MATCH |
| 70:20 | caption "an enlargement by three" | writer/scripts/fig_back2.py:571-572 "zoom x3"; w/fig_back2_notes.md:65 | MATCH |
| 70:30 | w01 MLO strokes 3 | w/m_errors.csv:273 paint_strokes 3 | MATCH |
| 70:30 | "two objects, both with $S\ge\ln7$" | w/m_errors.csv:274 (2), :276 (2) | MATCH |
| 70:30 | "$\NFA_{\mathrm{reg}}=21.6$" | w/m_errors.txt:66 | MATCH |
| 70:31 | w03 MLO strokes 3 | w/m_errors.csv:282 | MATCH |
| 70:31 | "three objects with scores $5.9$, $-0.9$ and $-1.3$" | w/m_errors.csv:283 (3); w/m_errors.txt:73 | MATCH |
| 70:31 | "a disc of $5.1\mm$" | w/target_geometry.txt:7 5.11 | MATCH |
| 70:32 | w11 MLO strokes 3 | w/m_errors.csv:314 | MATCH |
| 70:32 | "three objects with scores $2.4$, $-2.2$ and $-2.8$" | w/m_errors.csv:315 (3); w/m_errors.txt:111 | MATCH |
| 70:32 | "within $1.1\mm$" | w/target_geometry.txt:15 1.11 | MATCH |
| 70:32 | "an image with $93$ objects" | w/target_geometry.txt:15 n(-3) = 93 | MATCH |
| 70:33 | w08 CC strokes 5 | w/m_errors.csv:291 | MATCH |
| 70:33 | "a group of three objects (score $1.62$)" | w/m_errors.txt:86 k=3; w/m_errors.csv:296 1.6192 | MATCH |
| 70:33 | "three of three matched" | w/m_errors.txt:88 | MATCH |
| 70:34 | w09 CC strokes 4 | w/m_errors.csv:302 | MATCH |
| 70:34 | "a group of four objects (score $1.87$)" | w/m_errors.txt:100 k=4; w/m_errors.csv:307 1.8670 | MATCH |
| 70:34 | "$\nu=4$, $P_e=2.3\times10^{-4}$, no new object" | w/m_errors.txt:101 nu=4, P_e 0.000233, n_new 0 | MATCH |
| 70:37 | caption "$S\ge-3$ ... within $2\mm$" | w/m_errors.txt:61 "objects inside or within 2 mm", "S>=-3" | MATCH |
| 70:42 | "There are $16$" | w/eval_final.txt:19 | MATCH |
| 70:42 | "in $11$ women" | w/eval_final.txt:1-15 (11 women with false regions > 0) | DERIVED: count 11 |
| 70:42 | "Nine are answered as single groups and seven through a pair" | w/m_errors.txt:120-196 rules (9 "single image alone", 7 "pair") | DERIVED |
| 70:42 | "none is a new body" | w/m_errors.txt:120-196; w/fig_back2_notes.md:112 | MATCH |
| 70:42 | "Six regions lie along one fibre, vessel wall or edge" | writer's reading | NOT FOUND (reading; Table false lists 6 rows with F13) |
| 70:42 | "with at most one member at the paint" | w/m_errors.csv members_at_paint 0, 0, 0, 0, 1, 0 for those 6 | MATCH |
| 70:42 | "Three are groups of painted calcifications that the radiologists did not circle" | writer's reading (paint counts w14 MLO 3/4, w23 CC 7/11, w23 MLO 5/6: w/m_errors.csv:418, 446, 478) | NOT FOUND (reading; w38's two regions are also painted and outside any target, so the count of three depends on the classification) |
| 70:42 | "Three are one bright structure counted as three or four objects" | writer's reading; k = 3, 3, 4 at w/m_errors.txt:191, 196, 186 | "Three": NOT FOUND (reading); "three or four": MATCH |
| 70:42 | "One is a second region inside a target" | w/m_errors.txt:179 | MATCH |
| 70:42 | "For three I can name no cause" | 16 - 6 - 3 - 3 - 1 | DERIVED: 3 |
| 70:42 | "ten scattered objects in a disc of $8\mm$ (w23 CC)" | w/m_errors.txt:166 k=10, r=8.0 mm | MATCH |
| 70:48 | caption "The $16$ answer regions" | w/eval_final.txt:19 | MATCH |
| 70:48 | caption "Tiles of $15\mm$" | writer/scripts/fig_back2.py:589; w/fig_back2_notes.md:89 | MATCH |
| 70:58 | w02 MLO single 0.66, k 7, paint 0 | w/m_errors.csv:325 single, :324 0.6591, :326 7, :330 0 | MATCH |
| 70:59 | w09 CC single 0.90, k 6, paint 0; "five of six objects new ($P_e=1$)" | w/m_errors.csv:339, 338 (0.8991), 340, 344; w/m_errors.txt:127 n_new=5, P_e=1 | MATCH |
| 70:60 | w12 CC pair 0.63, k 5, paint 0, alone 0.19 | w/m_errors.csv:353, 352 (0.6290), 354, 360, 356 (0.1934) | MATCH |
| 70:61 | w12 CC single 0.13, k 3, paint 0 | w/m_errors.csv:369, 368 (0.1317), 370, 374 | MATCH |
| 70:62 | w12 MLO pair 0.63, k 3, paint 0, alone -0.33 | w/m_errors.csv:383, 382, 384, 390, 386 (-0.3293) | MATCH |
| 70:63 | w13 CC single 2.05, k 9, paint 0 | w/m_errors.csv:399, 398 (2.0504), 400, 404 | MATCH |
| 70:64 | w14 MLO single 0.63, k 4, paint 3 | w/m_errors.csv:413, 412 (0.6261), 414, 418 | MATCH |
| 70:65 | w17 MLO single 0.18, k 7, paint 1 | w/m_errors.csv:427, 426 (0.1783), 428, 432 | MATCH |
| 70:66 | w23 CC single 0.88, k 11, paint 7 | w/m_errors.csv:441, 440 (0.8848), 442, 446 | MATCH |
| 70:67 | w23 CC pair 1.35, k 10, paint 0, disc 8 mm, alone -0.32 | w/m_errors.csv:455, 454 (1.3499), 456, 462, 458 (-0.3196); w/m_errors.txt:166 r=8.0 | MATCH |
| 70:68 | w23 MLO pair 1.35, k 6, paint 5, alone -0.09 | w/m_errors.csv:471, 470, 472, 478, 474 (-0.0854) | MATCH |
| 70:69 | w25 MLO single 1.25, k 13, paint 11 | w/m_errors.csv:487, 486 (1.2495), 488, 492 | MATCH |
| 70:70 | w28 CC single 0.65, k 12, paint 0 | w/m_errors.csv:501, 500 (0.6515), 502, 506 | MATCH |
| 70:71 | w34 CC pair 3.09, k 4, paint 0, "four objects", alone -0.01 | w/m_errors.csv:515, 514 (3.0898), 516, 522, 518 (-0.0108) | MATCH |
| 70:72 | w38 CC pair 0.86, k 3, paint 3, "three objects", alone 0.36 | w/m_errors.csv:531, 530 (0.8647), 532, 538, 534 (0.3557) | MATCH |
| 70:73 | w38 MLO pair 0.86, k 3, paint 3, alone -0.08 | w/m_errors.csv:547, 546, 548, 554, 550 (-0.0767) | MATCH |
| 70:76 | caption "The $16$ answer regions"; "within $6\px$ of the paint" | w/eval_final.txt:19; w/m_errors.txt:123 "within 6 px of paint" | MATCH |
| 70:81 | "Of the $34$ targets found" | w/m_errors.txt:247-249 (2+21+11); 39-5 | MATCH |
| 70:81 | "$21$ ... with a pair score" | w/m_errors.txt:248 | MATCH |
| 70:81 | "$11$ by a single group" | w/m_errors.txt:249 | MATCH |
| 70:81 | "two by a new body" | w/m_errors.txt:247 | MATCH |
| 70:83 | "$1$, $3$, $7$ and $11$" | w/m_nopair.txt:40-43 | MATCH |
| 70:83 | "against $0$, $3$, $5$ and $16$" | w/m_nopair.txt:18-21 | MATCH |
| 70:83 | "the two targets of w31" | w/m_nopair.txt:38 | MATCH |
| 70:83 | "answers five regions without a target" | w/m_nopair.txt:21 vs :43 (16 - 11); w/m_views.txt:60 | MATCH |
| 70:83 | "it changes no woman without a target" | w/m_nopair.txt:19, :41 (3 and 3) | MATCH |
| 70:83 | "Nineteen of the $21$" | w/m_errors.txt:251 | MATCH |
| 70:85 | "$1$, $4$, $5$ and $18$" | w/m_notime.txt:41-44 | MATCH |
| 70:85 | "the two targets of w18" | w/m_notime.txt:34 | MATCH |
| 70:85 | "They lose the two targets of w08 CC and w09 CC" | w/m_notime.txt:24-46 (w08 absent, w09 :28 not found 0) vs :6-7 | MATCH |
| 70:85 | "remove three groups outside targets, in w25 CC, w30 CC and w34 CC" | w/m_time.txt:168 (w25 CC dism, out), :228 (w30 CC stable, out), :232 (w34 CC old, out) | MATCH |
| 70:85 | "The first two would be answer regions" | w/m_notime.txt:36 (w25 false 2 vs 1 at :14), :38 (w30) | MATCH |
| 70:85 | "Of the $63$ groups of the recent images" | w/m_time.txt:184 "recent groups submitted: 63"; (29 at :181 + 34 at :237) | MATCH |
| 70:85 | "five are removed by a rule of time" | w/m_time.txt:181 (dismissed 2) + :210, :228, :232 (3) | DERIVED: 2 + 3 = 5 |
| 70:85 | "two of them in targets" | w/m_time.txt:154 (w09 CC IN), :210 (w08 CC IN) | MATCH |
| 70:87 | "$127$ fine objects ... against $134$" | w/m_cells.txt:122 | MATCH |
| 70:87 | "at the paint they are $25$ in both cases" | w/m_cells.txt:122 | MATCH |
| 70:87 | "away from it $102$ against $108$" | w/m_cells.txt:122 | MATCH |
| 70:87 | "$304$ against $325$" | w/m_cells.txt:128 | MATCH |
| 70:87 | "$0.51\pm0.08$ per image against $0.57\pm0.08$" | w/m_cells.txt:132 | MATCH |
| 70:87 | "within one standard error" | w/m_cells.txt:132 away 0.49+-0.08 vs 0.53+-0.08 | DERIVED: difference 0.04 < 0.08 |
| 70:91 | "$1306$ calcifications on the $152$ images" | w/m_paint_final.txt:26 (1306); w/m_errors.txt:204 (152 images) | MATCH |
| 70:91 | "$8.6$ per image" | 1306/152 (not printed by m_paint; printed by w/m_errors.txt:204 8.59) | DERIVED: 8.59 |
| 70:91 | "$664$ of them are at the paint" | w/m_paint_final.txt:26 | MATCH |
| 70:91 | "In the $30$ images without any paint" | w/m_errors.txt:206 | MATCH |
| 70:91 | "$2.7$ calcifications per image" | w/m_errors.txt:206 2.73 | MATCH |
| 70:91 | "$7\,\%$ under $0.2\mm$" | w/m_paint_final.txt:7 | MATCH |
| 70:91 | "$24\,\%$ from $0.2$ to $0.3\mm$" | w/m_paint_final.txt:8 | MATCH |
| 70:91 | "$60$ to $75\,\%$ from $0.3$ to $1.5\mm$" | w/m_paint_final.txt:9-12 | MATCH |
| 70:91 | "$94\,\%$ above" | w/m_paint_final.txt:13-14 (118/128, 30/30) | DERIVED: 148/158 = 0.937 |
| 70:95 | "a median of $53$ seconds" \src{run_all.py} | run_all output w/runs_final.log:1 holds only "done 38 women"; value at w/m_errors.txt:209 (53 s), w/m_errors.csv:565 (53.2) | NOT FOUND in run_all.py output (found in m_errors output) |
| 70:95 | "at most $153$ seconds" | w/m_errors.txt:209; w/m_errors.csv:566 152.9 | NOT FOUND in run_all.py output (found in m_errors output) |
| 70:95 | "in one process and one thread" | writer/scripts/run_all.py:15 (thread env = 1), :17 one run_one.py process per woman | MATCH |
| 70:95 | "at most $1.2$ gigabytes" | w/m_errors.txt:210 max 1199 MB; w/m_errors.csv:568 1199.4 | NOT FOUND in run_all.py output (found in m_errors output). Note: organiser_run/summary.json "largest_memory_mb": 1293 for the organiser's run |
| 70:95 | "(median $0.8$)" | w/m_errors.txt:210 median 791 MB | NOT FOUND in run_all.py output (found in m_errors output) |
| 70:95 | "limits of $30$ minutes and $4$ gigabytes" | w/m_errors.txt:209-210 "limit 30 min", "limit 4 GB"; organiser_run/summary.json "over 30 min", "over 4 GB" | MATCH |
| 70:95 | "six women running at once" | w/m_errors.txt:208 (printed text); writer/scripts/run_all.py:22 default j = 6 | MATCH |

### writer/CHANGES.md

| line | phrase | source: value | verdict |
|---|---|---|---|
| CH:3 | "lab/operators/final/ (8 files)" | ls: 8 .py files | MATCH |
| CH:3 | "the same 8 files" | ls writer/operator: 8 .py files | MATCH |
| CH:3 | body.py and views.py byte-identical | md5sum: 56b504e7... and 634a6ea6... equal in both trees (w/operator_md5.txt:1, :8) | MATCH |
| CH:4 | "Section 6" | writer/REPORT.aux sec:changes = 6 | MATCH |
| CH:5 | "the 38 training women" | w/eval_final.txt:21 | MATCH |
| CH:7 | "The four kinds of error" | eval files | MATCH |
| CH:14 | lab's final operator 0 / 2 / 5 / 14 | w/eval_lab.txt:1-4 | MATCH |
| CH:15 | writer's operator 0 / 3 / 5 / 16 | w/eval_final.txt:16-19 | MATCH |
| CH:23 | "reproduces the lab's run on all 152 images (work/runs/replay_lab)" | w/replay_lab.log:1 "replayed 38 women"; no comparison output for replay_lab vs lab in writer/work | NOT FOUND |
| CH:24-25 | "label images, region scores and calcification rows equal to 1e-9" | writer/scripts/compare_runs.py:6, :17, :20 (atol=1e-9; labels array_equal) | MATCH |
| CH:34 | "detect.py (222 -> 192 lines)" | wc -l: lab/operators/final/detect.py 222, writer/operator/detect.py 192 | MATCH |
| CH:35 | "groups.py (110 -> 97)" | wc -l 110 / 97 | MATCH |
| CH:36 | "morpho.py (178 -> 141)" | wc -l 178 / 141 | MATCH |
| CH:37 | "particles.py (155 -> 104)" | wc -l 155 / 104 | MATCH |
| CH:37 | "tail_fit(v, cell, t0=T0)" | op/particles.py:50 | MATCH |
| CH:39 | "operator.py (189 -> 190)" | wc -l 189 / 190 | MATCH |
| CH:39 | "the calcification threshold is ln 7, not ln 12 as one comment said" | lab/operators/final/operator.py:176 "ln 12 - ln mu"; op/operator.py:177 "ln 7 - ln mu" | MATCH |
| CH:41 | "on the 152 images is identical" | w/cmp_final_vs_c23.txt:1 | MATCH |
| CH:42 | "0 of 152 images differ" | w/cmp_final_vs_c23.txt:1 | MATCH |
| CH:47 | `p = min(1.0, nq*np.pi*res*res/max(area, 1.0))` | op/temporal.py:178 | MATCH |
| CH:48 | `1 - exp(-nq*pi*res^2/area)` | lab/operators/final/temporal.py:184 | MATCH |
| CH:50 | "hard core of 2 RES" | op/temporal.py:215 | MATCH |
| CH:52 | "report, Section 3.10" | writer/REPORT.aux sec:time = 3.10 | MATCH |
| CH:54 | "the 76 pairs of exams" | w/m_time.txt:5 | MATCH |
| CH:54 | "between 1.001 and 1.07" | w/m_time.txt:99 | DERIVED: 1.0008, 1.0725 |
| CH:55 | "at the level 1 or at the level 0.01" | w/m_time.txt:100 | MATCH |
| CH:55 | "work/runs/v_c2_regp is identical to work/runs/lab on 152 images" | no comparison output in writer/work (runs/v_c2_regp exists; no cmp file) | NOT FOUND |
| CH:56 | "Errors: 0 / 2 / 5 / 14, unchanged" (C2) | no evaluate output of runs/v_c2_regp in writer/work | NOT FOUND |
| CH:61 | `k, n_old, pe, n_new, n_gone, pi, pc, nu, pa, pb`; `pe = min(1.0, 2*min(pa, pb))` | op/temporal.py:343, :340 | MATCH |
| CH:65 | `1 - exp(-lambda*pi*(RES + rho_i)^2)` | lab/operators/final/temporal.py:321 | MATCH |
| CH:77 | "Proposition 14 of the report" | writer/REPORT.aux prop:wasthere = 14 | MATCH |
| CH:78 | "ALPHA_E = 0.01" | op/temporal.py:194 | MATCH |
| CH:78 | "the count test pc > 1/2" | op/temporal.py:349 | MATCH |
| CH:83 | "Of the 29 groups" | w/lab_rule.txt:32; w/lab_rule_final.txt:32 | MATCH |
| CH:83 | "the lab's rule dismissed four (w09 CC, w25 CC, w38 CC, w38 MLO)" | w/lab_rule.txt:5, :19, :29, :31, :32 | MATCH |
| CH:84 | "the proved one dismisses two" | w/lab_rule_final.txt:32 | MATCH |
| CH:84 | "w09 CC, P_e 2.3e-4" | w/lab_rule_final.txt:5 0.000233 | MATCH |
| CH:84 | "w25 CC, P_e 1.4e-3" | w/lab_rule_final.txt:19 0.00145; w/m_time.txt:168 P_A 0.000723 (P_e = 2 P_A); exact 0.0014464 in runs/final/w25/internals.pkl LOG (read by me) | MATCH |
| CH:85 | "The two groups of w38 are kept: three objects" | w/m_errors.txt:190-198 (two w38 regions), :191, :196 k=3 | MATCH |
| CH:86 | "nu = 1" | w/m_time.txt:178, :180 | MATCH |
| CH:86 | "P_e 0.017 in CC through B" | w/m_time.txt:178 0.0168 (P_B 0.00841) | MATCH |
| CH:86 | "0.77 in MLO" | w/m_time.txt:180 0.774 | MATCH |
| CH:86 | "final score 0.86" | w/m_errors.txt:190, :195; w/cmp_final_vs_lab.txt:1-2 | MATCH |
| CH:87 | "Only the two recent images of w38 differ" | w/cmp_final_vs_lab.txt:1-3 | MATCH |
| CH:88 | "0 / 2 / 5 / 14 -> 0 / 3 / 5 / 16" | w/eval_lab.txt:1-4; w/eval_final.txt:16-19 | MATCH |
| CH:88 | "One more woman ... two more answer regions" | 3-2, 16-14 | DERIVED |
| CH:90 | "decides one group of the 29" | w/lab_rule_final.txt:32 | MATCH |
| CH:90 | "P_e 0.0099" | w/lab_rule_final.txt:14 | MATCH |
| CH:90 | "7 new members" | w/lab_rule_final.txt:14 n_new 7 | MATCH |
| CH:90 | "P_c 0.007" | w/lab_rule_final.txt:14 | MATCH |
| CH:91 | "the same group, and no other, in the lab's run" | w/lab_rule.txt:14, :32 (1) | MATCH |
| CH:91 | "P_e 0.0023 there" | w/lab_rule.txt:14 0.00228 | MATCH |
| CH:93 | "P_e <= 0.01 in 2 of 2331 tests" | w/m_time.txt:186 | MATCH |
| CH:93 | "0 of the 228 tests" | w/m_time.txt:192 | MATCH |
| CH:97 | "counting three members on the evidence of one prior body" | w/lab_rule.txt:29, :31 n_old 3; w/m_time.txt:178, :180 nu 1 | MATCH |
| CH:98 | "predicted failure F11" | writer/REPORT.aux F:rim = F11 | MATCH |
| CH:104 | "Proposition 8" | writer/REPORT.aux prop:cell = 8 | MATCH |
| CH:104 | "none of the 38 826 objects of the 152 images" | w/below_t0.txt:1 | MATCH |
| CH:113 | "Proposition 6 and failure F5" | writer/REPORT.aux prop:cross = 6, F:vessel = F5 | MATCH |
| CH:114 | "(Section 3.6)" | writer/REPORT.aux sec:score = 3.6 | MATCH |
| CH:115 | "(Section 3.10)" | writer/REPORT.aux sec:time = 3.10 | MATCH |
| CH:116 | "(Assumption A6)" | writer/REPORT.aux A:body = A6 | MATCH |
| CH:121 | "Section 6.2 of the report" | writer/REPORT.toc:48 "6.2 Corrections to the account" | MATCH |

### Table kmin (50_failures.tex:32-37), cell by cell against w/minimal_group.txt (uniform background tables)

```
50_failures.tex:32 | n=5 NFA<1 1mm(0.9) = 3 | minimal_group.txt:47 = 3 | MATCH
50_failures.tex:32 | n=5 NFA<1 2mm(1.9) = 3 | minimal_group.txt:47 = 3 | MATCH
50_failures.tex:32 | n=5 NFA<1 4mm(3.9) = 3 | minimal_group.txt:47 = 3 | MATCH
50_failures.tex:32 | n=5 NFA<1 8mm(7.9) = 5 | minimal_group.txt:47 = 5 | MATCH
50_failures.tex:32 | n=5 NFA<=1/4 1mm(0.9) = 3 | minimal_group.txt:60 = 3 | MATCH
50_failures.tex:32 | n=5 NFA<=1/4 2mm(1.9) = 3 | minimal_group.txt:60 = 3 | MATCH
50_failures.tex:32 | n=5 NFA<=1/4 4mm(3.9) = 4 | minimal_group.txt:60 = 4 | MATCH
50_failures.tex:32 | n=5 NFA<=1/4 8mm(7.9) = -- | minimal_group.txt:60 = - | MATCH
50_failures.tex:33 | n=10 NFA<1 1mm(0.9) = 3 | minimal_group.txt:49 = 3 | MATCH
50_failures.tex:33 | n=10 NFA<1 2mm(1.9) = 3 | minimal_group.txt:49 = 3 | MATCH
50_failures.tex:33 | n=10 NFA<1 4mm(3.9) = 4 | minimal_group.txt:49 = 4 | MATCH
50_failures.tex:33 | n=10 NFA<1 8mm(7.9) = 5 | minimal_group.txt:49 = 5 | MATCH
50_failures.tex:33 | n=10 NFA<=1/4 1mm(0.9) = 3 | minimal_group.txt:62 = 3 | MATCH
50_failures.tex:33 | n=10 NFA<=1/4 2mm(1.9) = 3 | minimal_group.txt:62 = 3 | MATCH
50_failures.tex:33 | n=10 NFA<=1/4 4mm(3.9) = 4 | minimal_group.txt:62 = 4 | MATCH
50_failures.tex:33 | n=10 NFA<=1/4 8mm(7.9) = 6 | minimal_group.txt:62 = 6 | MATCH
50_failures.tex:34 | n=20 NFA<1 1mm(0.9) = 3 | minimal_group.txt:50 = 3 | MATCH
50_failures.tex:34 | n=20 NFA<1 2mm(1.9) = 3 | minimal_group.txt:50 = 3 | MATCH
50_failures.tex:34 | n=20 NFA<1 4mm(3.9) = 4 | minimal_group.txt:50 = 4 | MATCH
50_failures.tex:34 | n=20 NFA<1 8mm(7.9) = 6 | minimal_group.txt:50 = 6 | MATCH
50_failures.tex:34 | n=20 NFA<=1/4 1mm(0.9) = 3 | minimal_group.txt:63 = 3 | MATCH
50_failures.tex:34 | n=20 NFA<=1/4 2mm(1.9) = 4 | minimal_group.txt:63 = 4 | MATCH
50_failures.tex:34 | n=20 NFA<=1/4 4mm(3.9) = 5 | minimal_group.txt:63 = 5 | MATCH
50_failures.tex:34 | n=20 NFA<=1/4 8mm(7.9) = 7 | minimal_group.txt:63 = 7 | MATCH
50_failures.tex:35 | n=50 NFA<1 1mm(0.9) = 3 | minimal_group.txt:51 = 3 | MATCH
50_failures.tex:35 | n=50 NFA<1 2mm(1.9) = 4 | minimal_group.txt:51 = 4 | MATCH
50_failures.tex:35 | n=50 NFA<1 4mm(3.9) = 5 | minimal_group.txt:51 = 5 | MATCH
50_failures.tex:35 | n=50 NFA<1 8mm(7.9) = 7 | minimal_group.txt:51 = 7 | MATCH
50_failures.tex:35 | n=50 NFA<=1/4 1mm(0.9) = 3 | minimal_group.txt:64 = 3 | MATCH
50_failures.tex:35 | n=50 NFA<=1/4 2mm(1.9) = 4 | minimal_group.txt:64 = 4 | MATCH
50_failures.tex:35 | n=50 NFA<=1/4 4mm(3.9) = 6 | minimal_group.txt:64 = 6 | MATCH
50_failures.tex:35 | n=50 NFA<=1/4 8mm(7.9) = 8 | minimal_group.txt:64 = 8 | MATCH
50_failures.tex:36 | n=100 NFA<1 1mm(0.9) = 4 | minimal_group.txt:52 = 4 | MATCH
50_failures.tex:36 | n=100 NFA<1 2mm(1.9) = 4 | minimal_group.txt:52 = 4 | MATCH
50_failures.tex:36 | n=100 NFA<1 4mm(3.9) = 6 | minimal_group.txt:52 = 6 | MATCH
50_failures.tex:36 | n=100 NFA<1 8mm(7.9) = 9 | minimal_group.txt:52 = 9 | MATCH
50_failures.tex:36 | n=100 NFA<=1/4 1mm(0.9) = 4 | minimal_group.txt:65 = 4 | MATCH
50_failures.tex:36 | n=100 NFA<=1/4 2mm(1.9) = 5 | minimal_group.txt:65 = 5 | MATCH
50_failures.tex:36 | n=100 NFA<=1/4 4mm(3.9) = 7 | minimal_group.txt:65 = 7 | MATCH
50_failures.tex:36 | n=100 NFA<=1/4 8mm(7.9) = 11 | minimal_group.txt:65 = 11 | MATCH
50_failures.tex:37 | n=200 NFA<1 1mm(0.9) = 4 | minimal_group.txt:53 = 4 | MATCH
50_failures.tex:37 | n=200 NFA<1 2mm(1.9) = 5 | minimal_group.txt:53 = 5 | MATCH
50_failures.tex:37 | n=200 NFA<1 4mm(3.9) = 7 | minimal_group.txt:53 = 7 | MATCH
50_failures.tex:37 | n=200 NFA<1 8mm(7.9) = 11 | minimal_group.txt:53 = 11 | MATCH
50_failures.tex:37 | n=200 NFA<=1/4 1mm(0.9) = 4 | minimal_group.txt:66 = 4 | MATCH
50_failures.tex:37 | n=200 NFA<=1/4 2mm(1.9) = 5 | minimal_group.txt:66 = 5 | MATCH
50_failures.tex:37 | n=200 NFA<=1/4 4mm(3.9) = 8 | minimal_group.txt:66 = 8 | MATCH
50_failures.tex:37 | n=200 NFA<=1/4 8mm(7.9) = 12 | minimal_group.txt:66 = 12 | MATCH
```

### Not done

- I did not run `compare_runs.py` or `evaluate.py` to supply the three CHANGES.md claims that have no saved output (CH:23, CH:55, CH:56); they stay NOT FOUND.
- I did not re-run any writer script; every number is traced to saved outputs, the code, or my own arithmetic in `writer_review/n3_scratch/derive.py`.
- Figure contents were checked only through the figure scripts and their notes, not by looking at the images.
