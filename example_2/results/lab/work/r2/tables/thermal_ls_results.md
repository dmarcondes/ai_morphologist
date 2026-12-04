# Level-set thermal statistic (`work/r2/stats/thermal_ls.py`): results

Scope was cut by the coordinator: the LS2 rendering run was stopped after `therm_rank`. Every other measurement below
is complete. Reference = default statistics, cache `o3`, run `c4_P`; rendering reference = `tests_c1.md` (made by
another job, not rerun here).

## 1. Definition as built

The model is display value = G_f(temperature), with G_f increasing and unknown per frame, and nothing else assumed.
The statistic uses only the order of the pixel values of τ = `thermal_scalar(lwir)`.

- **Levels.** p_j = 2^(−j/2), j = 4..32: from 0.25 down to the last p_j ≥ 4/N (N = 327 680). There are 29 levels,
  ln2/2 = 0.347 nats apart. Level j is {τ ≥ t_j}, where t_j is the ceil(p_j N)-th largest value.
  - Each level is indexed by its **actual** tail fraction p̂_j = |{τ ≥ t_j}|/N.
  - A level whose set equals the previous one (ties) is dropped. Tied, saturated or quantised levels therefore carry
    no persistence, rather than a spurious one.
- **Components.** `ndi.label`, 8-connectivity.
- **Compact in band (a, b).** Two conditions:
  - Area: π·max(r_lo − d, 1)² ≤ A ≤ π·(r_hi + d)², with r_lo = radii[a], r_hi = radii[b−1] and d(r) = max(1, 0.15 r).
    d is `P['ring_hw_t']`, the existing thermal blur allowance (native 336×256 shown at 640×512, 1.9 px per sample).
  - Fill: A ≥ ½ of the bounding box. ½ is the fill of a square rotated by 45°, the worst orientation of the other
    outline seen (site 112). A disc fills π/4.
- **Chains (elder rule).** Levels are scanned from extreme to lenient.
  - A compact component continues the chain of the oldest compact component of the same band that it contains.
  - If it contains none, a chain is born.
  - A chain ends when its component joins a non-compact one (too large, too thin, or merged with texture), or when
    it merges into a compact component that carries an older chain.
- **Value = persistence in nats**, ln p_end − ln p_start (the brief's ln p_first − ln p_last, taken with the sign that
  makes it positive).
  - p_end is p̂ at the level where the chain ended. For chains still alive at p = 0.25 it is p̂_J·√2.
  - p_start is the tail fraction at which the birth component reached the band's minimum area (its ceil(A_min)-th
    largest value), clipped to [p̂_{birth−1}, p̂_birth].
  - The p_start refinement is still rank-only. It makes the values continuous, because m3's `fit_law` refuses tied
    tails.
  - The values are already nats, so they are **not** passed through `tail_logp`.
- **Field.** The value is placed at the centroid of the chain's last compact component, on a disc of radius
  max(1, round(r_mid/3)), at the band's middle index (a+b)//2, taking the maximum where discs overlap. There are 13
  slices.
  - **Background:** every slice of the band is set to −10⁻³ × the distance to the nearest disc (−1 if the band has
    no chain). m3 reads this exactly as zero evidence, because every off-chain reading is below the smallest peak.
    Unlike a zero plateau, it has no local maxima.
  - First version (`LS_BG=zero`, measured as **LS1z**): a zero background. Every zero pixel is then a peak, and
    hundreds of zero-valued peaks entered the peak lists of bands 2–3. The background tail became mostly zeros, the
    fitted scale collapsed, and single chains got about 780 nats. Result without prior: 139/259/562. hyper3 gave
    NaN; with that prior the fit gave 399/1364/0.
- **'Lc'** is the same construction on −τ.

**Variants:**
- LS1: `fields_ls` → V, Lh, Lc; groups [[V],[Lh,Lc]].
- LS2: `fields_ls_th` → V, Th, Lh, Lc; groups [[V],[Th,Lh,Lc]].
- LS3: `fields_ls_hot` → V, Lh; groups [[V],[Lh]].

V (and Th in LS2) are unchanged from `operators/final/model.py:statistics`.

## 2. Invariance

