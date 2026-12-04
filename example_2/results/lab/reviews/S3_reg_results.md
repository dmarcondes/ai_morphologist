# S3_reg: what the residual misregistration costs (final operator, offset forced)

Scripts: `reviews/S3_reg_run.py` (runs), `reviews/S3_reg_hook.diff` (the hook), `reviews/S3_reg_analyse.py` (tables),
`reviews/S3_reg_oracle_check.py` (how reliable t* is). Per-frame results: `reviews/S3_reg_frames.tsv`. Raw outputs and
logs: `/tmp/S3/reg/out/{A,H,B,C}/<fid>.npz`, `/tmp/S3/reg/analysis.txt`.

## Method and checks

- I copied `operators/final/` to `/tmp/S3/reg/op/`. The hook adds a module-level `FORCE_T` to `model.py`. When it is `None`, `candidates()` calls `registration()` as before; when it is `(dy, dx)`, that offset is used instead. `LAST_T` records the offset that was used. Nothing else changed (5 lines, see the diff). Each frame runs in-process through the copy's `operator.run(unit)`, with `unit["id"] = "unit"` and 6 processes at one thread each.
- **Unforced copy = delivered answers.** Before the full run I checked 10 frames (f0001, f0023, ..., f0199): rows identical to `organiser_runs/round_3/outputs`, max |diff| 0. After the full run, all 217/217 frames are identical to 1e-6.
- **(A) unforced** gives **90 / 61 / 142** (AP missed / AT missed / answers on no box). I used the `match` of `reviews/S3_view.py` at threshold 0, which agrees with `summary.json`. The logged t_hat equals `work/r3/cache/registration_final_r3.pkl` in 217/217 frames.
- **Sign convention.** `_translate` gives `Th'(x) = Th(x + t)`. `registration()` maximises the sum of Th read at object + t. The oracle (`work/r3/stats/th3_shift_eval.py: oracle_th`, cache `work/r3/cache/th3_shift_oracle.pkl`) maximises the sum over boxes of Th, read at box centre + t, over the radii within a factor 1.6 of the box half-size, with |t| <= 10 and frames with >= 3 boxes. It runs on the delivered Th field. So t* has the same sign and meaning as t_hat, and I force it as it is. I recomputed t* on the copy's Th field and got the pickle in 217/217 frames (202 values, 15 frames with None).
- **(H) t forced to t_hat** reproduces (A) exactly: identical rows in 217/217 frames, triple 90 / 61 / 142.
- **(B)** forces t* in the 202 frames that have it. The 15 frames with fewer than 3 boxes run unforced: f0010 f0012 f0082-85 f0090 f0098 f0099 f0128 f0164 f0178 f0181 f0191 f0192.
- **(C)** forces t = (0, 0) in every frame.

## Triples (AP missed / AT missed / answers on no box)

| | A (own t_hat) | B (t* forced) | C (t = 0) |
|---|---|---|---|
| all 217 | 90 / 61 / 142 | **81 / 62 / 144** | 94 / 67 / 135 |
| morning f0001-75 | 19 / 42 / 64 | 16 / 46 / 64 | 18 / 45 / 62 |
| noon f0076-158 | 50 / 2 / 29 | 48 / 2 / 30 | 54 / 2 / 24 |
| afternoon f0159-217 | 21 / 17 / 49 | 17 / 14 / 50 | 22 / 20 / 49 |

Totals: if t* were the truth, the residual misregistration costs **9 AP and -1 AT** (A minus B; B misses one more AT), and B gives 2 more answers on no box. Turning registration off altogether (C) costs 4 AP and 6 AT compared with A, and gives 7 fewer answers on no box. Registration gains about 10 mines of 1763 compared with no registration. A perfect oracle offset would add about 8 net.

## B vs A, box by box

Missed in A, found in B (14 boxes):

