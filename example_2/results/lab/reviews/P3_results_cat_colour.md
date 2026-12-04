# P3 - catalogue of bodies by colour, leave one session out

Script: `reviews/P3_cat_colour.py` (`extract` then `analyse`). All numbers below are produced by it.

## Sanity checks

- Lab run reproduction (threshold 0, rule +2 px greedy): missed AP 90, missed AT 61, answers on no box 142 (brief: 90 / 61 / 142).
- Frames with neither `scale` nor `medAT_boxes`: 0 (skipped: []). Frames with `scale` (registered): 185; others use `medAT_boxes`.
- Usable boxed views (box_sites>=0, not touching border, s>=6): morning 571 views on 17 sites, noon 637 views on 19 sites, afternoon 374 views on 21 sites.

## 3. Stability of the body features (boxed views)

Pooled within-site covariance Sw (sites with >= 2 views, divisor sum(n-1)) and between-site covariance Sb (covariance of the site means, unweighted). Ratio = trace(Sb)/trace(Sw).

| variant | morning | noon | afternoon | all |
|---|---|---|---|---|
| N1/F1 | 8.67 | 7.58 | 5.97 | 7.98 |
| N1/F2 | 9.61 | 6.69 | 6.28 | 8.45 |
| N2/F1 | 7.75 | 5.63 | 5.98 | 7.69 |
| N2/F2 | 8.51 | 5.34 | 5.68 | 7.71 |

Per site, N1/F1 (c_in, log units minus frame median; R,G,B):

| site | class | lab rel_size | n views | mean rel (views) | mean R | mean G | mean B | sd R | sd G | sd B |
|---|---|---|---|---|---|---|---|---|---|---|
| morning:0 | at_plastic | 1.15 | 35 | 1.22 | 0.264 | 0.201 | 0.202 | 0.086 | 0.082 | 0.081 |
| morning:1 | at_plastic | 0.96 | 45 | 1.01 | 0.467 | 0.345 | 0.298 | 0.080 | 0.066 | 0.062 |
| morning:2 | at_plastic | 1.06 | 43 | 1.11 | 0.248 | 0.287 | 0.279 | 0.090 | 0.060 | 0.054 |
| morning:3 | at_plastic | 0.81 | 49 | 0.87 | 0.475 | 0.390 | 0.345 | 0.086 | 0.069 | 0.069 |
| morning:4 | at_plastic | 0.76 | 44 | 0.88 | 0.291 | 0.191 | -0.314 | 0.149 | 0.105 | 0.110 |
| morning:5 | at_plastic | 0.91 | 43 | 1.02 | -0.317 | -0.150 | -0.303 | 0.191 | 0.118 | 0.093 |
| morning:6 | at_plastic | 0.99 | 44 | 1.06 | -0.585 | -0.363 | -0.384 | 0.257 | 0.148 | 0.142 |
| morning:7 | at_plastic | 0.94 | 43 | 1.04 | -1.625 | -0.233 | -0.009 | 0.365 | 0.155 | 0.137 |
| morning:8 | at_plastic | 1.03 | 50 | 1.10 | -0.047 | -0.046 | -0.206 | 0.168 | 0.109 | 0.105 |
| morning:9 | at_plastic | 1.22 | 51 | 1.26 | 0.246 | 0.187 | 0.103 | 0.108 | 0.077 | 0.080 |
| morning:10 | at_metal | 0.88 | 47 | 0.94 | -0.160 | 0.064 | 0.072 | 0.116 | 0.059 | 0.051 |
| morning:11 | at_metal | 1.04 | 45 | 1.10 | -0.087 | -0.069 | -0.304 | 0.133 | 0.106 | 0.134 |
| morning:12 | ap_plastic | 0.52 | 15 | 0.56 | -1.293 | -0.331 | -0.219 | 0.441 | 0.080 | 0.053 |
| morning:16 | ap_metal | 0.35 | 2 | 0.43 | 0.025 | -0.038 | -0.246 | 0.122 | 0.117 | 0.090 |
| morning:18 | ap_metal | 0.43 | 6 | 0.48 | 0.300 | 0.223 | -0.060 | 0.082 | 0.070 | 0.060 |
| morning:21 | ap_metal | 0.31 | 6 | 0.33 | 0.077 | 0.069 | 0.128 | 0.095 | 0.090 | 0.077 |
| morning:22 | ap_metal | 0.32 | 3 | 0.36 | 0.162 | 0.000 | -0.225 | 0.053 | 0.031 | 0.024 |
| noon:0 | ap_metal | 0.32 | 26 | 0.36 | 0.286 | 0.289 | 0.339 | 0.058 | 0.061 | 0.066 |
| noon:1 | ap_plastic | 0.34 | 33 | 0.40 | 0.064 | 0.200 | 0.166 | 0.063 | 0.068 | 0.064 |
| noon:2 | ap_plastic | 0.27 | 28 | 0.32 | -0.006 | 0.051 | 0.137 | 0.077 | 0.076 | 0.085 |
| noon:3 | ap_plastic | 0.46 | 39 | 0.50 | 0.179 | 0.233 | 0.161 | 0.048 | 0.055 | 0.053 |
| noon:4 | ap_plastic | 0.55 | 39 | 0.61 | -0.050 | 0.074 | 0.116 | 0.048 | 0.069 | 0.072 |
| noon:5 | at_plastic | 1.00 | 35 | 1.05 | 0.380 | 0.318 | 0.377 | 0.029 | 0.021 | 0.026 |
| noon:6 | at_plastic | 0.83 | 41 | 0.90 | 0.405 | 0.360 | 0.419 | 0.027 | 0.028 | 0.030 |
| noon:7 | at_metal | 1.06 | 42 | 1.13 | 0.004 | 0.059 | -0.013 | 0.033 | 0.032 | 0.050 |
| noon:8 | at_plastic | 1.09 | 43 | 1.16 | 0.177 | 0.164 | 0.262 | 0.027 | 0.029 | 0.029 |
| noon:9 | at_plastic | 0.92 | 37 | 0.98 | 0.011 | 0.065 | 0.027 | 0.038 | 0.035 | 0.042 |
| noon:10 | at_plastic | 0.80 | 39 | 0.87 | -0.214 | 0.115 | 0.280 | 0.106 | 0.112 | 0.133 |
| noon:11 | at_plastic | 0.81 | 38 | 0.87 | 0.403 | 0.309 | -0.015 | 0.042 | 0.031 | 0.069 |
| noon:12 | at_plastic | 1.03 | 37 | 1.08 | -0.037 | -0.022 | -0.009 | 0.036 | 0.036 | 0.038 |
| noon:13 | at_plastic | 1.07 | 37 | 1.14 | 0.002 | 0.050 | 0.051 | 0.027 | 0.022 | 0.029 |
| noon:14 | at_plastic | 1.21 | 35 | 1.29 | 0.214 | 0.195 | 0.230 | 0.025 | 0.021 | 0.022 |
| noon:15 | ap_metal | 0.43 | 26 | 0.49 | 0.048 | 0.078 | 0.067 | 0.062 | 0.058 | 0.063 |
| noon:16 | at_plastic | 1.06 | 30 | 1.13 | 0.308 | 0.299 | 0.358 | 0.031 | 0.030 | 0.036 |
| noon:17 | at_metal | 0.90 | 30 | 0.96 | 0.108 | 0.161 | 0.188 | 0.039 | 0.027 | 0.029 |
| noon:18 | ap_plastic | 0.49 | 2 | 0.57 | 0.025 | 0.038 | 0.037 | 0.003 | 0.015 | 0.001 |
| afternoon:0 | ap_plastic | 0.45 | 13 | 0.53 | -0.223 | -0.156 | -0.076 | 0.137 | 0.134 | 0.151 |
| afternoon:1 | ap_plastic | 0.38 | 10 | 0.48 | 0.059 | 0.140 | 0.137 | 0.091 | 0.122 | 0.119 |
| afternoon:2 | ap_plastic | 0.51 | 20 | 0.58 | 0.117 | 0.146 | 0.102 | 0.121 | 0.124 | 0.117 |
| afternoon:3 | at_plastic | 0.92 | 14 | 0.97 | -0.024 | 0.026 | -0.021 | 0.085 | 0.092 | 0.097 |
| afternoon:4 | at_plastic | 1.26 | 21 | 1.29 | 0.253 | 0.236 | 0.252 | 0.043 | 0.033 | 0.038 |
| afternoon:5 | at_plastic | 1.08 | 19 | 1.14 | -0.031 | 0.027 | 0.018 | 0.028 | 0.029 | 0.032 |
| afternoon:6 | at_plastic | 0.76 | 20 | 0.80 | -0.201 | 0.167 | 0.326 | 0.112 | 0.108 | 0.143 |
| afternoon:7 | at_plastic | 0.80 | 18 | 0.88 | 0.512 | 0.362 | -0.084 | 0.084 | 0.054 | 0.071 |
| afternoon:8 | ap_metal | 0.46 | 14 | 0.51 | -0.026 | -0.003 | 0.016 | 0.117 | 0.115 | 0.140 |
| afternoon:9 | at_plastic | 0.99 | 27 | 1.11 | 0.432 | 0.369 | 0.385 | 0.056 | 0.051 | 0.056 |
| afternoon:10 | at_plastic | 0.91 | 21 | 1.03 | 0.404 | 0.361 | 0.375 | 0.090 | 0.079 | 0.085 |
| afternoon:11 | at_plastic | 1.16 | 31 | 1.24 | 0.240 | 0.228 | 0.294 | 0.034 | 0.037 | 0.036 |
| afternoon:12 | at_plastic | 1.01 | 29 | 1.09 | -0.057 | -0.043 | -0.044 | 0.029 | 0.035 | 0.030 |
| afternoon:13 | at_plastic | 1.07 | 31 | 1.16 | 0.378 | 0.356 | 0.386 | 0.085 | 0.080 | 0.085 |
| afternoon:14 | ap_plastic | 1.02 | 25 | 1.13 | -0.053 | -0.012 | -0.064 | 0.031 | 0.027 | 0.027 |
| afternoon:15 | at_metal | 0.87 | 28 | 0.96 | 0.107 | 0.163 | 0.183 | 0.057 | 0.057 | 0.068 |
| afternoon:16 | ap_metal | 0.41 | 13 | 0.49 | 0.060 | 0.083 | 0.069 | 0.066 | 0.062 | 0.074 |
| afternoon:17 | ap_plastic | 0.43 | 12 | 0.49 | -0.357 | 0.003 | 0.049 | 0.076 | 0.105 | 0.123 |
| afternoon:18 | ap_plastic | 0.20 | 1 | 0.22 | 0.299 | 0.310 | 0.370 | nan | nan | nan |
| afternoon:19 | ap_plastic | 0.25 | 1 | 0.28 | 0.359 | 0.354 | 0.379 | nan | nan | nan |
| afternoon:20 | ap_metal | 0.24 | 6 | 0.26 | 0.264 | 0.235 | 0.301 | 0.073 | 0.076 | 0.077 |

