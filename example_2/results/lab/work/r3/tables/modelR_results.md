# R4: model R (contaminated rim) for the visible statistic

Scripts (all under `work/r3/stats/`): `modelR_fit.py` (estimation; method of referee M's `reviews/m2_ringlr_collect.py`,
`m2_ringlr_tables.py`, `m2_ringlr_derive.py`, credited in the header), `modelR.py` (`cand`, `cand_energy`, `cand_lo`),
`modelR_check.py` (reproduction, timing), `modelR_summary.py` (quick.py lines from the saved runs, ref3 included),
`modelR_cmp_sensors.py` (paired bootstrap of the sensors-only log-odds; build times).
Every number below is copied from one of these files in `work/r3/tables/`: `modelR_fit.txt`, `modelR_check.txt`,
`modelR_runs.txt` (= `quick_mR*.txt`), `cmp_ref3__mR.txt`, `cmp_ref3__mRE.txt`, `cmp_ref3__mR_lo.txt`,
`modelR_cmp_sensors.txt`, `sitesel_{ref3,mR,mRE,mR_lo}.txt` (rows of `sites_*.tsv`).
Tables for use: `work/r3/cache/modelR.pkl` (keys `w`, `c1`, `ec0`, `eps`, `kappa`; each `{'all', 'excl_morning',
'excl_noon', 'excl_afternoon'} -> (order 1 array, order 2 array)`, at w = 0, 0.5, ..., 12).

## 1. Definitions

* Orders: 1 = structure tensor, 2 = squared Hessian, of the whitened colour coordinates (model.py, sigma_v = 1 px).
  theta = principal axis, energy = trace. **Exact weights**: w = -ln((N-k+1)/N), k = ascending rank of the energy
  in the frame, N = 512 x 640 (no cap; max ln N = 12.7). psi = 2(theta - phi), phi = polar angle about the centre.
* **Rings from the boxes** (no operator answer used): centre = box centre rounded to the pixel; (h, w) =
  (y1-y0+1, x1-x0+1); r0 = 0.5 sqrt(hw) - 2; candidate radii = grid radius of P['radii'] closest to r0 and its two
  grid neighbours; chosen = largest ring mean of cos psi, both orders pooled; ring = | |y-c| - r | <= 0.75 px. Boxes
  touching the border (y0 < 1, x0 < 1, y1 > H-2, x1 > W-2) and rings leaving the frame are dropped. 1,673 box
  rings (morning 594, noon 671, afternoon 408), 128,972 pixels per order.
  Caveat stated: choosing among three radii by mean cos psi selects on psi, so eps at low w is if anything a little
  high; the same rings serve model R and the eps = 1 comparison.
* **Background**: 3 rings per box ring, same radius, random centres (seeded) at distance >= 1.5 box sizes from every
  box: 5,019 rings, 386,916 pixels per order.
* Bins of w: [0,.5) [.5,1) [1,1.5) [1.5,2) [2,3) [3,4) [4,5) [5,6) [6,8) [8,13). Per bin, ML of
  (1-eps) U + eps vM(0, kappa) (Nelder-Mead on logit eps, log kappa, 4 starts); e = ln[n_bin / n / P_exp(bin)] = mean
  of ln[g(w) e^w] over the bin (P_exp = e^-a - e^-b, last bin down to 1/N).
