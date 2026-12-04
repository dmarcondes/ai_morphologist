# S2/A: which mines in view get a box

Cases: 2387 (registered frame x site, predicted centre >= 0.5 AT inside); boxed 1571 (0.66). Cell = boxed/n (P). op_score = -99 when no organiser point within max(4, 0.6 exp_size) px: 354 cases.

## 2a. Per site

| session | site | class | n_boxed (session) | cases | boxed | P | <9 px | 9-16 px | >=16 px |
|---|---|---|---|---|---|---|---|---|---|
| morning | morning:0 | at_plastic | 36 | 35 | 35 | 1.00 | - | 6/6 (1.00) | 29/29 (1.00) |
| morning | morning:1 | at_plastic | 45 | 44 | 44 | 1.00 | - | 15/15 (1.00) | 29/29 (1.00) |
| morning | morning:2 | at_plastic | 44 | 43 | 42 | 0.98 | - | 6/6 (1.00) | 36/37 (0.97) |
| morning | morning:3 | at_plastic | 51 | 49 | 49 | 1.00 | - | 26/26 (1.00) | 23/23 (1.00) |
| morning | morning:4 | at_plastic | 46 | 42 | 42 | 1.00 | - | 28/28 (1.00) | 14/14 (1.00) |
| morning | morning:5 | at_plastic | 44 | 48 | 43 | 0.90 | - | 14/18 (0.78) | 29/30 (0.97) |
| morning | morning:6 | at_plastic | 45 | 47 | 44 | 0.94 | - | 15/18 (0.83) | 29/29 (1.00) |
| morning | morning:7 | at_plastic | 45 | 42 | 42 | 1.00 | - | 18/18 (1.00) | 24/24 (1.00) |
| morning | morning:8 | at_plastic | 51 | 50 | 50 | 1.00 | - | 9/9 (1.00) | 41/41 (1.00) |
| morning | morning:9 | at_plastic | 51 | 52 | 51 | 0.98 | - | 6/6 (1.00) | 45/46 (0.98) |
| morning | morning:10 | at_metal | 50 | 48 | 47 | 0.98 | - | 17/17 (1.00) | 30/31 (0.97) |
| morning | morning:11 | at_metal | 48 | 45 | 45 | 1.00 | - | 7/7 (1.00) | 38/38 (1.00) |
| morning | morning:12 | ap_plastic | 15 | 43 | 15 | 0.35 | 1/17 (0.06) | 14/26 (0.54) | - |
| morning | morning:13 | at_plastic | 2 | 37 | 1 | 0.03 | 0/5 (0.00) | 0/16 (0.00) | 1/16 (0.06) |
| morning | morning:14 | at_plastic | 1 | 39 | 1 | 0.03 | - | 1/15 (0.07) | 0/24 (0.00) |
| morning | morning:15 | at_plastic | 3 | 45 | 2 | 0.04 | - | 0/15 (0.00) | 2/30 (0.07) |
| morning | morning:16 | ap_metal | 4 | 49 | 1 | 0.02 | 0/31 (0.00) | 1/14 (0.07) | 0/4 (0.00) |
| morning | morning:17 | ap_plastic | 1 | 49 | 1 | 0.02 | - | 0/6 (0.00) | 1/43 (0.02) |
| morning | morning:18 | ap_metal | 9 | 45 | 5 | 0.11 | 0/29 (0.00) | 2/13 (0.15) | 3/3 (1.00) |
| morning | morning:19 | at_plastic | 1 | 49 | 0 | 0.00 | 0/6 (0.00) | 0/26 (0.00) | 0/17 (0.00) |
| morning | morning:20 | at_plastic | 1 | 50 | 0 | 0.00 | 0/20 (0.00) | 0/26 (0.00) | 0/4 (0.00) |
| morning | morning:21 | ap_metal | 6 | 48 | 5 | 0.10 | 0/43 (0.00) | - | 5/5 (1.00) |
| morning | morning:22 | ap_metal | 3 | 38 | 3 | 0.08 | 0/31 (0.00) | 0/2 (0.00) | 3/5 (0.60) |
| morning | morning:23 | at_metal | 1 | 45 | 1 | 0.02 | - | 0/18 (0.00) | 1/27 (0.04) |
| noon | noon:0 | ap_metal | 27 | 38 | 26 | 0.68 | 11/23 (0.48) | 14/14 (1.00) | 1/1 (1.00) |
| noon | noon:1 | ap_plastic | 39 | 39 | 35 | 0.90 | 20/24 (0.83) | 11/11 (1.00) | 4/4 (1.00) |
| noon | noon:2 | ap_plastic | 30 | 45 | 28 | 0.62 | 17/34 (0.50) | 11/11 (1.00) | - |
| noon | noon:3 | ap_plastic | 39 | 38 | 38 | 1.00 | 16/16 (1.00) | 13/13 (1.00) | 9/9 (1.00) |
| noon | noon:4 | ap_plastic | 39 | 38 | 38 | 1.00 | 10/10 (1.00) | 14/14 (1.00) | 14/14 (1.00) |
| noon | noon:5 | at_plastic | 36 | 35 | 35 | 1.00 | - | 9/9 (1.00) | 26/26 (1.00) |
| noon | noon:6 | at_plastic | 41 | 39 | 39 | 1.00 | - | 18/18 (1.00) | 21/21 (1.00) |
| noon | noon:7 | at_metal | 50 | 44 | 44 | 1.00 | - | 11/11 (1.00) | 33/33 (1.00) |
| noon | noon:8 | at_plastic | 47 | 43 | 43 | 1.00 | - | 7/7 (1.00) | 36/36 (1.00) |
| noon | noon:9 | at_plastic | 42 | 37 | 37 | 1.00 | - | 12/12 (1.00) | 25/25 (1.00) |
| noon | noon:10 | at_plastic | 41 | 37 | 37 | 1.00 | - | 20/20 (1.00) | 17/17 (1.00) |
| noon | noon:11 | at_plastic | 39 | 38 | 38 | 1.00 | - | 21/21 (1.00) | 17/17 (1.00) |
| noon | noon:12 | at_plastic | 37 | 37 | 37 | 1.00 | - | 9/9 (1.00) | 28/28 (1.00) |
| noon | noon:13 | at_plastic | 41 | 37 | 37 | 1.00 | - | 9/9 (1.00) | 28/28 (1.00) |
| noon | noon:14 | at_plastic | 36 | 35 | 35 | 1.00 | - | - | 35/35 (1.00) |
| noon | noon:15 | ap_metal | 27 | 34 | 25 | 0.74 | 12/20 (0.60) | 9/10 (0.90) | 4/4 (1.00) |
| noon | noon:16 | at_plastic | 30 | 30 | 30 | 1.00 | - | 8/8 (1.00) | 22/22 (1.00) |
| noon | noon:17 | at_metal | 30 | 30 | 30 | 1.00 | - | 15/15 (1.00) | 15/15 (1.00) |
| noon | noon:18 | ap_plastic | 2 | 39 | 2 | 0.05 | 2/16 (0.12) | 0/15 (0.00) | 0/8 (0.00) |
| noon | noon:19 | at_plastic | 1 | 37 | 0 | 0.00 | - | 0/16 (0.00) | 0/21 (0.00) |
| noon | noon:20 | ap_metal | 2 | 44 | 2 | 0.05 | 2/32 (0.06) | 0/12 (0.00) | - |
| afternoon | afternoon:0 | ap_plastic | 13 | 15 | 12 | 0.80 | 6/9 (0.67) | 5/5 (1.00) | 1/1 (1.00) |
| afternoon | afternoon:1 | ap_plastic | 11 | 15 | 9 | 0.60 | 4/10 (0.40) | 4/4 (1.00) | 1/1 (1.00) |
| afternoon | afternoon:2 | ap_plastic | 20 | 21 | 18 | 0.86 | 12/15 (0.80) | 5/5 (1.00) | 1/1 (1.00) |
| afternoon | afternoon:3 | at_plastic | 14 | 16 | 14 | 0.88 | 0/1 (0.00) | 4/5 (0.80) | 10/10 (1.00) |
| afternoon | afternoon:4 | at_plastic | 21 | 21 | 21 | 1.00 | - | 3/3 (1.00) | 18/18 (1.00) |
| afternoon | afternoon:5 | at_plastic | 20 | 20 | 19 | 0.95 | - | 7/8 (0.88) | 12/12 (1.00) |
| afternoon | afternoon:6 | at_plastic | 20 | 19 | 19 | 1.00 | 4/4 (1.00) | 7/7 (1.00) | 8/8 (1.00) |
| afternoon | afternoon:7 | at_plastic | 22 | 19 | 19 | 1.00 | 3/3 (1.00) | 9/9 (1.00) | 7/7 (1.00) |
| afternoon | afternoon:8 | ap_metal | 14 | 18 | 14 | 0.78 | 6/10 (0.60) | 6/6 (1.00) | 2/2 (1.00) |
| afternoon | afternoon:9 | at_plastic | 28 | 27 | 27 | 1.00 | 4/4 (1.00) | 14/14 (1.00) | 9/9 (1.00) |
| afternoon | afternoon:10 | at_plastic | 22 | 21 | 21 | 1.00 | 3/3 (1.00) | 12/12 (1.00) | 6/6 (1.00) |
| afternoon | afternoon:11 | at_plastic | 31 | 31 | 31 | 1.00 | 4/4 (1.00) | 8/8 (1.00) | 19/19 (1.00) |
| afternoon | afternoon:12 | at_plastic | 30 | 33 | 28 | 0.85 | 0/4 (0.00) | 12/13 (0.92) | 16/16 (1.00) |
| afternoon | afternoon:13 | at_plastic | 31 | 31 | 31 | 1.00 | 4/4 (1.00) | 12/12 (1.00) | 15/15 (1.00) |
| afternoon | afternoon:14 | ap_plastic | 29 | 30 | 24 | 0.80 | 0/4 (0.00) | 11/13 (0.85) | 13/13 (1.00) |
| afternoon | afternoon:15 | at_metal | 32 | 31 | 29 | 0.94 | 3/5 (0.60) | 17/17 (1.00) | 9/9 (1.00) |
| afternoon | afternoon:16 | ap_metal | 13 | 31 | 12 | 0.39 | 1/20 (0.05) | 6/6 (1.00) | 5/5 (1.00) |
| afternoon | afternoon:17 | ap_plastic | 13 | 29 | 12 | 0.41 | 1/18 (0.06) | 7/7 (1.00) | 4/4 (1.00) |
| afternoon | afternoon:18 | ap_plastic | 1 | 24 | 1 | 0.04 | 0/23 (0.00) | 1/1 (1.00) | - |
| afternoon | afternoon:19 | ap_plastic | 1 | 28 | 1 | 0.04 | 0/27 (0.00) | 1/1 (1.00) | - |
| afternoon | afternoon:20 | ap_metal | 7 | 31 | 4 | 0.13 | 1/28 (0.04) | 3/3 (1.00) | - |