| fid | box | class | half-size px | site |
|---|---|---|---|---|
| f0001 | 4 | ap_metal | 9.2 | morning:18 |
| f0008 | 3 | ap_metal | 9.0 | morning:9 |
| f0073 | 1 | ap_metal | 9.2 | morning:16 |
| f0077 | 8 | ap_metal | 8.9 | noon:15 |
| f0136 | 2 | ap_plastic | 3.0 | noon:1 |
| f0153 | 0 | ap_plastic | 5.7 | noon:4 |
| f0153 | 1 | ap_plastic | 4.5 | noon:3 |
| f0188 | 7 | ap_plastic | 6.7 | afternoon:14 |
| f0190 | 0 | ap_plastic | 5.7 | afternoon:14 |
| f0194 | 0 | at_plastic | 5.2 | afternoon:13 |
| f0194 | 1 | at_plastic | 4.5 | afternoon:9 |
| f0195 | 0 | at_plastic | 4.5 | (no site) |
| f0198 | 0 | ap_metal | 4.0 | afternoon:20 |
| f0208 | 10 | ap_plastic | 8.2 | afternoon:3 |

Found in A, missed in B (6 boxes):

| fid | box | class | half-size px | site |
|---|---|---|---|---|
| f0050 | 11 | at_metal | 6.2 | morning:10 |
| f0051 | 8 | at_plastic | 7.5 | morning:6 |
| f0051 | 11 | at_metal | 7.0 | morning:10 |
| f0057 | 0 | at_metal | 11.5 | morning:10 |
| f0092 | 6 | ap_metal | 10.5 | noon:15 |
| f0130 | 2 | ap_plastic | 4.2 | (no site) |

By site (gained / lost):
- afternoon:14 2/0
- noon:15 1/1
- morning:10 0/3
- one each gained: morning:9, morning:16, morning:18, noon:1, noon:3, noon:4, afternoon:3, afternoon:9, afternoon:13, afternoon:20
- morning:6 0/1
- no site 1/1

The gains are scattered over 13 sites, almost one box per site, and are mostly AP (11 of 14). The only site with a repeated change is morning:10, where all three changes are losses (AT metal in f0050, f0051, f0057). No site gains systematically.

**Answers on no box, B - A:** +2 in total (morning +0, noon +1, afternoon +1). 8 frames go up and 7 go down, by at most 2 per frame (f0189 +2).

## Split by the operator's own error |t_hat - t*| (202 frames with t*)

| | frames | A | B | C |
|---|---|---|---|---|
| \|t_hat - t*\| <= 2 px | 142 | 72 / 41 / 102 | 66 / 42 / 103 | 76 / 44 / 97 |
| \|t_hat - t*\| > 2 px | 60 | 14 / 18 / 40 | 11 / 18 / 41 | 14 / 21 / 38 |

Per session (A / B / C):
- **<= 2 px.** Morning n=49: 13/35/45, 13/36/44, 13/35/42. Noon n=50: 43/2/15, 41/2/15, 46/2/11. Afternoon n=43: 16/4/42, 12/4/44, 17/7/44.
- **> 2 px.** Morning n=24: 6/7/19, 3/10/20, 5/10/20. Noon n=25: 6/0/14, 6/0/15, 7/0/13. Afternoon n=11: 2/11/7, 2/8/6, 2/11/5.

The 60 frames where the estimate is "wrong" by more than 2 px account for 3 AP and 0 AT of the A-to-B change. The 142 frames where it is "right" account for 6 AP and -1 AT. So the gain from forcing t* is not concentrated where t_hat and t* disagree. This fits t* being an oracle that, by construction, maximises the thermal statistic at the boxes, rather than a truer registration.

## Offsets

