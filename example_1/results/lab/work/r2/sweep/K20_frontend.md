# K20: one-at-a-time sensitivity of the front-end constants of the delivered operator

Operator: frozen copy `work/r2/sweep/op/` of `operators/final/*.py` (copied 2026-11-21; `operators/final/` checked unchanged by md5
before/after, `work/r2/sweep/final_md5_before.txt`). Every config changes exactly one constant; everything else at default.
Reference for differences: `work/final_out` (delivered run). Women w01-w38.

Baseline check: `s_base` = `4 missed / 15 false / 0 women missed [] / 3 false women ['w10', 'w12', 'w38'] / 34 regions on priors`,
no differing region (recent or prior) against `work/final_out`: PASSED.

Columns: counts line of `r2_eval.py`; its "strokes found by diameter" line (found/total per size class, answers on/away from paint);
recent-image answer regions differing from `work/final_out` as listed by `r2_eval.py` (added / removed; differing prior-image regions
counted in brackets, not listed); women whose woman-level decision changed against `work/final_out`, with the new decision
(+ = at least one answer region on CC_recent or MLO_recent, - = none; the decision used by `evalreg.evaluate` for women missed / false women).

| config | missed / false / women missed / false women / regions on priors | strokes found by diameter (mm), answers on/away from paint | recent regions differing from baseline (added / removed) | woman-level decision changed |
|---|---|---|---|---|
| s_base | 4 missed / 15 false / 0 women missed [] / 3 false women ['w10', 'w12', 'w38'] / 34 regions on priors | <0.3: 14/518; 0.3-1: 324/536; 1-1.5: 84/118; >=1.5: 132/158; answers on paint 672, away 850 | +0 / -0 (priors: 0) | none |
| s_W_SE_3 | 12 missed / 56 false / 2 women missed ['w08', 'w27'] / 12 false women ['w04', 'w05', 'w06', 'w10', 'w12', 'w13', 'w20', 'w26', 'w30', 'w33', 'w36', 'w37'] / 82 regions on priors | <0.3: 4/518; 0.3-1: 129/536; 1-1.5: 48/118; >=1.5: 76/158; answers on paint 453, away 542 | +70 / -37 (priors: 92) | w04(+) w05(+) w06(+) w08(-) w13(+) w20(+) w26(+) w27(-) w30(+) w33(+) w36(+) w37(+) w38(-) |
| s_W_SE_7 | 8 missed / 11 false / 2 women missed ['w03', 'w11'] / 2 false women ['w12', 'w38'] / 23 regions on priors | <0.3: 11/518; 0.3-1: 304/536; 1-1.5: 83/118; >=1.5: 126/158; answers on paint 601, away 800 | +18 / -26 (priors: 35) | w03(-) w10(-) w11(-) |
| s_G1_0.7 | 6 missed / 14 false / 1 women missed ['w09'] / 3 false women ['w20', 'w36', 'w38'] / 34 regions on priors | <0.3: 17/518; 0.3-1: 328/536; 1-1.5: 82/118; >=1.5: 128/158; answers on paint 659, away 865 | +16 / -19 (priors: 40) | w09(-) w10(-) w12(-) w20(+) w36(+) |
| s_G1_1.4 | 12 missed / 17 false / 4 women missed ['w03', 'w09', 'w11', 'w18'] / 3 false women ['w06', 'w10', 'w38'] / 25 regions on priors | <0.3: 6/518; 0.3-1: 291/536; 1-1.5: 84/118; >=1.5: 123/158; answers on paint 589, away 773 | +18 / -24 (priors: 39) | w03(-) w06(+) w09(-) w11(-) w12(-) w18(-) |
| s_H0_2.0 | 3 missed / 14 false / 0 women missed [] / 2 false women ['w12', 'w38'] / 34 regions on priors | <0.3: 15/518; 0.3-1: 325/536; 1-1.5: 83/118; >=1.5: 133/158; answers on paint 677, away 853 | +2 / -2 (priors: 0) | w10(-) |
| s_H0_3.0 | 4 missed / 15 false / 0 women missed [] / 3 false women ['w10', 'w12', 'w38'] / 35 regions on priors | <0.3: 15/518; 0.3-1: 325/536; 1-1.5: 84/118; >=1.5: 133/158; answers on paint 679, away 849 | +0 / -0 (priors: 5) | none |
| s_H1_1.0 | 5 missed / 19 false / 0 women missed [] / 2 false women ['w06', 'w38'] / 35 regions on priors | <0.3: 16/518; 0.3-1: 336/536; 1-1.5: 82/118; >=1.5: 121/158; answers on paint 681, away 945 | +19 / -16 (priors: 25) | w06(+) w10(-) w12(-) |
| s_H1_2.0 | 3 missed / 14 false / 0 women missed [] / 2 false women ['w36', 'w38'] / 27 regions on priors | <0.3: 14/518; 0.3-1: 325/536; 1-1.5: 82/118; >=1.5: 126/158; answers on paint 664, away 809 | +15 / -15 (priors: 17) | w10(-) w12(-) w36(+) |
| s_LS_small | 7 missed / 19 false / 0 women missed [] / 4 false women ['w10', 'w24', 'w26', 'w38'] / 38 regions on priors | <0.3: 14/518; 0.3-1: 320/536; 1-1.5: 82/118; >=1.5: 132/158; answers on paint 664, away 872 | +22 / -21 (priors: 32) | w12(-) w24(+) w26(+) |
| s_LS_large | 5 missed / 23 false / 0 women missed [] / 8 false women ['w10', 'w13', 'w20', 'w29', 'w35', 'w36', 'w37', 'w38'] / 31 regions on priors | <0.3: 14/518; 0.3-1: 321/536; 1-1.5: 81/118; >=1.5: 126/158; answers on paint 679, away 817 | +25 / -18 (priors: 25) | w12(-) w13(+) w20(+) w29(+) w35(+) w36(+) w37(+) |
| s_RB_16 | 4 missed / 15 false / 0 women missed [] / 3 false women ['w10', 'w12', 'w38'] / 34 regions on priors | <0.3: 14/518; 0.3-1: 325/536; 1-1.5: 84/118; >=1.5: 132/158; answers on paint 678, away 850 | +1 / -1 (priors: 0) | none |
| s_RB_36 | 4 missed / 15 false / 0 women missed [] / 3 false women ['w10', 'w12', 'w38'] / 34 regions on priors | <0.3: 14/518; 0.3-1: 324/536; 1-1.5: 84/118; >=1.5: 132/158; answers on paint 672, away 850 | +0 / -0 (priors: 0) | none |
| s_MASK_WIN_21 | 3 missed / 13 false / 0 women missed [] / 2 false women ['w12', 'w38'] / 34 regions on priors | <0.3: 15/518; 0.3-1: 327/536; 1-1.5: 83/118; >=1.5: 129/158; answers on paint 670, away 811 | +4 / -5 (priors: 6) | w10(-) |
| s_MASK_WIN_45 | 3 missed / 18 false / 0 women missed [] / 4 false women ['w10', 'w12', 'w36', 'w38'] / 36 regions on priors | <0.3: 14/518; 0.3-1: 323/536; 1-1.5: 82/118; >=1.5: 133/158; answers on paint 671, away 876 | +10 / -6 (priors: 10) | w36(+) |
| s_MARGIN_MM_1.5 | 4 missed / 18 false / 0 women missed [] / 4 false women ['w10', 'w12', 'w36', 'w38'] / 35 regions on priors | <0.3: 14/518; 0.3-1: 325/536; 1-1.5: 81/118; >=1.5: 133/158; answers on paint 677, away 883 | +4 / -1 (priors: 1) | w36(+) |
| s_MARGIN_MM_3.0 | 4 missed / 13 false / 0 women missed [] / 2 false women ['w12', 'w38'] / 33 regions on priors | <0.3: 14/518; 0.3-1: 325/536; 1-1.5: 85/118; >=1.5: 132/158; answers on paint 668, away 795 | +0 / -2 (priors: 1) | w10(-) |
| s_B_RATIO_1.0 | 4 missed / 14 false / 0 women missed [] / 3 false women ['w10', 'w12', 'w38'] / 34 regions on priors | <0.3: 14/518; 0.3-1: 324/536; 1-1.5: 84/118; >=1.5: 133/158; answers on paint 670, away 852 | +0 / -1 (priors: 0) | none |
| s_B_RATIO_1.5 | 3 missed / 15 false / 0 women missed [] / 3 false women ['w10', 'w12', 'w38'] / 34 regions on priors | <0.3: 14/518; 0.3-1: 324/536; 1-1.5: 84/118; >=1.5: 132/158; answers on paint 675, away 850 | +1 / -0 (priors: 0) | none |
| s_T0_3.5 | 4 missed / 15 false / 0 women missed [] / 4 false women ['w10', 'w12', 'w36', 'w38'] / 31 regions on priors | <0.3: 13/518; 0.3-1: 306/536; 1-1.5: 82/118; >=1.5: 134/158; answers on paint 643, away 753 | +12 / -12 (priors: 21) | w36(+) |
| s_T0_5.0 | 5 missed / 21 false / 0 women missed [] / 4 false women ['w10', 'w12', 'w36', 'w38'] / 31 regions on priors | <0.3: 13/518; 0.3-1: 317/536; 1-1.5: 82/118; >=1.5: 127/158; answers on paint 670, away 884 | +19 / -14 (priors: 17) | w36(+) |

