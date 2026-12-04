# E1r: check of P's session-layout claims (REVIEW_P_1 l.83; RESPONSE_1 §2.2)

How I ran it: P's scripts were run unchanged from `reviews/`, in order: `P1_map_s1_pairs.py` (95 s, 11 workers, max RSS about 1.2 GB in total), `s1_build`, `s1_stats`, `s1_visibility`, `s2_geom`, `s3_value`, `s4_scale`, `s5_tables`. All exited with 0. The only change to the environment was creating `/tmp/revP/map/`, which the scripts write to. My own analysis is `reviews/E1r_layout_check.py`. Its raw output is `/tmp/revE_r/E1r_layout_check.txt`, its figures are `/tmp/revE_r/site16.png` and `site5.png`, and the logs of P's stages are in `/tmp/revE_r/*.log`.

The rebuild reproduces P's numbers:
- 185 of 217 frames register (68 morning, 70 noon, 47 afternoon).
- Median residual per box is 1.71 px.
- The visibility table matches P §1.3 cell for cell (morning AP 0/61, 2/82, 16/63, 11/17).
- 842 site-in-frame cases have no box.
- The site indices match P's text (site 16 is AP metal, site 5 is AT plastic).

## 1. The claims

| claim | result |
|---|---|
| (a) 22 of 41 false answers in registered frames are on a physical mine that has no box in that frame | **Confirmed.** `value.txt`: 45 false answers in total, 41 in registered frames, 23 within 0.5 AT of the nearest projected site, and for 22 of those the site is unboxed in that frame. By session: morning 16 of 22, noon 3 of 7, afternoon 3 of 12. |
| (b) morning site 16 (small AP metal) is boxed in 4 of the 49 frames that show it, and gives six false answers (f0006, f0026, f0032, f0058, f0071, f0072; score up to 11) | **Confirmed, except "4 of 49" mixes two definitions.** Site 16 has 4 boxes, all `ap_metal`. Its centre is inside 54 registered frames, and it is boxed in 4 of them. It is at least 0.5 AT inside the border in 49 frames, but it is boxed in only 1 of those (f0016). The other three boxed views (f0001, f0002, f0073) are cut by the frame edge. So it is "4 of 54", or "1 of 49". The six frames and the maximum score (11.25, f0071) are correct. |
| (c) morning site 5 is an AT mine with no box in f0066–f0070, answered in four of them | **Confirmed, with one precision.** Site 5 is `at_plastic` in all 44 of its boxes. In f0066–f0070 it is unboxed in four frames (f0066, f0067, f0068, f0070), and the operator answers it in all four. In f0069 it is boxed, and the operator finds it there. |

The 22 answers fall on these sites:

| session | site | answers |
|---|---|---|
| morning | 16 | 6 |
| morning | 5 | 4 |
| morning | 18 | 3 |
| morning | 22 | 2 |
| noon | 20 | 2 |
| morning | 9 | 1 |
| noon | 15 | 1 |
| afternoon | 20 | 1 |
| afternoon | 5 | 1 |
| afternoon | 17 | 1 |

- 16 of the 22 are on AP-metal sites, 5 on AT-plastic sites and 1 on an AP-plastic site.
- The distance from the answer to the predicted site is 0.03–0.31 AT.
- The answers on morning site 9 (0.31 AT) and noon site 20 rest on a site with only 2 boxes; these are the weakest cases.

## 2. Site 16 and site 5 in detail

Morning site 16 has `ap_metal` boxes in 4 frames; its mean size relative to the frame's AT size is 0.41.

| boxed frame | box | class | box px | frame medAT px | box→site residual px | frame median residual px | operator found it |
|---|---|---|---|---|---|---|---|
| f0001 | 3 | ap_metal | 18.5 | 42.4 | 5.05 | 5.02 | yes |
| f0002 | 3 | ap_metal | 12.3 | 38.5 | 3.82 | 6.73 | yes |
| f0016 | 2 | ap_metal | 11.0 | 23.7 | 2.60 | 1.60 | no |
| f0073 | 1 | ap_metal | 17.3 | 42.8 | 6.24 | 4.24 | yes |

| false answer | (y,x) | score | dist to predicted site px | dist AT | frame medAT px | frame median residual px (AT) |
|---|---|---|---|---|---|---|
| f0006 | (55,49) | 4.36 | 4.52 | 0.107 | 42.2 | 3.49 (0.083) |
| f0026 | (112,45) | 1.52 | 4.22 | 0.197 | 21.5 | 3.15 (0.146) |
| f0032 | (43,276) | 4.14 | 4.54 | 0.175 | 26.0 | 3.15 (0.121) |
| f0058 | (478,258) | 0.89 | 2.47 | 0.095 | 26.0 | 1.51 (0.058) |
| f0071 | (354,102) | 11.25 | 8.21 | 0.179 | 46.0 | 3.43 (0.075) |
| f0072 | (79,42) | 2.58 | 1.98 | 0.047 | 41.9 | 3.01 (0.072) |

Distances are 0.4–2.4 times the frame's median residual, and all are under 0.2 AT. The tolerance is 0.5 AT.

Site 16 by scale, counting the 54 frames whose centre is inside:

| frame medAT | frames | boxed | unboxed, answered | unboxed, not answered |
|---|---|---|---|---|
| ≥ 30 px | 7 | 3 (all at the frame edge) | 3 (f0006, f0071, f0072) | 1 (f0008) |
| 22–30 px | 17 | 1 | 2 | 14 |
| < 22 px | 30 | 0 | 1 | 29 |

At the largest scale the site is therefore unboxed and answered as often as it is boxed.

Morning site 5 has `at_plastic` boxes in 44 frames, with medAT from 12.4 to 27.7 px. All 44 box residuals are between 0.4 and 5.5 px, and the operator finds the site in 43 of the 44 (the exception is f0051). Its frames around f0066–f0070:

