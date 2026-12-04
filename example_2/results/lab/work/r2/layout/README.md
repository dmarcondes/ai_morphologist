# work/r2/layout: session layouts of the physical mine sites (analysis instrument)

The layouts are built **from the boxes (targets)**. They are an analysis tool for accounting errors. They must never be used by, or imported into, an operator.

## Files

| file | what it is |
|---|---|
| `P1_map_lib.py`, `P1_map_s1_pairs.py`, `P1_map_s1_build.py`, `P1_map_s1_stats.py`, `P1_map_s1_visibility.py`, `P1_map_s2_geom.py`, `P1_map_s3_value.py`, `P1_map_s4_scale.py`, `P1_map_s5_tables.py` | Copies of referee P's `reviews/P1_map_*.py`. Line 1 of each says what was changed. The output dir is now `work/r2/layout/out/` (was `/tmp/revP/map`). `s1_pairs` uses `Pool(4)` (was 11). `P1_map_lib` contains a verbatim copy of `match()` from `reviews/P1_panel.py`, so nothing is imported from `reviews/`. The algorithms are unchanged. |
| `out/` | Outputs of P's stages: `pairs.pkl`, `maps.pkl`, `stats.pkl`, `frames.csv`, `sites.csv`, `stats_summary.txt`, `visibility.txt`, `geometry.txt`, `map.png`, `overlay_examples.png`, `value.txt`, `false_answers_vs_map.csv`, `lofo_frames.csv`, `scale*.{txt,csv,png}`, `site_table.md`. It also holds the run logs (`*.log`, `*.err` with time and RSS, `run.log`) and `hole.txt`. |
| `build_layouts.py` | `out/maps.pkl` + `data/` → `layouts.pkl`. The output holds only plain Python types and numpy arrays. |
| `layouts.pkl` | The single data file behind `layout_tools`. |
| `layout_tools.py` | Importable API, numpy only (see below). |
| `account.py` | Accounts a run's errors against the layout → `OUT.md`, `OUT_objects.tsv`, `OUT_answers.tsv`. |
| `visibility.py` → `visibility.tsv`, `visibility.md` | P(box \| site in view) by session × AP/AT × expected box size. |
| `hole.py` → `out/hole.txt` | Analysis of the afternoon "hole" (F031–F034). |
| `../tables/account_final_r1d.{md,_objects.tsv,_answers.tsv}` | `account.py` run on `work/runs/final_r1d/pred.npz`, threshold 0. |

## Regenerate

Run from the lab root. The whole sequence takes about 2.5 min and stays under 0.5 GB RSS.

```
cd work/r2/layout
for s in s1_pairs s1_build s1_stats s1_visibility s2_geom s3_value s4_scale s5_tables; do python3 P1_map_$s.py > out/$s.log; done
cd ../../..
python3 work/r2/layout/build_layouts.py
python3 work/r2/layout/visibility.py
python3 work/r2/layout/hole.py
python3 work/r2/layout/account.py work/runs/final_r1d/pred.npz 0 work/r2/tables/account_final_r1d
```

- `s1_pairs` takes 90 s with 4 workers. It registers all 23,436 frame pairs.
- `s1_build` is deterministic given `pairs.pkl`.

## API (`import layout_tools as lt`, after `sys.path.insert(0, '<lab>/work/r2/layout')`)

- **Site ids** are ints: `100*(session+1) + P's site index`. Morning sites are 1xx, noon 2xx and afternoon 3xx, so `116` is `morning:16`. `-1` means no site. `lt.site_label(116)` returns `'morning:16'`.
- `L = lt.load()` returns a dict with keys `frames`, `sites`, `nn_spacing`, `H`, `W`, `sessions` and `note`.
- `lt.registered(fid)` returns a bool.
- `lt.box_sites(fid)` returns an int array with one site id per box, in `frame_target` order. Values are `-1` if the frame is not registered. In practice every box of a registered frame has a site (0 unmatched boxes, singleton sites included).
- `lt.sites_in_view(fid, margin=0)` returns a list of dicts, one per session site whose predicted centre is at least `margin` px inside the frame. A centre counts as inside when it lies in `[-0.5+margin, W-0.5-margin] × [-0.5+margin, H-0.5-margin]`. Each dict has these keys:
  - `site`, `label`, `y`, `x`, `cls` (majority class of the site's boxes);
  - `boxed` (the site has a box in this frame);
  - `n_boxed` (number of frames of the session where it is boxed);
  - `n_view` (registered frames with its centre in view) and `n_view_halfAT` (registered frames where it is at least 0.5 AT inside);
  - `exp_size` and `at_size`.

  `exp_size` is the expected box size in px. It is the median over the site's boxes of (box size / frame AT size of that box's frame), multiplied by this frame's AT size. Box size is `sqrt(h*w)` with `h = y1-y0` and `w = x1-x0`.