Sites with >= 3 cases at exp_size >= 16 px and P(box) < 0.5 there: morning:13 (at_plastic, 1/16 (0.06)), morning:14 (at_plastic, 0/24 (0.00)), morning:15 (at_plastic, 2/30 (0.07)), morning:16 (ap_metal, 0/4 (0.00)), morning:17 (ap_plastic, 1/43 (0.02)), morning:19 (at_plastic, 0/17 (0.00)), morning:20 (at_plastic, 0/4 (0.00)), morning:23 (at_metal, 1/27 (0.04)), noon:18 (ap_plastic, 0/8 (0.00)), noon:19 (at_plastic, 0/21 (0.00))

## 2b. P(box) by organiser round_2 score at the predicted centre

### op_score bins

| session | class | <-4 | -4..-2 | -2..0 | 0..2 | 2..5 | >=5 | all |
|---|---|---|---|---|---|---|---|---|
| morning | AP | 1/165 (0.01) | 3/38 (0.08) | 10/27 (0.37) | 3/20 (0.15) | 5/9 (0.56) | 8/13 (0.62) | 30/272 (0.11) |
| morning | AT | 8/266 (0.03) | 15/19 (0.79) | 15/17 (0.88) | 45/46 (0.98) | 53/53 (1.00) | 403/409 (0.99) | 539/810 (0.67) |
| noon | AP | 6/69 (0.09) | 8/44 (0.18) | 30/47 (0.64) | 34/39 (0.87) | 30/30 (1.00) | 86/86 (1.00) | 194/315 (0.62) |
| noon | AT | 0/37 (0.00) | - | - | - | 22/22 (1.00) | 420/420 (1.00) | 442/479 (0.92) |
| afternoon | AP | 3/81 (0.04) | 1/23 (0.04) | 10/27 (0.37) | 25/41 (0.61) | 30/32 (0.94) | 38/38 (1.00) | 107/242 (0.44) |
| afternoon | AT | 3/8 (0.38) | 2/2 (1.00) | 5/9 (0.56) | 12/12 (1.00) | 30/31 (0.97) | 207/207 (1.00) | 259/269 (0.96) |
| all | all | 21/626 (0.03) | 29/126 (0.23) | 70/127 (0.55) | 119/158 (0.75) | 170/177 (0.96) | 1162/1173 (0.99) | 1571/2387 (0.66) |

