# Group anatomy of the final operator (Reviewer M2, round 2)
**What this is.** A measurement of what the groups answered by the final operator are made of: own-score objects, bodies, marks, paint. It is **not a proposal**: the "requirements" in Summary 2 are hypothetical filters, used only to show which groups depend on which kind of member. Nothing was tuned, and no operator constant was changed.

**Commands** (run from the lab root, with `PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1`, 2 processes, front end not re-run):
```
python reviews/M2/ga_run.py w01 w03 ... w37 &  python reviews/M2/ga_run.py w02 w04 ... w38   # -> /tmp/M2/ga/<w>.pkl (~30 s/woman)
python reviews/M2/ga_tab.py > /tmp/M2/ga_tables.md                                            # tables below (appended verbatim)
```
- `ga_run.py` runs the final operator on the lab's grain cache `work/r2/gr_x1`, the same way `work/scripts/r2_run.py` does. It uses a byte copy of `operators/final` placed in `/tmp/M2/ga_op`, so numba cannot write a cache into the lab. Apart from docstrings, its code is identical to `work/r2/op_F` and `operators/r2`. The script wraps `operator.answer` and `views.pairs` only to *record* things: the answered groups with their member indices, the candidates that survive the time rules, and their pair scores. It also saves `LOG`, `DISMISSED`, and the object table of each image (seed, S, body, area).
- Check: every answered region (centroid of the drawn label, final score) on all 152 images matches `work/r2/out_FINAL` exactly (assert in `ga_tab.py`).

**Definitions and assumptions (read before the tables)**
- **k**: number of members counted by the group test, `groups.best_discs` (asserted equal to `len(mem)`). **r, s**: radius and threshold level of the *winning test*. This is the (r, s) with the smallest NFA at the chosen centre. The operator stores it with the group, so I did not infer it. **single** = −log10 NFA of the group; **final** = the operator's final score. For the two new-body answers (w18), k = 1, r = body radius, and s = the body's own S.
- **path**:
  - `single` = single-image allowance passes alone (single − log10 4 ≥ 0); `(+pair)` = a view pair raised the final score as well;
  - `view pair` = passes only through the pair;
  - `new body` = K10.
- **time rule**:
  - `reg` = registration NFA ≤ 1, so the registered rule applies (n_old/new/gone, P_e, P_c from `Pair.group`);
  - `unreg` = exams not registered, so the frame rules (stable, old) applied and the group passed;
  - dismissed groups show the rule that removed them.
- **Member composition**:
  - **own** = own score S ≥ ln 7. S is the score from `particles.objects`, before any promotion.
  - **body** = the object has a body (`ib ≥ 0`). `geo['bodies']` holds only the bodies that passed the existence test N·exp(−(G*−G0)/b) ≤ 1.
  - **b&own** = both of the above.
  - **marks** = S < ln 7; in brackets, how many of them have S < 0.
  - **paint** = members whose seed is within 4 px of `mc_mask`. This uses `objlib.py`'s rule (4 iterations of binary dilation, i.e. city-block distance), not the Euclidean 4 px of `r2_errors.py`.
  - **body mm2** = sum over members of the filled extent of the main body (`Aef`·px²), as in `temporal.places` and `objlib.A`.
  - **cal/prom** = members at the operator's member threshold (`groups.members`, μ ≤ 1) / how many of those have S < ln 7, i.e. are promoted (definition of `r2_members.py`). Note that `cal` can differ from the k test members.
- **TARGET / FALSE**:
  - Answered regions: the `evalreg.evaluate` rule, using drawn-label centroids. The nearest target within 2 mm counts; when several regions could find one target, the highest score gets it. So w25 MLO (2599,1100), the second answer inside a target already found, is FALSE.
  - Dismissed groups: TARGET if the group centroid lies within 2 mm of a target.
- **Prior regions, "paint"**: at least one member on paint. This is my definition; the lab has no label for prior regions.
- **Summary 2**:
  - The requirements are applied to the k ≥ 3 groups only. The two new-body answers, w18 CC and w18 MLO (both TARGET), are left untouched. They pass "n_own ≥ 1" and "n_body ≥ 1" by construction, and would fail both "≥ 2" requirements by construction. Applying those requirements to them would add 2 missed targets and missed woman w18.
  - Two columns. "Filter only" removes failing answers from the final answers. "Pairs re-computed" re-runs the stages after the time rules: failing candidates are neither answered nor used as pair partners; the one-to-one pairing is redone by decreasing pair score; the new-body proximity test is redone. The candidates and pair NFAs are the ones captured from the operator. Sanity check: with no requirement, this re-computation reproduces the 48 answers and 5 / 14 / 0 / 2.
  - The two columns differ in one place. Under "n_own ≥ 2", "n_body ≥ 1" and the combined requirement, w23 MLO (2616,951) (FALSE) loses its pair lift (alone −0.09), because its partner w23 CC (1987,1229) fails.
  - Counts are given as: targets missed / false regions / women with a target missed / women without a target who are answered.
- **Not reproduced / caveats**: nothing failed to reproduce. The 7 dismissed groups are exactly the 7 expected:
  - registered rule "UNCHANGED": w09 CC, w25 CC, w38 CC, w38 MLO;
  - frame rule "old": w08 CC, w34 CC;
  - frame rule "stable": w30 CC.
- **Logs**: `k9_log_X1d.txt` and `r2_members_X1d.txt` come from run X1d, not FINAL, so I used none of their numbers; everything here comes from the captured FINAL run.
## Headline
- **Summary 1**:
  - FALSE regions are over-represented among groups with no own-score member: n_own = 0 is 2 TARGET vs 4 FALSE, and n_body = 0 is 3 TARGET vs 6 FALSE.
  - Groups with n_own ≥ 3 are 21 TARGET vs 4 FALSE. All 4 of those FALSE groups lie largely on paint, i.e. painted calcium that was not circled: w14 MLO, w23 CC (2466,1165), w23 MLO (2616,951), w25 MLO (2599,1100).
  - By threshold level s: at s = −3 there are 14 TARGET / 10 FALSE; at s ≥ −1.5, 20 TARGET / 4 FALSE.
