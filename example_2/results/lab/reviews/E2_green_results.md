# E2 green: why does vis_green raise the errors? (helper of Reviewer E)

All runs: `operators/final/model.py` `detect(rgb, lwir)`, wrapped as in `operators/final/operator.py` `run()`.
The thermal image is unchanged and the threshold is 0. All 217 dev frames, single-threaded, 3 processes.
Outputs are in `/tmp/revE2/green/out/<variant>/<fid>.npy`, with full tables beside them in `/tmp/revE2/green/`.

Scripts, all in `reviews/` and run from the lab root with `python3 -I`:

- `E2_green_run.py`: the runs, plus per-frame clip statistics.
- `E2_green_eval.py`: an evaluator written from PROBLEM.md. A point counts if it is within 2 px Euclidean of the box rectangle. Matching is one-to-one and greedy in decreasing score; if a point could take several targets it takes the nearest box.
- `E2_green_where.py`, `E2_green_where2.py`, `E2_green_specks.py`: where the false answers fall.
- `E2_green_fields.py`, `E2_green_point.py`, `E2_green_mech.py`: intermediate fields.
- `E2_green_Bcheck.py`: whether B and E are the same run as orig.

## 1. Totals (AP missed / AT missed / answers on no box), 217 frames, `E2_green_eval.py`

| variant | input to detect | AP | AT | false | answers |
|---|---|---|---|---|---|
| orig | uint8 as stored | **91** | **62** | **138** | 1748 |
| A | vis_green as the lab builds it (`testsets.visible`) | **106** | **71** | **192** | 1778 |
| B | the same affine map in float64, no round, no clip | 91 | 62 | 138 | 1748 |
| C | float, clipped to [0,255], not rounded | 102 | 75 | 169 | 1755 |
| D | rounded, not clipped | 97 | 61 | 151 | 1756 |
| E | orig as float64 (**50 frames only**, f0001-f0050) | = orig on those 50 frames (16/30/35) | | | |

- My evaluator reproduces the lab's 91/62/138 (orig) and 106/71/192 (A).
- The run script asserts on every frame that my copy of the affine map, rounded and clipped, equals `testsets.visible('vis_green')` bitwise.
- E was dropped after 50 frames to save time on a loaded machine. On those 50 frames it was bitwise equal to orig.

## 2. Proposition 1 holds; the stress test is not an affine change (`E2_green_Bcheck.py`, `E2_green_fields.py`)

**B (the float affine map) gives the same answers as orig on all 217 frames.**
- No frame's answer set differs. The largest change in an answer's score is 0.012.
- B is never bitwise equal to orig. Below the answers, the object count differs by about 2 in 3 frames (f0035: 818 vs 816 objects).

**The small differences are float noise.** I compared intermediate fields on f0019, f0035 and f0017 (`/tmp/revE2/green/fields_B.txt`):

| field | difference, B vs orig |
|---|---|
| Gram matrix of the whitened channels | equal to 4 decimals |
| structure-tensor trace | 1e-7 relative |
| w_edge, w_line | at most 1.4e-4 |
| V | at most 0.004 nats |
| Th | 0 |

The usual float32 casts (`whiten` output, FFTs) explain differences of this size. Which of them dominates was not worth isolating at this size. The other suspects can be excluded:
- **Subsampled covariance `X[::9]`:** the sample mean and covariance transform exactly under I' = IM + c.
- **rank01's 4096-bin histogram:** it is interpolated, so it is continuous.
- **The 1e-6 ridge:** negligible next to colour variances of at least 3 grey levels².

**The whole effect comes from the rounding and clipping.** Clipping matters most (C: +31 false answers, +11 AP, +13 AT); rounding matters less (D: +13 false, +6 AP, -1 AT). Together they interact: A is +54 false.

## 3. Cause of the clip effect: isolated near-black pixels become giant chromatic spikes

**Mechanism.**
1. The frames' colour covariance is nearly rank one. On f0090 the colour std along the principal axes is 45.4 / 2.8 / 2.0 grey levels (`E2_green_mech.py`, `/tmp/revE2/green/mech_f0090.txt`). The whitening therefore magnifies chromatic contrast about 16-23 times relative to luminance.
2. vis_green maps the original B to the new R and G to the new B, with means at 0.75 mu_R and 0.6 mu_B. A dark pixel therefore lands below 0 in two channels, for example (-6, 29, -55).
3. The clip sets those two channels to 0 and leaves the third, giving (0, 29, 0). A luminance deviation has become a chromatic one.
4. On the four f0090 specks the whitened chroma deviation from the surround rises from 4.1-6.1 (orig and B) to 19.1-21.4 (C). The luminance deviation stays at 4.3-6.0.
5. A one-pixel spike seen through a derivative-of-Gaussian with sigma_v = 1 gives a perfect radial ring at r = 2 px, with w at the 5-nat cap all around. This is exactly a closed regular rim, which is what V scores.

