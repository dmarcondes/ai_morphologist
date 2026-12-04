# Visible-statistic variants (C7 ring likelihood ratio, C8a two-phase morning frame, C8b dome concentricity)

Code: `work/r2/stats/visible2.py` (functions `fields_<variant>`). It reuses `reviews/S1_B_compute.py` (Otsu separability, shadow mask)
and `reviews/P1_radial.py` (concentricity), as its header says. Runner: `work/r2/stats/vis2_run.sh`. Logs: `work/r2/stats/logs/`.
Every variant went through the README chain: `run3.py build vis2_X 3 ...`, then `fit vis2_X vis2_X0 _stages=1 _level2=true`
(no prior), then `hyper3.py vis2_X0`, then `fit vis2_X vis2_X --prior work/r2/cache/prior_vis2_X0.pkl _stages=1 _level2=true`. After that,
`account.py` was run on the run with the prior (`work/r2/tables/account_vis2_X.md`). Unless a row is marked "no prior", the numbers below
are from the run with the prior.
'Th' is `operators/final/model.py:statistics(...)[1]`, unchanged. I checked it bit-identical on f0010. `fields_ref` reproduces the
model's V exactly (max difference 0). Re-fitting the reference cache `o3` with the current `m3.py`/`hyper3.py` gives 135/120/62 again
(`vis2_refcheck`). That check matters because another job edited those files during this work and added a `norm_shown` option, which is
off by default.

Reference `c4_P` (default statistics): **135 / 120 / 62 (sum 317)**. By session (AP / AT / no box): morning 22/92/30, noon 80/6/13,
afternoon 33/22/19. At 45 / 90 / 150 answers on no box: 139/137, 119/106, 104/90.

## Definitions

Notation: w is the surprise of the gradient energy e, w = -ln(1 - F(e)), with F the frame's empirical law of e. θ is the orientation
(principal axis), φ the polar angle around the candidate centre, and c = cos 2(θ - φ). "Ring mean" means the mean over |y - x - r| ≤ 0.75 px.
Order 1 is the gradient tensor J, order 2 the squared Hessian S, both at derivative scale 1 px. Every statistic then goes through
`tail_logp` per radius.

| variant | statistic | what it tests |
|---|---|---|
| ref (`c4_P`) | ring mean of (w1 e^{2iθ1} + w2 e^{2iθ2}) projected on the radius, w capped at 5 nats (4096-bin ranks) | the delivered V |
| L0 | same, no cap, exact ranks: w = -ln((N-k+1)/N), max ln N = 12.7 | the cap at 5 (M §4.2 c) |
| L1_1 | ring mean of [w1 c1 - ln I0(w1)], exact w | the von Mises LR with κ = w and **no** energy term, order 1 alone |
| L1_2 | ring mean of [w2 c2 - ln I0(w2)] | the same, order 2 alone |
| L1 | ring mean of [w1 c1 - ln I0(w1) + w2 c2 - ln I0(w2)] (the two orders independent, LRs added per pixel) | the full orientation LR (M §4.2 a, c) |
| L2 | ring mean of [w1(1 + c1) - ln I0(w1) + w2(1 + c2) - ln I0(w2)] | L1 plus the Lehmann energy term (1 - α)w with α → 0 (M §4.2 b) |
| L3cap | (1,1) Σ⁻¹ (a - med a, b - med b)ᵀ, with a, b = per-order capped ring means and Σ their robust covariance over the frame at that radius (Gnanadesikan–Kettenring with MAD scales) | the two orders as two correlated measurements of one shift (M §4.2 d), with the present weights |
| L3L1 | the same with a, b = the L1_1 and L1_2 ring statistics | the same, with the LR form |
| P2 | in two-phase frames: log(1 + I/16), component along e = mean(shadow) - mean(sun) removed, 2 channels whitened, then the ref form. Other frames: ref | C8a, removing the illumination edge (S change 6) |
| P2b | in all frames: log(1 + I/16), first principal axis of log-RGB removed, 2 channels whitened, then the ref form | whether restricting to two-phase frames and using the phase vector matters |
| P2c | in two-phase frames: RGB whitened as in ref, but w ranked within the pixel's own phase (shadow mask vs the rest), cap 5, no logarithm. Other frames: ref | ranking within the phase (S §10.1, the other remedy) |
| D | 'V' = ref, 'D' = tail_logp of the concentricity, groups `[["V","D"],["Th"]]` | C8b, D as an alternative to V |
| Donly | 'D' in place of V, groups default (D, Th) | D by itself as the visible statistic (extra) |
| P2D | 'V' = P2, 'D', groups `[["V","D"],["Th"]]` | C8b on top of the best Part 2 variant |

