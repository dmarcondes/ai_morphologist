# R9 fields: the dome (concentricity) at every radius, cache `dome`

Written by `work/r3/stats/dome3_report.py`. Module `work/r3/stats/dome3.py` (`cand` returns (T, names, aux)); built with
`python3 work/r3/lab.py build dome 3 stats="work/r3/stats/dome3.py:cand"`.

## Definition

- D_k(x) = raw concentricity of referee P at radius r_k = 2 * 1.25^k (k = 0..12): share of the disc's variance (three rgb channels summed, rgb
  presmoothed by a Gaussian of 0.7 px) explained by its radial mean profile (rings 1 px wide), noise floor eps = 2 grey levels; values in [0, 1].
  Code copied verbatim from `work/r2/stats/visible2.py` (`concentricity`, `Conv64`), which adapted `reviews/P1_radial.py`; constants are referee P's.
- T = delivered candidate table (`M.candidates`: y, x, r, statistic, band, V, Th) + 13 columns: column 7 + k = max of D_k within max(1, round(r_k/3)) px
  of the candidate (square maximum filter, indexed at the candidate). r_k/3 = the reading tolerance of `peak_table` (registration of a few px). names = [V, Th].
- aux['dome_lists'][k] = values of the local maxima of D_k over the frame ((2h+1)^2 window, h = max(2, round(r_k/2))), strongest first, at most 400
  (P['peak_max']); aux['dome_pos'][k] = their (y, x); aux['dome_seconds'] = time of D. No constant was set on error counts.

## Check against cache base

Columns 0-6 of every frame's table equal those of `work/r3/cache/base.pkl` after sorting rows: yes, exactly (217 frames, 668383 rows; widths of dome tables: [20]).

## Morning metal AT mine, site 110 (morning:10)

