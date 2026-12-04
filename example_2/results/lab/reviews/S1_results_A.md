# S1-A: how the targets look in the thermal image (217 frames, 1763 boxes, 277 missed by the organiser's run)

Scripts: `reviews/S1_A_palette.py` (A0), `reviews/S1_A_main.py` (A1-A5, `check f,f` prints patches),
`reviews/S1_A_summary.py` (tables, figure, TSV), `reviews/S1_A_shift.py` (A5 registration control).
Full tables: `/tmp/S1/A_tables.txt`; per-target rows: `/tmp/S1/A_targets.tsv`; figure: `/tmp/S1/A_profiles.png`.

## A0. Thermal scalar tau (palette index t)
- `work/palette_curve.npy` (66 knots, black -> white) is **not an ordered cold->hot polyline**: along it R changes direction
  16 times and B 8 times (e.g. purple -> red (212,12,81) -> back to violet (134,0,187) -> red again). Unusable for
  projection; not referenced by any script in `work/scripts` (`fit_palette.py` writes `palette_A/B.npy`, which also zig-zag).
- Why it zig-zags: at fixed R (G~0), B scatters by sd ~15-20 within a frame and ~38 across frames; the B residual is
  spatially smooth (autocorr 0.82 at 1 px, 0.25 at 4 px, ~0 at 16 px) and lags R/G at edges -> B is a blurred/distorted
  channel (chroma-compression-like). Free median polylines therefore wander in B.
- **My t**: per rendering variant (A: f0001-f0158, B: f0159-f0217), median RGB in 120 bins of the lab scalar, smoothed
  (Gaussian sigma 2 bins), with the palette prior R and G non-decreasing cold->hot. Pixels projected to the nearest point
  in a weighted metric (w = 1, 1, 0.35 for R, G, B); t = Euclidean RGB arc length / total length of the variant curve.
  Variant A runs (30,0,36) -> (255,249,241); variant B runs (147,15,229) -> (255,221,72) (never reaches black or white).
  **tau = t is used as the thermal scalar below.**
- Spearman(t, lab `thermal_scalar`) on 10 frames: 0.974-0.998 (median 0.994); discordant pixel pairs 0.9-5.0%
  (worst f0130, f0190). So t and the lab scalar have essentially the same ordering.
- Where the lab scalar is compressed (d lab / d t per tenth of t, mean = 1):
  A: 0.65, **0.44**, 0.72, 0.73, 0.76, 0.71, 0.95, 1.74, 2.02, 1.28 ; B: 0.75, 0.60, 0.60, 0.60, 0.57, 0.87, 1.21, 1.13, 1.65, 2.01.
  The lab scalar is compressed ~1.5-2x over the black->purple->magenta->red part (it ignores the B change), and
  expanded ~2x over red->orange->yellow (G rise). Most target/background pixels sit in the compressed part (A1).

## A1. Display / AGC (t over the variant span)
| session | n | t<0.02 | t>0.98 | pile at frame min (+-0.005) | pile at frame max | flatness (64 bins over [0,1]) | flatness over [tmin,tmax] | tmin | tmax |
|---|---|---|---|---|---|---|---|---|---|
| morning | 75 | 0.000 [0,0] | 0.000 [0,.001] | 0.000 [0,.021] | 0.000 [0,0] | 0.69 [.48,.76] | 0.78 [.58,.84] | 0.30 [.22,.40] | 1.00 [.98,1] |
| noon | 83 | 0.000 [0,.015] | 0.000 [0,.002] | 0.000 [0,.009] | 0.000 [0,.001] | 0.71 [.52,.93] | 0.74 [.57,.93] | 0.13 [0,.32] | 1.00 [.97,1] |
| afternoon | 59 | 0.000 [0,.053] | 0.001 [0,.004] | 0.000 [0,.031] | 0.001 [0,.004] | 0.85 [.58,.91] | 0.87 [.72,.92] | 0.10 [0,.34] | 1.00 [.74,1] |
(median [min,max] over frames). Mean histogram over [tmin,tmax] in 8 equal parts: morning .35/.40/.20/.04/.01/.00/.00/.00;
noon .03/.32/.39/.07/.08/.06/.04/.02; afternoon .25/.32/.22/.12/.06/.02/.01/.00.

Reading: practically no saturation at either end, the hot end of the palette is reached by a handful of pixels in nearly
every frame, and the histogram is skewed with a long hot tail (most of the frame in the lower 3/8 of the span): the
display is **linear (min-max-like) with a hot tail, not histogram-equalised** (flatness 0.7-0.85, equalised would be ~1).