Nearest site in each other session: d2 = Mahalanobis^2 of mean F1 (N1) with the within-site covariance pooled over all three sessions (sites with >= 2 views) + ((rel_a - rel_b)/0.1)^2, rel = mean of view rel. Columns: nearest label, class, rel, d2 (second-nearest d2 in brackets).

| site | class | rel | nearest in s2 | class | rel | d2 (2nd) | nearest in s3 | class | rel | d2 (2nd) |
|---|---|---|---|---|---|---|---|---|---|---|
| morning:0 | at_plastic | 1.22 | noon:14 | at_plastic | 1.29 | 1.3 (5.2) | afternoon:4 | at_plastic | 1.29 | 1.0 (2.9) |
| morning:1 | at_plastic | 1.01 | noon:5 | at_plastic | 1.05 | 6.7 (8.3) | afternoon:10 | at_plastic | 1.03 | 2.6 (3.7) |
| morning:2 | at_plastic | 1.11 | noon:16 | at_plastic | 1.13 | 4.0 (5.1) | afternoon:10 | at_plastic | 1.03 | 3.4 (3.4) |
| morning:3 | at_plastic | 0.87 | noon:6 | at_plastic | 0.90 | 6.4 (9.8) | afternoon:10 | at_plastic | 1.03 | 4.6 (8.0) |
| morning:4 | at_plastic | 0.88 | noon:11 | at_plastic | 0.87 | 27.0 (116.5) | afternoon:7 | at_plastic | 0.88 | 10.0 (124.0) |
| morning:5 | at_plastic | 1.02 | noon:7 | at_metal | 1.13 | 19.3 (24.8) | afternoon:14 | ap_plastic | 1.13 | 17.6 (20.0) |
| morning:6 | at_plastic | 1.06 | noon:12 | at_plastic | 1.08 | 31.3 (34.4) | afternoon:14 | ap_plastic | 1.13 | 26.1 (27.2) |
| morning:7 | at_plastic | 1.04 | noon:10 | at_plastic | 0.87 | 160.7 (218.2) | afternoon:6 | at_plastic | 0.80 | 160.5 (161.7) |
| morning:8 | at_plastic | 1.10 | noon:7 | at_metal | 1.13 | 7.9 (14.4) | afternoon:14 | ap_plastic | 1.13 | 7.9 (11.5) |
| morning:9 | at_plastic | 1.26 | noon:7 | at_metal | 1.13 | 6.2 (8.2) | afternoon:4 | at_plastic | 1.29 | 7.3 (8.7) |
| morning:10 | at_metal | 0.94 | noon:9 | at_plastic | 0.98 | 3.9 (6.8) | afternoon:3 | at_plastic | 0.97 | 4.6 (6.3) |
| morning:11 | at_metal | 1.10 | noon:7 | at_metal | 1.13 | 22.7 (32.0) | afternoon:14 | ap_plastic | 1.13 | 23.6 (28.3) |
| morning:12 | ap_plastic | 0.56 | noon:10 | at_plastic | 0.87 | 111.6 (113.7) | afternoon:17 | ap_plastic | 0.49 | 63.3 (102.0) |
| morning:16 | ap_metal | 0.43 | noon:3 | ap_plastic | 0.50 | 29.5 (29.5) | afternoon:2 | ap_plastic | 0.58 | 28.9 (29.4) |
| morning:18 | ap_metal | 0.48 | noon:11 | at_plastic | 0.87 | 16.9 (27.4) | afternoon:7 | at_plastic | 0.88 | 32.7 (34.9) |
| morning:21 | ap_metal | 0.33 | noon:2 | ap_plastic | 0.32 | 0.8 (6.1) | afternoon:8 | ap_metal | 0.51 | 5.8 (5.8) |
| morning:22 | ap_metal | 0.36 | noon:3 | ap_plastic | 0.50 | 31.6 (33.2) | afternoon:16 | ap_metal | 0.49 | 32.9 (32.9) |
| noon:0 | ap_metal | 0.36 | morning:21 | ap_metal | 0.33 | 8.3 (31.9) | afternoon:20 | ap_metal | 0.26 | 1.8 (10.0) |
| noon:1 | ap_plastic | 0.40 | morning:21 | ap_metal | 0.33 | 11.1 (33.3) | afternoon:1 | ap_plastic | 0.48 | 2.1 (4.7) |
| noon:2 | ap_plastic | 0.32 | morning:21 | ap_metal | 0.33 | 0.8 (46.9) | afternoon:20 | ap_metal | 0.26 | 7.2 (7.2) |
| noon:3 | ap_plastic | 0.50 | morning:21 | ap_metal | 0.33 | 16.9 (22.6) | afternoon:2 | ap_plastic | 0.58 | 2.3 (3.6) |
| noon:4 | ap_plastic | 0.61 | morning:21 | ap_metal | 0.33 | 10.0 (13.5) | afternoon:8 | ap_metal | 0.51 | 3.2 (3.3) |
| noon:5 | at_plastic | 1.05 | morning:2 | at_plastic | 1.11 | 6.2 (6.7) | afternoon:10 | at_plastic | 1.03 | 1.6 (1.8) |
| noon:6 | at_plastic | 0.90 | morning:3 | at_plastic | 0.87 | 6.4 (8.4) | afternoon:10 | at_plastic | 1.03 | 3.2 (5.7) |
| noon:7 | at_metal | 1.13 | morning:9 | at_plastic | 1.26 | 6.2 (7.9) | afternoon:14 | ap_plastic | 1.13 | 1.0 (2.5) |
| noon:8 | at_plastic | 1.16 | morning:0 | at_plastic | 1.22 | 5.8 (9.3) | afternoon:11 | at_plastic | 1.24 | 1.7 (6.1) |
| noon:9 | at_plastic | 0.98 | morning:10 | at_metal | 0.94 | 3.9 (11.8) | afternoon:3 | at_plastic | 0.97 | 0.4 (3.0) |
| noon:10 | at_plastic | 0.87 | morning:10 | at_metal | 0.94 | 17.1 (30.1) | afternoon:6 | at_plastic | 0.80 | 1.0 (17.3) |
| noon:11 | at_plastic | 0.87 | morning:18 | ap_metal | 0.48 | 16.9 (27.0) | afternoon:7 | at_plastic | 0.88 | 8.7 (51.0) |
| noon:12 | at_plastic | 1.08 | morning:10 | at_metal | 0.94 | 8.3 (11.4) | afternoon:12 | at_plastic | 1.09 | 0.2 (1.2) |
| noon:13 | at_plastic | 1.14 | morning:0 | at_plastic | 1.22 | 6.7 (7.5) | afternoon:5 | at_plastic | 1.14 | 0.2 (1.8) |
| noon:14 | at_plastic | 1.29 | morning:0 | at_plastic | 1.22 | 1.3 (6.1) | afternoon:4 | at_plastic | 1.29 | 0.4 (1.2) |
| noon:15 | ap_metal | 0.49 | morning:21 | ap_metal | 0.33 | 6.1 (24.3) | afternoon:16 | ap_metal | 0.49 | 0.0 (1.0) |
| noon:16 | at_plastic | 1.13 | morning:2 | at_plastic | 1.11 | 4.0 (5.2) | afternoon:13 | at_plastic | 1.16 | 0.9 (1.8) |
| noon:17 | at_metal | 0.96 | morning:2 | at_plastic | 1.11 | 5.1 (6.8) | afternoon:15 | at_metal | 0.96 | 0.0 (7.8) |
| noon:18 | ap_plastic | 0.57 | morning:21 | ap_metal | 0.33 | 8.7 (18.5) | afternoon:8 | ap_metal | 0.51 | 0.8 (1.0) |
| afternoon:0 | ap_plastic | 0.53 | morning:21 | ap_metal | 0.33 | 13.2 (29.9) | noon:18 | ap_plastic | 0.57 | 8.7 (9.8) |
| afternoon:1 | ap_plastic | 0.48 | morning:21 | ap_metal | 0.33 | 6.4 (24.5) | noon:15 | ap_metal | 0.49 | 1.0 (2.1) |
| afternoon:2 | ap_plastic | 0.58 | morning:21 | ap_metal | 0.33 | 13.5 (18.3) | noon:15 | ap_metal | 0.49 | 2.0 (2.3) |
| afternoon:3 | at_plastic | 0.97 | morning:10 | at_metal | 0.94 | 4.6 (11.5) | noon:9 | at_plastic | 0.98 | 0.4 (3.1) |
| afternoon:4 | at_plastic | 1.29 | morning:0 | at_plastic | 1.22 | 1.0 (4.3) | noon:14 | at_plastic | 1.29 | 0.4 (4.6) |
| afternoon:5 | at_plastic | 1.14 | morning:10 | at_metal | 0.94 | 7.2 (8.7) | noon:13 | at_plastic | 1.14 | 0.2 (1.2) |
| afternoon:6 | at_plastic | 0.80 | morning:10 | at_metal | 0.94 | 19.7 (32.9) | noon:10 | at_plastic | 0.87 | 1.0 (18.2) |
| afternoon:7 | at_plastic | 0.88 | morning:4 | at_plastic | 0.88 | 10.0 (32.7) | noon:11 | at_plastic | 0.87 | 8.7 (92.0) |
| afternoon:8 | ap_metal | 0.51 | morning:21 | ap_metal | 0.33 | 5.8 (23.8) | noon:18 | ap_plastic | 0.57 | 0.8 (1.5) |
| afternoon:9 | at_plastic | 1.11 | morning:1 | at_plastic | 1.01 | 3.7 (3.8) | noon:5 | at_plastic | 1.05 | 1.8 (1.8) |
| afternoon:10 | at_plastic | 1.03 | morning:1 | at_plastic | 1.01 | 2.6 (3.4) | noon:5 | at_plastic | 1.05 | 1.6 (2.6) |
| afternoon:11 | at_plastic | 1.24 | morning:0 | at_plastic | 1.22 | 2.9 (6.0) | noon:14 | at_plastic | 1.29 | 1.2 (1.7) |
| afternoon:12 | at_plastic | 1.09 | morning:10 | at_metal | 0.94 | 9.1 (13.4) | noon:12 | at_plastic | 1.08 | 0.2 (1.8) |
| afternoon:13 | at_plastic | 1.16 | morning:2 | at_plastic | 1.11 | 3.4 (5.7) | noon:16 | at_plastic | 1.13 | 0.9 (2.2) |
| afternoon:14 | ap_plastic | 1.13 | morning:8 | at_plastic | 1.10 | 7.9 (9.6) | noon:7 | at_metal | 1.13 | 1.0 (2.9) |
| afternoon:15 | at_metal | 0.96 | morning:2 | at_plastic | 1.11 | 5.0 (6.3) | noon:17 | at_metal | 0.96 | 0.0 (4.8) |
| afternoon:16 | ap_metal | 0.49 | morning:21 | ap_metal | 0.33 | 6.2 (24.4) | noon:15 | ap_metal | 0.49 | 0.0 (1.0) |
| afternoon:17 | ap_plastic | 0.49 | morning:21 | ap_metal | 0.33 | 21.0 (23.0) | noon:4 | ap_plastic | 0.61 | 9.3 (13.4) |
| afternoon:20 | ap_metal | 0.26 | morning:21 | ap_metal | 0.33 | 5.8 (46.6) | noon:0 | ap_metal | 0.36 | 1.8 (7.2) |

