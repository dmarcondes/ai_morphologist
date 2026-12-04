# P3 - catalogue of bodies by colour, likelihood-ratio form (leave one session out)

Script: `reviews/P3_cat_lr.py` (reads the feature cache of `reviews/P3_cat_colour.py extract`). All numbers below are produced by it. Variant N1/F1, frame scale k, cached centre refinement (N1 refinement), catalogue and ridged Sigma_w exactly as in `reviews/P3_cat_colour.py`.

## Sanity

- Lab run reproduction: missed AP 90, AT 61, answers on no box 142 (brief 90 / 61 / 142).
- Object labels: morning: boxed 880, unboxed mine 508, non-mine 52864; noon: boxed 905, unboxed mine 453, non-mine 57818; afternoon: boxed 521, unboxed mine 218, non-mine 42667.

## Catalogue entries and the "far" subset

Far = mu_e' Sigma_w^-1 mu_e >= 9 (at least 3 Mahalanobis units from 0 = the training frames' median colour).

| held-out | n entries | n far | far entries (label class, d to 0) | not far (label, d) |
|---|---|---|---|---|
| morning | 37 | 23 | noon:14 at_plastic 3.8, noon:16 at_plastic 5.6, noon:11 at_plastic 12.7, noon:10 at_plastic 10.3, noon:8 at_plastic 4.4, noon:7 at_metal 3.1, noon:2 ap_plastic 3.2, noon:6 at_plastic 7.0, noon:5 at_plastic 6.6, noon:4 ap_plastic 3.6, noon:3 ap_plastic 4.7, noon:0 ap_metal 5.2, noon:1 ap_plastic 4.6, afternoon:4 at_plastic 4.3, afternoon:6 at_plastic 11.1, afternoon:13 at_plastic 6.4, afternoon:17 ap_plastic 10.4, afternoon:20 ap_metal 4.9, afternoon:7 at_plastic 17.2, afternoon:11 at_plastic 4.6, afternoon:0 ap_plastic 4.6, afternoon:9 at_plastic 7.2, afternoon:10 at_plastic 6.7 | noon:12 0.8, noon:17 2.8, noon:13 1.4, noon:9 2.2, noon:15 1.4, afternoon:5 1.7, afternoon:3 2.2, afternoon:8 0.9, afternoon:12 1.0, afternoon:16 1.5, afternoon:14 2.3, afternoon:2 2.9, afternoon:15 2.8, afternoon:1 2.8 |
| noon | 34 | 18 | morning:8 at_plastic 3.5, morning:2 at_plastic 3.2, morning:3 at_plastic 4.4, morning:1 at_plastic 3.9, morning:18 ap_metal 5.5, morning:11 at_metal 5.2, morning:6 at_plastic 4.9, morning:7 at_plastic 11.9, morning:5 at_plastic 4.6, morning:12 ap_plastic 8.9, morning:4 at_plastic 9.8, afternoon:6 at_plastic 4.6, afternoon:13 at_plastic 4.3, afternoon:20 ap_metal 3.4, afternoon:7 at_plastic 8.7, afternoon:11 at_plastic 3.3, afternoon:9 at_plastic 4.4, afternoon:10 at_plastic 4.3 | morning:9 2.3, morning:10 2.0, morning:21 1.6, morning:0 2.4, afternoon:4 2.8, afternoon:5 0.6, afternoon:3 1.1, afternoon:8 0.4, afternoon:12 0.5, afternoon:16 0.9, afternoon:17 3.0, afternoon:14 1.3, afternoon:2 1.7, afternoon:15 2.0, afternoon:0 2.0, afternoon:1 1.7 |
| afternoon | 33 | 19 | morning:8 at_plastic 4.0, morning:2 at_plastic 3.8, morning:3 at_plastic 5.1, morning:1 at_plastic 4.6, morning:18 ap_metal 6.3, morning:11 at_metal 5.9, morning:6 at_plastic 5.7, morning:7 at_plastic 13.5, morning:5 at_plastic 5.2, morning:12 ap_plastic 10.1, morning:4 at_plastic 11.2, noon:16 at_plastic 4.6, noon:11 at_plastic 7.4, noon:10 at_plastic 4.9, noon:8 at_plastic 3.6, noon:6 at_plastic 5.4, noon:5 at_plastic 5.0, noon:3 ap_plastic 3.1, noon:0 ap_metal 4.3 | morning:9 2.7, morning:10 2.2, morning:21 1.9, morning:0 2.8, noon:12 0.4, noon:17 2.4, noon:14 3.0, noon:13 0.8, noon:9 1.2, noon:15 1.0, noon:7 1.8, noon:2 2.2, noon:4 1.8, noon:1 2.8 |

