# work/r3/layout: repaired session layouts (analysis instrument)

The layouts are built **from the boxes (targets)**. They are an analysis tool for accounting errors and must never be
used by, or imported into, an operator. This directory repairs the r2 instrument (`work/r2/layout/`, unchanged, read
only) after referee S (REVIEW_S_2.md §3.2, REVIEW_S_2_reply1.md §2).

## What changed against r2

1. **Eight sites removed** (no object under them): morning:13, 14, 15, 17, 19, 20, 23 and noon:19 (ids 113 114 115 117
   119 120 123 219). Sites per session: r2 24 / 21 / 21 → r3 17 / 20 / 21 boxed sites (+ 2 probable morning sites).
2. **Their 11 founding boxes are re-assigned.** 8 are displaced copies of a real neighbouring site: border-cut boxes,
   seven within 7 px of the frame border and one (f0041 box 8) 32 px from a corner. `box_sites` now returns the true
   site:
   - f0041 b9 and f0056 b7 → morning:0;
   - f0040 b9, f0041 b8 and f0042 b9 → morning:2;
   - f0026 b0 → morning:8;
   - f0026 b7 → morning:9;
   - f0144 b8 → noon:12.

   3 are **slips**: f0014 b3, f0044 b2 and f0048 b3. For these `box_sites` returns −1 and `box_flags` returns `'slip'`.
   The statistics of the receiving sites are recomputed: n_boxed for morning:0 goes 36→38, morning:2 44→47, morning:8
   51→52, morning:9 51→52 and noon:12 37→38. rel_size changes by at most 0.015.
3. **Two probable never-boxed morning sites added.** They have kind `'probable_unboxed'`, class `'unknown'`, no boxes
   and `rel_size` NaN:
   - **190** (`morning:90`), at map (5.01, 7.07);
   - **191** (`morning:91`), at map (3.77, 7.44).

   Each position is the mean map coordinate of the final_r2 answers on that place: f0021 f0022 f0023 f0063 f0073, and
   f0026–f0030 f0058. Both places were added after the visual check below.