By-eye pairs from the brief and their mutual d2 (same definition):

| body | pair | d2 |
|---|---|---|
| square | morning:9 - noon:14 | 9.1 (rank 3 of 19 in noon) |
| square | morning:9 - afternoon:4 | 7.3 (rank 1 of 19 in afternoon) |
| square | noon:14 - afternoon:4 | 0.4 (rank 1 of 19 in afternoon) |
| yellow disc | morning:4 - noon:11 | 27.0 (rank 1 of 19 in noon) |
| yellow disc | morning:4 - afternoon:7 | 10.0 (rank 1 of 19 in afternoon) |
| yellow disc | noon:11 - afternoon:7 | 8.7 (rank 1 of 19 in afternoon) |
| blue disc | morning:7 - noon:10 | 160.7 (rank 1 of 19 in noon) |
| blue disc | morning:7 - afternoon:6 | 160.5 (rank 1 of 19 in afternoon) |
| blue disc | noon:10 - afternoon:6 | 1.0 (rank 1 of 19 in afternoon) |
| metal dome | morning:10 - noon:17 | 6.8 (rank 2 of 19 in noon) |
| metal dome | morning:10 - afternoon:15 | 6.3 (rank 2 of 19 in afternoon) |
| metal dome | noon:17 - afternoon:15 | 0.0 (rank 1 of 19 in afternoon) |

