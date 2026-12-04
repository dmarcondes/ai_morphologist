## 8. The errors

Instruments: `work/r2/layout/account.py` (every miss and every answer on no box given the identity of a physical
mine; `work/r2/tables/account_FINALRUN.md`), `work/r2/pipe/site_curves.py`, `offsite_clusters.py`. The final
operator misses 153 boxes and gives 138 answers on no box.

### 8.1 Misses, by physical mine

The 153 missed boxes are views of few objects: **20 physical mines carry 125 of them** and four carry 65. For
each: views found / boxed in three thirds of the box half-size, with the median evidence of the mine (v_V, v_Th)
and, after the semicolon, the median over the same frames of the strongest v_V of an object of the same band that
is no mine (`work/r2/tables/site_curves_FINALRUN.txt`).

| mine | class | missed / boxed | smallest third | middle third | largest third |
|---|---|---|---|---|---|
| morning:10 | AT metal | 27 / 50 | 5–8 px: 6/17, v 5.3, 0.0; 5.6 | 8–11 px: 4/16, v 3.8, 0.9; 5.6 | 11–22 px: 13/17, v 7.1, 3.4; 5.2 |
| noon:15 | AP metal | 15 / 27 | 3–5 px: 4/9, v 5.4, 0.0; 5.5 | 5–6 px: 5/9, v 7.6, 0.0; 4.6 | 6–11 px: 3/9, v 7.6, 0.0; 4.6 |
| noon:1 | AP plastic | 13 / 39 | 2–4 px: 2/12, v 5.2, 0.0; 5.4 | 4–5 px: 11/14, v 14.4, 0.0; 6.2 | 5–9 px: 13/13, v 18.7, 2.5; 5.1 |
| morning:12 | AP plastic | 10 / 15 | 4–6 px: 0/5, v 4.4, 0.0; 5.7 | 6–7 px: 2/4, v 6.9, 0.7; 5.3 | 7–8 px: 3/6, v 6.0, 0.0; 5.2 |
| morning:6 | AT plastic | 7 / 45 | 6–9 px: 10/15, v 1.5, 6.1; 5.9 | 9–12 px: 13/15, v 3.1, 6.6; 5.4 | 12–21 px: 15/15, v 7.0, 7.3; 5.7 |
| morning:18 | AP metal | 5 / 9 | 6–7 px: 0/3, v 7.0, 0.0; 5.6 | 7–10 px: 1/3, v 7.8, 1.8; 6.3 | 10–12 px: 3/3, v 13.2, 4.4; 5.4 |
| noon:2 | AP plastic | 5 / 30 | 2–4 px: 7/10, v 10.3, 0.0; 6.0 | 4–6 px: 8/10 | 6–8 px: 10/10 |

The other thirteen have 2–4 missed views each, all in their smallest third. Four causes, with what the tables
show and what we tried.

**(a) A small mine whose visible evidence is that of the strongest clutter of its band, and no thermal evidence**
(noon:1, noon:2, noon:0, noon:3, afternoon:14, afternoon:20 and most of the thirteen; about 45 misses; and the 11
misses of f0164–f0197, §6.3). Below about 4 px of half-size, v_V is 5–6 nats, the value the strongest of the 800
background candidates of a band is expected to reach (ln 800 = 6.7), and the thermal camera does not resolve the
body. The same mine one third larger has v_V of 14. Neither statistic separates these views from background, and
the spacing law finds them only where larger mines anchor the pattern. This is the size limit of §4.3, now shown
per object. A size law would give such candidates a prior (C6).

**(b) The metal AT mine in the frosty frames** (morning:10: 27 of 50; round 1: 40 of 50). Its visible evidence is
below the strongest clutter at 8–11 px (3.8 against 5.6) and its thermal evidence is weak (0.9): the rim is
crossed by the edge of a shadow in most views (S §2.3: recall 0.20 when crossed, 0.73 when wholly in shadow). The
illumination-edge remedy recovers 9 of its views on the sensors alone (C8), the spacing law 13; together they do
no better than the spacing law (§7).

**(c) The cold metal body at noon** (noon:15: 15 of 27; round 1: 27 of 27). Its visible evidence is *above* the
strongest clutter of its frames (7.6 against 4.6) and its thermal evidence is exactly 0 in every third: our
thermal statistic does not read a cold disc with a halo, as S, P and E said. Twelve views are now found on the
visible evidence and the pattern. The remedy was built three ways (C3); with all three its misses fall from 26 to
16 on the configuration of that turn, at a cost of 5 errors elsewhere, mostly morning AT mines. Cause
established; remedy not good enough.