## a. AUC, best in-box object per box vs non-mine objects

Positives: per target box the in-box (+2 px) object with the highest value of the score in question; negatives: all non-mine objects. Restricted: only objects with lab score in [-6, +3] (best in-box object chosen among those).


### all objects

| score | morning AT | morning AP | noon AT | noon AP | afternoon AT | afternoon AP | pooled AT | pooled AP |
|---|---|---|---|---|---|---|---|---|
| lab score | 0.999 | 0.992 | 1.000 | 0.997 | 0.983 | 0.995 | 0.996 | 0.996 |
| S_lr | 0.541 | 0.630 | 0.961 | 0.951 | 0.919 | 0.876 | 0.753 | 0.856 |
| S_rare | 0.868 | 0.900 | 0.951 | 0.932 | 0.937 | 0.871 | 0.917 | 0.891 |
| S_lr_far | 0.568 | 0.606 | 0.907 | 0.931 | 0.902 | 0.872 | 0.760 | 0.847 |

Counts (pooled): AT boxes with an object 1363, AP 396, non-mine objects 153349.

### restricted to lab score in [-6, +3]

| score | morning AT | morning AP | noon AT | noon AP | afternoon AT | afternoon AP | pooled AT | pooled AP |
|---|---|---|---|---|---|---|---|---|
| lab score | 0.939 | 0.954 | 0.489 | 0.923 | 0.805 | 0.957 | 0.856 | 0.937 |
| S_lr | 0.436 | 0.481 | 0.693 | 0.867 | 0.787 | 0.842 | 0.498 | 0.755 |
| S_rare | 0.845 | 0.929 | 0.778 | 0.841 | 0.874 | 0.794 | 0.857 | 0.813 |
| S_lr_far | 0.463 | 0.470 | 0.796 | 0.861 | 0.849 | 0.822 | 0.594 | 0.758 |

Counts (pooled): AT boxes with an object 161, AP 168, non-mine objects 53398.

### a2. AUC by site of the held-out session (all objects)

Per site: its target boxes (`box_sites`) in the held-out session; positive = best in-box object under the score; negatives = non-mine objects of the frames where the site is boxed. Entry = most frequent catalogue entry giving S_lr at the positives.