## 4. Recognition setup

Object labels (all lab objects, about 600-800 per frame): morning: boxed 880, unboxed mine 508, non-mine 52864; noon: boxed 905, unboxed mine 453, non-mine 57818; afternoon: boxed 521, unboxed mine 218, non-mine 42667. Probable sites (190, 191) are used for "unboxed mine" in morning frames only; sites removed by the lab (`L["removed"]`) are not used.

Catalogue entries (sites with >= 5 usable views in the two training sessions): held-out morning: 37 entries; held-out noon: 34 entries; held-out afternoon: 33 entries. Sigma_w = pooled within-site covariance of all training sites with >= 2 views, + ridge 0.01*trace/d*I.


## 5a. AUC, best in-box object per box vs non-mine objects

Positives: for each target box, the in-box (+2 px) object with the highest value of the score being evaluated (boxes with no lab object inside are left out; counts given). Negatives: all non-mine objects. "restricted": only objects with lab score in [-6, +3] (best in-box object chosen among those).


### all objects

| score | morning AT | morning AP | noon AT | noon AP | afternoon AT | afternoon AP | pooled AT | pooled AP |
|---|---|---|---|---|---|---|---|---|
| lab score | 0.999 | 0.992 | 1.000 | 0.997 | 0.983 | 0.995 | 0.996 | 0.996 |
| S_cat N1/F1 | 0.415 | 0.447 | 0.475 | 0.493 | 0.468 | 0.380 | 0.440 | 0.578 |
| S_cat N1/F2 | 0.345 | 0.374 | 0.445 | 0.535 | 0.396 | 0.301 | 0.411 | 0.587 |
| S_cat N2/F1 | 0.383 | 0.322 | 0.355 | 0.492 | 0.458 | 0.462 | 0.384 | 0.499 |
| S_cat N2/F2 | 0.348 | 0.415 | 0.392 | 0.550 | 0.427 | 0.449 | 0.385 | 0.511 |
| S_cat N1/F1 scale-free | 0.517 | 0.501 | 0.506 | 0.533 | 0.534 | 0.510 | 0.478 | 0.614 |
| S_cat N1/F2 scale-free | 0.450 | 0.385 | 0.537 | 0.614 | 0.491 | 0.352 | 0.460 | 0.617 |
| S_cat N2/F1 scale-free | 0.514 | 0.559 | 0.433 | 0.505 | 0.517 | 0.524 | 0.478 | 0.547 |
| S_cat N2/F2 scale-free | 0.433 | 0.380 | 0.467 | 0.627 | 0.505 | 0.451 | 0.472 | 0.534 |

Counts (pooled): AT boxes with an object 1363, AP 396, non-mine objects 153349; boxes without any object in range: {'at': 1, 'ap': 3}.

### restricted to lab score in [-6, +3]

| score | morning AT | morning AP | noon AT | noon AP | afternoon AT | afternoon AP | pooled AT | pooled AP |
|---|---|---|---|---|---|---|---|---|
| lab score | 0.939 | 0.954 | 0.489 | 0.923 | 0.805 | 0.957 | 0.856 | 0.937 |
| S_cat N1/F1 | 0.384 | 0.373 | 0.422 | 0.568 | 0.450 | 0.428 | 0.273 | 0.577 |
| S_cat N1/F2 | 0.275 | 0.313 | 0.298 | 0.486 | 0.362 | 0.316 | 0.228 | 0.536 |
| S_cat N2/F1 | 0.362 | 0.274 | 0.484 | 0.520 | 0.394 | 0.454 | 0.335 | 0.492 |
| S_cat N2/F2 | 0.324 | 0.331 | 0.430 | 0.481 | 0.354 | 0.362 | 0.327 | 0.435 |
| S_cat N1/F1 scale-free | 0.572 | 0.428 | 0.523 | 0.608 | 0.573 | 0.579 | 0.374 | 0.623 |
| S_cat N1/F2 scale-free | 0.391 | 0.371 | 0.309 | 0.698 | 0.522 | 0.355 | 0.272 | 0.610 |
| S_cat N2/F1 scale-free | 0.597 | 0.545 | 0.600 | 0.527 | 0.659 | 0.516 | 0.551 | 0.550 |
| S_cat N2/F2 scale-free | 0.427 | 0.377 | 0.492 | 0.657 | 0.514 | 0.371 | 0.444 | 0.522 |

Counts (pooled): AT boxes with an object 161, AP 168, non-mine objects 53398; boxes without any object in range: {'at': 1203, 'ap': 231}.

Best of the four (mean of pooled AT and AP AUC, all objects): N1/F1. The scale-free variant was computed for all four and is shown above; the "best" one is N1/F1 scale-free. Note this choice is made on the held-out results.


## 5b. In-frame rank of the boxes the lab misses

rank = number of non-mine objects of the frame with a higher score than the box's best in-box object (under that score). Columns: number of missed boxes with rank < 1 / < 3 / < 5. "no obj" = missed boxes with no lab object inside the box (+2 px), never counted as recognised.

Cell format: n missed: rank<1 / <3 / <5 [<=5] (no obj).

