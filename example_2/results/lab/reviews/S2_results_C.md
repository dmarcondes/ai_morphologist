# S2-C: sign coherence of thermal contrast (January)

All 217 lwir frames are palette ("ironbow") renderings by the 4-level test (0 grey); tau = R+G+B*clip((G-160)/60,0,1).
z = K / (1.4826 MAD of K over 3000 random non-box centres, same r class); MAD is about the median, K is not re-centred.
"showing" = max(|z1|,|z2|) >= 2.5; sign = sign of the larger. r = sqrt(h*w)/2, h = y1-y0.

## 0. Null of the procedure (frame box radii placed at random non-box centres, shift re-optimised; 5 reps/frame)

| session | n | P95 abs z1 unshifted | shifted | P95 abs z2 unshifted | shifted | showing unshifted | showing shifted | hot among showing (shifted) |
|---|---|---|---|---|---|---|---|---|
| morning | 3110 | 2.51 | 3.98 | 2.32 | 2.85 | 8% | 17% | 56% |
| noon | 3491 | 3.70 | 7.46 | 2.65 | 3.33 | 14% | 22% | 68% |
| afternoon | 2130 | 2.71 | 5.30 | 2.40 | 3.37 | 9% | 21% | 68% |
| all | 8731 | 3.06 | 5.44 | 2.44 | 3.13 | 11% | 20% | 64% |

Frame shifts (dy,dx): median (0,-2); share at the +-8 border: 11%; by session median: morning (1,-1), noon (-1,-2), afternoon (1,-5)

## 1a. Showing and hot share, session x class (shifted; [unshifted])

| session | class | n | showing | hot among showing | showing [unsh] | hot [unsh] | median z1 | median z2 |
|---|---|---|---|---|---|---|---|---|
| morning | ap_plastic | 25 | 40% | 50% | 52% | 38% | -1.49 | -0.28 |
| morning | ap_metal | 22 | 64% | 100% | 55% | 100% | 5.71 | 0.89 |
| morning | at_plastic | 480 | 95% | 100% | 95% | 100% | 10.11 | 3.49 |
| morning | at_metal | 99 | 57% | 98% | 59% | 98% | 3.68 | 0.86 |
| morning | all | 626 | 86% | 99% | 86% | 98% | 9.00 | 3.11 |
| noon | ap_plastic | 168 | 76% | 94% | 54% | 80% | 5.95 | 1.18 |
| noon | ap_metal | 55 | 62% | 24% | 40% | 9% | -1.32 | -0.50 |
| noon | at_plastic | 425 | 55% | 71% | 50% | 76% | 0.24 | 0.25 |
| noon | at_metal | 58 | 62% | 25% | 53% | 29% | -1.71 | -0.43 |
| noon | all | 706 | 61% | 71% | 51% | 69% | 1.10 | 0.46 |
| afternoon | ap_plastic | 83 | 36% | 97% | 29% | 100% | 1.09 | 0.05 |
| afternoon | ap_metal | 46 | 46% | 95% | 37% | 100% | 1.25 | 0.48 |
| afternoon | at_plastic | 275 | 85% | 100% | 72% | 96% | 5.88 | 3.72 |
| afternoon | at_metal | 27 | 78% | 100% | 56% | 100% | 4.39 | 1.97 |
| afternoon | all | 431 | 71% | 99% | 59% | 97% | 4.43 | 2.91 |

By size class (shifted):

