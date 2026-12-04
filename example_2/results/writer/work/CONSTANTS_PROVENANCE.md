# Provenance of the kind-E constants of lab/operators/final/model.py PARAMS

Scope: the constants at model.py:41 (tail_shape), :45-46 (prior_a, prior_q), :48 (unit_c), :49 (mines), :53 (obj
priors), :56-58 (spacing). Paths are relative to `lab/` unless they start with `writer/`.

Method: copies of lab.py, labels.py, hyper.py, chain.py, tailshape.py, calib.py, staging model.py and both
`layout_tools.py` in `writer/work/repro/code/`, paths only patched (ROOT reads the lab in place, writes go to
`writer/work/repro/out/`); runs `python3 -B`, nothing written under lab/. Drivers in writer/work/repro/: run_chain.py
(`out/tables/chain_repro_fin2.txt`), code/tailshape.py, layout_counts.py, check_delivered.py, c296.py. Lab caches
`work/r3/cache/{base,fin2}.pkl` read in place; no heavy cache rebuilt.

Identification of the inputs:
- `cfg_final5.pkl` = `cfg_pl_founder.pkl` (all entries equal); its chain log is `work/r3/tables/chain_pl_founder.txt`
  (cited by FINAL_REPORT §10 for §5), made by `quick.py` (quick.py:35 calls chain.estimate) on cache fin2.
- fin2 holds the delivered statistics (STATE.md:381: delivered V with cap weights, Th, ungated registration). On
  f0001, f0080 and f0170, `operators/final/model.py candidates()` with its own PARAMS gives tables equal to fin2's.
  Referee E reports all 217 frames equal (reviews/E3_const_results.md:34). I did not check 217.
- Cache base: `model` field "round-2 statistics (cache o3)", aux None, no registration offsets (STATE.md:282).
- My chain run on fin2 used the flags `place=founder obj_group=L obj_nlaw=null obj_deconv=1 tail_shape={...}
  mines_prior=[1,0.0867] layout3={gate:bayes, foreign:0}` returns cfg_final5 exactly (max |diff| 0 over all
  entries); its run gives 90 / 61 / 142, identifying the configuration as the lab's.

## 1. tail_shape  V = (1.01, 1.03, 1.04, 1.10), Th = (1.11, 1.07, 1.02, 1.08)

(a) **Source.**
- Script: `work/r3/tailshape.py`, second half (lines 44-67): `prof_lab` (46-52) and the loop (53-63).
- Command `tailshape.py base` -> `tables/tailshape_base.txt` block "non-mine peaks only" (rows 10-17), written
  20:17, before registration was adopted (STATE.md:348) and before fin2 existed (22:42).
- Input: cache **base** (round-2 statistics, no thermal registration); 185 layout-registered frames (tailshape.py:58).
- Points: each list is the peaks of one statistic in one band (rows with T[:,3]==k and T[:,4]==b, reading column
  5+k). A peak is kept only if its label is 0 (tailshape.py:59, labels.point_labels at labels.py:20-29). Label 0
  means not in a box ±2 px and not within 0.5 frame-AT-size of any layout site.
- Nothing in chain.py estimates the shapes. They are typed in by hand as the `tail_shape=` flag (README.md:23-24;
  final/queue2.sh:11). `loso.py:10` and `final/loso_parts.py:13` read `cache/tailshape_base.pkl`.

(b) **Estimator.** Per list of non-mine peaks with n ≥ 30: m = ceil(max(40, 0.3n)) − 1, t = x_(m+1), positive
excesses e_i = x_(i) − t (r0 of them, nothing censored); profile Weibull log-likelihood l(k) = r0 ln k −
r0 ln(Σ e_i^k/r0) + (k−1) Σ ln e_i − r0. k per statistic and band = argmax on grid 0.5:0.01:2.5 of Σ l(k) over 185 lists.

(c) **Reproduced.**
- `tailshape.py base` (copy): V 1.01 1.03 1.04 1.10, Th 1.11 1.07 1.02 1.08; file byte-identical to the lab's.
- The same script on **fin2** (delivered statistics) gives V 1.01 1.03 1.04 1.10 and **Th 1.11 1.08 1.02 1.09**.
- The lab's own `tables/tailshape_th_reg.txt` (21:06, a registration cache) also has Th 1.08, 1.09; not used.