| score | morning AT | morning AP | morning all | noon AT | noon AP | noon all | afternoon AT | afternoon AP | afternoon all | pooled AT | pooled AP | pooled all |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| lab score, neg = non-mine | 42: 12/20/24 [27] (0) | 19: 4/10/13 [13] (0) | 61: 16/30/37 [40] (0) | 2: 0/0/1 [1] (0) | 50: 20/31/39 [41] (2) | 52: 20/31/40 [42] (2) | 17: 3/7/8 [11] (1) | 21: 7/10/12 [14] (1) | 38: 10/17/20 [25] (2) | 61: 15/27/33 [39] (1) | 90: 31/51/64 [68] (3) | 151: 46/78/97 [107] (4) |
| lab score, neg = all unanswered non-box objects | 42: 13/18/23 [23] (0) | 19: 3/9/11 [13] (0) | 61: 16/27/34 [36] (0) | 2: 0/0/1 [1] (0) | 50: 22/32/38 [39] (2) | 52: 22/32/39 [40] (2) | 17: 4/6/8 [11] (1) | 21: 6/11/12 [14] (1) | 38: 10/17/20 [25] (2) | 61: 17/24/32 [35] (1) | 90: 31/52/61 [66] (3) | 151: 48/76/93 [101] (4) |
| S_cat N1/F1 | 42: 0/0/1 [1] (0) | 19: 0/0/0 [0] (0) | 61: 0/0/1 [1] (0) | 2: 0/0/0 [0] (0) | 50: 0/1/1 [1] (2) | 52: 0/1/1 [1] (2) | 17: 0/0/0 [0] (1) | 21: 0/0/0 [0] (1) | 38: 0/0/0 [0] (2) | 61: 0/0/1 [1] (1) | 90: 0/1/1 [1] (3) | 151: 0/1/2 [2] (4) |
| S_cat N1/F2 | 42: 0/0/0 [0] (0) | 19: 0/0/0 [0] (0) | 61: 0/0/0 [0] (0) | 2: 0/0/0 [0] (0) | 50: 0/0/1 [1] (2) | 52: 0/0/1 [1] (2) | 17: 0/0/0 [0] (1) | 21: 0/0/0 [0] (1) | 38: 0/0/0 [0] (2) | 61: 0/0/0 [0] (1) | 90: 0/0/1 [1] (3) | 151: 0/0/1 [1] (4) |
| S_cat N2/F1 | 42: 0/0/0 [0] (0) | 19: 0/0/0 [0] (0) | 61: 0/0/0 [0] (0) | 2: 0/0/0 [0] (0) | 50: 0/2/2 [2] (2) | 52: 0/2/2 [2] (2) | 17: 0/0/0 [0] (1) | 21: 0/0/0 [0] (1) | 38: 0/0/0 [0] (2) | 61: 0/0/0 [0] (1) | 90: 0/2/2 [2] (3) | 151: 0/2/2 [2] (4) |
| S_cat N2/F2 | 42: 0/0/0 [0] (0) | 19: 0/0/0 [0] (0) | 61: 0/0/0 [0] (0) | 2: 0/0/0 [0] (0) | 50: 0/1/3 [3] (2) | 52: 0/1/3 [3] (2) | 17: 1/1/1 [1] (1) | 21: 0/1/1 [1] (1) | 38: 1/2/2 [2] (2) | 61: 1/1/1 [1] (1) | 90: 0/2/4 [4] (3) | 151: 1/3/5 [5] (4) |
| S_cat N1/F1 scale-free | 42: 0/0/0 [0] (0) | 19: 0/0/0 [0] (0) | 61: 0/0/0 [0] (0) | 2: 0/0/0 [0] (0) | 50: 0/0/0 [0] (2) | 52: 0/0/0 [0] (2) | 17: 0/0/0 [0] (1) | 21: 0/0/1 [1] (1) | 38: 0/0/1 [1] (2) | 61: 0/0/0 [0] (1) | 90: 0/0/1 [1] (3) | 151: 0/0/1 [1] (4) |
| S_cat N1/F2 scale-free | 42: 0/0/0 [0] (0) | 19: 0/0/0 [0] (0) | 61: 0/0/0 [0] (0) | 2: 0/0/0 [0] (0) | 50: 0/0/2 [2] (2) | 52: 0/0/2 [2] (2) | 17: 0/0/0 [0] (1) | 21: 0/1/1 [1] (1) | 38: 0/1/1 [1] (2) | 61: 0/0/0 [0] (1) | 90: 0/1/3 [3] (3) | 151: 0/1/3 [3] (4) |
| S_cat N2/F1 scale-free | 42: 0/0/1 [1] (0) | 19: 0/0/1 [1] (0) | 61: 0/0/2 [2] (0) | 2: 0/0/0 [0] (0) | 50: 0/0/0 [0] (2) | 52: 0/0/0 [0] (2) | 17: 0/0/0 [0] (1) | 21: 0/0/0 [0] (1) | 38: 0/0/0 [0] (2) | 61: 0/0/1 [1] (1) | 90: 0/0/1 [1] (3) | 151: 0/0/2 [2] (4) |
| S_cat N2/F2 scale-free | 42: 0/0/0 [0] (0) | 19: 0/0/0 [0] (0) | 61: 0/0/0 [0] (0) | 2: 0/0/0 [0] (0) | 50: 0/0/0 [0] (2) | 52: 0/0/0 [0] (2) | 17: 0/0/0 [0] (1) | 21: 0/0/1 [1] (1) | 38: 0/0/1 [1] (2) | 61: 0/0/0 [0] (1) | 90: 0/0/1 [1] (3) | 151: 0/0/1 [1] (4) |

Boxes the lab finds: share with rank < 3 among non-mines.

| score | morning AT | morning AP | noon AT | noon AP | afternoon AT | afternoon AP | pooled AT | pooled AP |
|---|---|---|---|---|---|---|---|---|
| lab score | 1.00 (n=537) | 1.00 (n=28) | 1.00 (n=481) | 1.00 (n=173) | 1.00 (n=285) | 1.00 (n=108) | 1.00 (n=1303) | 1.00 (n=309) |
| S_cat N1/F1 | 0.00 (n=537) | 0.00 (n=28) | 0.01 (n=481) | 0.01 (n=173) | 0.01 (n=285) | 0.00 (n=108) | 0.00 (n=1303) | 0.01 (n=309) |
| S_cat N1/F2 | 0.00 (n=537) | 0.04 (n=28) | 0.01 (n=481) | 0.01 (n=173) | 0.00 (n=285) | 0.00 (n=108) | 0.00 (n=1303) | 0.01 (n=309) |
| S_cat N2/F1 | 0.00 (n=537) | 0.00 (n=28) | 0.00 (n=481) | 0.01 (n=173) | 0.01 (n=285) | 0.00 (n=108) | 0.00 (n=1303) | 0.01 (n=309) |
| S_cat N2/F2 | 0.00 (n=537) | 0.00 (n=28) | 0.00 (n=481) | 0.00 (n=173) | 0.01 (n=285) | 0.00 (n=108) | 0.00 (n=1303) | 0.00 (n=309) |
| S_cat N1/F1 scale-free | 0.00 (n=537) | 0.04 (n=28) | 0.00 (n=481) | 0.01 (n=173) | 0.00 (n=285) | 0.00 (n=108) | 0.00 (n=1303) | 0.01 (n=309) |
| S_cat N1/F2 scale-free | 0.00 (n=537) | 0.00 (n=28) | 0.01 (n=481) | 0.01 (n=173) | 0.00 (n=285) | 0.00 (n=108) | 0.01 (n=1303) | 0.00 (n=309) |
| S_cat N2/F1 scale-free | 0.01 (n=537) | 0.00 (n=28) | 0.00 (n=481) | 0.01 (n=173) | 0.01 (n=285) | 0.01 (n=108) | 0.01 (n=1303) | 0.01 (n=309) |
| S_cat N2/F2 scale-free | 0.00 (n=537) | 0.00 (n=28) | 0.00 (n=481) | 0.00 (n=173) | 0.00 (n=285) | 0.01 (n=108) | 0.00 (n=1303) | 0.00 (n=309) |