## Added / removed answer regions on recent images (as printed by r2_eval.py: image, (row, col) centroid, final score)

Note on the listing: `r2_eval.py` matches regions between the two runs by their centroid rounded to a 30-px grid; a region that
moves across a grid line appears as one `-` and one `+` (often with a close score), and a region that keeps its grid cell but
changes score is not listed.

**s_base**: none

**s_W_SE_3**: 
```
+ w01 MLO_recent (2418,2503) 1.64
- w01 MLO_recent (1430,2724) 4.14
+ w02 CC_recent (1548,590) 1.00
+ w02 CC_recent (2162,943) 0.61
- w02 CC_recent (1517,580) 3.11
+ w02 MLO_recent (1954,495) 1.00
+ w02 MLO_recent (1868,862) 0.61
- w02 MLO_recent (1954,521) 3.11
- w02 MLO_recent (406,485) 3.12
+ w03 CC_recent (1764,1381) 0.39
+ w03 CC_recent (1180,286) 0.46
- w03 CC_recent (1222,286) 0.99
+ w04 CC_recent (1679,2778) 1.13
+ w04 MLO_recent (2949,2094) 3.05
+ w04 MLO_recent (2396,2441) 0.79
+ w04 MLO_recent (3317,2529) 1.13
+ w05 CC_recent (3274,708) 0.78
+ w05 CC_recent (1109,812) 0.04
+ w06 CC_recent (904,2782) 0.84
+ w07 CC_recent (1661,247) 2.24
- w07 CC_recent (1660,256) 5.96
+ w07 MLO_recent (2614,111) 11.67
- w07 MLO_recent (2612,98) 11.63
- w08 CC_recent (2804,1209) 2.97
- w08 MLO_recent (2623,1323) 2.97
- w09 CC_recent (1807,1469) 1.81
+ w09 MLO_recent (3260,1104) 0.64
+ w10 MLO_recent (2278,2119) 3.95
- w10 MLO_recent (714,2451) 0.08
+ w11 MLO_recent (1187,1257) 0.78
+ w11 MLO_recent (2469,1154) 0.58
+ w12 CC_recent (1303,2578) 2.75
- w12 CC_recent (3320,2846) 0.74
+ w12 MLO_recent (2561,3026) 1.94
+ w12 MLO_recent (1566,2359) 2.75
+ w13 CC_recent (3085,398) 1.31
+ w13 CC_recent (3100,76) 3.72
+ w13 MLO_recent (1157,76) 3.72
+ w13 MLO_recent (624,851) 1.46
+ w13 MLO_recent (2435,1055) 0.09
+ w14 CC_recent (1959,433) 2.05
- w14 CC_recent (1962,437) 13.44
+ w14 MLO_recent (2759,1057) 0.63
+ w14 MLO_recent (2398,866) 1.08
+ w14 MLO_recent (2688,344) 2.05
- w14 MLO_recent (2681,333) 13.44
- w14 MLO_recent (2386,1298) 0.50
+ w15 CC_recent (1426,2482) 7.16
- w15 CC_recent (1423,2466) 11.12
- w15 MLO_recent (1764,2260) 6.86
+ w17 CC_recent (1681,1506) 1.56
- w17 CC_recent (1705,1502) 3.63
+ w17 MLO_recent (2417,1559) 1.56
- w17 MLO_recent (2994,1627) 0.15
- w17 MLO_recent (2524,1457) 3.63
+ w18 CC_recent (2006,1803) 4.25
+ w18 CC_recent (1451,2039) 2.77
+ w18 CC_recent (2922,2209) 2.17
+ w18 CC_recent (1630,1674) 0.68
+ w18 MLO_recent (1986,2198) 1.09
+ w18 MLO_recent (1595,2058) 2.77
- w18 MLO_recent (1975,2220) 0.53
- w18 MLO_recent (1597,2055) 0.48
+ w19 MLO_recent (1105,2684) 3.74
+ w20 CC_recent (2939,1885) 2.62
+ w20 CC_recent (1021,2355) 1.81
+ w20 CC_recent (3605,3188) 1.79
+ w20 MLO_recent (3362,2024) 2.62
+ w20 MLO_recent (2947,1233) 0.70
+ w20 MLO_recent (3626,2357) 1.81
+ w21 CC_recent (1285,510) 4.35
- w21 CC_recent (1244,514) 8.37
- w21 MLO_recent (3062,1313) 0.83
+ w23 CC_recent (1383,2489) 19.18
+ w23 CC_recent (2271,1156) 5.50
- w23 CC_recent (1387,2467) 15.55
+ w23 MLO_recent (2526,903) 5.50
+ w23 MLO_recent (1809,2128) 19.18
- w23 MLO_recent (2596,940) 1.62
- w23 MLO_recent (1828,2114) 15.55
+ w26 CC_recent (3046,985) 2.44
+ w26 MLO_recent (996,321) 0.08
+ w26 MLO_recent (3065,1565) 0.77
- w27 CC_recent (1804,1790) 2.85
- w27 MLO_recent (2188,1467) 2.85
- w28 CC_recent (2186,100) 0.44
- w28 CC_recent (2158,632) 6.59
+ w28 MLO_recent (1185,551) 0.11
+ w30 CC_recent (1684,579) 3.52
+ w31 CC_recent (2977,3239) 3.77
- w31 CC_recent (1646,2659) 0.47
+ w31 MLO_recent (2650,2565) 1.86
- w31 MLO_recent (2656,2566) 0.47
+ w33 CC_recent (2518,2648) 1.36
+ w33 CC_recent (2939,2539) 1.29
+ w33 CC_recent (1648,2698) 1.73
+ w33 MLO_recent (2994,2444) 0.99
+ w33 MLO_recent (2353,2841) 1.73
- w34 CC_recent (1768,1646) 3.62
- w34 CC_recent (2069,1566) 2.80
- w34 CC_recent (2877,1635) 4.18
+ w36 CC_recent (1445,164) 1.73
+ w36 CC_recent (2344,202) 3.50
+ w36 MLO_recent (2753,256) 3.50
+ w37 CC_recent (1776,927) 1.94
+ w37 MLO_recent (2053,2376) 2.32
- w38 CC_recent (1859,2891) 0.66
```