- **By construction.** The statistic is exactly invariant under every strictly increasing map of τ. Numerically, Lh
  and Lc computed from τ, rank(τ) and exp(τ/50) are bit-identical (max |diff| = 0) on f0019, f0100 and f0200.
- **Where it breaks: the renderings are not increasing maps of the lab scalar.**
  - Between `thermal_scalar(dev)` and `thermal_scalar(rendering)`, sampled pixel pairs are strictly reversed in order
    for 4.2–4.6% of pairs (f0019) and 7.0–7.6% (f0100).
  - Ties created by the 8-bit grey are only 0.4–1.7% of pairs: 170–193 distinct grey levels for arclen, against 3814
    distinct τ values on f0100.
  - The renderings are built from the arc length t on a session-fitted palette curve. t and the lab's R+G+B·w scalar
    disagree in order for off-curve and noisy colours.
  - The level sets therefore change, and so do the chain fields: 80–88% of field pixels differ, mostly in the
    background distance term; peak values differ by up to 4–7 nats.
- **Within the renderings,** therm_rank and therm_gauss are increasing maps of the same t, so they differ only by
  quantisation:
  - In therm_rank (256 equal-frequency levels, about 1280 px each), every hot level above p ≈ 1/256 collapses into
    one set. About 11 of the 29 levels vanish, and so do the extreme ends of the chains.
  - therm_gauss keeps more tail resolution.
  - This explains why rank differs from gauss more than gauss from arclen. "Identical answers on dev, arclen, rank and
    gauss" is not achievable with these sets: they are not one signal re-mapped.

## 3. Variant table (run3 fit with prior; `ls_*_P`)

| variant | triple | morning | noon | afternoon | at 45 / 90 / 150 no-box (AP/AT) | no-box: unboxed mine / non-mine / unregistered / dup |
|---|---|---|---|---|---|---|
| reference c4_P | 135 / 120 / 62 | 22/92/30 | 80/6/13 | 33/22/19 | 139/137 · 119/106 · 104/90 | 28 / 27 / 5 / 2 |
| LS1 | 132 / 255 / 88 | 21/218/49 | 74/3/13 | 37/34/26 | 174/346 · 130/251 · 107/211 | 23 / 36 / 29 / 0 |
| LS2 | 134 / 118 / 91 | 21/90/48 | 79/4/13 | 34/24/30 | 166/178 · 134/118 · 111/94 | 27 / 42 / 21 / 1 |
| LS3 (hot only) | 133 / 249 / 64 | 21/212/38 | 76/6/12 | 36/31/14 | 140/280 · 112/219 · 95/198 | 24 / 28 / 12 / 0 |
| LS1z (zero background, no prior; prior NaN) | 139 / 259 / 562 | 22/209/240 | 76/6/169 | 41/44/153 | degenerate (395/1301) | 22 / 400 / 137 / 3 |

Without prior (`*_0`):
- LS1: 137/259/96
- LS2: 135/119/95
- LS3: 141/258/57

Prior hyperparameters are in `work/r2/tables/hyper_ls_*_0.txt`.

## 4. Rendering table (harness, `tests_ls_LS1.md`, `tests_ls_LS2.md`; AP missed / AT missed / FA)

| set | c1 (reference) | LS1 | LS2 |
|---|---|---|---|
| dev | 135/120/62 | 132/255/88 | 134/118/91 |
| therm_arclen | 133/135/58 | 132/246/89 | 132/135/70 |
| therm_rank | 143/247/45 | 135/260/57 | 139/233/53 |
| therm_gauss | 139/198/57 | 132/246/66 | not run (scope cut) |
| therm_sat30 | 150/258/39 | 140/287/84 | not run |
| therm_q16 | 132/119/70 | 144/257/58 | not run |
| therm_const | 142/296/37 | 143/291/41 | not run |

Spread of AT missed over {dev, arclen, gauss, rank}:
- c1: 120–247 (127)
- delivered: 128–250 (122)
- **LS1: 246–260 (14)**
- LS2: 118–233 over {dev, arclen, rank} (≥ 115)

Two more observations:
- On therm_const, LS1 behaves like the no-thermal limit (there is no level structure). The delivered operator had
  3154 FA there.
