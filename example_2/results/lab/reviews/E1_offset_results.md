# E1_offset: does the operator miss morning AT mines because the thermal crescent is too far from the visible disc?

Scripts: reviews/E1_offset_run.py (step-by-step copy of model.detect(), saves M_b, band laws, a, pi per frame; checked:
best-candidate u_V, u_Th, log-odds equal to work/tables/targets_final3.tsv to 0.005 for all 1763 targets),
E1_offset_analyse.py, E1_offset_summary.py, E1_offset_dense.py. Per-target rows: /tmp/revE_offset/targets.csv
(also fa.csv, bg.csv, dense.csv; *_enl2 = thermal window 2x box instead of 1.5x).

Method: band b from radius_px with the operator's edges (2, 3.91, 7.63, 14.9 px); zV = max of the visible M_b in box+2 px;
zT = max of the thermal M_b in the box scaled 1.5x about its centre; u* = BandLaw rank/tail of those z; L* = sum_k [ln a_k +
(1-a_k) u_k*] + ln(pi_b/(1-pi_b)) with the frame's a (V, Th) and pi (no spatial term). L*_S adds ln aS + (1-aS) uS, uS from
context_evidence at the box centre. h = 3 px for bands 2-3. Each L* is a best case: two maxima taken over a whole box are
paired with no penalty for looking in many places.

## 1. Morning (f0001-f0075) anti-tank targets

| cls        | set    |   n |   med_uV_star |   med_uTh_star |   med_d |   med_h |   med_L_star |   med_L_star_S |   med_uV_op |   med_uTh_op |   med_L_op |   n_both_u3 |   n_L_ge0 |   n_L_ge0_d_gt_h |   n_LS_ge0 |   n_d_gt_h |
|:-----------|:-------|----:|--------------:|---------------:|--------:|--------:|-------------:|---------------:|------------:|-------------:|-----------:|------------:|----------:|-----------------:|-----------:|-----------:|
| at_plastic | missed |  41 |          1.58 |           5.84 |    6.08 |    3.00 |        -1.42 |          -1.07 |        0.95 |         5.73 |      -1.31 |           5 |         7 |                7 |         10 |         35 |
| at_plastic | found  | 439 |          8.96 |           8.93 |    3.61 |    3.00 |         8.06 |           8.27 |       10.54 |         8.92 |       9.24 |         379 |       423 |              218 |        425 |        231 |
| at_metal   | missed |  50 |          3.20 |           0.59 |    7.94 |    3.00 |        -4.12 |          -3.95 |        4.51 |         0.09 |      -3.39 |           5 |         4 |                4 |          4 |         40 |
| at_metal   | found  |  49 |          5.70 |           7.12 |    3.00 |    3.00 |         4.36 |           4.47 |        6.59 |         7.12 |       4.16 |          42 |        48 |               16 |         49 |         16 |

Columns: *_star = pairing the visible max (box+2 px) and the thermal max (box x1.5) in the target's band (from radius_px); *_op = best operator candidate inside box+2 px (lab table); L_star = two-sensor log-odds, L_star_S = plus the spatial term at the box centre; n_both_u3 = uV*>=3 and uTh*>=3; n_L_ge0_d_gt_h = L*>=0 and d>h.

Direction of the thermal max from the visible max (image angle, 0 = right/east of image, 90 = up), morning AT misses with d>h: n=75, circular mean 8 deg, resultant length 0.11 (1 = all the same direction, 0 = uniform).

Same for morning AT found with d>h: n=247, mean -155 deg, resultant 0.12.

## 2. Missed targets, all sessions: counts with L* >= 0

| session   | cls        |   n_missed |   n_L_ge0 |   n_L_ge0_d_gt_h |   n_LS_ge0 |   n_Lnb_ge0 |   med_d |   med_L_star |
|:----------|:-----------|-----------:|----------:|-----------------:|-----------:|------------:|--------:|-------------:|
| morning   | at_plastic |         41 |         7 |                7 |         10 |           7 |    6.08 |        -1.42 |
| morning   | at_metal   |         50 |         4 |                4 |          4 |           4 |    7.94 |        -4.12 |
| morning   | AP (ap_*)  |         23 |         0 |                0 |          0 |           1 |    9.22 |        -4.91 |
| noon      | at_plastic |          4 |         0 |                0 |          0 |           0 |    7.41 |        -3.59 |
| noon      | at_metal   |          5 |         0 |                0 |          0 |           0 |    2.24 |        -0.83 |
| noon      | AP (ap_*)  |         82 |         2 |                2 |          2 |           2 |    5.39 |        -3.06 |
| afternoon | at_plastic |         27 |         2 |                2 |          2 |           2 |    6.08 |        -3.56 |
| afternoon | at_metal   |          1 |         0 |                0 |          0 |           0 |    9.43 |        -1.58 |
| afternoon | AP (ap_*)  |         44 |         1 |                1 |          2 |           1 |    7.07 |        -2.85 |

n_Lnb_ge0: L* maximised over the target band and its two neighbours (band uncertainty).

## 3. The 45 false answers of the final operator (window 2r+1 centred on the point, r = its candidate radius)