| session | size | AP n | AP showing | AP hot | AT n | AT showing | AT hot |
|---|---|---|---|---|---|---|---|
| morning | r<4 | 1 | 100% | 0% | 0 | - | - |
| morning | 4-6 | 2 | 100% | 50% | 28 | 75% | 100% |
| morning | 6-9 | 33 | 42% | 86% | 208 | 83% | 99% |
| morning | r>=9 | 11 | 64% | 86% | 343 | 93% | 100% |
| noon | r<4 | 55 | 82% | 84% | 0 | - | - |
| noon | 4-6 | 80 | 72% | 72% | 10 | 60% | 67% |
| noon | 6-9 | 58 | 74% | 79% | 151 | 50% | 65% |
| noon | r>=9 | 30 | 50% | 93% | 322 | 59% | 65% |
| afternoon | r<4 | 14 | 7% | 0% | 15 | 73% | 100% |
| afternoon | 4-6 | 62 | 27% | 94% | 57 | 86% | 100% |
| afternoon | 6-9 | 31 | 55% | 100% | 84 | 83% | 99% |
| afternoon | r>=9 | 22 | 73% | 100% | 146 | 85% | 100% |

## 1b. Per frame (>= 3 showing boxes): hot share h_f

| session | material | frames | 0 | (0,.2] | (.2,.4] | (.4,.6] | (.6,.8] | (.8,1) | 1 | unanimous (>=2 showing of material) |
|---|---|---|---|---|---|---|---|---|---|---|
| morning | plastic | 73 | 0 | 0 | 0 | 0 | 1 | 5 | 67 | 67/73 |
| morning | metal | 59 | 0 | 0 | 0 | 1 | 0 | 0 | 58 | 9/10 |
| noon | plastic | 68 | 1 | 0 | 0 | 7 | 36 | 6 | 18 | 19/68 |
| noon | metal | 47 | 32 | 0 | 1 | 3 | 0 | 0 | 11 | 16/20 |
| afternoon | plastic | 45 | 0 | 0 | 0 | 0 | 0 | 0 | 45 | 45/45 |
| afternoon | metal | 28 | 0 | 0 | 0 | 0 | 0 | 0 | 28 | 10/10 |

Frames (>=3 showing) with both showing plastic and showing metal, majority signs not tied: morning: metal majority differs from plastic in 0/58 (ties 1), noon: metal majority differs from plastic in 32/43 (ties 4), afternoon: metal majority differs from plastic in 0/28 (ties 0)

## 1c. Background clutter sign balance (3000 random non-box centres; r = median AT radius, and half)

| session | r | stat | median P(z>=2.5) | median P(z<=-2.5) | median b_f | IQR b_f |
|---|---|---|---|---|---|---|
| morning | r_AT | z1 | 0.023 | 0.022 | 0.51 | 0.44-0.56 |
| morning | r_AT | z2 | 0.020 | 0.019 | 0.51 | 0.47-0.57 |
| morning | r_AT | show | 0.038 | 0.039 | 0.49 | 0.44-0.53 |
| morning | r_AT/2 | z1 | 0.050 | 0.046 | 0.53 | 0.49-0.55 |
| morning | r_AT/2 | z2 | 0.026 | 0.024 | 0.50 | 0.45-0.55 |
| morning | r_AT/2 | show | 0.065 | 0.065 | 0.50 | 0.46-0.52 |
| noon | r_AT | z1 | 0.037 | 0.015 | 0.67 | 0.60-0.74 |
| noon | r_AT | z2 | 0.022 | 0.010 | 0.69 | 0.63-0.77 |
| noon | r_AT | show | 0.052 | 0.022 | 0.66 | 0.59-0.72 |
| noon | r_AT/2 | z1 | 0.067 | 0.037 | 0.63 | 0.53-0.68 |
| noon | r_AT/2 | z2 | 0.034 | 0.016 | 0.66 | 0.58-0.71 |
| noon | r_AT/2 | show | 0.082 | 0.053 | 0.60 | 0.51-0.66 |
| afternoon | r_AT | z1 | 0.028 | 0.019 | 0.60 | 0.57-0.64 |
| afternoon | r_AT | z2 | 0.023 | 0.017 | 0.59 | 0.54-0.64 |
| afternoon | r_AT | show | 0.046 | 0.034 | 0.57 | 0.54-0.62 |
| afternoon | r_AT/2 | z1 | 0.051 | 0.031 | 0.57 | 0.53-0.65 |
| afternoon | r_AT/2 | z2 | 0.028 | 0.019 | 0.58 | 0.55-0.63 |
| afternoon | r_AT/2 | show | 0.067 | 0.048 | 0.55 | 0.50-0.61 |

