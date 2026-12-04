# E1_const: re-estimation of the operator's constants from the dev data

Referee review. The lab's operator was not run. All numbers come from `data/` (217 January frames, 1,763 boxes) and
were computed by these scripts in `reviews/`: `E1_const_boxes.py` (items 1, 2, 3, 6, 8), `E1_const_layout.py` (8),
`E1_const_spectra.py`, `E1_const_specfit.py`, `E1_const_knee.py`, `E1_const_edges.py` (4), `E1_const_palette.py`,
`E1_const_palette_upper.py` (5), `E1_const_wcap.py` (7), `E1_const_regscale.py` (6). Scratch output is in
`/tmp/revE_const/*.txt`. `thermal_scalar`, `whiten` and `rank01` were imported from `operators/final/model.py` by
path (importlib) and used only to make images and gradient-energy maps. No detection was run.
`work/tables/reg_offset.txt` was read, not regenerated.

## Summary table

| constant | lab value | lab's stated origin | re-estimate from data | supported? |
|---|---|---|---|---|
| k0, first rank of the tail fit | 25 | "more than the 21 mines the field can show; one of each type as far as the dev frames show (at most 16 boxes in a frame)" | Boxes per frame: max 16 (f0118, f0145, f0151, f0206), median 8. AT per frame max 13, AP max 8. **f0048 has 13 AT boxes, more than the 12 AT types**, with no overlaps. By material: 11 AT-plastic boxes in f0048, f0136, f0138, f0206 (literature: 10 types); 3 AT-metal in f0042 and f0202 (2 types); 7 AP-plastic in f0102 (6 types). AP boxes never exceed 9. | **partly**. The bound k0 = 25 > 16 holds with a margin of 9 boxes in every dev frame. "One of each type" is contradicted in 7 frames, so either the field holds duplicates or the classes do not map onto the types. The rationale should rest on the measured maximum of 16 (plus unboxed mines, §6.3), not on the 21 types. May is the same field, but nothing guarantees the same layout. |
| radii | 2·1.25^k, k = 0..12 (2–29.1 px) | 5–16 cm mines seen from 5 m to above 20 m | (h+w)/4 over all boxes: min 2.2, 1% 3.0, 5% 4.5, median 9.5, 95% 22.5, 99% 28.0, max 32.2 px. 0 boxes below 2 px. 0.7% above 29.1 (1.1% using max side/2, max 34.5). AP: 2.2–23.8 px (99% 18.1). AT: 2.8–32.2 px. | **yes**. The grid covers 99.3% of boxes. The ~12 large AT boxes above 29.1 px are a little larger than the largest ring, and boxes are "a few px loose", so their mine radius is probably inside the grid. |
| bands | 4 bands of radius indices {0–2},{3–5},{6–8},{9–12}: span 1.56, 1.56, 1.56, 1.95 | "a band spans ≈1.6; AT within a frame ±20%, AP/AT 0.25–0.7 (§1) / 0.25–0.75 (§4.8)" | AT size / frame median AT: 10–90% = 0.81–1.19, matching ±20%. But 2–98% = 0.70–1.32, and **18% of AT boxes lie outside ±20%**. Within-frame AT max/min: median 1.52, 75% 1.70, 95% 2.01, max 2.59. CV median 0.15. Per-frame median AP / median AT: 5–95% = 0.32–0.77, range 0.15–1.12. Single AP / median AT: 10–90% 0.31–0.70, 2–98% 0.26–1.10 (12% outside [0.25, 0.7]). Using box half-size as the radius: **the AT boxes of a frame fall in 2–3 bands in 107 of 198 frames**, and some AP box shares a band with some AT box in 67 of 153 frames. | **partly**. The ±20% and 0.25–0.7 numbers are the 10–90% ranges of the data, and the report's §1 and §4.8 disagree slightly (0.7 vs 0.75). The spans of a fixed band grid match the spread, but the grid is not centred on the frame. In more than half the frames the AT mines straddle two bands, so "the band where mines are is learnt" (§4.4) holds only loosely. |
| derivative scale, visible σ_v | 1 px | "resolution of the visible image is about one frame pixel" | Mean rgb-grey power spectrum: smooth Gaussian-like roll-off with no floor and no cutoff below Nyquist (local slope −3 dex/(cyc/px) below 0.23–0.26, −7 above, still falling at 0.45). Fit of A·f^−α·exp(−(2πσf)²)+N: σ ≈ 0.70–0.82 px. Edge erf fits (n = 144): σ median 0.55 px, 10% 0.42. | **yes** (resolution ≈ 1 px). The measured blur σ is 0.5–0.8 px, so σ = 1 px is at or a little above the image's own blur. The rgb shows no sign of upsampling, which would put a knee and floor at 0.5/k. It is native-like or downsampled, consistent with ~650–700 RunCam px inside the 45° thermal field (literature §4). |
| derivative scale, thermal σ_t | 2 px | "native 336×256 shown at 640×512: 1.9 px per sample" | Lwir-scalar spectrum: two-line fit of log P puts the knee at **0.264 cyc/px along x and 0.248 along y**, against 336/640/2 = 0.2625 and 256/512/2 = 0.25. The lw/rgb spectral ratio has its minimum at 0.27, with a floor beyond. This confirms a native grid of 336×256 shown at 640×512. No periodic interpolation pattern beyond JPEG: |2nd difference| by x mod 40 is flat once the mod-8 pattern is removed (±1–2%), and even and odd rows are equal. A strong **8-px JPEG block pattern** appears in lwir (±33% in |2nd diff|; rgb ±4%). Effective blur: edge erf σ median 0.83 px (10% 0.64, n = 1,999). The spectral fit gives σ ≈ 0.5–0.8 px but is poorly conditioned. Relative to rgb, σ_rel ≈ 0.9–1.0 px. | **partly**. The premise (native 336 px upsampled ≈1.9×) is confirmed by the data. But 2 px is the native sample *spacing*, not a blur σ: the measured thermal blur is σ ≈ 0.8–1.2 px. A Gaussian derivative at σ = 2 has MTF exp(−2π²σ²f²) = 0.007 at the native Nyquist and 0.29 at 0.125 cyc/px, so it discards the upper half of the thermal passband. That may be useful against the strong 8-px JPEG blocking and the noise floor, but it is a convention and not "the resolution". |
| grey-display test | mean\|R−B\| < 4 and mean\|R−G\| < 4 | not stated (§4.1 text only) | All 217 frames are palette frames. Per-frame mean\|R−B\| min 52.0 (median 89.5), mean\|R−G\| min 117.7 (median 188.6). 0 frames classed grey. | **cannot be re-estimated** (no grey frame in January). The threshold sits 13× below the smallest palette value, so it cannot misclassify January palette frames. Whether 4 grey levels absorbs JPEG chroma noise of a grey rendering is untested. |
| palette scalar R+G+B·clip((G−160)/60,0,1) | 160, 60 | "R+G increases along the palette up to yellow, then B increases to white"; numbers not derived anywhere (also in `work/lib/feat.py`, no script) | Independent palette curves, one per session (kNN-graph diameter of flat-pixel colours, oriented purple→red, refined as a principal curve; residual median 1.8–2.9 px): **the scalar is strictly increasing along all three curves** (0 non-increasing segments, 0% of pixels on flat or decreasing parts). Above the curves' ends (G > 80–110), medians by G bin also rise monotonically in every session. B begins to rise from its minimum (≈18–34) at G ≈ 160–200 in morning and afternoon (B 31→36→45→66→166 over G 160–255). At noon B rises steadily from G ≈ 60. **The data show three renderings, not two:** median R at 40 ≤ G ≤ 60 is 242–255 in morning frames, 193–222 at noon and 233–239 in the afternoon (per-frame ranges do not overlap). | **yes** for monotonicity. **partly** for 160/60: consistent with the onset of the B rise in the morning and afternoon renderings, but not derivable uniquely, and not documented. The report's "two renderings, A = morning+noon" is not supported: noon is a third rendering. The lab's own `work/palette_A.npy` pools morning and noon, which is why it zig-zags (scalar drops at 18 of 78 steps). `palette_curve.npy` (black→white, undocumented origin) has 16 non-increasing steps and does not match any session. |
| ring half-width visible / thermal | 0.75 / max(1, 0.15r) | convention / thermal blur | Thermal blur σ ≈ 0.8–1.2 px (above), so a half-width of ≥1 px is of the right order. | partly (convention; order of magnitude consistent) |
| evidence window r_b/3 | h = max(1, round(r_mid/3)) = **1, 2, 3, 8 px** for bands 0–3 (square windows 3×3, 5×5, 7×7, 17×17) | "registration residual (median 3 px) and scale of a peak" | `reg_offset.txt` (read): \|offset\| median 3.2 px, 90% 7.1 px, measured on 137 strong targets only, all of them large (median AT size 13–44 px in the 22 per-frame rows). Per-frame common offset is up to 9.8 px (f0094), 6.1 (f0202), 5.1 (f0199). The within-frame spread grows with AT size (Spearman 0.82, p < 0.01). The common offset does not (0.25, p = 0.25). In 6 of 22 frames the common offset exceeds h of the band holding the AT radius. | **partly**. The window equals the median residual only for band 2 (h = 3) and covers the 90% only in band 3 (h = 8). For bands 0–1 (AP and far AT), h = 1–2 px is below the quoted median, and the residual was never measured at those sizes. The r-scaling is supported for the spread part, but not for the per-frame common shift. |
| weight cap | 5 nats | model.py: "the rank is resolved to ~1/4096"; report: "Winsorisation at the top 0.7%" | rank01 bins are equal-width in energy, so the cdf of the frame maximum is exactly 1 and the uncapped w reaches −ln(1e−6) = **13.8** in every frame (40 frames, visible J, visible S, thermal J). The tail is well resolved: \|w(rank01) − w(exact rank)\| ≤ 0.003 nats (visible) and 0.04 nats (thermal) for w ≤ 5. 0.024% of pixels exceed ln 4096 = 8.3. Fraction with w > 5 = **0.67%** in every frame. The lowest thermal bin holds 22.6% of pixels (ties at low energy). | **report yes, code comment no**. e^−5 = 0.67%, so "Winsorisation at the top 0.7%" is exactly what 5 does. The model.py comment is wrong twice: rank01 does not limit resolution to 1/4096 in the tail, and a 1/4096 resolution would imply a cap of 8.3, not 5. The cap is a convention, as the report says. |
| nearest-neighbour layout (M5, used as a model fact) | median 3.1, "never less than 1.4" AT sizes | `data_facts.txt` | Frames with ≥6 boxes: percentiles 0/1/10/50/90/100 = **0.86**/1.41/2.20/3.13/4.15/6.79. All frames: min 0.86 (f0126, f0125; AP pairs), 1% 1.41, median 3.17. 0 overlapping box pairs out of 7,765. 0 pairs closer than the larger half-size. | **partly**. The median is confirmed. "Never less than 1.4" is the 1st percentile, not the minimum (0.86). "Two mines do not overlap" is confirmed. |
| last rank of tail fit | k1 = min(150, max(k0+15, round(0.3n))) | convention (POT) | n ≤ peak_max = 400, so round(0.3n) ≤ 120 and **k1_max = 150 never binds**. | cannot be re-estimated (convention). Note: one of its two constants is inert. |
| threshold, a0, π0, prior_n, link, conf, annulus, q_tail | as in PARAMS | derived (threshold) / conventions | none of these can be estimated from images or boxes without running the operator | cannot be re-estimated (conventions/priors; their sensitivity is the lab's §5.4) |

## Notes

**1. k0 and the counts.** Boxes per frame by session (mean / max): morning 8.3 / 13 (AT 7.7 / 13, AP 0.6 / 4); noon
8.5 / 16 (AT 5.8 / 12, AP 2.7 / 8); afternoon 7.3 / 16 (AT 5.1 / 12, AP 2.2 / 5). Histogram of boxes per frame:
1:6, 2:9, 3:8, 4:17, 5:21, 6:16, 7:22, 8:14, 9:29, 10:10, 11:21, 12:17, 13:10, 14:5, 15:8, 16:4.
Top frames (n, ATp, ATm, APp, APm): f0118 16 (10, 0, 4, 2); f0145 and f0151 16 (10, 2, 3, 1); f0206 16 (11, 0, 3, 2).
f0048: 13 AT (11 p, 2 m), all distinct and non-overlapping. f0102 has seven `ap_plastic` boxes, two of them
24–26 px across, the size of the frame's AT-metal box (25 px): class labels may be noisy there.
k0 = 25 still exceeds the dev maximum by 9. The argument also assumes that a mine gives at most one peak per band and
statistic, which we could not check without running the operator.

**2–3. Sizes.** Per-class (h+w)/4 percentiles (0/1/5/50/95/99/100): AT-plastic 2.8/4.5/6.0/10.5/23.5/29.0/32.2;
AT-metal 5.2/6.2/6.5/10.8/21.1/24.4/31.0; AP-plastic 2.5/2.8/3.2/6.4/12.5/18.1/23.8; AP-metal
2.2/2.8/3.5/6.0/10.2/11.1/11.2. The band edges with half-step margins are 1.8–3.5, 3.5–6.8, 6.8–13.3 and 13.3–32.5 px.
AT max/min exceeds 1.6 (≈ the 1.56 nominal span) in 75 of 198 frames and the 1.95 margin span in 14.

**4. Spectra** (`E1_const_spectra.png`, `E1_const_spectra_knee.png`). Both are averaged over all 217 frames
(Hann window, each frame normalised to unit variance). The thermal knee sits at the native Nyquist frequency on each
axis separately (0.264 on x, 0.248 on y), which is strong evidence for 336×256 → 640×512. No 40/21 periodic
interpolation signature was found. The thermal image may have been warped during registration, or resampled with a
filter that leaves no phase pattern. The only periodicity is the 8-px JPEG grid, which is much stronger in lwir than
in rgb. The blur fits are model-dependent: the spectral-fit σ trades off against the power-law exponent, and natural
edges have their own width, so the edge-fit σ is an upper bound in its lower percentiles. Both methods agree on
σ_rgb ≈ 0.5–0.8 px and σ_lw ≈ 0.6–1.2 px.

**5. Palette** (`E1_const_palette.png`: knots and scalar per session; `E1_const_palette_upper.png`: R and B against
G, with the 160–220 gate marked). The independent curves span purple (131, 0, 219) to orange (255, 76, 2) in the
morning, (63, 3, 89) to (226, 80, 22) at noon, and (148, 15, 231) to (239, 112, 14) in the afternoon. The rarer
yellow→white leg (G > 110: 1.3% of morning pixels, 12% at noon, 2% in the afternoon) consists of small textured hot
spots. No flat pixels lie there, so it was checked with G-binned medians of all pixels: the scalar rises monotonically
in every session. The noon rendering differs from the morning one in its red leg (R about 210–220 instead of 255) and
its yellow leg (B about 60–85 instead of 20–30). Whatever its cause (another display setting, or a blend), the
report's statement that January has exactly two renderings, differing only in black level, is not supported.
Monotonicity is all the operator needs (Prop. 2), and it holds. But Prop. 2's affine invariance of the contrast term K
does not hold between renderings that differ non-affinely.

**6. Window.** The per-frame common offsets in `reg_offset.txt` (dy, dx up to (4, −9) px) are larger than the
1–3 px windows of bands 0–2. The reported residual was measured only on large, strong targets.

**7. Cap.** The cap of 5 is the Winsorisation the report describes (top e^−5 = 0.67%, the same in every frame by
construction). The model.py comment's "1/4096" justification should be dropped or corrected.

**8. Layout.** See the table. The 0.86-AT-size minimum is a pair of AP mines (f0125/f0126).

**9. Constants in model.py not in report §4.8** (what each does):

- `thermal_scalar`: grey test, mean\|R−B\| and mean\|R−G\| < 4. Palette gate 160 and span 60 on G. Described in the
  §4.1 text only, with no origin given.
- `whiten`: mean and covariance from every 9th pixel (`X[::9]`); ridge 1e−6·I added to the colour covariance.
- `rank01`: 4096 equal-width bins of energy, linear interpolation of the cdf. +1e−6 inside the log, so the
  uncapped weight can reach 13.8. Norm floor 1e−12.
- `line_v = True`: adds the second-order (Hessian) vote to the visible field. Discussed in §4.2, but not as a
  constant. Thermal is first-order only (`line_t` absent, so False).
- `Conv` padding: int(2.5·29.1) + 4 = 76 px, reflect boundary. FFT sizes are next_fast_len.
- Ring membership: \|ρ − r\| ≤ hw on the integer grid, normalised by the count of ring pixels.
- `tail_logp`: every 3rd value (`z.ravel()[::3]`); histogram range set by the 0.01 and 99.99 percentiles; 4096 bins;
  hi ≥ lo + 1e−6; rate floor 1e−9. Below z0 the empirical tail is floored at 1 − q0.
- `peaks`: a peak is a pixel equal to its 5×5 maximum filter (plateaus give several). The 6·peak_max = 2,400
  strongest are kept before exclusion. Exclusion: drop a peak if its distance to a kept peak is < max(r_i, r_k)
  (strict). At most 400 kept.
- `BandLaw`: k1 = min(150, max(k0 + 15 = 40, round(0.3n))). The tail is fitted only if n > k1 + 5 (≥ 46 peaks);
  otherwise the law is rank-only, with u ≤ ln n. Rank clipped to [1, n]; β floor 1e−6; u floored at 0. The evidence
  uses the maximum of M_b over a square (Chebyshev) window of half-side h = max(1, round(r_mid/3)), r_mid =
  radii[(a+b)//2], not over a disc of radius r_b/3.
- Candidate band: `np.digitize(r, [2, 3.91, 7.63, 14.9]) − 1`.
- `mixture`: 60 EM iterations (in §4.5 text). Log-likelihood clipped to ±50. a_k capped at 1. π_b prior
  (Σρ + 0.5)/(n_b + 10), clipped to [1e−4, 0.3] (in §4.5 text, not in the table). The clip at 0.3 bounds the
  mine fraction of a band.
- `objects`: a candidate joins an object if d < R_obj + r. The extent grows only if d < founder radius and
  L ≥ link.
- `context_evidence`: 4-px grid (step = 4, offset 2) for the area law; needs ≥ 2 confident objects. Membership
  "own" if d < max(object extent, candidate radius). p floor 1/len(grid) (u ≤ ln 20,480 ≈ 9.9).
- Plug-in context update: a_S capped at 1, with the same prior (pn = 2, a0 = 0.3).
- Inactive: `register` (max_shift = 0; would use 99th-percentile excess and shift_z = 6.0); `square_orient = 0`
  (square_min = 4.5).
- `operator.py`: answer truncated to the first 5,000 objects (README limit; objects are in decreasing L).
  Any exception gives an empty answer.
- Inert: k1_max = 150 (see table).