**(d) A dark plastic body over a cold spot** (morning:12: 10 of 15; morning:18): visible evidence at the level of
the clutter, thermal evidence nil; morning:12 is a rectangle. The outline of C9 did not help; the
illumination-edge remedy recovers 9 of its 12 round-1 misses on the sensors alone.

E's four groups, then and now (missed / boxed): noon AT metal 6/58 → **0/58**; noon AP metal 33/55 → 20/55;
morning AP plastic 15/25 → 11/25; afternoon AP metal 15/46 → 11/46.

**Non-circular bodies and the border.** Recall on boxes touching the border is 0.78 (0.77 in round 1). The six
square or rectangular sites still lose views (15 + 11 + 2 + 12 + 11 + 3 on the configuration of C9). Both were
commitments of C9 and both failed for the same reason: the candidates come from a ring statistic on a reflected
image. The honest status is "cause known, remedy not built": a candidate generator that does not assume a centre
with a complete ring around it.

### 8.2 Answers on a physical mine without a box (62)

By site: morning:16 (AP metal, boxed in 4 of the frames that show it) is answered 16 times; afternoon:16 (boxed in
13) 9 times; morning:18 and morning:21 6 each; morning:5 (an AT plastic mine boxed in 44 frames) 5; thirteen other
sites 1–3 each. Forty of the 62 are on mines boxed in at least five other frames. These are detections of mines
by the model and errors by the count of `PROBLEM.md`. The operator cannot tell which mines the annotators boxed:
the law of boxing does not transfer between sessions (C11), and E's remark stands that an object consistently
left unboxed is, by the task, not sought. This category rose from 22 to 62 with recall, as P predicted.

### 8.3 Answers on no mine (65, and 9 in unregistered frames)

Forty-three have a posterior below 0.73 and four above 0.95. By origin: 34 were admitted by the spacing law (the
sensors alone left them below ½), 17 are made by the visible image with no thermal support, 5 by the thermal image
alone, 5 by both. By place (`work/r2/tables/offsite_FINALRUN.txt`): **19 are six places answered in two to six
frames each**: physical objects that sit about one pattern spacing from a mine and were never boxed (two near
morning:1, answered in 5 and 6 frames and in view in 40; the hole of f0160–f0163; three others). The layout is
built from boxes, so an object never boxed cannot be one of its sites; whether these are mines the annotators
never boxed, markers or holes, we cannot say from the boxes. The other 46 are single answers, among
them the equipment of f0043 (log-odds 11.1) and a warm object off the field in f0197 (4.9). Of the 65, 23 have a
radius of 3 px or less and six lie within one radius of the frame border (the seam of the reflected image).

Unfinished here: (i) the spacing law admits objects at the right distance from the pattern whatever they are; it
has no notion of the pattern's *extent* (several of the 34 lie outside the hull of the anchors); (ii) the border
seam; (iii) an object unlike January clutter gets the highest confidence the operator gives (E).

## 9. What to expect in May

Estimated in each frame, and so expected to carry over: the colour metric; the surprise of an edge; the law of
each list of peaks; the weight of each sensor (a, q), within what the priors allow; the unit of the pattern.
January numbers in the operator: the priors of a and q (they decide frames with few mines), the number of mines
in view, the two spacing laws, the conventions of §5. If May shows another laying pattern the spacing laws are
wrong; the regularity test (cv < 0.5) switches the law off when the answered objects are not regularly spaced, and
the operator is then the sensors-only one (118 / 107 / 101 on dev).

Measured warnings (§6.4): a thermal rendering that is a non-linear function of the present one costs up to
RENDERCOST AT mines; a blur of one pixel or a JPEG of quality 40 costs BLURCOST and JPEGCOST errors; on frames
without mines the operator gives about 0.5 false answers per frame. Not measurable here: taller green grass
changes the texture and may hide rims; the thermal contrast will have another sign pattern, which the two-sided
statistic allows but with the cold-body weakness of §8.1 c.

The posterior is calibrated against physical mines in January (§6.3). If May is annotated like January, about a
quarter of the answers between 0.4 and 0.95 will fall on mines without a box and count as errors. A user who
wants the box count can read a threshold off §6.2 (+0.5 was the dev minimum); that is a January number and we do
not build it in.

## 10. Where each number comes from