- The harness dev rows reproduce the run3 fits exactly (LS1 132/255/88, LS2 134/118/91).

## 5. Per-object table (account.py; boxes missed of boxes; thermal evidence of the box's best object)

| site | c4_P | LS1 | LS2 | LS3 |
|---|---|---|---|---|
| noon:15 (215, metal, cold disc) missed | 26/27 | 22/27 | 25/27 | 24/27 |
| 215: boxes with thermal evidence > 3 nats | 0 (Th median 0) | 4 (all Lc) | 4 (all Lc, Th 0) | 0 |
| morning:12 (112, cold rectangle) missed | 12/15 | 12/15 | 12/15 | 12/15 |
| 112: boxes with thermal evidence > 3 nats | 0 | 0 | 0 | 0 |

- **Targets in LS2** (share with u > 3 nats):
  - Morning: Th 0.80, Lh 0.34, Lc 0.00.
  - Noon: Th 0.31, Lh 0.11, Lc 0.05.
  - Afternoon: Th 0.38, Lh 0.11.
  - By band, morning: Th 0.92 in band 2 and 1.00 in band 3; Lh 0.34 and 0.16.
- **Morning AT boxes** (f0019, f0040):
  - The box maximum is extreme (tail p about 1e-5 to 1e-4), but the box median is only at p 0.03–0.4. The hot set is
    a small core or crescent, not a disc of the mine's size.
  - Its chains live in bands 0–1 and last 1–3 nats before merging.
  - m3 reads Lh in the candidate's band, which V puts in band 2–3. So that evidence is not read.

## 6. Timing

- **Lh + Lc:** 2.6–3.2 s per frame in one process on a shared machine (f0019, f0100, f0200), within the 6 s target.
- **Full field set** (V, Th, Lh, Lc): 6.6–9.8 s per frame.
- **Builds** (217 frames, 3 processes): LS1 14:29, LS2 12:23, LS3 7:15. Memory under 0.4 GB per process.
- **Harness, max s per frame:** LS1 11.0 against 4.0 for c1.

## 7. Conclusions

- The level-set statistic works as designed. It is exactly invariant under increasing maps (verified), and its AT
  result barely moves across renderings (spread 14 against about 125).
- That stability is at the rank-statistic level of performance, though: AT missed about 250 against 120, almost
  all of it in morning AT (218 against 92). This repeats the referee's rank result (249).
- What a mine is in the morning thermal image is a small extreme core inside a mine-sized body, plus a rim. It is not
  a persistent mine-sized compact level set. Persistence over the full monotone group discards the stretch that Th
  exploits.
- **LS1 does not replace Th.**
  - It wins only where Th is blind: noon:15 is found in 5 of 27 boxes instead of 1, all through Lc, and noon AT
    missed is 3 instead of 6.
  - It costs about 26 more answers on no box.
- **LS2 (alternatives) keeps dev at reference level** (134/118/91, 3 fewer AT missed but 29 more FA). At 45 no-box
  answers it is worse (166/178 against 139/137): the extra alternative raises the background maximum.
- **Recommendation:**
  - Do not adopt LS1 or LS2 as the operator's thermal cue.
  - Keep Lc as a candidate cold-side alternative only if its FA cost can be controlled.
  - The next design step would let a compact extreme component of a *smaller* band count for a candidate of a larger
    band (core inside the body). That follows from the morning boxes, not from the error counts, and is not measured
    here.

## 8. Caveats

- The rendering sets are not monotone re-maps of `thermal_scalar` (4–7% of pairs reversed). The invariance claim
  cannot be checked end to end with them, only on synthetic maps (§2).
- In band 3 the per-frame peak law has only 4–8 chains, and is often None (no evidence). This is m3's frame-own
  calibration, not a property of the statistic.
- FILL_MIN = ½ rejects elongated rectangles rotated near 45°.
- 8-connectivity and the elder rule are conventions.
- The centroid is taken at the last compact level.
- LS2 renderings are incomplete. LS3 has no rendering runs (not requested).
- No constant was tuned on the dev counts. BG_SLOPE has no effect on results as long as it is > 0.
