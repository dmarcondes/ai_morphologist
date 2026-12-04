# K6: from-scratch run and 16-row trim of the frozen operator (work/r2/op_C3)

Runs (2026-11-21, 3 processes at a time, OMP/NUMBA threads = 1, grtag '-', so everything is computed from scratch):
- SCR: `python work/scripts/r2_run.py SCR - <w> opdir=work/r2/op_C3` for w01..w38, log work/r2/k6_scr.log, output work/r2/out_SCR/
- TRIM16: the same with `trim=16`, log work/r2/k6_trim.log, output work/r2/out_TRIM16/
- Failures: none. All 38 women finished in both runs, with no error text in either log.
- Comparison script: work/scripts/k6_compare.py A B [--list N]. Regions match if their centres are within 2 mm (2/pixel_size_mm px, greedy nearest). Calcification answers match if within 2 px (greedy nearest).
- The machine was shared and heavily loaded during the runs (load average about 20-25), so the times below are inflated wall-clock times.

## Summary
1. SCR vs C3unregistered (cache): identical. 82/82 regions matched with max |dscore| = 0, and 1604/1604 calcification answers matched with max |dscore| = 0, so the from-scratch path reproduces the cached reference exactly.
2. TRIM16 vs SCR regions: 81 of 82 match. Only one region per run differs: TRIM16 adds w04 MLO_prior (y=2884, x=1895, score 0.440), and SCR's w32 MLO_prior (y=3114, x=2268, score 0.0005, right at region_threshold 0.0) disappears.
3. Matched regions change score by up to 0.94 (w28 recent). The other changes above 0.1 are w15 0.78, w14 0.68, w23 0.34, w21 0.26, w17 0.23 and w31 prior 0.12. The rest are below 0.07.
4. TRIM16 vs SCR calcification answers: 1611 vs 1604, with 1577 matched, 34 only in TRIM16 and 27 only in SCR, so 61 answers differ. Recent: 16 + 12. Prior: 18 + 15.
5. Score changes in matched calcification answers: median 0.007, max 4.66.
6. The 61 differing answers are in 22 women. Most sit in two clusters behind the region changes: w04 MLO_prior has 10 TRIM16-only answers (the new region), and w32 MLO_prior has 8 SCR-only answers (the lost region). The rest are 1-7 per woman (e.g. w17 7, w38 6, w08 4).
7. 9 of the 34 TRIM16-only answers have an SCR-only answer within 15 px in the same image (3 within 5 px). These are the same spot shifted slightly, with nearly the same score (e.g. w38 MLO_recent 2140/2340 -> 2146/2345, w22 MLO_prior 2224 -> 2225).
8. The differences are not at the trimmed border. The differing answer nearest the top is at y=353 (337 rows below the top of the trimmed field), and most are at y > 1200.
9. Answers close to the top are stable. Both runs have no answers in rows < 16 and the same 3 answers at y < 100 (min y = 24), all matched. The topmost region is also the same in both (y = 293).
10. Taken together, dropping 16 rows changes the image-wide statistics: cluster/region decisions and scores move all over the image, not just near the cut edge. Time per woman: SCR median 79 s (max 254 s), TRIM16 median 115 s (max 243 s, during heavier load). Max RSS: 1.17 GB for SCR and 1.24 GB for TRIM16, vs 0.54 GB for the cached run.