(d) **Targets and errors.**
- Targets enter: boxes and layout sites decide which peaks are "non-mine". No error count is used in the estimate.
- Labelled set chosen over the label-free one (0.99-1.06) by statement; the STATE.md ladder records "+tail shape
  ... +26 ± 7" (count worse, kept). I found no search on the count.

## 2. prior_a = ((8.1777, 88.9865), (1.8438, 9.2413)) and 3. prior_q = ((3.896, 1.3011), (2.7186, 2.3053))

(a) **Source.**
- chain.py:12-14 (stage A) calls `hyper.cand_priors` (hyper.py:37-59), which uses `site_points` (23-30), `_pick`
  (31-36), `_ml` (11-17) and `_moments` (18-22).
- Input: cache fin2 (delivered statistics). The stage-A run has weak priors Gamma(1.5,5) and Beta(1.5,1.5), c=1,
  round-2 objects and no spacing (chain.py:12). Those settings do not reach the estimate: it reads only the
  candidate evidences U and u_min. U is computed before any mixture (model.py:768) and depends on the tail shapes
  above, which come from base.
- The fin2 tables carry a registration pass that was itself run with an earlier set of priors (statcfg_fin2.pkl:
  c=3.32, prior_a[0]=(8.41, 92.2)). The delivered PARAMS give the same tables on the 3 frames I checked.
- Frames: the 185 registered frames with at least 4 points.
- Points per frame: every box, plus every unboxed layout site in view of either kind (boxed-elsewhere or probable
  190/191), at margin 0 with a tolerance of 0.5 frame-AT (hyper.py:25-29).

(b) **Estimator.**
- Per point, U of the candidate with largest U_V+U_Th in box ±2 px / within tolerance; none -> U = 0.
- Per frame and sensor, ML (EM, 200 it.) of the zero-inflated "Lehmann" law: shows w.p. q, then u − u_min ~ Exp(a).
- Across frames, weighted by number of points: mean μ, sd σ. a: Gamma by moments, shape (μ/σ)², rate μ/σ².
  q: Beta(1 + m_q k, 1 + (1 − m_q) k), k = max(m(1−m)/s² − 1, 1): **mode** at the mean m_q (hyper.py:21-22).

(c) **Reproduced exactly.** Gamma(8.17767, 88.98648) and Gamma(1.84382, 9.24134); Beta(3.89604, 1.30111) and
Beta(2.71860, 2.30534). These are cfg_final5 to all digits, and PARAMS is the rounding. Moments printed: a_V
0.092/0.032, q_V 0.906/0.143, a_Th 0.200/0.147, q_Th 0.568/0.247.

(d) **Targets and errors.** Boxes and layout sites (mines in view, boxed or not) enter directly. The probable sites
190 and 191 were added to the layout from round-2 operator answers (layout/repair.py:24-29). No error count is used.

## 4. unit_c = 3.48

(a) **Source.**
- chain.py:16-22 (stage B) and `hyper.cand_per_mine` (hyper.py:60-65).
- Input: fin2, the stage-A priors, mines (1, 0.0867), and all 217 frames (fids = lab.FIDS).
- The runs use **object_level='max'** (chain.py:18). That is the round-2 grouping of candidates by log-odds,
  staging model.py:780-781. Spacing is off.

(b) **Estimator.** c = Σ_frames Σ_candidates σ(Lc) / Σ_frames Σ_objects σ(L_sensor). Start at 4.0, iterate
c ← c_measured (rounded to 0.01) until |Δ| < 0.05.

(c) **Reproduced exactly.** The iteration goes 4.00 → 3.48 → 3.48.
- On the delivered (level-3) objects: 7772.18 / 2624.26 = **2.9617** (spacing on or off); iterated with the
  delivered priors fixed: 3.48 → 2.9617 → 2.96 → 2.9634, fixed point **2.96**.
- Delivered config with c = 2.96, nothing re-estimated: 92 / 59 / 142 vs 90 / 61 / 142 (`out/tables/c296.txt`).