| site | class | n boxes | AUC S_lr | AUC S_rare | AUC S_lr_far | AUC lab | most frequent S_lr entry |
|---|---|---|---|---|---|---|---|
| morning:0 | at_plastic | 38 | 0.851 | 0.807 | 0.894 | 1.000 | afternoon:4 (14/38) |
| morning:1 | at_plastic | 45 | 0.638 | 0.748 | 0.716 | 1.000 | afternoon:9 (42/45) |
| morning:2 | at_plastic | 47 | 0.955 | 0.828 | 0.964 | 1.000 | afternoon:13 (13/47) |
| morning:3 | at_plastic | 51 | 0.908 | 0.755 | 0.934 | 1.000 | afternoon:10 (26/51) |
| morning:4 | at_plastic | 46 | 0.742 | 0.998 | 0.760 | 1.000 | afternoon:7 (27/46) |
| morning:5 | at_plastic | 44 | 0.165 | 0.970 | 0.186 | 1.000 | afternoon:17 (15/44) |
| morning:6 | at_plastic | 45 | 0.191 | 0.950 | 0.185 | 1.000 | noon:10 (12/45) |
| morning:7 | at_plastic | 45 | 0.022 | 1.000 | 0.022 | 1.000 | afternoon:20 (19/45) |
| morning:8 | at_plastic | 52 | 0.411 | 0.925 | 0.441 | 1.000 | noon:11 (18/52) |
| morning:9 | at_plastic | 52 | 0.423 | 0.580 | 0.469 | 0.998 | afternoon:9 (14/52) |
| morning:10 | at_metal | 50 | 0.653 | 0.923 | 0.675 | 0.993 | noon:3 (28/50) |
| morning:11 | at_metal | 48 | 0.347 | 0.982 | 0.362 | 1.000 | afternoon:14 (14/48) |
| morning:12 | ap_plastic | 15 | 0.278 | 0.999 | 0.251 | 0.988 | noon:14 (5/15) |
| morning:16 | ap_metal | 4 | 0.598 | 0.945 | 0.563 | 1.000 | afternoon:14 (2/4) |
| morning:18 | ap_metal | 9 | 0.866 | 0.987 | 0.908 | 0.998 | noon:11 (7/9) |
| morning:21 | ap_metal | 6 | 0.970 | 0.513 | 0.987 | 1.000 | noon:0 (6/6) |
| morning:22 | ap_metal | 3 | 0.767 | 0.945 | 0.658 | 1.000 | afternoon:14 (3/3) |
| noon:0 | ap_metal | 27 | 0.931 | 0.948 | 0.972 | 0.999 | afternoon:20 (25/27) |
| noon:1 | ap_plastic | 39 | 0.967 | 0.940 | 0.982 | 0.997 | afternoon:1 (19/39) |
| noon:2 | ap_plastic | 30 | 0.985 | 0.983 | 0.750 | 1.000 | afternoon:0 (25/30) |
| noon:3 | ap_plastic | 39 | 0.986 | 0.966 | 0.984 | 1.000 | afternoon:2 (20/39) |
| noon:4 | ap_plastic | 39 | 0.996 | 0.983 | 0.997 | 1.000 | afternoon:1 (17/39) |
| noon:5 | at_plastic | 36 | 1.000 | 0.998 | 1.000 | 1.000 | afternoon:13 (25/36) |
| noon:6 | at_plastic | 41 | 1.000 | 0.999 | 1.000 | 1.000 | afternoon:13 (30/41) |
| noon:7 | at_metal | 50 | 0.967 | 0.945 | 0.867 | 1.000 | afternoon:3 (16/50) |
| noon:8 | at_plastic | 47 | 0.999 | 0.996 | 0.999 | 1.000 | afternoon:11 (41/47) |
| noon:9 | at_plastic | 42 | 0.953 | 0.928 | 0.955 | 0.997 | afternoon:2 (16/42) |
| noon:10 | at_plastic | 41 | 1.000 | 1.000 | 1.000 | 1.000 | afternoon:5 (12/41) |
| noon:11 | at_plastic | 39 | 1.000 | 1.000 | 1.000 | 1.000 | morning:18 (25/39) |
| noon:12 | at_plastic | 38 | 0.685 | 0.810 | 0.365 | 1.000 | afternoon:0 (18/38) |
| noon:13 | at_plastic | 41 | 0.942 | 0.843 | 0.687 | 1.000 | afternoon:16 (9/41) |
| noon:14 | at_plastic | 36 | 0.988 | 0.962 | 0.992 | 1.000 | afternoon:4 (27/36) |
| noon:15 | ap_metal | 27 | 0.804 | 0.763 | 0.840 | 0.999 | afternoon:16 (11/27) |
| noon:16 | at_plastic | 30 | 0.999 | 0.995 | 0.999 | 1.000 | afternoon:13 (22/30) |
| noon:17 | at_metal | 30 | 0.987 | 0.956 | 0.989 | 1.000 | afternoon:15 (28/30) |
| noon:18 | ap_plastic | 2 | 0.605 | 0.321 | 0.626 | 0.832 | afternoon:20 (1/2) |
| noon:20 | ap_metal | 2 | nan | nan | nan | nan | - (0/0) |
| afternoon:0 | ap_plastic | 13 | 0.906 | 0.985 | 0.815 | 1.000 | noon:2 (6/13) |
| afternoon:1 | ap_plastic | 11 | 0.985 | 0.887 | 0.993 | 0.999 | noon:0 (8/11) |
| afternoon:2 | ap_plastic | 20 | 0.940 | 0.877 | 0.978 | 0.996 | noon:0 (12/20) |
| afternoon:3 | at_plastic | 14 | 0.912 | 0.911 | 0.971 | 1.000 | noon:1 (6/13) |
| afternoon:4 | at_plastic | 21 | 0.991 | 0.936 | 0.993 | 1.000 | noon:14 (11/21) |
| afternoon:5 | at_plastic | 20 | 0.931 | 0.803 | 0.732 | 1.000 | noon:15 (13/20) |
| afternoon:6 | at_plastic | 20 | 1.000 | 1.000 | 1.000 | 1.000 | noon:10 (10/20) |
| afternoon:7 | at_plastic | 22 | 1.000 | 1.000 | 1.000 | 1.000 | morning:4 (8/22) |
| afternoon:8 | ap_metal | 14 | 0.974 | 0.877 | 0.987 | 1.000 | noon:0 (12/14) |
| afternoon:9 | at_plastic | 28 | 0.997 | 0.988 | 0.998 | 0.996 | noon:5 (12/27) |
| afternoon:10 | at_plastic | 22 | 0.998 | 0.989 | 0.999 | 0.992 | noon:6 (11/22) |
| afternoon:11 | at_plastic | 31 | 0.992 | 0.976 | 0.996 | 0.995 | noon:16 (12/31) |
| afternoon:12 | at_plastic | 30 | 0.437 | 0.823 | 0.411 | 1.000 | noon:12 (20/30) |
| afternoon:13 | at_plastic | 31 | 0.998 | 0.992 | 0.999 | 0.997 | noon:5 (13/31) |
| afternoon:14 | ap_plastic | 29 | 0.787 | 0.748 | 0.717 | 1.000 | noon:15 (10/29) |
| afternoon:15 | at_metal | 32 | 0.961 | 0.945 | 0.985 | 0.992 | noon:17 (27/32) |
| afternoon:16 | ap_metal | 13 | 0.545 | 0.778 | 0.755 | 1.000 | morning:21 (4/13) |
| afternoon:17 | ap_plastic | 13 | 1.000 | 1.000 | 1.000 | 1.000 | noon:2 (7/13) |
| afternoon:18 | ap_plastic | 1 | 0.953 | 0.629 | 0.329 | 0.998 | morning:21 (1/1) |
| afternoon:19 | ap_plastic | 1 | 0.795 | 0.698 | 0.953 | 0.976 | noon:0 (1/1) |
| afternoon:20 | ap_metal | 7 | 0.916 | 0.967 | 0.682 | 0.995 | noon:12 (5/7) |

