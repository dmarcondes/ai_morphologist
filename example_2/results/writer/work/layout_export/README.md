# layout_export: the lab's repaired session layout as plain tables

Made by `writer/scripts/s30_layout_export.py` (one process, ~30 s). Every number below is in `checks.txt`.

## Files
- `sites.csv`: one row per (registered frame, site with its projected centre in the frame). Columns:
  - `kind`: `boxed`, `probable_unboxed` (190/191), `removed_r3` (deleted site, reference only, **exclude**).
  - `site_cls`/`site_group` (majority box class; `unknown` for 190/191), `cls_consistency`, `site_n_boxed`.
  - `y, x` (px), `at_size_px`, `exp_size_px` = rel_size x AT size (full sqrt(h*w); `exp_half_px` = half),
    `border_dist_px`, `halfAT_inside`. Unregistered frames have no rows, so `registered` is always 1.
  - `boxed`, `box_idx` (-1 if none), `box_flag` (`displaced` = border-cut box re-assigned by the repair), `box_cls`,
    `box_cy/box_cx`, `box_size_px`, `dist_px` (projection to box centre).
- `frames.csv`: 217 frames: `registered`, `how`, sites in view (boxed / +probable / 0.5 AT), boxes (total, on site, not).
- `boxes_unassigned.csv`: 94 = 3 `slip` (f0014 b3, f0044 b2, f0048 b3: "no mine") + 91 in 32 unregistered frames.
- `unboxed_sample_A/B.png` (+ `.csv` of the views shown): 24 views each from the 470, seed 20261129, no overlap.
  Each view is an 80x80 crop x3 (nearest neighbour), rgb | lwir, edge ticks only; title: frame, site, class,
  expected px, (AT px). Only 19 unboxed AT views are >= 20 px from the border (none at noon): A = 10 AT + 14 AP,
  B = 9 AT + 15 AP, sessions 10/5/9.

## Lab code and data used (read-only, loaded by path)
- `lab/work/r3/layout/layouts.pkl` (repaired, written by `repair.py`) through `lab/work/r3/layout/layout_tools.py`.
  Functions: `use_layout(PKL)`, `registered`, `frame_at_size`, `session_sites`, `box_sites`, `box_flags`,
  `box_sites_r2`, `removed_sites`. Projection uses `project()`'s (map - c)/a, so removed sites project too; rows
  match `sites_in_view()` in every frame.
- 470: `visibility.py: cases()` = `sites_in_view(k, margin=0.5*frame_at_size(k))`; 11.5: `mines_in_view.py` (margin
  0). Pickle boxes/classes equal `data/*/frame_target.npz`, sessions equal `frame.json` (asserted).

## Step 2 (all reproduce the lab)
- Registered: 185 of 217 (68 / 70 / 47). Sites in view per registered frame (kind boxed, centre in frame): mean 11.535, sd 4.648 (ddof 0; 4.660 with
  ddof 1), range 4-21. By session: 11.81 / 11.29 / 11.51. With 190/191: 11.96 (sd 4.94). With the 0.5-AT margin:
  11.01 (sd 4.94).
- Views: **2,036, of which 470 unboxed**. The lab's definition puts the centre >= 0.5 x frame AT size from every
  edge, so a whole AT-sized box fits in the frame. It is not "half the mine visible".
  "Centre inside the frame" gives 2,134 views, 488 unboxed (+98 near the border, 18 unboxed). 190/191 add 76 views
  (79 by centre), unboxed by construction and not in the 470.
- P(box | in view), 0.5-AT: AT 0.982 / 1.000 / 0.963, overall 0.984 (1236/1256); AP 0.130 / 0.616 / 0.442
  (29/223, 194/315, 107/242). By centre: AT 0.982; AP 0.157 / 0.620 / 0.456.

## Step 3: projected site vs its box centre (1,646 boxed views)
- In-sample (lab's G and sites), morning / noon / afternoon: median 1.6 / 1.9 / 1.6 px, p90 4.1 / 4.4 / 5.1 px,
  max 16.4 / 12.3 / 14.2 px; overall 1.7 / 4.6 / 16.4 px (0.08 / 0.17 / 0.85 AT). The two largest are displaced
  border-cut boxes (f0040 b9, f0041 b8); otherwise max 0.52 AT.
- This is a fit residual: G and the sites were estimated from these boxes. As a less optimistic check I refit each
  frame's similarity without the box (leave-one-box-out): median 2.0 / 2.3 / 2.1 px, p90 6.0 / 5.4 / 7.5 px, max
  27 / 21 / 31 px (<= 0.81 AT); site positions still include the box. Operator-free but not annotator-free: it
  shows geometric consistency with the boxes, not that unboxed views hold mines.

## Looked wrong or uncertain
- The repair is called "target-only", but the removal of 8 sites used final_r2 detector objects (`rule.objects`).
  190/191 were added from final_r2 answers plus a visual check. So the slips and the probable sites depend on an operator.
- 39 boxed views have a box class group (AP/AT) different from their site's majority class.
- The inventory is 12 AT + 9 AP per session, but morning has 5 AP sites (+2 probable) and noon 8 AP: 3 mines are
  unaccounted for. Morning AP P(box) = 0.13 rests on 5 sites.
- Small AP views are 2.5-7 px expected (afternoon AT size 6-15 px), too small to judge by eye on the sheets.
- Sheets: several morning AT views show a clear warm lwir blob at the centre (f0067/f0070 site 105, f0054 site 106),
  so they look like real unboxed mines. Many AP views show nothing. f0152 site 215 has a ring ~30 px left of the
  centre: a projection error or a neighbouring mine.
- `account.py`, `visibility.py` and `mines_in_view.py` hard-code `LAB=/lab` (another
  tree) for outputs and evalmines. I did not run them.