* **Smoothing**: eps, kappa, e made non-decreasing in w by weighted isotonic regression (PAVA, weights = pixel
  counts) at the bin mean of w (referee's rule), linear between bin means, constant outside. c0, c1 = Fourier
  coefficients of h(psi) = ln[1 - eps + eps e^{kappa cos psi}/I0(kappa)] (4096-point rule) on a 0.01 grid of w, then
  tabulated at w = 0, 0.5, ..., 12. c1 is not forced monotone; it is monotone in the 'all' tables and dips by at
  most 0.01 in two leave-one-out tables (fixed eps, rising kappa).
* **V_R** (`modelR.cand`): V_R(x, r) = tail_logp_r(ring mean of sum_k c1_k(w_k) cos psi_k); everything else as
  delivered (Conv, ring_alignment, q_tail, Th from model.statistics). Table P['modelR_table'] (default 'all').
  **RE** (`cand_energy`): V = tail_logp_r(A_c1) + tail_logp_r(En), En = ring mean of sum_k [e_k + c0_k](w_k), its
  law = the frame's own law of ring means at that radius. **mR_lo** (`cand_lo`): table 'excl_' + time_of_day.

## 2. The fit (all sessions; `modelR_fit.txt`)

Background check: on background rings |mean cos psi| <= 0.009 in every bin up to 5 nats (both orders), mean
cos 2psi <= 0.008; 2n R1^2 between 0.0 and 8.1 (indicative only, pixels of a ring are dependent). w is Exp(1):
n/(N P_exp) = 0.94-1.04 up to 5 nats; above, the background rings are depleted (order 1: 0.79, 0.46, 0.06 in the
5-6, 6-8, 8-13 bins; order 2: 0.97, 0.82, 0.49), because the strongest pixels of a frame sit near the boxes that the
background rings avoid.

ML per bin, eps / kappa (raw):

| order 1, bin | all | without morning | without noon | without afternoon |
|---|---|---|---|---|
| 0-0.5 | 0.58 / 1.54 | 0.69 / 1.68 | 0.55 / 1.27 | 0.54 / 1.63 |
| 0.5-1 | 0.77 / 1.58 | 0.80 / 1.99 | 0.82 / 1.18 | 0.76 / 1.62 |
| 1-1.5 | 0.84 / 1.86 | 0.87 / 2.23 | 0.84 / 1.54 | 0.83 / 1.87 |
| 1.5-2 | 0.86 / 2.16 | 0.85 / 2.70 | 0.89 / 1.73 | 0.86 / 2.15 |
| 2-3 | 0.89 / 2.57 | 0.89 / 3.01 | 0.89 / 2.18 | 0.89 / 2.59 |
| 3-4 | 0.91 / 3.15 | 0.92 / 3.62 | 0.91 / 2.61 | 0.92 / 3.19 |
| 4-5 | 0.95 / 3.73 | 0.95 / 4.15 | 0.95 / 3.07 | 0.95 / 3.86 |
| 5-6 | 0.97 / 4.31 | 0.97 / 4.60 | 0.96 / 3.68 | 0.98 / 4.39 |
| 6-8 | 0.98 / 4.99 | 0.98 / 5.19 | 0.98 / 4.24 | 0.98 / 5.38 |
| 8-13 | 0.98 / 4.49 | 0.97 / 4.77 | 0.99 / 3.48 | 0.98 / 5.51 |

| order 2, bin | all | without morning | without noon | without afternoon |
|---|---|---|---|---|
| 0-0.5 | 0.46 / 1.95 | 0.48 / 2.32 | 0.46 / 1.70 | 0.45 / 1.92 |
| 0.5-1 | 0.58 / 2.60 | 0.59 / 3.28 | 0.58 / 2.21 | 0.59 / 2.49 |
| 1-1.5 | 0.62 / 3.58 | 0.64 / 4.15 | 0.60 / 3.17 | 0.62 / 3.50 |
| 1.5-2 | 0.69 / 3.78 | 0.69 / 4.39 | 0.68 / 3.29 | 0.70 / 3.72 |
| 2-3 | 0.75 / 4.44 | 0.75 / 4.95 | 0.74 / 3.82 | 0.76 / 4.49 |
| 3-4 | 0.79 / 4.66 | 0.77 / 5.08 | 0.80 / 4.11 | 0.81 / 4.66 |
| 4-5 | 0.82 / 4.87 | 0.81 / 4.99 | 0.82 / 4.49 | 0.84 / 5.01 |
| 5-6 | 0.85 / 4.95 | 0.84 / 4.99 | 0.83 / 4.75 | 0.89 / 5.03 |
| 6-8 | 0.86 / 5.49 | 0.85 / 5.63 | 0.81 / 4.96 | 0.91 / 5.66 |
| 8-13 | 0.90 / 6.97 | 0.89 / 8.09 | 0.87 / 5.82 | 0.94 / 6.87 |

On box rings, order 1 has eps 0.58 -> 0.98 and kappa 1.5 -> 5.0: kappa is below w above 2 nats and levels off near
5. Order 2 is more contaminated (eps 0.46 -> 0.90) and sharper at low w. The referee's operator-ring numbers were
eps 0.74-0.97, kappa ~ w. Rings from the boxes are less clean, as he found ("about a quarter lower").

c1(w) (smoothed; full grid at 0.5 steps in `modelR_fit.txt`):

| order 1, w | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 10 | 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all | 0.70 | 1.14 | 1.51 | 1.78 | 2.06 | 2.38 | 2.66 | 2.92 | 2.92 | 2.92 | 2.92 |
| without morning | 0.92 | 1.34 | 1.62 | 1.85 | 2.10 | 2.38 | 2.63 | 2.90 | 2.90 | 2.90 | 2.90 |
| without noon | 0.58 | 1.03 | 1.42 | 1.68 | 1.97 | 2.28 | 2.53 | 2.90 | 3.02 | 3.16 | 3.16 |
| without afternoon | 0.67 | 1.13 | 1.53 | 1.82 | 2.10 | 2.48 | 2.81 | 2.92 | 2.91 | 2.91 | 2.91 |
| min(w, 5) (delivered) | 0 | 1 | 2 | 3 | 4 | 5 | 5 | 5 | 5 | 5 | 5 |

| order 2, w | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 10 | 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all | 0.61 | 0.93 | 1.18 | 1.33 | 1.44 | 1.56 | 1.62 | 1.64 | 1.70 | 1.79 | 1.79 |
| without morning | 0.68 | 0.97 | 1.17 | 1.30 | 1.38 | 1.49 | 1.57 | 1.59 | 1.63 | 1.69 | 1.69 |
| without noon | 0.57 | 0.89 | 1.15 | 1.34 | 1.47 | 1.50 | 1.49 | 1.50 | 1.57 | 1.68 | 1.68 |
| without afternoon | 0.60 | 0.94 | 1.21 | 1.37 | 1.50 | 1.67 | 1.83 | 1.92 | 1.99 | 2.09 | 2.09 |

The referee's shape holds on box rings. c1 does not start at 0 (0.6-0.9 at w = 0), it is concave, order 1 flattens
at 7 nats (2.9), and order 2 sits lower and flatter (1.8 at the top). At w = 7 the two orders differ by a factor
1.8, where the delivered statistic gives them the same weight.

**Agreement of the leave-one-out tables** (max over w = 0..12 of |difference|). c1 order 1: all vs each left-out
fit 0.19-0.24, between left-out fits 0.24-0.35. c1 order 2: 0.10-0.30 and 0.10-0.42. The largest gap is the
afternoon-out fit at the top of order 2 (2.09 against 1.69). e + c0: 0.18-0.82.

**Held-out log-likelihood of psi per ring pixel** on the left-out session's box rings (nats against uniform = 0;
+- s.e. over rings):