## A2. Signed radial profile (z = (tau - median)/(1.4826 MAD), bin mean minus [3r,4r) mean; median [q1,q3])
107 targets skipped (<60% of the [3,4)r annulus in frame).
| class | session | n | 0-.5 | .5-.9 | .9-1.3 | 1.3-2 | 2-3 |
|---|---|---|---|---|---|---|---|
| ap_plastic | morning | 24 | -0.68 [-1.08,-0.14] | -0.21 [-0.38,+0.12] | -0.05 [-0.33,+0.06] | +0.01 [-0.10,+0.14] | +0.05 [+0.03,+0.11] |
| ap_plastic | noon | 163 | +1.05 [-0.61,+3.46] | +0.91 [-0.30,+2.12] | +0.46 [-0.57,+1.31] | +0.13 [-0.51,+0.74] | -0.03 [-0.37,+0.33] |
| ap_plastic | afternoon | 80 | +0.23 [-0.39,+1.40] | +0.27 [-0.15,+0.81] | +0.13 [-0.20,+0.64] | -0.00 [-0.29,+0.29] | -0.05 [-0.21,+0.06] |
| ap_metal | morning | 17 | +0.34 [+0.17,+2.31] | +0.39 [+0.21,+1.21] | +0.09 [-0.02,+0.27] | -0.02 [-0.16,+0.04] | -0.00 [-0.08,+0.03] |
| ap_metal | noon | 54 | -1.52 [-2.33,-0.51] | -1.41 [-1.86,-0.48] | -1.17 [-1.53,-0.34] | -0.80 [-1.15,+0.11] | -0.21 [-0.43,+0.17] |
| ap_metal | afternoon | 44 | +0.45 [-0.25,+2.64] | +0.17 [-0.21,+2.02] | +0.07 [-0.27,+1.28] | -0.07 [-0.30,+0.64] | -0.03 [-0.14,+0.19] |
| at_plastic | morning | 459 | +2.90 [+1.93,+4.13] | +1.91 [+1.37,+2.50] | +0.30 [-0.13,+0.61] | +0.06 [-0.23,+0.26] | -0.03 [-0.15,+0.07] |
| at_plastic | noon | 393 | -0.26 [-1.07,+2.66] | +0.05 [-0.87,+1.98] | -0.20 [-0.62,+0.30] | -0.13 [-0.45,+0.23] | -0.07 [-0.30,+0.21] |
| at_plastic | afternoon | 253 | +1.75 [+0.79,+2.55] | +1.33 [+0.73,+1.95] | +0.83 [+0.39,+1.27] | +0.33 [+0.04,+0.54] | +0.09 [-0.08,+0.28] |
| at_metal | morning | 92 | +0.82 [-0.03,+2.56] | +1.04 [+0.25,+2.08] | +0.16 [-0.03,+0.55] | +0.06 [-0.10,+0.26] | -0.05 [-0.19,+0.11] |
| at_metal | noon | 52 | -1.86 [-2.77,+1.36] | -1.02 [-1.93,+0.40] | -0.47 [-1.00,-0.07] | +0.05 [-0.27,+0.29] | +0.00 [-0.29,+0.19] |
| at_metal | afternoon | 25 | +0.96 [+0.53,+1.65] | +0.71 [+0.28,+1.27] | +0.41 [+0.09,+0.73] | -0.14 [-0.36,+0.12] | -0.20 [-0.25,-0.04] |

| size (all classes) | n | 0-.5 | .5-.9 | .9-1.3 | 1.3-2 | 2-3 |
|---|---|---|---|---|---|---|
| r<6 | 238 | -0.08 [-0.90,+1.39] | +0.09 [-0.73,+1.50] | +0.12 [-0.58,+1.07] | +0.00 [-0.53,+0.65] | -0.03 [-0.31,+0.25] |
| 6<=r<12 | 938 | +1.75 [-0.08,+3.37] | +1.13 [+0.10,+2.03] | +0.22 [-0.27,+0.78] | +0.04 [-0.27,+0.36] | -0.02 [-0.18,+0.17] |
| r>=12 | 480 | +1.85 [-0.07,+3.06] | +1.53 [+0.08,+2.53] | +0.12 [-0.29,+0.61] | +0.04 [-0.17,+0.27] | -0.03 [-0.17,+0.12] |
(class x size in A_tables.txt; ap_metal r<6 is the only group cold in every bin out to 2r: -0.71/-0.80/-0.65/-0.38/-0.14.)

