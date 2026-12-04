# S2/B: is the frame scale discrete, and does that help estimate it without the boxes?

Scripts: `reviews/S2_B_truth.py` (item 1), `reviews/S2_B_truth_lib.py` (1-D k-means helper), `reviews/S2_B_labscale.py` (item 2), `reviews/S2_B_texture.py` (item 3). Outputs: `/tmp/S2/B/` (scale_truth.tsv, scale_hist.png, scale_seq.png, texture_feats.tsv, item1-3.md concatenated below). Truth throughout = layout `lt.frame_at_size` (n = 217; corr with box s_AT on log scale 0.987, n = 214).

## Summary

- **Partly discrete.** The scale sits on plateaus (flight legs at constant height) with steps between them. It is not four clean values. With k = 5, pooled centres are 7.3 / 13.9 / 18.6 / 26.9 / 47.5 px (adjacent ratios 1.91, 1.33, 1.45, 1.77). The robust sd of log2 within groups is 0.08–0.16 for the three upper groups (6–11 %) and 0.11–0.30 for the lower ones. The gap statistic (Tibshirani rule, uniform reference) picks k = 1 pooled and k = 1/3/1 by session, because the plateaus differ between sessions and the levels drift within a run. Silhouette is highest at k = 6 (0.735). The morning is the sharpest session: 12.5 / 15.7 / 19.2 / 26.9 / 50.1 px, within-group sd of log2 0.005–0.12, silhouette 0.84. In the noon session the 5 m level drifts continuously from 41 to 56 px.
- **Geometry.** Taking 50 px = 5 m and 26.9 px = 10 m gives box = 231/H + 3.8 px, i.e. a 0.30 m body with focal 772.5 px plus about 4 px of loose box. That predicts 19.2 px at 15 m and 15.4 px at 20 m, against observed levels of 18.2–19.2 and 14.5–15.7 px. The 12.5 px (morning) and 11.1 px (afternoon) levels imply about 27 m and 32 m. f0190–f0197 (5.8–9.8 px, boxes 7–11 px) imply more than 40 m. So more than four heights occur, unless something else is going on: zoom, or a box/layout scale error in those frames.
- **Sequence.** Consecutive frames almost always share a level. At k = 5 there are 31 runs (median length 5, max 24), and the level changes in only 28 of 214 consecutive pairs (13 %). The median |log2 ratio| between consecutive frames is 0.059.
- **The lab's estimators (stored, nothing re-run).** The stored k_hat values reproduce the lab's claim: the quartile estimator (c7_S) has the right step in 0.46 of 215 frames and is within ±1 step in 0.87; the ML estimator (c7_Sml) scores 0.44 and 0.85. Unsnapped, the share of the 217 frames within ×1.125 of the truth is 0.44 (quartile), 0.51 (ML), 0.47–0.51 (ring Q75) and 0.54–0.55 (outline Q75). The afternoon is worst, with robust sd of ln error 0.22–0.25. Snapped to k = 5 levels learned on the other two sessions, the level is right in 0.76 (quartile), 0.69 (ML), 0.77–0.80 (ring) and 0.82–0.84 (outline) of frames. However, the snapped value lies within ×1.125 of the truth in only 0.51–0.60 of frames, because the truth itself lies within ×1.125 of its nearest level in only 0.70 of frames (oracle bound). With k = 4, level accuracy rises to 0.84–0.89, but those levels are about ×1.6–1.8 apart. **Snapping buys about +0.05 to +0.12 in "within ×1.125", not a solved scale.**
- **Texture cues: do not work across sessions.** The visible features are strongly monotone in scale within noon and afternoon (|Spearman| 0.74–0.94) and weaker in the morning (0.19–0.78). The thermal features are weak (|rho| <= 0.3 except in the afternoon). Leave-one-session-out with an isotonic map and k = 5 levels, every texture feature gets the level right in 0.19–0.33 of frames. Majority-level guessing gets 0.19–0.27. The cause is session offsets: at the 10 m level, the visible ACF half-width is 2.1 / 1.3 / 1.5 px and the maxima density 19.7 / 24.3 / 23.0 per 1000 px. A map fitted in-sample within a session reaches at best 0.64–0.80 level accuracy (visible).
- **Answer spacing d0 works about as well as the lab's estimator, but it is built on answers, i.e. on mines.** The ratio d0/at_size has median (IQR) 3.23 (3.01–3.45) in the morning (n = 74), 3.21 (2.62–3.30) at noon (n = 79) and 3.89 (3.27–4.39) in the afternoon (n = 56). Spearman between d0 and at_size is 0.94 / 0.91 / 0.69. Leave-one-session-out, the k = 5 level is right in 0.73 of 209 frames, and the estimate is within ×1.125 in 0.58 and within ×1.25 in 0.74 (afternoon 0.38 / 0.57).
# Item 1: is the frame scale discrete?

Truth per frame: `lt.frame_at_size` (layout-predicted AT box size, px), n = 217 frames (registered 185); s_AT (median sqrt((h+1)(w+1)) of inner AT boxes) exists in 214 frames. corr(log s_AT, log at_size) = 0.987; median s_AT/at_size = 1.040.

at_size per session (px): morning n=75 min 12.4 median 25.4 max 56.0; noon n=83 min 13.8 median 26.1 max 53.7; afternoon n=59 min 5.8 median 24.9 max 58.2

## 1-D k-means on log2(at_size), pooled (n = 217)

| k | centres (px) | adjacent ratios | W_k | gap (sd) | silhouette | robust sd of log2 within groups | group n |
|---|---|---|---|---|---|---|---|
| 1 | 24.3 |  | 121.259 | 0.495 (0.068) | nan | 0.899 | 217 |
| 2 | 15.0 35.6 | 2.38 | 37.824 | 0.275 (0.057) | 0.614 | 0.319 0.477 | 95 122 |
| 3 | 13.8 24.7 47.5 | 1.79 1.92 | 16.791 | 0.247 (0.065) | 0.625 | 0.345 0.138 0.156 | 73 84 60 |
| 4 | 8.9 16.5 26.9 47.5 | 1.85 1.63 1.77 | 7.368 | 0.484 (0.067) | 0.700 | 0.287 0.266 0.082 0.156 | 15 80 62 60 |
| 5 | 7.3 13.9 18.6 26.9 47.5 | 1.91 1.33 1.45 1.77 | 4.252 | 0.567 (0.050) | 0.706 | 0.299 0.129 0.111 0.082 0.156 | 8 46 41 62 60 |
| 6 | 6.3 11.2 14.9 18.7 26.9 47.5 | 1.77 1.33 1.25 1.44 1.77 | 2.841 | 0.579 (0.050) | 0.735 | 0.058 0.223 0.094 0.109 0.082 0.156 | 5 15 35 40 62 60 |
| 7 | 6.3 11.2 14.9 18.7 26.9 41.5 50.6 | 1.77 1.33 1.25 1.44 1.54 1.22 | 1.788 | 0.708 (0.054) | 0.685 | 0.058 0.223 0.094 0.109 0.082 0.123 0.107 | 5 15 35 40 62 19 41 |
| 8 | 6.3 11.2 14.9 18.7 26.9 39.7 47.4 53.7 | 1.77 1.33 1.25 1.44 1.48 1.19 1.13 | 1.481 | 0.617 (0.053) | 0.684 | 0.058 0.223 0.094 0.109 0.082 0.145 0.057 0.040 | 5 15 35 40 62 12 30 18 |