- **Summary 2** (pairs re-computed):

| requirement | missed / false / women missed / false women | target regions lost |
|---|---|---|
| n_own ≥ 1 | 7 / 10 / 2 / 1 | w08 MLO, w11 CC |
| n_body ≥ 1 | 8 / 7 / 2 / 1 | w02 MLO (1956,524), w08 MLO, w11 CC |
| n_own + n_body_not_own ≥ 2 | 10 / 4 / 3 / 0 | w02 MLO (1956,524), w03 CC, w08 MLO, w11 CC, w17 MLO (2523,1456) |
| n_own ≥ 2 | 11 / 3 / 3 / 0 | the five above plus w14 MLO (2675,360) |

  The two targets made only of marks, w08 MLO and w11 CC, are the only target regions of women w08 and w11 found on the recent images.
- **Summary 3**: all 6 prior regions with no body are off paint; 4 of the 5 prior regions with n_own = 0 are off paint.
## Reproduction
Recent answered groups: 48 (34 TARGET, 14 FALSE); counts: 5 missed / 14 false / 0 women missed  / 2 false women w12 w13.
Groups dismissed by a time rule: 7. Prior answered regions: 30. Every answered region (place, score) equals work/r2/out_FINAL.
Re-computation of pairs/new bodies with no requirement: 48 answers, 5 missed / 14 false / 0 women missed  / 2 false women w12 w13 (sanity check).

