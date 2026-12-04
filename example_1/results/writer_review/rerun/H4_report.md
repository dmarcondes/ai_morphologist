# H4: the lab's "it was there" rule on FOREIGN priors (m_time section (d) protocol)

All files are in `writer_review/rerun/H4/`. Nothing was written in `writer/`, `lab/`, `data/` or `organiser_run/`. I checked this afterwards with `find ... -newer`, which found no new files and no `__pycache__`. I used 2 processes.

## 1. Copies and md5
- `cp lab/operators/final/*.py writer_review/rerun/H4/op_lab/` and `cp writer/operator/*.py writer_review/rerun/H4/op_final/`. Both copies are md5-identical to their sources.
- **`lab/operators/final/*.py` equals `writer/work/variants/lab/*.py`**: all 8 files have the same md5 (e.g. temporal.py 58cdf476ed27c6b79dbba2691c32f46f, operator.py c21ef279ca9b792461a0999bb2a8efb5).
- Lab vs final operator: body.py and views.py are identical. detect, groups, morpho, operator, particles and temporal differ.
  - In temporal.py, `register` uses p = 1-exp(-n_q pi RES^2/area) in the lab and min(1, n_q pi RES^2/area) in the final. So the lab's NFA_reg differs slightly from the final's.
  - `Pair.group` differs: the lab uses a Poisson-binomial P_e; the final uses 2 min(P_A, P_B).

## 2. Adapted script `H4/m_time_lab.py` (copy of `writer/scripts/m_time.py`). Every changed or added line:
- l.24 (path only): `WR = '/lab_writer/writer'` replaces `WR = os.path.dirname(HERE)`. Without it, ROOT pointed at `writer_review/` and the first run failed with `FileNotFoundError .../writer_review/data/w01/CC_recent_target.npz`.
- l.34 added: `NAN = dict(nu=nan, pa=nan, pb=nan); CROWS = []`.
- l.206 added in (c), after the LOG comparison, which therefore still compares only the keys returned by `group`: `t = {**NAN, **t}; CROWS.append(dict(w, n, cy, cx, nfa, un, **t))`.
- l.208 in (c): format `{t["nu"]:3d}` changed to `{t["nu"]:3}`, so that nan can be printed.
- l.227 in (d): `t = {**NAN, **t}`, and the row now also stores `cy=g['cy'], cx=g['cx']` (the group centre, needed for the case lists).
- l.247-248 added after (d): a histogram of P_e in the writer's P_A bins, and `pickle.dump(dict(c=CROWS, d=rows), OUTF+'.rows.pkl')`.
- Nothing else changed: the groups, the foreign priors, `register_exams` and the calls are as in the writer's script.
- **Side effect for the lab:** the existing lines "P_A <= 0.005", "P_B <= 0.005", "nu>0" and the P_A histogram print 0 for the lab, because every pa/pb/nu is nan. These counts carry no information.

The analysis is in `H4/analyse.py`: arithmetic on the two `.rows.pkl` files, plus a comparison of the internals of the two runs. Its output is `H4/analyse.txt`.

## Commands
Environment for all runs: `PYTHONDONTWRITEBYTECODE=1 NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1`, with R=/lab_writer.
```
python3 -B $R/writer_review/rerun/H4/m_time_lab.py $R/writer/work/runs/final $R/writer_review/rerun/H4/op_final $R/writer_review/rerun/H4/m_time_final.txt
python3 -B $R/writer_review/rerun/H4/m_time_lab.py $R/writer/work/runs/lab   $R/writer_review/rerun/H4/op_lab   $R/writer_review/rerun/H4/m_time_lab.txt
python3 -B $R/writer_review/rerun/H4/analyse.py H4/m_time_final.txt.rows.pkl H4/m_time_lab.txt.rows.pkl $R/writer/work/runs/final $R/writer/work/runs/lab > H4/analyse.txt
```

## 3a. Final operator on runs/final: reproduced
`diff writer/work/m_time.txt H4/m_time_final.txt` shows only two differences: the header line (the operator path) and my added P_e histogram line. Every section (a)-(f) is identical. Section (d) gives:
- all foreign tests: 2331 tests; P_e <= 0.01 in 2; dismissed in 1;
- tests with NFA_reg <= 1: 228 tests; 0.

## 3b. Lab operator on runs/lab: ran directly
The lab run's 22-column layout did not stop the script, because it uses columns.json and only y and x. The lab's own results:
- LOG reproduced for 76/76 pairs in (a).
- (c) recomputation equals the LOG for 29/29 groups.
- (e) outcome equals DISMISSED for 34/34.