Gap-statistic choice (smallest k with gap_k >= gap_{k+1} - s_{k+1}): k = 1. Best silhouette: k = 6.

Largest gaps between sorted values (log2 units; between px values): 0.154 (5.9|6.5); 0.422 (6.7|9.0); 0.180 (9.8|11.1); 0.149 (11.2|12.4); 0.085 (13.0|13.8); 0.200 (20.5|23.5); 0.195 (31.4|36.0); 0.093 (39.4|42.0). Median gap between neighbours 0.0048.

### morning (n = 75)

| k | centres (px) | ratios | gap (sd) | silhouette | robust sd log2 | n |
|---|---|---|---|---|---|---|
| 1 | 24.5 |  | -0.019 (0.119) | nan | 0.624 | 75 |
| 2 | 20.5 50.1 | 2.45 | -0.285 (0.100) | 0.678 | 0.537 0.117 | 60 15 |
| 3 | 16.6 26.9 50.1 | 1.62 1.86 | 0.281 (0.127) | 0.738 | 0.374 0.063 0.117 | 34 26 15 |
| 4 | 14.6 19.2 26.9 50.1 | 1.32 1.40 1.86 | 0.628 (0.091) | 0.769 | 0.061 0.036 0.063 0.117 | 18 16 26 15 |
| 5 | 12.5 15.7 19.2 26.9 50.1 | 1.25 1.23 1.40 1.86 | 0.799 (0.089) | 0.837 | 0.005 0.034 0.036 0.063 0.117 | 6 12 16 26 15 |
| 6 | 12.5 15.7 19.2 26.9 46.1 54.0 | 1.25 1.23 1.40 1.71 1.17 | 1.001 (0.098) | 0.800 | 0.005 0.034 0.036 0.063 0.107 0.017 | 6 12 16 26 7 8 |
| 7 | 12.5 15.7 19.2 25.7 27.7 46.1 54.0 | 1.25 1.23 1.33 1.08 1.66 1.17 | 0.995 (0.089) | 0.706 | 0.005 0.034 0.036 0.029 0.035 0.107 0.017 | 6 12 16 10 16 7 8 |

gap choice: k = 1

### noon (n = 83)

| k | centres (px) | ratios | gap (sd) | silhouette | robust sd log2 | n |
|---|---|---|---|---|---|---|
| 1 | 26.7 |  | -0.334 (0.119) | nan | 0.878 | 83 |
| 2 | 18.9 42.1 | 2.23 | -0.208 (0.105) | 0.640 | 0.447 0.208 | 47 36 |
| 3 | 16.5 27.0 45.8 | 1.63 1.70 | 0.370 (0.110) | 0.735 | 0.246 0.157 0.141 | 33 21 29 |
| 4 | 14.5 18.2 27.0 45.8 | 1.25 1.48 1.70 | 0.373 (0.074) | 0.753 | 0.031 0.083 0.157 0.141 | 14 19 21 29 |
| 5 | 14.5 18.2 27.0 41.1 49.0 | 1.25 1.48 1.52 1.19 | 0.407 (0.093) | 0.682 | 0.031 0.083 0.157 0.074 0.078 | 14 19 21 11 18 |
| 6 | 14.5 18.2 25.5 29.2 41.1 49.0 | 1.25 1.40 1.15 1.41 1.19 | 0.384 (0.099) | 0.657 | 0.031 0.083 0.072 0.051 0.074 0.078 | 14 19 12 9 11 18 |
| 7 | 14.5 18.2 25.5 29.2 37.6 44.2 49.9 | 1.25 1.40 1.15 1.29 1.17 1.13 | 0.384 (0.092) | 0.667 | 0.031 0.083 0.072 0.051 0.038 0.072 0.069 | 14 19 12 9 4 11 14 |

gap choice: k = 3

### afternoon (n = 59)

| k | centres (px) | ratios | gap (sd) | silhouette | robust sd log2 | n |
|---|---|---|---|---|---|---|
| 1 | 21.2 |  | -0.022 (0.125) | nan | 1.209 | 59 |
| 2 | 11.5 35.6 | 3.10 | -0.053 (0.107) | 0.634 | 0.549 0.570 | 27 32 |
| 3 | 10.4 24.0 48.1 | 2.31 2.00 | -0.144 (0.114) | 0.647 | 0.486 0.106 0.136 | 22 21 16 |
| 4 | 7.3 13.9 26.3 48.1 | 1.90 1.89 1.83 | 0.071 (0.101) | 0.663 | 0.299 0.432 0.059 0.136 | 8 19 16 16 |
| 5 | 6.3 10.6 16.1 27.2 49.1 | 1.68 1.52 1.69 1.80 | 0.450 (0.069) | 0.740 | 0.058 0.011 0.157 0.059 0.100 | 5 10 13 16 15 |
| 6 | 6.3 10.6 14.4 18.3 27.2 49.1 | 1.68 1.36 1.27 1.49 1.80 | 0.388 (0.124) | 0.775 | 0.058 0.011 0.016 0.044 0.059 0.100 | 5 10 7 6 16 15 |
| 7 | 6.3 10.6 14.4 18.3 26.7 39.2 50.4 | 1.68 1.36 1.27 1.46 1.47 1.29 | 0.519 (0.108) | 0.747 | 0.058 0.011 0.016 0.044 0.051 0.163 0.084 | 5 10 7 6 15 3 13 |

gap choice: k = 1

## Geometry (HFOV 45 deg over 640 px: focal 772.5 px; px per metre = 772.5/H)

