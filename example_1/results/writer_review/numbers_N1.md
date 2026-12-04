# N1: every number of sections 10_task, 20_model, 30_front, 31_objects traced to a script output

Helper N1. Read only. Nothing was run except two small python files of my own that recompute arithmetic
(`writer_review/rerun/n1/calc1.py`, `calc2.py`, run with `PYTHONDONTWRITEBYTECODE=1 python3 -B -I <file>`). No writer script
was rerun, and no run directory (`runs/*`, `organiser_run/`) was opened. `check_numbers_A.md` and `check_numbers_B.md` were not read.
Paths: tex = `writer/tex/`, outputs = `writer/work/`, code = `writer/operator/`, lab = `lab/reports/`.

Scope of "numeral". Every number in text, tables and captions that states a count, share, statistic, threshold, constant or
computed value has a row. Numerals that only belong to mathematical notation (indices, `>=0`, `1-w`, exponents, `2eps` in a
proof), ordinals ("first", "second sentence") and descriptive words that assert no count ("two views", "one or two visible
calcifications") are listed in the appendix without a verdict. Where a proof or proposition states a specific checkable
value (0.761, 0.8805, [0.785, 1.11], 150 degrees, ...) it has a row.

## A. Rows that are not MATCH

### MISMATCH
| tex:line | phrase | source → value | note |
|---|---|---|---|
| 30_front:24 | "eroded by max(4, 30/2^k) px" | detect.py:154 `erode=max(4, 30//f)` | Code uses integer division: 30, 15, 7, 4 erosion iterations for k=0..3; the text's formula gives 7.5 at k=2. |
| 30_front:169 | "read at the 72 pixels nearest to its sample points" | detect.py:118-119 (`_RING`, `_ANG`, rint) recomputed in calc2.py | 72 = 3 radii × 24 sample points, but only **68 distinct pixels**: 4 sample points fall on the same pixel as another one. |

### NOT FOUND
| tex:line | phrase | where looked / what exists |
|---|---|---|
| 10_task:3 | "about two years earlier" | No script output or code. (Problem card not an allowed source; not checked.) |
| 10_task:3 | "Two radiologists painted ..." | Same. |
| 20_model:29 | "the blur of U leaves a calcification of 0.2 mm less than two thirds of its height" | Not in m_paint_final.txt or in any output (paragraph \src = scripts/m_paint.py). My recomputation (calc2.py), peak of G_1 * object / object height: flat disc, continuous, a=0.07 mm: **0.64**; a=0.0652 mm: **0.69**; pixel-integrated disc at a=0.07: 0.61; sphere profile at a=0.07: 0.44. "Under 2/3" holds for the flat disc at 0.07 mm, not at 0.0652 mm. |
| 20_model:29 | "... and one of 0.14 mm four tenths" | Same. Flat disc a=0.07: **0.39**; a=0.0652: 0.44; pixel-integrated a=0.07: 0.35; sphere a=0.07: 0.25. |

### SCOPE
| tex:line | phrase | source → value | difference of scope |
|---|---|---|---|
| 20_model:11 | "zone d>=6 mm holds between 81 and 94 % of the mask (median 90 %)" | m_field.txt:408,411: median 0.896, range 0.813..0.942 | Values agree. The script's denominator is "the mask area (octave 0, inside the working rectangle)" (m_field.txt:408), not the whole mask; 151 images have mask pixels outside the rectangle (m_field.txt:184). |
| 31_objects:118 | "In (a), ... and 16 an answered one" | fig_front2.txt:64: "strokes with an object S >= ln 7 at <= 6 px: 16 of 34" | The script counts strokes near an object whose own score S >= ln 7 (fig_front2.py:528). "Answered" elsewhere in the report and in m_paint (m_paint.py:8) means mc score >= mc_threshold, which also includes group members promoted by an answered group (31_objects:113). The count by that definition was not printed for this region. |

### ROUNDING
None.

### DERIVED (recomputed by me; all agree with the text unless noted)
| tex:line | phrase | computation |
|---|---|---|
| 20_model:3 | "ten assumptions" | assumption environments in 20_model.tex: A:field, add, noise, grain, tissue, body, object, group, time, views = 10 |
| 20_model:11 | "removed on two or three sides in 151 images" | m_field.txt:15 {1:1, 2:8, 3:143}: 8+143 = 151 |
| 20_model:23 | "sqrt(1.40) ≈ 1.2" | sqrt(1.396) = 1.18 |
| 20_model:23 | "by about 1.4 at octave 1" | sqrt(1.905) = 1.38 (m_noise.txt:66) |
| 20_model:26 | "under about 2.8 mm" | 5 px × 2^3 × 0.07 mm = 2.8 (detect.py:10-11) |
| 20_model:29 | "Of the 654 strokes between 0.3 and 1.5 mm" | m_paint_final.txt:9-12: 192+170+174+118 = 654 |
| 20_model:29 | "152 have an object" | m_paint_final.txt:13-14: 122+30 = 152 |
| 20_model:29 | "148 an answered one" | 118+30 = 148 |
| 20_model:35 | "at most 6e^{-s}" | 2 octaves × 3 lengths = 6 cells, each <= e^{-s} (Prop. cell) |
| 20_model:58 | "at most one tissue body per image on average" | Prop. bodynull at s=0: e^0 = 1 |
| 20_model:58 | "against a bound of 1/7" | e^{-ln 7} = 1/7 |
| 20_model:77 | "three regions remain without three objects (both of w18 and w01 MLO)" | target_geometry.txt t=-3: w01 MLO k=2 (:3), w18 MLO k=2 (:23), w18 CC k=3 but r3 = 8.92 mm > 8 (:22); every other region has k>=3 and r3 <= 5.11 mm → 3 regions, as stated. (Script counts objects in the zone dskin>=6 mm.) |
| 20_model:93 | "fails for about one lesion in five" | 4/19 = 0.21 |
| 30_front:28 | "for white noise it is 0.67 of the standard deviation of G_1*I" | continuous kernels: sqrt((1/4+1/16-2/10)/(1/4)) = 0.671; simulated 2000×2000 white noise with scipy gaussian_filter: 0.670 (MAD-based 0.670) |
| 30_front:42 | "G_2 = G_sqrt3 * G_1" | sqrt(1+3) = 2 |
| 30_front:53 | "(21 pixels)" | detect.disc(5).sum() = 21 |
| 30_front:53 | "thinner than 0.35, 0.7, 1.4 and 2.8 mm at a = 0.07 mm" | 5 × 2^k × 0.07 |
| 30_front:65 | "its rise within 4.5 px" (δ_B) | largest distance between two pixels of disc(5) = sqrt(20) = 4.47 |
| 30_front:65 | "above 2.8 mm" | as 20_model:26 |
| 30_front:91 | "dyn <= dyn' < dyn + h1" | morpho.dynamics works on W' (pixels >= h1); a pass m < h1 is never reached, so dyn' = v = dyn + m < dyn + h1 |
| 30_front:104 | "0 <= T_8 <= T_15 <= T_30 <= W'" | γ_L non-increasing in L (component long at L' is long at L <= L'); holds for T_L before the crossing correction |
| 30_front:124 | "0.56, 1.05 and 2.1 mm at octave 0" | 8, 15, 30 px × 0.07 mm |
| 30_front:140 | "windows of three directions {θ-15°, θ, θ+15°}" | detect.py:120,135: `_SEP < 30` ⇔ separation 0 or 15° |
| 30_front:153 | "at 150° or more", "at 30° or more from both" | 180 - 2·15 = 150; 60 - 2·15 = 30 |
| 30_front:155 | "two directions in one window at most 30° apart; three pairwise 60°; four consecutive" | window spans 30°; follows |
| 30_front:158 | "three or four pixels wide ... read in three directions on each side" | ring offsets off the axis, rint(r·sin θ) for r=4,5,6: 15° → 1,1,2 px; 30° → 2,2,3 px |
| 30_front:158 | "the ring pixel at radius 4 and 15° is one pixel off the axis" | 4·sin 15° = 1.035 → 1 |
| 30_front:158 | "the proof needs 60°" | arm-2 separation in detect.py:134 is 60° |
| 30_front:160 | "a vessel of three pixels or more" | as 30_front:158 |
| 30_front:169 | "cos 22.5° = 0.92" | 0.924 |
| 30_front:169 | "within 8 %" | 1 - 0.924 = 7.6 % |
| 31_objects:18 | "b ln2 <= E M <= b ln(2+1/m); b²/(N+1) <= Var M <= b²(N+1)/(N(N-1))" | sums over j=m+1..2m+1 bounded by integrals: ∫_{m+1}^{2m+2} dx/x = ln 2, ∫_m^{2m+1} = ln(2+1/m), ∫_{m+1}^{2m+2} dx/x² = 1/(2m+2) = 1/(N+1), ∫_m^{2m+1} = (m+1)/(m(2m+1)) = (N+1)/(N(N-1)) |
| 31_objects:20 | "b/(ln2 sqrt N) = 1.44 b/sqrt N" | 1/ln 2 = 1.4427 |
| 31_objects:23 | "the median is the sum of the first m+1 gaps" etc. | as 31_objects:18 |
| 31_objects:28 | "in the cell (0,8) with N = 1000 grains, w = 0.16" | τ=0.020 (particles.py:22): 0.0004/(0.0004+1.44²/1000) = 0.162 |
| 31_objects:31 | "at most e^{-s} ... at most 6e^{-s}" | six cells |
| 31_objects:37 | "slope ... between 0.40 and 0.87 according to the cell" | particles.py:30-40,46, (g[-5]-g[-1])/2: 0.399, 0.699, 0.805, 0.872, 0.681, 0.844 |
| 31_objects:37 | "where an exponential tail has slope 1" | ln Ḡ = -x |
| 31_objects:37 | "by less than one standard error (0.118±0.037 against 0.110)" | 0.118 - 0.110 = 0.008 < 0.037 |
| 31_objects:37 | "With λ between 0.4 and 0.9" | slopes above, 0.399 .. 0.872 |
| 31_objects:37 | "and x* between 8 and 13" | medians of x* (m_cells.txt:15,27,39,51,63,75): 7.94 .. 12.72 (7.94 is 8 only after rounding) |
| 31_objects:37 | "an error of 5 % in b_c moves the score at the threshold by 0.25 to 0.45, depending on the cell" | λ_c · x*_c · ln 1.05 per cell: 0.247, 0.402, 0.448, 0.338, 0.329, 0.400 (with 0.05 instead of ln 1.05: 0.254 .. 0.459) |
| 31_objects:49 | "a ring is about half a pixel thick" | ΔA = P4/2: ΔA/P4 = 0.5 px per pixel side; ΔA/((π/4)P4) = 0.64 px for a round set |
| 31_objects:68 | "[π/4, π/(2√2)] = [0.785, 1.11]" | 0.7854, 1.1107 |
| 31_objects:68 | "(π/4) P4 = ℓ for a circle" | mean of abs(cos)+abs(sin) over a turn = 4/π (numerically 1.27324) |
| 31_objects:71 | "between 1 and √2 ... = 4/π" | same |
| 31_objects:74 | "over-rated by up to 11 % at 45°" | 1.1107 - 1 |
| 31_objects:74 | "under-rated by up to 21 % along the axes" | 1 - 0.7854 = 0.215 |
| 31_objects:79 | "h/(ς sqrt(2π))", "|x| <= ς sqrt(2 ln 2)", "0.761 h" | 2 N(1.17741) - 1 = 0.76097 |
| 31_objects:82 | "N(1.1774) = 0.8805" | scipy: 0.88048 |
| 31_objects:85 | "e = ς sqrt(2π) = 2.51 ς" | 2.5066 |
| 31_objects:94 | "at most one at the threshold 0 and 1/7 at ln 7" | e^0, e^{-ln 7} |
| 31_objects:113 | "6/7 + 1/7 = 1 per image" | arithmetic |
| 31_objects:113 | "one per image is allowed" | same |
| 31_objects:122 | "above the one per image that the model allows" | same |

### MATCH rows that need a word of caution (verdict stays MATCH)
- Bounds that hold only after rounding: 30_front:110 "T×30 <= 1.4" (max of the vessel grains 1.42, fig_front1_notes.md:67);
  31_objects:37 "between 0.91 and 1.09" (lowest 5 % quantile 0.909, m_cells.txt:74); 31_objects:37 "for s between 4 and 7.4"
  (fig_front2.txt:31: 3.95..7.40).
- Printed source value ends in 5 at the next digit, so the direction of rounding cannot be decided from the print:
  20_model:23 "1.91" (1.905); 20_model:44 "0.61" (0.605) and "0.11" (0.105); 30_front:110 "18.3" (18.25) and "7.1" (7.05);
  30_front:160 "33 %" (0.325).
- 31_objects:37 "0.59±0.12 at s = ln 7": fig_front2.txt:25 prints the row at s = 1.95, not ln 7 = 1.946 (bound printed 0.854 there;
  6/7 = 0.857 → 0.86). The mean at ln 7 is also (0.368+0.816)/2 = 0.592 from m_tissue_final.txt:7,9.
- 31_objects:37 "of ten and more beyond ten units": only in fig_front2_notes.md:23 ("rise of the ratio to 10-300 beyond x of about
  8-10"); fig_front2.txt does not print it.
- 31_objects:91 N_Γ and b_Γ statistics: the sentence cites only `body.tail`; the numbers are in m_tissue_final.txt:26-27.
- 30_front:160 "1.05 million ... 56 %, 33 %, 11 %" are in m_cells.txt (cited), "220 / 218 / two" in fig_front1.txt (cited).
- 31_objects:118 "(b) ... one body and two faint objects": fig_front2.txt:75,77 count them in the window (region bbox + 2 mm);
  m_paint_final.txt:53 gives n-3 = 3, n7 = 1 inside the region, and m_errors.txt:110 one body within 2 mm.
- 30_front:9 "outnumber": code declares a row/column dead also when saturated and tissue counts are equal (detect.py:39, `tc > bc` for live).
  The air mode is taken on every 8th pixel (detect.py:34). 30_front:24: classes use every 3rd pixel and drop classes with
  < 200 samples (detect.py:80-81); the erosion falls back to the uneroded mask under 10000 px (detect.py:103).
- 30_front:16 "Orange: d = 2 mm": the line is drawn at 2.0 mm; the band the code cuts at octave 0 is 2.35 / 2.33 mm (fig_front1.txt:9,12).

### Source caveats (which run each number rests on)
- `m_paint.txt` (header: runs/lab) vs `m_paint_final.txt` (header: runs/final, line 1): the two differ only in table (e) (w38 row)
  and in "women without 19: answered 2" vs "3". Every number of my sections taken from m_paint is identical in both; the report
  matches `m_paint_final.txt`.
- `m_tissue.txt` (header: runs=writer/work/runs/lab) vs `m_tissue_final.txt` (header: runs=work/runs/final): identical except the
  header. The report matches both; `_final` is the runs/final one.
- `m_groups.txt` (runs/lab, operator variants/lab) vs `m_groups_final.txt` (runs/final, writer/operator): identical except the header.
- `lab_rule.txt` / `lab_rule_final.txt`: no number of these four sections comes from them.
- `eval_final.txt`, `eval_lab.txt`: no header. eval_final's four counts equal m_errors.txt:7-10 (header runs/final); eval_lab's
  equal FINAL_REPORT.md:329.
- `h_body_loss.md/.txt` (20_model:58): made with the lab's operator copy `writer/work/variants/lab` (h_body_loss.txt:1) and, per the
  script's usage line, `runs/lab` (h_body_loss.py:7). There is no runs/final version. body.py is byte-identical in both operators;
  detect.py and particles.py differ in code text. Only the w35 MLO_prior case was recomputed on the final operator
  (fig_front2.txt:49-50: same G* 4.928, h 12.10, gmin 6.366, S_G -2.941). cmp_final_vs_lab.txt: the final and lab runs differ
  only on w38 CC/MLO recent, none of the five images.
- `m_noise.txt`: its header names no operator; m_noise.py:5 defaults to `writer/work/variants/lab`. It uses no run directory.
- `target_geometry.txt`: no header; script default runs dir `work/runs/final` (target_geometry.py:14).
- m_field, m_time, m_views, fig_front1, fig_front2, m_cells, m_errors: header says runs/final.

## B. Full table by file and line

Verdict column: M = MATCH, MM = MISMATCH, NF = NOT FOUND, SC = SCOPE, R = ROUNDING, D = DERIVED.

### 10_task.tex
| # | tex:line | phrase | source → value | verdict |
|---|---|---|---|---|
| 1 | 10_task:3 | "the four mammograms of one breast" | data_overview.csv: 152 rows, 38 women, 4 images each (CC/MLO × recent/prior) | M |
| 2 | 10_task:3 | "about two years earlier" | none | NF |
| 3 | 10_task:3 | "a 12-bit array" | detect.py:20 comment "full scale 4095" (2^12-1) | M |
| 4 | 10_task:3 | "at least one region ... on one of her two recent images" | evaluate.py:7, :14 (RECENT = CC_recent, MLO_recent) | M |
| 5 | 10_task:3 | "Two radiologists" | none | NF |
| 6 | 10_task:5 | "Four kinds of error" | evaluate.py:1,8; eval_final.txt:16-19 | M |
| 7 | 10_task:5 | "within 2 mm of it" | evaluate.py:5, :35 (dist <= 2.0 mm) | M |
| 8 | 10_task:5 | "by one answer region only" | evaluate.py:6, :35 (`t not in found`) | M |
| 9 | 10_task:7 | "38 women" | eval_final.txt:21 → 38; data_overview.csv | M |
| 10 | 10_task:7 | "(152 images)" | data_overview.csv → 152 rows | M |
| 11 | 10_task:7 | "19 with target regions" | eval_final.csv: 19 with has_suspicious_region; m_cells.txt:2 → 19 | M |
| 12 | 10_task:7 | "(39 regions)" | eval_final.txt:20 → 39; data_overview.csv n_regions sum 39 | M |
| 13 | 10_task:7 | "19 without" | m_groups_final.txt:1 "19 without" | M |
| 14 | 10_task:15 | "(of 19)" | as #11 | M |
| 15 | 10_task:15 | lab's operator: 0 | eval_lab.txt:1 → 0 | M |
| 16 | 10_task:15 | corrected: 0 | eval_final.txt:16 → 0; m_errors.txt:7 | M |
| 17 | 10_task:16 | "(of 19)" | as #13 | M |
| 18 | 10_task:16 | lab's operator: 2 | eval_lab.txt:2 → 2; FINAL_REPORT.md:329 "2 of 19" | M |
| 19 | 10_task:16 | corrected: 3 | eval_final.txt:17 → 3; m_errors.txt:8 | M |
| 20 | 10_task:17 | "(of 39)" | as #12 | M |
| 21 | 10_task:17 | lab's operator: 5 | eval_lab.txt:3 → 5; FINAL_REPORT.md:329 | M |
| 22 | 10_task:17 | corrected: 5 | eval_final.txt:18 → 5; m_errors.txt:9 | M |
| 23 | 10_task:18 | lab's operator: 14 | eval_lab.txt:4 → 14; FINAL_REPORT.md:329 | M |
| 24 | 10_task:18 | corrected: 16 | eval_final.txt:19 → 16; m_errors.txt:10 | M |
| 25 | 10_task:21 | "the 38 training women" | as #9 | M |
| 26 | 10_task:21 | "the two recent images of one woman (w38)" | cmp_final_vs_lab.txt:1-3: 152 compared, 2 differ: w38 CC_recent, MLO_recent | M |
| 27 | 10_task:24 | "on these 38 women" | as #9 | M |

### 20_model.tex
| # | tex:line | phrase | source → value | verdict |
|---|---|---|---|---|
| 28 | 20_model:3 | "ten assumptions" | count of assumption environments = 10 | D |
| 29 | 20_model:3 | "an 8-connected component of the paint" | m_field.txt:339 "strokes = 8-connected components of mc_mask" | M |
| 30 | 20_model:3 | "within 6 px of it" | m_paint_final.txt:2 "at a stroke = within 6 px of its mask" | M |
| 31 | 20_model:5 | "{0,...,4095}" | detect.py:20 (full scale 4095), :105 | M |
| 32 | 20_model:5 | "(0.07 or 0.0652 mm)" | data_overview.csv px: 0.07 (122 images), 0.065238 (30) | M |
| 33 | 20_model:5 | "octave k ∈ {0,1,2,3}" | detect.py:10 N_OCT = 4 | M |
| 34 | 20_model:5 | "averaged over 2×2 blocks k times; its pixel is 2^k a" | detect.py:88-90, :180 | M |
| 35 | 20_model:5 | "U = G_1 * I" | detect.py:100 gaussian_filter(c, 1.0) | M |
| 36 | 20_model:5 | "The 38 women are named w01 to w38" | data_overview.csv | M |
| 37 | 20_model:8 | "g_air < 1000" | detect.py:35 argmax(hist[:1000]) | M |
| 38 | 20_model:8 | "brighter than g_air + 40" | detect.py:36, :53 | M |
| 39 | 20_model:8 | "(at or above 4000)" | detect.py:20 L_SAT = 4000, :55 | M |
| 40 | 20_model:11 | "the 152 training images" | m_field.txt:1 | M |
| 41 | 20_model:11 | "on two or three sides in 151 images" | m_field.txt:15 → 8+143 | D |
| 42 | 20_model:11 | "air value is 0 in most images and 54 at most" | m_field.txt:16 → 0/0.0/54; data_overview air 0 in 150 of 152 | M |
| 43 | 20_model:11 | "None of the 1330 strokes has a pixel outside" | m_field.txt:345 → n = 1330, (i) 0 | M |
| 44 | 20_model:11 | "at least two sides in every image and on all four in 115" | m_field.txt:21 → {2:7, 3:30, 4:115} | M |
| 45 | 20_model:11 | "multiples of 16 px" | detect.py:148; m_field.txt:2 q = 16 | M |
| 46 | 20_model:11 | "up to 15 px ... trimmed at the bottom and at the right" | m_field.txt:179-183 → top/left 0, bottom/right max 15 | M |
| 47 | 20_model:11 | "151 images lose mask pixels" | m_field.txt:184 → 151 | M |
| 48 | 20_model:11 | "The zone d >= 6 mm" | operator.py:37 D_ZONE = 6.0 | M |
| 49 | 20_model:11 | "between 81 and 94 % of the mask (median 90 %)" | m_field.txt:411 → 0.813..0.942, median 0.896 (of the mask inside the working rectangle) | SC |
| 50 | 20_model:11 | "Twelve strokes" | m_field.txt:345 → (v) 12 | M |
| 51 | 20_model:11 | "eight of them among the 812 of 0.3 mm or more" | m_field.txt:346 → n = 812, (v) 8 | M |
| 52 | 20_model:11 | "centre at d < 6 mm or in the trimmed part" | m_field.txt:345 (v), d := 0 outside rect (m_field_notes.md:13) | M |
| 53 | 20_model:11 | "images of w15, w17, w19 and w20" | m_field.txt:350-363 (zone<6 = 1: w15 ×3, w17 ×4, w19 ×2, w20 ×3) | M |
| 54 | 20_model:11 | "Two more ... (w15 CC prior and w19 CC recent)" | m_field.txt:353, :358 (border band, d 28.71 / 20.69) | M |
| 55 | 20_model:11 | "the nearest is at d = 11.0 mm" | m_field.txt:406 → 11.04 | M |
| 56 | 20_model:11 | "Two target regions, both of w17, ... more than a tenth" | m_field.txt:385-386 → 0.105, 0.223; :406 → 2 | M |
| 57 | 20_model:11 | "one (w19 CC) ... 3.0 mm from the border" | m_field.txt:389, :406 → 3.0 | M |
| 58 | 20_model:17 | "a median factor of 3.8" | m_noise.txt:9 → 3.778 (octave 0) | M |
| 59 | 20_model:20 | "H = G_1*I - G_2*I", "G_8*I" | detect.py:100-101 | M |
| 60 | 20_model:23 | "blocks of 5 mm ... 2 mm or more inside" | m_noise.txt:3 | M |
| 61 | 20_model:23 | "95th to the 5th percentile" | m_noise.txt:11-14 (q95/q05) | M |
| 62 | 20_model:23 | "median 2.75 over the 152 images at octave 0" | m_noise.txt:12 → 2.749 | M |
| 63 | 20_model:23 | "3.27 at octave 1" | m_noise.txt:64 → 3.268 | M |
| 64 | 20_model:23 | "After it the medians are 1.40" | m_noise.txt:14 → 1.396 | M |
| 65 | 20_model:23 | "and 1.91" | m_noise.txt:66 → 1.905 | M |
| 66 | 20_model:23 | "lower in every image" | m_noise.txt:16, :68 → 152/152 | M |
| 67 | 20_model:23 | "-0.23 with the level" | m_noise.txt:26 → -0.226 | M |
| 68 | 20_model:23 | "+0.21 with the position from the chest to the nipple" | m_noise.txt:28 → 0.209 | M |
| 69 | 20_model:23 | "-0.17 with the distance to the breast edge" | m_noise.txt:27 → -0.171 | M |
| 70 | 20_model:23 | "Near the edge (2 to 6 mm) ... 0.91" | m_noise.txt:19 → 0.911 | M |
| 71 | 20_model:23 | "against 1.00 beyond 30 mm" | m_noise.txt:22 → 1.002 | M |
| 72 | 20_model:23 | "w31 recent 1.75, w33 prior 1.66, w18 prior 1.65" (MLO) | m_noise.txt:31-33 | M |
| 73 | 20_model:23 | "sqrt(1.40) ≈ 1.2" | sqrt(1.396) = 1.18 | D |
| 74 | 20_model:23 | "by about 1.4 at octave 1" | sqrt(1.905) = 1.38 | D |
| 75 | 20_model:26 | "under about 2.8 mm" | 5·2^3·0.07 | D |
| 76 | 20_model:26 | "at one of the four octaves" | detect.py:10 | M |
| 77 | 20_model:26 | "a disc of 5 px" | detect.py:11 W_SE = 5 | M |
| 78 | 20_model:29 | "above 0.3 mm ... below" | m_paint_final.txt:8-9 class limits | M |
| 79 | 20_model:29 | "Of the 654 strokes between 0.3 and 1.5 mm" | m_paint_final.txt:9-12 → 192+170+174+118 | D |
| 80 | 20_model:29 | "between 81 and 90 % per size class have an object" | m_paint_final.txt:9-12 → 0.81, 0.89, 0.90, 0.90 | M |
| 81 | 20_model:29 | "60 to 75 % have one that the operator answers" | m_paint_final.txt:9-12 → 0.60, 0.62, 0.66, 0.75 | M |
| 82 | 20_model:29 | "Of the 158 strokes of 1.5 mm or more" | m_paint_final.txt:22 → 158 | M |
| 83 | 20_model:29 | "152 have an object" | m_paint_final.txt:13-14 → 122+30 | D |
| 84 | 20_model:29 | "and 148 an answered one" | m_paint_final.txt:13-14 → 118+30 | D |
| 85 | 20_model:29 | "Of the 469 strokes under 0.2 mm" | m_paint_final.txt:7 → 469 | M |
| 86 | 20_model:29 | "45 (10 %) have an object" | m_paint_final.txt:7 → 45 (0.10); 45/469 = 9.6 % | M |
| 87 | 20_model:29 | "32 (7 %) an answered one" | m_paint_final.txt:7 → 32 (0.07); 6.8 % | M |
| 88 | 20_model:29 | "between 0.2 and 0.3 mm the shares are 23 and 12 of 49" | m_paint_final.txt:8 → 49, 23, 12 | M |
| 89 | 20_model:29 | "7 % is a lower bound" | as #87 | M |
| 90 | 20_model:29 | "0.2 mm less than two thirds of its height" | none (my calc: 0.64 flat disc a=0.07; 0.69 at a=0.0652) | NF |
| 91 | 20_model:29 | "0.14 mm four tenths" | none (my calc: 0.39 flat disc a=0.07; 0.44 at a=0.0652) | NF |
| 92 | 20_model:32 | "octaves k ∈ {0,1}" | particles.py:83 | M |
| 93 | 20_model:32 | "lengths L ∈ {8,15,30}" | detect.py:15 | M |
| 94 | 20_model:32 | "T_0 = 4" | particles.py:18 | M |
| 95 | 20_model:35 | "estimated by the lab on the 76 prior images of these 38 women, away from the paint" | particles.py:4, :25, :28-29; FINAL_REPORT.md:176 ("pooled over the 76 priors (grains at least 8 px from paint, not in a body)") | M |
| 96 | 20_model:35 | "at most 6e^{-s}" | six cells | D |
| 97 | 20_model:35 | "at more than 8 px from any paint" | m_tissue_final.txt:1 "away = >8 px from paint" | M |
| 98 | 20_model:35 | "within the bound at s = 0 and at s = ln 7 in all four sets" | m_tissue_final.txt:5,7-10 (all < 6.000 and < 0.857) | M |
| 99 | 20_model:35 | "At s = 4 they are at the bound" | m_tissue_final.txt:7-10 → 0.079, 0.105, 0.158, 0.026 vs 0.110 (one set above) | M |
| 100 | 20_model:41 | "(38 in each set)" | m_tissue_final.txt:7-10 img = 38 | M |
| 101 | 20_model:43 | R0, S>=0: 3.66±0.31 | m_tissue_final.txt:7 → 3.658±0.309 | M |
| 102 | 20_model:43 | R0, S>=ln7: 0.37±0.10 | m_tissue_final.txt:7 → 0.368±0.103 | M |
| 103 | 20_model:43 | R0, S>=4: 0.08±0.04 | m_tissue_final.txt:7 → 0.079±0.044 | M |
| 104 | 20_model:44 | P0, S>=0: 4.26±0.49 | m_tissue_final.txt:8 → 4.263±0.487 | M |
| 105 | 20_model:44 | P0, S>=ln7: 0.61±0.12 | m_tissue_final.txt:8 → 0.605±0.122 | M |
| 106 | 20_model:44 | P0, S>=4: 0.11±0.05 | m_tissue_final.txt:8 → 0.105±0.050 | M |
| 107 | 20_model:45 | RT, S>=0: 4.87±0.53 | m_tissue_final.txt:9 → 4.868±0.530 | M |
| 108 | 20_model:45 | RT, S>=ln7: 0.82±0.21 | m_tissue_final.txt:9 → 0.816±0.210 | M |
| 109 | 20_model:45 | RT, S>=4: 0.16±0.06 | m_tissue_final.txt:9 → 0.158±0.060 | M |
| 110 | 20_model:46 | PT, S>=0: 5.00±0.63 | m_tissue_final.txt:10 → 5.000±0.631 | M |
| 111 | 20_model:46 | PT, S>=ln7: 0.79±0.18 | m_tissue_final.txt:10 → 0.789±0.178 | M |
| 112 | 20_model:46 | PT, S>=4: 0.03±0.03 | m_tissue_final.txt:10 → 0.026±0.026 | M |
| 113 | 20_model:48 | Bound: 6, 0.857, 0.110 | m_tissue_final.txt:5 → 6.000, 0.857, 0.110 (= 6, 6/7, 6e^{-4} = 0.1099) | M |
| 114 | 20_model:51 | "at more than 8 px from the paint" | m_tissue_final.txt:1 | M |
| 115 | 20_model:55 | "above G_0 = 3" | body.py:364 G0 = 3.0 | M |
| 116 | 20_model:58 | "at most one tissue body per image" | Prop. bodynull, e^0 | D |
| 117 | 20_model:58 | "3.2 to 4.7 bodies per image away from the paint" | m_tissue_final.txt:18-21 "all" → 3.526, 3.211, 3.789, 4.737 | M |
| 118 | 20_model:58 | "1.69±0.47 per image" | m_tissue_final.txt:22 → 1.688±0.472 | M |
| 119 | 20_model:58 | "the 16 images of the four women without any paint" | m_tissue_final.txt:3 → 4 women, 16 images | M |
| 120 | 20_model:58 | "with S_Γ >= ln 7 ... 0.69±0.30" | m_tissue_final.txt:22 SG>=ln7 → 0.688±0.299 | M |
| 121 | 20_model:58 | "a bound of 1/7" | e^{-ln 7} | D |
| 122 | 20_model:58 | "Of five large painted calcifications without any object" | h_body_loss.md:1 (lab operator, see caveats) | M |
| 123 | 20_model:58 | "four (2.3 to 3.5 mm²)" | h_body_loss.md:25,40,51,61 → 2.42, 3.54, 2.34, 2.48; :74 "2.3-3.5 mm2" | M |
| 124 | 20_model:58 | "Γ* between 3.7 and 4.9" | h_body_loss.md:28,42,54,63 → 3.70 .. 4.93; :74 | M |
| 125 | 20_model:58 | "thresholds 6.0 to 6.9 of their images" | h_body_loss.md:28,43,55,65 → 6.92, 6.04, 6.25, 6.37 | M |
| 126 | 20_model:58 | "one because its level sets leak" | h_body_loss.md:24,30 (w03 MLO_prior) | M |
| 127 | 20_model:58 | "two because the border is 4.2 and 5.2 px wide" | h_body_loss.md:42 → e = 4.18 (w26), :54 → 5.22 (w35 CC) | M |
| 128 | 20_model:58 | "medians of 3.2 and 2.6 px" | h_body_loss.md:45 → 3.18, :54 → 2.64 | M |
| 129 | 20_model:58 | "one because its height is 12 noise units against a median of 26" | h_body_loss.md:64 → 12.1 vs 26.2 | M |
| 130 | 20_model:63 | "the 16 images of the four women without any paint (w04, w06, w13, w29)" | fig_front2.txt:83-98 | M |
| 131 | 20_model:63 | "27 bodies" | fig_front2.txt:99 → 27 | M |
| 132 | 20_model:63 | "Tiles of 3 mm" | fig_front2_notes.md:49 | M |
| 133 | 20_model:63 | "Eighteen of the 27 are in w06" | fig_front2.txt:139 → 4+5+3+6 = 18; notes:48 | M |
| 134 | 20_model:63 | "15 have S >= ln 7" | fig_front2.txt:140 → 15 | M |
| 135 | 20_model:71 | "Of the 158 strokes of 1.5 mm or more" | m_paint_final.txt:22 → 158 | M |
| 136 | 20_model:71 | "25 carry two or more answered calcifications" | m_paint_final.txt:22 → >=2: 25 | M |
| 137 | 20_model:71 | "inside target regions they are 15 of 22" | m_paint_final.txt:19 → N 22, >=2 15 | M |
| 138 | 20_model:71 | "(Figure wasthere, third row)" | fig_back1_notes.md:54, :76 (f_wasthere has 3 rows; row 3 = w38) | M |
| 139 | 20_model:74 | "at least three calcifications" | groups.py:17 KMIN = 3 | M |
| 140 | 20_model:74 | "radius between 1 and 8 mm" | groups.py:14 RADII 1.0 .. 8.0 | M |
| 141 | 20_model:74 | "at 6 mm or more from the breast edge" | operator.py:37 | M |
| 142 | 20_model:74 | "within 20 mm of the place" | groups.py:15 RLOC = 20.0 | M |
| 143 | 20_model:77 | "All 39 target regions hold a stroke of 0.3 mm or more" | m_paint_final.txt:80 → ns3>=1 39 | M |
| 144 | 20_model:77 | "38 hold an object with S >= ln 7" | m_paint_final.txt:80 → n7>=1 38 | M |
| 145 | 20_model:77 | "In 35 there are three objects with S >= -3 ... radius 8 mm" | m_paint_final.txt:80 → disc 35; def :37-38 | M |
| 146 | 20_model:77 | "in four there are not (both regions of w18, w01 MLO, w03 MLO)" | m_paint_final.txt:41,45,60,61 → disc n | M |
| 147 | 20_model:77 | "within 2 mm ... three regions remain without three objects (both of w18 and w01 MLO)" | target_geometry.txt:3,22,23 | D |
| 148 | 20_model:77 | "Only 24 hold three objects with S >= ln 7" | m_paint_final.txt:80 → n7>=3 24 | M |
| 149 | 20_model:79 | "On the 76 prior images" | m_groups_final.txt:16 | M |
| 150 | 20_model:79 | "S >= -3 at more than 1 mm from the paint (89 per image)" | m_groups_final.txt:16, :19 → 89.0/image | M |
| 151 | 20_model:79 | "3.4±0.3 under 1 mm" | m_groups_final.txt:20 → 3.43 (0.29) | M |
| 152 | 20_model:79 | "2.8 between 1 and 2 mm" | m_groups_final.txt:20 → 2.80 | M |
| 153 | 20_model:79 | "2.1 between 2 and 4 mm" | m_groups_final.txt:20 → 2.06 | M |
| 154 | 20_model:79 | "1.7 between 4 and 8 mm" | m_groups_final.txt:20 → 1.71 | M |
| 155 | 20_model:79 | "2.4, 2.0, 1.4 and 1.2 against the local law" | m_groups_final.txt:21 → 2.40, 1.96, 1.44, 1.19 | M |
| 156 | 20_model:79 | "At S >= 0 ... (24±9 and 10±5)" | m_groups_final.txt:23 → 24.14 (9.10); :24 → 10.35 (4.97) | M |
| 157 | 20_model:79 | "0.011 groups per image pass where the bound is 1" | m_groups_final.txt:33 → 0.011±0.005 (NFA<1); :34 bound | M |
| 158 | 20_model:79 | "at NFA < 1 and NFA <= 1/4" | m_groups_final.txt:31-34 thresholds | M |
| 159 | 20_model:82 | "within 2 mm" | temporal.py:141 RES = 2.0 | M |
| 160 | 20_model:82 | "a rotation of at most 20°" | temporal.py:143 A_MAX = 20 | M |
| 161 | 20_model:82 | "a shift of at most 15 mm on each axis" | temporal.py:142 T_MAX = 15.0 (per coordinate) | M |
| 162 | 20_model:85 | "34 of the 76 pairs ... group rule" | m_time.txt:84 → 34/76 (EPS_GROUP = 1.0, :2) | M |
| 163 | 20_model:85 | "11 at the level the new-body rule uses" | m_time.txt:86 → NFA<=0.01: 11/76 (EPS_NEW = 0.01) | M |
| 164 | 20_model:85 | "for 42 pairs no displacement is established" | m_time.txt:88 → 42 | M |
| 165 | 20_model:85 | "over all 76 pairs, median 0.84 mm" | m_time.txt:97 → 0.837 | M |
| 166 | 20_model:85 | "95th percentile 1.87 mm" | m_time.txt:97 → 1.872 | M |
| 167 | 20_model:85 | "59 % under 1 mm" | m_time.txt:97 → share<=1mm 0.594 | M |
| 168 | 20_model:85 | "cut at 2 mm by construction" | temporal.py:141; m_time.txt:97 max 1.996 | M |
| 169 | 20_model:87 | "in two of the 39 target regions ... (w09 CC and w08 CC)" | m_errors.txt:252-254 | M |
| 170 | 20_model:90 | "differ by less than 20 mm" | views.py:15 TOL_V = 20.0 | M |
| 171 | 20_model:93 | "Of the 19 pairs of target regions seen in both views" | m_views.txt:25 → 19 pairs | M |
| 172 | 20_model:93 | "15 have nipple distances within 20 mm" | m_views.txt:25 → 15/19 | M |
| 173 | 20_model:93 | "median 5.4 mm" | m_views.txt:25 → 5.41 | M |
| 174 | 20_model:93 | "w03 (49.7), w19 (37.9), w15 (23.0), w07 (21.1)" | m_views.txt:8, :17, :14, :9 | M |
| 175 | 20_model:93 | "the four outside" | m_views.txt:25 → 19-15 = 4 | M |
| 176 | 20_model:93 | "a prominence of 1.1 mm" | m_views.txt:26, :28 → 1.12 | M |
| 177 | 20_model:93 | "about one lesion in five" | 4/19 = 0.21 | D |

### 30_front.tex
| # | tex:line | phrase | source → value | verdict |
|---|---|---|---|---|
| 178 | 30_front:9 | "the mode of the grey levels below 1000" | detect.py:34-35 (on a[::8, ::8]) | M |
| 179 | 30_front:9 | "g_air + 40 < I < 4090" | detect.py:35-36 | M |
| 180 | 30_front:9 | "fewer than 0.5 % of its pixels" | detect.py:39 → 0.005 | M |
| 181 | 30_front:9 | "pixels at 4090 or above outnumber them" | detect.py:35-36, :39 (dead also on equality) | M |
| 182 | 30_front:9 | "largest 4-connected component, at half resolution" | detect.py:64 ndi.label (default 4-conn) on m[::2, ::2] | M |
| 183 | 30_front:9 | "the 5×5 mean of I exceeds g_air + 40" | detect.py:53 | M |
| 184 | 30_front:9 | "pixels at 4000 or above ... at least 5 mm long" | detect.py:20-21, :55-62 | M |
| 185 | 30_front:9 | "holes under 1 mm² filled" | detect.py:22, :69 | M |
| 186 | 30_front:11 | "multiples of 16 px" | detect.py:148-149 | M |
| 187 | 30_front:11 | "up to 15 rows or columns" | detect.py:115; m_field.txt:178, :183 → max 15 | M |
| 188 | 30_front:16 | "(a) w25 CC recent (pixel 0.07 mm)" | fig_front1.txt:7; data_overview.csv:98 | M |
| 189 | 30_front:16 | "(b) w11 MLO recent (0.0652 mm)" | fig_front1.txt:10 → 0.065238; data_overview.csv:43 | M |
| 190 | 30_front:16 | "shown as 4×4 block means" | fig_front1_notes.md:18 | M |
| 191 | 30_front:16 | "Orange: d = 2 mm" | fig_front1.txt:9 "line drawn at 2.0 mm" | M |
| 192 | 30_front:16 | "Magenta dashed: d = 6 mm" | fig_front1.txt:9 D_ZONE = 6 | M |
| 193 | 30_front:24 | "U = G_1*I, Ū = G_8*I, H = G_1*I - G_2*I" | detect.py:100-101 | M |
| 194 | 30_front:24 | "eroded by max(4, 30/2^k) px" | detect.py:154 → max(4, 30//f): 30, 15, 7, 4 | MM |
| 195 | 30_front:24 | "cut into 24 classes of equal count" | detect.py:74 nb = 24, :77 | M |
| 196 | 30_front:24 | "1.4826 times the median absolute deviation" | detect.py:82 | M |
| 197 | 30_front:24 | "never under 10^{-3}" | detect.py:85 | M |
| 198 | 30_front:26 | "Φ(g) = Σ_{g'=0}^{g-1} 1/σ(g')" | detect.py:105-106 | M |
| 199 | 30_front:28 | "0.67 of the standard deviation of G_1*I" | 0.671 (continuous), 0.670 (simulated) | D |
| 200 | 30_front:42 | "G_2 = G_sqrt3 * G_1" | sqrt(1+3) = 2 | D |
| 201 | 30_front:42 | "median 1.014 over the 152 images at octave 0" | m_noise.txt:7 → 1.014 | M |
| 202 | 30_front:42 | "(5th to 95th percentile 1.006 to 1.032)" | m_noise.txt:7 → 1.006, 1.032 | M |
| 203 | 30_front:42 | "1.031 at octave 1 (1.017 to 1.061)" | m_noise.txt:59 → 1.031; 1.017, 1.061 | M |
| 204 | 30_front:47 | "σ(g) at octave 0 for six images" | fig_front1.txt:14-19 | M |
| 205 | 30_front:47 | "varies by a factor of 2.9 to 8.9" | fig_front1.txt:14-19 → 3.18, 3.25, 8.87, 4.74, 2.89, 3.45 | M |
| 206 | 30_front:47 | "a patch of 20 mm of w25 CC recent" | fig_front1.txt:20 | M |
| 207 | 30_front:47 | "(factor 3.1)" | fig_front1.txt:20 → 3.07 | M |
| 208 | 30_front:47 | "four robust standard deviations about its median" | fig_front1.txt:21-22 | M |
| 209 | 30_front:47 | "blocks of 5 mm" | fig_front1.txt:23 | M |
| 210 | 30_front:47 | "from 0.5 to 2" | fig_front1.txt:23 | M |
| 211 | 30_front:47 | "within 2 mm of the breast edge are grey" | fig_front1.txt:23 | M |
| 212 | 30_front:47 | "falls from 2.45 to 1.33" | fig_front1.txt:24 → H 2.45, H_J 1.33 | M |
| 213 | 30_front:53 | "W_SE = 5 px" | detect.py:11 | M |
| 214 | 30_front:53 | "(21 pixels)" | disc(5).sum() = 21 | D |
| 215 | 30_front:53 | "used at the four octaves" | detect.py:10, :152-155 | M |
| 216 | 30_front:53 | "0.35, 0.7, 1.4 and 2.8 mm at a = 0.07 mm" | 5·2^k·0.07 | D |
| 217 | 30_front:65 | "its rise within 4.5 px" | δ_B(disc 5) = 4.47 | D |
| 218 | 30_front:65 | "above 2.8 mm" | 5·8·0.07 | D |
| 219 | 30_front:67 | "where d < 2 mm + 5 px" | detect.py:14, :161 | M |
| 220 | 30_front:67 | "within 5 px of the border of the working rectangle" | detect.py:164 | M |
| 221 | 30_front:67 | "the value 10^4" | detect.py:23, :166 BIG = 1e4 | M |
| 222 | 30_front:67 | "The 2 mm are a judgement" | detect.py:14 MARGIN_MM = 2.0 | M |
| 223 | 30_front:73 | "the floor h_1 = 1.5" | detect.py:12 | M |
| 224 | 30_front:73 | "dyn >= h_0 = 2.5" | detect.py:13 | M |
| 225 | 30_front:73 | "m(p) = 0 when there is none" | morpho.py:132 (last survivor: dyn = peak value) | M |
| 226 | 30_front:78 | "window of 12 mm" | fig_front1.txt:26 | M |
| 227 | 30_front:78 | "octave 0 ... octave 1; scale of 0 to 10" | fig_front1.txt:28 | M |
| 228 | 30_front:78 | "octave 0 cyan, 1 yellow, 2 green, 3 magenta" | fig_front1_notes.md:14 | M |
| 229 | 30_front:78 | "thick circles have W >= 4" | fig_front1.txt:28 TB = 4.0; notes:15 | M |
| 230 | 30_front:78 | "193 grains of octave 0" | fig_front1.txt:29 → 193 | M |
| 231 | 30_front:78 | "72 have W >= 4" | fig_front1.txt:29 → 72 | M |
| 232 | 30_front:78 | "30 are at the paint" | fig_front1.txt:29 → 30 | M |
| 233 | 30_front:91 | "dyn <= dyn' < dyn + h_1" | morpho.dynamics on W' | D |
| 234 | 30_front:97 | "L ∈ {8, 15, 30} px" | detect.py:15 | M |
| 235 | 30_front:99 | "t >= h_1 ... (0 if there is no such t)" | morpho.py diam_open (only pixels >= h1; out initialised 0) | M |
| 236 | 30_front:101 | "0°, 90° (plus one) and ±45° (times 0.7071, plus one)" | morpho.py:21-24 | M |
| 237 | 30_front:104 | "0 <= T_8 <= T_15 <= T_30 <= W'" | monotone in L | D |
| 238 | 30_front:110 | "window of 12 mm" | fig_front1.txt:34 | M |
| 239 | 30_front:110 | "L = 8, 15 and 30 px, scale of 0 to 10" | fig_front1.txt:35 | M |
| 240 | 30_front:110 | "grains of octaves 0 and 1" | fig_front1.txt:37-58 | M |
| 241 | 30_front:110 | "grains with W >= 6 that are not objects" | fig_front1.txt:36 → W >= 6.0 | M |
| 242 | 30_front:110 | "W from 6.8 to 11.2" | fig_front1_notes.md:67 "(W 6.8-11.2)"; fig_front1.txt:42-50 | M |
| 243 | 30_front:110 | "T×30 <= 1.4" | fig_front1_notes.md:67 → 0.00, 0.00, 0.16, 0.00, 0.00, 1.42, 0.80 | M |
| 244 | 30_front:110 | "Three painted calcifications keep their whole height (13.6 to 18.3)" | fig_front1.txt:37-39 → 18.25, 15.60, 13.55 (T30 = W) | M |
| 245 | 30_front:110 | "a fourth ... keeps 7.1 of 11.4" | fig_front1.txt:41 → T30 7.05, W 11.43 | M |
| 246 | 30_front:124 | "(0.56, 1.05 and 2.1 mm at octave 0)" | 8,15,30 × 0.07 | D |
| 247 | 30_front:135 | "For each grain with W >= 4" | detect.py:16, :171, :174 | M |
| 248 | 30_front:135 | "radius 4, 5 and 6 px" | detect.py:118 _RING | M |
| 249 | 30_front:135 | "in 24 directions" | detect.py:118 (0..345 step 15) | M |
| 250 | 30_front:135 | "largest of the three readings ... capped at W(p)" | detect.py:130-133 | M |
| 251 | 30_front:135 | "at 60° or more from arm 1" | detect.py:134 | M |
| 252 | 30_front:135 | "at 30° or more from both" | detect.py:135 | M |
| 253 | 30_front:140 | "two windows of three directions {θ-15°, θ, θ+15°}" | detect.py:120, :135 | D |
| 254 | 30_front:144 | hypotheses "60° or more", "radius 4 px", "within 15°" | detect.py:134, :118 (smallest radius 4, step 15°) | M |
| 255 | 30_front:153 | "at 150° or more", "30° or more from both" | 180-2·15; 60-2·15 | D |
| 256 | 30_front:155 | "at most 30° apart", "pairwise 60°", "four consecutive" | window of 3 directions spans 30° | D |
| 257 | 30_front:158 | "three or four pixels wide ... three directions on each side" | ring offsets 1,1,2 px at 15°; 2,2,3 px at 30° | D |
| 258 | 30_front:158 | "the ring pixel at radius 4 and 15° is one pixel off the axis" | 4·sin15° = 1.035 → 1 | D |
| 259 | 30_front:158 | "The lab's report states the case (i) alone, with crossing angles from 30°" | FINAL_REPORT.md:158, :160 ("for a crossing angle >= 30° l3 = b"), :162 | M |
| 260 | 30_front:158 | "the proof needs 60°" | detect.py:134 | D |
| 261 | 30_front:160 | "Over the 1.05 million grains with W >= 4 of octaves 0 and 1" | m_cells.txt:106 → total 1047805 | M |
| 262 | 30_front:160 | "ℓ3 > 0 for 56 % at L = 8" | m_cells.txt:107 → pooled 0.557 | M |
| 263 | 30_front:160 | "33 % at L = 15" | m_cells.txt:109 → 0.325 | M |
| 264 | 30_front:160 | "11 % at L = 30" | m_cells.txt:111 → 0.113 | M |
| 265 | 30_front:160 | "of the 220 grains of octave 0 that lose 3 units or more" | fig_front1.txt:75 → 220 | M |
| 266 | 30_front:160 | "218 have ℓ3 at 30° to 45° from one of the two arms" | fig_front1.txt:75 → 218 | M |
| 267 | 30_front:160 | "two have a third arm at 60° or more" | fig_front1.txt:75 → 2 | M |
| 268 | 30_front:160 | "within 6 px of it" | detect.py:118 (largest ring radius 6) | M |
| 269 | 30_front:160 | "a vessel of three pixels or more" | as #257 | D |
| 270 | 30_front:165 | "grain of octave 0 with W = 8.1, not at the paint" | fig_front1.txt:85 → W 8.10, on paint False | M |
| 271 | 30_front:165 | "window of 5 mm" | fig_front1.txt:85 | M |
| 272 | 30_front:165 | "scale of 0 to 10" | fig_front1.txt:90 | M |
| 273 | 30_front:165 | "window of 2 mm" | fig_front1.txt:90 | M |
| 274 | 30_front:165 | "radii 4, 5 and 6 px in 24 directions" | fig_front1.txt:90 | M |
| 275 | 30_front:165 | "ℓ3 = 3.9 at L = 8 and 15" | fig_front1.txt:87-88 → 3.92, 3.92 | M |
| 276 | 30_front:165 | "3.4 at L = 30" | fig_front1.txt:89 → 3.40 | M |
| 277 | 30_front:165 | "from 3.2, 3.7 and 4.7" | fig_front1.txt:87-89 → 3.16, 3.67, 4.70 | M |
| 278 | 30_front:165 | "to 0, 0 and 1.3" | fig_front1.txt:87-89 → 0.00, 0.00, 1.29 | M |
| 279 | 30_front:169 | "cos 22.5° = 0.92" | 0.924 | D |
| 280 | 30_front:169 | "within 8 %" | 7.6 % | D |
| 281 | 30_front:169 | "the 72 pixels nearest to its sample points" | 72 sample points, 68 distinct pixels (calc2.py) | MM |

### 31_objects.tex
| # | tex:line | phrase | source → value | verdict |
|---|---|---|---|---|
| 282 | 31_objects:5 | "k ∈ {0, 1}" | particles.py:83 | M |
| 283 | 31_objects:5 | "T_0 = 4" | particles.py:18 | M |
| 284 | 31_objects:5 | "divided by ln 2 (not under 0.25)" | particles.py:57 | M |
| 285 | 31_objects:7 | "1.44²/N_c" | particles.py:56 | M |
| 286 | 31_objects:13 | "Grains of the octaves 2 and 3 get no score" | particles.py:83 | M |
| 287 | 31_objects:13 | "(step 0.5, ... slope of its last two units)" | particles.py:28, :46 | M |
| 288 | 31_objects:13 | "the lab's estimates on the 76 prior images" | particles.py:25, :28-29; FINAL_REPORT.md:168, :176, :295 | M |
| 289 | 31_objects:18 | bounds on E M and Var M | integrals | D |
| 290 | 31_objects:20 | "1.44 b/sqrt N" | 1/ln2 = 1.4427 | D |
| 291 | 31_objects:23 | proof constants (m+1 gaps, ln 2, ln(2+1/m), 1/(N+1), (N+1)/(N(N-1))) | integrals | D |
| 292 | 31_objects:26 | "close to the exponential only up to about five units" | particles.py:5 comment ("refuted by them beyond about 5 units") | M |
| 293 | 31_objects:28 | "The lab's values τ_c between 0.02 and 0.07" | particles.py:22-23 → 0.020, 0.030, 0.050, 0.071, 0.044, 0.062; FINAL_REPORT.md:295 "0.02–0.07" | M |
| 294 | 31_objects:28 | "cell (0,8) with N = 1000 grains, w = 0.16" | 0.162 | D |
| 295 | 31_objects:31 | "at most e^{-s} ... at most 6e^{-s}" | six cells | D |
| 296 | 31_objects:34 | "one of the three cells of its octave, and there are six cells" | detect.py:15; particles.py:62-68, :83 | M |
| 297 | 31_objects:37 | "Over the 152 images" | m_cells.txt:2 | M |
| 298 | 31_objects:37 | "median between 0.99 and 1.00 in the six cells" | m_cells.txt:14,26,38,50,62,74 → 1.000, 0.997, 0.999, 0.994, 0.998, 0.999 | M |
| 299 | 31_objects:37 | "between 0.91 and 1.09 in 90 % of the images of every cell" | same lines, 5 % / 95 %: envelope 0.909 .. 1.085 | M |
| 300 | 31_objects:37 | "x* = 12.7, 11.8, 11.4 ... in octave 0" | m_cells.txt:15, :27, :39 → 12.724, 11.779, 11.415 | M |
| 301 | 31_objects:37 | "and 7.9, 9.9, 9.7 in octave 1" | m_cells.txt:51, :63, :75 → 7.939, 9.902, 9.715 | M |
| 302 | 31_objects:37 | "contrasts of 10.6, 11.5, 12.5" | m_cells.txt:16, :28, :40 → 10.596, 11.519, 12.517 | M |
| 303 | 31_objects:37 | "and 9.0, 12.1, 14.2 noise units" | m_cells.txt:52, :64, :76 → 8.973, 12.087, 14.232 | M |
| 304 | 31_objects:37 | "x_m = 11, 11, 10.5 and 7, 9, 8.5" | m_cells.txt:9,21,33,45,57,69; particles.py:30-40 (23, 23, 22, 15, 19, 18 entries × 0.5) | M |
| 305 | 31_objects:37 | "beyond the table in 134 to 150 of the 152 images" | m_cells.txt:16,28,40,52,64,76 → 141, 134, 142, 143, 139, 150 | M |
| 306 | 31_objects:37 | "all 127 fine objects answered with S >= ln 7" | m_cells.txt:81 → 127, 127 (100 %) | M |
| 307 | 31_objects:37 | "slope ... between 0.40 and 0.87" | 0.399 .. 0.872 | D |
| 308 | 31_objects:37 | "an exponential tail has slope 1" | ln Ḡ = -x | D |
| 309 | 31_objects:37 | "On the 76 prior images ... within 3 % ... at 1/7, 1/50, 1/400 in all six cells" | fig_front2.txt:9,11,13,15,17,19 → nb ratios 0.97 .. 1.03 | M |
| 310 | 31_objects:37 | "a factor of 1.2 to 2.4 at the level 1/400" | fig_front2.txt:8,10,12,14,16,18 → 1.53, 1.23, 1.23, 2.41, 1.48, 1.39 | M |
| 311 | 31_objects:37 | "of ten and more beyond ten units" | fig_front2_notes.md:23 only | M |
| 312 | 31_objects:37 | "On the 76 recent images" | fig_front2.txt:20 | M |
| 313 | 31_objects:37 | "4.26±0.31 per image at s = 0 against the bound 6" | fig_front2.txt:23 → 4.263±0.313, 6.000 | M |
| 314 | 31_objects:37 | "0.59±0.12 at s = ln 7 against 0.86" | fig_front2.txt:25 (s = 1.95) → 0.592±0.119; 6/7 = 0.857 | M |
| 315 | 31_objects:37 | "For s between 4 and 7.4 they exceed the bound" | fig_front2.txt:31 → 3.95 .. 7.40 | M |
| 316 | 31_objects:37 | "(0.118±0.037 against 0.110 at s = 4)" | fig_front2.txt:27 | M |
| 317 | 31_objects:37 | "by less than one standard error" | 0.008 < 0.037 | D |
| 318 | 31_objects:37 | "With λ between 0.4 and 0.9" | 0.399 .. 0.872 | D |
| 319 | 31_objects:37 | "and x* between 8 and 13" | 7.94 .. 12.72 | D |
| 320 | 31_objects:37 | "an error of 5 % in b_c moves the score ... by 0.25 to 0.45" | 0.247 .. 0.448 | D |
| 321 | 31_objects:42 | "the 76 prior images, more than 6 px from the paint" | fig_front2.txt:4 | M |
| 322 | 31_objects:42 | "L = 8 blue, 15 orange, 30 green" | fig_front2_notes.md:11 | M |
| 323 | 31_objects:42 | "levels 1/7, 1/50 and 1/400" | fig_front2.txt:6 | M |
| 324 | 31_objects:42 | "on the 76 recent images ... against the bound 6e^{-s}" | fig_front2.txt:20-30 | M |
| 325 | 31_objects:49 | "within 2^k px of a grain of octave k with W >= 4" | body.py:352-362 (f = 2^k); detect.py:184, :186 | M |
| 326 | 31_objects:49 | "until the area reaches 1.5 A_max" | body.py:417 | M |
| 327 | 31_objects:49 | "A_max = π(2.5 mm)²" | detect.py:21, :187 → int(π(5.0/2/px)²) | M |
| 328 | 31_objects:49 | "A_0 = 1, A_{j+1} = A_j + max(2, P_4/2)" | body.py:73, :76 (P4//2) | M |
| 329 | 31_objects:49 | "about half a pixel thick" | 0.5 .. 0.64 px | D |
| 330 | 31_objects:51 | "(π/4) · ½ (P_{4,j} + P_{4,j+1})" | body.py:18, :78 | M |
| 331 | 31_objects:68 | "[π/4, π/(2√2)] = [0.785, 1.11]" | 0.7854, 1.1107 | D |
| 332 | 31_objects:68 | "(π/4) P_4 = ℓ for a circle" | mean 4/π | D |
| 333 | 31_objects:71 | "between 1 and √2 ... 4/π" | same | D |
| 334 | 31_objects:74 | "over-rated by up to 11 % at 45°" | 11.07 % | D |
| 335 | 31_objects:74 | "under-rated by up to 21 % along the axes" | 21.5 % | D |
| 336 | 31_objects:76 | "Γ_j >= Γ*/2" | body.py:94-96 | M |
| 337 | 31_objects:76 | "divided by 0.761" | body.py:97 | M |
| 338 | 31_objects:79 | "h/(ς√(2π))", "ς√(2 ln 2)", "0.761 h" | 0.76097 | D |
| 339 | 31_objects:82 | "N(1.1774) = 0.8805" | 0.88048 | D |
| 340 | 31_objects:85 | "e = ς√(2π) = 2.51 ς" | 2.5066 | D |
| 341 | 31_objects:87 | "Γ* >= G_0 = 3" | body.py:364 | M |
| 342 | 31_objects:87 | "divided by ln 2 (not under 0.25; 0.5 if N_Γ < 30)" | body.py:374-375 | M |
| 343 | 31_objects:91 | "a chain can become a body when S_Γ >= 0" | body.py:420-421 (gmin = G0 + b ln N) | M |
| 344 | 31_objects:91 | "Over the 152 images N_Γ has median 780 (208 to 2025)" | m_tissue_final.txt:26 → 780; 208, 2025 | M |
| 345 | 31_objects:91 | "b_Γ median 0.49 (0.38 to 0.70)" | m_tissue_final.txt:27 → 0.489; 0.381, 0.700 | M |
| 346 | 31_objects:94 | "at most one at the threshold 0 and 1/7 at ln 7" | e^0, e^{-ln7} | D |
| 347 | 31_objects:100 | "S_Γ >= 0" (seed order, extent) | body.py:421 | M |
| 348 | 31_objects:100 | "above half the height of the lower of the two" | body.py:335, :337 | M |
| 349 | 31_objects:105 | "a painted calcification of 0.87 mm" | fig_front2.txt:44 → 0.87 mm | M |
| 350 | 31_objects:105 | "a painted calcification of 2.5 mm²" | fig_front2.txt:49 → 2.479 mm2 | M |
| 351 | 31_objects:105 | "window of 4 mm" | fig_front2_notes.md:30; fig_front2.txt:51-52 | M |
| 352 | 31_objects:105 | "Γ* = 11.1 against 5.7" | fig_front2.txt:45-46 → 11.086, 5.739 | M |
| 353 | 31_objects:105 | "h = 35" | fig_front2.txt:45 → 35.20 | M |
| 354 | 31_objects:105 | "S_Γ = 12.2" | fig_front2.txt:45 → 12.216 | M |
| 355 | 31_objects:105 | "body of 0.35 mm²" | fig_front2.txt:45 → 0.353 | M |
| 356 | 31_objects:105 | "extent of 0.66 mm²" | fig_front2.txt:45 → 0.662 | M |
| 357 | 31_objects:105 | "Γ* = 4.9 against 6.4" | fig_front2.txt:50 → 4.928, 6.366 | M |
| 358 | 31_objects:105 | "h = 12" | fig_front2.txt:50 → 12.10 | M |
| 359 | 31_objects:105 | "S_Γ = -2.9" | fig_front2.txt:50 → -2.941 | M |
| 360 | 31_objects:105 | "holds 82 % of the stroke" | fig_front2.txt:50 → 0.82 | M |
| 361 | 31_objects:111 | "holds at least one grain with W >= 4" | particles.py:84, :87 | M |
| 362 | 31_objects:111 | "grains of octaves 0 and 1" | particles.py:83 | M |
| 363 | 31_objects:111 | "with S >= -4" | particles.py:19, :95 | M |
| 364 | 31_objects:111 | "a dynamics of at least half its height W" | particles.py:95 | M |
| 365 | 31_objects:111 | "one per seed" | particles.py:98-101 | M |
| 366 | 31_objects:113 | "Seven families of tests ...: six cells and the sharpness" | operator.py:29 N_CELLS = 7; particles.py:11-12 | M |
| 367 | 31_objects:113 | "when S >= ln 7" | operator.py:30 | M |
| 368 | 31_objects:113 | "6/7 + 1/7 = 1 per image" | arithmetic | D |
| 369 | 31_objects:113 | "one per image is allowed" | same | D |
| 370 | 31_objects:118 | "Red S >= ln 7; yellow 0 <= S < ln 7; cyan -3 <= S < 0" | fig_front2_notes.md:39 | M |
| 371 | 31_objects:118 | "23 of the 34 strokes carry an object with S >= -3" | fig_front2.txt:61, :63 → 23 of 34 | M |
| 372 | 31_objects:118 | "and 16 an answered one" | fig_front2.txt:64 → 16 (object S >= ln 7) | SC |
| 373 | 31_objects:118 | "none of the three strokes has an object within 6 px" | fig_front2.txt:71-72 → 3 strokes, 0 | M |
| 374 | 31_objects:118 | "one body and two faint objects, all away from the paint" | fig_front2.txt:75, :77 (window); m_paint_final.txt:53; m_errors.txt:110 | M |
| 375 | 31_objects:122 | "8.6 calcifications per image" | m_errors.txt:204 → 8.59; m_tissue_final.txt:38 → 8.592 | M |
| 376 | 31_objects:122 | "1306 in all" | m_errors.txt:205; m_tissue_final.txt:39 → 1306 | M |
| 377 | 31_objects:122 | "664 are at the paint" | m_errors.txt:205; m_tissue_final.txt:39 → 664 | M |
| 378 | 31_objects:122 | "642 are not" | m_tissue_final.txt:39 → 642 | M |
| 379 | 31_objects:122 | "The 30 images without any paint have 2.7 ... each" | m_errors.txt:206 → 30, 2.73 | M |
| 380 | 31_objects:122 | "the one per image that the model allows" | arithmetic | D |

## Counts
MATCH 317, DERIVED 55 (all agree with the text), MISMATCH 2, NOT FOUND 4, SCOPE 2, ROUNDING 0 (380 rows in table B).
The DERIVED list in section A also has a few rows that appear in table B more than once (e.g. 2.8 mm, six cells).

## Appendix: numerals without a verdict (notation, ordinals, descriptive)
- 20_model:14 `c_i >= 0`; :17 "to first order", "in two places" (the two propositions named in the same sentence), "two fibres";
  :58 "First", "Second"; :77 "one or two visible calcifications", "three faint or scattered ones"; :79, :87 "second sentence";
  :82 "one rigid displacement"; :90 "the two views"; :93 "the CC image ... each other woman".
- 30_front:33-39 (Prop. flat: no numeral beyond notation); :56-62 (Prop. tophat: `>= 0`); :83-89 (Prop. dyn: `2ε`,
  "0-dimensional", `h_0 + 2ε`, `ε < h_0/2`); :113-121 (Prop. length); :129-132 (Prop. select: `h_0`); :137, :146-148
  (indices 1, 2, 3 of arms and strips).
- 31_objects:7, :11 (`1-w`, `ln`); :15-17 (`N = 2m+1`); :31-34 (`0 <= u <= 1`); :56-62 (coarea); :89 (formula of S_Γ); :97
  (proof of Prop. bodynull).

## Not done
- No writer script was rerun; values were read from the existing outputs. Run directories were not opened, so the SCOPE row
  31_objects:118 was not recounted with the mc definition, and the blur fractions of 20_model:29 are my own model calculation.
- Facts that come from the problem card (two years, two radiologists) were not checked: not an allowed source.