Concentricity: D(x,R) = Σ_c Σ_k n_k (m_k - m)² / Σ_c [Σ_disc (I - m)² + N·2²]. It is computed on RGB grey levels pre-smoothed at 0.7 px,
with rings k = (k-½, k+½] (k = 0 is the centre pixel). The last ring is (K-½, R+½] with K = floor(R + ½), and the disc is ρ ≤ R + ½. This is
`reviews/P1_radial.py` extended to non-integer R. It is evaluated at every pixel and every radius of `P['radii']` by float64 FFT
correlations (31 ring and disc kernels per channel). I checked it against a direct computation at 9 pixel/radius pairs and it agrees to
5 digits.

**Origin of the constants.** Derivative scale, ring half-width, cap 5 and q_tail come from the model's PARAMS. The exact ranks are the
empirical law itself. The two-phase test is η_b > 0.65, the referee's level (S1-B), just above 2/π = 0.637, which is what Otsu gives on
one Gaussian. It was set on the η distribution, not on errors. The phase masks are those of S1-B: shadow = (blue chromaticity > its Otsu
threshold) AND (luminance < its Otsu threshold); sun = neither, for estimating e. For P2c, a pixel's phase is the shadow mask vs the rest.
The colour log is **log(1 + I/16)**, not log(I + 1). Shadowed red is at 0–15 grey levels at its 1st percentile and 28–44 at its 10th
(measured on f0005/f0040/f0070). log(I + 1) would amplify the quantisation step there about 10× relative to the shadow median, so dark
noise would win the energy ranks. log(1 + I/16) is linear below 1/16 of the 8-bit range and logarithmic above it. The cost is a ~13%
departure from pure multiplicativity at a sun-to-shadow ratio of 2. D uses ε = 2 grey levels and 0.7 px pre-smoothing (referee P). L3
uses the MAD consistency factor 1.4826, and the correlation is clipped to |ρ| ≤ 0.99 only so that Σ can be inverted. No constant was
chosen on the dev error counts.

## Main table (with prior; sum = AP + AT + no box)

| run | AP/AT/no-box (sum) | morning | noon | afternoon | @45 | @90 | @150 | no-box: non-mine | no-box: unboxed mine | missed m10 m6 m12 m9 (m11) |
|---|---|---|---|---|---|---|---|---|---|---|
| **ref c4_P** | 135/120/62 (317) | 22/92/30 | 80/6/13 | 33/22/19 | 139/137/45 | 119/106/90 | 104/90/150 | 27 | 28 | 39 22 12 11 (11) |
| L0 | 113/114/87 (314) | 23/93/44 | 70/5/15 | 20/16/28 | 129/147/45 | 111/108/90 | 103/93/150 | 45 | 31 | 38 23 13 11 (11) |
| L1_1 | 195/238/71 (504) | 23/108/26 | 100/50/24 | 72/80/21 | 205/264/45 | 187/225/90 | 169/190/150 | 44 | 18 | 34 20 10 10 (19) |
| L1_2 | 257/237/49 (543) | 28/110/19 | 156/52/7 | 73/75/23 | 263/249/45 | 227/191/90 | 218/165/150 | 20 | 20 | 34 13 15 6 (17) |
| L1 | 198/216/45 (459) | 28/104/20 | 98/48/12 | 72/64/13 | 198/216/45 | 172/179/90 | 158/159/150 | 24 | 18 | 30 20 15 6 (17) |
| L2 | 125/140/74 (339) | 23/102/38 | 78/13/11 | 24/25/25 | 136/163/45 | 118/123/90 | 107/110/150 | 34 | 29 | 44 24 13 12 (11) |
| **L3cap** | 118/123/61 (302) | 24/92/28 | 69/6/10 | 25/25/23 | 136/134/45 | 113/106/90 | 97/92/150 | 23 | 34 | 39 22 14 9 (11) |
| L3L1 | 190/216/43 (449) | 28/106/18 | 92/46/11 | 70/64/14 | 190/215/45 | 173/180/90 | 154/157/150 | 23 | 16 | 30 20 15 7 (18) |
| **P2** | 129/96/71 (296) | 17/69/40 | 79/6/13 | 33/21/18 | 146/127/45 | 117/84/90 | 97/70/150 | 32 | 32 | 30 12 3 7 (10) |
| P2b | 220/298/127 (645) | 16/79/51 | 123/115/40 | 81/104/36 | 257/448/45 | 229/346/90 | 219/278/150 | 86 | 26 | 32 13 2 8 (8) |
| P2c | 136/106/65 (307) | 23/78/33 | 80/6/13 | 33/22/19 | 138/126/45 | 120/93/90 | 102/82/150 | 32 | 27 | 28 21 12 10 (10) |
| D (V or D) | 138/126/71 (335) | 24/90/38 | 80/9/14 | 34/27/19 | 150/154/45 | 133/110/90 | 115/86/150 | 36 | 26 | 35 23 13 11 (11) |
| Donly | 343/546/59 (948) | 38/211/31 | 203/192/11 | 102/143/17 | 348/575/45 | 335/476/90 | 321/388/150 | 37 | 12 | 42 25 15 12 (23) |
| P2D (P2 or D) | 135/107/84 (326) | 21/71/51 | 80/9/14 | 34/27/19 | 151/142/45 | 134/100/90 | 109/77/150 | 46 | 29 | 31 11 4 7 (10) |