## Differing calcification answers, TRIM16 vs SCR (first 30 of 61, sorted by row y)
| run with the answer | woman | image | y | x | score | rows from top of full image (y) | rows from top of trimmed field (y-16) |
|---|---|---|---|---|---|---|---|
| only TRIM16 | w02 | MLO_recent | 353 | 433 | 2.609 | 353 | 337 |
| only SCR | w02 | MLO_recent | 362 | 432 | 2.609 | 362 | 346 |
| only TRIM16 | w02 | MLO_recent | 445 | 518 | 2.609 | 445 | 429 |
| only TRIM16 | w31 | MLO_prior | 913 | 2814 | 5.095 | 913 | 897 |
| only TRIM16 | w14 | MLO_recent | 1273 | 1084 | 1.989 | 1273 | 1257 |
| only SCR | w19 | MLO_recent | 1355 | 2958 | 5.468 | 1355 | 1339 |
| only SCR | w15 | MLO_recent | 1795 | 2301 | 3.178 | 1795 | 1779 |
| only SCR | w17 | CC_recent | 1804 | 1776 | 24.06 | 1804 | 1788 |
| only TRIM16 | w17 | CC_recent | 1820 | 1725 | 27.2 | 1820 | 1804 |
| only TRIM16 | w17 | CC_recent | 1820 | 1779 | 23.22 | 1820 | 1804 |
| only SCR | w17 | CC_recent | 1878 | 1729 | 26.96 | 1878 | 1862 |
| only SCR | w38 | MLO_recent | 2140 | 2340 | 27.34 | 2140 | 2124 |
| only TRIM16 | w17 | MLO_prior | 2145 | 1398 | 25.7 | 2145 | 2129 |
| only TRIM16 | w38 | MLO_recent | 2146 | 2345 | 27.38 | 2146 | 2130 |
| only TRIM16 | w08 | MLO_recent | 2182 | 2090 | 4.796 | 2182 | 2166 |
| only SCR | w17 | MLO_prior | 2188 | 1390 | 25.36 | 2188 | 2172 |
| only SCR | w22 | MLO_prior | 2224 | 1486 | 7.132 | 2224 | 2208 |
| only TRIM16 | w22 | MLO_prior | 2225 | 1492 | 7.175 | 2225 | 2209 |
| only TRIM16 | w28 | MLO_recent | 2260 | 912 | 4.472 | 2260 | 2244 |
| only SCR | w18 | MLO_recent | 2352 | 1946 | 29.62 | 2352 | 2336 |
| only TRIM16 | w18 | MLO_recent | 2354 | 1944 | 29.58 | 2354 | 2338 |
| only TRIM16 | w38 | MLO_recent | 2360 | 2486 | 37.6 | 2360 | 2344 |
| only SCR | w38 | MLO_recent | 2362 | 2496 | 36.83 | 2362 | 2346 |
| only TRIM16 | w11 | MLO_prior | 2379 | 1248 | 2.016 | 2379 | 2363 |
| only SCR | w23 | CC_recent | 2427 | 1152 | 2.158 | 2427 | 2411 |
| only TRIM16 | w32 | MLO_recent | 2548 | 2893 | 2.015 | 2548 | 2532 |
| only TRIM16 | w13 | MLO_prior | 2595 | 553 | 2.215 | 2595 | 2579 |
| only TRIM16 | w08 | CC_prior | 2620 | 1133 | 8.796 | 2620 | 2604 |
| only SCR | w08 | CC_prior | 2622 | 1132 | 8.755 | 2622 | 2606 |
| only SCR | w08 | MLO_recent | 2653 | 185 | 2.072 | 2653 | 2637 |