## 2c. P(box) by visible and thermal contrast at the predicted centre

dE/sd_bg quartiles over all cases: 0.51, 0.77, 1.22.

### dE/sd_bg quartile

| session | class | Q1 <0.51 | Q2 | Q3 | Q4 >=1.22 | all |
|---|---|---|---|---|---|---|
| morning | AP | 4/77 (0.05) | 8/72 (0.11) | 4/73 (0.05) | 14/50 (0.28) | 30/272 (0.11) |
| morning | AT | 111/248 (0.45) | 190/278 (0.68) | 142/185 (0.77) | 96/99 (0.97) | 539/810 (0.67) |
| noon | AP | 32/80 (0.40) | 53/70 (0.76) | 84/100 (0.84) | 25/65 (0.38) | 194/315 (0.62) |
| noon | AT | 49/64 (0.77) | 71/92 (0.77) | 106/107 (0.99) | 216/216 (1.00) | 442/479 (0.92) |
| afternoon | AP | 25/85 (0.29) | 36/61 (0.59) | 36/67 (0.54) | 10/29 (0.34) | 107/242 (0.44) |
| afternoon | AT | 38/41 (0.93) | 25/25 (1.00) | 58/62 (0.94) | 138/141 (0.98) | 259/269 (0.96) |
| all | all | 259/595 (0.44) | 383/598 (0.64) | 430/594 (0.72) | 499/600 (0.83) | 1571/2387 (0.66) |