**s_W_SE_7**: 
```
+ w02 CC_recent (1544,591) 2.02
- w02 CC_recent (1517,580) 3.11
- w03 CC_recent (1222,286) 0.99
+ w07 CC_recent (1661,246) 4.98
- w07 CC_recent (1660,256) 5.96
+ w07 MLO_recent (2612,108) 10.55
- w07 MLO_recent (2612,98) 11.63
- w08 MLO_recent (2623,1323) 2.97
+ w09 CC_recent (891,188) 0.71
- w09 CC_recent (1807,1469) 1.81
- w09 MLO_recent (2018,420) 0.08
- w10 MLO_recent (714,2451) 0.08
- w11 CC_recent (2514,835) 2.87
- w12 CC_recent (3320,2846) 0.74
+ w12 MLO_recent (2554,3078) 0.44
+ w14 CC_recent (1961,427) 7.76
- w14 CC_recent (1962,437) 13.44
- w14 MLO_recent (2386,1298) 0.50
+ w15 CC_recent (1431,2485) 8.11
- w15 CC_recent (1423,2466) 11.12
+ w15 MLO_recent (1770,2278) 5.84
- w15 MLO_recent (1764,2260) 6.86
+ w17 MLO_recent (2525,1449) 3.42
+ w17 MLO_recent (2989,1661) 0.05
- w17 MLO_recent (2994,1627) 0.15
- w17 MLO_recent (2524,1457) 3.63
+ w18 CC_recent (1444,2057) 0.90
+ w18 MLO_recent (2184,1683) 0.84
- w18 MLO_recent (1975,2220) 0.53
- w18 MLO_recent (1597,2055) 0.48
+ w21 CC_recent (1250,522) 12.44
- w21 CC_recent (1244,514) 8.37
- w21 MLO_recent (3062,1313) 0.83
+ w23 MLO_recent (1818,2117) 13.13
- w23 MLO_recent (1828,2114) 15.55
+ w25 CC_recent (2115,1229) 3.78
+ w25 CC_recent (2338,1086) 8.87
- w25 CC_recent (2324,1078) 10.13
+ w25 MLO_recent (2526,1156) 9.13
+ w28 CC_recent (2185,122) 0.17
- w28 CC_recent (2186,100) 0.44
- w28 MLO_recent (2227,864) 6.59
- w34 CC_recent (2069,1566) 2.80
- w34 CC_recent (2877,1635) 4.18
```