| H (m) | body 0.23 m | 0.30 m | 0.33 m | 0.30 m + 4 px box |
|---|---|---|---|---|
| 5 | 35.5 | 46.4 | 51.0 | 50.4 |
| 10 | 17.8 | 23.2 | 25.5 | 27.2 |
| 15 | 11.8 | 15.5 | 17.0 | 19.5 |
| 20 | 8.9 | 11.6 | 12.7 | 15.6 |

Implied height of the k=5 pooled centres, H = D*f/(s - m) for body D and box margin m:

| centre (px) | D=0.23,m=0 | D=0.30,m=0 | D=0.33,m=0 | D=0.23,m=4 | D=0.30,m=4 | D=0.33,m=4 |
|---|---|---|---|---|---|---|
| 7.3 | 24.3 | 31.7 | 34.9 | 53.6 | 70.0 | 77.0 |
| 13.9 | 12.7 | 16.6 | 18.3 | 17.9 | 23.3 | 25.6 |
| 18.6 | 9.5 | 12.5 | 13.7 | 12.2 | 15.9 | 17.4 |
| 26.9 | 6.6 | 8.6 | 9.5 | 7.8 | 10.1 | 11.1 |
| 47.5 | 3.7 | 4.9 | 5.4 | 4.1 | 5.3 | 5.9 |

Runs along frame index at k=4 levels (within sessions): 25 runs, lengths median 6, mean 8.7, max 24; distribution {np.int64(1): np.int64(4), np.int64(2): np.int64(1), np.int64(5): np.int64(7), np.int64(6): np.int64(2), np.int64(10): np.int64(6), np.int64(15): np.int64(1), np.int64(20): np.int64(1), np.int64(22): np.int64(1), np.int64(23): np.int64(1), np.int64(24): np.int64(1)}; level changes between consecutive frames: 22 of 214 pairs (0.10).

Runs along frame index at k=5 levels (within sessions): 31 runs, lengths median 5, mean 7.0, max 24; distribution {np.int64(1): np.int64(5), np.int64(5): np.int64(13), np.int64(6): np.int64(2), np.int64(8): np.int64(2), np.int64(9): np.int64(1), np.int64(10): np.int64(4), np.int64(13): np.int64(2), np.int64(20): np.int64(1), np.int64(24): np.int64(1)}; level changes between consecutive frames: 28 of 214 pairs (0.13).

Runs along frame index at k=6 levels (within sessions): 33 runs, lengths median 5, mean 6.6, max 24; distribution {np.int64(1): np.int64(6), np.int64(5): np.int64(15), np.int64(6): np.int64(2), np.int64(8): np.int64(1), np.int64(10): np.int64(6), np.int64(12): np.int64(1), np.int64(20): np.int64(1), np.int64(24): np.int64(1)}; level changes between consecutive frames: 30 of 214 pairs (0.14).

|log2 ratio| of at_size between consecutive frames (n = 214 pairs): median 0.059, share < 0.05: 0.47, share > 0.3: 0.14.

Level sequence (k=5 labels, 0=smallest) by session:

- morning: `444444444432333333333333333333332222222222111111111111133333222221111144444`
- noon: `44444444444444444444444433333333332333333222222222222211111111133333222221111144444`
- afternoon: `44444144444433333333332111111110000000033333222221111144444`
# Item 2: the lab's per-frame scale estimates

Stored per-frame estimates were found, nothing was re-run: `work/r2/runs/c7_S/fit.pkl` (res[f]["khat"], quartile of ring-radius index of answered objects of the first fit c7_P), `work/r2/runs/c7_Sml/fit.pkl` (ML k_hat of sizelaw_ml.py), and the continuous estimates in `work/r2/tables/outline_scale_{c4_P,out_VC}.tsv` (Q75 diameter + 4 px, ring or outline). k_hat is converted to an AT box size by inverting the lab's k_true: size = 4*1.25^k + 4. Truth = layout `frame_at_size`.

Check of the lab's claim (k_hat - k_true with the lab's own k_true):

| estimator | n | exact | +-1 step |
|---|---|---|---|
| quartile k_hat (c7_S) | 215 | 0.460 | 0.874 |
| ML k_hat (c7_Sml) | 215 | 0.437 | 0.851 |

## (i) error e = ln(estimate / at_size) by session

| estimator | session | n | median e | IQR e | robust sd e | share |e|<=ln1.125 | share |e|<=ln1.25 |
|---|---|---|---|---|---|---|---|---|
| quartile k_hat (c7_S) | morning | 75 | -0.018 | -0.166..+0.104 | 0.213 | 0.41 | 0.89 |
| quartile k_hat (c7_S) | noon | 83 | +0.006 | -0.107..+0.142 | 0.182 | 0.48 | 0.69 |
| quartile k_hat (c7_S) | afternoon | 59 | +0.052 | -0.094..+0.247 | 0.244 | 0.42 | 0.66 |
| quartile k_hat (c7_S) | all | 217 | +0.011 | -0.125..+0.187 | 0.212 | 0.44 | 0.75 |
| ML k_hat (c7_Sml) | morning | 75 | +0.007 | -0.172..+0.048 | 0.145 | 0.55 | 0.76 |
| ML k_hat (c7_Sml) | noon | 83 | -0.006 | -0.231..+0.096 | 0.173 | 0.51 | 0.67 |
| ML k_hat (c7_Sml) | afternoon | 59 | +0.041 | -0.139..+0.124 | 0.251 | 0.47 | 0.58 |
| ML k_hat (c7_Sml) | all | 217 | +0.013 | -0.193..+0.095 | 0.165 | 0.51 | 0.68 |
| s_hat_ring (c4_P) | morning | 75 | -0.010 | -0.131..+0.108 | 0.177 | 0.47 | 0.88 |
| s_hat_ring (c4_P) | noon | 83 | +0.006 | -0.102..+0.127 | 0.171 | 0.51 | 0.75 |
| s_hat_ring (c4_P) | afternoon | 59 | +0.061 | -0.049..+0.254 | 0.224 | 0.44 | 0.68 |
| s_hat_ring (c4_P) | all | 217 | +0.015 | -0.109..+0.152 | 0.195 | 0.47 | 0.77 |
| s_hat_outline (c4_P) | morning | 75 | +0.011 | -0.068..+0.112 | 0.134 | 0.61 | 0.91 |
| s_hat_outline (c4_P) | noon | 83 | +0.010 | -0.077..+0.136 | 0.152 | 0.52 | 0.88 |
| s_hat_outline (c4_P) | afternoon | 59 | +0.029 | -0.055..+0.181 | 0.175 | 0.49 | 0.78 |
| s_hat_outline (c4_P) | all | 217 | +0.015 | -0.068..+0.137 | 0.157 | 0.54 | 0.86 |
| s_hat_ring (out_VC) | morning | 75 | +0.003 | -0.101..+0.114 | 0.158 | 0.55 | 0.89 |
| s_hat_ring (out_VC) | noon | 83 | -0.006 | -0.101..+0.122 | 0.166 | 0.52 | 0.77 |
| s_hat_ring (out_VC) | afternoon | 58 | +0.049 | -0.052..+0.215 | 0.228 | 0.47 | 0.71 |
| s_hat_ring (out_VC) | all | 216 | +0.014 | -0.089..+0.145 | 0.175 | 0.51 | 0.80 |
| s_hat_outline (out_VC) | morning | 75 | +0.008 | -0.063..+0.113 | 0.123 | 0.63 | 0.91 |
| s_hat_outline (out_VC) | noon | 83 | +0.012 | -0.081..+0.136 | 0.155 | 0.52 | 0.88 |
| s_hat_outline (out_VC) | afternoon | 58 | +0.038 | -0.062..+0.154 | 0.172 | 0.50 | 0.78 |
| s_hat_outline (out_VC) | all | 216 | +0.012 | -0.065..+0.134 | 0.149 | 0.55 | 0.86 |

