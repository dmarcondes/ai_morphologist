# E2_crops: every error of organiser_runs/round_2, on tiles

Scripts: `reviews/E2_crops_eval.py` (evaluator, error list), `reviews/E2_crops_tiles.py` (sheets, overviews; 4 processes).
Tables: `reviews/E2_crops_errors.tsv` (misses M001-M153, false answers F001-F138, both in frame order),
`reviews/E2_crops_found.tsv` (the 1,610 found targets), `reviews/E2_crops_controls.tsv` (C01-C48),
`reviews/E2_crops_sheets.tsv` (ids per sheet). Images: `/tmp/revE2/crops/`.

## 1. Evaluator (written from PROBLEM.md)

Found = an answer with score >= threshold inside the box or within 2 px (Euclidean) of it. Matching is one-to-one and
greedy by decreasing score. When an answer can find several free boxes it takes the one with the nearest box centre.
Totals: **AP missed 91, AT missed 62, false answers 138**. These equal summary.json, and every frame matches errors_by_frame.csv
(0 frames differ). The totals stay the same under every convention I tried: box edges at the pixel centres or at
±0.5 px, tie-break by nearest centre, first box, or smallest distance, and a square (Chebyshev) 2-px tolerance. The
square tolerance is what the lab's `work/lib/evalmines.py` uses. Threshold = 0.0 in all 217 frames.

| session | AP metal missed / boxes | AP plastic | AT metal | AT plastic | AP missed | AT missed | false answers |
|---|---|---|---|---|---|---|---|
| morning (75 fr) | 10 / 22 | 11 / 25 | 31 / 99 | 13 / 480 | 21 | 44 | 67 |
| noon (83 fr) | 20 / 55 | 28 / 168 | 0 / 58 | 3 / 425 | 48 | 3 | 18 |
| afternoon (59 fr) | 11 / 46 | 11 / 83 | 0 / 27 | 15 / 275 | 22 | 15 | 53 |
| all | 41 / 123 | 50 / 276 | 31 / 184 | 31 / 1180 | 91 | 62 | 138 |

Errors are spread over 148 frames: 114 have a miss and 85 have a false answer.

Columns in the tsv:
- **Misses:** box, class, inclusive h and w, half = sqrt(h·w)/2, the best answer at any score within box+2 px (`best_*`, `n_cand`), and the lab site.
- **False answers:** y, x, score, Euclidean distance to the nearest box and that box's class, whether that box was found, and the lab-account columns.

## 2. Join with the lab's accounting (work/r2/tables/account_final_r2_*)

- **False answers:** all 138 of 138 matched `account_final_r2_answers.tsv` exactly on (frame, y, x), with no unmatched lab rows.
  - Added columns: `lab_category`, `on_unboxed_site` (yes = `a_unboxed_ge5`/`a_unboxed_lt5`), `lab_site`, `lab_site_label`, `lab_nearest_label`, `lab_dist_at`, `lab_site_class`.
  - on_unboxed_site = yes for 62: morning 37, noon 5, afternoon 20.
  - The 76 "no" split into: b_no_site 65, c_unregistered 9, a0_boxed_site 2.
- **Misses:** `objects.tsv` gives a site and a list of frames, but no box. I therefore took box → site from the same source the lab script uses, `work/r2/layout/layouts.pkl` `box_sites`, read only, with its boxes checked identical to frame_target.
  - 136 of 153 misses have a site. The other 17 have site −1 (unregistered frame or unmatched box): M002 M003 M005 M006 M070 M090 M091 M119-M123 M127 M132 M136 M137 M153.
  - All 136 (frame, site) cells agree with the counts in `objects.tsv` `missed_frames`.
- The lab's account was computed on `work/r2/runs/final_r2/dev.npz`, not on the organiser outputs. It nevertheless lists the same 138 false points and the same per-session totals.

## 3. Sheets (/tmp/revE2/crops/)