| section | script | output |
|---|---|---|
| operator; port check | `operators/final/model.py`, `operator.py`; `work/r2/pipe/check_port.py`, `op_check.py` | — |
| §2 | `work/r2/layout/` (README) | `layouts.pkl`, `work/r2/tables/mines_in_view.txt` |
| §4.5, §4.7, §4.9 | `work/r2/pipe/resample_u.py`, `modes.py`, `cbar.py`, `facts_c1c5.py` | `work/r2/tables/resample_u_o3.txt`, `modes_o3.txt`, `facts_c1c5_c10_P.txt` |
| §5 | `work/r2/pipe/hyper3.py`, `hyper_layout.py` | `work/r2/tables/hyper_c8_A.txt`, `hyper_layout_c10_P.txt` |
| §6.1–6.3 | `work/r2/pipe/final_run.py`, `final_tables.py`, `calib3.py` | `work/r2/tables/final_FINALRUN.txt`, `calib_c10_P.txt` |
| §6.4 | `work/r2/tests/run_tests.py`, `testsets.py`; `work/r2/pipe/composites_split.py` | `work/r2/tables/tests_FINALRUN.md`, `tests_delivered.md` |
| §6.5, §6.6 | `work/r2/pipe/loso.py`, `sens.py` | `work/r2/tables/loso_c10.txt`, `sens_SENSNAME.txt` |
| §7 C1 | `work/r2/pipe/m2.py`, `m3.py`, `run3.py`, `ab.py`, `hyper_bg.py` | `work/r2/runs/c1_*` … `c10_*` (`report.txt`), `weibull_c10.txt` |
| §7 C3, C4 | `work/r2/stats/thermal2.py`, `thermal_ls.py` | `work/r2/tables/thermal2_results.md`, `thermal_ls_results.md`, `th2_render_*.log` |
| §7 C5, C6 | `work/r2/pipe/layout.py`, `eval_layout.py`, `sizelaw*.py` | `work/r2/tables/layout_variants_c10.txt`, `tests_c5.log`, `sizelaw_ml_c7.txt` |
| §7 C7–C10 | `work/r2/stats/visible2.py`, `staged.py`, `outline.py`, `whiten_var.py` | `work/r2/tables/visible2_results.md`, `twophase_c11.txt`, `twophase_forced_c13.txt`, `orders_cov_c12.txt`, `outline_results.md`, `logs_out/fit_wh_*.log` |
| §7 C11, §8 | `work/r2/pipe/visibility_law.py`, `site_curves.py`, `offsite_clusters.py`; `work/r2/layout/account.py`, `hole.py` | `work/r2/tables/visibility_law.txt`, `account_FINALRUN.*`, `site_curves_FINALRUN.txt`, `offsite_FINALRUN.txt` |
| round-1 numbers | `work/scripts/` | `work/tables/`, `reports/variants_tables.md` |

The development pipeline (`work/r2/pipe/m3.py`) and all variant modules load the round-1 statistics from
`operators/round1/` (a frozen copy of the round-1 operator); the final operator is self-contained. Where ideas came
from: zero inflation, the fixed-point analysis, the unit of the fit, the rendering tests and the colour-floor
variant from referee M; the degenerate-input tests, the few-mine composites and the request for hierarchical
priors from referee E; the layouts, the spacing law in its first form, the concentricity statistic, the outline
and the size law from referee P; the two-phase frame, registration before fusion, the cold-body profiles and the
order constraint on q from referee S; the censored tail, the predictive form, the two spacing laws and the
candidate-unit prior are ours; the literature (`work/literature.md`) gave the physics of §2 and the classical
references cited in the text.

## 11. Unfinished work, in order of expected gain

1. **A robust test for two illuminants**, to collect the gain of C8 with C7's weighting (17–27 fewer misses at an
   equal number of answers on no box).
2. **The frame's scale to one radius step.** A size law with the true scale is worth about 20 errors (274 → 251
   with a law estimated on the same frames); with the scale we can estimate, nothing.
3. **A thermal statistic for cold bodies that does not cost the morning** (§8.1 c).
4. **Rendering.** AT misses triple under a rank rendering of the thermal image (§6.4); neither the palette
   position nor level sets removed this at an acceptable dev cost (§7, C3).
5. **Candidates without a full ring**: mines cut by the border and non-circular bodies (§8.1).
6. **The extent of the pattern** and never-boxed objects next to it (§8.3); a model of the thinning of anchors.
   **Objects unlike January clutter** (f0043): nothing in the model lowers their confidence.
7. **The evidence scale beyond 8 nats** is conservative by about a nat (§6.3); a law for compact non-mine objects
   would be the principled repair.