### (a) Recent answered regions (48)
| group | k | r mm | s | single | final | path | time rule | label | own | body | b&own | marks (<0) | paint | max S | med S | body mm2 | cal/prom |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| w01CC(2128,2962) | 4 | 2.0 | 3.0 | 2.67 | 2.07 | single | unreg (NFA 24): frame rules passed | TARGET | 4 | 4 | 4 | 0 (0) | 2 | 16.9 | 9.3 | 1.98 | 4/0 |
| w02CC(1520,625) | 9 | 8.0 | -1.5 | 1.16 | 5.87 | single(+pair) | unreg (NFA 1.3): frame rules passed | TARGET | 2 | 3 | 2 | 7 (4) | 4 | 5.6 | 0.0 | 0.92 | 9/7 |
| w02MLO(1956,524) | 9 | 2.8 | -3.0 | 5.91 | 5.87 | single(+pair) | unreg (NFA 33): frame rules passed | TARGET | 1 | 0 | 0 | 8 (5) | 3 | 2.8 | -1.1 | 0.00 | 9/8 |
| w02MLO(225,481) | 7 | 5.6 | -3.0 | 1.26 | 0.66 | single | unreg (NFA 33): frame rules passed | FALSE | 0 | 0 | 0 | 7 (7) | 0 | -1.1 | -2.5 | 0.00 | 7/7 |
| w03CC(1209,288) | 6 | 4.0 | -1.5 | 0.92 | 0.32 | single | reg 0.089: old 0 new 6 gone 0, Pe 1 Pc 0.0026 | TARGET | 1 | 1 | 1 | 5 (4) | 3 | 2.9 | -0.3 | 0.05 | 6/5 |
| w07CC(1660,256) | 6 | 1.4 | -1.5 | 6.05 | 5.45 | single | unreg (NFA 64): frame rules passed | TARGET | 2 | 3 | 2 | 4 (1) | 5 | 5.3 | 1.4 | 0.37 | 6/4 |
| w07MLO(2612,98) | 11 | 2.8 | -1.5 | 11.16 | 10.56 | single | unreg (NFA 10): frame rules passed | TARGET | 7 | 8 | 7 | 4 (2) | 6 | 24.3 | 2.5 | 1.52 | 11/4 |
| w08MLO(2623,1320) | 4 | 1.0 | -3.0 | 3.39 | 2.79 | single | reg 0.74: old 0 new 4 gone 0, Pe 1 Pc 0.029 | TARGET | 0 | 0 | 0 | 4 (4) | 4 | -1.8 | -2.3 | 0.00 | 4/4 |
| w09CC(1812,1464) | 6 | 2.8 | -3.0 | 1.50 | 0.90 | single | reg 0.042: old 1 new 5 gone 0, Pe 0.71 Pc 0.014 | FALSE | 0 | 0 | 0 | 6 (5) | 0 | 0.3 | -2.1 | 0.00 | 6/6 |
| w09MLO(2024,428) | 3 | 2.8 | 9.0 | 0.83 | 0.23 | single | reg 0.92: old 0 new 3 gone 0, Pe 1 Pc 0.016 | TARGET | 3 | 3 | 3 | 0 (0) | 2 | 23.2 | 17.6 | 3.28 | 3/0 |
| w11CC(2514,833) | 6 | 1.4 | -3.0 | 4.97 | 4.36 | single | unreg (NFA 3.1): frame rules passed | TARGET | 0 | 0 | 0 | 6 (6) | 5 | -1.6 | -2.2 | 0.00 | 6/6 |
| w12CC(1332,2607) | 5 | 2.0 | -3.0 | 0.80 | 0.63 | single(+pair) | reg 0.024: old 2 new 3 gone 0, Pe 0.21 Pc 0.12 | FALSE | 1 | 1 | 1 | 4 (4) | 0 | 3.2 | -1.1 | 0.02 | 5/4 |
| w12CC(3320,2846) | 3 | 1.0 | -1.5 | 0.73 | 0.13 | single | reg 0.024: old 2 new 1 gone 0, Pe 0.11 Pc 0.41 | FALSE | 1 | 0 | 0 | 2 (1) | 0 | 3.1 | 0.8 | 0.00 | 3/2 |
| w12MLO(2566,2646) | 3 | 1.0 | -1.5 | 0.27 | 0.63 | view pair | unreg (NFA 3.5): frame rules passed | FALSE | 0 | 0 | 0 | 3 (3) | 0 | -0.8 | -0.9 | 0.00 | 3/3 |
| w13CC(3089,56) | 9 | 5.6 | -3.0 | 2.65 | 2.05 | single | unreg (NFA 1.1e+02): frame rules passed | FALSE | 0 | 0 | 0 | 9 (9) | 0 | -0.2 | -1.9 | 0.00 | 9/9 |
| w14CC(1964,439) | 13 | 4.0 | -1.5 | 11.27 | 17.72 | single(+pair) | reg 0.32: old 0 new 13 gone 0, Pe 1 Pc 6e-05 | TARGET | 2 | 3 | 2 | 11 (7) | 2 | 11.2 | -0.1 | 0.32 | 13/11 |
| w14MLO(2675,360) | 16 | 5.6 | -3.0 | 8.07 | 17.72 | single(+pair) | unreg (NFA 44): frame rules passed | TARGET | 1 | 2 | 1 | 15 (11) | 7 | 9.4 | -1.7 | 0.17 | 16/15 |
| w14MLO(2759,1058) | 4 | 4.0 | 3.0 | 1.23 | 0.63 | single | unreg (NFA 44): frame rules passed | FALSE | 4 | 3 | 3 | 0 (0) | 3 | 7.4 | 4.4 | 0.20 | 4/0 |
| w15CC(1421,2465) | 15 | 4.0 | -3.0 | 11.08 | 10.48 | single | unreg (NFA 7.5): frame rules passed | TARGET | 5 | 5 | 4 | 10 (9) | 14 | 13.5 | -0.3 | 0.50 | 15/10 |
| w15MLO(1759,2260) | 13 | 4.0 | -3.0 | 7.79 | 7.19 | single | unreg (NFA 1.3): frame rules passed | TARGET | 2 | 2 | 1 | 11 (7) | 12 | 4.0 | -0.6 | 0.20 | 13/11 |
| w17CC(1692,1508) | 7 | 2.0 | -1.5 | 2.94 | 5.96 | single(+pair) | reg 1.1e-05: old 0 new 7 gone 0, Pe 1 Pc 0.0078 | TARGET | 3 | 4 | 3 | 4 (2) | 4 | 7.6 | 1.8 | 0.47 | 7/4 |
| w17MLO(2523,1456) | 7 | 1.4 | -3.0 | 3.48 | 5.96 | single(+pair) | reg 0.0069: old 2 new 5 gone 0, Pe 0.67 Pc 0.041 | TARGET | 1 | 1 | 1 | 6 (4) | 6 | 4.5 | -0.2 | 0.14 | 7/6 |
| w17MLO(1501,1854) | 7 | 5.6 | -3.0 | 0.78 | 0.18 | single | reg 0.0069: old 0 new 7 gone 0, Pe 1 Pc 0.011 | FALSE | 1 | 1 | 1 | 6 (6) | 1 | 15.9 | -2.4 | 0.28 | 7/6 |
| w18CC(1437,2046) | 1 | 1.6 | 7.3 | 0.13 | 0.13 | new body | new body, reg NFA 0.00013 | TARGET | 1 | 1 | 1 | 0 (0) | 1 | 7.3 | 7.3 | 7.96 | 0/0 |
| w18MLO(1980,2208) | 1 | 1.7 | 17.5 | 0.13 | 0.13 | new body | new body, reg NFA 2.2e-08 | TARGET | 1 | 1 | 1 | 0 (0) | 1 | 17.5 | 17.5 | 9.09 | 0/0 |
| w19CC(971,3291) | 4 | 1.4 | 3.0 | 2.37 | 1.77 | single | unreg (NFA 8.2): frame rules passed | TARGET | 4 | 4 | 4 | 0 (0) | 4 | 17.5 | 3.6 | 0.63 | 4/0 |
| w19MLO(1352,2948) | 7 | 2.8 | -1.5 | 3.41 | 2.81 | single | unreg (NFA 2.6e+02): frame rules passed | TARGET | 5 | 5 | 5 | 2 (2) | 3 | 21.0 | 7.0 | 1.57 | 7/2 |
| w21CC(1244,514) | 11 | 8.0 | -3.0 | 3.14 | 8.03 | single(+pair) | unreg (NFA 3.5): frame rules passed | TARGET | 2 | 3 | 2 | 9 (7) | 8 | 5.0 | -0.6 | 0.29 | 11/9 |
| w21MLO(1936,455) | 14 | 4.0 | -3.0 | 6.18 | 8.03 | single(+pair) | unreg (NFA 1.8): frame rules passed | TARGET | 5 | 6 | 5 | 9 (5) | 14 | 9.7 | 0.4 | 0.50 | 14/9 |
| w23CC(1386,2475) | 11 | 5.6 | -3.0 | 7.18 | 15.17 | single(+pair) | reg 0.58: old 4 new 7 gone 0, Pe 0.0023 Pc 0.0069 | TARGET | 8 | 8 | 8 | 3 (2) | 10 | 11.3 | 3.6 | 8.61 | 11/3 |
| w23CC(2466,1165) | 11 | 5.6 | -3.0 | 1.49 | 0.88 | single | reg 0.58: old 2 new 9 gone 2, Pe 0.48 Pc 0.028 | FALSE | 7 | 8 | 7 | 4 (3) | 7 | 14.1 | 4.2 | 6.77 | 11/4 |
| w23CC(1987,1229) | 10 | 8.0 | -3.0 | 0.28 | 1.35 | view pair | reg 0.58: old 1 new 10 gone 0, Pe 0.48 Pc 0.00066 | FALSE | 1 | 0 | 0 | 9 (9) | 0 | 2.5 | -2.3 | 0.00 | 2/1 |
| w23MLO(1829,2114) | 14 | 5.6 | -3.0 | 9.34 | 15.17 | single(+pair) | unreg (NFA 1.3): frame rules passed | TARGET | 10 | 10 | 10 | 4 (3) | 14 | 23.2 | 8.8 | 23.23 | 14/4 |
| w23MLO(2616,951) | 6 | 8.0 | 0.0 | 0.52 | 1.35 | view pair | unreg (NFA 1.3): frame rules passed | FALSE | 5 | 6 | 5 | 1 (0) | 5 | 16.7 | 6.1 | 8.51 | 6/1 |
| w25CC(1925,876) | 16 | 4.0 | -1.5 | 13.21 | 19.19 | single(+pair) | reg 0.0084: old 1 new 15 gone 0, Pe 0.91 Pc 4e-05 | TARGET | 7 | 6 | 6 | 9 (4) | 15 | 7.5 | 1.1 | 0.35 | 16/9 |
| w25CC(2317,1072) | 13 | 5.6 | -1.5 | 4.31 | 5.32 | single(+pair) | reg 0.0084: old 7 new 6 gone 0, Pe 0.015 Pc 0.038 | TARGET | 6 | 5 | 5 | 7 (5) | 13 | 11.0 | 1.4 | 2.17 | 13/7 |
| w25MLO(2227,876) | 18 | 8.0 | -3.0 | 7.45 | 19.19 | single(+pair) | reg 0.012: old 2 new 18 gone 3, Pe 0.56 Pc 0.019 | TARGET | 7 | 9 | 7 | 11 (9) | 14 | 14.2 | 0.3 | 0.72 | 18/11 |
| w25MLO(2536,887) | 13 | 5.6 | -3.0 | 2.00 | 5.32 | single(+pair) | reg 0.012: old 4 new 9 gone 0, Pe 0.038 Pc 0.017 | TARGET | 5 | 5 | 5 | 8 (7) | 10 | 8.6 | -0.7 | 0.95 | 6/1 |
| w25MLO(2599,1100) | 13 | 8.0 | -3.0 | 1.85 | 1.25 | single | reg 0.012: old 1 new 13 gone 0, Pe 0.89 Pc 0.0022 | FALSE | 5 | 5 | 5 | 8 (6) | 11 | 9.2 | 0.9 | 0.58 | 9/4 |
| w27CC(1804,1790) | 6 | 2.8 | -1.5 | 2.52 | 3.37 | single(+pair) | unreg (NFA 1.7): frame rules passed | TARGET | 4 | 5 | 4 | 2 (1) | 2 | 12.5 | 2.1 | 0.42 | 6/2 |
| w27MLO(2187,1477) | 5 | 2.0 | -3.0 | 1.48 | 3.37 | single(+pair) | reg 0.62: old 2 new 3 gone 0, Pe 0.053 Pc 0.15 | TARGET | 3 | 1 | 1 | 2 (2) | 2 | 3.9 | 2.0 | 0.05 | 5/2 |
| w28CC(2159,631) | 7 | 4.0 | -1.5 | 4.89 | 5.48 | single(+pair) | reg 0.005: old 1 new 6 gone 0, Pe 0.38 Pc 0.0058 | TARGET | 4 | 4 | 4 | 3 (2) | 3 | 8.4 | 3.9 | 1.38 | 7/3 |
| w28CC(2184,128) | 12 | 8.0 | -3.0 | 1.25 | 0.65 | single | reg 0.005: old 3 new 8 gone 0, Pe 0.058 Pc 0.0029 | FALSE | 1 | 4 | 0 | 11 (4) | 0 | 2.6 | 0.4 | 0.17 | 12/11 |
| w28MLO(2230,862) | 5 | 4.0 | -1.5 | 1.59 | 5.48 | single(+pair) | unreg (NFA 12): frame rules passed | TARGET | 3 | 3 | 2 | 2 (1) | 4 | 15.5 | 2.5 | 0.81 | 5/2 |
| w31CC(1646,2659) | 3 | 4.0 | 1.5 | 0.43 | 0.42 | view pair | unreg (NFA 6.4): frame rules passed | TARGET | 3 | 3 | 3 | 0 (0) | 3 | 12.2 | 3.7 | 2.01 | 3/0 |
| w31MLO(2655,2565) | 3 | 4.0 | 6.0 | 0.31 | 0.42 | view pair | unreg (NFA 2.3): frame rules passed | TARGET | 3 | 3 | 3 | 0 (0) | 3 | 15.0 | 11.0 | 1.10 | 3/0 |
| w34CC(2069,1566) | 4 | 2.0 | -3.0 | 0.59 | 3.09 | view pair | unreg (NFA 1.2): frame rules passed | FALSE | 1 | 1 | 1 | 3 (3) | 0 | 2.3 | -1.5 | 0.24 | 4/3 |
| w34MLO(2180,1460) | 4 | 2.0 | 1.5 | 3.03 | 3.09 | single(+pair) | reg 0.0019: old 0 new 4 gone 0, Pe 1 Pc 0.016 | TARGET | 4 | 4 | 4 | 0 (0) | 3 | 15.3 | 9.0 | 1.25 | 4/0 |