- `lt.classify_points(fid, yx, tol_at=0.5)` returns a dict of arrays:
  - `site`: the nearest projected site if it lies within `tol_at × frame_at_size`, else `-1`;
  - `boxed`: whether that site has a box in this frame;
  - `dist_at`: the distance to the nearest site in AT sizes;
  - `nearest`: the nearest site, whatever the tolerance.

  The search covers all sites of the session. A site that matches is therefore in view, or at most `tol_at` AT outside the border.
- `lt.frame_at_size(fid)` is the layout's map→frame scale in px per map unit. The map unit is the session-wide median projected AT box size, so this is the AT box size the layout predicts for the frame. It exists for every registered frame. For unregistered frames it falls back to the median AT box size of the frame. If the frame has no AT box it uses median box size / 0.45, and if it has no boxes at all it is NaN.
- Extra helpers:
  - `site_info(sid)`, `session_sites(sess)`, `frames_of_session(sess, registered_only)`;
  - `project(fid, sids)`;
  - `to_map(fid, yx)` and `from_map(fid, xy)`, which convert between frame px (y, x) and map (x, y) in AT units.

## Checks against the expected numbers (reviews/E1r_layout_check.md)

| quantity | expected | reproduced |
|---|---|---|
| registered frames | 185/217 (68/70/47) | 185/217 (68/70/47) |
| median box residual | 1.71 px | 1.71 px (p95 6.28 px; 0.083 AT) |
| sites per session | 24/21/21 | 24/21/21 |
| site-in-frame cases without a box | 842 | 842 (`value.txt`, and `layout_tools` with margin 0); 815 with a 0.5 box-medAT margin |
| visibility table, morning AP | 0/61, 2/82, 16/63, 11/17 | identical (`out/visibility.txt`; all cells reproduced) |
| answers on no box: total / in registered frames / within 0.5 AT / on unboxed site | 45 / 41 / 23 / 22 | 45 / 41 / 23 / 22 in both P's `value.txt` and `account.py`; the set of 22 answers is identical between the two |
| morning site 16 | ap_metal, 4 boxes, centre in 54 frames, 49 at ≥ 0.5 AT | 4 boxes, `n_view` 54, `n_view_halfAT` 49 |
| morning site 5 | at_plastic, 44 boxes | 44 boxes, at_plastic |
| f0160–f0163 hole answers | on no site | category (b): 3.98–4.07 AT from the nearest site |

No discrepancy was found.

## Results recorded here

### account_final_r1d (threshold 0)

- Errors: 322 in total. AP missed 149, AT missed 128, answers on no box 45.
  - Morning: 23 / 91 / 24.
  - Noon: 82 / 9 / 7.
  - Afternoon: 44 / 28 / 14.
- The 45 answers on no box split as follows:
  - (a) 22 are on a site unboxed in that frame. For 12 of them the site is boxed in at least 5 frames; for 10 it is boxed in fewer than 5 (morning:16 has 4 boxes, morning:22 has 3, noon:20 has 2).
  - (a0) 1 is within tolerance of a site that *is* boxed in that frame (f0006, 0.25 AT from morning:22).
  - (b) 18 are on no site.
  - (c) 4 are in unregistered frames (f0009, f0075, f0216, f0217).
- Misses per object: 277 missed boxes. 254 of them are on layout sites and 23 are in unregistered frames. The top three objects account for 32% of all misses: morning:10 at_metal (40 of 50 boxes missed), noon:15 ap_metal (27 of 27) and morning:6 at_plastic (23 of 45).

### The hole (`out/hole.txt`)