b_f used in (d) = add-one-smoothed hot share of "showing" random centres, both radii pooled.

## 1d. Worth of a shared sign

| session | frames | med ln(h/b) [q1,q3] | med ln((1-h)/(1-b)) [q1,q3] | showing mines | lose > 1 nat | gain > 1 nat |
|---|---|---|---|---|---|---|
| morning | 75 | 0.58 [0.53,0.65] | -1.43 [-1.73,-1.25] | 538 | 4 | 0 |
| noon | 80 | -0.00 [-0.13,0.25] | 0.00 [-0.55,0.22] | 431 | 2 | 0 |
| afternoon | 59 | 0.39 [0.28,0.50] | -1.08 [-1.42,-0.71] | 305 | 0 | 0 |

Mines losing > 1 nat (1d): (session, class, frame, site, r px, sign, ln factor)
Counts by session/class/sign: morning/ap_plastic/cold: 3, morning/at_plastic/cold: 1, noon/at_metal/cold: 1, noon/at_plastic/cold: 1
- morning ap_plastic f0019 morning:12 6.8 cold -1.16
- morning ap_plastic f0038 morning:12 5.0 cold -1.25
- morning at_plastic f0048 morning:14 7.5 cold -1.26
- morning ap_plastic f0049 morning:12 3.7 cold -1.11
- noon at_metal f0149 noon:17 6.5 cold -1.11
- noon at_plastic f0152 noon:6 6.5 cold -1.01

## 1e. Worth of a shared sign (leave-one-out h_f)

| session | frames | med ln(h/b) [q1,q3] | med ln((1-h)/(1-b)) [q1,q3] | showing mines | lose > 1 nat | gain > 1 nat |
|---|---|---|---|---|---|---|
| morning | 75 | 0.58 [0.53,0.65] | -1.43 [-1.73,-1.25] | 538 | 7 | 0 |
| noon | 80 | -0.00 [-0.13,0.25] | 0.00 [-0.55,0.22] | 431 | 9 | 0 |
| afternoon | 59 | 0.39 [0.28,0.50] | -1.08 [-1.42,-0.71] | 305 | 0 | 0 |

Mines losing > 1 nat (1e): (session, class, frame, site, r px, sign, ln factor)
Counts by session/class/sign: morning/ap_plastic/cold: 5, morning/at_metal/cold: 1, morning/at_plastic/cold: 1, noon/ap_plastic/cold: 1, noon/at_metal/cold: 5, noon/at_plastic/cold: 3
- morning at_metal f0014 morning:23 11.9 cold -1.32
- morning ap_plastic f0017 morning:12 6.2 cold -1.55
- morning ap_plastic f0019 morning:12 6.8 cold -1.76
- morning ap_plastic f0038 morning:12 5.0 cold -1.86
- morning at_plastic f0048 morning:14 7.5 cold -1.87
- morning ap_plastic f0049 morning:12 3.7 cold -1.73
- morning ap_plastic f0072 morning:18 9.2 cold -1.32
- noon ap_plastic f0102 noon:1 4.4 cold -1.07
- noon at_plastic f0136 noon:6 6.5 cold -1.1
- noon at_metal f0136 noon:17 6.7 cold -1.1
- noon at_metal f0137 noon:17 6.0 cold -1.33
- noon at_metal f0138 noon:17 6.2 cold -1.47
- noon at_metal f0149 noon:17 6.5 cold -1.7
- noon at_metal f0150 noon:17 6.4 cold -1.15
- noon at_plastic f0150 noon:6 5.7 cold -1.15
- noon at_plastic f0152 noon:6 6.5 cold -1.6