| frame | site 5 in view | boxed | nearest operator answer: dist px (AT), score | frame medAT | frame median residual px |
|---|---|---|---|---|---|
| f0065 | yes | yes | 1.2 (0.06), 11.62, on box | 20.4 | 1.28 |
| f0066 | yes | **no** | 1.7 (0.11), 7.14, no box | 15.0 | 1.19 |
| f0067 | yes | **no** | 2.4 (0.15), 5.78, no box | 16.0 | 1.42 |
| f0068 | yes | **no** | 0.9 (0.06), 5.38, no box | 15.4 | 1.53 |
| f0069 | yes | yes | 2.4 (0.17), 7.21, on box | 14.5 | 1.25 |
| f0070 | yes | **no** | 0.9 (0.06), 4.71, no box | 16.0 | 0.54 |

Site 5 is also unboxed in f0008, where the operator does not answer it.

**What the image sheets show:**
- **`site16.png`:** every view has the same object, a small dark disc in RGB with a compact, saturated hot blob in LWIR. This holds for the four boxed views and for the six answered views (f0006, f0071 and f0072 are as clear as f0016). The answers sit on the blob.
- **`site5.png`:** the six boxed views span medAT 12–28 px. They and the four unboxed views (f0066–f0070) all show the same dark round body at the edge of a straw–shadow patch, with a large hot blob in LWIR. The unboxed views look no different from the boxed ones at the same height (f0052, f0049).
- Neither object looks like a marker. Each is a body that is boxed elsewhere with a consistent class.

## 3. Chance check (P's rule: nearest projected site within 0.5 medAT, and that site unboxed in the frame)

Null 1: 200 points per frame, uniform over the frame, in the 35 registered frames that have false answers, using P's maps (seed 12345).

| session | frames | false answers | observed on an unboxed site | fraction of random points satisfying the rule (≥20 px from any box) | expected by chance | same with ≥2 px (the match margin) |
|---|---|---|---|---|---|---|
| morning | 18 | 22 | 16 | 0.007 | 0.2 | 0.010 → 0.2 |
| noon | 7 | 7 | 3 | 0.000 | 0.0 | 0.006 → 0.0 |
| afternoon | 10 | 12 | 3 | 0.000 | 0.0 | 0.002 → 0.0 |
| all | 35 | 41 | **22** | 0.004 (answer-weighted 0.005) | **0.2** | 0.007 → 0.3 |

Null 2 is harder: the operator's own candidates that fell below its threshold and are on no box (outside box + 2 px). These are "mine-like" places the operator nearly answered.

| score band | candidates | fraction satisfying the rule | expected among the 41 |
|---|---|---|---|
| [−2, 0) | 195 | 0.179 | 7.4 |
| [−5, −2) | 7,685 | 0.025 | 1.0 |
| all < 0 | 125,218 | 0.007 | 0.3 |

Conclusion: geometric chance under P's tolerance accounts for about 0.2–0.3 of the 22. Even the operator's near-threshold off-box candidates land on an unboxed site only 18% of the time, against 54% (22 of 41) for its answers. The coincidence is not produced by the tolerance.

## 4. Mine sites in view per registered frame (addition)

Size of the session layouts:

| session | sites | boxed in ≥ 2 frames | boxed in ≥ 3 frames | singletons | registered frames |
|---|---|---|---|---|---|
| morning | 24 | 19 | 18 | 5 | 68 of 75 |
| noon | 21 | 20 | 18 | 1 | 70 of 83 |
| afternoon | 21 | 19 | 19 | 2 | 47 of 59 |

Sites whose predicted centre is inside the frame, boxed or not, counting all sites including singletons:

| session | frames | median | p99 | max | frames > 16 | frames > 21 | most sites in view |
|---|---|---|---|---|---|---|---|
| morning | 68 | 16 | 24 | 24 | 34 | 20 | f0038, f0045, f0046, f0047, f0048 (all 24) |
| noon | 70 | 11 | 21 | 21 | 12 | 0 | f0136, f0138, f0145, f0149, f0151 (21) |
| afternoon | 47 | 11 | 21 | 21 | 9 | 0 | f0187, f0190, f0206, f0209, f0211 (21) |
| all | 185 | 12 | 24 | 24 | 55 | 20 | |

- **With the stricter rule (at least 0.5 AT inside the border):** the medians are 16, 10 and 10, and morning has 18 frames with more than 21 sites.
- **Counting only sites boxed in ≥ 2 frames:** the maxima are 19, 20 and 19, nothing exceeds 21, and 24, 11 and 8 frames exceed 16.
- **Maximum number of boxes in any frame:** 16. In 55 registered frames the layout puts more mine sites in view than any frame ever has boxes. In 20 morning frames the whole morning layout (24 sites) is in view.

## Short conclusions

1. Claims (a) to (c) reproduce exactly from P's unchanged scripts. Two wordings need fixing:
   - Site 16 is "boxed in 4 of the 54 frames whose centre it falls in" (or 1 of 49 with the 0.5 AT margin).
   - Site 5 is unboxed in four of f0066–f0070; f0069 is boxed.
2. The registration is tight where it matters. The answers lie 0.05–0.2 AT from the predicted site, which is comparable to the frame's own residual. Neither the uniform null nor the near-threshold-candidate null comes close to explaining 22 hits.
3. The image sheets show that the answered objects are the same bodies that are boxed elsewhere with a consistent class. Site 16 is boxed as AP metal only at large scale (three times out of seven), and is unboxed and answered at the same scale. That fits P's "annotator threshold" reading rather than a ground marker, though by the count of `PROBLEM.md` these answers are still errors.