**s_G1_0.7**: 
```
- w02 CC_recent (1517,580) 3.11
+ w02 MLO_recent (1959,526) 3.03
- w02 MLO_recent (1954,521) 3.11
+ w03 CC_recent (1225,283) 1.27
- w03 CC_recent (1222,286) 0.99
- w09 CC_recent (1807,1469) 1.81
- w09 MLO_recent (2018,420) 0.08
- w10 MLO_recent (714,2451) 0.08
- w12 CC_recent (3320,2846) 0.74
+ w14 CC_recent (1962,435) 16.75
- w14 CC_recent (1962,437) 13.44
+ w14 MLO_recent (3210,193) 13.01
+ w14 MLO_recent (2680,385) 16.75
- w14 MLO_recent (2681,333) 13.44
+ w15 MLO_recent (2119,3264) 0.90
+ w17 MLO_recent (3022,1628) 1.41
- w17 MLO_recent (2994,1627) 0.15
- w18 MLO_recent (1597,2055) 0.48
+ w19 MLO_recent (1357,2960) 5.04
- w19 MLO_recent (1351,2940) 8.92
+ w20 CC_recent (1027,2189) 0.61
+ w21 CC_recent (1251,515) 10.31
- w21 CC_recent (1244,514) 8.37
- w21 MLO_recent (3062,1313) 0.83
+ w23 MLO_recent (2591,938) 0.98
- w23 MLO_recent (2596,940) 1.62
+ w25 CC_recent (2112,1230) 3.44
+ w25 CC_recent (2335,1090) 11.35
- w25 CC_recent (2324,1078) 10.13
+ w28 CC_recent (2181,174) 1.29
- w28 CC_recent (2186,100) 0.44
- w34 CC_recent (2069,1566) 2.80
- w34 CC_recent (2877,1635) 4.18
+ w36 MLO_recent (2468,444) 0.40
+ w38 CC_recent (2152,2354) 0.13
```

**s_G1_1.4**: 
```
- w01 MLO_recent (1430,2724) 4.14
+ w02 CC_recent (1539,603) 0.89
- w02 CC_recent (1517,580) 3.11
- w02 MLO_recent (1954,521) 3.11
- w03 CC_recent (1222,286) 0.99
+ w06 CC_recent (2316,1404) 0.18
+ w07 CC_recent (1661,246) 6.61
- w07 CC_recent (1660,256) 5.96
+ w08 MLO_recent (2626,1322) 3.07
- w08 MLO_recent (2623,1323) 2.97
- w09 CC_recent (1807,1469) 1.81
- w09 MLO_recent (2018,420) 0.08
+ w10 MLO_recent (2282,2116) 0.96
- w10 MLO_recent (714,2451) 0.08
- w11 CC_recent (2514,835) 2.87
- w12 CC_recent (3320,2846) 0.74
+ w14 CC_recent (1959,432) 4.75
- w14 CC_recent (1962,437) 13.44
+ w15 MLO_recent (1771,2281) 3.84
- w15 MLO_recent (1764,2260) 6.86
- w17 CC_recent (1705,1502) 3.63
+ w17 MLO_recent (3003,1653) 0.50
- w17 MLO_recent (2994,1627) 0.15
- w17 MLO_recent (2524,1457) 3.63
- w18 MLO_recent (1975,2220) 0.53
- w18 MLO_recent (1597,2055) 0.48
+ w21 CC_recent (2552,1389) 0.17
+ w21 CC_recent (1248,511) 6.02
- w21 CC_recent (1244,514) 8.37
+ w23 MLO_recent (1812,2126) 15.54
+ w23 MLO_recent (2611,949) 1.11
- w23 MLO_recent (2596,940) 1.62
- w23 MLO_recent (1828,2114) 15.55
+ w25 CC_recent (2359,1106) 10.49
- w25 CC_recent (2324,1078) 10.13
+ w25 MLO_recent (2150,1183) 10.32
+ w25 MLO_recent (2526,1156) 10.31
- w34 CC_recent (2069,1566) 2.80
- w34 CC_recent (2877,1635) 4.18
+ w38 CC_recent (2150,2354) 1.93
+ w38 MLO_recent (2386,2173) 1.93
+ w38 MLO_recent (2682,2338) 0.77
```