| left out | order | model R (LOO) | eps = 1, kappa = w | R minus eps=1 |
|---|---|---|---|---|
| morning | 1 | 0.365 +- 0.016 | 0.346 +- 0.017 | +0.019 +- 0.005 |
| morning | 2 | 0.318 +- 0.012 | 0.271 +- 0.015 | +0.046 +- 0.008 |
| noon | 1 | 0.762 +- 0.015 | 0.752 +- 0.022 | +0.010 +- 0.008 |
| noon | 2 | 0.544 +- 0.015 | 0.420 +- 0.028 | +0.125 +- 0.016 |
| afternoon | 1 | 0.606 +- 0.026 | 0.517 +- 0.036 | +0.089 +- 0.013 |
| afternoon | 2 | 0.434 +- 0.025 | 0.176 +- 0.058 | +0.258 +- 0.039 |

Both models beat uniform everywhere. Model R beats eps = 1 on held-out data in all six cases, by more than two s.e.
in five. The exception is noon order 1 (+0.010 +- 0.008). The gain is larger for order 2. On background rings
(all-sessions fit) both models are below uniform: R -0.32 / -0.27, eps = 1 -0.35 / -0.36. Model R is the less
over-committed of the two there as well.

e + c0 (the isotropic term) runs from -1.25 to +2.59 (order 1) and -0.73 to +2.87 (order 2).

## 3. Checks (`modelR_check.txt`)

* With c1(w) = min(w, 5) and the 4096-bin ranks of model.py, `modelR.visible` reproduces the delivered V
  (model.statistics) **exactly**: max abs difference 0.0 on 11 frames (every 20th).