### (b) Recent groups dismissed by a time rule (7)
| group | k | r mm | s | single | final | path | time rule | label | own | body | b&own | marks (<0) | paint | max S | med S | body mm2 | cal/prom |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| w08CC(2806,1210) | 3 | 1.4 | 0.0 | 1.62 | - | (alone 1.02) | frame rule old (unreg, NFA 1.5) | TARGET | 2 | 2 | 2 | 1 (0) | 3 | 3.4 | 2.5 | 0.97 | 3/1 |
| w09CC(900,194) | 4 | 2.8 | -1.5 | 1.87 | - | (alone 1.26) | reg 0.042 UNCHANGED: old 4 new 0 gone 0, Pe 7.1e-05 Pc 1 | TARGET | 2 | 2 | 1 | 2 (1) | 4 | 10.5 | 2.2 | 3.49 | 4/2 |
| w25CC(2100,1234) | 5 | 2.8 | -1.5 | 3.62 | - | (alone 3.02) | reg 0.0084 UNCHANGED: old 5 new 0 gone 0, Pe 0.00036 Pc 1 | FALSE | 3 | 4 | 3 | 2 (1) | 3 | 9.3 | 4.3 | 0.18 | 5/2 |
| w30CC(1349,840) | 3 | 1.4 | 0.0 | 0.74 | - | (alone 0.14) | frame rule stable (unreg, NFA 11) | FALSE | 2 | 3 | 2 | 1 (0) | 0 | 10.1 | 3.9 | 0.20 | 3/1 |
| w34CC(1767,1648) | 3 | 2.0 | 1.5 | 1.20 | - | (alone 0.59) | frame rule old (unreg, NFA 1.2) | FALSE | 2 | 2 | 2 | 1 (0) | 3 | 7.3 | 4.9 | 1.14 | 3/1 |
| w38CC(1855,2886) | 3 | 1.4 | 1.5 | 0.96 | - | (alone 0.36) | reg 3.6e-10 UNCHANGED: old 3 new 0 gone 0, Pe 0.0021 Pc 1 | FALSE | 3 | 3 | 3 | 0 (0) | 3 | 8.9 | 4.1 | 1.70 | 3/0 |
| w38MLO(2303,2667) | 3 | 2.0 | 0.0 | 0.53 | - | (alone -0.08) | reg 2.3e-10 UNCHANGED: old 3 new 0 gone 0, Pe 0.00087 Pc 1 | FALSE | 2 | 3 | 2 | 1 (0) | 3 | 11.3 | 6.7 | 0.80 | 3/1 |

