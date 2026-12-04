# thermal3: commitment R7 (the thermal sensor), three steps, each measured

Module: `work/r3/stats/thermal3.py` (`cand_reg`, `cand_wc`, `cand_pal`; plus the diagnostic `cand_wcs`, §5).
Evaluation scripts, all under `work/r3/stats/`: `th3_shift_eval.py` (registration against the boxes, evaluation only),
`th3_report.py` (session triples with paired sd, fitted q, zero readings, site rows), `th3_pairs.py` (paired
differences between R7 runs), `th3_render.py` (thermal renderings), `th3_timing.py`, and `q3.py` (runs `quick.py` with
`lab.run` limited to 3 processes). Every number below is in one of these files under `work/r3/tables/`:
`th3_shift_accuracy.txt`, `th3_quick.txt`, `cmp_ref3__th_*.txt`, `th3_report.txt`, `th3_pairs.txt`, `sites_th_*.tsv`,
`chain_th_*.txt`, `calib_th_*.txt`, `tailshape_th_*.txt`, `th3_render.txt`, `th3_timing.txt`.

Caches (`lab.py build`, 3 processes): `th_reg`, `th_wc`, `th_pal`, `th_wcs`. Runs (`quick.py` with the README reference
flags `place="visible" obj_group="L" obj_nlaw=null obj_deconv=1` and `tail_shape`, see §1): `th_reg`; `th_wc`
(exclusive states) and `th_wc_alt` (alternatives in one state), both on cache `th_wc`; `th_pal`, `th_pal_alt`; the
diagnostic `th_wcs`, `th_wcs_alt`. A difference inside two paired sd is called "indistinguishable".

## 1. Definitions, and where each constant comes from

**(a) Ungated registration (`cand_reg`).**
- *Pass 1.* Peak table of the field 'V' alone, then `M.infer` with sensors `[[["V"]]]`, object_level "max",
  spacing_mode "none", prior_a ((9.06, 107.24),), prior_q ((8.95, 1.02),), q_mono (False,). These are the round-2
  visible priors of `model.PARAMS`.