* frame.json `time_of_day` agrees with the lab's session of every frame (0 disagreements), so `cand_lo` takes the
  table estimated without the frame's own session.
* Timing, one process, median of 11 frames: new V alone (exact ranks by argsort, c1 weights, 13 radii) **1.55 s per
  frame**; new V + En 2.52 s; delivered model.statistics (V + Th) 3.19 s. `cand` also calls model.statistics for Th,
  so it computes V twice. Builds of 217 frames on 3 processes on the shared machine (load 20-28): mR 758 s, mRE 947 s,
  mR_lo 955 s.

## 4. Runs (quick.py, reference tail shapes; `modelR_runs.txt`, `cmp_ref3__*.txt`, `modelR_cmp_sensors.txt`)

| run | sensors only | sensors, misses at 138 | final | final, misses at 138 |
|---|---|---|---|---|
| ref3 | 108 / 101 / 112 | 201 | 93 / 64 / 141 (298) | 157 |
| mR (table 'all', in-sample) | 118 / 92 / 109 | 189 | 97 / 63 / 145 (305) | 164 |
| mR_lo (session left out) | 114 / 93 / 109 | 187 | 91 / 67 / 141 (299) | 160 |
| mRE (c1 + energy) | 121 / 112 / 138 | 233 | 96 / 73 / 156 (325) | 178 |

Paired differences against ref3 (block bootstrap; equal-cost sum; by session morning / noon / afternoon):

| run | final, at threshold | by session | misses at 138 | sensors only, at threshold | sensors, misses at 138 |
|---|---|---|---|---|---|
| mR | +7 +- 9.1 indistinguishable | -12 +- 5.5 (better) / +10 +- 2.6 (worse) / +9 +- 6.7 | +7.8 +- 10.1 indistinguishable | -2 +- 10.6 indistinguishable | -12.4 +- 10.7 indistinguishable |
| mR_lo | +1 +- 10.1 indistinguishable | -7 +- 6.6 / +4 +- 3.8 / +4 +- 6.7 (all indistinguishable) | +2.4 +- 11.3 indistinguishable | -5 +- 10.6 indistinguishable | -11.5 +- 10.5 indistinguishable |
| mRE | **+27 +- 10.0 worse** | +18 +- 5.7 (worse) / +11 +- 7.2 / -2 +- 3.9 | **+23.3 +- 8.5 worse** | +50 +- 13.9 worse | +32.1 +- 10.1 worse |

Sensors only, by session: mR -26 +- 9.7 / +12 +- 2.5 / +12 +- 3.7; mR_lo -25 +- 9.2 / +11 +- 3.1 / +9 +- 4.4. The
derived weight helps morning (AT mines: sensors AT misses 85 -> 72) and costs noon and afternoon (AP misses).

**Object-level reliability** (mean posterior -> share of mines; bins 0.2-0.4, 0.4-0.6, 0.6-0.8, 0.8-0.95):

| run | sensors | final |
|---|---|---|
| ref3 | 0.28->0.32 0.49->0.50 0.70->0.76 0.89->0.94 | 0.28->0.29 0.49->0.54 0.69->0.79 0.89->0.91 |
| mR | 0.28->0.28 0.49->0.62 0.71->0.71 0.89->0.90 | 0.28->0.27 0.48->0.53 0.70->0.72 0.88->0.85 |
| mR_lo | 0.28->0.27 0.49->0.61 0.69->0.72 0.89->0.85 | 0.28->0.26 0.49->0.58 0.70->0.71 0.88->0.81 |
| mRE | 0.27->0.29 0.49->0.41 0.69->0.77 0.89->0.88 | 0.27->0.32 0.50->0.54 0.70->0.78 0.88->0.86 |

With the derived weight the final posterior is better matched in the middle and slightly over-confident at the
top (0.88 -> 0.85 / 0.81 against 0.89 -> 0.91). The sensors-only middle bin is under-confident (0.49 -> 0.62). Per
session at 0.4-0.6 (final): mR 0.56 / 0.50 / 0.52 and mR_lo 0.68 / 0.50 / 0.52, against ref3 0.59 / 0.58 / 0.42.

**Per site** (`sitecurves.py RUN 110 106 112 215 201`: boxed views, missed views, median V evidence at the box,
median final log-odds):