## b. In-frame rank of the boxes the lab misses

rank = number of non-mine objects of the frame scoring higher than the box's best in-box object (under that score); no object in the box -> rank infinity. Cell: n missed: rank<1 / <3 / <5.

| score | morning AT | morning AP | morning all | noon AT | noon AP | noon all | afternoon AT | afternoon AP | afternoon all | pooled AT | pooled AP | pooled all | morning:10 | noon:15 | noon:1 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| lab score | 42: 12/20/24 | 19: 4/10/13 | 61: 16/30/37 | 2: 0/0/1 | 50: 20/31/39 | 52: 20/31/40 | 17: 3/7/8 | 21: 7/10/12 | 38: 10/17/20 | 61: 15/27/33 | 90: 31/51/64 | 151: 46/78/97 | 28: 4/10/14 | 14: 8/12/14 | 15: 3/7/10 |
| S_lr | 42: 0/1/1 | 19: 1/1/1 | 61: 1/2/2 | 2: 0/0/0 | 50: 1/1/3 | 52: 1/1/3 | 17: 0/2/4 | 21: 1/2/4 | 38: 1/4/8 | 61: 0/3/5 | 90: 3/4/8 | 151: 3/7/13 | 28: 0/1/1 | 14: 0/0/0 | 15: 0/0/0 |
| S_rare | 42: 2/5/8 | 19: 8/12/12 | 61: 10/17/20 | 2: 0/0/0 | 50: 1/1/1 | 52: 1/1/1 | 17: 0/0/2 | 21: 1/1/2 | 38: 1/1/4 | 61: 2/5/10 | 90: 10/14/15 | 151: 12/19/25 | 28: 0/3/4 | 14: 0/0/0 | 15: 0/0/0 |
| S_lr_far | 42: 0/1/1 | 19: 1/1/1 | 61: 1/2/2 | 2: 0/0/0 | 50: 1/1/2 | 52: 1/1/2 | 17: 0/1/6 | 21: 0/0/0 | 38: 0/1/6 | 61: 0/2/7 | 90: 2/2/3 | 151: 2/4/10 | 28: 0/1/1 | 14: 0/0/0 | 15: 0/0/0 |