### (c) Prior answered regions (30); label = at least one member on paint
| group | k | r mm | s | single | final | path | time rule | label | own | body | b&own | marks (<0) | paint | max S | med S | body mm2 | cal/prom |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| w03CC(1773,866) | 3 | 1.4 | -1.5 | 0.05 | 0.54 | view pair | - | no paint | 1 | 0 | 0 | 2 (1) | 0 | 2.0 | 1.5 | 0.00 | 3/2 |
| w03MLO(2558,840) | 7 | 5.6 | -1.5 | 0.74 | 0.54 | single(+pair) | - | no paint | 2 | 3 | 2 | 5 (2) | 0 | 3.8 | 0.8 | 0.15 | 7/5 |
| w05CC(1963,1388) | 12 | 8.0 | -3.0 | 0.69 | 0.09 | single | - | no paint | 1 | 0 | 0 | 11 (9) | 0 | 2.1 | -1.8 | 0.00 | 5/4 |
| w08CC(2633,1140) | 4 | 2.0 | -3.0 | 1.12 | 0.52 | single | - | paint | 2 | 2 | 2 | 2 (2) | 2 | 12.0 | 0.8 | 0.21 | 4/2 |
| w09CC(1091,276) | 5 | 4.0 | -1.5 | 2.40 | 1.82 | single(+pair) | - | paint | 3 | 3 | 2 | 2 (1) | 4 | 5.4 | 2.9 | 1.65 | 5/2 |
| w09MLO(2013,407) | 3 | 2.8 | -1.5 | 0.17 | 1.82 | view pair | - | paint | 1 | 2 | 1 | 2 (1) | 2 | 4.9 | 1.4 | 1.70 | 3/2 |
| w10CC(1316,2143) | 3 | 2.8 | 1.5 | 0.75 | 0.15 | single | - | paint | 3 | 3 | 3 | 0 (0) | 3 | 20.4 | 12.7 | 2.24 | 3/0 |
| w11CC(2717,844) | 3 | 2.0 | 0.0 | 0.64 | 0.04 | single | - | paint | 1 | 1 | 1 | 2 (0) | 1 | 7.5 | 1.9 | 0.14 | 3/2 |
| w14CC(1814,1356) | 7 | 2.0 | -3.0 | 3.20 | 4.68 | single(+pair) | - | paint | 4 | 4 | 4 | 3 (2) | 2 | 13.1 | 4.1 | 0.34 | 7/3 |
| w14CC(1344,713) | 5 | 2.8 | -3.0 | 0.19 | 1.54 | view pair | - | no paint | 0 | 0 | 0 | 5 (4) | 0 | 1.6 | -1.8 | 0.00 | 5/5 |
| w14MLO(2309,1334) | 5 | 2.0 | -1.5 | 2.34 | 4.68 | single(+pair) | - | paint | 3 | 3 | 3 | 2 (2) | 4 | 11.5 | 3.0 | 0.11 | 5/2 |
| w14MLO(2003,623) | 6 | 2.8 | -3.0 | 2.07 | 1.54 | single(+pair) | - | no paint | 0 | 0 | 0 | 6 (6) | 0 | -0.1 | -1.6 | 0.00 | 6/6 |
| w15CC(1471,2312) | 9 | 2.8 | -3.0 | 5.96 | 8.63 | single(+pair) | - | paint | 0 | 3 | 0 | 9 (4) | 9 | 1.9 | 0.3 | 0.16 | 9/9 |
| w15MLO(1991,2206) | 14 | 8.0 | -3.0 | 3.82 | 8.63 | single(+pair) | - | paint | 1 | 1 | 0 | 13 (9) | 12 | 2.8 | -0.4 | 0.05 | 14/13 |
| w21CC(2268,1342) | 3 | 1.0 | 0.0 | 2.00 | 1.40 | single | - | paint | 1 | 3 | 1 | 2 (0) | 3 | 9.9 | 1.7 | 2.91 | 3/2 |
| w21MLO(1906,487) | 9 | 4.0 | -3.0 | 4.63 | 4.03 | single | - | paint | 1 | 2 | 1 | 8 (7) | 2 | 3.0 | -1.5 | 0.07 | 9/8 |
| w23CC(1455,2663) | 3 | 4.0 | 1.5 | 0.31 | 0.85 | view pair | - | paint | 3 | 3 | 3 | 0 (0) | 3 | 5.5 | 5.0 | 1.56 | 3/0 |
| w23MLO(689,2231) | 5 | 2.8 | -3.0 | 0.92 | 0.85 | single(+pair) | - | no paint | 0 | 0 | 0 | 5 (5) | 0 | -1.1 | -2.7 | 0.00 | 5/5 |
| w25CC(2443,1381) | 6 | 2.8 | -1.5 | 2.65 | 2.80 | single(+pair) | - | paint | 2 | 2 | 2 | 4 (2) | 6 | 6.9 | 0.4 | 0.27 | 6/4 |
| w25CC(2251,924) | 5 | 2.0 | -1.5 | 2.47 | 1.87 | single | - | paint | 1 | 2 | 0 | 4 (1) | 3 | 2.6 | 0.1 | 0.13 | 5/4 |
| w25CC(2649,1204) | 7 | 4.0 | -3.0 | 0.66 | 0.05 | single | - | paint | 1 | 2 | 1 | 6 (5) | 4 | 8.0 | -0.7 | 0.39 | 7/6 |
| w25MLO(2834,1214) | 4 | 2.8 | -1.5 | 0.76 | 2.80 | single(+pair) | - | paint | 1 | 1 | 1 | 3 (3) | 2 | 3.8 | -0.3 | 0.11 | 4/3 |
| w26CC(1672,1466) | 4 | 2.8 | 0.0 | 2.33 | 1.73 | single | - | paint | 2 | 4 | 2 | 2 (0) | 4 | 5.7 | 3.4 | 5.32 | 4/2 |
| w27CC(2155,2930) | 3 | 2.0 | 1.5 | 1.51 | 0.91 | single | - | paint | 2 | 2 | 1 | 1 (0) | 3 | 9.1 | 5.8 | 3.99 | 3/1 |
| w30CC(1464,850) | 3 | 1.4 | 1.5 | 2.13 | 1.96 | single(+pair) | - | paint | 3 | 3 | 3 | 0 (0) | 1 | 13.6 | 7.7 | 0.15 | 3/0 |
| w30MLO(2326,684) | 3 | 1.4 | -1.5 | 0.62 | 1.96 | single(+pair) | - | paint | 1 | 2 | 1 | 2 (1) | 1 | 7.2 | 0.2 | 0.15 | 3/2 |
| w31CC(3232,3269) | 5 | 1.4 | -3.0 | 1.28 | 1.14 | single(+pair) | - | no paint | 0 | 0 | 0 | 5 (4) | 0 | 0.2 | -1.9 | 0.00 | 5/5 |
| w31MLO(918,2826) | 4 | 2.0 | -3.0 | 0.08 | 1.14 | view pair | - | no paint | 1 | 2 | 1 | 3 (2) | 0 | 6.7 | -0.8 | 0.38 | 4/3 |
| w36CC(1127,332) | 7 | 2.0 | -3.0 | 4.36 | 3.76 | single | - | no paint | 2 | 2 | 2 | 5 (4) | 0 | 4.8 | -0.6 | 0.05 | 7/5 |
| w36MLO(1728,944) | 3 | 1.4 | 0.0 | 0.70 | 0.10 | single | - | no paint | 1 | 3 | 1 | 2 (0) | 0 | 6.3 | 0.6 | 0.67 | 3/2 |