**s_H0_2.0**: 
```
- w10 MLO_recent (714,2451) 0.08
+ w18 CC_recent (1445,2054) 1.55
+ w23 MLO_recent (1814,2123) 14.84
- w23 MLO_recent (1828,2114) 15.55
```

**s_H0_3.0**: none

**s_H1_1.0**: 
```
+ w01 MLO_recent (2204,2322) 0.26
+ w02 CC_recent (1547,588) 6.19
- w02 CC_recent (1517,580) 3.11
+ w02 MLO_recent (185,491) 0.53
+ w02 MLO_recent (430,496) 1.98
- w02 MLO_recent (406,485) 3.12
+ w06 CC_recent (2314,1403) 0.93
+ w07 CC_recent (1660,246) 5.99
- w07 CC_recent (1660,256) 5.96
- w08 MLO_recent (2623,1323) 2.97
+ w09 CC_recent (1816,1489) 0.88
- w09 CC_recent (1807,1469) 1.81
- w10 MLO_recent (714,2451) 0.08
+ w11 MLO_recent (1491,1356) 1.97
+ w11 MLO_recent (2483,1165) 1.42
- w12 CC_recent (3320,2846) 0.74
+ w14 MLO_recent (2678,364) 12.91
- w14 MLO_recent (2681,333) 13.44
- w14 MLO_recent (2386,1298) 0.50
+ w17 MLO_recent (2523,1453) 3.62
+ w17 MLO_recent (2985,1627) 1.40
- w17 MLO_recent (2994,1627) 0.15
- w17 MLO_recent (2524,1457) 3.63
+ w21 CC_recent (1248,515) 7.98
- w21 CC_recent (1244,514) 8.37
+ w23 MLO_recent (1815,2122) 15.98
- w23 MLO_recent (1828,2114) 15.55
+ w25 CC_recent (2112,1230) 3.26
+ w25 CC_recent (2334,1082) 9.83
- w25 CC_recent (2324,1078) 10.13
+ w27 CC_recent (1866,2062) 1.04
+ w34 CC_recent (1726,1666) 3.96
- w34 CC_recent (1768,1646) 3.62
- w34 CC_recent (2069,1566) 2.80
+ w38 CC_recent (1690,2392) 1.05
```

**s_H1_2.0**: 
```
+ w02 CC_recent (1547,588) 2.72
- w02 CC_recent (1517,580) 3.11
+ w02 MLO_recent (185,491) 0.25
+ w07 CC_recent (1660,246) 5.95
- w07 CC_recent (1660,256) 5.96
- w10 MLO_recent (714,2451) 0.08
- w12 CC_recent (3320,2846) 0.74
+ w14 MLO_recent (2756,1064) 1.55
+ w14 MLO_recent (2384,1297) 0.08
+ w14 MLO_recent (2682,376) 16.68
- w14 MLO_recent (2681,333) 13.44
- w14 MLO_recent (2386,1298) 0.50
+ w15 CC_recent (1430,2476) 10.26
- w15 CC_recent (1423,2466) 11.12
+ w15 MLO_recent (2122,3264) 2.08
+ w17 CC_recent (1694,1510) 3.37
- w17 CC_recent (1705,1502) 3.63
+ w17 MLO_recent (2527,1452) 3.37
+ w17 MLO_recent (2980,1625) 0.30
- w17 MLO_recent (2994,1627) 0.15
- w17 MLO_recent (2524,1457) 3.63
+ w18 CC_recent (1443,2057) 2.17
- w18 MLO_recent (1597,2055) 0.48
+ w21 CC_recent (1245,512) 8.18
- w21 CC_recent (1244,514) 8.37
+ w28 CC_recent (2184,128) 0.75
- w28 CC_recent (2186,100) 0.44
- w34 CC_recent (1768,1646) 3.62
- w34 CC_recent (2877,1635) 4.18
+ w36 MLO_recent (2468,444) 0.10
```

