# Nodes of septa vs compact bodies at the operator's answered points (recent images)

Script `reviews/S_scripts/node_density.py`; `points.csv`, `regions.json`, `rule_summary.json`, `examples.png` (top G3, bottom G1; cyan circles 0.6/0.9/1.2 mm, red arms).

**Setup.** 50 answer regions (region_threshold 0): 35 hit a target by the 2 mm centroid rule, 15 false. The 35 hits are on distinct targets, so the split equals PROBLEM.md's one-to-one rule. Points: `mc` rows with score ≥ mc_threshold inside a region. **Polarity:** 98.0% of 510 painted strokes ≥ 0.3 mm are brighter than their ring (median +660 grey levels). Calcium is bright; nothing inverted.

## Groups (median [Q1, Q3])

| group | n | arms | armfrac | c | eqd mm | ratio | touch | arms≤1 | compact |
|---|---|---|---|---|---|---|---|---|---|
| G0 strokes | 216 | 0 [0, 1] | 0.03 [0.00, 0.08] | 2.44 [1.67, 3.76] | 0.48 [0.34, 1.13] | 4.57 [2.03, 8.06] | 0.21 | 0.85 | 0.69 |
| G1 | 203 | 1 [0, 1] | 0.05 [0.00, 0.15] | 3.71 [2.28, 5.52] | 0.62 [0.37, 1.11] | 5.98 [3.10, 9.63] | 0.23 | 0.78 | 0.61 |
| G2 | 21 | 1 [1, 2] | 0.17 [0.09, 0.40] | 8.35 [6.55, 10.40] | 0.90 [0.55, 1.56] | 8.06 [5.15, 9.75] | 0.48 | 0.71 | 0.43 |
| G3 | 27 | 1 [0, 1.5] | 0.07 [0.02, 0.12] | 2.44 [1.66, 4.03] | 1.14 [0.72, 1.69] | 2.52 [1.68, 3.96] | 0.52 | 0.74 | 0.37 |
| G4 | 26 | 1 [0, 1.75] | 0.06 [0.02, 0.17] | 4.75 [3.41, 5.69] | 0.41 [0.33, 1.05] | 8.27 [6.11, 12.20] | 0.19 | 0.73 | 0.65 |
| G5 | 59 | 1 [0, 1] | 0.03 [0.00, 0.07] | 2.02 [1.15, 2.72] | 0.38 [0.27, 0.82] | 4.07 [1.17, 8.38] | 0.22 | 0.81 | 0.64 |

AUC for G3 > G1 (0.5 means no separation): arms 0.56, armfrac 0.53, c 0.35, eqd 0.68, touch 0.64, **ratio 0.22**. For G3 > G4: ratio 0.07, eqd 0.77.

**Reading.** **D1 (arms) does not separate the groups.** G3 median 1 arm, like G1 and G0; arms ≥ 2 in 26% of G3 vs 22% of G1. Looser thresholds don't help: 0.25·(p−b) with 1 s gives AUC 0.52 (arms ≥ 2: 59% vs 55%); 0.35·(p−b) with 1 s gives 0.56.

**The difference is in D2.** Texture points sit on wide, low-contrast bodies (eqd ~1.1 mm; half touch the 3 mm window), so their ratio is low: 2.5 vs 6.0 for G1 and 8.3 for G4. G3 looks like a broad crossing or soft density, not a branching node. Montage: at w02 MLO a thin X crossing is plain, but its fibres stay under 0.35·(p−b) after σ = 1 smoothing; a crossing is about twice as bright as either fibre, so the fibres fall at or below the cut. At w10 MLO the point sits in a broad plateau: p − b is small and nothing clears b + 2s.

## Rule "keep a region only if it has ≥ k compact points (arms ≤ 1, not touching), or all of them if it has fewer than k"

| k | false regions removed (of 15) | found regions removed (of 35) | targets lost | women left with no region |
|---|---|---|---|---|
| 3 | 9 (w02 MLO R2, w10 MLO R1, w12 CC R1, w17 MLO R2, w18 MLO R1, w23 MLO R2, w31 MLO R1, w34 CC R3, w38 CC R1) | 10 | w01 CC, w01 MLO, w02 CC, w02 MLO, w03 CC, w08 CC, w08 MLO, w09 MLO, w18 MLO, w27 MLO | w01, w02, w03, w08, w18 |
| 2 | 5 (w10 MLO R1, w12 CC R1, w18 MLO R1, w34 CC R3, w38 CC R1) | 6 | w01 MLO, w08 CC, w08 MLO, w09 MLO, w18 MLO, w27 MLO | w08, w18 |

