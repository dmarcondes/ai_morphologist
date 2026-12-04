# Round-2 case figures (organiser_runs/round_2)

Scripts (in `reviews/S_scripts/`, run with `python -B`, cwd /tmp/revS2; no `__pycache__` written in the operator dirs):
- `r2_match.py`: match.py pointed at round_2. Writes the case list `reviews/S_results/r2_cases.json`.
- `r2_figs.py`: figs.py pointed at round_2, plus the zoom figures and overviews for every woman. Writes to `reviews/S_fig/r2/cases/`.
- `r2_prior_montage.py`: prior_montage.py pointed at round_2. Writes to `reviews/S_fig/r2/prior/`.

## Matching check
r2_match.py found 34 found, 5 missed, 14 false. Checked woman by woman against `organiser_runs/round_2/errors_by_woman.csv`
(target_regions, target_regions_not_found, false_regions): **0 mismatching women**.
- Missed: w01 MLO, w03 MLO, w08 CC, w09 CC, w11 MLO.
- False (score): w02 MLO 0.66, w09 CC 0.90, w12 CC 0.63, w12 CC 0.13, w12 MLO 0.63, w13 CC 2.05, w14 MLO 0.63,
  w17 MLO 0.18, w23 CC 0.88, w23 CC 1.35, w23 MLO 1.35, w25 MLO 1.25, w28 CC 0.65, w34 CC 3.09.

## Produced
`reviews/S_fig/r2/cases/`:
- 53 six-panel case figures `<kind>_<woman>_<view>_<i>.png` (14 false, 5 missed, 34 found), same layout as figs.py.
- 53 zoom figures `zoom_<kind>_<woman>_<view>_<i>.png`, 2x3 panels of 512 px. Top row is the recent image: 6 mm clean
  (cubic, window = panel percentiles 0.5/99.95), 6 mm with overlays (target green, answer region red, paint cyan, answered
  mc as yellow circles of 14 px radius, ALL sub-threshold mc rows as orange dots), 12 mm clean (percentiles 30/99.98).
  Bottom row is the prior at the register() place, with the same three panels. The prior overlay shows only paint and mc
  (circles and dots). Mirrored when the sides differ, as in figs.py.
  Zoom centre: false = answer-region centroid. Found/missed = target-component centroid, or the centroid of the paint
  inside that component when it is more than 1.5 mm from the target centroid (`zoom_centre=paint`). That applied in 13 cases:
  missed w01 MLO, w08 CC, w09 CC; found w09 MLO, w15 CC, w15 MLO, w17 MLO, w19 MLO, w25 CC 1, w25 CC 2, w25 MLO 2,
  w27 MLO, w28 MLO. Every target region has some paint inside it.
- 76 overviews `overview_<w>_<view>.png` (all 38 women, both views), as figs.py `overview`.
- `index.csv`: the columns of the round-1 index, then `r2_score` (round-2 answer-region score, blank for missed), then
  zoom columns (`zoom_file, zoom_prior_cy, zoom_prior_cx, zoom_ncc, zoom_shift_mm, zoom_centre, zoom_cy, zoom_cx`),
  `paint_px_in_target`, `paint_dist_mm` (paint centroid to target centroid), and
  `r2_best_any_region_score_near_target`: the best score of any operator region, including sub-threshold ones, whose
  centroid lies in or within 2 mm of the target. This is blank for all 5 missed targets: no region of any score was there.

`reviews/S_fig/r2/prior/`: 30 answered prior regions (score >= region_threshold = 0), which matches the lab's count, on 5 sheets
of 6 regions (3x2, 512 px crops): `clean_NN.png` (12 mm clean), `over_NN.png` (12 mm with paint cyan, region red, answered
mc yellow), plus `ctx_NN.png` (40 mm context, as in prior_montage.py). `index.csv` has the columns page, position, woman, view, cy,
cx, score, n_mc_answered_inside, paint_inside, paint_px_inside, then the columns of the old script. Paint lies inside 20 of
the 30 regions.

## Adaptations and problems
- The round-2 `detect.breast_mask` takes `px`: it is now called as `breast_mask(a, px)`, the way `detect.grains` calls it.
  `detect.field`, `detect._fit` (now on an absolute 16-px grid; the q passed is `2**detect.N_OCT` = 16, as grains passes),
  `detect.GRID` (16) and `temporal.nipple(M, q) -> (nip, side)` all still exist with compatible signatures. The nipple
  is the round-2 one (prominence of the silhouette, `OLD_NIPPLE=False`), so registrations differ from round 1.
- **false_w02_MLO_1**: the region lies near the top of the recent MLO (y = 225 px). The nipple-frame mapping sends it
  outside the prior image (y = -143). register() finds no usable position (NCC = nan) and falls back to the mapping, so
  the prior panels of both its figures are black. I did not change register(), because the task asked for the same one.
- Six-panel figures keep figs.py's floor of -3 for orange dots. The zoom figures show all sub-threshold rows (mc scores go
  down to -4).
- Zoom windows have no minimum width (figs.py used minw=150 at 12 mm). The windows are exactly the requested panel
  percentiles, so flat areas are strongly stretched.
- The background shell returned exit code 1 after both scripts had finished. Neither log has an error, and every output is
  complete. The cause is presumably the shell wrapper, not the scripts.
