# Stacked test of the tiny painted strokes (d_eq < 0.2 mm)

Script `reviews/S_scripts/tiny_stack.py`; outputs in `/tmp/revS/tiny/` (`tables.md`, `stack.png`, `patches.pkl`, `summary.pkl`).

**Method.** Strokes from `/tmp/revS/stats/strokes.csv` (recent + prior). Of 469 tiny strokes, 8 were dropped (window off-image) and 3 had no valid control: **458 strokes, 25 women**. Patch ±12 px around the rounded centroid of z = (I − median)/(1.4826·MAD). The median and MAD are **exact**, over a 31×31 window at each patch pixel. Polarity: calcium is already bright, so no flip. On strokes ≥ 1 mm (n = 276) the median z on painted pixels has median 1.38 and is positive in 97.8 %. Controls: 8 positions at 3 mm (rounded px), kept if inside the lab breast mask and ≥ 1.5 mm from any paint (2636 in total). Statistics: z at the centre pixel and max z within radius 1 (5 px). "Diff" is paired (stroke minus the mean of its own controls). SE is across strokes; cl.SE is cluster-robust by woman. frac>p95 = share of strokes whose max1 exceeds the group's control 95th percentile (0.05 under null). Group (c): regions exist only on recent images, so prior strokes get their own row. Group (d) uses `nn_big_edge_px`.

## Point statistics (z units, mean ± SE)

| group | n (women) | n ctrl | centre z stroke | centre z ctrl | diff (SE; cl.SE) | diff/SE | max1 z stroke | max1 z ctrl | diff (SE; cl.SE) | diff/SE | frac>p95 ctrl |
|---|---|---|---|---|---|---|---|---|---|---|---|
| pooled tiny | 458 (25) | 2636 | 0.017 ± 0.041 | 0.024 ± 0.018 | -0.015 (0.046; 0.042) | -0.3 | 0.533 ± 0.044 | 0.600 ± 0.019 | -0.077 (0.047; 0.051) | -1.6 | 0.057 |
| (a) w25+w15+w21 | 229 (3) | 1170 | 0.093 ± 0.061 | 0.012 ± 0.027 | 0.067 (0.069; 0.066) | 1.0 | 0.586 ± 0.069 | 0.588 ± 0.029 | -0.019 (0.075; 0.105) | -0.3 | 0.057 |
| (b) other women | 229 (22) | 1466 | -0.059 ± 0.055 | 0.033 ± 0.025 | -0.096 (0.061; 0.043) | -1.6 | 0.480 ± 0.054 | 0.610 ± 0.025 | -0.136 (0.058; 0.048) | -2.4 | 0.048 |
| (c) recent, inside region | 113 (15) | 442 | 0.136 ± 0.066 | -0.035 ± 0.046 | 0.124 (0.087; 0.032) | 1.4 | 0.578 ± 0.074 | 0.515 ± 0.047 | 0.009 (0.090; 0.053) | 0.1 | 0.035 |
| (c) recent, outside region | 147 (15) | 950 | -0.080 ± 0.079 | 0.025 ± 0.031 | -0.111 (0.087; 0.143) | -1.3 | 0.468 ± 0.088 | 0.593 ± 0.030 | -0.138 (0.095; 0.151) | -1.5 | 0.061 |
| (c) prior (no regions) | 198 (19) | 1244 | 0.021 ± 0.065 | 0.044 ± 0.024 | -0.022 (0.068; 0.035) | -0.3 | 0.556 ± 0.065 | 0.636 ± 0.026 | -0.081 (0.067; 0.039) | -1.2 | 0.066 |
| (d) isolated >10 px | 111 (16) | 752 | 0.124 ± 0.104 | 0.031 ± 0.035 | 0.096 (0.110; 0.123) | 0.9 | 0.760 ± 0.118 | 0.627 ± 0.037 | 0.128 (0.119; 0.161) | 1.1 | 0.117 |
| (d) near <=10 px | 347 (23) | 1884 | -0.017 ± 0.043 | 0.021 ± 0.021 | -0.050 (0.050; 0.041) | -1.0 | 0.461 ± 0.043 | 0.590 ± 0.022 | -0.143 (0.049; 0.044) | -2.9 | 0.035 |
| (e) 1-2 px | 301 (24) | 1754 | -0.027 ± 0.049 | 0.034 ± 0.023 | -0.078 (0.055; 0.042) | -1.4 | 0.487 ± 0.051 | 0.606 ± 0.024 | -0.130 (0.056; 0.048) | -2.3 | 0.053 |
| (e) >=3 px | 157 (18) | 882 | 0.103 ± 0.076 | 0.003 ± 0.030 | 0.106 (0.083; 0.086) | 1.3 | 0.621 ± 0.082 | 0.590 ± 0.032 | 0.024 (0.087; 0.096) | 0.3 | 0.064 |
| sanity 0.2-0.3 mm | 48 (5) | 285 | 1.427 ± 0.357 | -0.009 ± 0.061 | 1.475 (0.361; 0.516) | 4.1 | 2.052 ± 0.361 | 0.571 ± 0.059 | 1.517 (0.358; 0.498) | 4.2 | 0.312 |

## Radial profile of the mean stacked patch (mean z over pixels with rounded radius r)