## (ii) snapping to discrete levels learned on the two other sessions

Levels: optimal 1-D k-means of log2(at_size) on the two other sessions; the held-out frame's true level is the level nearest its own at_size; snapped = level nearest the estimate (also a bias-corrected variant: the estimate divided by its median ratio estimate/truth on the two other sessions). "unsnapped" = |ln(est/truth)| <= ln 1.125. Also the (oracle) share of frames whose truth lies within ln 1.125 of its nearest level, which bounds what snapping can mean.


### k = 4

| estimator | session | n | levels (px) | snapped = true level | snapped, bias-corrected | unsnapped within 1.125 | snapped value within 1.125 of truth | truth within 1.125 of its level |
|---|---|---|---|---|---|---|---|---|
| quartile k_hat (c7_S) | morning | 75 | 8.9 16.4 26.9 46.6 | 0.93 | 0.93 | 0.41 | 0.60 | 0.61 |
| quartile k_hat (c7_S) | noon | 83 | 9.7 17.0 27.0 49.6 | 0.77 | 0.77 | 0.48 | 0.52 | 0.66 |
| quartile k_hat (c7_S) | afternoon | 59 | 14.6 18.7 27.0 47.3 | 0.83 | 0.83 | 0.42 | 0.56 | 0.66 |
| quartile k_hat (c7_S) | **all** | 217 | | 0.84 | 0.84 | 0.44 | 0.56 | 0.65 |
| ML k_hat (c7_Sml) | morning | 75 | 8.9 16.4 26.9 46.6 | 0.81 | 0.81 | 0.55 | 0.53 | 0.61 |
| ML k_hat (c7_Sml) | noon | 83 | 9.7 17.0 27.0 49.6 | 0.72 | 0.72 | 0.51 | 0.49 | 0.66 |
| ML k_hat (c7_Sml) | afternoon | 59 | 14.6 18.7 27.0 47.3 | 0.75 | 0.75 | 0.47 | 0.47 | 0.66 |
| ML k_hat (c7_Sml) | **all** | 217 | | 0.76 | 0.76 | 0.51 | 0.50 | 0.65 |
| s_hat_ring (c4_P) | morning | 75 | 8.9 16.4 26.9 46.6 | 0.95 | 0.95 | 0.47 | 0.60 | 0.61 |
| s_hat_ring (c4_P) | noon | 83 | 9.7 17.0 27.0 49.6 | 0.77 | 0.77 | 0.51 | 0.51 | 0.66 |
| s_hat_ring (c4_P) | afternoon | 59 | 14.6 18.7 27.0 47.3 | 0.80 | 0.80 | 0.44 | 0.54 | 0.66 |
| s_hat_ring (c4_P) | **all** | 217 | | 0.84 | 0.84 | 0.47 | 0.55 | 0.65 |
| s_hat_outline (c4_P) | morning | 75 | 8.9 16.4 26.9 46.6 | 0.91 | 0.92 | 0.61 | 0.59 | 0.61 |
| s_hat_outline (c4_P) | noon | 83 | 9.7 17.0 27.0 49.6 | 0.90 | 0.89 | 0.52 | 0.60 | 0.66 |
| s_hat_outline (c4_P) | afternoon | 59 | 14.6 18.7 27.0 47.3 | 0.85 | 0.86 | 0.49 | 0.58 | 0.66 |
| s_hat_outline (c4_P) | **all** | 217 | | 0.89 | 0.89 | 0.54 | 0.59 | 0.65 |
| s_hat_ring (out_VC) | morning | 75 | 8.9 16.4 26.9 46.6 | 0.93 | 0.95 | 0.55 | 0.60 | 0.61 |
| s_hat_ring (out_VC) | noon | 83 | 9.7 17.0 27.0 49.6 | 0.81 | 0.80 | 0.52 | 0.53 | 0.66 |
| s_hat_ring (out_VC) | afternoon | 58 | 14.6 18.7 27.0 47.3 | 0.78 | 0.78 | 0.47 | 0.53 | 0.67 |
| s_hat_ring (out_VC) | **all** | 216 | | 0.84 | 0.84 | 0.51 | 0.56 | 0.65 |
| s_hat_outline (out_VC) | morning | 75 | 8.9 16.4 26.9 46.6 | 0.92 | 0.93 | 0.63 | 0.59 | 0.61 |
| s_hat_outline (out_VC) | noon | 83 | 9.7 17.0 27.0 49.6 | 0.89 | 0.90 | 0.52 | 0.59 | 0.66 |
| s_hat_outline (out_VC) | afternoon | 58 | 14.6 18.7 27.0 47.3 | 0.86 | 0.86 | 0.50 | 0.60 | 0.67 |
| s_hat_outline (out_VC) | **all** | 216 | | 0.89 | 0.90 | 0.55 | 0.59 | 0.65 |

### k = 5