## Summary 1: recent answered regions, TARGET vs FALSE
**Recent answered by n_own**
| n_own | TARGET | FALSE | groups (cells with <= 8) |
|---|---|---|---|
| 0 | 2 | 4 | TARGET: w08MLO(2623,1320), w11CC(2514,833); FALSE: w02MLO(225,481), w09CC(1812,1464), w12MLO(2566,2646), w13CC(3089,56) |
| 1 | 6 | 6 | TARGET: w02MLO(1956,524), w03CC(1209,288), w14MLO(2675,360), w17MLO(2523,1456), w18CC(1437,2046), w18MLO(1980,2208); FALSE: w12CC(1332,2607), w12CC(3320,2846), w17MLO(1501,1854), w23CC(1987,1229), w28CC(2184,128), w34CC(2069,1566) |
| 2 | 5 | 0 | TARGET: w02CC(1520,625), w07CC(1660,256), w14CC(1964,439), w15MLO(1759,2260), w21CC(1244,514) |
| >=3 | 21 | 4 | FALSE: w14MLO(2759,1058), w23CC(2466,1165), w23MLO(2616,951), w25MLO(2599,1100) |

**Recent answered by n_body**
| n_body | TARGET | FALSE | groups (cells with <= 8) |
|---|---|---|---|
| 0 | 3 | 6 | TARGET: w02MLO(1956,524), w08MLO(2623,1320), w11CC(2514,833); FALSE: w02MLO(225,481), w09CC(1812,1464), w12CC(3320,2846), w12MLO(2566,2646), w13CC(3089,56), w23CC(1987,1229) |
| 1 | 5 | 3 | TARGET: w03CC(1209,288), w17MLO(2523,1456), w18CC(1437,2046), w18MLO(1980,2208), w27MLO(2187,1477); FALSE: w12CC(1332,2607), w17MLO(1501,1854), w34CC(2069,1566) |
| 2 | 2 | 0 | TARGET: w14MLO(2675,360), w15MLO(1759,2260) |
| >=3 | 24 | 5 | FALSE: w14MLO(2759,1058), w23CC(2466,1165), w23MLO(2616,951), w25MLO(2599,1100), w28CC(2184,128) |