**s_LS_small**: 
```
+ w02 CC_recent (1520,625) 2.37
- w02 CC_recent (1517,580) 3.11
+ w02 MLO_recent (490,490) 1.27
- w02 MLO_recent (406,485) 3.12
+ w07 CC_recent (1661,246) 4.22
- w07 CC_recent (1660,256) 5.96
+ w08 MLO_recent (2626,1323) 0.96
- w08 MLO_recent (2623,1323) 2.97
- w09 CC_recent (1807,1469) 1.81
+ w10 MLO_recent (768,2460) 0.00
- w10 MLO_recent (714,2451) 0.08
+ w11 MLO_recent (2484,1175) 1.60
- w12 CC_recent (3320,2846) 0.74
+ w14 MLO_recent (2371,1293) 0.15
+ w14 MLO_recent (2678,383) 13.79
- w14 MLO_recent (2681,333) 13.44
- w14 MLO_recent (2386,1298) 0.50
+ w15 MLO_recent (1966,2038) 0.18
- w15 MLO_recent (1764,2260) 6.86
+ w17 MLO_recent (2526,1452) 3.38
- w17 MLO_recent (2994,1627) 0.15
- w17 MLO_recent (2524,1457) 3.63
+ w18 CC_recent (1452,2054) 1.63
- w18 MLO_recent (1975,2220) 0.53
- w18 MLO_recent (1597,2055) 0.48
+ w21 CC_recent (1265,515) 9.04
- w21 CC_recent (1244,514) 8.37
+ w23 CC_recent (2077,2016) 0.16
+ w24 MLO_recent (2745,1915) 0.46
+ w25 CC_recent (2112,1230) 3.26
+ w25 CC_recent (2336,1086) 10.33
- w25 CC_recent (2324,1078) 10.13
+ w25 MLO_recent (2550,914) 14.39
+ w25 MLO_recent (2526,1156) 12.61
- w25 MLO_recent (2561,939) 15.37
+ w26 CC_recent (1776,1750) 0.11
+ w27 CC_recent (1863,2064) 0.04
+ w28 CC_recent (2182,155) 0.92
- w28 CC_recent (2186,100) 0.44
- w31 CC_recent (1646,2659) 0.47
- w31 MLO_recent (2656,2566) 0.47
- w34 CC_recent (2877,1635) 4.18
+ w38 CC_recent (1694,2392) 0.78
```

**s_LS_large**: 
```
+ w02 CC_recent (1520,625) 3.29
- w02 CC_recent (1517,580) 3.11
+ w03 CC_recent (1221,285) 2.58
- w03 CC_recent (1222,286) 0.99
+ w07 CC_recent (1660,246) 6.50
- w07 CC_recent (1660,256) 5.96
- w08 CC_recent (2804,1209) 2.97
+ w08 MLO_recent (2626,1322) 0.10
- w08 MLO_recent (2623,1323) 2.97
+ w10 MLO_recent (2276,2115) 0.75
+ w10 MLO_recent (772,2463) 1.87
- w10 MLO_recent (714,2451) 0.08
- w12 CC_recent (3320,2846) 0.74
+ w13 MLO_recent (2162,692) 0.19
+ w14 MLO_recent (2680,376) 15.52
- w14 MLO_recent (2681,333) 13.44
- w14 MLO_recent (2386,1298) 0.50
- w15 MLO_recent (1764,2260) 6.86
+ w17 CC_recent (1630,1364) 3.76
- w17 CC_recent (1705,1502) 3.63
+ w18 CC_recent (2013,1807) 1.03
+ w18 CC_recent (1443,2057) 2.17
+ w20 CC_recent (517,3322) 0.06
+ w21 CC_recent (1275,523) 7.12
- w21 CC_recent (1244,514) 8.37
+ w23 CC_recent (1942,1196) 2.16
+ w23 MLO_recent (2590,937) 2.16
- w23 MLO_recent (2596,940) 1.62
+ w25 CC_recent (2328,1091) 8.23
- w25 CC_recent (2324,1078) 10.13
+ w25 MLO_recent (2519,869) 15.84
- w25 MLO_recent (2561,939) 15.37
+ w27 CC_recent (1866,2062) 1.09
+ w28 CC_recent (2184,128) 0.73
- w28 CC_recent (2186,100) 0.44
+ w29 MLO_recent (534,2685) 0.91
- w34 CC_recent (2069,1566) 2.80
- w34 CC_recent (2877,1635) 4.18
+ w35 CC_recent (3392,2333) 0.09
+ w36 MLO_recent (2468,444) 0.39
+ w37 MLO_recent (2035,2358) 0.81
+ w38 CC_recent (2150,2356) 1.14
+ w38 CC_recent (1690,2392) 3.19
```

**s_RB_16**: 
```
+ w23 MLO_recent (2588,937) 2.32
- w23 MLO_recent (2596,940) 1.62
```

**s_RB_36**: none

**s_MASK_WIN_21**: 
```
- w09 CC_recent (1807,1469) 1.81
- w10 MLO_recent (714,2451) 0.08
+ w14 MLO_recent (2759,1058) 0.66
+ w14 MLO_recent (2679,389) 14.12
- w14 MLO_recent (2681,333) 13.44
- w17 MLO_recent (2994,1627) 0.15
+ w18 CC_recent (1445,2054) 1.50
- w18 MLO_recent (1597,2055) 0.48
+ w38 CC_recent (1702,2396) 0.02
```