| site | ref3 | mR | mR_lo | mRE |
|---|---|---|---|---|
| 110 morning:10 AT metal (50 views) | 28 missed, V 5.77, L -0.63 | 24, V 6.93, L +0.06 | 24, V 6.92, L +0.03 | 33, V 5.09, L -1.17 |
| 215 noon:15 AP metal (27) | 15, V 7.71, L -0.13 | 11, V 8.75, L +0.64 | 9, V 8.55, L +0.65 | 16, V 6.43, L -0.56 |
| 112 morning:12 AP plastic (15) | 11, V 5.76, L -1.27 | 11, V 6.48, L -0.89 | 10, V 6.51, L -0.73 | 12, V 5.96, L -1.16 |
| 106 morning:6 AT plastic (45) | 10, V 3.05, L +1.51 | 8, V 3.75, L +1.60 | 10, V 3.61, L +1.50 | 14, V 2.61, L +1.21 |
| 201 noon:1 AP plastic (39) | 15, V 15.40, L +6.30 | 15, V 14.73, L +5.97 | 13, V 14.84, L +6.15 | 15, V 15.92, L +7.59 |

These are the objects the statement is about: rims with a few strong pixels and many weak aligned ones. The derived
weight raises their visible evidence by about 1 nat at 110, 215 and 112. 110 and 215 cross the threshold at the
median view (missed views 28 -> 24 and 15 -> 11 / 9). Nothing is lost at 106 or 201. The energy term removes these
gains.

## 5. Reading

* The angular part of V follows from model R on rings defined by the boxes. On held-out sessions it predicts the
  orientations of mine-ring pixels better than eps = 1, kappa = w (the identification behind min(w, 5)). The c1
  tables are stable to 0.1-0.4 across sessions. In the operator the derived weight is **indistinguishable** from the
  delivered one, honest version included: mR_lo +1 +- 10.1 at the threshold, +2.4 +- 11.3 misses at 138. It
  replaces the cap and the equal weighting of the two orders by an estimated function at no measurable cost. It
  helps the sites it was built for (110, 215) and shifts errors between sessions (sensors only: morning better,
  noon and afternoon worse, each outside two sd).
* The energy term, even with its law taken from the frame's own ring means as the referee asked, is **worse**: +27
  +- 10.0 at the threshold, +23.3 +- 8.5 at 138, sensors +50 +- 13.9. It also lowers the evidence at the target
  sites. This agrees with the referee's diagnosis that the ring energy is dominated by the background's patchy
  texture. Do not adopt it.
* Nothing was tuned on error counts. The constants (bins, the three-radius rule, half-width 0.75, the 3 background
  rings at 1.5 box sizes, PAVA smoothing, the 0.5 grid) were fixed before any run.

## 6. What a self-contained implementation needs

Per order k (1 = structure tensor, 2 = squared Hessian, sigma 1 px, whitened colours as model.py): w_k = -ln((N-k+1)/N)
from the exact ascending rank (argsort) of the energy trace; weight a_k = interp(w_k, W, C1_k) (linear, constant
beyond 12); A = sum_k a_k (cos 2theta_k, sin 2theta_k), ring-correlated exactly as `ring_alignment` (hw 0.75), then
`tail_logp` per radius with q_tail (0.90, 0.99). Tables (fit on all 217 dev frames, box rings):

```
W    = [0, 0.5, 1, ..., 12]   (25 points)
C1_1 = [0.704, 0.848, 1.137, 1.350, 1.509, 1.664, 1.784, 1.904, 2.062, 2.251, 2.384, 2.543, 2.661, 2.801, 2.920,
        2.920, 2.920, 2.920, 2.920, 2.920, 2.920, 2.920, 2.920, 2.920, 2.920]
C1_2 = [0.611, 0.746, 0.929, 1.056, 1.182, 1.275, 1.334, 1.397, 1.445, 1.496, 1.555, 1.617, 1.622, 1.626, 1.638,
        1.669, 1.702, 1.738, 1.777, 1.789, 1.789, 1.789, 1.789, 1.789, 1.789]
```

(The overall scale of c1 does not matter, because V is a per-radius tail transform; the shape and the ratio of the
two orders do.) Leave-one-session-out tables are in `work/r3/cache/modelR.pkl['c1']['excl_<session>']`.