| group | r0 | r1 | r2 | r3 | r4 | r5 | r6 | r7 | r8 |
|---|---|---|---|---|---|---|---|---|---|
| pooled tiny strokes | 0.017 | 0.008 | -0.014 | 0.002 | 0.054 | 0.132 | 0.203 | 0.253 | 0.281 |
| pooled tiny controls | 0.024 | 0.023 | 0.026 | 0.031 | 0.039 | 0.041 | 0.047 | 0.049 | 0.050 |
| (a) w25+w15+w21 strokes | 0.093 | 0.056 | 0.028 | 0.063 | 0.137 | 0.240 | 0.326 | 0.377 | 0.384 |
| (a) w25+w15+w21 controls | 0.012 | 0.007 | 0.010 | 0.018 | 0.034 | 0.037 | 0.045 | 0.047 | 0.049 |
| (b) other women strokes | -0.059 | -0.040 | -0.056 | -0.059 | -0.029 | 0.023 | 0.080 | 0.128 | 0.178 |
| (b) other women controls | 0.033 | 0.035 | 0.039 | 0.042 | 0.043 | 0.044 | 0.048 | 0.050 | 0.050 |
| (c) recent, inside region strokes | 0.136 | 0.077 | 0.019 | 0.048 | 0.086 | 0.175 | 0.250 | 0.281 | 0.273 |
| (c) recent, inside region controls | -0.035 | -0.022 | -0.000 | 0.004 | 0.015 | 0.029 | 0.042 | 0.046 | 0.047 |
| (c) recent, outside region strokes | -0.080 | -0.046 | -0.064 | -0.036 | 0.040 | 0.145 | 0.241 | 0.324 | 0.379 |
| (c) recent, outside region controls | 0.025 | 0.023 | 0.022 | 0.035 | 0.042 | 0.043 | 0.048 | 0.049 | 0.048 |
| (c) prior (no regions) strokes | 0.021 | 0.008 | 0.004 | 0.003 | 0.047 | 0.097 | 0.147 | 0.183 | 0.213 |
| (c) prior (no regions) controls | 0.044 | 0.038 | 0.039 | 0.037 | 0.045 | 0.044 | 0.047 | 0.049 | 0.052 |
| (d) isolated >10 px strokes | 0.124 | 0.119 | 0.071 | 0.010 | 0.007 | 0.013 | 0.024 | 0.030 | 0.034 |
| (d) isolated >10 px controls | 0.031 | 0.033 | 0.036 | 0.038 | 0.043 | 0.054 | 0.052 | 0.059 | 0.055 |
| (d) near <=10 px strokes | -0.017 | -0.028 | -0.041 | -0.001 | 0.070 | 0.170 | 0.260 | 0.324 | 0.360 |
| (d) near <=10 px controls | 0.021 | 0.018 | 0.022 | 0.028 | 0.037 | 0.036 | 0.044 | 0.045 | 0.047 |
| (e) 1-2 px strokes | -0.027 | -0.019 | -0.031 | -0.014 | 0.042 | 0.116 | 0.183 | 0.237 | 0.274 |
| (e) 1-2 px controls | 0.034 | 0.024 | 0.023 | 0.030 | 0.038 | 0.042 | 0.049 | 0.050 | 0.052 |
| (e) >=3 px strokes | 0.103 | 0.059 | 0.018 | 0.031 | 0.078 | 0.162 | 0.240 | 0.283 | 0.294 |
| (e) >=3 px controls | 0.003 | 0.019 | 0.032 | 0.033 | 0.040 | 0.039 | 0.043 | 0.046 | 0.044 |
| sanity 0.2-0.3 mm strokes | 1.427 | 0.975 | 0.553 | 0.333 | 0.226 | 0.177 | 0.180 | 0.180 | 0.146 |
| sanity 0.2-0.3 mm controls | -0.009 | -0.003 | 0.002 | 0.012 | 0.034 | 0.052 | 0.061 | 0.056 | 0.068 |

## Reading

There is no stacked signal at the tiny strokes. Pooled, the paired centre diff is −0.015 ± 0.046 z (−0.3 SE) and the max1 diff is −0.08 ± 0.05. 5.7 % of strokes exceed the control p95, against 5 % expected. Per stroke the signal is below about 0.08 noise units (95 % upper bound), whereas the same method gives +1.48 ± 0.36 (4.1 SE) for the 0.2–0.3 mm strokes. No subgroup is positive at 2 SE. The largest estimates are inside regions (centre +0.12 ± 0.09) and isolated strokes (max1 +0.13 ± 0.12). Strokes near large ones and 1–2 px strokes come out slightly *below* their controls (max1 −2.9 and −2.3 SE).

## Doubts and notes

- **Montage.** The tiny-stroke mean shows a dark disc in a bright ring. The ring (r ≥ 5 px, z ≈ 0.2–0.4) is neighbouring large calcifications: it is absent in the isolated group. The centre is at control level, not below it. Most tiny strokes sit in the gaps between bigger calcifications. Those neighbours also inflate the window median and MAD, which plausibly explains the slightly negative "near" values.
- **Registration.** The centroid is rounded to a pixel, so an offset of 1–2 px would blur 1–2 px signals. The radius-1 max partly covers this. The sanity strokes peak sharply at the centre, so there is no gross offset.
- **Sample sizes.** The sanity group is small (48 strokes, 5 women; 2.9 cluster SE). Cluster SEs are close to the plain ones, except for (a) and recent-outside.
- **Scope.** The 469 count requires recent and prior images pooled.