**s_MASK_WIN_45**: 
```
+ w10 MLO_recent (2278,2117) 2.94
+ w10 MLO_recent (705,2448) 0.02
- w10 MLO_recent (714,2451) 0.08
+ w17 CC_recent (1623,1363) 2.72
- w17 CC_recent (1705,1502) 3.63
+ w17 MLO_recent (2525,1453) 2.72
+ w17 MLO_recent (2985,1627) 0.03
- w17 MLO_recent (2994,1627) 0.15
- w17 MLO_recent (2524,1457) 3.63
+ w18 CC_recent (1445,2054) 1.47
- w18 MLO_recent (1597,2055) 0.48
+ w23 MLO_recent (1814,2123) 14.59
- w23 MLO_recent (1828,2114) 15.55
+ w25 MLO_recent (2526,1156) 13.46
+ w25 MLO_recent (1326,1172) 12.23
+ w36 MLO_recent (2468,444) 0.13
```

**s_MARGIN_MM_1.5**: 
```
+ w10 MLO_recent (2278,2117) 2.89
+ w23 MLO_recent (1814,2123) 14.85
- w23 MLO_recent (1828,2114) 15.55
+ w25 MLO_recent (1326,1172) 12.22
+ w36 MLO_recent (2468,444) 0.12
```

**s_MARGIN_MM_3.0**: 
```
- w10 MLO_recent (714,2451) 0.08
- w18 MLO_recent (1597,2055) 0.48
```

**s_B_RATIO_1.0**: 
```
- w18 MLO_recent (1597,2055) 0.48
```

**s_B_RATIO_1.5**: 
```
+ w18 CC_recent (1445,2054) 1.56
```

**s_T0_3.5**: 
```
+ w02 MLO_recent (1954,495) 0.80
+ w02 MLO_recent (405,485) 1.47
- w02 MLO_recent (1954,521) 3.11
- w02 MLO_recent (406,485) 3.12
- w09 CC_recent (1807,1469) 1.81
+ w10 MLO_recent (2278,2118) 0.81
- w10 MLO_recent (714,2451) 0.08
+ w11 MLO_recent (1498,1360) 2.10
+ w14 MLO_recent (2759,1058) 0.59
+ w14 MLO_recent (2677,389) 14.14
- w14 MLO_recent (2681,333) 13.44
+ w17 MLO_recent (2525,1453) 2.27
- w17 MLO_recent (2994,1627) 0.15
- w17 MLO_recent (2524,1457) 3.63
+ w18 CC_recent (1449,2032) 1.08
- w18 MLO_recent (1975,2220) 0.53
- w18 MLO_recent (1597,2055) 0.48
+ w21 CC_recent (1275,515) 6.45
- w21 CC_recent (1244,514) 8.37
+ w25 MLO_recent (2534,1151) 12.77
- w34 CC_recent (1768,1646) 3.62
- w34 CC_recent (2069,1566) 2.80
+ w36 MLO_recent (2468,444) 0.27
+ w38 MLO_recent (2299,2674) 1.08
```

**s_T0_5.0**: 
```
+ w02 CC_recent (1523,590) 3.06
- w02 CC_recent (1517,580) 3.11
+ w02 MLO_recent (1964,559) 3.06
- w02 MLO_recent (1954,521) 3.11
+ w07 CC_recent (1661,247) 4.41
- w07 CC_recent (1660,256) 5.96
+ w09 CC_recent (1779,1486) 0.74
- w09 CC_recent (1807,1469) 1.81
- w09 MLO_recent (2018,420) 0.08
+ w10 MLO_recent (2278,2117) 2.94
- w10 MLO_recent (714,2451) 0.08
+ w11 MLO_recent (1491,1356) 3.21
+ w14 MLO_recent (2384,1297) 0.10
+ w14 MLO_recent (2680,376) 16.92
- w14 MLO_recent (2681,333) 13.44
- w14 MLO_recent (2386,1298) 0.50
+ w18 CC_recent (1440,2057) 3.44
+ w21 CC_recent (1253,514) 8.61
- w21 CC_recent (1244,514) 8.37
+ w23 CC_recent (1387,2477) 17.33
- w23 CC_recent (1387,2467) 15.55
+ w25 CC_recent (1934,887) 19.15
+ w25 CC_recent (2112,1230) 4.30
- w25 CC_recent (1924,876) 18.78
- w25 CC_recent (2324,1078) 10.13
+ w25 MLO_recent (2534,1151) 13.59
+ w25 MLO_recent (1326,1172) 12.36
+ w27 CC_recent (1866,2062) 0.90
+ w28 MLO_recent (2237,874) 7.52
- w28 MLO_recent (2227,864) 6.59
- w34 CC_recent (2069,1566) 2.80
+ w36 MLO_recent (2468,444) 0.81
+ w38 CC_recent (1690,2392) 0.97
```

## Notes

**Settable constants in the copy** (diff against `operators/final`, nothing else changed):
- `detect.py`: added `G1 = 1.0` used in `anamorphosis` (`S = ndi.gaussian_filter(c, G1)`; the 2.0 and 8.0 untouched) and
  `MASK_WIN = 31` used in `breast_mask` (`ndi.uniform_filter(..., MASK_WIN)`). Both are module globals read at call time; no
  default argument and no import-time derived value uses them. `W_SE` (read as `w = W_SE` inside `grains`), `H0`, `H1`, `LS`, `RB`,
  `MARGIN_MM` are likewise read at call time inside `grains` (no default arguments of `detect` capture them).
- `particles.py`: added `B_RATIO = 1.25` used in `score` (`fits[(k-1, L)][1]*B_RATIO`). `T0` was captured as a default argument
  (`def tail_fit(v, t0=T0)`), so setting `particles.T0` would have changed only `score`'s `(v-T0)/b` and not the tail fit; in the copy
  `tail_fit(v, t0=None)` reads `T0` at call time when `t0` is None (identical behaviour at the default; `score` calls `tail_fit(v)`).