### |zth_best|

| session | class | <1 | 1-2 | 2-4 | >=4 | all |
|---|---|---|---|---|---|---|
| morning | AP | 2/20 (0.10) | 5/61 (0.08) | 14/69 (0.20) | 9/122 (0.07) | 30/272 (0.11) |
| morning | AT | 7/22 (0.32) | 41/116 (0.35) | 40/123 (0.33) | 451/549 (0.82) | 539/810 (0.67) |
| noon | AP | 0/3 (0.00) | 13/24 (0.54) | 55/76 (0.72) | 126/212 (0.59) | 194/315 (0.62) |
| noon | AT | 38/43 (0.88) | 78/91 (0.86) | 136/145 (0.94) | 190/200 (0.95) | 442/479 (0.92) |
| afternoon | AP | 4/8 (0.50) | 34/44 (0.77) | 29/48 (0.60) | 40/142 (0.28) | 107/242 (0.44) |
| afternoon | AT | 2/2 (1.00) | 20/20 (1.00) | 48/50 (0.96) | 189/197 (0.96) | 259/269 (0.96) |
| all | all | 53/98 (0.54) | 191/356 (0.54) | 322/511 (0.63) | 1005/1422 (0.71) | 1571/2387 (0.66) |

### 2-way: visible (dE/sd_bg at median 0.77) x thermal (|zth_best| at 2)

| session | class | quiet & cold(<2) | quiet & therm>=2 | loud & <2 | loud & >=2 |
|---|---|---|---|---|---|
| morning | AP | 3/45 (0.07) | 9/104 (0.09) | 4/36 (0.11) | 14/87 (0.16) |
| morning | AT | 9/77 (0.12) | 292/449 (0.65) | 39/61 (0.64) | 199/223 (0.89) |
| noon | AP | 6/20 (0.30) | 79/130 (0.61) | 7/7 (1.00) | 102/158 (0.65) |
| noon | AT | 32/50 (0.64) | 88/106 (0.83) | 84/84 (1.00) | 238/239 (1.00) |
| afternoon | AP | 13/23 (0.57) | 48/123 (0.39) | 25/29 (0.86) | 21/67 (0.31) |
| afternoon | AT | 1/1 (1.00) | 62/65 (0.95) | 21/21 (1.00) | 175/182 (0.96) |
| all | all | 64/216 (0.30) | 578/977 (0.59) | 180/238 (0.76) | 749/956 (0.78) |

## 2d. Boxing by frame and by border distance