## Output: `python work/scripts/k6_compare.py SCR C3unregistered`
```
# k6_compare SCR vs C3unregistered: 38 women with both runs

## (i) answer regions (score >= region_threshold), matched within 2 mm
woman image       nA  nB match onlyA onlyB max|dscore|
w01   CC_recent    1   1     1     0     0           0
w01   MLO_recent   0   0     0     0     0           0
w01   CC_prior     0   0     0     0     0           0
w01   MLO_prior    0   0     0     0     0           0
w02   CC_recent    2   2     2     0     0           0
w02   MLO_recent   2   2     2     0     0           0
w02   CC_prior     0   0     0     0     0           0
w02   MLO_prior    0   0     0     0     0           0
w03   CC_recent    1   1     1     0     0           0
w03   MLO_recent   0   0     0     0     0           0
w03   CC_prior     0   0     0     0     0           0
w03   MLO_prior    0   0     0     0     0           0
w04   CC_recent    0   0     0     0     0           0
w04   MLO_recent   0   0     0     0     0           0
w04   CC_prior     0   0     0     0     0           0
w04   MLO_prior    0   0     0     0     0           0
w05   CC_recent    0   0     0     0     0           0
w05   MLO_recent   0   0     0     0     0           0
w05   CC_prior     0   0     0     0     0           0
w05   MLO_prior    0   0     0     0     0           0
w06   CC_recent    0   0     0     0     0           0
w06   MLO_recent   0   0     0     0     0           0
w06   CC_prior     1   1     1     0     0           0
w06   MLO_prior    0   0     0     0     0           0
w07   CC_recent    1   1     1     0     0           0
w07   MLO_recent   1   1     1     0     0           0
w07   CC_prior     0   0     0     0     0           0
w07   MLO_prior    0   0     0     0     0           0
w08   CC_recent    1   1     1     0     0           0
w08   MLO_recent   1   1     1     0     0           0
w08   CC_prior     0   0     0     0     0           0
w08   MLO_prior    0   0     0     0     0           0
w09   CC_recent    0   0     0     0     0           0
w09   MLO_recent   1   1     1     0     0           0
w09   CC_prior     1   1     1     0     0           0
w09   MLO_prior    2   2     2     0     0           0
w10   CC_recent    0   0     0     0     0           0
w10   MLO_recent   1   1     1     0     0           0
w10   CC_prior     1   1     1     0     0           0
w10   MLO_prior    0   0     0     0     0           0
w11   CC_recent    1   1     1     0     0           0
w11   MLO_recent   0   0     0     0     0           0
w11   CC_prior     0   0     0     0     0           0
w11   MLO_prior    0   0     0     0     0           0
w12   CC_recent    1   1     1     0     0           0
w12   MLO_recent   0   0     0     0     0           0
w12   CC_prior     0   0     0     0     0           0
w12   MLO_prior    0   0     0     0     0           0
w13   CC_recent    0   0     0     0     0           0
w13   MLO_recent   0   0     0     0     0           0
w13   CC_prior     0   0     0     0     0           0
w13   MLO_prior    0   0     0     0     0           0
w14   CC_recent    1   1     1     0     0           0
w14   MLO_recent   3   3     3     0     0           0
w14   CC_prior     2   2     2     0     0           0
w14   MLO_prior    2   2     2     0     0           0
w15   CC_recent    1   1     1     0     0           0
w15   MLO_recent   1   1     1     0     0           0
w15   CC_prior     1   1     1     0     0           0
w15   MLO_prior    1   1     1     0     0           0
w16   CC_recent    0   0     0     0     0           0
w16   MLO_recent   0   0     0     0     0           0
w16   CC_prior     1   1     1     0     0           0
w16   MLO_prior    0   0     0     0     0           0
w17   CC_recent    1   1     1     0     0           0
w17   MLO_recent   2   2     2     0     0           0
w17   CC_prior     1   1     1     0     0           0
w17   MLO_prior    1   1     1     0     0           0
w18   CC_recent    1   1     1     0     0           0
w18   MLO_recent   1   1     1     0     0           0
w18   CC_prior     0   0     0     0     0           0
w18   MLO_prior    0   0     0     0     0           0
w19   CC_recent    1   1     1     0     0           0
w19   MLO_recent   1   1     1     0     0           0
w19   CC_prior     0   0     0     0     0           0
w19   MLO_prior    1   1     1     0     0           0
w20   CC_recent    0   0     0     0     0           0
w20   MLO_recent   0   0     0     0     0           0
w20   CC_prior     0   0     0     0     0           0
w20   MLO_prior    0   0     0     0     0           0
w21   CC_recent    1   1     1     0     0           0
w21   MLO_recent   1   1     1     0     0           0
w21   CC_prior     3   3     3     0     0           0
w21   MLO_prior    1   1     1     0     0           0
w22   CC_recent    0   0     0     0     0           0
w22   MLO_recent   0   0     0     0     0           0
w22   CC_prior     0   0     0     0     0           0
w22   MLO_prior    0   0     0     0     0           0
w23   CC_recent    2   2     2     0     0           0
w23   MLO_recent   1   1     1     0     0           0
w23   CC_prior     0   0     0     0     0           0
w23   MLO_prior    0   0     0     0     0           0
w24   CC_recent    0   0     0     0     0           0
w24   MLO_recent   0   0     0     0     0           0
w24   CC_prior     0   0     0     0     0           0
w24   MLO_prior    0   0     0     0     0           0
w25   CC_recent    2   2     2     0     0           0
w25   MLO_recent   3   3     3     0     0           0
w25   CC_prior     3   3     3     0     0           0
w25   MLO_prior    1   1     1     0     0           0
w26   CC_recent    0   0     0     0     0           0
w26   MLO_recent   0   0     0     0     0           0
w26   CC_prior     1   1     1     0     0           0
w26   MLO_prior    0   0     0     0     0           0
w27   CC_recent    1   1     1     0     0           0
w27   MLO_recent   1   1     1     0     0           0
w27   CC_prior     1   1     1     0     0           0
w27   MLO_prior    0   0     0     0     0           0
w28   CC_recent    2   2     2     0     0           0
w28   MLO_recent   1   1     1     0     0           0
w28   CC_prior     0   0     0     0     0           0
w28   MLO_prior    0   0     0     0     0           0
w29   CC_recent    0   0     0     0     0           0
w29   MLO_recent   0   0     0     0     0           0
w29   CC_prior     0   0     0     0     0           0
w29   MLO_prior    0   0     0     0     0           0
w30   CC_recent    0   0     0     0     0           0
w30   MLO_recent   0   0     0     0     0           0
w30   CC_prior     1   1     1     0     0           0
w30   MLO_prior    1   1     1     0     0           0
w31   CC_recent    1   1     1     0     0           0
w31   MLO_recent   1   1     1     0     0           0
w31   CC_prior     1   1     1     0     0           0
w31   MLO_prior    1   1     1     0     0           0
w32   CC_recent    1   1     1     0     0           0
w32   MLO_recent   0   0     0     0     0           0
w32   CC_prior     0   0     0     0     0           0
w32   MLO_prior    1   1     1     0     0           0
w33   CC_recent    0   0     0     0     0           0
w33   MLO_recent   0   0     0     0     0           0
w33   CC_prior     0   0     0     0     0           0
w33   MLO_prior    0   0     0     0     0           0
w34   CC_recent    3   3     3     0     0           0
w34   MLO_recent   1   1     1     0     0           0
w34   CC_prior     0   0     0     0     0           0
w34   MLO_prior    0   0     0     0     0           0
w35   CC_recent    0   0     0     0     0           0
w35   MLO_recent   0   0     0     0     0           0
w35   CC_prior     0   0     0     0     0           0
w35   MLO_prior    0   0     0     0     0           0
w36   CC_recent    0   0     0     0     0           0
w36   MLO_recent   0   0     0     0     0           0
w36   CC_prior     2   2     2     0     0           0
w36   MLO_prior    1   1     1     0     0           0
w37   CC_recent    0   0     0     0     0           0
w37   MLO_recent   0   0     0     0     0           0
w37   CC_prior     0   0     0     0     0           0
w37   MLO_prior    0   0     0     0     0           0
w38   CC_recent    0   0     0     0     0           0
w38   MLO_recent   0   0     0     0     0           0
w38   CC_prior     0   0     0     0     0           0
w38   MLO_prior    0   0     0     0     0           0
TOTAL             82  82    82     0     0           0
unmatched regions (0):

## (ii) calcification answers (mc score >= mc_threshold), matched within 2 px (greedy nearest)
split       nA     nB  match  onlyA  onlyB med|dscore| max|dscore|
all       1604   1604   1604      0      0           0           0
recent     884    884    884      0      0           0           0
prior      720    720    720      0      0           0           0

## (iii) time per woman and memory
SCR              n=38 time median 78.8 s, max 254.5 s; max maxrss 1.167 GB
C3unregistered   n=38 time median 1.3 s, max 3.3 s; max maxrss 0.540 GB
```

