# C9 (free closed outline by DP) and C6 (frame scale from the answers): results

Code: `work/r2/stats/outline.py` (statistic + auxiliary outline fit), `outline_eval.py` (border recall, site misses),
`outline_scale.py` (Task B), `outline_fig.py` (figure). Caches `work/r2/cache/out1.pkl` (smoothness bound 1),
`out2.pkl` (bound 2). Runs `work/r2/runs/out_{VC,C,VC2}` (+ `..0` without prior). Logs in `work/r2/tables/logs_out/`.

## 1. Method as built

**Field.** t = (w cos 2θ, w sin 2θ), the visible orientation field of `operators/final/model.py:statistics`
(first-order + second-order votes, σ_v = 1 px, w = surprise capped at 5 nats). It is recomputed with the same functions,
and V and Th are taken unchanged from `statistics`. Check: the tail map I rebuild for A(·, r) reproduces V to 5e-7.

**Candidates.** At the peaks of V in every band, exactly as `m3.peak_table` finds them
(`model.peaks(V[a:b], radii[a:b], peak_max=400)`). All of them are used (up to 400 per band, about 1480 per frame), with
no 150-peak restriction. The centre is not refined (the ±1 px option was not used).

**Grid (conformal log-polar) for a candidate of ring radius r.**
- n = round(2πr) angles φ_j = jΔφ, with Δφ = 2π/n. The arc step is 1 px at ρ = r, which is the visible resolution (σ_v = 1 px).
- Levels ρ_k = ρ_min·exp(kκ), with κ = Δφ. The radial step equals the angular step (square cells, 1 × 1 px at ρ = r).
  So one level per angle step means |d ln ρ/dφ| = 1: the curve's normal is within 45° of the radius.
- ρ_min = max(0.6r, 2 px) and ρ_max = 1.6r. I read "at least 2 px" as a floor on ρ: 2 px is the smallest ring of the
  family, and below it σ = 1 px derivatives carry no orientation.
- K = ⌊ln(ρ_max/ρ_min)/κ⌋ + 1 levels: 1 at r = 2 (the outline is then a ring), 4 at r = 3.9, 10 at r = 9.5, 29 at r = 29.

**Curve.** One level L_j per angle, with |L_{j+1} − L_j| ≤ s_max, closed (L_n = L_0).
- s_max = 1 is the model's statement: normal within 45° of the radius. That admits every ellipse up to 2.4:1 and the
  square (exactly at the limit, at its corners).
- s_max = 2 (normal within 63.4°) admits 2:1 rectangles and ellipses up to 4.2:1.

**Vote of a segment j → j+1 with step s = L_{j+1} − L_j.**
- It is evaluated at the segment midpoint: angle φ_j + Δφ/2, half-level (L_j + L_{j+1})/2, radius ρ_min·exp((L_j+L_{j+1})κ/2).
- The vote is t(p)·(cos 2ν, sin 2ν) with ν = φ_mid − atan(s). The segment is a log-spiral of slope d ln ρ/dφ = s, and
  its normal is at atan(s) from the radius.
- t is sampled bilinearly. A midpoint outside [0, H−1] × [0, W−1] votes 0 and is not counted; nothing is reflected.

**DP on the cylinder (exact).**
- For every start level k0 at φ = 0: D_0(k) = 0 if k = k0, else −∞.
- Recurrence: D_{j+1}(k′) = max_{|s| ≤ s_max} D_j(k′−s) + vote_j(k′−s → k′).
- The closed curve has value D_n(k0). Take the best k0 and backtrack.
- Ties (arcs outside the frame) go to the smaller |s| through a penalty of 10⁻⁶|s|. This makes the invisible arc a smooth continuation.
- The DP is vectorised over candidates (chunks of 48) and start levels. Cost is about n·K²·(2s_max+1) per candidate.