Per frame: in view / boxed (all sites; AT sites with exp_size >= 12 px):

    f0001 3/6 AT 3/5 | f0002 3/6 AT 3/5 | f0006 6/9 AT 3/5 | f0007 6/9 AT 4/7 | f0008 4/11 AT 4/9 | f0011 3/4 AT 3/4
    f0013 4/5 AT 4/5 | f0014 7/10 AT 7/9 | f0015 6/10 AT 6/9 | f0016 10/14 AT 8/11 | f0017 9/14 AT 8/11 | f0018 9/15 AT 8/11
    f0019 9/15 AT 8/11 | f0020 11/19 AT 10/14 | f0021 11/21 AT 10/15 | f0022 6/11 AT 5/8 | f0023 8/14 AT 6/9 | f0024 4/9 AT 4/7
    f0025 4/9 AT 4/7 | f0026 5/12 AT 5/8 | f0027 4/9 AT 4/7 | f0028 3/5 AT 3/4 | f0029 4/8 AT 4/7 | f0030 11/21 AT 10/15
    f0031 10/17 AT 9/12 | f0032 7/12 AT 7/10 | f0033 6/10 AT 6/7 | f0034 9/17 AT 9/10 | f0035 10/19 AT 10/12 | f0036 11/20 AT 11/14
    f0037 11/23 AT 11/16 | f0038 13/24 AT 12/16 | f0039 6/12 AT 6/7 | f0040 10/18 AT 10/11 | f0041 11/20 AT 11/13 | f0042 9/17 AT 9/10
    f0043 5/7 AT 5/6 | f0044 7/12 AT 6/7 | f0045 12/24 AT 11/14 | f0046 12/24 AT 12/15 | f0047 12/24 AT 12/15 | f0048 13/24 AT 13/15
    f0049 13/24 AT 12/15 | f0050 12/24 AT 8/11 | f0051 12/24 AT 6/6 | f0052 11/24 AT 5/6 | f0053 12/24 AT 7/7 | f0054 11/24 AT 5/6
    f0055 11/24 AT 6/7 | f0056 12/20 AT 11/15 | f0057 12/21 AT 11/16 | f0058 8/15 AT 7/10 | f0059 11/21 AT 10/15 | f0060 6/10 AT 6/9
    f0061 11/21 AT 11/14 | f0062 12/24 AT 12/17 | f0063 7/15 AT 7/10 | f0064 4/10 AT 4/7 | f0065 9/20 AT 9/13 | f0066 10/24 AT 9/14
    f0067 11/24 AT 11/15 | f0068 11/24 AT 10/14 | f0069 9/17 AT 9/10 | f0070 11/24 AT 10/14 | f0071 5/9 AT 3/5 | f0072 5/9 AT 3/5
    f0073 5/8 AT 3/6 | f0074 4/8 AT 4/7 | f0076 8/10 AT 8/9 | f0077 8/9 AT 7/8 | f0078 7/8 AT 6/6 | f0079 7/8 AT 6/6
    f0080 8/10 AT 3/3 | f0081 8/10 AT 3/3 | f0086 8/10 AT 3/3 | f0087 7/9 AT 2/2 | f0088 5/6 AT 4/4 | f0089 5/6 AT 4/5
    f0091 3/4 AT 3/4 | f0092 7/8 AT 6/7 | f0093 5/6 AT 5/6 | f0094 6/7 AT 5/5 | f0095 7/9 AT 2/2 | f0096 2/2 AT 1/1
    f0097 3/3 AT 1/1 | f0100 8/10 AT 3/3 | f0101 9/11 AT 4/4 | f0102 9/11 AT 4/4 | f0103 8/10 AT 3/3 | f0104 9/11 AT 4/4
    f0105 12/14 AT 7/7 | f0106 10/11 AT 9/10 | f0107 9/10 AT 8/9 | f0108 5/6 AT 4/5 | f0109 6/7 AT 5/6 | f0111 6/7 AT 5/6
    f0112 6/7 AT 5/6 | f0113 10/12 AT 5/5 | f0114 9/11 AT 4/4 | f0115 9/11 AT 4/4 | f0116 9/11 AT 4/4 | f0117 10/12 AT 5/5
    f0118 16/19 AT 10/11 | f0119 11/13 AT 10/11 | f0120 7/8 AT 6/7 | f0121 7/8 AT 6/7 | f0122 9/10 AT 8/9 | f0123 8/9 AT 7/8
    f0124 7/8 AT 6/7 | f0125 10/11 AT 4/4 | f0126 10/11 AT 4/4 | f0132 9/13 AT 4/4 | f0133 7/11 AT 4/4 | f0134 9/10 AT 6/7
    f0135 8/12 AT 4/4 | f0136 15/21 AT 11/12 | f0137 11/17 AT 8/9 | f0138 15/21 AT 9/10 | f0139 12/14 AT 7/7 | f0140 11/12 AT 10/11
    f0141 10/11 AT 9/10 | f0142 12/14 AT 10/11 | f0143 9/11 AT 4/4 | f0144 12/15 AT 8/8 | f0145 16/21 AT 12/13 | f0146 15/20 AT 11/12
    f0147 11/17 AT 11/12 | f0148 11/13 AT 10/11 | f0149 15/21 AT 10/11 | f0150 14/20 AT 8/9 | f0151 16/21 AT 10/11 | f0152 13/19 AT 8/9
    f0153 15/21 AT 9/10 | f0154 8/9 AT 7/8 | f0155 7/8 AT 7/8 | f0156 8/10 AT 3/3 | f0157 8/10 AT 3/3 | f0158 6/8 AT 2/2
    f0159 5/5 AT 4/4 | f0160 5/5 AT 2/2 | f0161 4/4 AT 2/2 | f0162 4/4 AT 2/2 | f0163 5/5 AT 2/2 | f0165 4/4 AT 1/1
    f0169 4/4 AT 4/4 | f0171 5/6 AT 2/2 | f0172 5/6 AT 2/2 | f0173 7/8 AT 4/4 | f0174 7/8 AT 4/4 | f0175 5/5 AT 3/3
    f0176 6/6 AT 3/3 | f0177 4/4 AT 4/4 | f0179 8/10 AT 5/5 | f0180 2/2 AT 1/1 | f0182 4/10 AT 4/5 | f0183 7/13 AT 1/1
    f0184 8/13 AT 1/1 | f0185 8/13 AT 1/1 | f0186 6/11 AT 1/1 | f0187 10/21 AT 2/3 | f0188 12/19 AT 3/3 | f0189 11/16 AT 2/2
    f0190 12/21 AT 1/1 | f0193 4/11 AT 0/0 | f0194 5/14 AT 0/0 | f0196 4/10 AT 0/0 | f0197 4/13 AT 0/0 | f0198 8/8 AT 4/4
    f0199 13/15 AT 9/9 | f0200 11/13 AT 7/7 | f0201 14/16 AT 9/9 | f0202 11/13 AT 9/9 | f0203 7/11 AT 5/5 | f0204 15/18 AT 10/10
    f0205 15/18 AT 10/10 | f0206 16/21 AT 11/11 | f0207 5/8 AT 4/4 | f0208 14/19 AT 8/8 | f0209 15/20 AT 9/9 | f0210 13/15 AT 7/7
    f0211 13/21 AT 9/9 | f0212 7/10 AT 5/5 | f0213 6/6 AT 3/3 | f0214 3/3 AT 3/3 | f0215 5/5 AT 2/2

