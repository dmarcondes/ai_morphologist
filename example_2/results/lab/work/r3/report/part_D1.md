## 6. Evidence

All counts are triples AP missed / AT missed / answers on no box on the 217 dev frames (399 AP and 1,364 AT
boxes), by `work/lib/evalmines.py` as in `PROBLEM.md`. The three counts are added only where "sum" or
"equal-cost count" is written. "± x" is the paired block-bootstrap standard error of a difference (§7).

### 6.1 Result

| | AP missed | AT missed | on no box | morning | noon | afternoon |
|---|---|---|---|---|---|---|
| sensors only (before the spacing law) | 116 | 98 | 114 | 22 / 77 / 56 | 62 / 2 / 29 | 32 / 19 / 29 |
| **final operator** | **90** | **61** | **142** | 19 / 42 / 64 | 50 / 2 / 29 | 21 / 17 / 49 |
| round 2 | 91 | 62 | 138 | 21 / 44 / 67 | 48 / 3 / 18 | 22 / 15 / 53 |

Final against round 2: +2 ± 12.8 on the sum; indistinguishable (§7). Spacing law against none: −35 ± 15.4 at the
threshold and NOLAW_MATCHED misses at the matched point; it finds 26 AP and 37 AT boxes more and adds 28 answers
on no box. Of the 142 answers on no box, **72 are on a physical mine that has no box in that frame**, 66 on no
site of the layout (35 of them at eleven places answered in several frames, §8.3) and 4 in frames that could not
be registered. Recall by class (round 2 in brackets): AT plastic 0.98 [0.97], AT metal 0.83 [0.83], AP plastic
0.81 [0.82], AP metal 0.69 [0.67]. Three frames get no answer (f0164, f0191, f0195; §8.1 e). The operator
takes 1.8 s per frame (at most 2.1 s; 0.37 GB) alone on this machine; the limit is one minute.

### 6.2 The triple along the threshold

| log-odds | posterior | AP missed | AT missed | on no box | of which: mine without box / no site / unregistered | sum |
|---|---|---|---|---|---|---|
| +3 | 0.95 | 163 | 138 | 22 | 14 / 5 / 3 | 323 |
| +2 | 0.88 | 141 | 116 | 34 | 22 / 9 / 3 | 291 |
| +1.5 | 0.82 | 129 | 100 | 52 | 38 / 11 / 3 | 281 |
| +1 | 0.73 | 119 | 90 | 70 | 47 / 20 / 3 | 279 |
| +0.5 | 0.62 | 107 | 75 | 93 | 58 / 32 / 3 | 275 |
| **0** | **0.50** | **90** | **61** | **142** | 72 / 66 / 4 | **293** |
| −0.5 | 0.38 | 66 | 53 | 229 | 97 / 127 / 5 | 348 |
| −1 | 0.27 | 54 | 46 | 360 | 128 / 224 / 8 | 460 |

The equal-cost count against boxes is lowest near +0.5 (275), 18 below the model's threshold; in round 2 it was
9 below. This is what §2 predicts: between log-odds 0 and +1 the operator makes 72 answers on no box, 25 of them
on mines without a box, to find 58 boxes. An operator calibrated for mines answers more than the boxes reward.
We do not shift the threshold: a shift chosen on two sessions did not transfer to the third (round 2, M), and
the annotation of May is unknown. At 138 answers on no box the operator misses 90 / 62 (round 2: 91 / 62).

### 6.3 Are the probabilistic claims true?

"Mine" below means a physical mine of the repaired layout, boxed or not, in the 185 registered frames
(`work/r3/calib.py` → `work/r3/tables/calib_final5.txt`, after M's two-level table). Mean posterior → share on a
mine; n objects in brackets.

| posterior bin | candidates | objects, sensors only | **objects, final** | morning / noon / afternoon (final) | round 2, final |
|---|---|---|---|---|---|
| 0.05–0.20 | 0.10 → 0.39 | 0.09 → 0.08 | 0.09 → 0.07 (2,334) | 0.09 / 0.06 / 0.04 | |
| 0.20–0.40 | 0.28 → 0.68 | 0.28 → 0.31 | 0.28 → 0.28 (358) | 0.35 / 0.29 / 0.19 | 0.28 → 0.24 |
| 0.40–0.60 | 0.49 → 0.86 | 0.49 → 0.56 | **0.49 → 0.51** (154) | 0.48 / 0.59 / 0.47 | 0.50 → 0.59 |
| 0.60–0.80 | 0.70 → 0.90 | 0.70 → 0.70 | **0.70 → 0.77** (98) | 0.93 / 0.68 / 0.63 | 0.69 → 0.81 |
| 0.80–0.95 | 0.89 → 0.96 | 0.89 → 0.94 | 0.88 → 0.92 (106) | 1.00 / 0.80 / 0.90 | 0.88 → 0.92 |
| 0.95–0.99 | 0.97 → 0.99 | 0.97 → 0.97 | 0.98 → 0.97 (104) | 0.98 / 0.97 / 0.97 | |

1. **Candidates are not calibrated** (0.49 → 0.86): a mine has several candidates and each is judged as if
   alone. This is the first of the two errors M found; it is still there, and by Proposition 10 it no longer
   reaches the answer.
2. **Objects are calibrated to within about 1.5 binomial errors** of each bin (0.04 at n = 154) from 0.05 to
   0.95. In round 2 the same table read 0.50 → 0.59 and 0.69 → 0.81. This is what the object law (R2) was built
   for, and it is the measurable gain of round 3.
3. **Per session it holds less well**: morning objects between 0.6 and 0.95 are mines more often than they say
   (0.93 at 0.69, n = 41), afternoon objects at 0.2–0.4 less often (0.19). The priors pool three sessions.
4. **The share on a *boxed* mine** at posterior 0.4–0.6 is 0.32, at 0.6–0.8 0.54, at 0.8–0.95 0.68: against
   boxes the same objects are over-confident by 0.2. This is the fact of §6.2.
5. The level-2 margin is not calibrated (§4.7). B3 was checked in round 2 and not again.