Of the five texture regions, k = 3 removes w02, w10, w17 (keeps w09 CC, w34 CC R1); k = 2 removes only w10. Both rules cost found regions about as fast as false ones, so neither is usable. Removals come mostly from "touch" and from regions with 3–5 points, not from arms.

## Per region

| region | score | found | n pts (on paint) | med arms | med c | frac arms≥2 | n compact | keep k=3 | keep k=2 |
|---|---|---|---|---|---|---|---|---|---|
| w02 MLO R2 (G3) | 3.12 | false | 5 (0) | 1.0 | 2.6 | 0.40 | 2 | 0 | 1 |
| w09 CC R1 (G3) | 1.81 | false | 7 (0) | 1.0 | 1.8 | 0.14 | 3 | 1 | 1 |
| w10 MLO R1 (G3) | 0.08 | false | 4 (0) | 0.0 | 2.3 | 0.00 | 1 | 0 | 0 |
| w12 CC R1 | 0.74 | false | 3 (0) | 2.0 | 5.2 | 0.67 | 1 | 0 | 0 |
| w14 MLO R2 | 0.50 | false | 6 (1) | 0.0 | 2.9 | 0.00 | 6 | 1 | 1 |
| w17 MLO R2 (G3) | 0.15 | false | 8 (0) | 1.5 | 3.6 | 0.50 | 2 | 0 | 1 |
| w18 MLO R1 | 0.48 | false | 3 (3) | 1.0 | 10.4 | 0.00 | 0 | 0 | 0 |
| w21 MLO R2 | 0.83 | false | 3 (3) | 1.0 | 6.8 | 0.00 | 3 | 1 | 1 |
| w23 MLO R2 | 1.62 | false | 8 (7) | 1.0 | 10.2 | 0.38 | 2 | 0 | 1 |
| w28 CC R2 | 0.44 | false | 9 (0) | 1.0 | 3.8 | 0.11 | 8 | 1 | 1 |
| w31 MLO R1 | 3.00 | false | 4 (0) | 1.0 | 5.3 | 0.25 | 2 | 0 | 1 |
| w34 CC R1 (G3) | 4.18 | false | 4 (1) | 0.5 | 1.8 | 0.00 | 3 | 1 | 1 |
| w34 CC R2 | 3.62 | false | 3 (3) | 1.0 | 6.6 | 0.00 | 3 | 1 | 1 |
| w34 CC R3 | 2.80 | false | 4 (0) | 2.0 | 5.5 | 0.75 | 0 | 0 | 0 |
| w38 CC R1 | 0.66 | false | 3 (3) | 2.0 | 8.0 | 1.00 | 0 | 0 | 0 |
| w01 CC R1 | 4.14 | T1 | 4 (3) | 1.0 | 8.1 | 0.25 | 2 | 0 | 1 |
| w01 MLO R1 | 4.14 | T1 | 3 (3) | 1.0 | 3.2 | 0.33 | 0 | 0 | 0 |
| w02 CC R1 | 3.11 | T1 | 5 (3) | 0.0 | 1.7 | 0.00 | 2 | 0 | 1 |
| w02 MLO R1 | 3.11 | T1 | 6 (3) | 0.5 | 2.3 | 0.33 | 2 | 0 | 1 |
| w03 CC R1 | 0.99 | T1 | 5 (4) | 1.0 | 3.6 | 0.20 | 2 | 0 | 1 |
| w07 CC R1 | 5.96 | T1 | 6 (5) | 0.0 | 1.7 | 0.00 | 6 | 1 | 1 |
| w07 MLO R1 | 11.63 | T1 | 11 (6) | 1.0 | 4.9 | 0.36 | 7 | 1 | 1 |
| w08 CC R1 | 2.97 | T1 | 4 (4) | 1.5 | 6.3 | 0.50 | 0 | 0 | 0 |
| w08 MLO R1 | 2.97 | T1 | 3 (3) | 1.0 | 2.3 | 0.00 | 1 | 0 | 0 |
| w09 MLO R1 | 0.08 | T1 | 3 (3) | 1.0 | 3.9 | 0.33 | 1 | 0 | 0 |
| w11 CC R1 | 2.87 | T1 | 5 (4) | 0.0 | 1.4 | 0.00 | 3 | 1 | 1 |
| w14 CC R1 | 13.44 | T1 | 14 (2) | 1.0 | 1.8 | 0.29 | 9 | 1 | 1 |
| w14 MLO R1 | 13.44 | T1 | 7 (5) | 1.0 | 3.1 | 0.14 | 6 | 1 | 1 |
| w15 CC R1 | 11.12 | T1 | 14 (12) | 2.0 | 3.2 | 0.57 | 5 | 1 | 1 |
| w15 MLO R1 | 6.86 | T1 | 12 (12) | 1.5 | 5.9 | 0.50 | 4 | 1 | 1 |
| w17 CC R1 | 3.63 | T1 | 9 (4) | 1.0 | 2.4 | 0.22 | 3 | 1 | 1 |
| w17 MLO R1 | 3.63 | T1 | 6 (5) | 1.0 | 1.7 | 0.17 | 3 | 1 | 1 |
| w18 MLO R2 | 0.53 | T1 | 4 (4) | 1.0 | 5.3 | 0.25 | 1 | 0 | 0 |
| w19 CC R1 | 8.92 | T1 | 4 (4) | 0.5 | 3.4 | 0.00 | 4 | 1 | 1 |
| w19 MLO R1 | 8.92 | T1 | 11 (6) | 0.0 | 3.7 | 0.00 | 11 | 1 | 1 |
| w21 CC R1 | 8.37 | T1 | 11 (8) | 0.0 | 1.8 | 0.00 | 11 | 1 | 1 |
| w21 MLO R1 | 8.37 | T1 | 14 (14) | 0.0 | 1.4 | 0.00 | 8 | 1 | 1 |
| w23 CC R1 | 15.55 | T1 | 9 (9) | 1.0 | 7.5 | 0.11 | 8 | 1 | 1 |
| w23 MLO R1 | 15.55 | T1 | 16 (15) | 1.0 | 8.1 | 0.31 | 6 | 1 | 1 |
| w25 CC R1 | 18.78 | T1 | 17 (16) | 1.0 | 2.4 | 0.24 | 13 | 1 | 1 |
| w25 CC R2 | 10.13 | T2 | 9 (9) | 1.0 | 4.9 | 0.44 | 5 | 1 | 1 |
| w25 MLO R1 | 18.78 | T1 | 10 (10) | 0.5 | 2.9 | 0.30 | 7 | 1 | 1 |
| w25 MLO R2 | 15.37 | T2 | 6 (6) | 1.0 | 5.1 | 0.17 | 5 | 1 | 1 |
| w27 CC R1 | 2.85 | T1 | 6 (2) | 0.0 | 3.0 | 0.00 | 6 | 1 | 1 |
| w27 MLO R1 | 2.85 | T1 | 3 (1) | 0.0 | 1.8 | 0.00 | 0 | 0 | 0 |
| w28 CC R1 | 6.59 | T1 | 8 (3) | 1.0 | 3.1 | 0.12 | 7 | 1 | 1 |
| w28 MLO R1 | 6.59 | T1 | 7 (6) | 0.0 | 2.3 | 0.14 | 5 | 1 | 1 |
| w31 CC R1 | 0.47 | T1 | 3 (3) | 0.0 | 4.7 | 0.00 | 3 | 1 | 1 |
| w31 MLO R2 | 0.47 | T1 | 3 (3) | 0.0 | 3.9 | 0.00 | 3 | 1 | 1 |
| w34 MLO R1 | 4.18 | T1 | 4 (3) | 0.5 | 13.1 | 0.25 | 3 | 1 | 1 |

## Choices, deviations and doubts

- b, s from the raw image; p and circle samples from the smoothed one; 144 angles; body 8-connected in ±1.5 mm; arm threshold max(b + 0.35(p−b), b + 2s).
- A circle above threshold all round counts as one run (3 points of G1+G3).
- G3 = highest-scoring false region in each named image (the only one, except w34 CC). One w34 CC R1 point is on paint, so it went to G2.
- G0 is measured at stroke centroids; paint is offset ~1 px and larger than the calcium, so G0 is a loose reference.
- Small n (G2 21, G3 27, G4 26) and dependent points within regions: AUCs are descriptive only.