Frames where fewer than half of in-view AT sites with exp_size >= 12 px are boxed: 1 of 181 frames with such sites.

- f0008 (morning: AT>=12px boxed 4/9; all 4/11)

### P(box) by distance to nearest border in AT sizes

| session | class | <1 | 1-2 | 2-4 | >=4 | all |
|---|---|---|---|---|---|---|
| morning | AP | 2/11 (0.18) | 5/22 (0.23) | 12/49 (0.24) | 11/190 (0.06) | 30/272 (0.11) |
| morning | AT | 29/35 (0.83) | 31/52 (0.60) | 78/118 (0.66) | 401/605 (0.66) | 539/810 (0.67) |
| noon | AP | 4/10 (0.40) | 19/28 (0.68) | 37/61 (0.61) | 134/216 (0.62) | 194/315 (0.62) |
| noon | AT | 31/32 (0.97) | 49/54 (0.91) | 96/103 (0.93) | 266/290 (0.92) | 442/479 (0.92) |
| afternoon | AP | 5/11 (0.45) | 3/11 (0.27) | 26/40 (0.65) | 73/180 (0.41) | 107/242 (0.44) |
| afternoon | AT | 8/9 (0.89) | 25/25 (1.00) | 55/56 (0.98) | 171/179 (0.96) | 259/269 (0.96) |
| all | all | 79/108 (0.73) | 132/192 (0.69) | 304/427 (0.71) | 1056/1660 (0.64) | 1571/2387 (0.66) |