Without the prior (`vis2_X0`): L0 118/107/83, L1_1 201/238/64, L1_2 259/236/46, L1 198/216/44, L2 126/135/65, L3cap 124/120/59,
L3L1 191/212/44, P2 131/98/71, P2b 224/302/121, P2c 137/110/60, D 141/121/73, Donly 342/542/57, P2D 137/106/83. The reference without
the prior (`vis2_refcheck0`) is 137/121/64. The full rows are in `work/r2/runs/vis2_*0/report.txt`.

**Change in the sum vs ref, per session (morning / noon / afternoon → total).**
- L0: +16 / −9 / −10 → −3
- L1_1: +13 / +75 / +99 → +187
- L1_2: +13 / +116 / +97 → +226
- L1: +8 / +59 / +75 → +142
- L2: +19 / +3 / 0 → +22
- **L3cap: 0 / −14 / −1 → −15**
- L3L1: +8 / +50 / +74 → +132
- **P2: −18 / −1 / −2 → −21**
- P2b: +2 / +179 / +147 → +328
- P2c: −10 / 0 / 0 → −10
- D: +8 / +4 / +6 → +18
- Donly: +136 / +307 / +188 → +631
- P2D: −1 / +4 / +6 → +9

For P2 and P2c the statistic is identical outside the morning. The ±1–2 there comes only from the across-frame prior: without the prior,
P2's noon and afternoon equal the reference's exactly (79/6/12, 35/25/18).

## Part 1 (C7): the ring likelihood ratio

- **The cap (L0).** Removing the cap moves errors from misses to answers on no box. AP 135→113, AT 120→114, no box 62→87, at an
  almost equal sum (−3). Noon (−9) and afternoon (−10) gain, morning loses (+16, 14 more answers on no box, mostly non-mines: 45
  against 27 overall). At 45 answers on no box AP improves (129 vs 139) but AT gets worse (147 vs 137). So the cap is not neutral, but its
  removal does not pay by itself.
- **The von Mises LR with κ = w (L1, L1_1, L1_2, L3L1) is much worse everywhere**: +132 to +226 overall, mostly AP and AT misses at noon
  and in the afternoon. It does not help even at 45 answers on no box (198/216). The penalty −ln I0(w) ≈ −w + ½ ln 2πw makes every
  strong edge that crosses the ring cost up to 2w ≈ 25 nats. A mine whose rim is only partly visible (occluded or low-contrast arcs,
  straw crossing the rim) is then cancelled. The model behind the LR assumes every ring pixel is rim. That assumption is what fails.
  - The diagnostic in `work/r2/tables/vis2_kappa.txt` (pixels at 0.7–1.1 box half-sizes around the targets) shows the concentration
    itself is roughly right at high w. Mean c is 0.81–0.90 for w ≥ 5, against I1/I0 = 0.90–0.95. It is weaker than κ = w at w = 1–4
    (0.39–0.63 against 0.60–0.88).
  - A robust form (each ring pixel a rim pixel with some probability) would be the next thing to derive. I did not try it.
- **The energy term (L2)** recovers most of the loss of L1 (459 → 339) but is still +22 against ref, mostly in the morning (+19, AT 102).
  Rewarding energy per se helps where the frame's strongest edges are the mines and hurts in the frost-and-shadow morning.
- **Combining the orders through their covariance (L3cap) is the only Part-1 gain**: 118/123/61 (302, −15). The gain is at noon (−14:
  AP 80→69, no box 13→10). The morning is unchanged and the afternoon is −1. At 45 / 90 / 150 answers on no box it is better or equal
  (136/134, 113/106, 97/92 vs 139/137, 119/106, 104/90). It needs no new constant. With the L1 form (L3L1) it inherits L1's failure.

## Part 2 (C8a): the two-phase morning frame

**Flagged two-phase frames** (η_b > 0.65, from the frame alone; `work/r2/tables/vis2_flags.tsv`):
- **morning: all 75 frames, f0001–f0075.** η_b ranges 0.654–0.777.
- **noon: none of 83.** Maximum η_b 0.641.
- **afternoon: none of 59.** Maximum η_b 0.589.

This is the referee's split exactly. The phase vector is stable across frames: the mean unit e (shadow − sun, log(1 + I/16)) is
(R, G, B) = (−0.85, −0.45, −0.27), with mean |e| = 0.92. Red drops most in the shadow, which is lit only by the blue sky.