## 2. Time series by physical site (sites with >= 15 boxes)

Spearman rho of z2 with frame index (t) and with r; z medians in first/middle/last third of the site's frames.

| site | class | n | z1 thirds | z2 thirds | hot (showing) | showing | rho(z2,t) | rho(z2,r) | rho(r,t) | rho(Lbody,t) | rho(dL,t) | Lbody thirds |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| morning:0 | at_plastic | 36 | 17.3/20.8/20.4 | 3.7/3.7/4.5 | 100% | 100% | 0.16 | 0.04 | -0.38 | 0.28 | 0.21 | 70.2/77.3/74.2 |
| morning:1 | at_plastic | 45 | 14.7/17.9/17.8 | 4.7/6.0/5.7 | 100% | 100% | 0.32 | -0.77 | -0.28 | 0.16 | 0.15 | 77.1/80.6/81.4 |
| morning:2 | at_plastic | 44 | 7.8/10.3/9.1 | 2.1/2.3/2.6 | 100% | 100% | 0.22 | -0.03 | -0.29 | 0.10 | -0.03 | 72.6/74.2/74.3 |
| morning:3 | at_plastic | 51 | 10.4/10.5/11.7 | 2.5/2.2/2.8 | 100% | 100% | 0.18 | -0.31 | -0.37 | 0.09 | 0.15 | 82.8/80.9/84.2 |
| morning:4 | at_plastic | 46 | 6.3/5.1/6.7 | 3.0/5.4/3.4 | 100% | 100% | 0.25 | -0.57 | -0.63 | -0.01 | 0.11 | 70.4/65.9/70.7 |
| morning:5 | at_plastic | 44 | 15.0/13.2/19.8 | 4.8/4.3/6.3 | 100% | 100% | 0.23 | -0.58 | -0.51 | -0.11 | 0.11 | 52.3/51.2/50.4 |
| morning:6 | at_plastic | 45 | 9.2/9.8/8.4 | 3.7/3.9/3.7 | 100% | 100% | 0.05 | -0.56 | -0.48 | -0.45 | -0.42 | 46.5/44.4/41.7 |
| morning:7 | at_plastic | 45 | 4.1/1.2/2.3 | 0.1/-0.2/-0.3 | 100% | 53% | -0.63 | 0.45 | -0.70 | 0.01 | 0.04 | 46.4/45.7/48.1 |
| morning:8 | at_plastic | 51 | 9.8/9.7/12.9 | 4.5/4.4/5.8 | 100% | 100% | 0.09 | -0.49 | -0.50 | -0.41 | -0.40 | 60.3/59.0/54.9 |
| morning:9 | at_plastic | 51 | 8.5/8.3/8.7 | 2.3/2.1/1.8 | 100% | 100% | -0.12 | -0.31 | -0.50 | 0.06 | 0.31 | 68.0/69.6/67.3 |
| morning:10 | at_metal | 50 | 2.1/0.0/1.6 | 0.3/-0.3/-0.1 | 100% | 16% | -0.52 | 0.67 | -0.33 | -0.17 | -0.20 | 59.9/58.5/58.8 |
| morning:11 | at_metal | 48 | 10.2/8.6/9.5 | 4.1/4.4/5.1 | 100% | 100% | 0.32 | -0.60 | -0.69 | -0.05 | 0.06 | 54.3/54.7/55.8 |
| morning:12 | ap_plastic | 15 | -2.2/-1.1/-2.0 | -0.6/-0.3/-1.2 | 0% | 27% | -0.53 | 0.52 | -0.33 | -0.46 | 0.01 | 43.7/39.6/40.8 |
| noon:0 | ap_metal | 27 | -0.0/1.3/-0.3 | 1.2/0.9/0.9 | 50% | 44% | 0.01 | -0.15 | -0.31 | 0.11 | 0.19 | 81.0/79.8/83.7 |
| noon:1 | ap_plastic | 39 | 5.6/5.9/5.1 | 1.0/0.9/1.3 | 97% | 85% | 0.02 | -0.24 | -0.40 | -0.34 | -0.24 | 74.1/73.0/70.3 |
| noon:2 | ap_plastic | 30 | 8.0/10.9/8.3 | 1.5/1.8/1.3 | 96% | 93% | -0.07 | -0.33 | -0.31 | -0.12 | -0.10 | 64.9/67.9/65.1 |
| noon:3 | ap_plastic | 39 | 0.8/4.0/3.8 | 0.4/1.0/0.8 | 94% | 44% | 0.38 | -0.48 | -0.40 | -0.24 | -0.17 | 76.7/75.3/75.9 |
| noon:4 | ap_plastic | 39 | 7.5/8.0/7.6 | 1.4/1.2/1.4 | 95% | 95% | 0.08 | -0.15 | -0.42 | -0.69 | -0.66 | 68.5/64.6/62.9 |
| noon:5 | at_plastic | 36 | -1.8/-0.5/-0.5 | -0.5/-0.6/-0.5 | 25% | 11% | -0.18 | 0.12 | -0.55 | -0.12 | 0.16 | 83.9/82.7/83.6 |
| noon:6 | at_plastic | 41 | -3.5/-3.2/-2.7 | 0.7/0.6/0.7 | 0% | 63% | 0.04 | -0.21 | -0.53 | 0.19 | 0.37 | 86.4/87.0/87.1 |
| noon:7 | at_metal | 50 | 1.6/1.1/2.6 | 0.1/0.6/0.8 | 100% | 32% | 0.24 | -0.21 | -0.43 | -0.33 | -0.26 | 65.7/64.9/64.1 |
| noon:8 | at_plastic | 47 | -1.4/-2.1/-1.8 | -0.6/-0.6/-0.6 | 0% | 28% | 0.10 | 0.17 | -0.37 | 0.17 | 0.09 | 74.5/76.5/75.5 |
| noon:9 | at_plastic | 42 | 0.8/0.4/0.8 | -0.2/-0.8/-0.8 | 100% | 7% | -0.17 | 0.15 | -0.47 | -0.07 | -0.08 | 67.1/66.0/66.3 |
| noon:10 | at_plastic | 41 | 6.9/9.5/8.9 | 2.5/2.2/2.9 | 100% | 100% | 0.15 | -0.12 | -0.39 | -0.39 | -0.38 | 70.5/65.2/61.6 |
| noon:11 | at_plastic | 39 | -0.7/-0.4/-0.1 | -0.5/-0.6/-0.7 | 0% | 3% | 0.07 | -0.28 | -0.60 | -0.16 | -0.15 | 85.5/84.0/84.6 |
| noon:12 | at_plastic | 37 | 6.7/5.6/10.0 | 2.8/1.9/4.1 | 100% | 100% | 0.32 | -0.38 | -0.57 | 0.06 | 0.22 | 64.7/63.3/64.0 |
| noon:13 | at_plastic | 41 | 7.2/7.6/10.7 | 2.2/1.8/2.2 | 100% | 100% | 0.14 | -0.17 | -0.47 | -0.12 | 0.12 | 66.5/66.0/65.9 |
| noon:14 | at_plastic | 36 | 4.8/5.1/7.9 | 1.5/1.0/2.1 | 100% | 97% | 0.31 | -0.41 | -0.51 | 0.01 | 0.09 | 76.7/76.5/76.7 |
| noon:15 | ap_metal | 27 | -1.8/-1.6/-1.6 | -3.2/-2.7/-2.4 | 0% | 74% | 0.27 | -0.16 | -0.36 | -0.44 | -0.28 | 71.4/70.5/68.0 |
| noon:16 | at_plastic | 30 | -3.1/-2.1/-2.3 | -0.2/-0.2/-0.7 | 0% | 57% | -0.26 | 0.04 | -0.59 | -0.58 | -0.57 | 85.7/84.8/82.4 |
| noon:17 | at_metal | 30 | -5.1/-3.7/-3.4 | -1.6/-1.2/-0.9 | 0% | 93% | 0.61 | -0.59 | -0.63 | 0.07 | 0.12 | 73.0/73.0/73.5 |
| afternoon:2 | ap_plastic | 20 | 0.4/1.1/0.3 | -0.3/-0.6/-0.6 | 100% | 15% | -0.27 | 0.43 | 0.23 | -0.18 | -0.18 | 63.8/65.6/59.9 |
| afternoon:4 | at_plastic | 21 | -0.1/0.3/-0.5 | -0.1/-0.4/-0.3 | - | 0% | -0.28 | 0.68 | -0.16 | -0.09 | 0.05 | 71.2/69.7/68.8 |
| afternoon:5 | at_plastic | 20 | 4.2/5.0/4.5 | 2.8/2.9/3.0 | 100% | 100% | 0.04 | 0.47 | -0.27 | -0.15 | 0.38 | 57.8/57.6/57.0 |
| afternoon:6 | at_plastic | 20 | 3.9/5.6/5.1 | 4.2/4.6/4.2 | 100% | 100% | 0.05 | -0.32 | -0.15 | -0.19 | -0.12 | 65.3/62.5/63.0 |
| afternoon:7 | at_plastic | 22 | 8.6/10.8/8.6 | 3.5/4.9/3.8 | 100% | 95% | 0.07 | 0.01 | 0.12 | 0.14 | 0.13 | 77.0/79.5/79.2 |
| afternoon:9 | at_plastic | 28 | 15.8/12.1/12.1 | 7.2/5.8/6.5 | 100% | 96% | -0.10 | -0.50 | 0.35 | 0.06 | -0.08 | 80.1/79.1/79.9 |
| afternoon:10 | at_plastic | 22 | 2.4/5.0/3.2 | 3.9/3.3/3.7 | 100% | 95% | -0.15 | -0.15 | 0.63 | 0.10 | 0.08 | 76.0/81.5/79.4 |
| afternoon:11 | at_plastic | 31 | 4.2/3.6/3.0 | 2.3/2.6/1.7 | 96% | 90% | -0.02 | -0.47 | 0.20 | -0.30 | -0.31 | 70.3/70.0/70.0 |
| afternoon:12 | at_plastic | 30 | 8.5/9.4/6.5 | 4.5/5.6/4.3 | 100% | 100% | -0.02 | -0.40 | -0.56 | 0.05 | 0.11 | 55.4/53.5/55.2 |
| afternoon:13 | at_plastic | 31 | 9.5/14.8/9.1 | 3.3/4.4/4.0 | 100% | 100% | 0.32 | -0.56 | -0.59 | -0.46 | -0.25 | 81.0/74.4/75.0 |
| afternoon:14 | ap_plastic | 29 | 4.5/6.7/4.4 | 4.0/4.5/3.0 | 100% | 100% | -0.27 | -0.22 | -0.57 | -0.61 | -0.34 | 57.1/54.0/54.6 |
| afternoon:15 | at_metal | 32 | 2.4/3.2/2.6 | 0.2/0.4/0.2 | 100% | 59% | -0.09 | 0.61 | 0.02 | -0.15 | -0.09 | 65.8/62.6/63.1 |