4. Inventory note (in the pickle's `note`):
   - The field holds 12 AT + 9 AP mines per session.
   - Morning has 12 AT + 5 AP real boxed sites, plus the 2 probable ones.
   - Noon has 20 sites (12 AT + 8 AP by majority box label).
   - Afternoon has 21 sites (11 AT + 10 AP by majority label; referee S counts 12 AT-sized + 9 AP).
   - **Two morning mines and one noon mine of the inventory are unaccounted for.**

## The rule (`repair.py`, target-only, stated before it was applied)

**(i) Removing a site.** A site is removed iff both of these hold:

- it is boxed in **< 5 frames** of its session; and
- **none of its 10 largest views** shows an object.

The terms are defined as follows:

- A *view* is a registered frame of the session with the site's predicted centre in the frame (r2 "in view").
- The *largest* views are those with the largest `frame_at_size`.
- A view *shows an object* if final_r2 (`work/r2/runs/final_r2/full.pkl`) has an object with log-odds L > −2 within
  0.5 frame AT sizes of the predicted centre. The threshold is a share < 0.1 of the 10.

The full per-site table is in `out/repair.txt` and `out/repair_sites.tsv`.

The rule reproduces the referee's eight exactly. All eight have 0/10, and their share over all views is 0–4%. The
other sites boxed in < 5 frames are kept:

| site | views with an object (of 10 largest) |
|---|---|
| morning:16 | 8/10 |
| morning:22 | 6/10 |
| noon:18 | 2/10 (closest to the cut) |
| noon:20 | 3/10 |
| afternoon:18 | 6/10 |
| afternoon:19 | 7/10 |

**(ii) Re-assigning a founding box.** For each box that founded a removed site, find the nearest remaining site,
projected in that frame:

- If that site is within **1.5 frame AT sizes** of the box centre and is **not already boxed in that frame**, the box
  is `'displaced'` and is assigned to that site.
- Otherwise the box is a `'slip'`.

Distances for the displaced copies are 0.70–1.41 AT. For the slips they are 1.85, 3.34 and 3.97 AT, and the nearest
site was already boxed in f0014 and f0044.

**(iii) Adding a never-boxed place.** The two never-boxed morning places are the clusters of `b_no_site` answers in
`work/r2/tables/account_final_r2_answers.tsv`. They are clustered by single linkage at 0.5 AT in map coordinates, as
`work/r2/pipe/offsite_clusters.py` does, and matched by their frame lists from `offsite_final_r2.txt`.

A place is added only if an object is visible in at least 3 of the 4 crops from its lowest-altitude registered views
(visible | thermal side by side, ±2 AT, ticks at ±0.6 AT). The crops are `out/probable_190.png` and
`out/probable_191.png`. Zoomed diagnostics are in `out/*_zoom*.png`. The verdict is recorded in `VISUAL` in
`repair.py` and in the pickle under `L['probable']`.

- **190: 3/4, thermal only.** In f0058, f0059 and f0030 there is a compact warm blob, the brightest in the crop, at
  the same ground point. It sits 0.4–0.5 AT from the answers' mean, at map ≈ (4.87, 7.41).
  - The visible image shows no distinct body there, only frosty straw.
  - In the 4th crop (f0073) the place is at the frame corner and nothing can be seen.
  - The 4th view that is ≥ 0.5 AT inside (f0024) shows the same blob.
- **191: 4/4, visible.** In f0058, f0059, f0030 and f0057 a small pale disc with a dark shadow on its right sits within
  0.3 AT of the centre. There is no thermal object at the place.
- The two places are 1.3 AT apart.

## Regenerate (from the lab root; < 1 min, one process)

```
python3 work/r3/layout/repair.py crops      # crops only (step iii, to look at)
python3 work/r3/layout/repair.py            # -> layouts.pkl, out/repair.txt, out/repair_sites.tsv, out/probable_*.png
python3 work/r3/layout/account.py work/r2/runs/final_r2/dev.npz 0 work/r3/tables/account_final_r2_repaired
python3 work/r3/layout/account.py work/r2/runs/final_r2/dev.npz 0 /tmp/x --no-repair   # = the r2 account
python3 work/r3/layout/mines_in_view.py     # -> work/r3/tables/mines_in_view_repaired.txt
python3 work/r3/layout/visibility.py        # -> work/r3/tables/visibility_repaired.{tsv,md}
```

Modules are loaded by path with importlib; no directory is put on `sys.path`.

## API (`layout_tools.py`; load by path, e.g. `importlib.util.spec_from_file_location`)

The API is the same as r2: `load`, `registered`, `box_sites`, `sites_in_view`, `classify_points`, `to_map`,
`from_map`, `frame_at_size`, `site_info`, `site_label`, `session_sites`, `frames_of_session` and `project`. Site ids
are stable: `100*(session+1) + index`.

New in r3:

- `site_kind(sid)` returns `'boxed'` or `'probable_unboxed'`.
- `classify_points(...)['kind']` gives the kind of the matched site, or `''` if there is none.
- `sites_in_view(fid, margin, kinds=None)` returns dicts that also carry `kind`. Probable sites have `exp_size` NaN.
- `session_sites(sess, kinds=None)`.
- `box_flags(fid)` returns one string per box: `''`, `'displaced'`, `'slip'` or `'unregistered'`.
- `box_sites_r2(fid)` returns the box assignment before the repair.
- `removed_sites()` returns the removed sites with their test values.
- `use_layout(path)` switches the data file. `lt.PKL` is the repaired file and `lt.PKL_R2` is the r2 file, which
  switches the repair off.

## Checks (run 2026-11-28)

| check | result |
|---|---|
| sites per session (r2 → r3) | 24/21/21 → 17/20/21 boxed (+2 probable morning) |
| `registered()` | 185 frames (68/70/47), identical frame list to r2 |
| every box of a registered frame has a site or a slip flag | 1672 boxes: 1661 on a site, 8 displaced (on their true site), 3 slips, 0 other; 91 boxes in the 32 unregistered frames are flagged `unregistered`; exactly 11 boxes changed site vs r2 |
| rule vs referee's eight | identical |
| sites in view (centre anywhere, sd ddof=0) | r2 13.49 sd 5.81, r3 boxed 11.54 sd 4.65, by session 11.8/11.3/11.5: all equal to referee S; at 0.5 AT margin 12.90 → 11.01 (referee 12.9 → 11.0) |
| visibility table | r2 minus the eight reproduces the REVIEW_S_2 §3.2c table cell for cell (471 unboxed). The repaired layout differs by one case: 470 unboxed; AT 12–16 is 303/312 and AT ≥ 16 is 799/802, because the displaced copies now box their true site and rel_size moved |
| held-out law (size+AP) | repaired −0.294/−0.345/−0.245 against constant −0.588/−0.475/−0.610 (referee −0.30/−0.34/−0.24 against −0.59/−0.48/−0.61) |
| r3 account with `--no-repair` | answers tsv identical to `work/r2/tables/account_final_r2_answers.tsv`; per-site misses identical; 91/62/138; 40+22 / 2 / 65 / 9 |

## Results: account of final_r2 (threshold 0), `work/r3/tables/account_final_r2_repaired.*`

**Answers on no box (138).** The split of the 138:

| category | count |
|---|---|
| on boxed-elsewhere sites unboxed in that frame, site boxed in ≥ 5 frames | 40 |
| same, site boxed in < 5 frames | 22 |
| on a probable never-boxed site (morning) | **11** |
| near a site boxed in that frame | 2 |
| on no site | **54** (was 65: morning 26 → 15) |
| frames unregistered | 9 |

None of the 62 answers on unboxed sites was on a removed site.

**Misses (153 = 91 AP + 62 AT, unchanged).** 133 are on sites. 20 are on pseudo-rows: 17 in unregistered frames and
the 3 slip boxes, all three of which are missed. Of the 8 displaced copies, 3 are missed (f0026 ×2, f0042).

The 20 sites with most misses carry 114 of the 153 misses (0.75):

| sites | misses each | site |
|---|---|---|
| 1 | 27 | morning:10 |
| 1 | 15 | noon:15 |
| 1 | 13 | noon:1 |
| 1 | 10 | morning:12 |
| 1 | 7 | morning:6 |
| 2 | 5 | |
| 1 | 4 | |
| 4 | 3 | |
| 8 | 2 | |

The 2-miss sites in this top 20 are picked from 11 tied sites. The top 3 carry 55, the top 5 carry 72 and the top 10
carry 92.