(d) **Targets and errors.** No targets enter the ratio. Targets enter indirectly through prior_a and prior_q. No
error count is used: chain.py:71-73 and quick.py:37-38 compute counts only after estimate() returns.

## 5. mines = (1.0, 0.0867)  ("mean 11.5 mines in view")

(a) **Source.**
- **Not computed by the chain**: chain.py:9 takes the input flag `mines_prior` (typed [1.0,0.0867] in
  final/queue2.sh:11, final/remeasure.py:13); chain.py:16, :41 pass it to mines_shape/rate and obj_mines.
- The number comes from `work/r3/layout/mines_in_view.py`, which writes `tables/mines_in_view_repaired.txt`:20
  ("[boxed] all n 185 mean 11.54 sd 4.65"). Rate = 1/11.54. STATE.md:339 says "shape 1, rate 1/11.54".
- mines_in_view.py:19 hard-codes `LAB='/lab'` (another tree): it writes there.

(b) **Estimator.** The mean over the 185 registered frames of the number of repaired-layout sites of kind 'boxed'
(boxed in at least one frame) whose predicted centre is in the frame (mines_in_view.py:34-41), then rate = 1/mean.
The shape 1 (exponential) is not estimated; it is a choice (see d).

(c) **Reproduced.** From layouts.pkl I get mean 11.535 and sd 4.648, so 1/mean = 0.08669, which rounds to 0.0867.
Session-out means 11.38 / 11.69 / 11.54 (loso.py:10) are as in the lab's table.

(d) **Targets and errors.**
- The layout (built from the boxes, repaired with round-2 operator outputs) is the only input to the mean.
- The **shape** was chosen on operator counts (STATE.md:337-341): Gamma(6.16, 0.534) gave 388 answers on mine-free
  composites, exponential 153; dev compared too (−1 ± 8.6). The mean looked at no error count; the form did.

## 6. obj_prior_a = (10.3199, 140.6603), obj_prior_q = (3.6241, 1.2105)

(a) **Source.**
- chain.py:38-44 (stage C) calls `hyper.obj_priors` (hyper.py:66-86).
- Input: fin2 with the final prior_a, prior_q and c = 3.48. Object level 3, round-2 grouping ('L'), one
  deconvolution pass, no spacing.
- The object mixture inside this run uses **weak object priors** Gamma(1.5, 5) and Beta(1.5, 1.5) (chain.py:40).
- Frames and points: the same 185 registered frames and site points as §2.

(b) **Estimator.**
- Per point, the object (founder position) with largest object statistic z in box ±2 px / site tolerance, else
  z = 0; per frame ML of the zero-inflated exponential (shows w.p. q, z ~ Exp(a)); across frames `_moments` as §2.
- Caveat from reading model.py:500-510 (not separately measured): with obj_deconv=1, z is recomputed with weights
  1 − ρ from a first pass. In stage C that first pass used the weak priors. In the delivered operator it uses the
  estimated ones, so the z the priors were fitted on is not exactly the operator's z.

(c) **Reproduced exactly.** Gamma(10.31987, 140.66028), Beta(3.62408, 1.21053); moments a 0.073/0.023, q 0.926/0.134.

(d) **Targets and errors.** Boxes and layout sites enter. z depends on c and on the candidate priors. No error count.

## 7. spacing.pattern  m = (−2.4629, −1.7067), s = (1.1638, 0.5992)

(a) **Source.**
- chain.py:49-52 (stage D0, gate 'bayes') calls `hyper.pattern_law` (hyper.py:119-129).
- Input: a run on fin2 with every upstream constant final and spacing off.
- Frames: all 217 are scanned; the 189 frames with a unique main group of at least 4 anchors are used (n = 34 with
  fewer than 6 anchors, 155 with at least 6).

(b) **Estimator.**
Anchors = objects with L_sensor ≥ 0; main group = largest set linked at 3 × median NN distance; per frame
v = ln max(cv of NN distances in the group, 1e-3); m, s = mean and **population** sd of v per size class (<6, ≥6).

(c) **Reproduced exactly:** (−2.46287, −1.70665) and (1.16383, 0.59916).