## 5c. What-if combination Z = lab + w * clip(S_cat - q, -10, 10)

q = 99th percentile of S_cat over the frame's objects; the clip is applied to (S_cat - q). Objects closer than 3 px are merged (greedy by Z, keep the larger). Answers Z >= t, matched with the +2 px greedy rule. "FA" = answers on no box, split into on unboxed mine (um) / non-mine (nm). "@FA=142": the threshold t (lowest t with FA <= 142, pooled) and the misses there.

| score | w | morning APm/ATm/FA(um,nm) | noon APm/ATm/FA(um,nm) | afternoon APm/ATm/FA(um,nm) | pooled APm/ATm/FA(um,nm) | t@FA<=142 | pooled APm/ATm/FA(um,nm) @t |
|---|---|---|---|---|---|---|---|
| lab (merged) | - | 19/42/64(43,21) | 50/2/29(8,21) | 21/17/49(21,28) | 90/61/142(72,70) | - | - |
| S_cat N1/F1 | 0.25 | 25/87/17(14,3) | 50/2/26(7,19) | 23/17/30(14,16) | 98/106/73(35,38) | -0.609 | 76/93/142(60,82) |
| S_cat N1/F1 | 0.5 | 26/141/11(10,1) | 53/2/23(5,18) | 25/17/18(7,11) | 104/160/52(22,30) | -0.862 | 76/136/142(48,94) |
| S_cat N1/F1 | 1.0 | 34/278/5(5,0) | 56/3/18(4,14) | 34/18/9(1,8) | 124/299/32(10,22) | -1.224 | 84/264/142(40,102) |
| S_cat N1/F1 scale-free | 0.25 | 22/56/37(33,4) | 50/2/28(7,21) | 22/17/46(21,25) | 94/75/111(61,50) | -0.228 | 84/72/142(71,71) |
| S_cat N1/F1 scale-free | 0.5 | 25/76/30(27,3) | 50/2/27(7,20) | 22/17/43(20,23) | 97/95/100(54,46) | -0.385 | 78/89/142(68,74) |
| S_cat N1/F1 scale-free | 1.0 | 28/133/20(19,1) | 52/2/27(7,20) | 22/17/40(20,20) | 102/152/87(46,41) | -0.547 | 78/137/142(63,79) |
| S_cat N1/F2 | 0.25 | 25/93/21(15,6) | 58/3/17(4,13) | 34/23/24(13,11) | 117/119/62(32,30) | -0.958 | 79/97/142(62,80) |
| S_cat N1/F2 | 0.5 | 28/153/16(11,5) | 62/3/13(4,9) | 49/26/5(1,4) | 139/182/34(16,18) | -1.556 | 94/133/142(49,93) |
| S_cat N1/F2 | 1.0 | 41/297/17(4,13) | 68/7/8(2,6) | 69/51/1(0,1) | 178/355/26(6,20) | -1.872 | 126/286/142(26,116) |
| S_cat N2/F1 | 0.25 | 24/67/37(30,7) | 59/2/26(7,19) | 22/19/34(14,20) | 105/88/97(51,46) | -0.467 | 89/74/142(68,74) |
| S_cat N2/F1 | 0.5 | 25/93/30(26,4) | 66/2/22(6,16) | 30/21/24(9,15) | 121/116/76(41,35) | -0.717 | 94/99/142(60,82) |
| S_cat N2/F1 | 1.0 | 26/165/17(16,1) | 79/4/17(4,13) | 44/35/14(4,10) | 149/204/48(24,24) | -1.112 | 113/165/142(55,87) |
| S_cat N2/F2 | 0.25 | 25/81/33(28,5) | 67/2/12(4,8) | 37/24/14(6,8) | 129/107/59(38,21) | -1.022 | 95/86/142(67,75) |
| S_cat N2/F2 | 0.5 | 26/119/19(17,2) | 78/7/6(4,2) | 54/36/9(4,5) | 158/162/34(25,9) | -1.716 | 119/110/142(62,80) |
| S_cat N2/F2 | 1.0 | 33/224/8(8,0) | 99/37/2(2,0) | 78/90/4(2,2) | 210/351/14(12,2) | -2.530 | 154/227/142(51,91) |

Note: merging at 3 px changes the lab row only if two lab answers are within 3 px; it is shown for comparison with 90/61/142.

## 5d. Specific sites (N1/F1, frame scale; and scale-free)

Per boxed view of the site: lab found?, best in-box lab score, rank among non-mines of the best in-box object under S_cat, and the catalogue entry that gave its S_cat.


### morning:10 (at_metal)

