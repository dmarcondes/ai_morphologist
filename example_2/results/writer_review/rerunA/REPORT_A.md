# Re-run of the writer's analysis scripts in a mirror tree (helper A; saved by the reviewer from the helper's final message)

Mirror: `writer_review/rerunA/` (`data`, `lab` symlinks; `writer/scripts`, `writer/operator` copies; `writer/work` empty at the
start). Only edits to the copies: `ROOT` of s30 set to the mirror; pool sizes 10 -> 3 in s04, s08, s20. Logs: `logs/`, exit codes
`logs/STATUS.txt`. The trees `writer/`, `lab/`, `data/`, `organiser_run/` were listed before and after: unchanged.

## Scripts run (all exit 0)
s01, s03, s30, s31, s04 (lab final -> run_lab_final; writer -> run_w2), s05, s06 (both runs), s12 (both), s08 (writer operator
and, in addition, lab operator), s20 (arc, reflect), s27, s21 (writer; in addition lab), s23, s25, s26, s28, s29, s41, s17
(f0100, f0020, f0195), s18. Not run here: s10, s11, s13, s15, s16 (helper B), s40.

## (a) Stored outputs against the re-run
Identical: frames.csv; layout_export (checks.txt, sites.csv, frames.csv, boxes_unassigned.csv, sample csv); palette_curve.npz;
run_lab_final and run_w2 (`mines` identical in 217/217 frames, max abs difference 0; offsets and errors identical;
summary.csv differs in the time column only); targets.csv, points.csv; evidence.txt (both runs); pattern_sizes.txt;
isotropy_border_arc.txt, isotropy_border_reflect.txt; figs/failures.txt.
`registration_lab.csv` is byte-identical to s08 run with **lab/operators/final and run_lab_final**; all 202 rows differ from
s08 run with writer/operator and run_w2. No stored registration file exists for the writer's operator.

## (b) Numbers of REPORT.tex that do not match the re-run
| # | Report | Quoted | Re-run |
|---|---|---|---|
| M1 | l.83, 220, 534 (s08) median offset length, "4.1 px with no correction" | 4.1 | 4.18 with the writer's operator; 4.12 with the lab's |
| M2 | l.533 (s08) estimate within 2 px of the box offset | 127 frames (63 %) | 124 (61 %) writer's operator; 127 (63 %) lab's |
| M3 | l.87, 513 (s08) per-box residual | 3.7 px | 3.61 writer's; 3.70 lab's |
| M4 | l.111, 222 (s20) rim median | 11.7 sd | 11.6 with the arc border (the delivered form); 11.7 in the reflect run |
| M5 | l.924 (s17) time and memory | 5.7 s, 383 MB | 7.0 s/384 MB (f0100), 7.1 s/417 MB (f0020), 7.4 s/383 MB (f0195), on a loaded machine |
| M6 | l.452, 1125: "20 instead of 9" false points within 8 px of the border; l.914, 997: 21 | 20 and 21 | 21 for the delivered operator (20 is change 4 alone) |
| M7 | l.974: "no more than before at noon (2 of 483)" | 2 | the delivered operator misses 1 noon AT box at baseline; the lab's misses 2 |
| M8 | l.746 (s26): best object on a box in 214 of 217 frames | 214 | s26 prints it for the lab run only; 214 also holds for the writer run (extra check) |

Quoted numbers with no script output behind them: "about half show a body" (l.47) and "about six of fourteen" (l.453), visual;
"11 to 35 peaks per list" (follows from the constants); "about 3,080 candidates" (mean 3,072 by a direct count); "5.5 % of the
pixels" (0.0555 for distance < 8); the lab's and referees' figures quoted as such.

Everything else quoted from s01, s03, s05, s06, s12, s20, s21, s23, s25, s26, s27, s28, s29, s30, s31 matches the re-run
(list in the helper's message; internal sums of the report all agree except M6, M7).

## (c) Extra items
- s18 (rows / answers): black 0/0; white 541/0; noise 830/0; rgb_constant 416/0; lwir_constant 784/9; lwir_grey 632/9;
  lwir_two_levels 633/10; rgb_saturated 590/4; real 670/9. No exception.
- s12: run_lab_final 7772.2 / 2624.2 = 2.962; run_w2 7824.0 / 2768.6 = 2.826.
- s26, frames with the lowest best score under the lab's operator (boxes; best score lab -> writer; answers lab -> writer):
  f0195 (3; -9.08 -> -1.54; 0 -> 0, best object not on a box), f0191 (2; -7.72 -> +0.17; 0 -> 1), f0164 (2; -0.59 -> +1.11; 0 -> 1),
  f0192 (1; 1.72 -> 2.58; 1 -> 1), f0194 (5; 2.12 -> -1.38; 1 -> 0), f0197 (4; 4.21 -> 4.22; 2 -> 7, best object not on a box).
- s21 part (6): of the 163 answer points that found no box, 4 lie in frames without a layout (all among the 89 "on no site");
  of the 74 "on an unboxed site", 67 are on sites of kind `boxed` and 7 on kind `probable_unboxed` (sites 190/191, which the
  lab added from the answers of its round-2 operator): f0021, f0030, f0035, f0048, f0057, f0058, f0064, all morning.
