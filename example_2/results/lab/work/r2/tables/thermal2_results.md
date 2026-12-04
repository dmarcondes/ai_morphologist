# thermal2: commitments C3 (thermal statistic) and C4 (registration), every part measured separately

Module: `work/r2/stats/thermal2.py` (functions `fields_V1` ... `fields_V7`). `'V'` is taken unchanged from
`operators/final/model.py:statistics` (loaded by path with importlib). Checked: with the lab scalar and the
two-sided contrast, the module's `Th` equals the model's `Th` exactly (max |diff| 0.0 on f0010, f0120, f0200).
Scripts: `work/r2/stats/th2_run_variants.sh` (README commands: build with 3 processes [V1 with 2], fit without prior,
`hyper3.py`, fit with prior, `account.py`), `th2_palette_check.py`, `th2_shift_summary.py`, `th2_shift_oracle.py`
(evaluation only, uses boxes), `th2_collect.py`, `th2_evid.py`, `th2_site_evid.py`, `th2_render_table.py`,
`th2_run_tests.sh`. Reused from the referees (also noted in the headers): `reviews/m_palette_fit.py` (polyline
projection, stratified colour sampling), `reviews/S1_D_run.py` (best_shift / translate mechanics, box-based t*).
Runs: `work/r2/runs/th2_V*_0` (no prior), `th2_V*` (with prior `work/r2/cache/prior_th2_V*_0.pkl`); caches
`work/r2/cache/th2_V*.pkl`; logs `work/r2/tables/th2_log_V*.txt`; account tables `work/r2/tables/account_th2_V*`.
The scope was cut by the coordinator before the rendering tests were complete (section 5).

## 1. The variants