| frame | k | lab found | best lab score in box | rank (S_cat) | matched entry | rank (scale-free) | matched entry (sf) |
|---|---|---|---|---|---|---|---|
| f0001 | 48.6 | yes | 10.60 | 72 | noon:3 | 179 | noon:3 |
| f0002 | 46.2 | yes | 8.05 | 33 | noon:3 | 129 | noon:3 |
| f0006 | 54.4 | yes | 7.62 | 163 | noon:3 | 250 | noon:0 |
| f0016 | 26.1 | yes | 4.97 | 115 | noon:3 | 179 | noon:3 |
| f0017 | 25.4 | yes | 2.95 | 67 | noon:3 | 162 | noon:3 |
| f0018 | 26.4 | NO | -0.32 | 59 | noon:3 | 145 | noon:3 |
| f0019 | 27.1 | yes | 3.43 | 36 | noon:3 | 217 | noon:3 |
| f0020 | 26.9 | yes | 0.50 | 70 | noon:3 | 100 | noon:3 |
| f0021 | 27.3 | yes | 0.47 | 102 | noon:3 | 232 | noon:3 |
| f0023 | 27.4 | yes | 1.24 | 188 | noon:3 | 66 | afternoon:17 |
| f0026 | 26.4 | yes | 1.03 | 305 | noon:1 | 430 | noon:1 |
| f0030 | 28.1 | NO | -1.14 | 144 | noon:3 | 254 | noon:3 |
| f0031 | 28.5 | NO | -1.34 | 3 | afternoon:12 | 45 | afternoon:12 |
| f0032 | 27.2 | yes | 0.94 | 65 | noon:3 | 194 | noon:3 |
| f0034 | 19.1 | NO | -3.06 | 310 | afternoon:2 | 359 | afternoon:14 |
| f0035 | 19.1 | NO | -3.14 | 316 | afternoon:2 | 335 | noon:15 |
| f0036 | 19.8 | NO | -3.35 | 318 | noon:3 | 446 | noon:1 |
| f0037 | 19.7 | NO | -2.11 | 169 | afternoon:16 | 75 | noon:7 |
| f0038 | 18.9 | NO | -1.65 | 602 | noon:0 | 423 | afternoon:17 |
| f0040 | 19.2 | NO | -3.49 | 302 | afternoon:2 | 211 | afternoon:5 |
| f0041 | 18.2 | NO | -2.12 | 302 | afternoon:2 | 141 | afternoon:12 |
| f0042 | 17.7 | NO | -3.19 | 318 | afternoon:2 | 296 | afternoon:5 |
| f0044 | 15.3 | NO | -1.49 | 386 | afternoon:14 | 94 | noon:7 |
| f0045 | 15.6 | NO | -1.61 | 601 | noon:3 | 125 | afternoon:14 |
| f0046 | 16.0 | NO | -1.52 | 473 | noon:3 | 555 | noon:1 |
| f0047 | 15.9 | NO | -1.38 | 580 | noon:3 | 592 | noon:1 |
| f0048 | 16.0 | NO | -1.67 | 577 | noon:3 | 544 | afternoon:15 |
| f0049 | 15.9 | NO | -0.55 | 557 | noon:3 | 542 | noon:4 |
| f0050 | 13.0 | yes | 0.30 | 748 | afternoon:2 | 654 | noon:4 |
| f0051 | 12.4 | yes | 0.54 | 732 | noon:0 | 587 | afternoon:5 |
| f0052 | 12.4 | yes | 0.47 | 793 | noon:0 | 744 | afternoon:5 |
| f0053 | 12.5 | yes | 0.48 | 776 | noon:0 | 823 | afternoon:5 |
| f0054 | 12.4 | NO | -0.14 | 729 | noon:0 | 676 | afternoon:5 |
| f0055 | 12.5 | yes | 0.32 | 720 | noon:4 | 758 | afternoon:5 |
| f0056 | 27.3 | yes | 0.92 | 50 | noon:3 | 136 | noon:3 |
| f0057 | 28.0 | yes | 0.28 | 133 | noon:3 | 178 | afternoon:17 |
| f0058 | 28.8 | yes | 0.38 | 411 | afternoon:2 | 76 | noon:1 |
| f0059 | 28.5 | NO | -0.67 | 121 | noon:3 | 153 | noon:3 |
| f0061 | 19.0 | NO | -3.08 | 252 | afternoon:2 | 159 | afternoon:17 |
| f0062 | 19.9 | NO | -3.30 | 783 | afternoon:5 | 747 | afternoon:5 |
| f0063 | 20.2 | NO | -2.18 | 502 | noon:3 | 381 | afternoon:17 |
| f0064 | 19.4 | NO | -3.31 | 551 | noon:4 | 662 | noon:4 |
| f0065 | 19.6 | yes | 1.61 | 589 | noon:4 | 608 | noon:1 |
| f0066 | 15.4 | NO | -1.78 | 556 | noon:3 | 270 | afternoon:5 |
| f0067 | 15.7 | NO | -1.01 | 526 | noon:3 | 523 | noon:1 |
| f0068 | 15.5 | NO | -1.40 | 522 | afternoon:15 | 441 | noon:4 |
| f0069 | 15.9 | NO | -1.94 | 356 | noon:3 | 65 | noon:7 |
| f0070 | 15.4 | NO | -1.49 | 596 | noon:3 | 555 | noon:1 |
| f0071 | 54.1 | yes | 11.31 | 124 | afternoon:2 | 120 | afternoon:2 |
| f0072 | 53.6 | yes | 16.08 | 117 | noon:3 | 154 | afternoon:17 |

morning:10: 28 boxes missed by the lab; of these rank<1: 0, <3: 0, <5: 1.

### noon:15 (ap_metal)

| frame | k | lab found | best lab score in box | rank (S_cat) | matched entry | rank (scale-free) | matched entry (sf) |
|---|---|---|---|---|---|---|---|
| f0077 | 42.0 | NO | -0.04 | 24 | afternoon:16 | 123 | afternoon:16 |
| f0089 | 44.0 | NO | -1.76 | 141 | afternoon:12 | 114 | afternoon:15 |
| f0091 | 52.6 | NO | -2.45 | 122 | afternoon:16 | 68 | afternoon:16 |
| f0092 | 53.7 | yes | 0.05 | 109 | afternoon:1 | 178 | afternoon:14 |
| f0106 | 28.0 | NO | -0.23 | 87 | afternoon:16 | 303 | afternoon:16 |
| f0107 | 26.3 | NO | -1.27 | 69 | afternoon:16 | 97 | afternoon:16 |
| f0108 | 26.5 | NO | -0.48 | 197 | afternoon:16 | 222 | afternoon:16 |
| f0109 | 25.9 | yes | 0.23 | 66 | afternoon:16 | 85 | afternoon:5 |
| f0111 | 23.9 | yes | 0.61 | 89 | afternoon:16 | 265 | afternoon:12 |
| f0112 | 24.6 | NO | -0.58 | 2 | afternoon:16 | 23 | afternoon:16 |
| f0118 | 18.3 | yes | 1.39 | 659 | afternoon:14 | 677 | afternoon:12 |
| f0119 | 17.7 | NO | -0.73 | 328 | afternoon:1 | 683 | afternoon:1 |
| f0120 | 17.3 | NO | -0.36 | 326 | afternoon:16 | 247 | afternoon:12 |
| f0121 | 17.4 | yes | 0.40 | 313 | afternoon:16 | 676 | afternoon:14 |
| f0122 | 17.5 | yes | 1.24 | 31 | afternoon:16 | 226 | afternoon:16 |
| f0123 | 17.2 | yes | 2.11 | 392 | afternoon:1 | 180 | afternoon:15 |
| f0124 | 18.2 | yes | 0.58 | 260 | afternoon:1 | 301 | afternoon:15 |
| f0134 | 14.5 | NO | -1.75 | 381 | afternoon:12 | 242 | afternoon:16 |
| f0140 | 26.1 | NO | -0.20 | 54 | afternoon:16 | 121 | afternoon:16 |
| f0141 | 27.7 | yes | 0.32 | 31 | afternoon:16 | 48 | afternoon:16 |
| f0142 | 28.9 | yes | 0.08 | 330 | afternoon:16 | 301 | afternoon:16 |
| f0145 | 17.6 | yes | 0.18 | 359 | afternoon:1 | 588 | afternoon:14 |
| f0146 | 18.6 | NO | -1.28 | 492 | afternoon:1 | 591 | afternoon:15 |
| f0148 | 18.0 | yes | 0.75 | 309 | afternoon:12 | 329 | afternoon:16 |
| f0151 | 14.8 | NO | -2.07 | 336 | afternoon:5 | 195 | afternoon:16 |
| f0154 | 37.3 | NO | -0.27 | 338 | afternoon:16 | 475 | afternoon:16 |
| f0155 | 42.7 | yes | 0.09 | 202 | afternoon:16 | 0 | afternoon:16 |

noon:15: 14 boxes missed by the lab; of these rank<1: 0, <3: 1, <5: 1.

### noon:1 (ap_plastic)