**Recent answered by s**
| s | TARGET | FALSE | groups (cells with <= 8) |
|---|---|---|---|
| -3.0 | 14 | 10 |  |
| -1.5 | 12 | 2 | FALSE: w12CC(3320,2846), w12MLO(2566,2646) |
| 0.0 | 0 | 1 | FALSE: w23MLO(2616,951) |
| 1.5 | 2 | 0 | TARGET: w31CC(1646,2659), w34MLO(2180,1460) |
| 3.0 | 2 | 1 | TARGET: w01CC(2128,2962), w19CC(971,3291); FALSE: w14MLO(2759,1058) |
| 6.0 | 1 | 0 | TARGET: w31MLO(2655,2565) |
| 7.3 | 1 | 0 | TARGET: w18CC(1437,2046) |
| 9.0 | 1 | 0 | TARGET: w09MLO(2024,428) |
| 17.5 | 1 | 0 | TARGET: w18MLO(1980,2208) |

## Summary 2: hypothetical requirements on the composition (a measurement, not a proposal)
| requirement | TARGET regions failing | FALSE regions failing | filter only: missed / false / women missed / false women | pairs re-computed: same |
|---|---|---|---|---|
| n_own >= 1 | 2: w08MLO(2623,1320), w11CC(2514,833) | 4: w02MLO(225,481), w09CC(1812,1464), w12MLO(2566,2646), w13CC(3089,56) | 7 / 10 / 2 w08 w11 / 1 w12 | 7 / 10 / 2 w08 w11 / 1 w12 |
| n_own >= 2 | 6: w02MLO(1956,524), w03CC(1209,288), w08MLO(2623,1320), w11CC(2514,833), w14MLO(2675,360), w17MLO(2523,1456) | 10: w02MLO(225,481), w09CC(1812,1464), w12CC(1332,2607), w12CC(3320,2846), w12MLO(2566,2646), w13CC(3089,56), w17MLO(1501,1854), w23CC(1987,1229), w28CC(2184,128), w34CC(2069,1566) | 11 / 4 / 3 w03 w08 w11 / 0  | 11 / 3 / 3 w03 w08 w11 / 0  |
| n_body >= 1 | 3: w02MLO(1956,524), w08MLO(2623,1320), w11CC(2514,833) | 6: w02MLO(225,481), w09CC(1812,1464), w12CC(3320,2846), w12MLO(2566,2646), w13CC(3089,56), w23CC(1987,1229) | 8 / 8 / 2 w08 w11 / 1 w12 | 8 / 7 / 2 w08 w11 / 1 w12 |
| n_own + n_body_not_own >= 2 | 5: w02MLO(1956,524), w03CC(1209,288), w08MLO(2623,1320), w11CC(2514,833), w17MLO(2523,1456) | 9: w02MLO(225,481), w09CC(1812,1464), w12CC(1332,2607), w12CC(3320,2846), w12MLO(2566,2646), w13CC(3089,56), w17MLO(1501,1854), w23CC(1987,1229), w34CC(2069,1566) | 10 / 5 / 3 w03 w08 w11 / 0  | 10 / 4 / 3 w03 w08 w11 / 0  |

## Summary 3: prior answered regions, member on paint vs not
**Prior answered by n_own**
| n_own | paint | no paint | groups (cells with <= 8) |
|---|---|---|---|
| 0 | 1 | 4 | paint: w15CC(1471,2312); no paint: w14CC(1344,713), w14MLO(2003,623), w23MLO(689,2231), w31CC(3232,3269) |
| 1 | 9 | 4 | no paint: w03CC(1773,866), w05CC(1963,1388), w31MLO(918,2826), w36MLO(1728,944) |
| 2 | 4 | 2 | paint: w08CC(2633,1140), w25CC(2443,1381), w26CC(1672,1466), w27CC(2155,2930); no paint: w03MLO(2558,840), w36CC(1127,332) |
| >=3 | 6 | 0 | paint: w09CC(1091,276), w10CC(1316,2143), w14CC(1814,1356), w14MLO(2309,1334), w23CC(1455,2663), w30CC(1464,850) |

**Prior answered by n_body**
| n_body | paint | no paint | groups (cells with <= 8) |
|---|---|---|---|
| 0 | 0 | 6 | no paint: w03CC(1773,866), w05CC(1963,1388), w14CC(1344,713), w14MLO(2003,623), w23MLO(689,2231), w31CC(3232,3269) |
| 1 | 3 | 0 | paint: w11CC(2717,844), w15MLO(1991,2206), w25MLO(2834,1214) |
| 2 | 8 | 2 | paint: w08CC(2633,1140), w09MLO(2013,407), w21MLO(1906,487), w25CC(2443,1381), w25CC(2251,924), w25CC(2649,1204), w27CC(2155,2930), w30MLO(2326,684); no paint: w31MLO(918,2826), w36CC(1127,332) |
| >=3 | 9 | 2 | no paint: w03MLO(2558,840), w36MLO(1728,944) |