Per boxed view: frame AT body radius R = (median sqrt(h w) of the frame's at_* boxes - 4)/2, k* = radius index nearest to R; box value = max of D_k* in box + 2 px;
rank = 1 + number of the frame's list maxima a_k* above it (maxima inside the box itself not counted); rank on no box = same among the maxima > 2 px from every box.
found = ref3 at its threshold. Per view: `work/r3/tables/dome3_site110.tsv`.

| views | n | median rank | rank 1 | rank <= 5 | rank <= 10 | median D |
|---|---|---|---|---|---|---|
| all boxed views | 50 | 2.0 | 19 | 38 | 43 | 0.690 |
| missed by ref3 | 28 | 2.0 | 8 | 19 | 22 | 0.727 |
| found by ref3 | 22 | 1.5 | 11 | 19 | 21 | 0.667 |

Radius indices used (k*: number of views): 4 (r=4.88): 5, 5 (r=6.10): 10, 6 (r=7.63): 9, 7 (r=9.54): 12, 8 (r=11.92): 9, 10 (r=18.63): 4, 11 (r=23.28): 1

| frame | box | size | R | k* | D | rank | rank on no box | found ref3 |
|---|---|---|---|---|---|---|---|---|
| f0001 | 2 | 35.9 | 19.71 | 10 | 0.648 | 1 | 1 | yes |
| f0002 | 2 | 35.5 | 17.73 | 10 | 0.639 | 1 | 1 | yes |
| f0006 | 3 | 34.3 | 19.62 | 10 | 0.607 | 1 | 1 | yes |
| f0016 | 3 | 20.4 | 10.37 | 7 | 0.708 | 1 | 1 | yes |
| f0017 | 2 | 22.4 | 10.37 | 7 | 0.680 | 1 | 1 | yes |
| f0018 | 2 | 22.5 | 11.49 | 8 | 0.601 | 4 | 3 | yes |
| f0019 | 3 | 23.5 | 9.75 | 7 | 0.693 | 1 | 1 | yes |
| f0020 | 8 | 25.0 | 10.75 | 8 | 0.647 | 3 | 1 | yes |
| f0021 | 7 | 24.5 | 11.61 | 8 | 0.657 | 3 | 1 | yes |
| f0023 | 6 | 25.0 | 10.50 | 7 | 0.757 | 1 | 1 | no |
| f0026 | 6 | 24.0 | 9.24 | 7 | 0.703 | 2 | 1 | yes |
| f0030 | 12 | 26.5 | 11.49 | 8 | 0.686 | 2 | 1 | no |
| f0031 | 0 | 26.5 | 11.25 | 8 | 0.645 | 3 | 2 | yes |
| f0032 | 0 | 25.0 | 11.49 | 8 | 0.561 | 1 | 1 | yes |
| f0034 | 3 | 17.5 | 7.25 | 6 | 0.721 | 2 | 2 | no |
| f0035 | 5 | 18.0 | 8.00 | 6 | 0.751 | 2 | 1 | no |
| f0036 | 4 | 17.5 | 8.72 | 7 | 0.632 | 6 | 3 | no |
| f0037 | 5 | 21.0 | 8.87 | 7 | 0.620 | 7 | 4 | no |
| f0038 | 4 | 16.0 | 7.37 | 6 | 0.762 | 1 | 1 | no |
| f0040 | 0 | 18.5 | 8.37 | 6 | 0.707 | 3 | 3 | no |
| f0041 | 0 | 16.0 | 9.00 | 7 | 0.568 | 15 | 13 | no |
| f0042 | 6 | 18.5 | 9.49 | 7 | 0.542 | 18 | 16 | no |
| f0044 | 1 | 15.1 | 6.49 | 5 | 0.613 | 45 | 44 | no |
| f0045 | 5 | 18.5 | 7.60 | 6 | 0.642 | 11 | 9 | no |
| f0046 | 11 | 16.5 | 7.50 | 6 | 0.622 | 15 | 12 | no |
| f0047 | 10 | 17.5 | 7.00 | 6 | 0.668 | 6 | 4 | no |
| f0048 | 12 | 15.9 | 6.25 | 5 | 0.780 | 2 | 2 | no |
| f0049 | 10 | 12.5 | 6.74 | 5 | 0.796 | 1 | 1 | no |
| f0050 | 11 | 12.5 | 4.96 | 4 | 0.850 | 2 | 2 | yes |
| f0051 | 11 | 14.0 | 5.62 | 5 | 0.694 | 12 | 11 | yes |
| f0052 | 9 | 12.5 | 4.71 | 4 | 0.836 | 1 | 1 | yes |
| f0053 | 11 | 12.0 | 4.94 | 4 | 0.785 | 8 | 8 | yes |
| f0054 | 10 | 10.5 | 4.98 | 4 | 0.793 | 3 | 3 | no |
| f0055 | 10 | 14.0 | 4.75 | 4 | 0.845 | 1 | 1 | yes |
| f0056 | 11 | 25.0 | 10.12 | 7 | 0.736 | 3 | 2 | yes |
| f0057 | 0 | 23.0 | 11.23 | 8 | 0.677 | 3 | 2 | no |
| f0058 | 5 | 25.5 | 11.49 | 8 | 0.676 | 2 | 1 | yes |
| f0059 | 10 | 26.5 | 11.92 | 8 | 0.666 | 2 | 1 | no |
| f0061 | 9 | 18.5 | 7.22 | 6 | 0.732 | 2 | 1 | no |
| f0062 | 0 | 18.4 | 7.60 | 6 | 0.751 | 3 | 2 | no |
| f0063 | 6 | 17.0 | 6.75 | 5 | 0.849 | 1 | 1 | no |
| f0064 | 0 | 22.4 | 9.22 | 7 | 0.435 | 134 | 131 | no |
| f0065 | 8 | 21.4 | 8.72 | 7 | 0.613 | 8 | 5 | yes |
| f0066 | 0 | 14.5 | 5.99 | 5 | 0.797 | 1 | 1 | no |
| f0067 | 9 | 16.5 | 6.49 | 5 | 0.795 | 1 | 1 | no |
| f0068 | 0 | 15.5 | 6.22 | 5 | 0.780 | 1 | 1 | no |
| f0069 | 1 | 14.5 | 5.75 | 5 | 0.818 | 2 | 2 | no |
| f0070 | 9 | 18.0 | 6.49 | 5 | 0.798 | 1 | 1 | no |
| f0071 | 3 | 44.0 | 21.50 | 11 | 0.567 | 1 | 1 | yes |
| f0072 | 4 | 41.0 | 19.45 | 10 | 0.630 | 1 | 1 | yes |

Referee P (REVIEW_P_2 section 1): the mine among the frame's five strongest maxima in 26 of 31 missed views (his definition: dome at the frame's AT scale,
maxima with suppression at R; `reviews/P2_scale_fields.py`). Our window h = max(2, round(r_k/2)) is narrower than his, so our lists are denser (more maxima above a given value); his radius is an integer round(rho), ours the grid radius r_k*.

## Timing

D (13 radii, all pixels): during the build (3 processes in parallel) median 6.60 s per frame, mean 6.77, max 12.79; alone in one process (this script, 50 frames): median 3.61 s.