| variant | parts | statistics, groups | what it tests |
|---|---|---|---|
| V0 | none (run `c4_P`, not rebuilt) | V, Th = ℓ(\|disc r − annulus 1.3r..2r\|) + ℓ(ring), lab scalar | the reference |
| V1 | (b) | V, [Th, Tc] one-sided, lab scalar | sign: hot and cold ranked separately, each against its own tail |
| V2 | (a) | V, Th two-sided, palette position t | the scalar alone (per-frame affine map onto one palette curve) |
| V3 | (a)+(b) | V, [Th, Tc] on t | scalar and sign together |
| V4 | (b)+(c) | V, [Th, Tc, Th2, Tc2], lab scalar | extent: disc 2r vs ring 2.6r..4r (cold halo out to 2r) |
| V5 | (b)+(d) | V, [Th, Tc] lab scalar, thermal fields shifted by the two-pass estimate | registration (C4) on the one-sided statistic |
| V6 | (b)+(c)+(d) | V, [Th, Tc, Th2, Tc2] lab scalar, shifted | extent with registration (S's request: C3 with and without C4) |
| V7 | (a)+(b)+(c)+(d) | V, [Th, Tc, Th2, Tc2] on t, shifted | everything |

ℓ = `tail_logp` of the model. Every member of a group is "contrast term + the same ring term at r". Constants and
where they come from: annulus (1.3, 2.0), sigma_t = 2 px (1.9 px per thermal sample), ring half-width, q_tail are all
from `model.PARAMS`; extent factor 2 (the halo reaches 2r in the referee's profiles, REVIEW_S_1 §2.2), so the
surround becomes 1.3·2r .. 2·2r = 2.6r..4r; shift bound 10 px (the commitment; the measured displacement is at most 8 px);
pass-1 places = objects of a visible-only `m3.fit_cand` with posterior ≥ 1/2 (the operator's Bayes threshold), at
least 3 (the referee's minimum); gate = 5 % test against 100 sets of random places (a convention); palette fit: 10
ICP iterations, 20 % trimming, 40 bins × ≤150 colours (the referee's sampling). None was tuned on dev error counts,
and nothing was re-run after the counts were seen.

## 2. Dev results (run3 fit with prior; reference `c4_P`)

| variant | AP / AT / no box | sum | morning | noon | afternoon | at 45 / 90 / 150 no-box (AP/AT) | no-box: unboxed mine / non-mine (dup, unreg) | without prior |
|---|---|---|---|---|---|---|---|---|
| V0 `c4_P` | 135 / 120 / 62 | **317** | 22/92/30 (144) | 80/6/13 (99) | 33/22/19 (74) | 139/137, 119/106, 104/90 | 28 / 27 (2, 5) | 137/121/64 (`c4_A1L2`) |
| V1 (b) | 134 / 132 / 61 | 327 | 20/103/35 (158) | 79/5/11 (95) | 35/24/15 (74) | 142/148, 116/115, 103/101 | 26 / 23 (4, 8) | 136/135/61 |
| V2 (a) | 132 / 136 / 55 | 323 | 21/106/29 (156) | 77/5/12 (94) | 34/25/14 (73) | 138/148, 120/117, 103/104 | 25 / 24 (1, 5) | 133/135/57 |
| V3 (a)+(b) | 137 / 149 / 55 | 341 | 22/120/26 (168) | 78/3/15 (96) | 37/26/14 (77) | 143/156, 117/121, 98/109 | 25 / 22 (1, 7) | 139/149/50 |
| V4 (b)+(c) | 135 / 131 / 60 | 326 | 22/102/32 (156) | 77/6/14 (97) | 36/23/14 (73) | 138/142, 115/112, 104/99 | 27 / 21 (4, 8) | 134/134/63 |
| V5 (b)+(d) | 130 / 125 / 69 | 324 | 20/96/38 (154) | 74/5/11 (90) | 36/24/20 (80) | 148/155, 122/106, 108/94 | 32 / 27 (2, 8) | 130/124/69 |
| V6 (b)+(c)+(d) | 130 / 120 / 71 | **321** | 22/95/38 (155) | 71/5/14 (90) | 37/20/19 (76) | 144/148, 121/111, 105/94 | 33 / 27 (2, 9) | 130/122/72 |
| V7 all | 126 / 130 / 66 | 322 | 22/105/28 (155) | 67/3/19 (89) | 37/22/19 (78) | 137/146, 118/123, 105/102 | 30 / 30 (0, 6) | 127/129/65 |

No variant beats the reference sum (317). The best are V6 (321) and V7 (322). At 45 answers on no box, none
beats 139/137 on AT (the best is V4 with 138/142). Of the answers on no box, 21–33 fall on unboxed physical mines.

### Per-object (account.py, missed / boxed views)

| variant | noon:15 (215, AP metal, cold disc) | morning:12 (112) | morning:10 (110, AT metal) | morning:6 (106, AT plastic) | noon AT metal: noon:7 (207) + noon:17 (217) |
|---|---|---|---|---|---|
| V0 | 26 / 27 | 12 / 15 | 39 / 50 | 22 / 45 | 0/50 + 3/30 = 3 |
| V1 | 26 | 12 | 40 | 25 | 1 + 1 = 2 |
| V2 | 25 | 12 | 39 | 27 | 0 + 2 = 2 |
| V3 | 26 | 12 | 40 | 29 | 0 + 0 = 0 |
| V4 | 23 | 12 | 40 | 25 | 0 + 3 = 3 |
| V5 | 23 | 12 | 40 | 22 | 1 + 1 = 2 |
| V6 | 20 | 12 | 40 | 22 | 0 + 2 = 2 |
| V7 | **16** | 12 | 40 | 29 | 0 + 0 = 0 |

### Thermal evidence of the target object of each box at these sites (`th2_site_evid.py`; fit.pkl, evaluation only)

Median u_T (nats) / number with u_T > 3 / number with posterior ≥ 1/2:

| run | noon:15 (n 27) | morning:12 (15) | morning:10 (50) | morning:6 (45) | noon:7 (50) | noon:17 (30) |
|---|---|---|---|---|---|---|
| V0 | 0.00 / 0 / 1 | 0.00 / 0 / 3 | 0.91 / 15 / 11 | 6.37 / 44 / 23 | 3.87 / 31 / 50 | 3.34 / 15 / 27 |
| V1 | 0.00 / 1 / 1 | 0.87 / 0 / 3 | 0.82 / 7 / 10 | 5.40 / 43 / 20 | 3.08 / 25 / 49 | 4.35 / 20 / 29 |
| V2 | 0.00 / 3 / 2 | 0.00 / 0 / 3 | 1.01 / 12 / 11 | 5.53 / 40 / 18 | 3.77 / 32 / 50 | 7.63 / 20 / 28 |
| V3 | 0.49 / 3 / 1 | 0.91 / 0 / 3 | 0.95 / 9 / 10 | 4.37 / 39 / 16 | 3.12 / 27 / 50 | 7.11 / 24 / 30 |
| V4 | 0.56 / 5 / 4 | 0.55 / 0 / 3 | 0.54 / 7 / 10 | 5.26 / 41 / 20 | 3.25 / 26 / 50 | 3.94 / 18 / 27 |
| V5 | 0.88 / 1 / 4 | 0.36 / 0 / 3 | 0.85 / 7 / 10 | 5.74 / 45 / 23 | 3.62 / 28 / 49 | 4.47 / 20 / 29 |
| V6 | 1.19 / 6 / 7 | 0.20 / 0 / 3 | 0.65 / 7 / 10 | 5.44 / 44 / 23 | 3.53 / 28 / 50 | 4.08 / 19 / 28 |
| V7 | **2.99 / 13 / 11** | 0.65 / 0 / 3 | 0.72 / 7 / 10 | 5.01 / 45 / 16 | 3.63 / 31 / 50 | 6.81 / 24 / 30 |

Thermal group evidence of all targets, per session (median u_T; `th2_evid.py`): V0 morning 7.54 / noon 1.22 /
afternoon 1.86; V1 6.52 / 1.26 / 1.52; V2 6.56 / 1.60 / 1.65; V4 6.64 / 1.19 / 1.62; V5 6.74 / 1.74 / 2.95;
V6 6.73 / 1.64 / 3.07; V7 6.02 / 2.20 / 3.00. The share of non-mine objects with u_T > 3 is 0.019–0.040 everywhere
(V0 0.027 / 0.037 / 0.033).

## 3. (a) Palette position: the check (`work/r2/tables/th2_palette_check.txt`)

- **One curve is enough.** The three session curves agree after a per-channel affine map onto the noon curve: median
  distance 5.4 (morning) and 4.0 (afternoon) display units, 90 % at 7.8 and 6.2, max 20 and 24. With the identity map the
  medians are 32.6 and 21.2. Noon is the reference because it is the least clipped curve and the only one that reaches black.
- **The per-frame fit is as good as the pooled session fit.** This uses the frame's own colours only, 6 numbers.
  Median residual of pixels to the fitted curve: morning 6.0 (pooled session curve on the same pixels: 4.0), noon 13.1
  (9.7), afternoon 6.1 (5.5). At the 90th percentile the two are equal: 12.3/12.0, 35.5/34.7, 15.7/16.0. Noon is large
  for both, because of the hot-tuft mosaic and mixed pixels off the curve.
- **The per-frame t is close to the session t of the test harness.** Correlation median 0.998 / 0.992 / 0.996, minimum
  0.975 (a noon frame). Local slope dt/dt_session in quantile bins is 0.83–1.18 (morning), 0.49–1.67 (noon) and
  0.91–1.24 (afternoon). The fitted gains are stable: R 0.94 / 1.05 / 1.02, B 1.09 / 0.80 / 0.94 per session.
  Between sampled consecutive frames the gain changes by a median of 0.01–0.09.
- **Lab scalar vs the reference.** The lab scalar's slope along the reference curve runs from 0.35 to 2.33 of its mean
  (a factor 6.7), as the referees measured. Position t removes this by construction.
- **Grey inputs.** They are detected by the model's own test, and then t = grey/255 exactly (max |diff| 3e-8 on
  therm_arclen, therm_rank, therm_const).

Verdict: the per-frame fit is reliable on these frames, measured against the pooled curve and the harness t. Caveat:
its hot end (t > 0.9) is set by few pixels per frame and was not checked separately.

## 4. (d) Two-pass registration (C4)

Shifts are in `work/r2/tables/th2_shifts_V{5,6,7}.log`. Box-based t* is computed only for evaluation (`th2_shift_oracle.txt`;
V5 thermal field, frames with ≥ 3 boxes). It reproduces the referee's medians: |t*| 2.2 / 4.5 / 5.4 px.

| session (V5) | frames | < 3 pass-1 places | shift applied | applied \|t\| median (IQR) | median (dy, dx) applied | applied within 2 px of t* | \|t̂ − t*\| median (zero shift) | ungated argmax within 2 px of t* |
|---|---|---|---|---|---|---|---|---|
| morning | 75 | 11 | 30 (40 %) | 3.6 (3.2–4.8) | (2, 0.5) | 21 / 30 | 2.0 (2.2) | 49 / 73 |
| noon | 83 | 9 | 34 (41 %) | 5.9 (5.0–6.4) | (−3, −1.5) | 26 / 34 | 2.2 (4.5) | 49 / 75 |
| afternoon | 59 | 8 | 34 (58 %) | 5.7 (5.0–6.4) | (2, −5) | 32 / 34 | 1.4 (5.4) | 44 / 54 |
| all | 217 | 28 | 98 (45 %) | 5.1 (4.0–6.3) | | 79 / 98 | 2.0 (4.1) | 142 / 202 |

V6 and V7 give the same picture (98 and 99 frames shifted; 82/98 and 76/99 within 2 px of t*). Between consecutive
shifted frames, t changes by a median of 2.8 px (90 %: 8 px). When the shift is applied it is accurate (81 %
within 2 px). The gate is conservative: the ungated argmax is within 2 px in 70 % of frames, yet only 45 % are shifted.
An ungated or looser-gated version was **not** run.

Dev triple without → with registration: (b) V1 134/132/61 (327) → V5 130/125/69 (324); (b)+(c) V4 135/131/60 (326) →
V6 130/120/71 (321). Registration gains 4–5 AP and 7–11 AT (noon AP −3 to −6, afternoon AT −3), and costs +8 to +11
answers on no box. About 6 of those land on unboxed mines (26→32, 27→33).

## 5. Rendering tests (harness, `work/r2/op`, configs `work/r2/cfg/th2_V{0,2,6,7}.json`) — INCOMPLETE

The plan was V0, the two best (V6, V2; V7 is run anyway) and V7, on dev therm_arclen therm_rank therm_gauss therm_sat30
therm_q16 therm_const. The coordinator cut the queue before the end. Only V0 has rows (`tests_th2_V0.md`).

AT missed (AP missed / answers on no box; sum); per session AT missed morning/noon/afternoon below:

| config | dev | therm_arclen | therm_rank | therm_gauss | therm_sat30 | therm_q16 | therm_const |
|---|---|---|---|---|---|---|---|
| V0 | **120** (135 / 62; 317) 92/6/22 | **135** (133 / 58; 326) 105/6/24 | **247** (143 / 45; 435) 213/3/31 | **198** (139 / 57; 394) 168/3/27 | **258** (150 / 39; 447) 222/4/32 | MISSING | MISSING |
| V6 | MISSING (run3 dev: 120) | MISSING | MISSING | MISSING | MISSING | MISSING | MISSING |
| V2 | MISSING (run3 dev: 136) | MISSING | MISSING | MISSING | MISSING | MISSING | MISSING |
| V7 | MISSING (run3 dev: 130) | MISSING | MISSING | MISSING | MISSING | MISSING | MISSING |

The harness dev for V0 reproduces 135/120/62. Over the five renderings measured, V0's AT missed range from 120 to 258. Nearly all of the
spread is in the morning (92 → 222), while noon moves 3–6 and the afternoon 22–32. The adoption criterion (least spread across renderings, sum ≤ 317) cannot be evaluated for any
variant. It also cannot be met on dev, because no variant reaches a sum ≤ 317. To finish:
`bash work/r2/stats/th2_run_tests.sh th2_V6 th2_V2 th2_V7` plus V0 q16/const (about 50–90 min per config at 3 processes on this machine).

## 6. Timing

One process, `work/r2/op` with the config, on a shared machine (load average 11–13):

| config | s/frame (f0030, f0120, f0200, f0030 again) |
|---|---|
| V0 | 5.1, 4.9, 5.3, 5.0 |
| V6 | 15.1 (includes the kernel cache), 8.9, 11.6, 10.5 |
| V7 | 10.9, 8.0, 11.0, 11.2 |

Earlier single-process timings of the field functions alone, under lighter load: default statistics 2.7–3.6 s; V4
4.7–7.8 s; V5 5.0–7.1 s; V7 4.6–13.8 s. On this loaded machine **V6 and V7 exceed the 8 s budget (9–11 s)**. Under
these conditions V0 takes 5 s, against its ~3 s unloaded, so V6/V7 would be roughly 6–7 s unloaded. That figure is an
extrapolation, not a measurement. The cost: `statistics()` computes the model's own Th, which is then discarded
(about 30 % of its time; this is what "take V from statistics" costs). The extent maps need a larger FFT pad (120 px).
The registration runs a visible-only peak table and fit (about 2 s). The palette fit takes about 1–1.5 s.

## 7. What helps, what does not, what hurts

- **(b) one-sided, alone, hurts: 317 → 327.** Morning AT goes from 92 to 103 and morning no-box from 30 to 35. Noon
  improves by 4 and the afternoon is unchanged. The median thermal evidence of morning targets drops (7.5 → 6.5),
  morning:6 (hot plastic AT) loses 3, and morning:10 loses 1. Noon AT metal gains (3 → 2 missed). It does not help
  noon:15 by itself (26).
- **(a) palette position, alone: 317 → 323.** Fewer answers on no box (62 → 55) and noon −5, but morning AT +14
  (morning:6: 22 → 27). This repeats the referee's arc-length finding: hot morning plastic profits from the lab scalar's
  stretched hot end. **(a)+(b) is the worst variant (341, morning AT 120).**
- **(c) extent: neutral on the sum (V1 327 → V4 326; V5 324 → V6 321), but it targets the right object.** noon:15 goes
  26 → 23 (V4) and 23 → 20 (V6). The median u_T of the noon:15 boxes goes from 0 to 0.6–1.2.
- **(d) registration helps AP and AT and costs answers on no box (−3 to −5 on the sum).** The gain is in noon AP and
  afternoon AT, as S predicted, and target evidence in the afternoon roughly doubles (1.5 → 3.0). It is a precondition
  for (c), which is useful only with it (V6).
- **All together (V7: 322, AP 126 is the lowest of all runs).** noon:15 goes 26 → 16, with 13 of its 27 boxes at
  u_T > 3 (V0: 0). Noon reaches 88 (V0 99). This is the cold metal case the commitment was about. But morning AT is
  105 (+13), and noon no-box is 19 (+6).
- **Sessions.** Every variant **hurts the morning** (144 → 153–168). Every variant except V3 helps noon (99 → 89–97).
  The afternoon is neutral to slightly worse (74 → 73–80). The morning loss comes mainly from the hot AT plastic
  (morning:6) and from extra morning answers on no box with registration (30 → 38).
- **Recommendation.** No variant clears the bar on dev (sum ≤ 317), so none should replace V0 on this evidence.
  Two parts are worth carrying forward: extent with registration (V6: 321, AT 120 as V0, AP −5) and palette position
  inside the full set (V7, for noon cold metal). The morning loss of the one-sided reading is the problem to solve
  next. The rendering tests that should decide between V0, V6 and V7 are still to be run.

## 8. Caveats

- The rendering tests are incomplete (section 5). The criterion of the commitment has not been evaluated.
- Single runs; differences of 3–6 in a sum of about 320 are within the frame-to-frame noise of these fits. Compare
  the no-prior and with-prior fits of a variant, which differ by 1–5 on the sum.
- The registration gate (5 %, 100 null sets) and the pass-1 rule (posterior ≥ 1/2, ≥ 3 places) were fixed a priori.
  Twenty-eight frames have fewer than 3 visible places and are never shifted. A looser gate would shift more frames
  correctly (ungated argmax is within 2 px in 70 % of frames) but was not measured.
- Th2/Tc2 reuse the ring term at r. The extent factor 2 comes from the referee's profiles of noon AP metal; it is not
  derived for other classes.
- The palette reference is a curve fitted on dev frames (`palette_curves.npz`). The per-frame fit uses only the frame's
  colours. Its hot end is weakly determined (few hot pixels per frame) and was not checked separately.
- Per-site thermal evidence (section 2) reads the target object of each box, which is evaluation-only bookkeeping.
- Timing was measured on a heavily shared machine (section 6). V6 and V7 exceed 8 s there.
- V1's build used 2 processes instead of 3 (the palette check was running). Results do not depend on the number of processes.