- **Position.** The four answers F031–F034 (f0160–f0163, all registered) project to the same ground point. In afternoon map coordinates that is (x, y) = (7.83, −7.58) AT, and the four lie within 0.07 AT of each other.
- **Outside the layout.** The point is outside the layout's bounding box, whose y range is −5.6..6.2. It sits about 2 AT beyond the outermost row.
- **Nearest sites.**
  - afternoon:17 (ap_plastic, 13 boxes): 4.03 AT, which is 1.36× the session's median nearest-neighbour spacing (2.97 AT over all sites; 1.32× the 3.05 AT spacing over sites boxed in ≥ 2 frames).
  - afternoon:12: 4.33 AT.
  - afternoon:11: 4.98 AT.
- **Views.** The point is in view in 29 registered afternoon frames. None of them has a box there, either with its centre within 0.5 AT or containing the point (box + 2 px).
- **Answers.** final_r1d answers it only in f0160–f0163, which are the high-resolution views (AT about 45–50 px). In the other 25 frames AT is 6–28 px and it is not answered.
- **Reading.** This is not an unboxed mine of the layout. It is an object (or ground feature) that the annotators never boxed in any view.

## Caveats

- **The instrument uses the targets.** The layout, and every quantity derived from it, comes from the boxes. Use it for accounting only.
- **Unregistered frames (32).** These are the frames whose box set is too small or ambiguous to place:
  - morning f0003 f0004 f0005 f0009 f0010 f0012 f0075;
  - noon f0082 f0083 f0084 f0085 f0090 f0098 f0099 f0110 f0127 f0128 f0129 f0130 f0131;
  - afternoon f0164 f0166 f0167 f0168 f0170 f0178 f0181 f0191 f0192 f0195 f0216 f0217.

  The reason (`fail_nboxes` or an ambiguous RANSAC) is in `out/s1_build.log`. For these frames `box_sites` is all −1, `sites_in_view` is empty and `classify_points` returns −1. Their answers go to category (c) and their misses to the `NO_SITE` pseudo-rows.
- **Sites with few boxes.**
  - Singletons: morning 5, noon 1, afternoon 2.
  - Sites boxed in < 5 frames: morning 13 14 15 16 17 19 20 22 23; noon 18 19 20; afternoon 18 19.
  - A site with one box has an unreliable position (single observation), class and `exp_size`. Singleton AT sites inflate the "all sites" morning visibility cells; `visibility.md` therefore also gives the tables for sites with ≥ 2 and ≥ 5 boxes.
  - The weakest (a) cases are morning:9 at 0.31 AT and noon:20, which has 2 boxes.
- **Mixed classes.** The site class is the majority label. 25 sites carry mixed labels: 101 of 1672 boxes disagree with their site majority, mostly at_metal↔at_plastic (`out/site_table.md`).
- **Tolerance.** A point is "on a site" if the nearest projected site is within 0.5 × `frame_at_size`. This is P's rule, except that P normalised by the frame's box median AT size, whereas here the layout-predicted size is used. The two sizes have a median ratio of 0.98 (IQR 0.91–1.03, extremes 0.73–1.37). Distances in AT therefore differ slightly from E1r's (for example, f0006 site 16: 0.08 here against 0.11 there), but all category counts are identical.
- **Registration accuracy.** The median box residual is 1.71 px and the worst frame's median is 8.3 px (0.22 AT). The transforms are similarities only; per `stats_summary.txt`, a homography fits better (RMS 1.27 px against 2.16 px). Near frame corners at low altitude, prediction errors of about 0.2–0.4 AT are possible.
- **"In view" convention.** "In view" means the predicted centre is inside the frame using pixel edges (−0.5..W−0.5), which is what reproduces 842. A site "in view" can be cut by the border. Use `margin` (for example 0.5 × AT, as in `visibility.tsv`) to require full visibility.
- **Expected size.** The expected size is a site-level median relative to the frame AT size. It does not model per-frame perspective, occlusion or partial cut-off at the border.
- **Map orientation.** Map coordinates are arbitrary up to the orientation P chose (principal axis horizontal, centroid at 0). The units are session-specific AT sizes, which P equates to about 0.3 m. The three sessions' maps are not mutually registered (the mines were re-laid between sessions).