| estimator | session | n | levels (px) | snapped = true level | snapped, bias-corrected | unsnapped within 1.125 | snapped value within 1.125 of truth | truth within 1.125 of its level |
|---|---|---|---|---|---|---|---|---|
| quartile k_hat (c7_S) | morning | 75 | 7.3 13.6 18.2 26.9 46.6 | 0.83 | 0.84 | 0.41 | 0.64 | 0.73 |
| quartile k_hat (c7_S) | noon | 83 | 6.3 11.4 17.2 27.0 49.6 | 0.71 | 0.71 | 0.48 | 0.49 | 0.66 |
| quartile k_hat (c7_S) | afternoon | 59 | 14.6 18.7 27.0 41.7 50.4 | 0.73 | 0.73 | 0.42 | 0.47 | 0.71 |
| quartile k_hat (c7_S) | **all** | 217 | | 0.76 | 0.76 | 0.44 | 0.54 | 0.70 |
| ML k_hat (c7_Sml) | morning | 75 | 7.3 13.6 18.2 26.9 46.6 | 0.67 | 0.67 | 0.55 | 0.57 | 0.73 |
| ML k_hat (c7_Sml) | noon | 83 | 6.3 11.4 17.2 27.0 49.6 | 0.70 | 0.70 | 0.51 | 0.49 | 0.66 |
| ML k_hat (c7_Sml) | afternoon | 59 | 14.6 18.7 27.0 41.7 50.4 | 0.71 | 0.71 | 0.47 | 0.46 | 0.71 |
| ML k_hat (c7_Sml) | **all** | 217 | | 0.69 | 0.69 | 0.51 | 0.51 | 0.70 |
| s_hat_ring (c4_P) | morning | 75 | 7.3 13.6 18.2 26.9 46.6 | 0.85 | 0.87 | 0.47 | 0.68 | 0.73 |
| s_hat_ring (c4_P) | noon | 83 | 6.3 11.4 17.2 27.0 49.6 | 0.73 | 0.73 | 0.51 | 0.49 | 0.66 |
| s_hat_ring (c4_P) | afternoon | 59 | 14.6 18.7 27.0 41.7 50.4 | 0.71 | 0.71 | 0.44 | 0.47 | 0.71 |
| s_hat_ring (c4_P) | **all** | 217 | | 0.77 | 0.77 | 0.47 | 0.55 | 0.70 |
| s_hat_outline (c4_P) | morning | 75 | 7.3 13.6 18.2 26.9 46.6 | 0.84 | 0.84 | 0.61 | 0.65 | 0.73 |
| s_hat_outline (c4_P) | noon | 83 | 6.3 11.4 17.2 27.0 49.6 | 0.87 | 0.86 | 0.52 | 0.59 | 0.66 |
| s_hat_outline (c4_P) | afternoon | 59 | 14.6 18.7 27.0 41.7 50.4 | 0.75 | 0.76 | 0.49 | 0.49 | 0.71 |
| s_hat_outline (c4_P) | **all** | 217 | | 0.82 | 0.82 | 0.54 | 0.59 | 0.70 |
| s_hat_ring (out_VC) | morning | 75 | 7.3 13.6 18.2 26.9 46.6 | 0.87 | 0.87 | 0.55 | 0.68 | 0.73 |
| s_hat_ring (out_VC) | noon | 83 | 6.3 11.4 17.2 27.0 49.6 | 0.77 | 0.76 | 0.52 | 0.52 | 0.66 |
| s_hat_ring (out_VC) | afternoon | 58 | 14.6 18.7 27.0 41.7 50.4 | 0.74 | 0.74 | 0.47 | 0.50 | 0.72 |
| s_hat_ring (out_VC) | **all** | 216 | | 0.80 | 0.79 | 0.51 | 0.57 | 0.70 |
| s_hat_outline (out_VC) | morning | 75 | 7.3 13.6 18.2 26.9 46.6 | 0.85 | 0.87 | 0.63 | 0.67 | 0.73 |
| s_hat_outline (out_VC) | noon | 83 | 6.3 11.4 17.2 27.0 49.6 | 0.86 | 0.87 | 0.52 | 0.58 | 0.66 |
| s_hat_outline (out_VC) | afternoon | 58 | 14.6 18.7 27.0 41.7 50.4 | 0.79 | 0.78 | 0.50 | 0.53 | 0.72 |
| s_hat_outline (out_VC) | **all** | 216 | | 0.84 | 0.84 | 0.55 | 0.60 | 0.70 |

### k = 6

