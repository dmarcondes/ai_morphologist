# P(box | mine site in view), repaired layout (work/r3/layout/layouts.pkl)

Case = registered frame x site whose predicted centre is at least 0.5 x frame AT size (layout-predicted) inside the frame (as work/r2/layout/visibility.py and referee S). Class group = AP/AT of the site majority box class. Expected size = site median (box size / frame AT size) x frame AT size, box size = sqrt(h*w) px. Cell = boxed / in view (fraction) [95% Wilson interval]. Boxed sites only; the probable never-boxed sites (190, 191; no size, no class) give 76 further cases, none boxed by construction.

Cases (boxed sites): 2036, boxed 1566, without a box 470 (referee S, eight sites removed from the r2 layout: 471 without a box).

## Repaired layout, all boxed sites

| session | class | <6 px | 6-9 px | 9-12 px | 12-16 px | >=16 px | all |
|---|---|---|---|---|---|---|---|
| all sessions | AT | 7/11 (0.64) [0.35-0.85] | 18/21 (0.86) [0.65-0.95] | 109/110 (0.99) [0.95-1.00] | 303/312 (0.97) [0.95-0.98] | 799/802 (1.00) [0.99-1.00] | 1236/1256 (0.98) [0.98-0.99] |
| morning | AT | - | - | 36/36 (1.00) [0.90-1.00] | 132/139 (0.95) [0.90-0.98] | 367/370 (0.99) [0.98-1.00] | 535/545 (0.98) [0.97-0.99] |
| morning | AP | 0/62 (0.00) [0.00-0.06] | 1/89 (0.01) [0.00-0.06] | 4/37 (0.11) [0.04-0.25] | 13/18 (0.72) [0.49-0.88] | 11/17 (0.65) [0.41-0.83] | 29/223 (0.13) [0.09-0.18] |
| noon | AT | - | - | 24/24 (1.00) [0.86-1.00] | 115/115 (1.00) [0.97-1.00] | 303/303 (1.00) [0.99-1.00] | 442/442 (1.00) [0.99-1.00] |
| noon | AP | 17/73 (0.23) [0.15-0.34] | 73/102 (0.72) [0.62-0.79] | 33/50 (0.66) [0.52-0.78] | 39/50 (0.78) [0.65-0.87] | 32/40 (0.80) [0.65-0.90] | 194/315 (0.62) [0.56-0.67] |
| afternoon | AT | 7/11 (0.64) [0.35-0.85] | 18/21 (0.86) [0.65-0.95] | 49/50 (0.98) [0.90-1.00] | 56/58 (0.97) [0.88-0.99] | 129/129 (1.00) [0.97-1.00] | 259/269 (0.96) [0.93-0.98] |
| afternoon | AP | 7/118 (0.06) [0.03-0.12] | 24/46 (0.52) [0.38-0.66] | 31/32 (0.97) [0.84-0.99] | 18/19 (0.95) [0.75-0.99] | 27/27 (1.00) [0.88-1.00] | 107/242 (0.44) [0.38-0.51] |

Like-for-like check (r2 layout with the eight sites dropped, displaced boxes not re-assigned; referee S's construction): cases 2036, without a box 471.

## r2 layout minus the eight sites (referee S, REVIEW_S_2.md 3.2c)

| session | class | <6 px | 6-9 px | 9-12 px | 12-16 px | >=16 px | all |
|---|---|---|---|---|---|---|---|
| all sessions | AT | 7/11 (0.64) [0.35-0.85] | 18/21 (0.86) [0.65-0.95] | 109/110 (0.99) [0.95-1.00] | 302/311 (0.97) [0.95-0.98] | 799/803 (1.00) [0.99-1.00] | 1235/1256 (0.98) [0.97-0.99] |
| morning | AT | - | - | 36/36 (1.00) [0.90-1.00] | 131/138 (0.95) [0.90-0.98] | 367/371 (0.99) [0.97-1.00] | 534/545 (0.98) [0.96-0.99] |
| morning | AP | 0/62 (0.00) [0.00-0.06] | 1/89 (0.01) [0.00-0.06] | 4/37 (0.11) [0.04-0.25] | 13/18 (0.72) [0.49-0.88] | 11/17 (0.65) [0.41-0.83] | 29/223 (0.13) [0.09-0.18] |
| noon | AT | - | - | 24/24 (1.00) [0.86-1.00] | 115/115 (1.00) [0.97-1.00] | 303/303 (1.00) [0.99-1.00] | 442/442 (1.00) [0.99-1.00] |
| noon | AP | 17/73 (0.23) [0.15-0.34] | 73/102 (0.72) [0.62-0.79] | 33/50 (0.66) [0.52-0.78] | 39/50 (0.78) [0.65-0.87] | 32/40 (0.80) [0.65-0.90] | 194/315 (0.62) [0.56-0.67] |
| afternoon | AT | 7/11 (0.64) [0.35-0.85] | 18/21 (0.86) [0.65-0.95] | 49/50 (0.98) [0.90-1.00] | 56/58 (0.97) [0.88-0.99] | 129/129 (1.00) [0.97-1.00] | 259/269 (0.96) [0.93-0.98] |
| afternoon | AP | 7/118 (0.06) [0.03-0.12] | 24/46 (0.52) [0.38-0.66] | 31/32 (0.97) [0.84-0.99] | 18/19 (0.95) [0.75-0.99] | 27/27 (1.00) [0.88-1.00] | 107/242 (0.44) [0.38-0.51] |

Referee S (REVIEW_S_2.md 3.2c): AT all sessions 7/11, 18/21, 109/110, 302/311, 799/803; AP noon 17/73, 73/102, 33/50, 39/50, 32/40; AP afternoon 7/118, 24/46, 31/32, 18/19, 27/27; AP morning 0/62, 1/89, 4/37, 13/18, 11/17.

## Annotator law: logistic P(box) in (log expected size, AP), fitted on two sessions, held-out log-likelihood per case on the third

| layout | held out | cases | model | constant (training share) | held-out session's own share |
|---|---|---|---|---|---|
| repaired (r3) | morning | 768 | -0.294 | -0.588 | -0.579 |
| repaired (r3) | noon | 757 | -0.345 | -0.475 | -0.439 |
| repaired (r3) | afternoon | 511 | -0.245 | -0.610 | -0.596 |
| r2 minus the eight (referee construction) | morning | 768 | -0.301 | -0.589 | -0.580 |
| r2 minus the eight (referee construction) | noon | 757 | -0.344 | -0.476 | -0.439 |
| r2 minus the eight (referee construction) | afternoon | 511 | -0.244 | -0.610 | -0.596 |
| r2, all sites (as the lab in round 2) | morning | 1082 | -0.988 | -0.831 | -0.692 |
| r2, all sites (as the lab in round 2) | noon | 794 | -0.549 | -0.603 | -0.499 |
| r2, all sites (as the lab in round 2) | afternoon | 511 | -0.415 | -0.609 | -0.596 |

Referee S (S2_H_boxlaw.py, "size+AP", eight sites removed): model -0.30 / -0.34 / -0.24 against constant -0.59 / -0.48 / -0.61 (morning / noon / afternoon); all sites (lab): -0.99 / -0.55 / -0.42 against -0.83 / -0.60 / -0.61.

Coefficients (intercept, log size, AP) of the repaired-layout fits: held out morning: [-4.02, 3.14, -2.08]; held out noon: [-5.66, 3.57, -2.81]; held out afternoon: [-1.58, 2.13, -3.34].
