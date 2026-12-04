## Notes on the runs

- A2 and B3 were computed on every third frame (FIDS[::3], 73 frames) of the stress sets to save time on a shared machine. D, A1, B1 and B2 were computed on all 217 frames. All six variants were computed on all 217 dev frames. The FIDS[::3] table compares the variants on the same frames.
- green_both, green_round and jpeg40 were built twice. The first build ran before the driver saved per-frame errors. The second build gave identical rows in `colour3_runs.tsv`.
- In `colour3_runs.tsv` the dev row of D says "candidate tables identical to cache base: False". The tables are equal as sets of rows, and only the stored order differs (checked separately). The inference reproduces ref3 exactly.
- With the frames as given, the green_float row equals the dev row for every variant. The operator is invariant to the affine colour map, as referee E found. A1 equals D on green_float and lowc because nothing there is at the rails. In green_round, 0.085% of pixels land exactly on 0 or 255 after rounding. A1/A2 treat them as saturated because the test is made on the values received.
- The r3 operator, unlike the round-2 operator in the referees' runs, is hardly hurt by rounding alone: green_round minus dev is -2 +- 4.7, with +4 +- 3.4 answers on no box. Clipping carries the damage: green_clip is +53 +- 12.4 and green_both +57 +- 9.8, of which +36 and +40 are answers on no box. jpeg40 costs +100 +- 23.1, but that damage is in misses, with no box -2 +- 13.4, not in colour outliers.

## Reading

**(a) "Saturated pixels carry no colour information" is not supported.** There are two forms.
- **A1** (rails out of the moments) changes nothing measurable.
  - On every stress set it is indistinguishable from the delivered operator: green_both -1 +- 4.7, green_clip +7 +- 7.4.
  - On the dev frames it is also indistinguishable: -5 +- 5.0 at the threshold and -1.7 +- 3.5 at 138, with 45 instead of 48 morning AT misses.
  - Excluding about 1% of pixels from the moments barely moves the whitening. The largest whitened deviation on green_both rises from 16.7 to 17.5 rather than falling.
- **A2** (also silence the votes within 2 px of a saturated pixel) does lower the answers on no box where the outliers are at the rails: green_both -8 +- 5.7 and green_clip -4 +- 6.0, both inside two sd. It pays with AT misses: +26 +- 7.5 and +24 +- 6.6.
  - It harms every instrument. On jpeg40 it is +50 +- 10.4.
  - On the dev frames it is +91 +- 18.2, and +115 +- 18.4 with the priors re-estimated. Morning AT misses go from 48 to 112.
  - Site 110 (morning:10 metal AT) is missed in 44 of 50 views, against 28. Site 112 (morning:12 plastic AP) is missed in 15 of 15, against 11.
  - The cause: in the morning session a saturated pixel lies within 2 px of 14.7% of all pixels, and of the rims of the bright mines in particular. Saturated pixels are where the morning mines are.
- The statement fails both on its own evidence and on the harm rule.

**(b) "Rare deviations are capped" is not supported either.**
- **B1** (cap at the level only 13 pixels exceed) is indistinguishable from the delivered operator on every stress set:
  - green_both -5 +- 4.7, green_clip -6 +- 4.2, jpeg40 -3 +- 3.6;
  - green_round +7 +- 3.6, just inside two sd, so not better.
  - So it does not remove the stress damage of +57.
  - On the dev frames it is -9 +- 4.1 at the threshold, beyond two sd and fewer errors (3 AP, 6 answers on no box). At 138 it is -4.0 +- 3.4, indistinguishable, and with the priors re-estimated -6 +- 4.0, indistinguishable.
  - Morning AT misses are unchanged (48), and sites 110/106/112 are unchanged within one view.
  - This is a small dev effect without the evidence the statement was built for. It does not adopt the statement.
- **B2** (cap at the 99.9% quantile) cuts answers on no box on every outlier set: green_both -14 +- 9.3, green_clip -16 +- 9.0, jpeg40 -13 +- 5.9 (beyond two sd). It adds misses each time, so no equal-cost sum moves beyond two sd.
  - On the dev frames AP misses rise by +10 +- 3.4, beyond two sd. Misses at 138 rise by +11.3 +- 5.9, inside two sd but large.
  - It is a trade-off, not a correction.
- **B3** (robust covariance) is indistinguishable on the green sets and harms jpeg40: +14 +- 4.5, beyond two sd.

**What the evidence says instead (to be tested, not measured here).**
- The damage of clipping is not carried by the global moments (A1, B3) or by the global rarity of |Y| (B1).
- The median largest whitened deviation of an *unaltered* dev frame is already 15.6 sd (`colour3_deviation.txt`). The clipped specks therefore do not stand out by their global norm: B1's level is 15.5 on green_both against 14.4 on dev.
- When a speck is capped to about 6 sd (B2) it still votes. The vote weight w is the rank of the gradient energy, capped at 5 nats, so any isolated spike above the top 0.7% of the frame gets the full weight whatever its amplitude.
- A remedy would have to act on the spatial extent of the deviation, a structure smaller than the derivative support, rather than on its colour amplitude. That is a different statement and it has not been tested.

**Verdict under the lab's rule.** Neither (a) nor (b) is adopted.
- None of the five variants reduces the stress rows beyond two sd on its equal-cost sum, including the rows whose outliers are not at the rails (green_round, jpeg40).
- A2, B2 (AP misses) and B3 (jpeg40) show harm on at least one instrument.
- The delivered whitening stays.
