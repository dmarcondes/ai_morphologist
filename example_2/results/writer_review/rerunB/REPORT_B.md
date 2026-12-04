# Re-run of the changes ladder (s15), the transforms (s16) and four extra variants (helper B; saved by the reviewer from the helper's final message)

Mirror: `writer_review/rerunB/` (as `rerunA`). Only edit: `Pool(10)` -> `Pool(5)` in the copy of `s10_eval.py`. Runner `run_all.sh`,
`run_extras.sh`; comparisons `analyse.py`; `timeline.txt`, `mines_identity.txt`. No file under `writer/`, `lab/`, `data/`,
`organiser_run/` was touched.

## (a)-(c) Reproduction
- `changes_ladder.txt` and `transforms.txt`: identical to the stored files (empty diff).
- The 15 directories ev_lab, ev_off, ev_c1..c4, ev_writer, tr_* : 0 rows of errors.csv differ (time column apart); `mines`
  identical in every frame (largest difference 0).
- ev_writer against `organiser_run/outputs`: 0 frames differ; 80 | 60 | 163; 1,786 answer points. ev_lab against
  `lab/organiser_runs/round_3/outputs`: 0 frames differ; 90 | 61 | 142. ev_off is identical to ev_lab.

## (d) Numbers of REPORT.tex taken from these runs
All cells of Tables tab:results, tab:changes, tab:transforms match, and all counts quoted in F1-F5, P1-P3, P8 and Section 7.
Boxes by session (morning / noon / afternoon): AP 47 / 223 / 129, AT 579 / 483 / 302.
Wording that the numbers do not support:
1. F2 "no more than before at noon (2 of 483)": the untransformed operator misses 1.
2. Section 7 "away from the border the two operators differ by one box and one false point": one box (1,527 against 1,528),
   two false points (135 against 133 at 8 px or more from the border).
3. Section 7 "Both raise the false points ... by about two standard errors": change 3 is +13 +- 4.3 (3.0 s.e.), change 4 1.9 s.e.

## (e) Four extra variants of the delivered operator (AP not found | AT not found | false points; difference to the delivered operator 80 | 60 | 163)
| Variant | Totals | morning / noon / afternoon | Difference (s11) | Border boxes found of 104; false points < 8 px / 8-30 px / beyond |
|---|---|---|---|---|
| X1 without change 3 (`mu_integrated` false) | 86 \| 62 \| 156 | 17\|42\|70, 49\|1\|32, 20\|19\|54 | +6 +- 3.0; +2 +- 1.9; -7 +- 2.6; 20 frames | 91; 20 / 9 / 127 |
| X2 without change 4 (`ring_border` reflect) | 84 \| 58 \| 151 | 18\|39\|69, 49\|2\|29, 17\|17\|53 | +4 +- 4.0; -2 +- 4.6; -12 +- 6.4; 52 frames | 85; 11 / 8 / 132 |
| X3 without change 2 (`unit_c` 3.48) | 79 \| 59 \| 167 | 15\|41\|77, 45\|1\|34, 19\|17\|56 | -1 +- 1.7; -1 +- 1.0; +4 +- 1.8; 12 frames | 91; 21 / 10 / 136 |
| X4 without change 1 (the lab's tail shapes) | 80 \| 61 \| 164 | 16\|42\|77, 45\|1\|32, 19\|18\|55 | 0; +1 +- 1.0; +1 +- 1.0; 2 frames | 91; 21 / 9 / 134 |

## (f) Variants stored by the writer, by time
| Time | Directory | Totals | Identical per frame to |
|---|---|---|---|
| 06:43 | run_lab_final | 90 \| 61 \| 142 | lab |
| 06:57 | ev_k2 | 82 \| 57 \| 155 | ev_c3 (change 3 alone) |
| 07:00 | ev_k2off | 90 \| 61 \| 142 | lab |
| 07:03 | run_k2 | 82 \| 57 \| 155 | ev_c3 |
| 07:05 | run_w1 | 84 \| 58 \| 150 | none (one frame from X2; an intermediate version with the reflect border) |
| 07:09 | ev_w_reflect | 84 \| 58 \| 151 | X2 |
| 07:11 | ev_w_arc | 80 \| 60 \| 163 | the delivered operator |
| 07:15 | ev_w_arc2 | 84 \| 61 \| 166 | none (the border-margin variant of CHANGES.md, by its totals) |
| 07:18 | run_w2 | 80 \| 60 \| 163 | the delivered operator |
| 07:21-07:33 | ev_lab, ev_off, ev_c1..c4, ev_writer (s15) | as in tab:changes | |
| 07:35-07:46 | tr_* (s16) | as in tab:transforms | |
| 07:54 | ev_final | 80 \| 60 \| 163 | ev_writer |