| estimator | session | n | levels (px) | snapped = true level | snapped, bias-corrected | unsnapped within 1.125 | snapped value within 1.125 of truth | truth within 1.125 of its level |
|---|---|---|---|---|---|---|---|---|
| quartile k_hat (c7_S) | morning | 75 | 6.3 10.6 14.5 18.2 26.9 46.6 | 0.77 | 0.77 | 0.41 | 0.59 | 0.81 |
| quartile k_hat (c7_S) | noon | 83 | 6.3 11.3 15.2 19.0 27.0 49.6 | 0.64 | 0.64 | 0.48 | 0.55 | 0.86 |
| quartile k_hat (c7_S) | afternoon | 59 | 12.9 15.2 18.7 27.0 41.7 50.4 | 0.68 | 0.68 | 0.42 | 0.47 | 0.71 |
| quartile k_hat (c7_S) | **all** | 217 | | 0.70 | 0.70 | 0.44 | 0.54 | 0.80 |
| ML k_hat (c7_Sml) | morning | 75 | 6.3 10.6 14.5 18.2 26.9 46.6 | 0.72 | 0.72 | 0.55 | 0.63 | 0.81 |
| ML k_hat (c7_Sml) | noon | 83 | 6.3 11.3 15.2 19.0 27.0 49.6 | 0.63 | 0.63 | 0.51 | 0.58 | 0.86 |
| ML k_hat (c7_Sml) | afternoon | 59 | 12.9 15.2 18.7 27.0 41.7 50.4 | 0.63 | 0.63 | 0.47 | 0.46 | 0.71 |
| ML k_hat (c7_Sml) | **all** | 217 | | 0.66 | 0.66 | 0.51 | 0.56 | 0.80 |
| s_hat_ring (c4_P) | morning | 75 | 6.3 10.6 14.5 18.2 26.9 46.6 | 0.80 | 0.80 | 0.47 | 0.63 | 0.81 |
| s_hat_ring (c4_P) | noon | 83 | 6.3 11.3 15.2 19.0 27.0 49.6 | 0.70 | 0.70 | 0.51 | 0.60 | 0.86 |
| s_hat_ring (c4_P) | afternoon | 59 | 12.9 15.2 18.7 27.0 41.7 50.4 | 0.64 | 0.64 | 0.44 | 0.47 | 0.71 |
| s_hat_ring (c4_P) | **all** | 217 | | 0.72 | 0.72 | 0.47 | 0.58 | 0.80 |
| s_hat_outline (c4_P) | morning | 75 | 6.3 10.6 14.5 18.2 26.9 46.6 | 0.77 | 0.77 | 0.61 | 0.59 | 0.81 |
| s_hat_outline (c4_P) | noon | 83 | 6.3 11.3 15.2 19.0 27.0 49.6 | 0.81 | 0.78 | 0.52 | 0.69 | 0.86 |
| s_hat_outline (c4_P) | afternoon | 59 | 12.9 15.2 18.7 27.0 41.7 50.4 | 0.68 | 0.71 | 0.49 | 0.51 | 0.71 |
| s_hat_outline (c4_P) | **all** | 217 | | 0.76 | 0.76 | 0.54 | 0.60 | 0.80 |
| s_hat_ring (out_VC) | morning | 75 | 6.3 10.6 14.5 18.2 26.9 46.6 | 0.81 | 0.81 | 0.55 | 0.63 | 0.81 |
| s_hat_ring (out_VC) | noon | 83 | 6.3 11.3 15.2 19.0 27.0 49.6 | 0.72 | 0.71 | 0.52 | 0.63 | 0.86 |
| s_hat_ring (out_VC) | afternoon | 58 | 12.9 15.2 18.7 27.0 41.7 50.4 | 0.69 | 0.69 | 0.47 | 0.50 | 0.72 |
| s_hat_ring (out_VC) | **all** | 216 | | 0.75 | 0.74 | 0.51 | 0.59 | 0.81 |
| s_hat_outline (out_VC) | morning | 75 | 6.3 10.6 14.5 18.2 26.9 46.6 | 0.79 | 0.80 | 0.63 | 0.60 | 0.81 |
| s_hat_outline (out_VC) | noon | 83 | 6.3 11.3 15.2 19.0 27.0 49.6 | 0.80 | 0.80 | 0.52 | 0.67 | 0.86 |
| s_hat_outline (out_VC) | afternoon | 58 | 12.9 15.2 18.7 27.0 41.7 50.4 | 0.69 | 0.72 | 0.50 | 0.53 | 0.72 |
| s_hat_outline (out_VC) | **all** | 216 | | 0.76 | 0.78 | 0.55 | 0.61 | 0.81 |

### k = 7

| estimator | session | n | levels (px) | snapped = true level | snapped, bias-corrected | unsnapped within 1.125 | snapped value within 1.125 of truth | truth within 1.125 of its level |
|---|---|---|---|---|---|---|---|---|
| quartile k_hat (c7_S) | morning | 75 | 6.3 10.6 14.5 18.2 26.9 41.2 49.9 | 0.63 | 0.63 | 0.41 | 0.57 | 0.92 |
| quartile k_hat (c7_S) | noon | 83 | 6.3 11.3 15.2 19.0 26.9 42.3 51.7 | 0.63 | 0.57 | 0.48 | 0.61 | 0.96 |
| quartile k_hat (c7_S) | afternoon | 59 | 12.9 15.2 18.7 25.5 28.2 41.7 50.4 | 0.59 | 0.59 | 0.42 | 0.46 | 0.71 |
| quartile k_hat (c7_S) | **all** | 217 | | 0.62 | 0.59 | 0.44 | 0.56 | 0.88 |
| ML k_hat (c7_Sml) | morning | 75 | 6.3 10.6 14.5 18.2 26.9 41.2 49.9 | 0.71 | 0.68 | 0.55 | 0.65 | 0.92 |
| ML k_hat (c7_Sml) | noon | 83 | 6.3 11.3 15.2 19.0 26.9 42.3 51.7 | 0.71 | 0.59 | 0.51 | 0.71 | 0.96 |
| ML k_hat (c7_Sml) | afternoon | 59 | 12.9 15.2 18.7 25.5 28.2 41.7 50.4 | 0.49 | 0.49 | 0.47 | 0.42 | 0.71 |
| ML k_hat (c7_Sml) | **all** | 217 | | 0.65 | 0.59 | 0.51 | 0.61 | 0.88 |
| s_hat_ring (c4_P) | morning | 75 | 6.3 10.6 14.5 18.2 26.9 41.2 49.9 | 0.68 | 0.67 | 0.47 | 0.63 | 0.92 |
| s_hat_ring (c4_P) | noon | 83 | 6.3 11.3 15.2 19.0 26.9 42.3 51.7 | 0.72 | 0.65 | 0.51 | 0.70 | 0.96 |
| s_hat_ring (c4_P) | afternoon | 59 | 12.9 15.2 18.7 25.5 28.2 41.7 50.4 | 0.54 | 0.54 | 0.44 | 0.46 | 0.71 |
| s_hat_ring (c4_P) | **all** | 217 | | 0.66 | 0.63 | 0.47 | 0.61 | 0.88 |
| s_hat_outline (c4_P) | morning | 75 | 6.3 10.6 14.5 18.2 26.9 41.2 49.9 | 0.69 | 0.67 | 0.61 | 0.64 | 0.92 |
| s_hat_outline (c4_P) | noon | 83 | 6.3 11.3 15.2 19.0 26.9 42.3 51.7 | 0.77 | 0.73 | 0.52 | 0.75 | 0.96 |
| s_hat_outline (c4_P) | afternoon | 59 | 12.9 15.2 18.7 25.5 28.2 41.7 50.4 | 0.64 | 0.66 | 0.49 | 0.49 | 0.71 |
| s_hat_outline (c4_P) | **all** | 217 | | 0.71 | 0.69 | 0.54 | 0.64 | 0.88 |
| s_hat_ring (out_VC) | morning | 75 | 6.3 10.6 14.5 18.2 26.9 41.2 49.9 | 0.69 | 0.67 | 0.55 | 0.63 | 0.92 |
| s_hat_ring (out_VC) | noon | 83 | 6.3 11.3 15.2 19.0 26.9 42.3 51.7 | 0.71 | 0.66 | 0.52 | 0.69 | 0.96 |
| s_hat_ring (out_VC) | afternoon | 58 | 12.9 15.2 18.7 25.5 28.2 41.7 50.4 | 0.59 | 0.59 | 0.47 | 0.47 | 0.72 |
| s_hat_ring (out_VC) | **all** | 216 | | 0.67 | 0.64 | 0.51 | 0.61 | 0.88 |
| s_hat_outline (out_VC) | morning | 75 | 6.3 10.6 14.5 18.2 26.9 41.2 49.9 | 0.75 | 0.72 | 0.63 | 0.68 | 0.92 |
| s_hat_outline (out_VC) | noon | 83 | 6.3 11.3 15.2 19.0 26.9 42.3 51.7 | 0.76 | 0.73 | 0.52 | 0.73 | 0.96 |
| s_hat_outline (out_VC) | afternoon | 58 | 12.9 15.2 18.7 25.5 28.2 41.7 50.4 | 0.62 | 0.64 | 0.50 | 0.50 | 0.72 |
| s_hat_outline (out_VC) | **all** | 216 | | 0.72 | 0.70 | 0.55 | 0.65 | 0.88 |
# Item 3: height cues that need no mines