Boxes the lab finds: share with rank < 3.

| score | morning AT | morning AP | noon AT | noon AP | afternoon AT | afternoon AP | pooled AT | pooled AP |
|---|---|---|---|---|---|---|---|---|
| lab score | 1.00 (n=537) | 1.00 (n=28) | 1.00 (n=481) | 1.00 (n=173) | 1.00 (n=285) | 1.00 (n=108) | 1.00 (n=1303) | 1.00 (n=309) |
| S_lr | 0.16 (n=537) | 0.29 (n=28) | 0.56 (n=481) | 0.57 (n=173) | 0.58 (n=285) | 0.31 (n=108) | 0.40 (n=1303) | 0.46 (n=309) |
| S_rare | 0.20 (n=537) | 0.39 (n=28) | 0.44 (n=481) | 0.43 (n=173) | 0.30 (n=285) | 0.19 (n=108) | 0.31 (n=1303) | 0.34 (n=309) |
| S_lr_far | 0.16 (n=537) | 0.36 (n=28) | 0.57 (n=481) | 0.47 (n=173) | 0.58 (n=285) | 0.31 (n=108) | 0.40 (n=1303) | 0.40 (n=309) |

## c. What-if Z = lab + w * clip(S - q, lo, 10), no fitting

q = 99th percentile of S over the frame's objects. Two-sided: lo = -10; one-sided Z+: lo = 0. Objects closer than 3 px merged (greedy by Z, keep the larger). Answers Z >= 0, +2 px greedy match. Cell: AP missed / AT missed / answers on no box (on unboxed mine, on non-mine). Last two columns: threshold t = lowest Z value with pooled answers-on-no-box <= 142 (bisection over Z values >= -6; FA is not exactly monotone in t) and the pooled errors there.