**What the specks are.** They are 1-4 near-black pixels (RGB about (10,3,0); the original B is already 0) inside bright ground (11x11 median about (160,150,130)), probably sensor or JPEG specks.

**Effect on V at four such specks in f0090** (`E2_green_point.py`, `/tmp/revE2/green/point_f0090.txt`):

| point | V in orig and B | V in C | V in A |
|---|---|---|---|
| (157,117) | 9.3 | 23.1 | 22.5 |
| (184,494) | 9.6 | 21.3 | 21.4 |
| (198,369) | 11.1 | 20.6 | 20.6 |
| (230,634) | 6.7 | 20.9 | 20.5 |

In C both the edge ring mean and the line ring mean rise, by about 1.5x and 3x. D leaves these points unchanged (9.2, 9.7, 10.9, 6.8). On f0090 under A, the structure-tensor trace reaches 6.8 times the original frame maximum (`fields_A.txt`). A clip, which is 1-Lipschitz in RGB, can only do this through the whitening's metric.

**Where the new false answers fall** (`E2_green_where2.py`, `/tmp/revE2/green/where2_A.tsv`). "New" means a false answer in A with no orig answer within 3 px; there are 110.

| session | new false in A | on a clipped pixel (0 px) | within 3 px | clipped share of the frame (median / max) |
|---|---|---|---|---|
| morning | 44 | 20 | 36 | 2.0% / 5.4% |
| noon | 38 | **30** | 32 | **0.02% / 0.36%** |
| afternoon | 28 | 12 | 15 | 0.03% / 0.67% |

- The nearest clipped pixel is usually clipped low in both R and B, and occasionally low in B only. In the morning, 6 lie next to G clipped high (bright pixels, the same mechanism).
- Random points: 8% lie within 3 px of a clipped pixel (35% within 10 px), against 57% for A's false answers (`E2_green_where.py`).
- Under C, 87 new false answers, with the same pattern (noon: 23 of 30 on a clipped pixel).
- Under D, 30 new false answers, none within 3 px of a clipped pixel at noon or in the afternoon. Rounding is a separate, smaller effect.

**By session** (AP/AT/false; `E2_green_where.py`): the extra false answers are mostly at noon (+31), then afternoon (+16) and morning (+7). The morning, which has the most clipping, mainly loses AT mines (44 to 55).

| session | orig | A | C | D |
|---|---|---|---|---|
| morning | 21/44/67 | 25/55/74 | 24/58/73 | 21/44/70 |
| noon | 48/3/18 | 55/2/49 | 51/2/39 | 53/3/20 |
| afternoon | 22/15/53 | 26/14/69 | 27/15/57 | 23/14/61 |

**Per-frame totals do not track the amount of clipping** (`E2_green_where.py`, `E2_green_specks.py`, `/tmp/revE2/green/specks.tsv`):
- Spearman correlation of the per-frame change in false answers (A - B) with the clipped share: rho = -0.09 (p = 0.18).
- With the number of small clipped components: rho = -0.09 (p = 0.17).
- Almost every frame has such specks (212 of 217 frames; noon median 42 per frame, morning 2247). Which ones become answers depends on the competition inside the frame.
- The association is at the level of points, not frames: false answers sit on clipped specks.

**Grey levels per channel** (session medians; A's channels permuted to (B,R,G) of the original):

| session | orig | A |
|---|---|---|
| morning | 256/256/256 | 204/227/187 |
| noon | 223/219/232 | 208/202/175 |
| afternoon | 234/221/228 | 198/211/176 |

## 4. Answer to "we do not have the cause"

- Proposition 1 is true, and verified: B equals orig in answers on 217 frames.
- vis_green is not an invertible affine change, because of the clip and the rounding.
- The clip works on isolated near-black specks. Clipping two channels to 0 turns their luminance contrast into chromatic contrast, which the whitening magnifies 16-23 times, because the frame's colours spread about 45 grey levels in luminance and only 2-3 in chroma. The result is a perfect small ring in V (about 9 nats rising to about 21 nats).
- This accounts for most of the extra answers on no box, above all at noon, where a few hundredths of a percent of the pixels are clipped.
- The same sensitivity of the whitening to chromatic outliers applies to real May frames with saturated or dead pixels. That is a robustness gap of the operator, not only of the test.
- Not established:
  - The cause of the rounding share (D: +13 false, +6 AP). It is plausibly re-quantisation noise that is large next to a chroma std of about 2 grey levels, but I did not test this.
  - The mechanism of the extra misses. C adds 11 AP and 13 AT, mostly in the morning; plausibly competition from the speck candidates in the frame's rank-based laws, but this was not tested.