| run | morning AP/AT/no-box | m10 (110, metal dome) | m6 (106) | m12 (112) | m9 (109) |
|---|---|---|---|---|---|
| ref | 22/92/30 | 39 | 22 | 12 | 11 |
| P2 | 17/69/40 | 30 | 12 | 3 | 7 |
| P2b | 16/79/51 | 32 | 13 | 2 | 8 |
| P2c | 23/78/33 | 28 | 21 | 12 | 10 |

- **P2 is the best variant measured: 129/96/71 (296, −21).** All of the gain is in the morning: AT 92→69, AP 22→17, no box 30→40. It
  recovers 9 views of the metal dome m10, 10 of m6, 9 of m12 and 4 of m9. At 90 and 150 answers on no box it dominates the reference
  (117/84 and 97/70 vs 119/106 and 104/90). At 45 it trades AP for AT (146/127 vs 139/137).
- **P2b (projection in every frame, along the first principal axis): catastrophic outside the morning** (noon +179, afternoon +147).
  There the first axis is the brightness axis, and removing it removes most of the contrast. In the morning it is close to P2 but with
  more answers on no box (51). So the restriction to two-phase frames, and the physical vector e rather than a principal axis, both matter.
- **P2c (ranking within the phase, no log): −10, all of it in the morning** (AT 92→78). It is the best of all variants on m10 (28 misses)
  but does nothing for m6, m12 and m9. Removing the illumination edge (P2) does more than ranking within the phase, and touches more
  objects.

## Part 3 (C8b): the dome signature D

- **D as an alternative to V (`[["V","D"],["Th"]]`): 138/126/71 (335, +18).** It is worse in every session (+8 / +4 / +6). It brings
  9 more answers on no box that are non-mines (36 vs 27) and saves only 4 views of m10 (35 vs 39).
- **Together with P2 (P2D): 135/107/84 (326).** That is +30 against P2 alone and +9 against ref. The morning keeps P2's AT gain
  (71) but adds 11 answers on no box (51). Non-mines on no box rise to 46, against 32 for P2 and 27 for ref. m10 31, m6 11, m12 4, m9 7:
  the same as P2.
- **D alone (Donly): 343/546/59.** As the only visible statistic it is useless, as referee P warned ("not clean alone"). Frost rosettes
  and tufts are radially symmetric.
- D adds false alarms faster than it adds mines when taken as the max of a group. P's measurement was the rank of the target *given the
  frame's AT radius from the boxes*. The operator has no such scale and searches all 13 radii. A scale-tied version (C6) or a product
  with V, rather than a max, would be the fair test. Neither was measured.

## Timing (one process, f0010, machine loaded at 13–20 by other jobs; includes Th, which itself recomputes the model's V)

| variant | s/frame |
|---|---|
| ref | 5.2 |
| L0 | 5.1 |
| L1_1 | 5.3 |
| L1_2 | 4.9 |
| L1 | 5.1 |
| L2 | 5.6 |
| L3cap | 4.9 |
| L3L1 | 5.6 |
| P2 | 4.1 |
| P2b | 3.6 |
| P2c | 4.2 |
| D (V + D + Th) | 5.3 |
| Donly | 5.1 |
| P2D | 7.6 |

All are under 8 s. The concentricity D alone takes 4.7 s. The default statistics take 1.8 s on a lightly loaded machine. Build wall time
with 3 processes was 6–13 min per variant, and peak RSS per process was ≤ 300 MB.

## Conclusions

- **What helps.**
  - P2 helps in the morning (−18, from AT; m6, m12 and m10 each gain about 9–10 views) and is neutral elsewhere by construction.
  - L3cap helps at noon (−14 from AP).
  - The two act on disjoint sessions and statistic parts: P2 changes the colour channels of morning frames, L3 changes how the two
    orders are combined. Their combination is therefore the obvious next measurement. I did not run it (scope was cut). From the session
    deltas I would expect about −35 (282), but that is not measured.
- **What hurts.**
  - The von Mises LR as written (L1/L3L1: +130 to +230).
  - P2b's projection outside two-phase frames.
  - D as a max-alternative (+18, or +30 on top of P2).
  - Removing the cap (L0) is a trade, not a gain.
- **Caveats.**
  - The objects are few. m10 is one metal dome seen in 50 views, and the per-object changes are counts of views of one or two objects.
  - The P2 gain buys 10 more answers on no box in the morning (30→40).
  - The phase test was validated only on January, where the morning is two-phase and nothing else is.
  - The C7 failure is of the LR with κ = w and every ring pixel taken as rim, not of a likelihood-ratio approach as such.
  - `m3.py`/`hyper3.py` were edited by another job during these runs. The reference was re-fitted and reproduces 135/120/62.