| score | form | w | morning | noon | afternoon | pooled | t | pooled @ t |
|---|---|---|---|---|---|---|---|---|
| lab (merged) | - | - | 19/42/64(43,21) | 50/2/29(8,21) | 21/17/49(21,28) | 90/61/142(72,70) | 0 | 90/61/142(72,70) |
| S_lr | Z | 0.25 | 22/78/24(20,4) | 63/2/12(4,8) | 27/18/29(11,18) | 112/98/65(35,30) | -1.011 | 83/74/142(71,71) |
| S_lr | Z | 0.5 | 23/131/19(15,4) | 68/3/20(4,16) | 30/18/19(2,17) | 121/152/58(21,37) | -1.370 | 97/105/142(51,91) |
| S_lr | Z | 1.0 | 27/237/11(7,4) | 76/3/52(7,45) | 49/30/34(4,30) | 152/270/97(18,79) | -1.439 | 120/225/142(27,115) |
| S_lr | Z+ | 0.25 | 18/42/64(43,21) | 50/2/31(8,23) | 20/17/52(21,31) | 88/61/147(72,75) | 0.031 | 88/62/142(70,72) |
| S_lr | Z+ | 0.5 | 18/42/65(43,22) | 49/2/41(9,32) | 20/17/58(21,37) | 87/61/164(73,91) | 0.180 | 93/64/142(70,72) |
| S_lr | Z+ | 1.0 | 18/42/66(43,23) | 49/2/77(13,64) | 20/17/80(24,56) | 87/61/223(80,143) | 0.783 | 110/81/142(58,84) |
| S_rare | Z | 0.25 | 12/84/43(29,14) | 70/3/14(3,11) | 29/21/26(10,16) | 111/108/83(42,41) | -0.939 | 92/85/142(65,77) |
| S_rare | Z | 0.5 | 12/128/56(27,29) | 77/3/27(3,24) | 48/27/42(6,36) | 137/158/125(36,89) | -0.297 | 128/148/142(37,105) |
| S_rare | Z | 1.0 | 17/234/179(24,155) | 88/10/83(6,77) | 66/54/80(3,77) | 171/298/342(33,309) | 3.429 | 224/469/142(26,116) |
| S_rare | Z+ | 0.25 | 11/37/77(48,29) | 50/2/35(8,27) | 20/17/55(23,32) | 81/56/167(79,88) | 0.195 | 86/60/142(75,67) |
| S_rare | Z+ | 0.5 | 8/36/94(50,44) | 49/2/53(10,43) | 20/17/79(23,56) | 77/55/226(83,143) | 0.798 | 99/75/142(63,79) |
| S_rare | Z+ | 1.0 | 7/34/224(52,172) | 49/2/112(14,98) | 20/17/124(23,101) | 76/53/460(89,371) | 3.586 | 153/139/142(33,109) |
| S_lr_far | Z | 0.25 | 22/79/23(19,4) | 60/3/14(6,8) | 28/18/20(5,15) | 110/100/57(30,27) | -1.112 | 86/75/142(71,71) |
| S_lr_far | Z | 0.5 | 24/132/18(14,4) | 71/3/21(6,15) | 37/20/20(3,17) | 132/155/59(23,36) | -1.508 | 95/107/142(47,95) |
| S_lr_far | Z | 1.0 | 28/236/10(7,3) | 79/4/50(7,43) | 55/43/31(2,29) | 162/283/91(16,75) | -1.500 | 137/237/142(26,116) |
| S_lr_far | Z+ | 0.25 | 18/42/64(43,21) | 50/2/31(8,23) | 21/17/52(21,31) | 89/61/147(72,75) | 0.031 | 89/62/142(70,72) |
| S_lr_far | Z+ | 0.5 | 18/42/66(43,23) | 49/2/40(9,31) | 21/17/59(21,38) | 88/61/165(73,92) | 0.182 | 94/64/142(70,72) |
| S_lr_far | Z+ | 1.0 | 18/42/66(43,23) | 49/2/74(12,62) | 21/16/76(22,54) | 88/60/216(77,139) | 0.783 | 111/81/142(57,85) |

## d. Calibration: objects above the frame's 99.5th percentile of the score

Cell: n objects: share boxed / unboxed mine / non-mine. (Base rates over all objects in the label line of the Sanity section.)

| score | morning | noon | afternoon | pooled |
|---|---|---|---|---|
| S_lr | 315: 0.30 / 0.01 / 0.70 | 348: 0.73 / 0.01 / 0.26 | 247: 0.60 / 0.02 / 0.38 | 910: 0.54 / 0.01 / 0.44 |
| S_rare | 315: 0.40 / 0.03 / 0.56 | 348: 0.60 / 0.02 / 0.38 | 247: 0.39 / 0.02 / 0.59 | 910: 0.47 / 0.03 / 0.50 |
| S_lr_far | 315: 0.30 / 0.01 / 0.70 | 348: 0.73 / 0.01 / 0.26 | 247: 0.63 / 0.01 / 0.36 | 910: 0.55 / 0.01 / 0.44 |
| lab score | 315: 0.96 / 0.01 / 0.03 | 348: 0.92 / 0.00 / 0.08 | 247: 0.88 / 0.00 / 0.12 | 910: 0.92 / 0.00 / 0.07 |