Readings: the dominant signature is a **filled hot disc** confined to rho<0.9r (at_plastic morning +2.9 centre, ~0 at the
rim); afternoon discs are hot and wider (+0.3 still at 1.3-2r). **No hot ring at the rim** in any class: at_metal morning is
the only case with centre (0.82) < inner annulus (1.04), but the excess sits at 0.5-0.9r, not at the rim (0.9-1.3r: +0.16).
**ap_metal noon is cold and the cold extends past the body** (-1.17 at 0.9-1.3r, -0.80 at 1.3-2r, -0.21 at 2-3r), as
expected for body + shadow - but caution: these are small targets (r mostly <6) and noon boxes are offset from the LWIR
content by a median ~5 px (A5 control), which alone smears a small disc out to ~2r. at_plastic and at_metal at noon are
bimodal (hot or cold; IQR straddles 0).

## A3. Matched contrasts: % of targets with p<0.01 (two-sided, frame's own field), hot/cold
Value = largest |field| within max(r/2,2) px of the box centre, so a **null at random off-target positions** is included.
Note sign conventions: K_ring<0 means centre (and outside) hotter than the 0.8-1.25r ring, i.e. a filled hot disc;
a real hot rim is K_ring>0.
| class | session | n | K_disc h/c | K_ring h/c | K_big h/c | any | ring or big, not disc |
|---|---|---|---|---|---|---|---|
| ap_plastic | morning | 25 | 12/0 | 8/20 | 4/0 | 28 | 16 |
| ap_plastic | noon | 168 | 20/0 | 11/29 | 1/0 | 45 | 24 |
| ap_plastic | afternoon | 83 | 27/0 | 7/12 | 10/0 | 36 | 10 |
| ap_metal | morning | 22 | 36/0 | 5/45 | 14/0 | 50 | 14 |
| ap_metal | noon | 55 | 2/11 | 0/2 | 0/27 | 31 | 18 |
| ap_metal | afternoon | 46 | 33/0 | 11/15 | 24/0 | 39 | 7 |
| at_plastic | morning | 480 | 89/0 | 8/83 | 42/0 | 97 | 7 |
| at_plastic | noon | 425 | 34/11 | 2/29 | 6/0 | 52 | 6 |
| at_plastic | afternoon | 275 | 63/0 | 15/15 | 48/0 | 76 | 13 |
| at_metal | morning | 99 | 49/0 | 10/36 | 35/0 | 55 | 5 |
| at_metal | noon | 58 | 9/36 | 22/43 | 0/9 | 79 | 34 |
| at_metal | afternoon | 27 | 52/0 | 15/4 | 7/0 | 56 | 4 |
| **all** | | 1763 | 51/4 | 8/40 | 24/1 | 66 | 11 |
| **null (random positions)** | | 1763 | 3/1 | 3/4 | 2/1 | 12 | 9 |
| r<6 / 6-12 / >=12 | | 250/987/526 | 17/1, 54/4, 62/7 | 11/10, 7/44, 10/47 | 16/4, 24/1, 27/1 | 35, 68, 78 | 17, 10, 10 |

Same, targets MISSED by the operator:
| class | session | n | K_disc h/c | K_ring h/c | K_big h/c | any | ring or big, not disc |
|---|---|---|---|---|---|---|---|
| ap_plastic | morning | 14 | 0/0 | 0/0 | 0/0 | 0 | 0 |
| ap_plastic | noon | 49 | 14/0 | 18/18 | 4/0 | 39 | 24 |
| ap_plastic | afternoon | 29 | 28/0 | 3/0 | 14/0 | 34 | 7 |
| ap_metal | morning | 9 | 22/0 | 11/22 | 0/0 | 33 | 11 |
| ap_metal | noon | 33 | 3/18 | 0/3 | 0/45 | 52 | 30 |
| ap_metal | afternoon | 15 | 0/0 | 0/0 | 0/0 | 0 | 0 |
| at_plastic | morning | 41 | 85/0 | 17/71 | 37/0 | 88 | 2 |
| at_plastic | noon | 4 | 25/0 | 0/0 | 0/0 | 25 | 0 |
| at_plastic | afternoon | 27 | 30/0 | 19/7 | 37/0 | 56 | 26 |
| at_metal | morning | 50 | 18/0 | 2/14 | 14/0 | 20 | 2 |
| at_metal | noon | 5 | 0/40 | 0/0 | 0/0 | 40 | 0 |
| at_metal | afternoon | 1 | 0/0 | 0/0 | 0/0 | 0 | 0 |
| **all missed** | | 277 | 26/3 | 9/18 | 14/5 | 41 | 12 |
| **null** | | 277 | 3/1 | 4/3 | 1/0 | 12 | 8 |