Each sheet holds 12 tile-pairs in 3 columns × 4 rows, about 1640 px wide. Each pair is rgb on the left and lwir on the right (as given), cropped at the same place.
- **Crop size:**
  - Misses: side = max(48, 4·max(h,w)), centred on the box centre.
  - False answers: side = max(48, 4·median max(h,w) of the frame's boxes), centred on the point.
  - Scaling: ×3 nearest-neighbour, capped at 264 px displayed. Larger crops are shown at the factor printed in the caption ("x2.36").
- **Overlays:**
  - The box is a 1-px outline drawn 2 frame-px outside the box: magenta on rgb, cyan on lwir. Other boxes are white.
  - Answers are crosses with an open centre: green = score ≥ 0, yellow = below.
  - Dark grey = outside the frame.
- **Captions:** id, frame, class (misses) or score (false answers), half-size (for false answers, the frame's median box half-size), session, box coordinates, best in-box answer score (misses) or distance to the nearest box (false answers), and crop side/scale.

| sheet | ids |
|---|---|
| miss_01 … miss_12 | M001-M012, M013-M024, M025-M036, M037-M048, M049-M060, M061-M072, M073-M084, M085-M096, M097-M108, M109-M120, M121-M132, M133-M144 |
| miss_13 | M145-M153 (9) |
| false_01 … false_11 | F001-F012, F013-F024, … , F121-F132 (12 each, consecutive) |
| false_12 | F133-F138 (6) |
| control_01 | C01-C24: found AP, 8 per session (morning C01-C08, noon C09-C16, afternoon C17-C24) |
| control_02 | C25-C48: found AT, 8 per session (morning C25-C32, noon C33-C40, afternoon C41-C48) |

Controls are drawn at random with seed 20261128 within each session × AP/AT stratum. The control sheets are 3 × 8 and about 2550 px tall.
Overviews: `/tmp/revE2/crops/frames/<frame>.png`, one for each of the 148 frames with an error.
- Layout: rgb | lwir at native scale (1280 wide).
- Boxes: found green, missed red, outlined 3 px outside the box.
- False answers: red crosses.
- Ids are printed next to the missed boxes and the false answers.

## 4. Things noticed in the data (no interpretation of the images)

- **Most answer rows are below the threshold.** Each frame has 509-968 answer rows; most are below the threshold (scores go down to about −16), so the yellow crosses are dense on large tiles.
- **No miss was lost to the one-to-one rule.** For every miss, the best answer within box+2 px is below the threshold (max −0.015, median −1.74).
- **Four misses have no answer at any score within box+2 px:** M088 (f0125), M112 (f0152), M138 (f0197), M148 (f0210).
- **Three false answers lie 3-4 px from a box, just outside the 2-px tolerance:**
  - F128 (f0210, score 4.60) is 3 px below the box of miss M148.
  - F032 (f0041, 2.80) is 4 px right of the box of miss M030.
  - F002 (f0006, 1.01) is 4 px from a box that another answer had already found.
- **Missed boxes touch the frame border more often:** 20 of 153 (13%) versus 70 of 1,610 found boxes (4%). The 20 are M001 M002 M011 M015-M018 M032 M036 M058 M068 M070 M075 M076 M084 M118 M124 M126 M132 M137.
- **Small AT boxes:** nine missed AT boxes have half-size < 5 px (M133, M134, M136-M141, M145; all afternoon).
- **lwir palette:** all 217 lwir images are in the colour palette; none is grey (by mean channel difference).
- **Possible rgb/lwir offset:** in the overviews (e.g. f0014), boxes drawn at the same coordinates on rgb and lwir do not always sit centred on the lwir features. The reviewer may want to compare with the lab's `reviews/E1_offset_results.md`.
- **f0043:** a large object at the top edge of the frame carries the three false answers F033-F035.
- **Half-size definitions differ:** the lab defines half-size as sqrt((y1−y0)(x1−x0))/2 (exclusive), while this tsv uses inclusive h and w. Lab values are about 0.5 px smaller.