(d) **Targets and errors.** No targets are read. It rests on the premise that every dev frame shows the laid
pattern (hyper.py:105, 120-121). No error count enters the estimate. Replacing the 5% test by this gate followed
instrument counts (STATE.md:394-400); that is a choice of structure, not an estimate.

## 8. spacing.ans and spacing.miss  (m, s, m2, s2, w[3])

(a) **Source.**
- chain.py:53 (stage D) calls `hyper.spacing_laws` (hyper.py:130-136), which uses `spacing_rows` (95-118) and
  `_ln2_fit` (87-94).
- Input: the same run as §7 and all **boxes** of the 189 frames with a main group (no layout).

(b) **Estimator.**
- Per box: "answered" = some object with L_sensor ≥ 0 in box ±2 px; ρ = distance (answering object, else best
  object in box, else box centre) to nearest main-group anchor outside the box, / d0; border class = border distance
  / d0 cut at 0.5, 1. EM on ln ρ per status: core (m, s), wide (m2, s2 ≥ s), pooled w; class weight
  (Σ_class t + 2w)/(n_class + 2), t = posterior wide share. In 'miss' s2 = s (floor binds); wide part at ρ ≈ 0.20.

(c) **Reproduced exactly.**
- ans: 0.0075370, 0.0722238, −0.0128270, 0.3327289, w (0.51952, 0.53260, 0.44335); n = 1504.
- miss: −0.1164395, 0.2769197, −1.5989383, 0.2769197, w (0.00114, 0.00049, 0.00708); n = 188.

(d) **Targets and errors.**
- The boxes enter. The status "answered or missed" is the sensors-only operator's per-box hit or miss, so 'miss'
  is a law of this operator's misses (conceded in RESPONSE_3.md:98).
- It is not an error count and nothing is tuned on one. The layout does not enter.

## (e) The layout files

Location: `work/r3/layout/`, containing layouts.pkl (written by repair.py from work/r2/layout/layouts.pkl and
round-2 run objects), layout_tools.py, mines_in_view.py, visibility.py, account.py, README.md and out/.
217 frames, **185 registered** (morning 68/75, noon 70/83, afternoon 47/59); 60 sites (58 'boxed', 2 'probable').

Sites in view per registered frame (population sd, ddof 0; `out/tables/layout_counts.txt`):