- *Answered objects.* An object is answered if its log-odds is ≥ 0 (the operator's Bayes threshold). With fewer than 3
  answered objects, t = 0 (3 is the referee's minimum, `reviews/S1_D_run.py`).
- *Shift.* t = argmax over the integer grid |t| ≤ 10 px of E(t), where E(t) is the sum over the answered objects of the
  maximum of the delivered Th over the radii of the object's band, read at (object + t). The bound of 10 px is the
  commitment's; the observed displacement is ≤ 8 px. Positions outside the frame count 0. Ties go to the smallest |t|.
- *No gate.* The thermal fields are always replaced by out(x) = F(x + t) (edge padding, `thermal2.translate`) before
  `peak_table`.
- *Same shift in every step.* (b) and (c) use the same t, estimated on the delivered Th. So the three steps differ by
  one thing each.

**(b) Two thermal states (`cand_wc`).**
- *Contrasts and ring term.* k1 = mean of τ on the disc r − mean on the annulus (1.3r, 2r] (`PARAMS['annulus']`).
  k2 = disc 2r − ring (2.6r, 4r] (extent factor 2: the cold halo reaches 2r in the referee's profiles, REVIEW_S_1 §2.2,
  as in round 2 part (c)). ring = `tail_logp` of the delivered axial ring alignment of the thermal gradient, with
  `sigma_t`, `ring_hw_t` and `w_cap` from PARAMS. ℓ = `M.tail_logp(·, *q_tail)` per radius.
- *Warm state:* Tw = ℓ((k1)+) + ring.
- *Cold state:* Tc = ℓ(max(ℓ((−k1)+), ℓ((−k2)+))) + ring. The outer ℓ re-expresses the larger of the two cold readings
  per radius, so that it is commensurable with the other fields.
- *Runs.* `sensors=[[["V"]],[["Tw"],["Tc"]]]` (exclusive states; likelihood ratio (1 − q_w − q_c) + q_w LR_w + q_c LR_c)
  and `[[["V"]],[["Tw","Tc"]]]` (the round-2 form).

**(c) Palette position (`cand_pal`).** As (b), with τ replaced by the palette position t of `thermal2.palette_position`,
copied without change: a per-frame affine fit onto the noon curve of `work/r2/tests/palette_curves.npz`, 10 ICP
iterations, 20% trimming, 40 bins × ≤ 150 colours; a grey frame gives t = grey/255. The contrast and ring terms are
both computed on t.

**Dev-estimated constants.** The priors of a and q per state, c, the object priors and the spacing laws are estimated
by `chain.py` stage A–D on each cache, as for ref3.

**Tail shapes.**
- V and Th use the reference values `{"V":[1.01,1.03,1.04,1.10],"Th":[1.11,1.07,1.02,1.08]}`. Re-estimated on `th_reg`,
  the labelled Th shape is 1.11/1.08/1.02/1.09, the same.
- Tw and Tc use the labelled (non-mine, uncensored) shapes of `tailshape.py`, the procedure behind the reference
  values: th_wc Tw 1.11/1.10/1.05/1.08, Tc 1.08/1.05/1.04/1.08; th_pal Tw 1.06/1.10/1.08/1.10, Tc 1.06/1.08/1.06/1.09;
  th_wcs Tw 1.10/1.12/1.07/1.13, Tc 1.07/1.08/1.09/1.10.

**No constant was tuned on error counts.** Nothing was re-run after the counts were seen, except the diagnostic of §5.
That diagnostic was built after (b) failed, to test an explanation. It is labelled as such and is not proposed.

## 2. (a) Registration accuracy (`th3_shift_accuracy.txt`)

Truth: the box-based t* of the referee's logic (`th2_shift_oracle.py`), frames with ≥ 3 boxes. Two versions of the
truth agree within 2 px in 200 of 202 frames: round 2's (one-sided field) and one recomputed on the delivered Th. The
table uses the delivered-Th truth; the round-2 truth gives 48/49/46 within 2 px instead of 48/50/45.

| session | frames | \|t*\| median (IQR), = error of no shift | estimate within 2 px of t* | \|t̂ − t*\| median | within 2 px, frames with ≥ 3 answered |
|---|---|---|---|---|---|
| morning | 73 | 2.2 (1.4–4.1) | 48 (66%) | 1.4 | 47/65 |
| noon | 75 | 4.5 (3.0–6.0) | 50 (67%) | 1.4 | 50/74 |
| afternoon | 54 | 5.1 (3.6–7.1) | 45 (83%) | 1.0 | 45/51 |
| all | 202 | 4.0 (2.2–5.7) | 143 (71%) | 1.4 | 142/190 |

- 26 of 217 frames have fewer than 3 answered visible objects (t = 0). t = 0 is estimated in 34 frames.
- Median estimated shift (dy, dx): morning (0, 0), noon (−1, 0), afternoon (1, −4).
- The ungated estimate reproduces round 2's "ungated argmax" (142/202). It is now applied in every frame (round 2's gate
  applied it in 45%).

**Zero readings, before → after** (`th3_report.txt` A). Candidates inside boxes (±6 px, as in M's `m2_facts.py`),
registered frames; share whose level-2 evidence of the other sensor is exactly 0:

| | V peaks, thermal 0, band 0 | band 1 | thermal peaks, visible 0, band 0 | band 1 |
|---|---|---|---|---|
| ref3 | 0.82 | 0.65 | 0.92 | 0.72 |
| th_reg | 0.79 | 0.63 | 0.89 | 0.70 |
| th_wc / th_wc_alt (V peaks: both states 0) | 0.66 | 0.48 | 0.91 | 0.71 |
| th_wcs | 0.55 | 0.37 | 0.92 | 0.75 |

The referee's 57–92% is reproduced: 65–92% here, on the repaired layout. Registration lowers it by only 2–3 points.
So most of the zeros are not the window. A reading is 0 when it lies below the smallest of the ≤ 400 peaks of that
statistic's list in the band (`apply_law`). The one-sided fields lower the V-peak zeros because they add a second list.

## 3. Runs (`th3_quick.txt`, `cmp_ref3__*.txt`, `th3_report.txt` B, `th3_pairs.txt`)

| run | sensors only | final AP/AT/no box | morning | noon | afternoon | misses at 138 (AP/AT) | final − ref3, sum ± sd | at 138 − ref3 ± sd |
|---|---|---|---|---|---|---|---|---|
| ref3 | 108/101/112 | 93/64/141 | 19/48/61 | 53/2/26 | 21/14/54 | 157 | | |
| th_reg (a) | 112/93/117 | 90/60/153 | 20/46/68 | 51/2/28 | 19/12/57 | 155 (94/61) | +5 ± 11.7 | −2.2 ± 9.4 |
| th_wc (b, exclusive) | 161/162/60 | 134/111/102 | 20/74/66 | 67/9/10 | 47/28/26 | 221 (122/99) | +49 ± 21.3 | **+63.5 ± 17.6** |
| th_wc_alt (b, one state) | 111/106/125 | 84/71/160 | 17/56/78 | 48/3/27 | 19/12/55 | 164 (89/75) | +17 ± 16.4 | +5.6 ± 9.9 |
| th_pal (c, exclusive) | 177/187/49 | 147/138/68 | 21/105/38 | 72/5/8 | 54/28/22 | 218 (113/105) | +55 ± 20.6 | **+64.2 ± 15.0** |
| th_pal_alt (c, one state) | 113/131/96 | 91/86/126 | 16/69/58 | 52/3/22 | 23/14/46 | 159 (82/77) | +5 ± 13.0 | +5.0 ± 7.7 |
| th_wcs (§5, exclusive) | 121/114/117 | 90/71/168 | 18/54/96 | 48/2/29 | 24/15/43 | 189 (105/84) | +31 ± 18.5 | **+29.0 ± 12.8** |
| th_wcs_alt (§5, one state) | 118/116/112 | 94/77/156 | 19/58/86 | 54/3/25 | 21/16/45 | 182 (101/81) | +29 ± 16.2 | **+27.9 ± 13.0** |

Per-session paired differences (sum; AT), against ref3 unless marked:

| run | morning sum | morning AT | noon sum | afternoon sum |
|---|---|---|---|---|
| th_reg | +6 ± 7.8 | −2 ± 5.6 | +0 ± 6.0 | −1 ± 6.1 |
| th_wc | +32 ± 13.2 | +26 ± 15.7 | +5 ± 9.7 | +12 ± 13.9 |
| th_wc_alt | +23 ± 13.8 | +8 ± 5.5 | −3 ± 5.0 | −3 ± 7.3 |
| th_pal | +36 ± 10.1 | **+57 ± 15.1** | +4 ± 8.1 | +15 ± 15.9 |
| th_pal_alt | +15 ± 6.2 | **+21 ± 7.4** | −4 ± 5.7 | −6 ± 9.6 |
| th_wc vs th_reg | +26 ± 13.3 | +28 ± 16.6 | +5 ± 9.8 | +13 ± 8.1 |
| th_wc_alt vs th_reg | +17 ± 14.8 | +10 ± 6.5 | −3 ± 2.9 | −2 ± 5.0 |
| th_wc vs th_wc_alt (form only) | +9 ± 13.8 | +18 ± 10.8 | +8 ± 11.0 | +15 ± 9.9 |

The th_wc vs th_wc_alt comparison is distinguishable overall: AP +50 ± 7.0, AT +40 ± 14.3, at 138 +57.9 ± 14.7.

- **(a) th_reg is indistinguishable from ref3** everywhere: at the threshold (+5 ± 11.7), at 138 (−2.2 ± 9.4) and in
  every session. Its direction is −3 AP and −4 AT for +12 answers on no box, as in round 2.
- **(b) as two exclusive states it fails clearly**: +63.5 ± 17.6 misses at 138, AP +44 ± 5.8 and AT +51 ± 19.3 against
  th_reg. Cause (§4): the cold state is not empty. The same fields as alternatives in one state are indistinguishable
  from ref3 and from th_reg (at 138: +5.6 ± 9.9; vs th_reg +5.8 ± 9.4). Morning AT goes 48 → 56 (+8 ± 5.5,
  indistinguishable, but in the direction the rule forbids).

## 4. Per-site evidence and the fitted cold q (`th3_report.txt` C, D; `sites_*.tsv`)

Missed views / boxed views; median evidence per state at the box's best object (V; thermal state(s)); median final
log-odds.

| site | ref3 | th_reg | th_wc (V; Tw, Tc) | th_wc_alt | th_pal | th_pal_alt | th_wcs |
|---|---|---|---|---|---|---|---|
| 215 noon:15 AP metal (27) | **15**, Th 0.00, L −0.13 | 17, 0.00, −0.35 | 21, Tw 0.00 Tc 2.07, −0.79 | **12**, 1.09, +0.11 | 19, 0.00/2.16, −0.37 | 16, 1.45, −0.05 | 15, 0.00/1.61, −0.12 |
| 110 morning:10 AT metal (50) | 28, 0.83 | 30, 1.05 | 36, 1.50/0.66 | 32, 0.94 | 41, 1.51/0.66 | 33, 1.03 | 35, 1.53/0.00 |
| 106 morning:6 AT plastic, displaced hot blob (45) | 10, 6.82, L 1.51 | **7**, 7.19, 2.62 | 10, 6.79/2.99, 1.22 | 8, 6.28, 2.41 | 20, 5.79/2.54, 0.06 | 15, 5.29, 0.34 | 7, 7.41/0.00, 1.63 |
| 112 morning:12 AP plastic (15) | 11 | 10 | 11 | 9 | 12 | 9 | 10 |
| 314 afternoon:14 AP plastic (29) | 6, 3.45 | **4**, 4.65 | 5, 4.20/3.51 | 5, 4.38 | 5, 4.18/2.48 | 6, 3.70 | 4, 4.33/0.44 |
| morning AT plastic, 10 sites (465 views) | 15 | 12 | 29 | 17 | 48 | 27 | 14 |
| all morning AT, 12 sites (563 views) | 46 | 44 | 72 | 54 | 102 | 66 | 52 |

**noon:15.** The reference is evidence 0.0 with 15 of 27 views missed.
- Registration alone does not help: 17 missed, the thermal evidence stays 0.00.
- The cold reading appears at 1.6–2.2 nats with the extent term. Only the one-state form turns it into recovered views:
  th_wc_alt has 12 missed (−3), th_pal_alt 16.
- In the exclusive form noon:15 loses views (21), because every candidate of the frame pays for the empty silent share
  (below).

**Fitted q of the cold state** (median over the session's frames of `par['q'][:, 2]`, bands 0..3; never at the clip 0.02):

| run | morning | noon | afternoon | its prior (chain stage A) |
|---|---|---|---|---|
| th_wc | 0.36 0.35 0.33 0.38 | 0.47 0.47 0.50 0.50 | 0.46 0.45 0.43 0.44 | Beta(2.53, 2.20), mean 0.56 |
| th_pal | 0.35 0.35 0.32 0.39 | 0.46 0.46 0.48 0.50 | 0.43 0.42 0.41 0.42 | Beta(2.54, 2.25) |
| th_wcs (§5) | 0.085 0.085 0.094 0.101 | 0.079 0.080 0.123 0.178 | 0.089 0.096 0.104 0.104 | Beta(1.23, 3.16), mean 0.10 |

The cold q of th_wc is not near nil in the morning or the afternoon. The reason is in the statistic, not the mixture.
- *The ring term is shared.* It is axial (cos 2(θ − φ)), so it is the same for a warm and a cold body, and it sits in
  both states. Every rimmed warm mine therefore also "shows" cold: Tc at the morning AT plastics is 2.4–8.2 nats
  (morning:0 8.18, morning:1 8.16).
- *The silent share is squeezed out.* The warm q is 0.50–0.67 and q_w + q_c reaches 0.89 (morning) to 0.98 (noon), so
  the silent share 1 − q_w − q_c is 0.02–0.11. Every mine candidate whose thermal readings are both 0 then pays
  ln(1/0.02..0.11) ≈ 2.2–3.9 nats. That is 48–66% of the V peaks in boxes in bands 0–1 (§2).
- *Prior and candidates per mine.* The chain's stage A estimates each state's prior as an independent zero-inflated law
  at the sites, which gives q_w ≈ 0.58 and q_c ≈ 0.56 (sum 1.13). The number of candidates per mine rises from 3.28
  (ref3) to 5.60, which weighs the priors less.
- *The effect.* AP goes from 90 to 134, from mines the visible image had answered.

**(c) The referee's argument on the palette position** (with and without it, `th3_pairs.txt`):
- *Morning AT, one-state form:* th_wc_alt 56 → th_pal_alt 69, **+13 ± 5.1, distinguishable**. Morning answers on no
  box −20 ± 10.4, AP −1.
- *Morning AT, exclusive form:* th_wc 74 → th_pal 105, +31 ± 15.7 (indistinguishable only through its wide sd).
- *The loss is the hot plastic bodies.* Missed views of the ten morning AT plastic sites go 17 → 27 (one state) and
  29 → 48 (exclusive).
- *morning:6.* Missed views 8 → 15, warm evidence 6.28 → 5.29, final log-odds 2.41 → 0.34.
- *Other hot plastics.* The warm evidence falls too: morning:8 8.50 → 6.29 (missed 2 → 6), morning:1 14.40 → 12.52,
  morning:2 7.62 → 6.96, morning:9 8.21 → 7.41.
- *What it buys.* Fewer answers on no box (−34 ± 13.1 overall), no change at 138 (−0.6 ± 7.3).

This is what the argument predicts: on τ the hot end of the palette is stretched, and the warm plastic bodies gain
from it. Here it is measured with the one-sided warm state and the registration in place.

## 5. Diagnostic (not part of the letter; built after (b) failed): states with a signed ring term

`cand_wcs` gives each state a ring term of its own sign:
- A_s(x, r) = mean over the ring of w(y) (g(y)/|g(y)|)·(y − x)/|y − x|, with w the delivered gradient surprise.
  A_s > 0 means the temperature rises outward (cold body).
- Tw_s = ℓ((k1)+) + ℓ((−A_s)+); Tc_s = (cold contrast as in (b)) + ℓ((A_s)+). Same shift, same constants.

What it shows:
- *The explanation holds.* Tc at the morning AT plastics is now 0.00 at every site. The cold prior estimated at the
  sites becomes Beta(1.23, 3.16), mean 0.10, and the fitted cold q is 0.08–0.10 in the morning and afternoon, rising to
  0.12–0.18 in the large noon bands.
- *Morning AT stays near the reference:* 54 (+6 ± 4.0 vs ref3). noon:15 is unchanged (15 missed, cold evidence 1.61).
- *But the signed ring is a weaker statistic.* Morning answers on no box rise +35 ± 15.0, and misses at 138 are 189:
  +29.0 ± 12.8 vs ref3, distinguishable. The one-state form is no better (182, +27.9 ± 13.0).

So exclusive states need exclusive statistics, and the signed rim built here costs more than it saves. Not proposed.

## 6. Thermal renderings (`th3_render.txt`; every third dev frame, 73 frames; dev configuration fixed, nothing re-estimated)

Both renderings were done (therm_arclen and therm_gauss), for base/ref3, th_reg and th_wc (both forms).

| config | dev subset | therm_arclen | therm_gauss |
|---|---|---|---|
| ref3 | 30/21/43 (morning AT 16) | 33/26/40 (21) | 33/49/35 (42) |
| th_reg | 34/18/46 (13) | 30/23/40 (18) | 34/47/37 (40) |
| th_wc | 46/38/28 (25) | 50/51/20 (37) | 56/78/18 (59) |
| th_wc_alt | 30/20/50 (16) | 29/29/40 (24) | 35/57/34 (50) |

Paired against ref3 on the same rendering:
- th_reg: sum −6 ± 6.3 (arclen) and +1 ± 5.8 (gauss), morning AT −3 and −2: indistinguishable. Registration keeps
  its small gain under both renderings.
- th_wc: AT +25 ± 8.3 and +29 ± 6.9.
- th_wc_alt: morning AT +3 ± 3.7 (arclen) and **+8 ± 3.8 (gauss, distinguishable)**. The one-sided warm statistic
  loses more under the rank-Gaussian rendering than the two-sided one does.

## 7. Timing (`th3_timing.txt`; one process, load average 22–24, seconds per frame on f0030, f0120, f0200)

| step | added s/frame |
|---|---|
| delivered candidates (statistics + peak table) | 4.4–5.4 (the base) |
| (a) registration: pass-1 visible inference + shift search + translate | +0.6–0.9 (cand_reg total 4.9–6.8) |
| (b) Tw, Tc fields (FFT pad 120 px for the 4r ring; a second ring term) | +3.2–4.5, peak table +0.4–1.0 (cand_wc total 9.4–11.3) |
| (c) palette position | +0.5–1.5 on top of (b) (cand_pal total 11.0–13.4) |
| §5 signed states | 3.8–5.8 in place of (b)'s 3.2–4.5 |

cand_wc still computes the delivered Th, which it uses only to estimate the shift. That part was not timed
separately.

## 8. What a self-contained implementation of the adopted candidates would need

Only (a) is a candidate. It is indistinguishable from ref3 on dev (at the threshold and at 138), in every session and
under both renderings, it states the model (one offset per frame), and it costs < 1 s per frame. Neither (b) nor (c)
should be adopted:
- (b) exclusive: +63.5 ± 17.6 misses at 138, a distinguishable failure.
- (b) one state: indistinguishable, +3 views of noon:15, but morning AT +8 on dev and +8 ± 3.8 under therm_gauss.
- (c): morning AT +13 ± 5.1 over (b).

For (a), the operator would need:
1. **Two inferences per frame.** A visible-only candidate table and inference, with the sensors, priors and switches
   of §1(a) (the round-2 visible priors (9.06, 107.24), (8.95, 1.02); object_level "max"; no spacing law), before the
   thermal peaks are taken.
2. **The shift search.** Band maxima of Th, the sum over answered objects, the integer grid |t| ≤ 10 with ties to the
   smallest |t|, the minimum of 3 answered objects, and edge-padded translation of every thermal field. Constants:
   10 px and 3, plus the Bayes threshold 0.
3. **Th translated before `peak_table`.** The peak table, the lists and all later steps are unchanged. The Th tail
   shape re-estimated after translation equals the reference.
4. **The dev-estimated chain re-run on the registered cache.** cfg_th_reg: candidate priors on the sites, c = 3.45,
   object priors, spacing laws (`work/r3/cache/cfg_th_reg.pkl`).
5. **A statement in the report.** About 12% of frames (26/217) are not shifted. The shift is within 2 px of the
   box-based truth in 71% of frames, against a median offset of 4 px. It does not by itself change the zero cross
   readings (−2 to −3 points), which come from the list floor, not the window.