Comparison of the internals of runs/final and runs/lab:
- The recent groups are the same 63 in 42 images: cy, cx, members and score are identical for all 63.
- For all four images of the 38 women, S, pl.{c,P,rad,A,S} and geo.d are identical (0 differences).

Foreign pairs registered by the lab's own `register`: 256/2812 have NFA_reg <= 1, against 253/2812 with the final's register. Foreign *tests* with NFA_reg <= 1: 231 (lab) against 228 (final).

## 4. Lab operator, section (d), foreign tests
| | tests | pe <= 0.01 | dismissed (pe <= 0.01 and pc > 0.5) |
|---|---|---|---|
| all | 2331 | 26 (0.0112) | 16 (0.0069) |
| NFA_reg <= 1 (lab register) | 231 | 3 | 1 |

Cases with pe <= 0.01 (recent woman/image, group centre (cy,cx), k, n_old, pe, pc, foreign prior woman, NFA_reg, dismissed):
```
w11 CC_recent  (2514,833)  k 6  n_old 6 pe 1.255e-06 pc 1.000 <- w17 NFA_reg 1.052  DISMISSED
w23 MLO_recent (1829,2114) k 14 n_old 8 pe 1.827e-06 pc 0.010 <- w09 NFA_reg 0.819  no
w27 MLO_recent (2187,1477) k 5  n_old 5 pe 3.058e-06 pc 1.000 <- w38 NFA_reg 9.978  DISMISSED
w07 CC_recent  (1660,256)  k 6  n_old 5 pe 5.18e-05  pc 0.326 <- w18 NFA_reg 11.19  no
w28 CC_recent  (2184,128)  k 12 n_old 5 pe 7.054e-05 pc 0.026 <- w23 NFA_reg 232.4  no
w34 CC_recent  (2069,1566) k 4  n_old 4 pe 0.000107  pc 1.000 <- w21 NFA_reg 15.8   DISMISSED
w08 CC_recent  (2806,1210) k 3  n_old 3 pe 0.0001477 pc 1.000 <- w10 NFA_reg 39.23  DISMISSED
w07 CC_recent  (1660,256)  k 6  n_old 5 pe 0.0001495 pc 0.671 <- w10 NFA_reg 239.2  DISMISSED
w34 CC_recent  (2069,1566) k 4  n_old 4 pe 0.0002837 pc 1.000 <- w38 NFA_reg 57.06  DISMISSED
w38 MLO_recent (2303,2667) k 3  n_old 3 pe 0.001209  pc 1.000 <- w18 NFA_reg 1.765  DISMISSED
w38 MLO_recent (2303,2667) k 3  n_old 3 pe 0.001212  pc 1.000 <- w21 NFA_reg 327.4  DISMISSED
w19 CC_recent  (971,3291)  k 4  n_old 4 pe 0.001258  pc 1.000 <- w36 NFA_reg 5.082  DISMISSED
w14 MLO_recent (2386,1298) k 6  n_old 4 pe 0.001452  pc 0.575 <- w38 NFA_reg 6.231  DISMISSED
w34 CC_recent  (2069,1566) k 4  n_old 4 pe 0.001582  pc 1.000 <- w19 NFA_reg 5.893  DISMISSED
w38 MLO_recent (2303,2667) k 3  n_old 3 pe 0.001622  pc 1.000 <- w12 NFA_reg 10.44  DISMISSED
w27 CC_recent  (1804,1790) k 6  n_old 4 pe 0.002374  pc 0.576 <- w23 NFA_reg 8.934  DISMISSED
w07 CC_recent  (1660,256)  k 6  n_old 3 pe 0.002951  pc 0.170 <- w33 NFA_reg 45.09  no
w25 MLO_recent (2227,876)  k 20 n_old 6 pe 0.003181  pc 0.000 <- w27 NFA_reg 311.3  no
w34 CC_recent  (1767,1648) k 3  n_old 2 pe 0.004297  pc 0.750 <- w37 NFA_reg 0.4076 DISMISSED
w13 CC_recent  (2212,992)  k 5  n_old 3 pe 0.00556   pc 0.186 <- w30 NFA_reg 0.4244 no
w02 CC_recent  (1520,625)  k 9  n_old 4 pe 0.006778  pc 0.299 <- w26 NFA_reg 79.24  no
w12 CC_recent  (1332,2607) k 5  n_old 3 pe 0.006829  pc 0.162 <- w18 NFA_reg 2.163  no
w03 CC_recent  (1209,288)  k 6  n_old 3 pe 0.00809   pc 0.281 <- w16 NFA_reg 417.1  no
w34 MLO_recent (2180,1460) k 4  n_old 3 pe 0.008864  pc 0.611 <- w36 NFA_reg 57.85  DISMISSED
w25 CC_recent  (2100,1234) k 5  n_old 3 pe 0.009429  pc 0.378 <- w12 NFA_reg 5.58   no
w14 MLO_recent (2386,1298) k 6  n_old 2 pe 0.009433  pc 0.737 <- w37 NFA_reg 5.139  DISMISSED
```
Of these, NFA_reg <= 1: w23 MLO <- w09 (not dismissed), w34 CC (1767,1648) <- w37 (dismissed), w13 CC <- w30 (not dismissed).