| frame | k | lab found | best lab score in box | rank (S_cat) | matched entry | rank (scale-free) | matched entry (sf) |
|---|---|---|---|---|---|---|---|
| f0078 | 45.6 | yes | 10.18 | 277 | afternoon:14 | 116 | afternoon:14 |
| f0080 | 45.0 | yes | 15.68 | 165 | afternoon:14 | 418 | afternoon:14 |
| f0081 | 48.3 | yes | 18.82 | 413 | afternoon:14 | 532 | afternoon:14 |
| f0086 | 42.5 | yes | 16.18 | 75 | afternoon:14 | 264 | afternoon:14 |
| f0087 | 47.5 | yes | 12.93 | 112 | afternoon:14 | 342 | afternoon:14 |
| f0088 | 50.3 | yes | 6.42 | 32 | afternoon:3 | 144 | afternoon:3 |
| f0094 | 46.7 | yes | 10.12 | 415 | afternoon:14 | 464 | afternoon:14 |
| f0095 | 47.4 | yes | 15.33 | 530 | afternoon:14 | 681 | afternoon:14 |
| f0100 | 31.4 | yes | 13.81 | 47 | afternoon:14 | 193 | afternoon:14 |
| f0101 | 24.8 | yes | 8.19 | 290 | afternoon:14 | 374 | afternoon:3 |
| f0102 | 24.7 | yes | 7.20 | 16 | afternoon:14 | 151 | afternoon:14 |
| f0103 | 24.6 | yes | 7.77 | 92 | afternoon:14 | 199 | afternoon:14 |
| f0104 | 25.4 | yes | 10.03 | 67 | afternoon:14 | 194 | afternoon:3 |
| f0105 | 27.1 | yes | 4.39 | 305 | afternoon:3 | 17 | afternoon:14 |
| f0113 | 29.0 | yes | 12.73 | 0 | afternoon:14 | 15 | afternoon:14 |
| f0114 | 28.8 | yes | 8.58 | 231 | afternoon:14 | 84 | afternoon:14 |
| f0115 | 30.1 | yes | 11.84 | 27 | afternoon:14 | 50 | afternoon:14 |
| f0116 | 29.2 | yes | 8.78 | 102 | afternoon:14 | 217 | afternoon:14 |
| f0117 | 20.0 | NO | -0.40 | 124 | afternoon:14 | 39 | afternoon:14 |
| f0118 | 18.3 | NO | -0.24 | 136 | afternoon:1 | 34 | afternoon:14 |
| f0125 | 18.5 | NO | -1.53 | 73 | afternoon:3 | 138 | afternoon:14 |
| f0126 | 18.3 | NO | -0.47 | 109 | afternoon:14 | 23 | afternoon:14 |
| f0132 | 13.8 | NO | -1.65 | 52 | afternoon:16 | 209 | afternoon:14 |
| f0133 | 14.7 | NO | -3.64 | 137 | afternoon:14 | 100 | afternoon:2 |
| f0135 | 14.6 | NO | -0.79 | 30 | afternoon:14 | 188 | afternoon:14 |
| f0136 | 14.9 | NO | -0.03 | 58 | afternoon:14 | 161 | afternoon:12 |
| f0138 | 13.8 | NO | -1.56 | 127 | afternoon:5 | 188 | afternoon:16 |
| f0139 | 26.1 | yes | 10.10 | 75 | afternoon:14 | 68 | afternoon:14 |
| f0142 | 28.9 | yes | 5.28 | 30 | afternoon:14 | 40 | afternoon:14 |
| f0143 | 29.7 | yes | 10.18 | 100 | afternoon:14 | 168 | afternoon:14 |
| f0144 | 18.2 | NO | -0.92 | 62 | afternoon:1 | 216 | afternoon:14 |
| f0145 | 17.6 | NO | -2.49 | 39 | afternoon:1 | 194 | afternoon:14 |
| f0146 | 18.6 | NO | -1.92 | 210 | afternoon:5 | 272 | afternoon:16 |
| f0149 | 14.7 | NO | -1.75 | 28 | afternoon:14 | 188 | afternoon:14 |
| f0150 | 14.1 | NO | -2.80 | 43 | afternoon:14 | 239 | afternoon:14 |
| f0151 | 14.8 | NO | -3.16 | 50 | afternoon:14 | 109 | afternoon:14 |
| f0156 | 44.7 | yes | 12.22 | 575 | afternoon:14 | 674 | afternoon:14 |
| f0157 | 46.4 | yes | 17.42 | 532 | afternoon:14 | 594 | afternoon:14 |
| f0158 | 48.8 | yes | 14.48 | 250 | afternoon:14 | 480 | afternoon:14 |

noon:1: 15 boxes missed by the lab; of these rank<1: 0, <3: 0, <5: 0.

## Deviations from the brief, implementation choices, notes

- Catalogue views: exact disc / annulus means at the exact (float) box centre with R = s/2, **not refined** (as the brief says). Lab objects: means from FFT maps (normalised convolution: mean over in-frame pixels only) at radii quantised to the grid r_j = 1.15^j, j = 0..27 (1 to 43.5 px); radii below 1 px are clamped to 1 (disc 0.6R = centre pixel only).
- Refinement: over the 29 integer offsets with dy^2+dx^2 <= 9 (clipped to the frame), maximise the Euclidean norm of the 3-vector c_in - c_ring, in N1 units for N1 variants and in N2 units for N2 variants, separately per radius. F1 and F2 share the refined position.
- Sigma_w for recognition: pooled within-site covariance over all training-session sites with >= 2 usable views (not only the >= 5-view catalogue sites), plus ridge 0.01*trace(Sigma)/d * I. Mahalanobis uses colour only; size enters only through R_e.
- Nearest-site table (section 3): descriptive; it uses the within-site covariance pooled over all three sessions, and rel = mean over usable views of s/k (k = `scale` else `medAT_boxes`); the lab's `rel_size` is shown next to it in the per-site table.
- The frame scale k of held-out frames comes from `layouts.pkl`, whose registration / scale used the boxes of all sessions. So the "frame scale" variants use a target-derived k in the held-out session (as the brief prescribes); the scale-free variants do not. No held-out target enters the catalogue means or Sigma_w.
- "Unboxed mine": within 0.5k of any projected site of the frame's session in `L['sites']` (includes the probable sites 190/191, which are also in `L['sites']` as morning:90/91; sites in `L['removed']` excluded); registered frames only.
- Scale-free: k grid 6*1.15^i <= 60 (17 values), minimum over k and e; computed for all four variants (shown in every table).
- "Best of four" (N1/F1) is chosen on the held-out AUCs themselves.
- 5b: a box with no lab object inside (+2 px) gets rank = infinity. The extra baseline row "neg = all unanswered non-box objects" reproduces the brief's 48 / 76 / 101 (rank 0, <3, <=5) for the lab score; the bracketed [<=5] column is added for this comparison.
- 5c: the clip [-10, 10] is applied to (S_cat - q). Merge: greedy by Z, an object is dropped if within < 3 px of a kept one. The lab row is also passed through the merge (it gives 90/61/142 unchanged). t@FA<=142: lowest observed Z with pooled FA <= 142 found by bisection (FA is not strictly monotone in t, so this is approximate).
- Diagnostic `reviews/P3_cat_colour_diag.py` -> `reviews/P3_cat_colour_diag.md` (N1/F1, N1/F2, frame scale): S_cat without refinement at the true box centres and at the lab objects. Box-centre AUCs vs non-mine objects are also below 0.5 in 5 of 6 (session, class) cells for F1 (pooled AT 0.425, AP 0.541); about a third of the non-mine objects take their S_cat from afternoon:12 or noon:12, entries whose mean colour is within 0.06 of the frame median.
- AUCs below 0.5 in the tables are reported as obtained; no sign flip was applied.


## Run time

analyse: 265 s (extract time is printed by the extract step; see the end of this file).

extract (last run, 4 processes, shared machine at load ~15): 962 s; in the reported run it covered 202 frames (15 frames were cached by an earlier interrupted run, ~10 s per frame per process). Diagnostic script: ~225 s.