### same, exp_size >= 12 px only

| session | class | <1 | 1-2 | 2-4 | >=4 | all |
|---|---|---|---|---|---|---|
| morning | AP | 2/8 (0.25) | 4/7 (0.57) | 10/27 (0.37) | 9/42 (0.21) | 30/272 (0.11) |
| morning | AT | 29/34 (0.85) | 31/51 (0.61) | 78/113 (0.69) | 365/489 (0.75) | 539/810 (0.67) |
| noon | AP | 4/4 (1.00) | 12/12 (1.00) | 18/24 (0.75) | 37/50 (0.74) | 194/315 (0.62) |
| noon | AT | 30/31 (0.97) | 48/53 (0.91) | 94/101 (0.93) | 246/270 (0.91) | 442/479 (0.92) |
| afternoon | AP | 3/3 (1.00) | 2/2 (1.00) | 15/15 (1.00) | 25/26 (0.96) | 107/242 (0.44) |
| afternoon | AT | 7/7 (1.00) | 22/22 (1.00) | 46/46 (1.00) | 110/112 (0.98) | 259/269 (0.96) |
| all | all | 75/87 (0.86) | 119/147 (0.81) | 261/326 (0.80) | 792/989 (0.80) | 1571/2387 (0.66) |

## 2e. Along the flight (B boxed, u unboxed, . not in view (>=0.5 AT inside), _ unregistered frame)

```
morning:20    at_plastic f0001-f0075 unboxed  50 boxed   0  uu___..u__._.uuuuuuuu........uuuuuuuuuuuuuuuuuuuuuuuuuuuu.uuuu..uuuuuuu..._
morning:19    at_plastic f0001-f0075 unboxed  49 boxed   0  uu___..u__._.uuuuuuuu........uuuuuuuuuuuuu.uuuuuuuuuuuuuu.uuuu..uuuuuuu..._
morning:17    ap_plastic f0001-f0075 unboxed  48 boxed   1  uu___..u__._.uuuuuuuu........uuuuuuuuuuuuu.Buuuuuuuuuuuuu.uuuu..uuuuuuu..._
morning:16    ap_metal   f0001-f0075 unboxed  48 boxed   1  ..___u.u__._...Buuuuu.u..u...uuu.uuuuuuuuu.uuuuuuuuuuuuuuuu.uuu.uuuuuuuu.._
morning:23    at_metal   f0001-f0075 unboxed  44 boxed   1  ..___..u__u_uBuuuuuu..........uuuuuuuuuuuuuuuuuuuuuuuuuuu..uuu...uuuuu...._
morning:15    at_plastic f0001-f0075 unboxed  43 boxed   2  ..___uu.__._.......uuuuuuuu.uu....uuuu.BB...uuuuuuuuuuuuuuu.uuuuuuuu.u.uuu_
morning:21    ap_metal   f0001-f0075 unboxed  43 boxed   5  ..___BB.__._.......uuuuuuuu..uu..uuuuu.uuu..uuuuuuuuuuuuuuu.uuuuuuuuuuBBB._
noon:20       ap_metal   f0076-f0158 unboxed  42 boxed   2  ..uuuu____uuu._...uu..__uuuuuu...._..uuuuuu......BB_____uu.uuuuu..uuuuuu.uuuuu..uuu
morning:18    ap_metal   f0001-f0075 unboxed  40 boxed   5  ..___B..__._.....uuuuBB..u...uu..uuuuu.uuu..uuuuuuuuuuuuuuu.uuuuuuuuuuBB.._
morning:14    at_plastic f0001-f0075 unboxed  38 boxed   1  ..___uu.__._........uuuuuuu.uu......uu......uuuBuuuuuuu.uuu.uuuuuuuu.u.uuu_
noon:18       ap_plastic f0076-f0158 unboxed  37 boxed   2  ....uu____uu.._....u..__uuuuuu...._..uuuuuu......uu_____uu.uuuuu...uuuuu.uuuBB..uuu
noon:19       at_plastic f0076-f0158 unboxed  37 boxed   0  uu....____...u_uuu....__......uuuu_uu.....uuuuuuu.._____..u.uuu.uuu..uuuuuuuuuuu...
```

## 2f. Logistic models, fitted on two sessions, tested on the third