| session   |   n_FA |   n_L_ge0 |   n_LS_ge0 |   med_L_op |   med_L_star |   med_d |
|:----------|-------:|----------:|-----------:|-----------:|-------------:|--------:|
| morning   |     24 |        18 |         18 |       2.44 |         1.60 |    5.61 |
| noon      |      7 |         4 |          4 |       0.80 |         0.40 |    5.00 |
| afternoon |     14 |         6 |          6 |       1.39 |        -1.17 |    6.20 |
| all       |     45 |        28 |         28 |       1.52 |         0.65 |    5.83 |

## 4. Background places (300 per session; thermal window and 20 px margin clear of every box; radius drawn from the session's AT or AP target radii)

| session   | radius_from   |   n |   med_r |   n_L_ge0 |   frac |   n_LS_ge0 |   n_Lnb_ge0 |   med_L_star |   med_d |   windows_per_frame |   extra_FA_per_frame |   frames |
|:----------|:--------------|----:|--------:|----------:|-------:|-----------:|------------:|-------------:|--------:|--------------------:|---------------------:|---------:|
| morning   | AT            | 300 |   10.50 |         0 |   0.00 |          0 |           0 |        -6.81 |   16.16 |              330.24 |                 0.00 |       75 |
| morning   | AP            | 300 |    8.50 |         0 |   0.00 |          0 |           0 |        -7.25 |   14.21 |              503.93 |                 0.00 |       75 |
| noon      | AT            | 300 |   10.70 |         0 |   0.00 |          0 |           0 |        -6.79 |   19.24 |              318.01 |                 0.00 |       83 |
| noon      | AP            | 300 |    5.70 |         0 |   0.00 |          0 |           0 |        -7.61 |   11.02 |             1120.62 |                 0.00 |       83 |
| afternoon | AT            | 300 |    9.00 |         0 |   0.00 |          0 |           0 |        -6.82 |   15.65 |              449.49 |                 0.00 |       59 |
| afternoon | AP            | 300 |    6.20 |         0 |   0.00 |          0 |           0 |        -7.16 |   10.44 |              947.16 |                 0.00 |       59 |

extra_FA_per_frame = frac x (frame area / thermal-window area): a crude count of disjoint windows per frame that would reach L*>=0; for scale, the final operator makes 45 false answers on 217 frames (0.21 per frame).

Morning AT misses with uV* >= 3: at_plastic 6/41, at_metal 27/50; with uTh* >= 3: at_plastic 37/41, at_metal 11/50.
Median gain of pairing over the operator's best candidate (morning AT misses): uV* - u_V = 0.06 (plastic), 0.00 (metal); uTh* - u_Th = 0.00 / 0.00.

## 5. Dense cost: whole-frame map of the paired L* (window radius = median target radius of each band, max over bands)

Regions are 8-connected components of {L* >= 0}, each placed at its argmax. "fa_regions" have their argmax outside every
box+2 px; "fa_with_op_fa" are those that contain one of the operator's 45 false answers. all = bands 0-3, AT23 = bands 2-3 only.

|                     |   afternoon |   morning |   noon |   all |
|:--------------------|------------:|----------:|-------:|------:|
| all_regions         |         394 |       593 |    650 |  1637 |
| all_target_regions  |         310 |       485 |    522 |  1317 |
| all_targets_hit     |         310 |       485 |    521 |  1316 |
| all_fa_regions      |          84 |       108 |    128 |   320 |
| all_fa_with_op_fa   |          13 |        22 |      7 |    42 |
| AT23_regions        |         308 |       530 |    582 |  1420 |
| AT23_target_regions |         230 |       408 |    410 |  1048 |
| AT23_targets_hit    |         230 |       408 |    410 |  1048 |
| AT23_fa_regions     |          78 |       122 |    172 |   372 |
| AT23_fa_with_op_fa  |          10 |        17 |      4 |    31 |
| n_boxes             |         431 |       626 |    706 |  1763 |
| frames              |          59 |        75 |     83 |   217 |
| operator_found      |         359 |       512 |    615 |  1486 |

The random sample of 300 background places in section 4 finds 0 of 300 because the L* >= 0 regions cover a tiny fraction of the
background. Section 5 counts them over every frame instead, and is the relevant cost.

## Conclusion
1. The hypothesis is not supported. Pairing the visible and thermal box maxima brings only 7/41 morning at_plastic and 4/50 at_metal misses to L* >= 0, all marginal (L* 0.1-2.8). Counting the spatial term, it is 10/41 and 4/50.
2. In the morning, at_plastic misses lack the visible disc (median uV* 1.58, only 6/41 with uV* >= 3), while their thermal evidence is strong (median uTh* 5.8) and is already held by the operator's best candidate. at_metal misses are the reverse: visible present (median 3.2), thermal absent (median 0.6). For the median miss, pairing adds about 0 to each evidence.
3. d > h is common but not diagnostic: 35/41 plastic misses, but also 231/439 found plastics. The offset of the thermal max has no consistent direction (resultant length 0.11 for misses), so it is not a sunlit crescent.
4. Other sessions gain little: 0/4 noon and 2/27 afternoon at_plastic misses, and 3/149 AP misses over all sessions. A 2x thermal window changes these counts by at most 1.
5. The cost would be large. Of the 45 operator false answers, 28 still reach L* >= 0. A whole-frame pairing map has about 278 new L* >= 0 regions outside the boxes (320 minus the 42 that contain an operator FA) on 217 frames, about 1.3 per frame against 0.21 now, for at most about 16 target gains over all sessions.