| session | median \|t*\| | t* dy median [IQR] | t* dx median [IQR] | median \|t_hat\| (all frames) | t_hat dy | t_hat dx | \|t_hat - t*\| <= 2 px |
|---|---|---|---|---|---|---|---|
| morning (73 t*, 75 frames) | 2.2 | 0 [0, 2] | -1 [-2, 1] | 2.2 | 0 [0, 2] | 0 [-1, 1] | 49/73 |
| noon (75, 83) | 4.5 | -1 [-4, 2] | -2 [-4, 0] | 3.6 | -1 [-3, 0] | 0 [-3, 1] | 50/75 |
| afternoon (54, 59) | 5.1 | 1.5 [0, 3] | -5 [-6, -3] | 5.0 | 1 [0, 3] | -4 [-5.5, 0] | 43/54 |
| all (202, 217) | 4.0 | 0 [-1, 2] | -2 [-4, 0] | 3.2 | 0 [-1, 2] | -1 [-3, 0] | 142/202 (70%) |

Spearman correlation with the frame's AT size (`layout_tools.frame_at_size`, median 25.5 px), on frames with t*:

| session | \|t*\| | t* dy | t* dx | t_hat on the same frames: \|t\|, dy, dx |
|---|---|---|---|---|
| morning | +0.20 (p 0.08) | +0.41 (p 4e-4) | +0.23 (p 0.05) | +0.19, +0.34, +0.27 |
| noon | -0.10 (p 0.41) | +0.20 (p 0.08) | +0.34 (p 0.003) | +0.01, +0.15, +0.34 |
| afternoon | -0.45 (p 7e-4) | -0.12 (p 0.38) | +0.52 (p 6e-5) | -0.30, -0.24, +0.38 |
| all | -0.12 (p 0.09) | +0.12 (p 0.08) | +0.34 (p 6e-7) | -0.05, +0.05, +0.33 |

In every session dx rises with the AT size. In the afternoon, dx is around -5 px in frames with small AT and near 0 in frames with large AT, so |t*| falls with the AT size there. The offset is therefore not one constant camera offset. Scaling with the size would point to parallax, and the opposite sign would point to something else. I do not interpret this further.

**Is t* constant between consecutive frames?** No. The median |t*(i+1) - t*(i)| between consecutive ids in the same session is:
- morning 2.24 px (70 pairs; <= 1 px in 20%, <= 2 px in 44%)
- noon 5.10 px (70 pairs; <= 2 px in 14%)
- afternoon 3.00 px (49 pairs; <= 2 px in 22%)

t_hat behaves about the same: morning 2.0, noon 5.0, afternoon 3.6 px. Part of this frame-to-frame variation is noise in the oracle itself (next section).

## How reliable is t*? (`reviews/S3_reg_oracle_check.py`)

I recomputed t* on the delivered Th field from subsets of the boxes:
- **AP-only vs AT-only t*** (frames with >= 3 of each): within 2 px in only **22 of 68 frames**, median distance 3.1 px. Morning 0/2, noon 15/38, afternoon 7/28.
- **Half vs half** (even vs odd box index, frames with >= 6 boxes): within 2 px in **91 of 156 frames (58%)**, median distance 2.0 px.
- **Split by AT size.** Half-vs-half agreement is 66/83 in frames with AT size below the median, but only 25/73 at or above it. The peak margin of the oracle surface is small, a median 6% of the peak value.

So t* is only good to about +-2 px, and AP and AT boxes often point to different offsets. A "within 2 px of t*" of 70% is near the ceiling such a reference can certify. With these split-half agreements, |t_hat - t*| > 2 px does not reliably identify misregistered frames. In this field the oracle is worse when the boxes are large (big radii, flat surface) than when they are small. What the reference is weakest on is mixed AP/AT frames, where the two classes disagree.

## Bottom line

- The full effect of registration is about 10 mines of 1763 (C vs A: 4 AP + 6 AT), at a cost of 7 answers on no box.
- Forcing the box-based t* (B) recovers 9 AP but loses 1 AT net. It adds 2 answers on no box, and the changed boxes are scattered over sites. Because t* is fitted on the boxes, B is an optimistic bound.
- The residual misregistration is not a material error source in the triple. It is worth at most about 9 AP misses out of 90, and it does not explain the 61 AT misses (B 62) or the 142 answers on no box (B 144).