Same format as work/r2/tables/visibility_law.txt (bins [0,.3),[.3,.6),[.6,.8),[.8,1.0]; coef order = intercept then the listed variables). Lab reference (size only): held-out model log-lik afternoon -0.421, morning -0.978, noon -0.503.

```
cases (site in view, >= half an AT size inside): 2387; boxed 0.66; by session: afternoon n=511 boxed 0.72, morning n=1082 boxed 0.53, noon n=794 boxed 0.80
model: log exp_size + dE/sd_bg + |zth_best|
  held out afternoon coef [-7.18, 2.2, 1.69, 0.06] | log-lik per case: model -0.369, constant rate -0.609, own-session rate -0.596 | [0.0-0.3): n=165 pred 0.12 obs 0.23 [0.3-0.6): n=95 pred 0.47 obs 0.83 [0.6-0.8): n=75 pred 0.72 obs 0.97 [0.8-1.0): n=176 pred 0.91 obs 1.00
  held out morning   coef [-6.11, 2.65, 1.25, -0.01] | log-lik per case: model -0.838, constant rate -0.831, own-session rate -0.692 | [0.0-0.3): n=57 pred 0.22 obs 0.00 [0.3-0.6): n=118 pred 0.46 obs 0.01 [0.6-0.8): n=157 pred 0.72 obs 0.34 [0.8-1.0): n=750 pred 0.92 obs 0.69
  held out noon      coef [-8.24, 2.43, 2.1, 0.07] | log-lik per case: model -0.479, constant rate -0.603, own-session rate -0.499 | [0.0-0.3): n=116 pred 0.15 obs 0.49 [0.3-0.6): n=174 pred 0.46 obs 0.72 [0.6-0.8): n=136 pred 0.71 obs 0.74 [0.8-1.0): n=368 pred 0.94 obs 0.96
model: op_score (clipped at -10)
  held out afternoon coef [0.64, 0.51] | log-lik per case: model -0.198, constant rate -0.609, own-session rate -0.596 | [0.0-0.3): n=105 pred 0.07 obs 0.09 [0.3-0.6): n=32 pred 0.46 obs 0.28 [0.6-0.8): n=49 pred 0.71 obs 0.57 [0.8-1.0): n=325 pred 0.97 obs 0.98
  held out morning   coef [0.79, 0.58] | log-lik per case: model -0.197, constant rate -0.831, own-session rate -0.692 | [0.0-0.3): n=463 pred 0.04 obs 0.03 [0.3-0.6): n=54 pred 0.43 obs 0.54 [0.6-0.8): n=54 pred 0.72 obs 0.59 [0.8-1.0): n=511 pred 0.98 obs 0.96
  held out noon      coef [0.41, 0.49] | log-lik per case: model -0.138, constant rate -0.603, own-session rate -0.499 | [0.0-0.3): n=139 pred 0.09 obs 0.07 [0.3-0.6): n=58 pred 0.44 obs 0.59 [0.6-0.8): n=39 pred 0.68 obs 0.87 [0.8-1.0): n=558 pred 0.99 obs 1.00
model: log exp_size + op_score
  held out afternoon coef [-0.54, 0.48, 0.51] | log-lik per case: model -0.181, constant rate -0.609, own-session rate -0.596 | [0.0-0.3): n=113 pred 0.06 obs 0.07 [0.3-0.6): n=34 pred 0.47 obs 0.38 [0.6-0.8): n=47 pred 0.70 obs 0.64 [0.8-1.0): n=317 pred 0.97 obs 0.99
  held out morning   coef [-1.66, 1.2, 0.54] | log-lik per case: model -0.210, constant rate -0.831, own-session rate -0.692 | [0.0-0.3): n=409 pred 0.06 obs 0.01 [0.3-0.6): n=78 pred 0.43 obs 0.26 [0.6-0.8): n=48 pred 0.71 obs 0.48 [0.8-1.0): n=547 pred 0.98 obs 0.95
  held out noon      coef [-2.46, 1.18, 0.5] | log-lik per case: model -0.156, constant rate -0.603, own-session rate -0.499 | [0.0-0.3): n=162 pred 0.08 obs 0.14 [0.3-0.6): n=53 pred 0.44 obs 0.74 [0.6-0.8): n=25 pred 0.70 obs 0.88 [0.8-1.0): n=554 pred 0.99 obs 1.00
```