| count | mean | sd | min / median / max |
|---|---|---|---|
| kind 'boxed', margin 0 (the lab's 11.54) | **11.535** | **4.648** | 4 / 11 / 21 |
| all kinds (incl. 190, 191), margin 0: the population hyper.site_points uses | 11.962 | 4.935 | |
| kind 'boxed', margin 0.5 AT | 11.005 | 4.939 | |
| sites boxed in that frame | 8.897 | 3.182 | |

By session, kind 'boxed', margin 0: 11.81 / 11.29 / 11.51.

**Definition of "in view"** (layout_tools.py:156-158, 161-178):
- The site's map position projected by the frame's similarity G (project, 122-133) lies in [−0.5 + margin,
  W − 0.5 − margin] × [−0.5 + margin, H − 0.5 − margin], margin 0 by default.
- Only registered frames count. A frame is registered if a RANSAC similarity matches ≥ 4 boxes, beating the second
  best by ≥ 2, or matches 3 when the frame has exactly 3 boxes (work/r2/layout/P1_map_s1_build.py:19, 75).
- So every registered frame has at least 3-4 boxes. The minimum of 4 sites in view is partly this selection.

## (f) The three referee statements

1. **"Tail shapes estimated on the round-2 statistics without the registration step": TRUE.**
   - PARAMS equals the labelled block of tables/tailshape_base.txt, and base is the round-2 statistics with no
     thermal offsets (cache `model` field; STATE.md:282, 285).
   - On fin2 (delivered statistics, with registration) the same script gives Th 1.08 (band 1) and 1.09 (band 3)
     where PARAMS has 1.07 and 1.08 (my run; also tables/tailshape_th_reg.txt). V does not change.
   - Precision: the missing step is the **thermal** registration; the labels do use layout-registered frames.

2. **"c = 3.48 is the fixed point of the round-2 objects; 2.96 on the delivered objects": TRUE.** chain.py:18 runs
   object_level='max'. The ratio on the delivered level-3 objects is 2.9617, and its fixed point is 2.96 (§4c).
   With c = 2.96 the count is 92 / 59 / 142, as RESPONSE_3.md:94 says.

3. **"hyper._moments returns Beta(1+mk, 1+(1−m)k), so the stated mean is a mode": TRUE** (hyper.py:21-22). The
   mode of that Beta is (α−1)/(α+β−2) = m.

   | prior | stated "mean" (mode) | mean | sd |
   |---|---|---|---|
   | Beta(3.896, 1.3011), q_V | 0.906 | 0.750 | 0.174 |
   | Beta(2.7186, 2.3053), q_Th | 0.568 | 0.541 | 0.203 |
   | Beta(3.6241, 1.2105), object q | 0.926 | 0.750 | 0.179 |

   FINAL_REPORT.md:466 and :473 state the modes as means. The Gamma priors for a are true moment fits (mean 0.092,
   0.200, 0.073). But the EM M-step uses them as pseudo-counts c(α−1) and cβ (model.py:324), so the value the
   operator is pulled toward is the mode: 0.081, 0.091 and 0.066.

## Summary table

| constant | PARAMS value | reproduced value | data used | targets used? | status |
|---|---|---|---|---|---|
| tail_shape V | 1.01 1.03 1.04 1.10 | 1.01 1.03 1.04 1.10 (base and fin2) | cache base (round-2 stats), non-mine peaks, 185 registered frames | yes: boxes + layout (labels) | reproduced (on base) |
| tail_shape Th | 1.11 1.07 1.02 1.08 | 1.11 1.07 1.02 1.08 on base; 1.11 1.08 1.02 1.09 on fin2 | cache base, as above | yes: boxes + layout | reproduced on base; differs by 0.01 in 2 bands on the delivered statistics |
| prior_a | (8.1777, 88.9865), (1.8438, 9.2413) | (8.17767, 88.98648), (1.84382, 9.24134) | fin2 evidences at boxes + unboxed sites, 185 frames | yes: boxes + layout | reproduced exactly |
| prior_q | (3.896, 1.3011), (2.7186, 2.3053) | (3.89604, 1.30111), (2.71860, 2.30534) | same | yes: boxes + layout | reproduced exactly (Beta has its mode at the mean) |
| unit_c | 3.48 | 3.48 (round-2 objects); 2.96 on delivered objects | fin2, 217 frames, operator posteriors | indirectly (through priors) | reproduced; fixed point of a non-delivered object level |
| mines | (1.0, 0.0867) | 1/11.535 = 0.08669 | repaired layout, 'boxed' sites in view, 185 frames | yes: layout only | rate reproduced; shape 1 chosen on composite counts |
| obj_prior_a | (10.3199, 140.6603) | (10.31987, 140.66028) | fin2 objects (weak-prior stage-C run) at boxes + sites | yes: boxes + layout | reproduced exactly |
| obj_prior_q | (3.6241, 1.2105) | (3.62408, 1.21053) | same | yes | reproduced exactly (mode at mean) |
| spacing.pattern | m (−2.4629, −1.7067), s (1.1638, 0.5992) | identical | fin2 sensors-only answers, 189 frames with a main group | no | reproduced exactly |
| spacing.ans | 0.0075, 0.0722, −0.0128, 0.3327, w (0.5195, 0.5326, 0.4434) | identical (n = 1504) | boxes of 189 frames + operator answers | yes: boxes | reproduced exactly |
| spacing.miss | −0.1164, 0.2769, −1.5989, 0.2769, w (0.0011, 0.0005, 0.0071) | identical (n = 188) | boxes the sensors missed, 189 frames | yes: boxes (and the operator's misses) | reproduced exactly |

Uncertain or not checked:
- That fin2 equals the delivered candidate tables in all 217 frames: I checked 3; referee E reports 217.
- The deconvolution caveat in §6(b): from reading the code, not measured.
- Whether the lab ever ran tailshape.py on fin2: I found no such table.