**Statistic.**
- S = Σ_visible votes / sqrt(n·n_vis), which is the mean over the visible arc × sqrt(visible fraction), in A units.
- S is then mapped by the same per-scale tail transform that makes V from A(·, r_i) (`tail_logp`, q_tail = 0.90/0.99,
  rebuilt as `tail_map`).
- 'C'[i, y, x] = max(that value, 10⁻³) at each V peak (i = the peak's radius index), and 0 elsewhere. The floor keeps
  peaks of C distinct from the empty plateau.
- groups = [["V","C"],["Th"]]: the outline is an alternative visible signature with its own peak law per band.

**Auxiliary.** `outlines_for(rgb, y, x, r, P)` returns per centre:
- the curve (polygon of the n nodes);
- r_eq = sqrt(area/π), with the area from the shoelace formula;
- elongation = sqrt(λ1/λ2) of the polygon's second moments (exact triangle-fan moments);
- the visible fraction;
- S.

**Synthetic check.**
- A 20 px diamond-square gives r_eq 12.1 (true 11.3).
- A 10 × 20 rectangle gives r_eq 9.1 (true about 8.6) and elongation 1.87, with either bound.
- A disc of radius 10 gives r_eq 10.7.
- A disc cut by the border gives vis 0.60.
- The outward bias of about 0.7 px comes from the edge/line response at σ = 1 and the level quantisation.

**Timing.** On f0001, `statistics` alone takes 3.1 s and `fields_outline` 9.0 s, so the outline adds 5.9 s in one
process (about 3 s of that is the extra orientation field and the 13 A(·, r) correlations for the tail maps). Each full
build took 17 min with 3 processes on a shared machine (load about 13). Peak RSS was 120 MB.

## 2. Task A: results (fit with prior; the no-prior first fit is in parentheses)

| run | groups | bound | triple | morning | noon | afternoon | at 45 on no box | no box: non-mine / unboxed mine / dup / unreg |
|---|---|---|---|---|---|---|---|---|
| c4_P (ref) | V / Th | – | 135/120/62 | 22/92/30 | 80/6/13 | 33/22/19 | 139/137 | 27/28/2/5 |
| out_VC | V,C / Th | 1 | 128/131/57 (129/132/57) | 23/95/29 | 72/9/12 | 33/27/16 | 138/139 | 25/27/1/4 |
| out_C | C / Th | 1 | 156/219/41 (162/216/40) | 28/129/19 | 76/39/9 | 52/51/13 | 153/209 | 17/19/0/5 |
| out_VC2 | V,C / Th | 2 | 132/132/57 (135/133/56) | 23/95/30 | 75/9/12 | 34/28/15 | 134/136 | 24/27/1/5 |

Totals (equal cost): reference 317; out_VC 316; out_C 416; out_VC2 321.

### Physical mines (account.py) and border boxes

| run | 201 sq | 109 sq | 301 sq | 112 rect | 204 rect | 320 irreg | border-box recall (93 boxes) |
|---|---|---|---|---|---|---|---|
| c4_P | 15/39 | 11/51 | 2/11 | 12/15 | 11/39 | 3/7 | 72/93 = 0.77 |
| out_VC | 15 | 11 | 2 | 13 | 8 | 3 | 71/93 = 0.76 |
| out_C | 14 | 14 | 5 | 15 | 8 | 5 | 63/93 = 0.68 |
| out_VC2 | 15 | 11 | 2 | 13 | 9 | 3 | 70/93 = 0.75 |

A border box is one with y0 ≤ 1, x0 ≤ 1, y1 ≥ 510 or x1 ≥ 638.

**Statement.** The model's statement is bound 1. Bound 2 was measured as the 2:1-rectangle variant, and its numbers
are reported as measured, not chosen by count. It gives 132/132/57 against 128/131/57. Neither changes any shape site
except noon:4.

### Diagnostic (out_VC; evidences under each statistic's own band law, at the objects)

Over all objects:

| | targets (1758) | non-mines (132k) |
|---|---|---|
| u_V > 4 | 0.909 | 0.012 |
| u_C > 4 | 0.808 | 0.008 |
| max(u_V, u_C) > 4 | 0.920 | 0.016 |
| u_C > u_V | 9% | 27% |
| median u_V | 12.7 | – |
| median u_C | 8.8 | – |

By site (best object in the box):

| site | median u_V | median u_C | share with u_C > u_V |
|---|---|---|---|
| 204 (rectangle, noon:4) | 11.9 | 12.2 | 0.64 |
| 201 (square) | 14.1 | 10.0 | 0.15 |
| 109 (square) | 3.4 | 0.9 | 0.12 |
| 112 (rectangle) | 4.1 | 3.8 | 0.20 |
| 301 (square) | 12.0 | 9.2 | 0.09 |
| border boxes | 10.2 | 7.4 | 0.13 |

As P3 warned, the free outline fits clutter as well as mines. Its peak law is heavier, so under its own law it gives
less evidence than the ring on most mines.

## 3. Task B: frame scale from the answered objects

Definitions:
- **Answered objects:** posterior ≥ 1/2 (L ≥ 0) in the run. Median 7 per frame.
- **Estimate:** ŝ = Q75(diameters of the answered objects) + 4 px. AT bodies are the largest objects and share one
  size within ±13–20% (data_facts; S §2.5), so the upper quartile lands on them. The box is about 2 px wider than the
  body on each side (referee P's convention in `reviews/P1_scale_from_answers.py`).
- **Diameter:** 2·r_eq (outline) or 2·r (ring radius of the object's founder candidate).
- **Truth (evaluation only):** median sqrt(h·w) of the frame's AT boxes (215 frames). "Within" means a ratio in [0.8, 1.25].

### Share of frames within a factor 1.25

Reference run c4_P:

| estimate | all (vs AT boxes) | vs layout size | morning | noon | afternoon | 1 answer | 2–3 | 4–6 | ≥7 | median ratio |
|---|---|---|---|---|---|---|---|---|---|---|
| outline r_eq | **0.90** | 0.86 | 0.93 | 0.94 | 0.79 | 1.00 (9) | 0.80 (20) | 0.88 (58) | 0.91 (128) | 1.06 |
| ring r | 0.82 | 0.77 | 0.95 | 0.84 | 0.63 | 0.78 | 0.80 | 0.81 | 0.84 | 1.04 |
| outline, fully visible only | 0.87 | 0.83 | 0.92 | 0.90 | 0.77 | 1.00 | 0.70 | 0.90 | 0.88 | 1.06 |

Own run out_VC:

| estimate | all (vs AT boxes) | vs layout size | morning | noon | afternoon | 1 answer | 2–3 | 4–6 | ≥7 |
|---|---|---|---|---|---|---|---|---|---|
| outline | 0.91 | 0.86 | 0.96 | 0.92 | 0.82 | 0.89 | 0.90 | 0.89 | 0.91 |
| ring | 0.84 | 0.80 | 0.95 | 0.86 | 0.68 | 0.67 | 0.90 | 0.82 | 0.85 |

### Other measurements on c4_P

| estimate | within 1.25 | median ratio | IQR | 5–95% |
|---|---|---|---|---|
| outline, Q75 + 4, L ≥ 0 | 0.90 | 1.06 | 0.97–1.14 | 0.86–1.29 |
| ring r, Q75 + 4, L ≥ 0 | 0.82 | 1.04 | – | 0.84–1.34 |
| referee's exact recipe: object extent R, L ≥ 2, ≥ 2 objects, box +1 | **0.11** | 1.59 | – | – |
| same filter with ring radius r | 0.92 | – | – | – |
| same filter with outline | 0.95 | 1.02 | – | 0.82–1.19 |
| outline, max + 4 | 0.65 | – | – | – |
| outline, median + 4 | 0.77 | – | – | – |

Other measured points:
- **Baseline:** a session-constant scale (the session median of the truth) is within 1.25 in only 0.49 / 0.27 / 0.26 of
  frames. The estimate therefore carries real per-frame information: corr(log ŝ, log s) is 0.93 for the outline and 0.91
  for the ring.
- **By true AT size (outline / ring):** < 12 px (n = 14): 0.29 / 0.07; 12–16 px: 0.94 / 0.58; 16–22 px: 0.94 / 0.94;
  22–30 px: 0.97 / 0.97; > 30 px: 0.93 / 0.88.

**Reading.** The referee's 11% came from the object extent R, which grows as members merge, not from the ring radius.
The ring radius alone already gives 82%. The outline raises it to 90% (95% for confident objects), at or above the lab's
80% bar overall and in the morning and noon sessions. The afternoon (0.79 / 0.82) and the smallest frames (AT < 12 px,
29%) are below the bar. No constant was tuned: the 75th percentile and the +4 px come from geometry and the referee's
convention. The median ratio of 1.06 shows a small upward bias, the same as in the synthetic check.

## 4. Failure cases (figure `outline_examples.png`, run out_VC)

Red is the fitted outline, cyan dotted the ring of radius r, yellow dashed the box.

- **Small squares (noon:1 f0117, afternoon:1 f0206; body 5–6 px).** The outline closes on the bright body, but at this
  size a square is a blob and the curve is nearly a circle (elongation 1.06–1.23). There is no shape gain to be had.
- **morning:9 f0008.** The nearest object is off-centre on a star-top fragment, and the outline follows the fragment.
- **morning:12 (f0017, f0018; dark rectangle about 18 px).** The V peak sits inside the body at r = 3.9 and r = 2, so
  the radial range 0.6–1.6 r (at most 6 px) cannot reach the body's edge. The outline inherits V's wrong radius: this is
  the "winning ring is not the body size" failure, and the radial range bound blocks the outline from correcting it.
- **noon:4 f0132.** The bar is traced well (elongation 1.57). This is the only site that gained (11 → 8 misses).
- **Border mines (f0003, f0025, f0026).** No V peak sits at the centre of the cut body, so every outline evaluated has
  visible fraction 1. A border-aware outline cannot help when the candidate generator (peaks of V, computed on the
  reflected image) does not put a centre there. Border recall did not move (72 → 71 / 93).
- **Clutter (a glossy object in f0043 with L = 12.8, a pale stone in f0097, a soft patch in f0197).** These are closed
  convex bodies, and the outline fits them as cleanly as a mine. A closed outline does not separate mines from stones.

## 5. Conclusions and caveats

- **C9 (V,C alternative, bound 1):** 128/131/57 against 135/120/62. AP improves by 7 and the answers on no box by 5,
  but AT gets worse by 11. The equal-cost total is 316 against 317, and at 45 answers on no box it is 138/139 against
  139/137. This is no net gain. The shape sites are unchanged except noon:4 (−3), and the border is unchanged.
- **C-only:** 156/219/41. The free outline alone is much weaker than the ring: about +100 AT misses, many fewer answers.
- **Bound 2:** 132/132/57, no better.
- **Why the shape and border cases do not gain:** the bottleneck is upstream. The candidates (V peaks) are not centred
  on these bodies or have the wrong radius, and the radial range 0.6–1.6 r ties the outline to that radius. A version
  with its own centre search (coarse grid, larger radial range) is the untested part of P3. It would cost much more
  than 6 s per frame and would face an even heavier null.
- **C6:** usable. ŝ = Q75(2 r_eq) + 4 is within 1.25 of the AT box size in 90% of frames (ring radius 82%). The
  referee's 11% is an artefact of using the object extent.
  - Caveats: the answers are mostly true mines (the reliability table), so ŝ depends on the operator already finding
    the AT bodies.
  - It fails in frames without answered AT bodies and when AT < 12 px.
  - The afternoon is at 79–82%.
  - It was measured on the same dev frames that defined the answers; no constant was fitted to it.
- **Not done:** centre refinement (±1 px); test sets (`run_tests.py`).