Median over sites of Spearman rho, by session x class (n sites):

| session | class | sites | rho(z1,t) | rho(z2,t) | rho(z2,r) | rho(r,t) | rho(Lbody,t) | rho(dL,t) | partial rho(z1,t given r) | partial rho(z2,t given r) | partial rho(Lbody,t given r) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| morning | ap_plastic | 1 | 0.04 | -0.53 | 0.52 | -0.33 | -0.46 | 0.01 | 0.30 | -0.44 | -0.56 |
|  | morning:12 | 1 | 0.04 | -0.53 | 0.52 | -0.33 | -0.46 | 0.01 | 0.30 | -0.44 | -0.56 |
| morning | at_plastic | 10 | 0.17 | 0.17 | -0.40 | -0.49 | 0.04 | 0.11 | -0.08 | -0.13 | -0.02 |
|  | morning:0 | 1 | 0.23 | 0.16 | 0.04 | -0.38 | 0.28 | 0.21 | 0.17 | 0.19 | 0.10 |
|  | morning:1 | 1 | 0.40 | 0.32 | -0.77 | -0.28 | 0.16 | 0.15 | 0.32 | 0.18 | 0.06 |
|  | morning:2 | 1 | 0.24 | 0.22 | -0.03 | -0.29 | 0.10 | -0.03 | 0.19 | 0.22 | 0.04 |
|  | morning:3 | 1 | 0.27 | 0.18 | -0.31 | -0.37 | 0.09 | 0.15 | 0.16 | 0.07 | -0.04 |
|  | morning:4 | 1 | 0.28 | 0.25 | -0.57 | -0.63 | -0.01 | 0.11 | 0.03 | -0.18 | -0.03 |
|  | morning:5 | 1 | 0.10 | 0.23 | -0.58 | -0.51 | -0.11 | 0.11 | -0.20 | -0.08 | -0.05 |
|  | morning:6 | 1 | -0.10 | 0.05 | -0.56 | -0.48 | -0.45 | -0.42 | -0.38 | -0.30 | -0.35 |
|  | morning:7 | 1 | -0.37 | -0.63 | 0.45 | -0.70 | 0.01 | 0.04 | -0.27 | -0.50 | 0.47 |
|  | morning:8 | 1 | 0.07 | 0.09 | -0.49 | -0.50 | -0.41 | -0.40 | -0.20 | -0.21 | -0.27 |
|  | morning:9 | 1 | 0.02 | -0.12 | -0.31 | -0.50 | 0.06 | 0.31 | -0.38 | -0.34 | -0.00 |
| morning | at_metal | 2 | -0.20 | -0.10 | 0.04 | -0.51 | -0.11 | -0.07 | -0.24 | -0.29 | -0.13 |
|  | morning:10 | 1 | -0.43 | -0.52 | 0.67 | -0.33 | -0.17 | -0.20 | -0.29 | -0.42 | -0.22 |
|  | morning:11 | 1 | 0.02 | 0.32 | -0.60 | -0.69 | -0.05 | 0.06 | -0.19 | -0.15 | -0.04 |
| noon | ap_plastic | 4 | 0.06 | 0.05 | -0.28 | -0.40 | -0.29 | -0.20 | -0.10 | -0.04 | -0.33 |
| noon | ap_metal | 2 | 0.01 | 0.14 | -0.15 | -0.33 | -0.17 | -0.04 | -0.07 | 0.10 | -0.23 |
| noon | at_plastic | 10 | 0.24 | 0.09 | -0.15 | -0.52 | -0.09 | 0.09 | 0.07 | -0.01 | -0.01 |
| noon | at_metal | 2 | 0.38 | 0.43 | -0.40 | -0.53 | -0.13 | -0.07 | 0.29 | 0.28 | -0.22 |
| afternoon | ap_plastic | 2 | -0.06 | -0.27 | 0.11 | -0.17 | -0.40 | -0.26 | -0.29 | -0.46 | -0.26 |
| afternoon | at_plastic | 9 | -0.07 | -0.02 | -0.32 | -0.15 | -0.09 | 0.05 | -0.05 | -0.00 | 0.00 |
| afternoon | at_metal | 1 | 0.21 | -0.09 | 0.61 | 0.02 | -0.15 | -0.09 | 0.23 | -0.13 | -0.17 |