Features per frame (n = 217): visible luminance Y = 0.299R+0.587G+0.114B; thermal scalar = channel mean if the lwir is grey (0 frames), else R+G+B*clip((G-160)/60,0,1) (217 frames). PSD: Hann-windowed periodogram; centroid = power-weighted mean radial frequency over 0.02-0.25 cyc/px; slope = LS slope of log mean power vs log f in 15 log bins over the same band. ACF half-width = radial lag where the (zero-padded, radially averaged) autocorrelation falls to 0.5 (px). Maxima density = strict 3x3 local maxima of the sigma=1 px Gaussian-smoothed image per 1000 px. d0 = median nearest-neighbour distance among organiser round-2 answers with score >= 0 (frames with >= 2 answers).

## Spearman correlation with log at_size

| feature | morning (n) | noon (n) | afternoon (n) | pooled (n) |
|---|---|---|---|---|
| vis_psd_centroid | +0.53 (75) | +0.90 (83) | +0.82 (59) | +0.53 (217) |
| vis_psd_slope | +0.19 (75) | +0.84 (83) | +0.74 (59) | +0.45 (217) |
| vis_acf_halfwidth | -0.30 (75) | -0.94 (83) | -0.86 (59) | -0.56 (217) |
| vis_maxima_density | +0.78 (75) | +0.91 (83) | +0.79 (59) | +0.57 (217) |
| th_psd_centroid | -0.16 (75) | -0.08 (83) | -0.68 (59) | -0.20 (217) |
| th_psd_slope | -0.23 (75) | -0.17 (83) | -0.70 (59) | -0.27 (217) |
| th_acf_halfwidth | +0.58 (75) | +0.59 (83) | +0.28 (59) | +0.24 (217) |
| th_maxima_density | +0.20 (75) | -0.18 (83) | -0.65 (59) | -0.12 (217) |
| d0_answers | +0.94 (74) | +0.91 (79) | +0.69 (56) | +0.84 (209) |

## Leave-one-session-out: isotonic map (fitted on the two other sessions) then snapped to K = 4 levels of the two other sessions

Cells: level accuracy / share of unsnapped predictions within x1.125 of truth; "majority" = always predict the most frequent training level.

| feature | morning | noon | afternoon | all |
|---|---|---|---|---|
| vis_psd_centroid | 0.01 / 0.00 (n=75) | 0.41 / 0.16 (n=83) | 0.32 / 0.24 (n=59) | 0.25 / 0.12 (n=217) |
| vis_psd_slope | 0.31 / 0.08 (n=75) | 0.40 / 0.24 (n=83) | 0.46 / 0.31 (n=59) | 0.38 / 0.20 (n=217) |
| vis_acf_halfwidth | 0.31 / 0.04 (n=75) | 0.35 / 0.29 (n=83) | 0.39 / 0.10 (n=59) | 0.35 / 0.15 (n=217) |
| vis_maxima_density | 0.01 / 0.00 (n=75) | 0.37 / 0.31 (n=83) | 0.44 / 0.24 (n=59) | 0.27 / 0.18 (n=217) |
| th_psd_centroid | 0.35 / 0.09 (n=75) | 0.40 / 0.14 (n=83) | 0.25 / 0.10 (n=59) | 0.34 / 0.12 (n=217) |
| th_psd_slope | 0.36 / 0.03 (n=75) | 0.37 / 0.11 (n=83) | 0.25 / 0.19 (n=59) | 0.34 / 0.10 (n=217) |
| th_acf_halfwidth | 0.35 / 0.33 (n=75) | 0.07 / 0.05 (n=83) | 0.25 / 0.22 (n=59) | 0.22 / 0.19 (n=217) |
| th_maxima_density | 0.36 / 0.20 (n=75) | 0.41 / 0.12 (n=83) | 0.25 / 0.17 (n=59) | 0.35 / 0.16 (n=217) |
| d0_answers | 0.85 / 0.51 (n=74) | 0.62 / 0.46 (n=79) | 0.77 / 0.54 (n=56) | 0.74 / 0.50 (n=209) |
| majority level | 0.46 | 0.27 | 0.27 | |

## Leave-one-session-out: isotonic map (fitted on the two other sessions) then snapped to K = 5 levels of the two other sessions

Cells: level accuracy / share of unsnapped predictions within x1.125 of truth; "majority" = always predict the most frequent training level.

| feature | morning | noon | afternoon | all |
|---|---|---|---|---|
| vis_psd_centroid | 0.08 / 0.00 (n=75) | 0.41 / 0.16 (n=83) | 0.31 / 0.24 (n=59) | 0.27 / 0.12 (n=217) |
| vis_psd_slope | 0.17 / 0.08 (n=75) | 0.40 / 0.24 (n=83) | 0.36 / 0.31 (n=59) | 0.31 / 0.20 (n=217) |
| vis_acf_halfwidth | 0.16 / 0.04 (n=75) | 0.35 / 0.29 (n=83) | 0.34 / 0.10 (n=59) | 0.28 / 0.15 (n=217) |
| vis_maxima_density | 0.03 / 0.00 (n=75) | 0.37 / 0.31 (n=83) | 0.44 / 0.24 (n=59) | 0.27 / 0.18 (n=217) |
| th_psd_centroid | 0.35 / 0.09 (n=75) | 0.37 / 0.14 (n=83) | 0.25 / 0.10 (n=59) | 0.33 / 0.12 (n=217) |
| th_psd_slope | 0.35 / 0.03 (n=75) | 0.35 / 0.11 (n=83) | 0.22 / 0.19 (n=59) | 0.31 / 0.10 (n=217) |
| th_acf_halfwidth | 0.35 / 0.33 (n=75) | 0.01 / 0.05 (n=83) | 0.25 / 0.22 (n=59) | 0.19 / 0.19 (n=217) |
| th_maxima_density | 0.35 / 0.20 (n=75) | 0.39 / 0.12 (n=83) | 0.25 / 0.17 (n=59) | 0.34 / 0.16 (n=217) |
| d0_answers | 0.84 / 0.51 (n=74) | 0.65 / 0.46 (n=79) | 0.70 / 0.54 (n=56) | 0.73 / 0.50 (n=209) |
| majority level | 0.19 | 0.27 | 0.27 | |

