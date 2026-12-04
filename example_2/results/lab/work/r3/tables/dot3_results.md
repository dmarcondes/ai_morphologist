# R10: size-selected lightness extremum (Dot) as a third sensor in bands 0 and 1

Written by `work/r3/stats/dot3_report.py`. Statistic: `work/r3/stats/dot3.py` (definition and the origin of each constant in its docstring);
cache `dot`; run `dot` = `quick.py dot dot` with the reference flags (place visible, obj_group L, obj_nlaw null, obj_deconv 1, reference tail_shape for V and Th, Dot shape 1)
+ `sensors=[[["V"]],[["Th"]],[["Dot"]]] use_active=true q_mono=[false,true,false]`. Reference: run `ref3` on cache `base`.

**Dot_k** (k = 0..5, r_k = 2..6.1 px): L* (CIELAB); white = open(L, B_S) - open(L, B_L), black = close(L, B_L) - close(L, B_S), B_L = disc of radius 1.5 r_k
(removes a body of radius r_k with its one-pixel blur), B_S = disc of radius r_k/2 (1-3 px: removes blades 1-2 px wide; the 1/2 ratio is referee S's);
larger polarity; `M.tail_logp(., 0.90, 0.99)` per radius. Dot = 0 for k = 6..12 (bands 2, 3: no candidates, sensor not applicable). No constant was set on error counts.
Check by eye: `work/r3/tables/dot3_examples.png` (f0195, f0206, f0118: the small pale bodies are among the brightest spots of the Dot map; so are bright stones/straw specks).

Rank = 1 + number of the frame's Dot maxima (5x5 local maxima of max_k Dot_k) on no box (> 2 px from every box) above the box's largest maximum (box + 2 px).
found = taken by an answer at the run's threshold (posterior log-odds 0); "@138" = at the run's threshold for 138 answers on no box in all frames.

## (i) Small-mine views

Set: every box of f0191-f0197 (E's ten boxes and the others of those frames), and every box of the noon and afternoon frames with half-size < 8 px that ref3 misses at its threshold.

| group | n | found ref3 | found dot | @138 ref3 | @138 dot | Dot rank 1 | median Dot rank | rank <= 3 | rank <= 10 |
|---|---|---|---|---|---|---|---|---|---|
| f0191-f0197 all boxes | 23 | 14 | 16 | 14 | 14 | 16 | 1 | 17 | 18 |
| f0191-f0197 missed by ref3 | 9 | 0 | 4 | 0 | 2 | 6 | 1 | 7 | 7 |
| noon small missed by ref3 (outside f0191-97) | 50 | 0 | 19 | 0 | 11 | 5 | 21 | 9 | 19 |
| afternoon small missed by ref3 (outside f0191-97) | 23 | 0 | 10 | 0 | 7 | 6 | 51 | 8 | 10 |
| all listed views | 96 | 14 | 45 | 14 | 32 | 27 | 16 | 34 | 47 |

Per session (all listed views): found by ref3 / found by dot: noon 0 / 19 of 50; afternoon 14 / 26 of 46

### f0191-f0197, every box

| id | frame | box | class | half | Dot (nats) | Dot rank / bg maxima | best L ref3 | best L dot | found ref3 | found dot | found @138 ref3 / dot |
|---|---|---|---|---|---|---|---|---|---|---|---|
| - | f0191 | 0 | at_plastic | 5.2 | 21.8 | 1 / 27198 | 3.61 | 7.22 | yes | yes | 1 / 1 |
| - | f0191 | 1 | at_plastic | 5.0 | 12.3 | 1 / 27198 | -2.58 | 0.02 | no | yes | 0 / 0 |
| - | f0192 | 0 | at_plastic | 5.0 | 23.7 | 1 / 27686 | 6.22 | 8.80 | yes | yes | 1 / 1 |
| - | f0193 | 0 | at_plastic | 4.7 | 23.7 | 1 / 26661 | 3.72 | 7.94 | yes | yes | 1 / 1 |
| - | f0193 | 1 | at_plastic | 4.5 | 17.9 | 1 / 26661 | 0.54 | 3.64 | yes | yes | 1 / 1 |
| - | f0193 | 2 | at_plastic | 5.2 | 11.0 | 6 / 26661 | 4.19 | 1.63 | yes | yes | 1 / 1 |
| - | f0193 | 3 | at_plastic | 3.5 | 9.7 | 27 / 26661 | 0.93 | -0.12 | yes | no | 1 / 0 |
| - | f0194 | 0 | at_plastic | 5.2 | 28.1 | 1 / 26620 | 2.48 | 5.73 | yes | yes | 1 / 1 |
| - | f0194 | 1 | at_plastic | 4.5 | 16.3 | 1 / 26620 | -0.22 | 0.53 | no | yes | 0 / 0 |
| - | f0194 | 2 | at_plastic | 5.0 | 18.0 | 1 / 26620 | 6.67 | 2.88 | yes | yes | 1 / 1 |
| - | f0194 | 3 | at_plastic | 4.7 | 21.1 | 1 / 26620 | 1.02 | 2.58 | yes | yes | 1 / 1 |
| - | f0194 | 4 | at_plastic | 5.2 | 9.4 | 31 / 26620 | -0.79 | -1.98 | no | no | 0 / 0 |
| - | f0195 | 0 | at_plastic | 4.5 | 24.5 | 1 / 26640 | 2.78 | 4.22 | yes | yes | 1 / 1 |
| - | f0195 | 1 | at_plastic | 3.5 | 11.1 | 2 / 26640 | -0.60 | -1.43 | no | no | 0 / 0 |
| - | f0195 | 2 | at_plastic | 3.9 | 11.8 | 1 / 26640 | -1.97 | -2.29 | no | no | 0 / 0 |
| - | f0196 | 0 | at_plastic | 3.5 | 18.1 | 1 / 28519 | 6.67 | 5.30 | yes | yes | 1 / 1 |
| - | f0196 | 1 | at_plastic | 4.5 | 9.7 | 16 / 28519 | 5.11 | 0.71 | yes | yes | 1 / 1 |
| - | f0196 | 2 | at_plastic | 3.5 | 16.2 | 1 / 28519 | 1.67 | 2.30 | yes | yes | 1 / 1 |
| - | f0196 | 3 | at_plastic | 2.7 | 8.3 | 102 / 28519 | 2.14 | -1.26 | yes | no | 1 / 0 |
| - | f0197 | 0 | at_plastic | 4.4 | 15.1 | 1 / 25316 | -inf | -0.01 | no | no | 0 / 0 |
| - | f0197 | 1 | at_plastic | 4.4 | 24.7 | 1 / 25316 | -2.59 | 3.80 | no | yes | 0 / 1 |
| - | f0197 | 2 | at_plastic | 4.6 | 20.3 | 1 / 25316 | -3.05 | 1.02 | no | yes | 0 / 1 |
| - | f0197 | 3 | at_plastic | 4.0 | 10.7 | 15 / 25316 | -2.25 | -0.89 | no | no | 0 / 0 |

### noon and afternoon boxes with half-size < 8 px missed by ref3

| id | frame | box | class | half | Dot (nats) | Dot rank / bg maxima | best L ref3 | best L dot | found ref3 | found dot | found @138 ref3 / dot |
|---|---|---|---|---|---|---|---|---|---|---|---|
| - | f0098 | 1 | ap_plastic | 5.6 | 17.4 | 1 / 31846 | -3.71 | 4.66 | no | yes | 0 / 1 |
| - | f0106 | 10 | ap_metal | 5.7 | 7.8 | 158 / 30107 | -0.56 | 0.26 | no | yes | 0 / 0 |
| - | f0107 | 8 | ap_metal | 5.7 | 7.4 | 236 / 30672 | -1.47 | -2.48 | no | no | 0 / 0 |
| - | f0108 | 0 | ap_metal | 6.0 | 8.5 | 122 / 30371 | -0.34 | -0.42 | no | no | 0 / 0 |
| - | f0112 | 3 | at_plastic | 6.3 | 12.3 | 3 / 29213 | -1.89 | -0.01 | no | no | 0 / 0 |
| - | f0117 | 8 | ap_plastic | 4.5 | 11.2 | 10 / 28784 | -1.25 | 0.32 | no | yes | 0 / 0 |
| - | f0118 | 0 | ap_metal | 3.0 | 11.8 | 1 / 27883 | -1.24 | -1.92 | no | no | 0 / 0 |
| - | f0118 | 1 | ap_plastic | 3.2 | 9.6 | 16 / 27883 | -0.37 | 0.43 | no | yes | 0 / 0 |
| - | f0118 | 2 | ap_plastic | 3.0 | 14.8 | 1 / 27883 | -2.02 | -1.28 | no | no | 0 / 0 |
| - | f0119 | 0 | ap_metal | 3.7 | 8.1 | 92 / 29427 | -1.79 | -1.40 | no | no | 0 / 0 |
| - | f0120 | 6 | ap_metal | 4.2 | 8.5 | 71 / 27781 | -0.13 | -0.77 | no | no | 0 / 0 |
| - | f0121 | 7 | at_plastic | 5.6 | 9.4 | 19 / 28681 | -5.46 | -3.18 | no | no | 0 / 0 |
| - | f0125 | 0 | ap_metal | 3.5 | 11.5 | 7 / 28749 | -0.78 | 0.38 | no | yes | 0 / 0 |
| - | f0125 | 2 | ap_plastic | 2.5 | 11.1 | 7 / 28749 | -0.84 | -1.14 | no | no | 0 / 0 |
| - | f0125 | 3 | ap_plastic | 3.0 | 10.9 | 17 / 28749 | -0.87 | -0.05 | no | no | 0 / 0 |
| - | f0125 | 5 | ap_metal | 2.2 | 8.7 | 122 / 28749 | -0.64 | -2.80 | no | no | 0 / 0 |
| - | f0126 | 6 | ap_plastic | 3.7 | 12.0 | 10 / 28599 | -0.25 | 0.53 | no | yes | 0 / 0 |
| - | f0126 | 7 | ap_plastic | 2.7 | 11.2 | 10 / 28599 | -0.23 | 1.25 | no | yes | 0 / 1 |
| - | f0126 | 8 | ap_plastic | 2.7 | 13.6 | 7 / 28599 | -0.17 | 1.63 | no | yes | 0 / 1 |
| - | f0126 | 10 | ap_metal | 2.7 | 9.4 | 31 / 28599 | -0.50 | -0.82 | no | no | 0 / 0 |
| - | f0127 | 0 | ap_metal | 3.0 | 11.1 | 18 / 30013 | -0.58 | -0.01 | no | no | 0 / 0 |
| - | f0130 | 2 | ap_plastic | 4.2 | 14.4 | 4 / 28043 | -1.08 | 2.30 | no | yes | 0 / 1 |
| - | f0132 | 2 | ap_plastic | 3.0 | 5.4 | 1658 / 28124 | -1.81 | -4.77 | no | no | 0 / 0 |
| - | f0133 | 4 | ap_plastic | 5.0 | 15.6 | 1 / 28612 | -2.81 | 3.54 | no | yes | 0 / 1 |
| - | f0133 | 5 | ap_plastic | 4.2 | 13.1 | 2 / 28612 | -0.13 | 4.54 | no | yes | 0 / 1 |
| - | f0133 | 6 | ap_plastic | 2.7 | 9.3 | 41 / 28612 | -4.73 | 0.22 | no | yes | 0 / 0 |
| - | f0134 | 0 | ap_plastic | 3.7 | 8.3 | 72 / 27646 | -1.80 | -3.19 | no | no | 0 / 0 |
| - | f0135 | 8 | ap_plastic | 2.5 | 9.9 | 38 / 28333 | -1.02 | 0.63 | no | yes | 0 / 1 |
| - | f0136 | 2 | ap_plastic | 3.0 | 9.2 | 38 / 27992 | -0.20 | 0.64 | no | yes | 0 / 1 |
| - | f0138 | 13 | ap_plastic | 3.7 | 10.6 | 5 / 27544 | -0.65 | -0.29 | no | no | 0 / 0 |
| - | f0138 | 14 | ap_plastic | 3.0 | 6.0 | 927 / 27544 | -1.56 | -2.11 | no | no | 0 / 0 |
| - | f0140 | 1 | ap_metal | 6.0 | 8.0 | 135 / 29673 | -0.50 | -1.17 | no | no | 0 / 0 |
| - | f0140 | 11 | ap_plastic | 5.2 | 11.8 | 2 / 29673 | -1.90 | 0.16 | no | yes | 0 / 0 |
| - | f0142 | 11 | ap_plastic | 4.5 | 14.2 | 1 / 30407 | -1.70 | 5.68 | no | yes | 0 / 1 |
| - | f0144 | 1 | ap_metal | 3.0 | 12.1 | 6 / 28296 | -2.45 | -1.23 | no | no | 0 / 0 |
| - | f0144 | 12 | ap_plastic | 4.2 | 10.3 | 8 / 28296 | -1.23 | -1.63 | no | no | 0 / 0 |
| - | f0145 | 0 | ap_plastic | 4.2 | 9.5 | 22 / 27883 | -0.86 | -3.10 | no | no | 0 / 0 |
| - | f0146 | 0 | ap_metal | 4.2 | 8.0 | 109 / 28025 | -1.71 | -0.77 | no | no | 0 / 0 |
| - | f0146 | 13 | ap_plastic | 5.0 | 9.6 | 30 / 28025 | -0.30 | 3.00 | no | yes | 0 / 1 |
| - | f0146 | 14 | ap_plastic | 4.0 | 9.2 | 30 / 28025 | -2.83 | -0.61 | no | no | 0 / 0 |
| - | f0149 | 12 | ap_plastic | 3.2 | 8.9 | 82 / 26956 | -2.86 | -1.56 | no | no | 0 / 0 |
| - | f0150 | 12 | ap_plastic | 2.7 | 6.8 | 431 / 27615 | -3.10 | -2.39 | no | no | 0 / 0 |
| - | f0151 | 0 | ap_plastic | 5.2 | 9.9 | 20 / 27275 | -0.36 | -0.78 | no | no | 0 / 0 |
| - | f0151 | 2 | ap_plastic | 5.0 | 5.7 | 955 / 27275 | -3.07 | -2.95 | no | no | 0 / 0 |
| - | f0151 | 15 | ap_metal | 5.7 | 8.9 | 49 / 27275 | -2.42 | -2.30 | no | no | 0 / 0 |
| - | f0152 | 12 | ap_plastic | 3.9 | 5.9 | 924 / 27775 | -inf | -inf | no | no | 0 / 0 |
| - | f0153 | 0 | ap_plastic | 5.7 | 11.6 | 3 / 28196 | -0.39 | 0.10 | no | yes | 0 / 0 |
| - | f0153 | 1 | ap_plastic | 4.5 | 10.1 | 16 / 28196 | -0.44 | 1.28 | no | yes | 0 / 1 |
| - | f0153 | 2 | ap_plastic | 4.2 | 3.7 | 6498 / 28196 | -5.42 | -inf | no | no | 0 / 0 |
| - | f0155 | 0 | ap_metal | 7.7 | 6.8 | 380 / 30702 | -0.19 | -0.66 | no | no | 0 / 0 |
| - | f0160 | 4 | ap_metal | 6.5 | 11.4 | 2 / 29528 | -3.77 | 2.30 | no | yes | 0 / 1 |
| - | f0164 | 1 | ap_metal | 3.7 | 6.9 | 326 / 30384 | -2.84 | -2.32 | no | no | 0 / 0 |
| - | f0167 | 3 | ap_metal | 5.5 | 6.7 | 629 / 29313 | -2.93 | -2.37 | no | no | 0 / 0 |
| - | f0168 | 2 | ap_metal | 4.5 | 6.8 | 391 / 29832 | -4.40 | -4.60 | no | no | 0 / 0 |
| - | f0172 | 4 | at_plastic | 7.9 | 13.1 | 2 / 29078 | -4.92 | -1.98 | no | no | 0 / 0 |
| - | f0179 | 4 | ap_metal | 7.2 | 8.2 | 104 / 29398 | -0.58 | 0.15 | no | yes | 0 / 0 |
| - | f0180 | 3 | ap_metal | 4.0 | 12.5 | 1 / 29959 | -2.34 | 4.02 | no | yes | 0 / 1 |
| - | f0184 | 1 | ap_plastic | 6.0 | 7.9 | 193 / 27448 | -1.45 | -3.54 | no | no | 0 / 0 |
| - | f0185 | 5 | ap_plastic | 6.0 | 6.8 | 414 / 27011 | -0.52 | -2.88 | no | no | 0 / 0 |
| - | f0186 | 3 | ap_plastic | 6.0 | 6.3 | 623 / 25446 | -4.17 | -4.98 | no | no | 0 / 0 |
| - | f0187 | 5 | ap_plastic | 3.0 | 15.8 | 1 / 25879 | -4.56 | 1.75 | no | yes | 0 / 1 |
| - | f0188 | 7 | ap_plastic | 6.7 | 4.5 | 2998 / 26135 | -3.26 | -4.66 | no | no | 0 / 0 |
| - | f0190 | 0 | ap_plastic | 5.7 | 5.0 | 1963 / 26402 | -4.73 | -5.43 | no | no | 0 / 0 |
| - | f0200 | 2 | ap_plastic | 5.5 | 12.8 | 1 / 29142 | -0.24 | 3.46 | no | yes | 0 / 1 |
| - | f0206 | 1 | ap_plastic | 4.7 | 10.8 | 8 / 27899 | -0.54 | -0.57 | no | no | 0 / 0 |
| - | f0206 | 8 | at_plastic | 5.0 | 17.8 | 1 / 27899 | -0.24 | 3.22 | no | yes | 0 / 1 |
| - | f0208 | 9 | ap_plastic | 5.2 | 14.8 | 1 / 27794 | -0.02 | 1.97 | no | yes | 0 / 1 |
| - | f0208 | 11 | ap_plastic | 5.4 | 8.3 | 51 / 27794 | -0.16 | 0.32 | no | yes | 0 / 0 |
| - | f0209 | 12 | ap_plastic | 5.0 | 13.0 | 1 / 26784 | -0.25 | 3.05 | no | yes | 0 / 1 |
| - | f0209 | 14 | ap_plastic | 5.5 | 9.3 | 32 / 26784 | -0.92 | -1.47 | no | no | 0 / 0 |
| - | f0210 | 0 | ap_plastic | 4.8 | 7.6 | 121 / 29090 | -inf | -inf | no | no | 0 / 0 |
| - | f0213 | 7 | ap_plastic | 6.6 | 7.8 | 143 / 29647 | -2.65 | -2.61 | no | no | 0 / 0 |
| - | f0217 | 4 | ap_metal | 6.2 | 10.2 | 9 / 29615 | -1.64 | 0.17 | no | yes | 0 / 0 |

## (ii) E's bright afternoon AP views (reviews/E2_crops_errors.tsv)

### M117, M120, M121, M122, M125, M126, M137

| id | frame | box | class | half | Dot (nats) | Dot rank / bg maxima | best L ref3 | best L dot | found ref3 | found dot | found @138 ref3 / dot |
|---|---|---|---|---|---|---|---|---|---|---|---|
| M117 | f0160 | 4 | ap_metal | 6.5 | 11.4 | 2 / 29528 | -3.77 | 2.30 | no | yes | 0 / 1 |
| M120 | f0166 | 1 | ap_metal | 5.9 | 17.3 | 1 / 30701 | 1.34 | 4.81 | yes | yes | 1 / 1 |
| M121 | f0167 | 2 | ap_metal | 5.2 | 10.2 | 6 / 29313 | 0.46 | 2.60 | yes | yes | 1 / 1 |
| M122 | f0167 | 3 | ap_metal | 5.5 | 6.7 | 629 / 29313 | -2.93 | -2.37 | no | no | 0 / 0 |
| M125 | f0179 | 4 | ap_metal | 7.2 | 8.2 | 104 / 29398 | -0.58 | 0.15 | no | yes | 0 / 0 |
| M126 | f0180 | 3 | ap_metal | 4.0 | 12.5 | 1 / 29959 | -2.34 | 4.02 | no | yes | 0 / 1 |
| M137 | f0195 | 2 | at_plastic | 3.9 | 11.8 | 1 / 26640 | -1.97 | -2.29 | no | no | 0 / 0 |

## (iii) Answers on no box and the triple

| session | ref3 AP/AT/no box | dot AP/AT/no box | no box added |
|---|---|---|---|
| morning | 19/48/61 | 20/47/85 | +24 |
| noon | 53/2/26 | 40/3/69 | +43 |
| afternoon | 21/14/54 | 14/19/54 | +0 |
| all | 93/64/141 | 74/69/208 | +67 +- 19.9 |

Paired block bootstrap (`python3 work/r3/lab.py cmp ref3 dot`, `work/r3/tables/cmp_ref3__dot.txt`):

```
ref3: 93 / 64 / 141 (298) [morning 19/48/61  noon 53/2/26  afternoon 21/14/54]
dot: 74 / 69 / 208 (351) [morning 20/47/85  noon 40/3/69  afternoon 14/19/54]
difference dot - ref3 at the threshold: sum +53 +- 19.4 ; AP -19 +- 8.7, AT +5 +- 5.5, no box +67 +- 19.9 ; by session +24 +- 9.3 / +31 +- 5.4 / -2 +- 15.9
difference of misses at 138 answers on no box: +27.8 +- 12.1 (share of draws below 0: 0.02)
```

## (iv) Fitted probability that a mine shows in the Dot sensor

median over frames of res[f]['par']['q'][b, 2] (state 2 = Dot), bands 0 and 1; also its quartiles.

| session | band 0 median (q25-q75) | band 1 median (q25-q75) | frames |
|---|---|---|---|
| morning | 0.275 (0.228-0.373) | 0.275 (0.228-0.373) | 75 |
| noon | 0.777 (0.558-0.815) | 0.777 (0.558-0.815) | 83 |
| afternoon | 0.768 (0.662-0.815) | 0.768 (0.662-0.815) | 59 |

With q_mono false for the Dot state the model fits one q for all bands (model.py em: q[:1, g]), hence equal columns. Prior of q for the Dot state
estimated by chain.py on the dev frames: Beta(1.64, 2.5); prior of a: Gamma(1.49, 4.93). Morning frames with fitted q < 0.1: 0 of 75; < 0.2: 11.
Prior mean of q (Dot state): 0.40. The expectation stated in advance (q near nil in the frosty morning) is NOT met: see the table (the cause is not measured here;
the prior and the two-sided Dot, which also reads dark bodies, are candidates).

## (v) quick.py output of run dot (triple, matched point, object-level reliability)

```
dot: sensors 89 / 116 / 181 (386), at 138: 106 / 133 / 138 (239 misses) | final 74 / 69 / 208 (351) [morning 20/47/85  noon 40/3/69  afternoon 14/19/54], at 138: 96 / 86 / 138 (182 misses) | law applied in 100 frames
   reliability (mean posterior->mines; bins 0.2-0.4, 0.4-0.6, 0.6-0.8, 0.8-0.95): sensors 0.29->0.31 0.49->0.57 0.70->0.57 0.88->0.89 ; sessions at 0.4-0.6: 0.48->0.70 (53) / 0.49->0.44 (66) / 0.49->0.66 (29)
   final 0.28->0.26 0.49->0.49 0.70->0.64 0.88->0.86 ; sessions at 0.4-0.6: 0.49->0.61 (56) / 0.50->0.38 (61) / 0.49->0.50 (32)
```

Reference ref3 (README): sensors 108/101/112, final 93/64/141, 157 misses at 138.

## (vi) Timing of the Dot field

During the build (3 processes in parallel, one frame per process at a time): median 5.54 s per frame, mean 5.56, max 8.80.
Alone in one process (`work/r3/stats/dot3_examples.py`, min of 3 repeats):

- f0195: Dot field 3.91 s (min of 3; all 3.91 4.34 6.12)
- f0206: Dot field 3.24 s (min of 3; all 3.95 3.24 3.88)
- f0118: Dot field 4.00 s (min of 3; all 4.88 4.00 4.97)