Readings: K_disc already captures most of what is there (51% hot at p<0.01 vs 3% null); "ring or big but not disc" is
11% vs 9% null overall, i.e. little extra, except **ap_metal noon (cold K_big; 30% of missed)**, at_metal noon (34%) and
ap_plastic noon (24%). Of the 277 misses, 41% show some p<0.01 contrast (null 12%); 126 misses (45%) are r<6, of which 36% reach p<0.01. Notable: 41 missed at_plastic morning targets are 85% hot-disc significant - not a signal-strength problem.

## A4. Thermal flatness (local sd of tau in rho<=0.7r; percentile in the frame's field)
| group | n | <5th pct | <1st pct | median pct |
|---|---|---|---|---|
| ap_plastic m/n/a | 25/168/83 | 0/0/0 % | 0/0/0 % | .93/.87/.74 |
| ap_metal m/n/a | 22/55/46 | 5/5/4 % | 0/0/0 % | .98/.50/.76 |
| at_plastic m/n/a | 480/425/275 | 0/7/2 % | 0/2/0 % | .99/.60/.90 |
| at_metal m/n/a | 99/58/27 | 0/5/0 % | 0/2/0 % | .97/.85/.95 |
| r<6 / 6-12 / >=12 | 250/987/526 | 1/1/5 % | 0/0/2 % | .76/.95/.94 |
| all | 1763 | 2 % | 1 % | .93 |
Reading: targets are **not thermally flat** - they are among the most textured spots of the frame (median 93rd pct,
because the disc contrast and its edge fall inside 0.7r with the box-LWIR offset); flatness is no cue (only at_plastic noon, 7% <5th).

## A5. Thermal dipole (first harmonic of tau over rho<=1.5r; points to the hot side; angle 0 = image +x/right, 90 = image up (-y), counter-clockwise on screen)
Frames with >=4 targets above the frame's 90th-percentile amplitude (2000 random positions, same radius):
| session | frames | median n | median Rbar | Rbar>0.7 | uniform null median / >0.7 | random-position null median / >0.7 | frames p_unif<0.05 |
|---|---|---|---|---|---|---|---|
| morning | 50 | 5 | 0.88 | 82% | 0.38 / 8% | 0.38 / 9% | 39 |
| noon | 19 | 4 | 0.56 | 26% | 0.43 / 11% | 0.42 / 11% | 5 |
| afternoon | 19 | 7 | 0.88 | 100% | 0.33 / 5% | 0.33 / 6% | 19 |
Mean directions: afternoon all 156-232 deg (hot side to the left); morning scattered over frames (pooled Rbar 0.23).

**Control (S1_A_shift.py): this coherence is mostly a box/LWIR registration offset.** Per frame, the common shift
(+-6 px) maximising sum K_disc^2 over the targets: median |shift| 3.2 px (morning), 5.0 (noon), 5.1 (afternoon; dx IQR
-6..-2.5, i.e. content left of the boxes, at the search limit). Re-centring the dipole at box centre + shift:
median Rbar morning 0.88 -> 0.64 (Rbar>0.7: 82% -> 42%), noon 0.56 -> 0.34, **afternoon 0.88 -> 0.34 (100% -> 0%; = null)**.
Reading: in the afternoon the "hot side" is entirely explained by a per-frame offset of the LWIR relative to the boxes,
not by sun direction; in the morning a residual coherence (0.64 vs 0.38 null) remains that could be sun side or
residual offset (the shift is integer and common to the frame).

## Deviations / caveats
- tau is my refit palette index (lab curve unusable); t is normalised to each variant's span, so A1 t<0.02 / t>0.98 are
  relative to that span (variant B never shows black or white).
- Fields: 4x4-supersampled kernels, mask-normalised means; value read from the nearest of r in {2.5,...,28}. Reference
  pixels for p / percentiles: those whose 4r annulus is >=60% inside the frame (targets included in the reference).
- A4 and A5 read the field at the rounded box-centre pixel (no r/2 search); the dipole is on z (same as tau up to scale),
  normalised by the number of pixels in the disc.
- Checked by direct recomputation on f0001 (5 targets) and f0100: fields match direct sums to ~1-3% (e.g. f0001 box 3
  K_disc 2.58 direct vs 2.61 field; dipole (-0.4075, 0.0139) vs (-0.4065, 0.0117)).
- **The box/LWIR offset (3-5 px median, up to >=6) affects A2/A4 for small targets**: it blurs profiles toward
  2r and inflates local sd; A3 partly absorbs it via the r/2 search (and the null row has the same search).