## Leave-one-session-out: isotonic map (fitted on the two other sessions) then snapped to K = 6 levels of the two other sessions

Cells: level accuracy / share of unsnapped predictions within x1.125 of truth; "majority" = always predict the most frequent training level.

| feature | morning | noon | afternoon | all |
|---|---|---|---|---|
| vis_psd_centroid | 0.00 / 0.00 (n=75) | 0.40 / 0.16 (n=83) | 0.31 / 0.24 (n=59) | 0.24 / 0.12 (n=217) |
| vis_psd_slope | 0.21 / 0.08 (n=75) | 0.40 / 0.24 (n=83) | 0.36 / 0.31 (n=59) | 0.32 / 0.20 (n=217) |
| vis_acf_halfwidth | 0.15 / 0.04 (n=75) | 0.35 / 0.29 (n=83) | 0.15 / 0.10 (n=59) | 0.23 / 0.15 (n=217) |
| vis_maxima_density | 0.00 / 0.00 (n=75) | 0.37 / 0.31 (n=83) | 0.41 / 0.24 (n=59) | 0.25 / 0.18 (n=217) |
| th_psd_centroid | 0.35 / 0.09 (n=75) | 0.19 / 0.14 (n=83) | 0.25 / 0.10 (n=59) | 0.26 / 0.12 (n=217) |
| th_psd_slope | 0.35 / 0.03 (n=75) | 0.20 / 0.11 (n=83) | 0.22 / 0.19 (n=59) | 0.26 / 0.10 (n=217) |
| th_acf_halfwidth | 0.35 / 0.33 (n=75) | 0.05 / 0.05 (n=83) | 0.25 / 0.22 (n=59) | 0.21 / 0.19 (n=217) |
| th_maxima_density | 0.35 / 0.20 (n=75) | 0.23 / 0.12 (n=83) | 0.25 / 0.17 (n=59) | 0.28 / 0.16 (n=217) |
| d0_answers | 0.74 / 0.51 (n=74) | 0.57 / 0.46 (n=79) | 0.59 / 0.54 (n=56) | 0.64 / 0.50 (n=209) |
| majority level | 0.19 | 0.27 | 0.27 | |

## In-session, in-sample (optimistic upper bound): isotonic map fitted and evaluated on the same session, K = 5 levels of that session

Cells: level accuracy / within x1.125.

| feature | morning | noon | afternoon |
|---|---|---|---|
| vis_psd_centroid | 0.59 / 0.49 (n=75) | 0.66 / 0.60 (n=83) | 0.68 / 0.41 (n=59) |
| vis_psd_slope | 0.41 / 0.39 (n=75) | 0.53 / 0.48 (n=83) | 0.54 / 0.24 (n=59) |
| vis_acf_halfwidth | 0.29 / 0.19 (n=75) | 0.80 / 0.78 (n=83) | 0.76 / 0.49 (n=59) |
| vis_maxima_density | 0.73 / 0.60 (n=75) | 0.67 / 0.61 (n=83) | 0.64 / 0.37 (n=59) |
| th_psd_centroid | 0.33 / 0.15 (n=75) | 0.27 / 0.19 (n=83) | 0.58 / 0.22 (n=59) |
| th_psd_slope | 0.32 / 0.21 (n=75) | 0.31 / 0.16 (n=83) | 0.58 / 0.22 (n=59) |
| th_acf_halfwidth | 0.59 / 0.47 (n=75) | 0.46 / 0.39 (n=83) | 0.46 / 0.31 (n=59) |
| th_maxima_density | 0.35 / 0.31 (n=75) | 0.25 / 0.13 (n=83) | 0.49 / 0.32 (n=59) |
| d0_answers | 0.89 / 0.85 (n=74) | 0.75 / 0.73 (n=79) | 0.66 / 0.39 (n=56) |

Median feature value per session at the 10 m level (at_size 23-31 px), showing session offsets:

| feature | morning (n=26) | noon (n=20) | afternoon (n=15) |
|---|---|---|---|
| vis_psd_centroid | 0.1043 | 0.1337 | 0.1233 |
| vis_psd_slope | -1.745 | -1.154 | -1.389 |
| vis_acf_halfwidth | 2.144 | 1.279 | 1.493 |
| vis_maxima_density | 19.66 | 24.33 | 22.96 |
| th_psd_centroid | 0.06597 | 0.07442 | 0.06243 |
| th_psd_slope | -2.727 | -2.356 | -2.797 |
| th_acf_halfwidth | 9.184 | 4.036 | 5.681 |
| th_maxima_density | 6.147 | 7.603 | 5.776 |
| d0_answers | 83.28 | 76.23 | 84.15 |

## (c) d0 from the organiser answers

| session | n | median d0/at_size | IQR | Spearman(d0, at_size) | median n answered |
|---|---|---|---|---|---|
| morning | 74 | 3.23 | 3.01-3.45 | +0.94 | 9 |
| noon | 79 | 3.21 | 2.62-3.30 | +0.91 | 9 |
| afternoon | 56 | 3.89 | 3.27-4.39 | +0.69 | 7 |
| all | 209 | 3.27 | 2.99-3.57 | +0.84 | 8 |

d0 alone as a scale estimate: at_size_hat = d0 / (median d0/at_size of the two other sessions), LOSO; and within session (ratio from the same session, in-sample):

| session | n | LOSO within x1.125 | LOSO within x1.25 | LOSO level acc K=5 | in-session within x1.125 | in-session level acc K=5 |
|---|---|---|---|---|---|---|
| morning | 74 | 0.73 | 0.92 | 0.85 | 0.73 | 0.85 |
| noon | 79 | 0.59 | 0.70 | 0.67 | 0.61 | 0.77 |
| afternoon | 56 | 0.38 | 0.57 | 0.66 | 0.32 | 0.54 |
| all | 209 | 0.58 | 0.74 | 0.73 | 0.57 | 0.74 |