Base rates (all objects): morning: boxed 0.0162, unboxed mine 0.0094; noon: boxed 0.0153, unboxed mine 0.0077; afternoon: boxed 0.0120, unboxed mine 0.0050.

## Plain statements (hand-written from the reported run; numbers above are regenerated, this text is not)

- With a background term the catalogue is no longer below chance: pooled AUC S_lr 0.753 (AT) / 0.856 (AP) vs 0.440 / 0.578 for S_cat. But the colour-rarity control S_rare, which uses no catalogue at all, is better: 0.917 / 0.891. Only in noon does S_lr beat S_rare (AT 0.961 vs 0.951, AP 0.951 vs 0.932). Restricting to the far entries changes little (pooled 0.760 / 0.847).
- Morning is where the catalogue fails (S_lr AT 0.541, AP 0.630): the morning bodies with their own dark/blue colours (morning:5, 6, 7, 8, 11, 12) have no counterpart in noon/afternoon, and S_lr ranks their boxes below the frames' ground (site AUC 0.02-0.41), while S_rare finds them (0.93-1.00). Bodies that recur across sessions (noon:5, 6, 8, 10, 11, 14, 16, 17; afternoon:6, 7, 9-13, 15, 17) are recognised with AUC >= 0.99. Near-ground bodies (noon:12, afternoon:12, afternoon:16) are not (0.44-0.69).
- Missed boxes: under S_lr only 3 / 7 / 13 of the 151 have < 1 / 3 / 5 non-mines of their frame above them (lab score 46 / 78 / 97; S_rare 12 / 19 / 25). For morning:10, noon:15, noon:1 it is 0/1/1, 0/0/0, 0/0/0. Colour alone does not single out the boxes the lab misses.
- What-if: no combination improves the lab on all three errors at once. Two-sided Z cuts answers on no box (e.g. S_lr w=0.25: 65) but costs AT misses (98 vs 61). At FA = 142 the best is S_lr w=0.25 at 83 AP / 74 AT missed (lab 90 / 61). One-sided Z+ w=0.25 gives 88/61/147 (S_lr) and 81/56/167 (S_rare) at t = 0. At FA = 142: 88/62 (S_lr) and 86/60 (S_rare), i.e. 1-5 boxes fewer missed in total.
- Calibration: of the objects above a frame's 99.5th S_lr percentile, 54% are boxed (morning 30%, noon 73%, afternoon 60%), against base rates of 1.2-1.6%. The lab score's own top 0.5% is 92% boxed.

## Deviations, choices, notes

- Features, refinement, frame scale k (`scale` else `medAT_boxes`), catalogue (training sites with >= 5 usable views), Sigma_w (pooled within-site over training sites with >= 2 views, + ridge 0.01*trace/3*I, as in `P3_cat_colour.py`) and the object labels are taken unchanged from `reviews/P3_cat_colour.py` (functions imported or copied). The Sigma_w in d2 and in logdet is the ridged one.
- Background law per (frame, radius index j): j = qidx(rel_e*k/2) on the 1.15^j grid as cached; m_R, C_R are computed from all the frame's lab objects at that j (refined centres, no labels). x is not clipped when evaluating d2(x; m_R, C_R); only the covariance estimate uses the clipped values.
- S_rare uses the set of radius indices used by the frame's catalogue entries (all entries, not only the far ones).
- S_lr_far: entries are selected by mu_e' Sigma_w^-1 mu_e >= 9, i.e. distance from 0 = the frame median that the N1 normalisation subtracts (the training sessions' typical ground).
- a2: per-site negatives are the non-mine objects of the frames where that site is boxed (pooled over those frames). Sites with only removed/unboxed views do not appear.
- c: the 99th percentile q is over all the frame's objects before merging. Threshold sweep restricted to Z >= -6 candidates (a warning is printed if the bisection ends at that boundary; none was printed unless stated below) (the lab's FA at t=0 is 142, so the sweep point lies near 0).
- The frame scale k of held-out frames comes from `layouts.pkl` (registration used boxes of all sessions), as in the previous test.


Run time: 184 s.