- Baseline identity (`s_base` = delivered run, no differing region) confirms the copy behaves as the delivered operator at defaults.

**Detect constants read at later stages**: none of the swept ones. Outside `detect.py` the only names imported from `detect` are
`C`, `N_OCT` (`particles.py`) and `grains`, `C` (`operator.py`); `groups.py`, `morpho.py`, `temporal.py`, `views.py` do not import
`detect`. `MARGIN_MM`, `W_SE`, `H0`, `H1`, `LS`, `RB`, `G1`, `MASK_WIN` are used only inside `detect.grains` and its callees
(`operator.D_ZONE = 6.0` is a separate constant). Hence detect constants were passed to `k20_grains.py` only, and `r2_run.py` received
no `detect.*` setting; `particles.B_RATIO` / `particles.T0` were passed to `r2_run.py` only, on the `s_base` grain tables.

**Failures**: none. All values ran as specified (MASK_WIN 21 and 45 are odd; `uniform_filter` has no parity requirement anyway);
no traceback and no `operator:` error message in any log; 38/38 grain tables and outputs for every config.

**Grain counts** (total grains over the 152 images, from the `k20_grains.py` logs):
s_base 4837500 | s_W_SE_3 135502 | s_W_SE_7 5127934 | s_G1_0.7 6807964 | s_G1_1.4 4325410 | s_H0_2.0 7386363 | s_H0_3.0 3061199 |
s_H1_1.0 3933882 | s_H1_2.0 5541365 | s_LS_small 4837500 | s_LS_large 4837500 | s_RB_16 4837500 | s_RB_36 4837500 |
s_MASK_WIN_21 4841440 | s_MASK_WIN_45 4829868 | s_MARGIN_MM_1.5 4859845 | s_MARGIN_MM_3.0 4803652 (particles configs use the s_base tables)

**Commands** (from the lab root `/lab`, `OMP_NUM_THREADS=1 NUMBA_NUM_THREADS=1` (also OPENBLAS/MKL=1),
`xargs -P 4`, one config at a time):
- driver `work/scripts/k20_all.sh` (list of configs) calling `work/scripts/k20_sweep.sh tag grtag "grain sets" "run sets"`, which runs
  - `python work/scripts/k20_grains.py <grtag> <w> [NAME=value]` for w01..w38 (only if `work/r2/gr_<grtag>/` is incomplete),
  - `python work/scripts/r2_run.py <tag> <grtag> <w> opdir=work/r2/sweep/op [particles.NAME=value]` for w01..w38,
  - `python work/scripts/r2_eval.py work/r2/out_<tag> work/final_out > work/r2/sweep/eval_<tag>.txt`.
- baseline: `k20_sweep.sh s_base s_base "" ""`. Configs: `s_W_SE_3 "W_SE=3"`, `s_W_SE_7 "W_SE=7"`, `s_G1_0.7 "G1=0.7"`,
  `s_G1_1.4 "G1=1.4"`, `s_H0_2.0 "H0=2.0"`, `s_H0_3.0 "H0=3.0"`, `s_H1_1.0 "H1=1.0"`, `s_H1_2.0 "H1=2.0"`,
  `s_LS_small "LS=(6.0,11.0,22.0)"`, `s_LS_large "LS=(11.0,21.0,42.0)"`, `s_RB_16 "RB=16"`, `s_RB_36 "RB=36"`,
  `s_MASK_WIN_21 "MASK_WIN=21"`, `s_MASK_WIN_45 "MASK_WIN=45"`, `s_MARGIN_MM_1.5 "MARGIN_MM=1.5"`, `s_MARGIN_MM_3.0 "MARGIN_MM=3.0"`
  (grain tag = config tag); `s_B_RATIO_1.0 / s_B_RATIO_1.5 / s_T0_3.5 / s_T0_5.0` with grain tag `s_base` and run sets
  `particles.B_RATIO=1.0 / 1.5`, `particles.T0=3.5 / 5.0`.
- table: `python work/scripts/k20_tab.py s_base s_W_SE_3 ... s_T0_5.0 > work/r2/sweep/k20_tab.txt` (woman-level decision computed
  from `work/r2/out_<tag>/*.pkl` vs `work/final_out/*.pkl`; added/removed = the `+`/`-` lines of `eval_<tag>.txt` on `*_recent`).
- outputs: grain tables `work/r2/gr_s_*/`, operator outputs `work/r2/out_s_*/`, evaluations `work/r2/sweep/eval_s_*.txt`,
  per-config logs `work/r2/sweep/log_s_*.txt`, driver log `work/r2/sweep/k20_all.log`.

**Run times** (wall, shared machine, 4 processes): whole sweep 19:17-22:40 (baseline 19:17-19:30, sweep 19:30:54-22:39:44).
Grains per config 207-507 s for 38 women (per woman median 19-42 s, max 36-119 s; slowest `s_MASK_WIN_45`, median 42 s, max 119 s);
`r2_run.py` 19-116 s per config for 38 women (operator time per woman median 0-2 s, max 1-5 s); `r2_eval.py` 115-558 s per config
(particles configs 442-558 s). Disk: about 0.7 GB per grain directory
(`gr_s_W_SE_3` 34 MB), 37 GB free at the end.