## Output: `python work/scripts/k6_compare.py TRIM16 SCR`
```
# k6_compare TRIM16 vs SCR: 38 women with both runs

## (i) answer regions (score >= region_threshold), matched within 2 mm
woman image       nA  nB match onlyA onlyB max|dscore|
w01   CC_recent    1   1     1     0     0           0
w01   MLO_recent   0   0     0     0     0           0
w01   CC_prior     0   0     0     0     0           0
w01   MLO_prior    0   0     0     0     0           0
w02   CC_recent    2   2     2     0     0    0.005787
w02   MLO_recent   2   2     2     0     0    0.005787
w02   CC_prior     0   0     0     0     0           0
w02   MLO_prior    0   0     0     0     0           0
w03   CC_recent    1   1     1     0     0           0
w03   MLO_recent   0   0     0     0     0           0
w03   CC_prior     0   0     0     0     0           0
w03   MLO_prior    0   0     0     0     0           0
w04   CC_recent    0   0     0     0     0           0
w04   MLO_recent   0   0     0     0     0           0
w04   CC_prior     0   0     0     0     0           0
w04   MLO_prior    1   0     0     1     0           0
w05   CC_recent    0   0     0     0     0           0
w05   MLO_recent   0   0     0     0     0           0
w05   CC_prior     0   0     0     0     0           0
w05   MLO_prior    0   0     0     0     0           0
w06   CC_recent    0   0     0     0     0           0
w06   MLO_recent   0   0     0     0     0           0
w06   CC_prior     1   1     1     0     0           0
w06   MLO_prior    0   0     0     0     0           0
w07   CC_recent    1   1     1     0     0           0
w07   MLO_recent   1   1     1     0     0     0.01128
w07   CC_prior     0   0     0     0     0           0
w07   MLO_prior    0   0     0     0     0           0
w08   CC_recent    1   1     1     0     0    0.005062
w08   MLO_recent   1   1     1     0     0    0.005062
w08   CC_prior     0   0     0     0     0           0
w08   MLO_prior    0   0     0     0     0           0
w09   CC_recent    0   0     0     0     0           0
w09   MLO_recent   1   1     1     0     0           0
w09   CC_prior     1   1     1     0     0   0.0009928
w09   MLO_prior    2   2     2     0     0    0.009905
w10   CC_recent    0   0     0     0     0           0
w10   MLO_recent   1   1     1     0     0           0
w10   CC_prior     1   1     1     0     0           0
w10   MLO_prior    0   0     0     0     0           0
w11   CC_recent    1   1     1     0     0           0
w11   MLO_recent   0   0     0     0     0           0
w11   CC_prior     0   0     0     0     0           0
w11   MLO_prior    0   0     0     0     0           0
w12   CC_recent    1   1     1     0     0           0
w12   MLO_recent   0   0     0     0     0           0
w12   CC_prior     0   0     0     0     0           0
w12   MLO_prior    0   0     0     0     0           0
w13   CC_recent    0   0     0     0     0           0
w13   MLO_recent   0   0     0     0     0           0
w13   CC_prior     0   0     0     0     0           0
w13   MLO_prior    0   0     0     0     0           0
w14   CC_recent    1   1     1     0     0      0.6839
w14   MLO_recent   3   3     3     0     0      0.6839
w14   CC_prior     2   2     2     0     0      0.0166
w14   MLO_prior    2   2     2     0     0      0.0166
w15   CC_recent    1   1     1     0     0           0
w15   MLO_recent   1   1     1     0     0      0.7835
w15   CC_prior     1   1     1     0     0    0.004412
w15   MLO_prior    1   1     1     0     0    0.004412
w16   CC_recent    0   0     0     0     0           0
w16   MLO_recent   0   0     0     0     0           0
w16   CC_prior     1   1     1     0     0           0
w16   MLO_prior    0   0     0     0     0           0
w17   CC_recent    1   1     1     0     0       0.231
w17   MLO_recent   2   2     2     0     0       0.231
w17   CC_prior     1   1     1     0     0           0
w17   MLO_prior    1   1     1     0     0     0.02098
w18   CC_recent    1   1     1     0     0           0
w18   MLO_recent   1   1     1     0     0           0
w18   CC_prior     0   0     0     0     0           0
w18   MLO_prior    0   0     0     0     0           0
w19   CC_recent    1   1     1     0     0           0
w19   MLO_recent   1   1     1     0     0      0.0686
w19   CC_prior     0   0     0     0     0           0
w19   MLO_prior    1   1     1     0     0     0.04576
w20   CC_recent    0   0     0     0     0           0
w20   MLO_recent   0   0     0     0     0           0
w20   CC_prior     0   0     0     0     0           0
w20   MLO_prior    0   0     0     0     0           0
w21   CC_recent    1   1     1     0     0      0.2569
w21   MLO_recent   1   1     1     0     0      0.2569
w21   CC_prior     3   3     3     0     0    0.003125
w21   MLO_prior    1   1     1     0     0    0.003125
w22   CC_recent    0   0     0     0     0           0
w22   MLO_recent   0   0     0     0     0           0
w22   CC_prior     0   0     0     0     0           0
w22   MLO_prior    0   0     0     0     0           0
w23   CC_recent    2   2     2     0     0      0.3376
w23   MLO_recent   1   1     1     0     0     0.01077
w23   CC_prior     0   0     0     0     0           0
w23   MLO_prior    0   0     0     0     0           0
w24   CC_recent    0   0     0     0     0           0
w24   MLO_recent   0   0     0     0     0           0
w24   CC_prior     0   0     0     0     0           0
w24   MLO_prior    0   0     0     0     0           0
w25   CC_recent    2   2     2     0     0    0.004318
w25   MLO_recent   3   3     3     0     0    0.004318
w25   CC_prior     3   3     3     0     0    0.005543
w25   MLO_prior    1   1     1     0     0    0.005543
w26   CC_recent    0   0     0     0     0           0
w26   MLO_recent   0   0     0     0     0           0
w26   CC_prior     1   1     1     0     0           0
w26   MLO_prior    0   0     0     0     0           0
w27   CC_recent    1   1     1     0     0    0.002261
w27   MLO_recent   1   1     1     0     0    0.002261
w27   CC_prior     1   1     1     0     0           0
w27   MLO_prior    0   0     0     0     0           0
w28   CC_recent    2   2     2     0     0      0.9436
w28   MLO_recent   1   1     1     0     0      0.9436
w28   CC_prior     0   0     0     0     0           0
w28   MLO_prior    0   0     0     0     0           0
w29   CC_recent    0   0     0     0     0           0
w29   MLO_recent   0   0     0     0     0           0
w29   CC_prior     0   0     0     0     0           0
w29   MLO_prior    0   0     0     0     0           0
w30   CC_recent    0   0     0     0     0           0
w30   MLO_recent   0   0     0     0     0           0
w30   CC_prior     1   1     1     0     0           0
w30   MLO_prior    1   1     1     0     0           0
w31   CC_recent    1   1     1     0     0   0.0008516
w31   MLO_recent   1   1     1     0     0   0.0008516
w31   CC_prior     1   1     1     0     0       0.119
w31   MLO_prior    1   1     1     0     0       0.119
w32   CC_recent    1   1     1     0     0           0
w32   MLO_recent   0   0     0     0     0           0
w32   CC_prior     0   0     0     0     0           0
w32   MLO_prior    0   1     0     0     1           0
w33   CC_recent    0   0     0     0     0           0
w33   MLO_recent   0   0     0     0     0           0
w33   CC_prior     0   0     0     0     0           0
w33   MLO_prior    0   0     0     0     0           0
w34   CC_recent    3   3     3     0     0     0.03385
w34   MLO_recent   1   1     1     0     0     0.03385
w34   CC_prior     0   0     0     0     0           0
w34   MLO_prior    0   0     0     0     0           0
w35   CC_recent    0   0     0     0     0           0
w35   MLO_recent   0   0     0     0     0           0
w35   CC_prior     0   0     0     0     0           0
w35   MLO_prior    0   0     0     0     0           0
w36   CC_recent    0   0     0     0     0           0
w36   MLO_recent   0   0     0     0     0           0
w36   CC_prior     2   2     2     0     0           0
w36   MLO_prior    1   1     1     0     0           0
w37   CC_recent    0   0     0     0     0           0
w37   MLO_recent   0   0     0     0     0           0
w37   CC_prior     0   0     0     0     0           0
w37   MLO_prior    0   0     0     0     0           0
w38   CC_recent    0   0     0     0     0           0
w38   MLO_recent   0   0     0     0     0           0
w38   CC_prior     0   0     0     0     0           0
w38   MLO_prior    0   0     0     0     0           0
TOTAL             82  82    81     1     1      0.9436
unmatched regions (2):
  only in TRIM16: w04 MLO_prior y=2884.2 x=1895.4 score=0.4404
  only in SCR: w32 MLO_prior y=3114.1 x=2268.4 score=0.0004959

## (ii) calcification answers (mc score >= mc_threshold), matched within 2 px (greedy nearest)
split       nA     nB  match  onlyA  onlyB med|dscore| max|dscore|
all       1611   1604   1577     34     27    0.007194       4.658
recent     888    884    872     16     12    0.009939        2.17
prior      723    720    705     18     15    0.005761       4.658

## (iii) time per woman and memory
TRIM16           n=38 time median 115.2 s, max 242.9 s; max maxrss 1.240 GB
SCR              n=38 time median 78.8 s, max 254.5 s; max maxrss 1.167 GB
```