**Prior answered by s**
| s | paint | no paint | groups (cells with <= 8) |
|---|---|---|---|
| -3.0 | 6 | 7 | paint: w08CC(2633,1140), w14CC(1814,1356), w15CC(1471,2312), w15MLO(1991,2206), w21MLO(1906,487), w25CC(2649,1204); no paint: w05CC(1963,1388), w14CC(1344,713), w14MLO(2003,623), w23MLO(689,2231), w31CC(3232,3269), w31MLO(918,2826), w36CC(1127,332) |
| -1.5 | 7 | 2 | paint: w09CC(1091,276), w09MLO(2013,407), w14MLO(2309,1334), w25CC(2443,1381), w25CC(2251,924), w25MLO(2834,1214), w30MLO(2326,684); no paint: w03CC(1773,866), w03MLO(2558,840) |
| 0.0 | 3 | 1 | paint: w11CC(2717,844), w21CC(2268,1342), w26CC(1672,1466); no paint: w36MLO(1728,944) |
| 1.5 | 4 | 0 | paint: w10CC(1316,2143), w23CC(1455,2663), w27CC(2155,2930), w30CC(1464,850) |

## Summary 4: members of the false regions and of the groups at the missed targets
Member: (row,col) S, B = has a body (area mm2), p = within 4 px of paint.

- **w02MLO(225,481)** (answered, FALSE): (205,487) -1.1; (178,486) -1.5; (219,484) -2.1; (287,460) -2.5; (177,495) -2.5; (241,486) -2.5; (269,470) -2.8
- **w09CC(1812,1464)** (answered, FALSE): (1778,1442) 0.3; (1813,1460) -1.3; (1827,1474) -2.0; (1798,1483) -2.2; (1849,1447) -2.5; (1809,1476) -2.7
- **w12CC(1332,2607)** (answered, FALSE): (1341,2618) 3.2 B0.02; (1323,2599) -0.5; (1335,2618) -1.1; (1337,2573) -2.3; (1326,2625) -2.8
- **w12CC(3320,2846)** (answered, FALSE): (3329,2844) 3.1; (3310,2844) 0.8; (3321,2849) -0.2
- **w12MLO(2566,2646)** (answered, FALSE): (2560,2656) -0.8; (2571,2647) -0.9; (2566,2634) -1.5
- **w13CC(3089,56)** (answered, FALSE): (3124,82) -0.2; (3072,16) -0.6; (3106,89) -1.2; (3081,61) -1.6; (3089,73) -1.9; (3056,64) -2.8; (3056,19) -2.8; (3101,66) -2.8; (3113,31) -2.9
- **w14MLO(2759,1058)** (answered, FALSE): (2748,1053) 7.4 B0.09 p; (2796,1048) 5.3 B0.09 p; (2759,1078) 3.6 B0.02 p; (2732,1051) 3.1
- **w17MLO(1501,1854)** (answered, FALSE): (1540,1873) 15.9 B0.28 p; (1485,1788) -0.7; (1482,1827) -1.6; (1561,1855) -2.4; (1489,1890) -2.4; (1475,1892) -2.6; (1477,1856) -2.8
- **w23CC(2466,1165)** (answered, FALSE): (2391,1154) 14.1 B0.17 p; (2524,1175) 11.6 B0.50 p; (2436,1161) 8.9 B2.45; (2399,1151) 7.8 B0.50 p; (2496,1164) 4.7 B0.24 p; (2458,1163) 4.2 B0.92 p; (2483,1165) 3.4 B0.90 p; (2470,1160) 0.2 B1.10 p; (2533,1198) -1.5; (2427,1152) -1.7; (2508,1168) -3.0
- **w23CC(1987,1229)** (answered, FALSE): (1913,1257) 2.5; (2072,1163) -0.7; (1955,1297) -2.1; (1974,1187) -2.1; (1971,1267) -2.3; (2064,1188) -2.3; (2003,1252) -2.5; (1980,1304) -2.8; (1921,1200) -3.0; (2020,1174) -3.0
- **w23MLO(2616,951)** (answered, FALSE): (2520,889) 16.7 B4.03 p; (2668,968) 8.3 B0.24; (2607,956) 6.2 B1.53 p; (2575,943) 6.0 B0.63 p; (2694,986) 5.5 B0.51 p; (2632,962) 0.3 B1.57 p
- **w25MLO(2599,1100)** (answered, FALSE): (2555,1143) 9.2 B0.05 p; (2509,1155) 6.5 B0.10 p; (2515,1155) 3.9 B0.06 p; (2614,1060) 3.5 B0.23 p; (2556,1152) 2.9 B0.14 p; (2666,1113) 1.2 p; (2704,1159) 0.9 p; (2606,1033) -0.4 p; (2568,1036) -0.9 p; (2592,1020) -1.6 p; (2613,1046) -2.6 p; (2686,1104) -2.7; (2608,1119) -2.9
- **w28CC(2184,128)** (answered, FALSE): (2180,161) 2.6; (2190,74) 1.6 B0.05; (2179,196) 1.3; (2193,30) 0.6 B0.05; (2185,123) 0.5; (2191,36) 0.5 B0.05; (2178,205) 0.3 B0.02; (2178,176) 0.1; (2186,89) -0.3; (2188,98) -1.1; (2186,110) -2.2; (2179,235) -2.7
- **w34CC(2069,1566)** (answered, FALSE): (2062,1569) 2.3 B0.24; (2058,1577) -1.1; (2083,1560) -2.0; (2073,1559) -2.8
- **w08CC(2806,1210)** (dismissed, TARGET): (2809,1217) 3.4 B0.05 p; (2799,1214) 2.5 B0.92 p; (2810,1200) 1.0 p
- **w09CC(900,194)** (dismissed, TARGET): (874,180) 10.5 B1.29 p; (930,183) 3.4 p; (906,202) 1.1 B2.20 p; (890,213) -0.9 p

- missed target w01 MLO #0: no single-image group within 2 mm
- missed target w03 MLO #0: no single-image group within 2 mm
- missed target w08 CC #0: group (2806,1210) k 3 single 1.62
- missed target w09 CC #0: group (900,194) k 4 single 1.87
- missed target w11 MLO #0: no single-image group within 2 mm