Histogram of the lab's pe in the writer's P_A bins:
- all 2331: pe=1: 1133; [0.1,1): 1084; [0.01,0.1): 88; [0.005,0.01): 7; [0.001,0.005): 10; [1e-4,1e-3): 4; [1e-5,1e-4): 2; [0,1e-5): 3
- NFA_reg <= 1 (231): pe=1: 100; [0.1,1): 118; [0.01,0.1): 10; [0.005,0.01): 1; [0.001,0.005): 1; [1e-4,1e-3): 0; [1e-5,1e-4): 0; [0,1e-5): 1
- For comparison, the final operator's P_e on all 2331: 2020; 284; 25; 1; 1; 0; 0; 0.

Own pairs (c), lab operator: 29 groups, 4 dismissed (the final dismisses 2).
- Dismissed (centre, NFA_reg, k, n_old, pe, pc):
  - w09 CC (900,194): NFA_reg 0.042, k 4, n_old 4, pe 7.06e-05, pc 1.000
  - w25 CC (2100,1234): NFA_reg 0.0084, k 5, n_old 5, pe 3.63e-04, pc 1.000
  - w38 CC (1855,2886): NFA_reg 3.6e-10, k 3, n_old 3, pe 2.13e-03, pc 1.000
  - w38 MLO (2303,2667): NFA_reg 2.3e-10, k 3, n_old 3, pe 8.75e-04, pc 1.000
- Other groups with pe <= 0.01 that were not dismissed (pc <= 0.5): w23 CC (1386,2475), k 11, n_old 4, pe 0.00228, pc 0.007.
- The full table (centre, k, n_old, pe, pc, dismissed for all 29) is in `H4/analyse.txt` and in `H4/m_time_lab.txt` section (c).

## 5. Final operator: P_A and P_B separately (rows of (c) and (d) of the reproduced run)
| set | n | P_A <= 0.01 | P_B <= 0.01 | min(10 P_A, P_B/0.9) <= 0.01 |
|---|---|---|---|---|
| own (c) | 29 | 3 | 1 | 3 |
| foreign, all | 2331 | 4 | 1 | 1 |
| foreign, NFA_reg <= 1 | 228 | 1 | 0 | 0 |

Foreign cases:
- P_A <= 0.01:
  - w13 CC (2212,992) <- w30: NFA_reg 0.434, P_A 0.008667, P_B 1
  - w19 CC (971,3291) <- w36: NFA_reg 5.148, P_A 0.002167, P_B 1 (dismissed by the final)
  - w28 CC (2184,128) <- w23: NFA_reg 232.5, P_A 0.003895, P_B 1
  - w34 CC (2069,1566) <- w21: NFA_reg 15.9, P_A 0.008491, P_B 1
- P_B <= 0.01, and also the only case with min(10 P_A, P_B/0.9) <= 0.01:
  - w38 MLO (2303,2667) <- w18: NFA_reg 1.787, P_A 0.05593, P_B 0.006109, criterion 0.006788
- Of these, NFA_reg <= 1: only w13 CC <- w30, by P_A alone.

Own cases:
- P_A <= 0.01: w09 CC (900,194) P_A 1.17e-4; w23 CC (1386,2475) P_A 0.00495; w25 CC (2100,1234) P_A 7.23e-4
- P_B <= 0.01: w38 CC (1855,2886) P_B 0.00841, P_A 0.5002
- min(10 P_A, P_B/0.9) <= 0.01: w09 CC (0.001165), w25 CC (0.007232), w38 CC (0.009345)

## Not done
- Nothing in the task was skipped.
- I did not run `op_lab` on runs/final internals; it was not needed because (b) ran on runs/lab.
