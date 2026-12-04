## 5. Every constant, and where it comes from

Three kinds: **E** estimated from the dev data as a parameter of the model; **G** fixed by the geometry or
resolution of the images; **C** a convention, with its measured sensitivity. No constant was set by searching
the count of errors. Sensitivities are from `work/r3/sens.py` → `work/r3/tables/sens_final5.txt`: one constant
changed, nothing re-estimated; the difference of the sum against the final operator (90 / 61 / 142) with its
paired standard error. Rows marked *r1* were measured on the round-1 operator and not again.

| constant | value | kind | origin; what changes if it changes |
|---|---|---|---|
| radii; bands | 2·1.25^k, k = 0..12; 4 groups | G, C | mine radii from 5 m to above 40 m; step and grouping not varied |
| σ_v; σ_t | 1 px; 2 px | G | resolution of each image; *r1*: 1.4 px +45 |
| weight cap | 5 nats | C | the derived weight flattens at 5–7 nats (§4.2); *r1*: cap 3 +29, cap 8 −19 |
| ring half-width; annulus; quantiles of ℓ_r | 0.75 px (thermal max(1, 0.15r)); 1.3r–2r; 0.90, 0.99 | C | *r1*: half-width 0.5 px +5, 1.25 px −7; quantiles −3 |
| peaks; reading window | 400 per list, 5×5 maxima, disc exclusion; r_b/3 px | C | *r1*: 250 peaks +5 |
| grey test; palette scalar | channels within 4 levels; R + G + B·clip((G − 160)/60) | C | its unequal slope is an error of the model (§6.4) |
| offset search | |t| ≤ 10 px; at least 3 visible answers | C | median |t| 3.2 px on dev, the bound is reached; 3 after S |
| tail of a list | top 30%, at least 40 values | C | 20%: +4 ± 9.7; 40%: −1 ± 10.4; 25 or 60 values: no change |
| censored share | largest 30% | C | 50%: 88/65/177 (**+37 ± 9.4**); 10%: 101/70/114 (−8 ± 4.8): not neutral (M), not moved |
| **tail shapes** | V 1.01, 1.03, 1.04, 1.10; Th 1.11, 1.07, 1.02, 1.08 | **E** (8) | non-mine peaks of registered frames (`work/r3/tailshape.py`); all 1: 88/67/129 (−9 ± 5.8); +0.03: 76/57/166 (+6 ± 7.6); −0.03: −2 ± 6.1 |
| shortest list; tied tail | 5 values; fewer than max(5, 0.2m) distinct | C | guards for degenerate images |
| s_ref | 2 nats | C | 1.5: +1 ± 4.1; 3: +6 ± 4.8 |
| **prior of a_V, a_Th** | Gamma(8.18, 88.99), Gamma(1.84, 9.24) | **E** (4) | law across the 185 registered frames of the per-frame maximum-likelihood value on the mines in view, boxed or not (`work/r3/hyper.py`): a_V mean 0.092, sd 0.032; a_Th mean 0.200, sd 0.147 |
| **prior of q_V, q_Th** | Beta(3.90, 1.30), Beta(2.72, 2.31) | **E** (4) | same: q_V mean 0.906, sd 0.143; q_Th mean 0.568, sd 0.247. Both priors at half weight +2 ± 4.4, double −4 ± 4.9, a tenth +5 ± 9.2. Flat predictive prior for q_V (M): 80/49/248 (**+84 ± 17.7**; §6.4) |
| **candidates per mine c** | 3.48 | **E** (1) | Σ candidate posteriors / Σ object posteriors, self-consistent; 2.5: +6 ± 4.2; 4.5: −5 ± 3.8; 1: +4 ± 7.4 |
| **mean number of mines in view** | 11.5 (rate 0.0867) | **E** (1) | repaired layout; the exponential form is the model's (§4.8). 5.8: 95/65/126 (−7 ± 5.2); 23: 85/57/157 (+6 ± 6.0) |
| band pseudo-count | 0.25 mines | C | 0.1: −4 ± 3.7; 1: +2 ± 6.9 |
| thermal q ordered by band | non-decreasing | C | free: 100/63/139 (+9 ± 4.9) |
| EM; clips | starts (0.3, 0.8, 0.01), (0.9, 0.5, 0.001); 10⁻⁴; 300; a ∈ [0.001, 1]; q ∈ [0.02, 0.999]; π ≤ 0.3 (candidates), 0.5 (objects) | C | same point from both starts in 217 frames; no clip active at a fitted point |
| link level | L ≥ −2 | C | −1: −2 ± 1.9; −3: −1 ± 2.9 |
| **object priors** | a ~ Gamma(10.32, 140.7); q ~ Beta(3.62, 1.21) | **E** (4) | per-frame maximum likelihood on the objects of the mines in view: a mean 0.073, sd 0.023; q mean 0.926, sd 0.134. Half weight −3 ± 2.4; double −6 ± 3.9; a tenth +6 ± 6.2 |
| passes of the object law | 1 | C | none: 104/76/92 (**−21 ± 10.1**); two: 85/58/164 (+14 ± 7.8); §4.9 |
| object EM | start (0.3, 0.8, 10/m); 200 iterations; fewer than 5 objects: no answer | C | at most 40 iterations on dev |
| position | founder | C | best visible member (R8): +1 ± 3.8 here; −5 ± 3.3 in its favour with everything re-estimated (§7) |
| spacing: main group | at least 4, linked at 3 spacings | C | 3: no change; 6: **+5 ± 2.2**; 2 spacings: −4 ± 3.0; 4: +5 ± 3.2 |
| **law of ln cv on a pattern** | N(−2.46, 1.16) for n < 6; N(−1.71, 0.60) for n ≥ 6 | **E** (4) | main groups of the 189 dev frames that have one (`work/r3/hyper.py: pattern_law`) |
| spacing: prior of a pattern; cap of its likelihood ratio | ½; 400 | C | prior 0.1: 91/71/137 (+6 ± 6.4); 0.25: +6 ± 3.8; 0.75: 83/61/141 (−8 ± 5.9); cap 20: −2 ± 1.9; the test at 5% instead: +3 ± 8.4 (laws unchanged) |
| **spacing laws** | §4.10 | **E** (14) | `work/r3/hyper.py: spacing_laws` |
| spacing: grid, bin, passes, floor of e | 4 px, 0.1, 6, −30 nats | C | one pass: +5 ± 3.4; one law for all objects: 99/71/157 (**+34 ± 9.3**); no law: +35 ± 15.4 |
| threshold | log-odds 0 | model | §6.2 |

**Forty numbers of kind E** (round 2: seventeen). §6.5 measures the operator with all of them estimated on two
sessions and applied to the third. The mean number of mines is the one place where the layout, an instrument
built from the targets, enters the operator.

Numerical conventions of `model.py` not in the table, none varied: the covariance on every ninth pixel; ranks by
a histogram of 4,096 bins; ℓ_r on every third pixel; reflected padding; pre-selection of 2,400 maxima per list;
smoothing and pseudo-count of the background histogram of ρ; fallback to the whole frame if a border class has
fewer than 50 grid points; minimum weights of the weighted list law; the simulation's seed and whole-pixel hard
core; at most 5,000 rows returned; the `except` of `operator.py` (§4.11).
