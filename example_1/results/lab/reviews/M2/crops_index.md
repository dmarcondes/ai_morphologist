# Reviewer M, round 2: picture sheets of the 19 region errors (reviews/M2/crops2.py)

Organiser run `organiser_runs/round_2/outputs`; errors `work/r2/errors_F.txt`; mapping recent -> prior as in `work/scripts/k10_pair.py` (tag x1: registration `work/r2/k10_reg_x1.pkl` when NFA <= 1, otherwise nipple frames). Columns: 45 mm context (orange box = zoom) | 14 mm zoom plain | same zoom with overlays (circles r = 0.4 mm: organiser mc answers, score >= mc_threshold, colour lime (ln 7) -> orange -> red (score >= 8); yellow outline: answered regions (score >= region_threshold, label Rk score); cyan: paint (mc_mask); magenta: target region). Row 3 (partner view) uses the same column order (context | plain | overlay).

- `reviews/M2/fig/err_w01_MLO_1447_2738.png`: MISS w01 MLO_recent (1447,2738); row 2: MLO_prior at (1967,2719), mapping nipple frame, NFA 21; row 3: partner CC_recent (2135,2956) [centroid of the target region]
- `reviews/M2/fig/err_w02_MLO_225_481.png`: FALSE w02 MLO_recent (225,481); row 2: MLO_prior at (-143,625), mapping nipple frame, NFA 33; **mapped place outside the prior image**
- `reviews/M2/fig/err_w03_MLO_1826_1086.png`: MISS w03 MLO_recent (1826,1086); row 2: MLO_prior at (1768,998), mapping registration, NFA 0.01; row 3: partner CC_recent (1209,287) [given]
- `reviews/M2/fig/err_w08_CC_2801_1233.png`: MISS w08 CC_recent (2801,1233); row 2: CC_prior at (2441,1057), mapping nipple frame, NFA 1.5; row 3: partner MLO_recent (2623,1320) [given]
- `reviews/M2/fig/err_w09_CC_1812_1464.png`: FALSE w09 CC_recent (1812,1464); row 2: CC_prior at (2037,1513), mapping registration, NFA 0.042
- `reviews/M2/fig/err_w09_CC_888_233.png`: MISS w09 CC_recent (888,233); row 2: CC_prior at (1071,315), mapping registration, NFA 0.042; row 3: partner MLO_recent (2023,428) [given]
- `reviews/M2/fig/err_w11_MLO_2024_972.png`: MISS w11 MLO_recent (2024,972); row 2: MLO_prior at (2149,1052), mapping nipple frame, NFA 98; row 3: partner CC_recent (2524,827) [centroid of the target region]
- `reviews/M2/fig/err_w12_CC_1332_2607.png`: FALSE w12 CC_recent (1332,2607); row 2: CC_prior at (1171,2573), mapping registration, NFA 0.024; row 3: partner MLO_recent (2566,2646) [given]
- `reviews/M2/fig/err_w12_CC_3320_2846.png`: FALSE w12 CC_recent (3320,2846); row 2: CC_prior at (3171,2673), mapping registration, NFA 0.024
- `reviews/M2/fig/err_w12_MLO_2566_2646.png`: FALSE w12 MLO_recent (2566,2646); row 2: MLO_prior at (2566,2733), mapping nipple frame, NFA 3.5; row 3: partner CC_recent (1332,2607) [given]
- `reviews/M2/fig/err_w13_CC_3089_56.png`: FALSE w13 CC_recent (3089,56); row 2: CC_prior at (3003,-24), mapping nipple frame, NFA 1.1e+02; **mapped place outside the prior image**
- `reviews/M2/fig/err_w14_MLO_2759_1058.png`: FALSE w14 MLO_recent (2759,1058); row 2: MLO_prior at (2113,1154), mapping nipple frame, NFA 44
- `reviews/M2/fig/err_w17_MLO_1501_1854.png`: FALSE w17 MLO_recent (1501,1854); row 2: MLO_prior at (1149,1659), mapping registration, NFA 0.0069
- `reviews/M2/fig/err_w23_CC_1987_1229.png`: FALSE w23 CC_recent (1987,1229); row 2: CC_prior at (1937,1346), mapping registration, NFA 0.58; row 3: partner MLO_recent (2616,951) [given]
- `reviews/M2/fig/err_w23_CC_2466_1165.png`: FALSE w23 CC_recent (2466,1165); row 2: CC_prior at (2407,1233), mapping registration, NFA 0.58
- `reviews/M2/fig/err_w23_MLO_2616_951.png`: FALSE w23 MLO_recent (2616,951); row 2: MLO_prior at (2080,1011), mapping nipple frame, NFA 1.3; row 3: partner CC_recent (1987,1229) [given]
- `reviews/M2/fig/err_w25_MLO_2599_1100.png`: FALSE w25 MLO_recent (2599,1100); row 2: MLO_prior at (2939,1077), mapping registration, NFA 0.012
- `reviews/M2/fig/err_w28_CC_2184_128.png`: FALSE w28 CC_recent (2184,128); row 2: CC_prior at (2126,95), mapping registration, NFA 0.005
- `reviews/M2/fig/err_w34_CC_2069_1566.png`: FALSE w34 CC_recent (2069,1566); row 2: CC_prior at (2052,1456), mapping nipple frame, NFA 1.2; row 3: partner MLO_recent (2180,1460) [given]

Extra sheets: per row recent plain | prior plain | recent overlay | prior overlay.

- `reviews/M2/fig/extra_w09_growth.png`: w09 CC: recent (865,176) vs prior (1056,268), 6 mm; CC_recent (865,176) | CC_prior (1056,268) [given coordinates (k10 mapping would give (1046,259) via registration, NFA 0.042)]
- `reviews/M2/fig/extra_w34_lesionCC.png`: w34 CC: recent (1767,1648) vs prior (1676,1699), 14 mm; CC_recent (1767,1648) | CC_prior (1676,1699) [given coordinates (k10 mapping would give (1750,1538) via nipple frame, NFA 1.2)]
- `reviews/M2/fig/extra_w08_CC.png`: w08 CC: recent (2806,1210) vs mapped prior place, 14 mm; CC_recent (2806,1210) | CC_prior (2446,1034) [mapped via nipple frame, NFA 1.5]
- `reviews/M2/fig/extra_w18.png`: w18: recent CC (1437,2045) and recent MLO (1980,2207) vs mapped prior places, 14 mm; CC_recent (1437,2045) | CC_prior (1664,2860) [mapped via registration, NFA 0.00013]; MLO_recent (1980,2207) | MLO_prior (2063,3005) [mapped via registration, NFA 2.2e-08]
