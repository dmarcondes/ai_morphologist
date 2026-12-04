# Reviewer M, round 2: the registered time rule, measured (Part A: "was there"; Part B: size change of one object)

Scripts, all in `reviews/M2/`:
- `tr_run.py` runs the final operator downstream of the lab's front-end cache `work/r2/gr_x1/<w>.pkl`. It uses a verbatim copy of `operators/final` placed in `/tmp/M2/opf`, so that numba's on-disk cache is not written into the lab. It records every call of `Pair.unchanged`.
- `tr_lib.py` holds the helpers.
- `tr_A.py` produces Part A and `tr_B.py` Part B. Their raw outputs are `tr_A.txt` and `tr_B.txt`, reproduced below.

Nothing was tuned. The only constant I chose is the target-proximity convention, and it is the lab's own (29 px, about 2 mm, from `k9_log.py`). `operators/final` and `operators/r2` differ only in docstrings and in the one `import`-guard line of `operator.py`.

## Definitions (exactly as computed)

**Registration and Pair.** A view counts as "registered" when `register_exams` (recomputed, identical to the run's LOG) gives NFA <= 1. `Pair(R, Q, reg)` is built as in `operator.answer`. The prior places are carried into the recent nipple frame (`Pq`).

**Group geometry.** For the 29 groups, (c, r, s) are the actual arguments `operator.answer` passed to `Pair.unchanged`:
- c = the group centroid in the nipple frame;
- r = max(r of the test, the reach of the test members from c);
- s = the test threshold.

Members are the recent objects with S >= s whose place lies in the prior breast and within D(c, r). This is `Pair.group`'s count k, and it can differ from the test's k.

**Old member.** An old member has its own prior trace (prior object with S >= S_TRACE = -3) under `temporal.matched`, computed over the members only. I reconstructed the partner myself (`tr_lib.matched_partner`), and it is asserted equal to `temporal.matched`:
- *ext*: the member's place lies within the extent radius r_b of a prior body. The partner is the nearest such body. No one-to-one constraint and no RES test apply.
- *pair*: otherwise, the scipy maximum bipartite matching on {raw - max(r_a, r_b) <= RES = 2 mm}, the same call as the operator's.

**Densities.**
- lam_g = prior traces / prior breast area (`Pair.lam`).
- lam_loc (as coded) = carried prior traces within R_LOC = 20 mm of c, divided by the area of the prior breast grid within R_LOC of c (taken in the prior frame).
- lam_loc ex-own = the same count without the carried prior traces lying within r + RES of c, divided by the same area (column x).
- Variant x2 also removes the grid area within r + RES of c from the denominator.

**Chance probabilities and P_e.** p_i = 1 - exp(-lam pi (RES + r_i)^2), where r_i is the member's equivalent-disc radius (0 without a body). P_e = P(PoissonBinomial(p) >= n_old). "All old" = prod p_i, the smallest P_e reachable with k members. "n needed" = the smallest n_old with P_e <= 0.01.

**LR.** sigma = 0.84 mm (`k22_mix_x1.txt`, "all"). For an old member with raw centre distance d to its partner:

  term = ln[(d/sigma^2) exp(-d^2/(2 sigma^2)) / (2 pi lam_g d)] = -d^2/(2 sigma^2) - ln(2 pi lam_g sigma^2).

d cancels, so the largest possible term, at d = 0, is about 4.0. LR sums the terms over old members with d <= RES. Members inside a prior body's extent are treated like any other: their raw centre distance to the body's place is used, and they enter LR when that distance is <= RES. Members matched with d > RES (8 of 52, through the extent rule or the radius allowance) are left out of LR and counted in "out". LR_all includes them with the same formula.

**Part B pairs.**
- *Forward*: recent objects with S >= ln 7 that have a place in the prior breast and their own prior trace (S >= -3). Matching is image-wide, one to one as in `temporal.matched`, and includes the extent rule.
- *Reversed*: prior objects with S >= ln 7 that have their own recent trace (S >= -3).

**Design side.** Excluded are pairs where the recent object (forward), or the recent partner (reversed), has its seed within 29 px of a target region (dilated `region_mask`).

**Painted.** The object's own seed is within 4 px of `mc_mask` of its own image (objlib convention). This means the recent object for forward pairs and the prior object for reversed pairs. "Image without paint" is reported separately.

**Sizes.**
- A = the lab's filled extent of the main body (mm²), 0 without a body. ln(A_r/A_q) is computed only when both are > 0, and counts of body presence are given.
- g = the half-contrast area of the object's representative grain (grain column `barea` × px², mm²). It is > 0 for all objects in all pairs (0 cases). g is not the same contour as A: for a body-object it is the area of the representative grain, not of the body.

The ratio is always recent/prior, so growth is positive in both directions.

## Key results

**Part A**
- **Reproduction.** All 29 lines of `k9_log_X1d.txt` are reproduced: same groups, k, n_old, P_e to the printed digits, and decisions. The rerun values equal the LOG stored in `work/r2/out_X1d` to 1e-12, with no differences.
- **Excluding a group's own prior traces from lam_loc** never raises P_e, and lowers it by factors down to 0.07:
  - w09 CC (900,194): lam_loc falls from 5.60 to 0.80 ×10⁻³/mm². Six of the 7 local traces are its own.
  - The groups passing P_e <= 0.01 go from 5 to 7. The added two are w25 CC (2316,1072) and w25 MLO (2536,887), both TARGET.
  - Both added groups have P_c <= 0.04, so no decision of the final run would change.
- **Reachability.** If all k members were old, P_e <= 0.01 is reachable in every one of the 29 groups: k=3: 4/4, k=4: 4/4, k=5: 3/3, k>=6: 18/18. For k = 3 all three members must be old.
  - Over all candidate discs of registered recent images (one per centre point), it is reachable for 672/720 (k=3), 291/294 (k=4) and 174/174 (k=5).
- **Shared partners.** In 4 groups one prior trace is the partner of more than one member: the extent rule lets one body own several members, and the matching may give the same body to one more member. This covers 3 of the 4 dismissed groups:
  - w09 CC (900,194): prior body 4 (1.51 mm²) is the partner of members 3 (ext) and 24 (pair, raw 2.02 mm).
  - w38 CC (1855,2885): one prior body (4.48 mm²) is the partner of all 3 members.
  - w38 MLO (2302,2666): one prior body (4.41 mm²) is the partner of all 3 members.
  - w23 CC (2465,1164), kept.
  - Counting each prior trace once under the coded lam, P_e becomes 3.0e-3, 0.34 and 0.26 for the three dismissed groups. The fourth dismissed group, w25 CC (2100,1234), has 5 distinct partners (3.6e-4).
- **Distances of the 52 old-member matches.** Raw distance: median 1.42 mm, quartiles 0.65 and 1.86, maximum 3.87 mm. 8 are above RES. The maximum is w17 MLO, a 0.14 mm² object matched to a 12 mm² prior body through the radius allowance.
- **LR of the dismissed groups:** 11.2 (w09 CC), 13.6 (w25 CC), 9.3 (w38 CC) and 9.5 (w38 MLO). Each w38 value comes from three members on one prior body.

**Part B**
- **Material at NFA_reg <= 1:** 34 views of 25 women.
  - Forward: 107 design-side pairs, 29 of them through the extent rule.
  - Reversed: 99 design-side pairs, 26 through the extent rule.
  - At NFA <= 0.01: 11 views of 8 women, 62 forward and 51 reversed pairs.
- **ln(A_r/A_q), both with a body, NFA <= 1:**
  - Forward (n = 77): median 0.00, Q1/Q3 -0.27/0.11, 5–95 % -2.07/0.60, 1–99 % -3.80/1.92.
  - Reversed (n = 77): median 0.01, Q1/Q3 -0.17/0.13, 5–95 % -1.31/1.01.
  - Growth >= ln 3 / ln 5 / ln 10 / ln 16: forward 3/1/1/1, reversed 4/0/0/0.
  - Shrinkage <= -ln 3 / … / -ln 16: forward 7/6/3/3, reversed 5/4/2/2.
  - All 3 forward shrinkages <= -ln 10 are small objects inside the extent of a large prior body (w38, ext). The 2 reversed shrinkages <= -ln 10 are also on w38: small recent objects matched to the two large w38 prior bodies (4.48 and 4.41 mm²).
- **w09 CC_recent member, object 1 at place (866,176).**
  - Matched (pair, raw 0.92 mm) to prior object 2 at (1056,268): A 0.083 to 1.294 mm², ln ratio 2.74 (×15.5); g ×16.0, ln 2.77; S 2.99 to 10.48, difference 7.49.
  - The lab gives S 4.6 for the prior trace. Under the gr_x1 cache it is 2.99. The lab's areas come from `k10_grown_b3.txt` (cache b3, NFA_reg 1e-3 there, 0.042 here).
  - Rank, NFA <= 1, design side:
    - ln A ratio: forward pairs with growth at least as large: 1 of 77 (w33 MLO, ×19.7). Reversed pairs with shrinkage at least as large: 2 of 77 (both w38, small recent object vs a large prior body).
    - ln g ratio: 1 of 107 forward, 2 of 99 reversed.
    - S difference: 19 of 107 forward, 16 of 99 reversed.
  - At NFA <= 0.01: ln A 0 of 48 forward and 2 of 49 reversed; S difference 10 of 62 and 6 of 51.
- **w08 CC (2806,1210):** registration NFA 1.5, does not register. **w34 CC (1767,1648):** NFA 1.2, does not register. The members are listed in B.3, with matching under the rejected registration for information only.

## Caveats
- Everything is downstream of the lab's gr_x1 cache. The front end was not recomputed.
- n is small. Design-side pairs at NFA <= 0.01 come from 8 women. The 1 % and 99 % quantiles at n ≈ 50–100 are close to the extremes.
- Pairs within one woman are not independent. Forward pairs come from 21 women and reversed from 22. w38 and w18 alone give 32 of 107 forward pairs and 30 of 69 painted forward pairs.
- The extent rule makes some "pairs" a comparison of a small object with the body that contains it. These pairs dominate the large negative ln A ratios. Counts with the extent rule are given (B.0) but are not separated in the quantiles.
- Forward and reversed sets overlap: the same physical pair often appears in both.
- The S-difference rows reuse the ln 3 … ln 16 thresholds as plain numbers in score units. This is only for a uniform table layout; they have no area meaning.
- "All candidate discs" (A.5, second table) puts each centre point's best disc into `Pair.group` at that point's place. The member count there is the rule's count, not the test's.
- In B.3, "matched" for w08 CC and w34 CC uses registrations the operator rejects (NFA > 1).
- Housekeeping: `/tmp/M2` is shared with other helpers. After my analyses had run, the per-woman scratch files in `/tmp/M2/run/` were found removed except w01 and w02. The tables above were computed before that. To regenerate them, run `tr_run.py` (about 20 s, 3 processes), then `tr_A.py` and `tr_B.py`.

---

# PART A

## A.1 Reproduction of k9_log_X1d.txt

| # | w | image | group (y,x) | log k | log n_old | log P_e | rerun k | rerun n_old | rerun P_e | rerun P_c | decision | equal to out_X1d pkl |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | w03 | CC_recent | (1209,287) | 6 | 0 | 1.0e+00 | 6 | 0 | 1.00e+00 | 0.00 | kept | True |
| 2 | w08 | MLO_recent | (2623,1320) | 4 | 0 | 1.0e+00 | 4 | 0 | 1.00e+00 | 0.03 | kept | True |
| 3 | w09 | CC_recent | (900,194) | 4 | 4 | 7.1e-05 | 4 | 4 | 7.06e-05 | 1.00 | UNCHANGED | True |
| 4 | w09 | CC_recent | (1812,1463) | 6 | 1 | 7.1e-01 | 6 | 1 | 7.08e-01 | 0.01 | kept | True |
| 5 | w09 | MLO_recent | (2023,428) | 3 | 0 | 1.0e+00 | 3 | 0 | 1.00e+00 | 0.02 | kept | True |
| 6 | w12 | CC_recent | (1332,2606) | 5 | 2 | 2.1e-01 | 5 | 2 | 2.14e-01 | 0.12 | kept | True |
| 7 | w12 | CC_recent | (3320,2845) | 3 | 2 | 1.1e-01 | 3 | 2 | 1.09e-01 | 0.41 | kept | True |
| 8 | w14 | CC_recent | (1964,439) | 13 | 0 | 1.0e+00 | 13 | 0 | 1.00e+00 | 0.00 | kept | True |
| 9 | w17 | CC_recent | (1692,1507) | 7 | 0 | 1.0e+00 | 7 | 0 | 1.00e+00 | 0.01 | kept | True |
| 10 | w17 | MLO_recent | (2522,1456) | 7 | 2 | 6.7e-01 | 7 | 2 | 6.68e-01 | 0.04 | kept | True |
| 11 | w17 | MLO_recent | (1501,1854) | 7 | 0 | 1.0e+00 | 7 | 0 | 1.00e+00 | 0.01 | kept | True |
| 12 | w23 | CC_recent | (1386,2475) | 11 | 4 | 2.3e-03 | 11 | 4 | 2.28e-03 | 0.01 | kept | True |
| 13 | w23 | CC_recent | (2465,1164) | 11 | 2 | 4.8e-01 | 11 | 2 | 4.81e-01 | 0.03 | kept | True |
| 14 | w23 | CC_recent | (1987,1228) | 11 | 1 | 4.8e-01 | 11 | 1 | 4.83e-01 | 0.00 | kept | True |
| 15 | w25 | CC_recent | (1925,875) | 16 | 1 | 9.1e-01 | 16 | 1 | 9.05e-01 | 0.00 | kept | True |
| 16 | w25 | CC_recent | (2316,1072) | 13 | 7 | 1.5e-02 | 13 | 7 | 1.48e-02 | 0.04 | kept | True |
| 17 | w25 | CC_recent | (2100,1234) | 5 | 5 | 3.6e-04 | 5 | 5 | 3.63e-04 | 1.00 | UNCHANGED | True |
| 18 | w25 | MLO_recent | (2227,876) | 20 | 2 | 5.6e-01 | 20 | 2 | 5.63e-01 | 0.02 | kept | True |
| 19 | w25 | MLO_recent | (2536,887) | 13 | 4 | 3.8e-02 | 13 | 4 | 3.77e-02 | 0.02 | kept | True |
| 20 | w25 | MLO_recent | (2599,1099) | 14 | 1 | 8.9e-01 | 14 | 1 | 8.89e-01 | 0.00 | kept | True |
| 21 | w25 | MLO_recent | (1312,1206) | 6 | 1 | 3.1e-01 | 6 | 1 | 3.09e-01 | 0.11 | kept | True |
| 22 | w27 | MLO_recent | (2187,1477) | 5 | 2 | 5.3e-02 | 5 | 2 | 5.30e-02 | 0.15 | kept | True |
| 23 | w28 | CC_recent | (2159,631) | 7 | 1 | 3.8e-01 | 7 | 1 | 3.83e-01 | 0.01 | kept | True |
| 24 | w28 | CC_recent | (2184,127) | 11 | 3 | 5.8e-02 | 11 | 3 | 5.76e-02 | 0.00 | kept | True |
| 25 | w32 | CC_recent | (2298,2189) | 4 | 0 | 1.0e+00 | 4 | 0 | 1.00e+00 | 0.06 | kept | True |
| 26 | w34 | MLO_recent | (2180,1460) | 4 | 0 | 1.0e+00 | 4 | 0 | 1.00e+00 | 0.02 | kept | True |
| 27 | w38 | CC_recent | (1855,2885) | 3 | 3 | 2.1e-03 | 3 | 3 | 2.13e-03 | 1.00 | UNCHANGED | True |
| 28 | w38 | CC_recent | (3082,3041) | 9 | 1 | 5.9e-01 | 9 | 1 | 5.94e-01 | 0.04 | kept | True |
| 29 | w38 | MLO_recent | (2302,2666) | 3 | 3 | 8.7e-04 | 3 | 3 | 8.75e-04 | 1.00 | UNCHANGED | True |

log lines: 29; rerun groups: 29; lines differing in (w, image, centre, k, n_old, P_e to 2 digits): 0; groups whose rerun (k, n_old, P_e, decision) differ from the stored LOG of out_X1d: 0

## A.2 Per group: densities, chance probabilities, P_e

lam in traces per mm2 (x1000 in the table); p_i = 1-exp(-lam pi (RES+r_i)^2) over the k members; "all old" = product of the p_i (P_e if n_old = k).
Columns c: lam as coded = max(global, local); x: lam = max(global, local without own traces), local area unchanged; x2: same but the area of the disc D(c, r+RES) also removed from the local area. "n needed" = smallest n_old with P_e <= 0.01 given the p_i (none: unreachable even with all k old).

| # | w image (y,x) | T | NFA_reg | r mm | s | k | n_old | lam_g | lam_loc | lam_loc ex-own | own traces / traces within R_LOC | p_i min-max (c) | p_i min-max (x) | P_e (c) | P_e (x) | P_e (x2) | all old (c) | all old (x) | all old (x2) | n needed c / x | decision |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | w03 CC_recent (1209,287) | T | 8.9e-02 | 4.00 | -1.5 | 6 | 0 | 7.03 | 7.99 | 7.19 | 1/10 | 0.096-0.107 | 0.086-0.097 | 1.0e+00 | 1.0e+00 | 1.0e+00 | 8.5e-07 | 4.7e-07 | 8.1e-07 | 4 / 4 | kept |
| 2 | w08 MLO_recent (2623,1320) | T | 7.4e-01 | 1.00 | -3.0 | 4 | 0 | 2.58 | 3.94 | 3.94 | 0/5 | 0.048-0.048 | 0.048-0.048 | 1.0e+00 | 1.0e+00 | 1.0e+00 | 5.4e-06 | 5.4e-06 | 6.0e-06 | 3 / 3 | kept |
| 3 | w09 CC_recent (900,194) | T | 4.2e-02 | 2.80 | -1.5 | 4 | 4 | 4.28 | 5.60 | 0.80 | 6/7 | 0.068-0.132 | 0.052-0.102 | 7.1e-05 | 2.5e-05 | 2.5e-05 | 7.1e-05 | 2.5e-05 | 2.5e-05 | 3 / 3 | UNCHANGED |
| 4 | w09 CC_recent (1812,1463) |  | 4.2e-02 | 2.84 | -3.0 | 6 | 1 | 4.28 | 16.32 | 15.46 | 1/19 | 0.185-0.185 | 0.177-0.177 | 7.1e-01 | 6.9e-01 | 7.1e-01 | 4.1e-05 | 3.0e-05 | 4.4e-05 | 5 / 5 | kept |
| 5 | w09 MLO_recent (2023,428) | T | 9.2e-01 | 2.80 | 9.0 | 3 | 0 | 3.84 | 0.00 | 0.00 | 0/0 | 0.060-0.090 | 0.060-0.090 | 1.0e+00 | 1.0e+00 | 1.0e+00 | 4.2e-04 | 4.2e-04 | 4.2e-04 | 3 / 3 | kept |
| 6 | w12 CC_recent (1332,2606) |  | 2.4e-02 | 2.21 | -3.0 | 5 | 2 | 6.00 | 15.15 | 13.56 | 2/19 | 0.173-0.186 | 0.157-0.169 | 2.1e-01 | 1.8e-01 | 1.9e-01 | 1.7e-04 | 1.0e-04 | 1.3e-04 | 4 / 4 | kept |
| 7 | w12 CC_recent (3320,2845) |  | 2.4e-02 | 1.00 | -1.5 | 3 | 2 | 6.00 | 18.29 | 15.80 | 3/22 | 0.205-0.205 | 0.180-0.180 | 1.1e-01 | 8.6e-02 | 8.9e-02 | 8.7e-03 | 5.8e-03 | 6.2e-03 | 3 / 3 | kept |
| 8 | w14 CC_recent (1964,439) | T | 3.2e-01 | 4.05 | -1.5 | 13 | 0 | 8.03 | 12.75 | 12.75 | 0/16 | 0.148-0.185 | 0.148-0.185 | 1.0e+00 | 1.0e+00 | 1.0e+00 | 2.6e-11 | 2.6e-11 | 7.9e-11 | 6 / 6 | kept |
| 9 | w17 CC_recent (1692,1507) | T | 1.1e-05 | 2.08 | -1.5 | 7 | 0 | 5.19 | 25.67 | 25.67 | 0/32 | 0.276-0.341 | 0.276-0.341 | 1.0e+00 | 1.0e+00 | 1.0e+00 | 2.1e-04 | 2.1e-04 | 2.8e-04 | 6 / 6 | kept |
| 10 | w17 MLO_recent (2522,1456) | T | 6.9e-03 | 1.40 | -3.0 | 7 | 2 | 5.00 | 27.42 | 26.62 | 1/34 | 0.291-0.343 | 0.284-0.335 | 6.7e-01 | 6.5e-01 | 6.7e-01 | 2.1e-04 | 1.8e-04 | 2.1e-04 | 6 / 6 | kept |
| 11 | w17 MLO_recent (1501,1854) |  | 6.9e-03 | 5.60 | -3.0 | 7 | 0 | 5.00 | 3.98 | 3.19 | 1/5 | 0.061-0.080 | 0.061-0.080 | 1.0e+00 | 1.0e+00 | 1.0e+00 | 4.1e-09 | 4.1e-09 | 4.1e-09 | 3 / 3 | kept |
| 12 | w23 CC_recent (1386,2475) | T | 5.8e-01 | 5.60 | -3.0 | 11 | 4 | 3.05 | 3.17 | 0.00 | 4/4 | 0.039-0.085 | 0.038-0.082 | 2.3e-03 | 2.0e-03 | 2.0e-03 | 1.2e-14 | 7.8e-15 | 7.8e-15 | 4 / 4 | kept |
| 13 | w23 CC_recent (2465,1164) |  | 5.8e-01 | 5.60 | -3.0 | 11 | 2 | 3.05 | 8.81 | 5.61 | 4/11 | 0.105-0.206 | 0.068-0.136 | 4.8e-01 | 2.8e-01 | 3.4e-01 | 4.0e-10 | 3.7e-12 | 1.9e-11 | 6 / 5 | kept |
| 14 | w23 CC_recent (1987,1228) |  | 5.8e-01 | 8.00 | -3.0 | 11 | 1 | 3.05 | 4.78 | 3.19 | 2/6 | 0.058-0.058 | 0.039-0.039 | 4.8e-01 | 3.6e-01 | 4.4e-01 | 2.6e-14 | 3.4e-16 | 7.5e-15 | 4 / 3 | kept |
| 15 | w25 CC_recent (1925,875) | T | 8.4e-03 | 4.00 | -1.5 | 16 | 1 | 3.87 | 11.14 | 9.55 | 2/14 | 0.131-0.151 | 0.113-0.131 | 9.1e-01 | 8.7e-01 | 8.9e-01 | 1.5e-14 | 1.5e-15 | 5.9e-15 | 7 / 6 | kept |
| 16 | w25 CC_recent (2316,1072) | T | 8.4e-03 | 5.60 | -1.5 | 13 | 7 | 3.87 | 18.35 | 11.17 | 9/23 | 0.206-0.322 | 0.131-0.210 | 1.5e-02 | 1.1e-03 | 2.6e-03 | 4.2e-09 | 1.3e-11 | 8.0e-11 | 8 / 6 | kept |
| 17 | w25 CC_recent (2100,1234) |  | 8.4e-03 | 2.80 | -1.5 | 5 | 5 | 3.87 | 16.74 | 11.96 | 6/21 | 0.190-0.218 | 0.140-0.161 | 3.6e-04 | 7.9e-05 | 1.0e-04 | 3.6e-04 | 7.9e-05 | 1.0e-04 | 4 / 4 | UNCHANGED |
| 18 | w25 MLO_recent (2227,876) | T | 1.2e-02 | 10.41 | -3.0 | 20 | 2 | 2.93 | 7.17 | 3.19 | 5/9 | 0.086-0.106 | 0.039-0.049 | 5.6e-01 | 2.1e-01 | 4.0e-01 | 2.0e-21 | 3.0e-28 | 4.1e-24 | 6 / 4 | kept |
| 19 | w25 MLO_recent (2536,887) | T | 1.2e-02 | 5.60 | -3.0 | 13 | 4 | 2.93 | 7.95 | 4.77 | 4/10 | 0.095-0.136 | 0.058-0.084 | 3.8e-02 | 7.2e-03 | 1.2e-02 | 1.4e-13 | 2.4e-16 | 1.7e-15 | 5 / 4 | kept |
| 20 | w25 MLO_recent (2599,1099) | T | 1.2e-02 | 8.42 | -3.0 | 14 | 1 | 2.93 | 11.15 | 9.56 | 2/14 | 0.131-0.213 | 0.113-0.186 | 8.9e-01 | 8.5e-01 | 9.2e-01 | 1.6e-12 | 2.1e-13 | 1.2e-11 | 6 / 6 | kept |
| 21 | w25 MLO_recent (1312,1206) |  | 1.2e-02 | 5.96 | -3.0 | 6 | 1 | 2.93 | 4.79 | 3.99 | 1/6 | 0.058-0.066 | 0.049-0.055 | 3.1e-01 | 2.6e-01 | 3.1e-01 | 4.5e-08 | 1.5e-08 | 4.2e-08 | 3 / 3 | kept |
| 22 | w27 MLO_recent (2187,1477) | T | 6.2e-01 | 2.00 | -3.0 | 5 | 2 | 5.27 | 6.38 | 4.78 | 2/8 | 0.077-0.086 | 0.064-0.072 | 5.3e-02 | 3.8e-02 | 3.8e-02 | 3.0e-06 | 1.2e-06 | 1.2e-06 | 3 / 3 | kept |
| 23 | w28 CC_recent (2159,631) | T | 5.0e-03 | 4.00 | -1.5 | 7 | 1 | 4.66 | 3.97 | 3.18 | 1/5 | 0.057-0.092 | 0.057-0.092 | 3.8e-01 | 3.8e-01 | 3.8e-01 | 5.2e-09 | 5.2e-09 | 5.2e-09 | 3 / 3 | kept |
| 24 | w28 CC_recent (2184,127) |  | 5.0e-03 | 8.00 | -3.0 | 11 | 3 | 4.66 | 6.72 | 2.24 | 4/6 | 0.081-0.091 | 0.057-0.064 | 5.8e-02 | 2.3e-02 | 2.3e-02 | 1.3e-12 | 2.8e-14 | 2.8e-14 | 4 / 4 | kept |
| 25 | w32 CC_recent (2298,2189) |  | 6.3e-02 | 1.40 | -3.0 | 4 | 0 | 6.27 | 22.74 | 22.74 | 0/20 | 0.249-0.249 | 0.249-0.249 | 1.0e+00 | 1.0e+00 | 1.0e+00 | 3.8e-03 | 3.8e-03 | 4.4e-03 | 4 / 4 | kept |
| 26 | w34 MLO_recent (2180,1460) | T | 1.9e-03 | 2.00 | 1.5 | 4 | 0 | 2.20 | 3.95 | 3.95 | 0/5 | 0.054-0.070 | 0.054-0.070 | 1.0e+00 | 1.0e+00 | 1.0e+00 | 1.6e-05 | 1.6e-05 | 1.9e-05 | 3 / 3 | kept |
| 27 | w38 CC_recent (1855,2885) |  | 3.6e-10 | 1.40 | 1.5 | 3 | 3 | 6.83 | 7.97 | 7.17 | 1/10 | 0.111-0.164 | 0.100-0.149 | 2.1e-03 | 1.6e-03 | 1.7e-03 | 2.1e-03 | 1.6e-03 | 1.7e-03 | 3 / 3 | UNCHANGED |
| 28 | w38 CC_recent (3082,3041) |  | 3.6e-10 | 6.09 | -3.0 | 9 | 1 | 6.83 | 7.98 | 5.32 | 3/9 | 0.095-0.095 | 0.082-0.082 | 5.9e-01 | 5.4e-01 | 5.4e-01 | 6.6e-10 | 1.7e-10 | 1.7e-10 | 4 / 4 | kept |
| 29 | w38 MLO_recent (2302,2666) |  | 2.3e-10 | 2.00 | 0.0 | 3 | 3 | 4.33 | 6.39 | 5.59 | 1/8 | 0.084-0.115 | 0.074-0.101 | 8.7e-04 | 6.0e-04 | 6.7e-04 | 8.7e-04 | 6.0e-04 | 6.7e-04 | 3 / 3 | UNCHANGED |

## A.3 Old members: distance to the matched prior trace (recent frame, after registration)

raw = distance of the places (mm); minus radius = raw - max(r_recent, r_prior) as in temporal.matched; kind ext = the member lies inside the extent of a prior body (raw <= r_prior, matched without the RES test), pair = one-to-one matching with raw - max radius <= RES. LR term = ln[(d/s^2) exp(-d^2/(2 s^2)) / (2 pi lam_g d)] = -d^2/(2 s^2) - ln(2 pi lam_g s^2), s = 0.84 mm, d = raw.

| # | w image (y,x) | T | member (recent obj, px y,x, S, A mm2, r mm) | prior trace (obj, px y,x, S, A mm2, r mm) | kind | raw mm | minus radius mm | LR term |
|---|---|---|---|---|---|---|---|---|
| 3 | w09 CC_recent (900,194) | T | 1, (866,176), 10.48, 1.29, 0.64 | 2, (1056,268), 2.99, 0.08, 0.16 | pair | 0.92 | 0.28 | 3.37 |
| 3 | w09 CC_recent (900,194) | T | 3, (916,200), 1.08, 2.20, 0.84 | 4, (1099,285), 0.87, 1.51, 0.69 | ext | 0.30 | -0.54 | 3.90 |
| 3 | w09 CC_recent (900,194) | T | 24, (890,213), -0.90, 0.00, 0.00 | 4, (1099,285), 0.87, 1.51, 0.69 | pair | 2.02 | 1.33 | 1.07 |
| 3 | w09 CC_recent (900,194) | T | 26, (930,183), 3.36, 0.00, 0.00 | 3, (1111,264), 5.40, 0.05, 0.12 | ext | 0.00 | -0.12 | 3.97 |
| 4 | w09 CC_recent (1812,1463) |  | 90, (1778,1442), 0.30, 0.00, 0.00 | 104, (2022,1476), -0.42, 0.00, 0.00 | pair | 1.80 | 1.80 | 1.67 |
| 6 | w12 CC_recent (1332,2606) |  | 0, (1341,2618), 3.23, 0.02, 0.08 | 47, (1172,2567), -2.37, 0.00, 0.00 | pair | 1.19 | 1.11 | 2.62 |
| 6 | w12 CC_recent (1332,2606) |  | 30, (1323,2599), -0.46, 0.00, 0.00 | 0, (1138,2571), 7.88, 0.04, 0.12 | pair | 1.52 | 1.40 | 2.00 |
| 7 | w12 CC_recent (3320,2845) |  | 223, (3310,2844), 0.79, 0.00, 0.00 | 7, (3180,2698), 0.64, 0.07, 0.15 | pair | 2.08 | 1.93 | 0.55 |
| 7 | w12 CC_recent (3320,2845) |  | 226, (3321,2849), -0.16, 0.00, 0.00 | 222, (3170,2673), 1.30, 0.00, 0.00 | pair | 0.23 | 0.23 | 3.59 |
| 10 | w17 MLO_recent (2522,1456) | T | 5, (2522,1464), 4.51, 0.14, 0.21 | 1, (2162,1392), 25.36, 12.00, 1.95 | pair | 3.87 | 1.92 | -6.81 |
| 10 | w17 MLO_recent (2522,1456) | T | 184, (2515,1442), -0.18, 0.00, 0.00 | 152, (2199,1305), -2.54, 0.00, 0.00 | pair | 1.12 | 1.12 | 2.91 |
| 12 | w23 CC_recent (1386,2475) | T | 3, (1414,2477), 10.62, 0.80, 0.51 | 4, (1478,2645), 5.04, 0.10, 0.18 | pair | 1.38 | 0.88 | 2.95 |
| 12 | w23 CC_recent (1386,2475) | T | 7, (1379,2461), 7.13, 0.19, 0.25 | 77, (1453,2605), -2.97, 0.00, 0.00 | pair | 2.20 | 1.96 | 0.86 |
| 12 | w23 CC_recent (1386,2475) | T | 9, (1356,2482), 11.30, 0.48, 0.39 | 1, (1442,2670), 4.83, 1.05, 0.58 | pair | 0.84 | 0.26 | 3.81 |
| 12 | w23 CC_recent (1386,2475) | T | 19, (1368,2526), 2.04, 1.69, 0.73 | 2, (1439,2667), 5.49, 0.41, 0.36 | pair | 2.73 | 1.99 | -0.96 |
| 13 | w23 CC_recent (2465,1164) |  | 5, (2460,1164), 8.95, 2.45, 0.88 | 0, (2402,1224), 9.51, 1.74, 0.74 | ext | 0.63 | -0.25 | 4.02 |
| 13 | w23 CC_recent (2465,1164) |  | 12, (2472,1164), 4.23, 0.92, 0.54 | 0, (2402,1224), 9.51, 1.74, 0.74 | pair | 0.84 | 0.10 | 3.80 |
| 14 | w23 CC_recent (1987,1228) |  | 127, (2020,1174), -2.98, 0.00, 0.00 | 127, (1984,1286), -2.64, 0.00, 0.00 | pair | 1.37 | 1.37 | 2.97 |
| 15 | w25 CC_recent (1925,875) | T | 7, (1920,850), 7.48, 0.06, 0.14 | 8, (2248,979), 1.26, 0.05, 0.12 | pair | 1.70 | 1.56 | 2.01 |
| 16 | w25 CC_recent (2316,1072) | T | 3, (2346,1079), 10.98, 0.22, 0.26 | 3, (2682,1236), 8.04, 0.15, 0.22 | pair | 0.54 | 0.28 | 3.86 |
| 16 | w25 CC_recent (2316,1072) | T | 4, (2314,1075), 6.56, 0.02, 0.09 | 181, (2644,1207), -2.70, 0.00, 0.00 | pair | 1.69 | 1.61 | 2.03 |
| 16 | w25 CC_recent (2316,1072) | T | 10, (2324,1101), 5.17, 0.73, 0.48 | 182, (2647,1231), -0.17, 0.00, 0.00 | pair | 2.04 | 1.56 | 1.12 |
| 16 | w25 CC_recent (2316,1072) | T | 12, (2278,1006), 4.59, 0.09, 0.17 | 9, (2616,1160), 1.80, 0.24, 0.27 | pair | 0.42 | 0.14 | 3.94 |
| 16 | w25 CC_recent (2316,1072) | T | 199, (2282,1021), 1.44, 0.00, 0.00 | 183, (2648,1160), -2.88, 0.00, 0.00 | pair | 1.85 | 1.85 | 1.64 |
| 16 | w25 CC_recent (2316,1072) | T | 200, (2284,1028), -0.88, 0.00, 0.00 | 179, (2630,1190), -0.73, 0.00, 0.00 | pair | 0.72 | 0.72 | 3.69 |
| 16 | w25 CC_recent (2316,1072) | T | 206, (2313,1104), -0.18, 0.00, 0.00 | 186, (2678,1242), -2.83, 0.00, 0.00 | pair | 1.93 | 1.93 | 1.41 |
| 17 | w25 CC_recent (2100,1234) |  | 13, (2107,1222), 4.29, 0.02, 0.09 | 4, (2441,1365), 6.88, 0.22, 0.26 | pair | 0.55 | 0.28 | 3.85 |
| 17 | w25 CC_recent (2100,1234) |  | 14, (2106,1216), 9.27, 0.06, 0.14 | 6, (2462,1389), 2.28, 0.05, 0.12 | pair | 2.07 | 1.93 | 1.02 |
| 17 | w25 CC_recent (2100,1234) |  | 18, (2126,1246), 6.33, 0.08, 0.16 | 156, (2454,1393), 0.30, 0.00, 0.00 | pair | 0.84 | 0.67 | 3.57 |
| 17 | w25 CC_recent (2100,1234) |  | 19, (2090,1229), 0.15, 0.01, 0.06 | 147, (2426,1376), 0.48, 0.00, 0.00 | pair | 0.30 | 0.24 | 4.00 |
| 17 | w25 CC_recent (2100,1234) |  | 172, (2073,1259), -1.03, 0.00, 0.00 | 146, (2418,1385), -0.48, 0.00, 0.00 | pair | 1.63 | 1.63 | 2.19 |
| 18 | w25 MLO_recent (2227,876) | T | 17, (2255,864), 2.69, 0.08, 0.16 | 9, (2604,829), 0.45, 0.02, 0.09 | pair | 1.57 | 1.41 | 2.59 |
| 18 | w25 MLO_recent (2227,876) | T | 22, (2281,914), 0.87, 0.02, 0.09 | 162, (2616,925), -1.70, 0.00, 0.00 | pair | 1.94 | 1.86 | 1.67 |
| 19 | w25 MLO_recent (2536,887) | T | 6, (2512,863), 7.91, 0.16, 0.22 | 3, (2840,862), 7.94, 0.22, 0.26 | pair | 1.54 | 1.28 | 2.66 |
| 19 | w25 MLO_recent (2536,887) | T | 8, (2520,875), 4.53, 0.08, 0.16 | 6, (2846,872), 4.24, 0.14, 0.21 | pair | 1.45 | 1.24 | 2.84 |
| 19 | w25 MLO_recent (2536,887) | T | 9, (2582,940), 8.57, 0.56, 0.42 | 187, (2892,937), -2.03, 0.00, 0.00 | pair | 2.33 | 1.91 | 0.49 |
| 19 | w25 MLO_recent (2536,887) | T | 13, (2558,942), 3.07, 0.08, 0.16 | 8, (2874,908), 5.45, 0.30, 0.31 | pair | 1.62 | 1.31 | 2.48 |
| 20 | w25 MLO_recent (2599,1099) | T | 5, (2555,1144), 9.18, 0.05, 0.12 | 186, (2870,1115), -1.07, 0.00, 0.00 | pair | 1.87 | 1.75 | 1.86 |
| 21 | w25 MLO_recent (1312,1206) |  | 25, (1322,1172), 1.75, 0.05, 0.12 | 95, (1664,1172), -0.52, 0.00, 0.00 | pair | 0.03 | -0.10 | 4.34 |
| 22 | w27 MLO_recent (2187,1477) | T | 5, (2186,1470), 3.95, 0.05, 0.12 | 178, (2291,2277), 0.14, 0.00, 0.00 | pair | 0.52 | 0.40 | 3.57 |
| 22 | w27 MLO_recent (2187,1477) | T | 202, (2179,1463), 1.99, 0.00, 0.00 | 179, (2301,2271), -0.66, 0.00, 0.00 | pair | 1.24 | 1.24 | 2.68 |
| 23 | w28 CC_recent (2159,631) | T | 2, (2148,593), 8.39, 1.00, 0.57 | 10, (2064,549), 5.96, 0.14, 0.21 | pair | 0.58 | 0.01 | 3.64 |
| 24 | w28 CC_recent (2184,127) |  | 17, (2178,205), 0.35, 0.02, 0.09 | 107, (2108,145), -2.95, 0.00, 0.00 | pair | 1.92 | 1.83 | 1.26 |
| 24 | w28 CC_recent (2184,127) |  | 124, (2178,176), 0.10, 0.00, 0.00 | 109, (2112,115), -2.96, 0.00, 0.00 | pair | 1.94 | 1.94 | 1.21 |
| 24 | w28 CC_recent (2184,127) |  | 128, (2180,161), 2.59, 0.00, 0.00 | 108, (2111,106), -2.28, 0.00, 0.00 | pair | 1.62 | 1.62 | 2.01 |
| 27 | w38 CC_recent (1855,2885) |  | 6, (1857,2881), 8.92, 0.16, 0.23 | 3, (1984,2762), 10.15, 4.48, 1.19 | ext | 0.54 | -0.66 | 3.29 |
| 27 | w38 CC_recent (1855,2885) |  | 7, (1850,2888), 4.14, 1.45, 0.68 | 3, (1984,2762), 10.15, 4.48, 1.19 | ext | 1.01 | -0.18 | 2.77 |
| 27 | w38 CC_recent (1855,2885) |  | 8, (1866,2894), 2.83, 0.09, 0.17 | 3, (1984,2762), 10.15, 4.48, 1.19 | ext | 0.66 | -0.54 | 3.19 |
| 28 | w38 CC_recent (3082,3041) |  | 245, (3087,2993), -2.10, 0.00, 0.00 | 255, (3188,3040), -2.58, 0.00, 0.00 | pair | 1.46 | 1.46 | 1.99 |
| 29 | w38 MLO_recent (2302,2666) |  | 6, (2310,2667), 11.29, 0.10, 0.18 | 7, (2398,2648), 19.06, 4.41, 1.18 | ext | 0.47 | -0.71 | 3.79 |
| 29 | w38 MLO_recent (2302,2666) |  | 7, (2298,2674), 6.68, 0.67, 0.46 | 7, (2398,2648), 19.06, 4.41, 1.18 | pair | 1.52 | 0.33 | 2.32 |
| 29 | w38 MLO_recent (2302,2666) |  | 10, (2306,2658), 0.29, 0.02, 0.09 | 7, (2398,2648), 19.06, 4.41, 1.18 | ext | 0.92 | -0.27 | 3.36 |

## A.4 Likelihood-ratio description of the old members

LR = sum of the LR terms over old members with raw d <= RES (members matched with raw d > RES, through the extent of a prior body or the radius allowance, are left out of LR and counted in the column "out"); LR_all = the same sum over all old members, raw d whatever it is.

| # | w image (y,x) | T | k | n_old | lam_g x1000 | n in LR | out | LR | LR_all | own partners in D(c,r+RES) | distinct prior partners | P_e (c) with n_old = distinct partners |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | w03 CC_recent (1209,287) | T | 6 | 0 | 7.03 | 0 | 0 | 0.00 | 0.00 | 0/0 | 0 | 1.0e+00 |
| 2 | w08 MLO_recent (2623,1320) | T | 4 | 0 | 2.58 | 0 | 0 | 0.00 | 0.00 | 0/0 | 0 | 1.0e+00 |
| 3 | w09 CC_recent (900,194) | T | 4 | 4 | 4.28 | 3 | 1 | 11.24 | 12.31 | 4/4 | 3 | 3.0e-03 |
| 4 | w09 CC_recent (1812,1463) |  | 6 | 1 | 4.28 | 1 | 0 | 1.67 | 1.67 | 1/1 | 1 | 7.1e-01 |
| 5 | w09 MLO_recent (2023,428) | T | 3 | 0 | 3.84 | 0 | 0 | 0.00 | 0.00 | 0/0 | 0 | 1.0e+00 |
| 6 | w12 CC_recent (1332,2606) |  | 5 | 2 | 6.00 | 2 | 0 | 4.61 | 4.61 | 2/2 | 2 | 2.1e-01 |
| 7 | w12 CC_recent (3320,2845) |  | 3 | 2 | 6.00 | 1 | 1 | 3.59 | 4.14 | 2/2 | 2 | 1.1e-01 |
| 8 | w14 CC_recent (1964,439) | T | 13 | 0 | 8.03 | 0 | 0 | 0.00 | 0.00 | 0/0 | 0 | 1.0e+00 |
| 9 | w17 CC_recent (1692,1507) | T | 7 | 0 | 5.19 | 0 | 0 | 0.00 | 0.00 | 0/0 | 0 | 1.0e+00 |
| 10 | w17 MLO_recent (2522,1456) | T | 7 | 2 | 5.00 | 1 | 1 | 2.91 | -3.90 | 1/2 | 2 | 6.7e-01 |
| 11 | w17 MLO_recent (1501,1854) |  | 7 | 0 | 5.00 | 0 | 0 | 0.00 | 0.00 | 0/0 | 0 | 1.0e+00 |
| 12 | w23 CC_recent (1386,2475) | T | 11 | 4 | 3.05 | 2 | 2 | 6.76 | 6.67 | 4/4 | 4 | 2.3e-03 |
| 13 | w23 CC_recent (2465,1164) |  | 11 | 2 | 3.05 | 2 | 0 | 7.83 | 7.83 | 2/2 | 1 | 8.2e-01 |
| 14 | w23 CC_recent (1987,1228) |  | 11 | 1 | 3.05 | 1 | 0 | 2.97 | 2.97 | 1/1 | 1 | 4.8e-01 |
| 15 | w25 CC_recent (1925,875) | T | 16 | 1 | 3.87 | 1 | 0 | 2.01 | 2.01 | 1/1 | 1 | 9.1e-01 |
| 16 | w25 CC_recent (2316,1072) | T | 13 | 7 | 3.87 | 6 | 1 | 16.58 | 17.69 | 7/7 | 7 | 1.5e-02 |
| 17 | w25 CC_recent (2100,1234) |  | 5 | 5 | 3.87 | 4 | 1 | 13.61 | 14.63 | 5/5 | 5 | 3.6e-04 |
| 18 | w25 MLO_recent (2227,876) | T | 20 | 2 | 2.93 | 2 | 0 | 4.25 | 4.25 | 2/2 | 2 | 5.6e-01 |
| 19 | w25 MLO_recent (2536,887) | T | 13 | 4 | 2.93 | 3 | 1 | 7.97 | 8.46 | 4/4 | 4 | 3.8e-02 |
| 20 | w25 MLO_recent (2599,1099) | T | 14 | 1 | 2.93 | 1 | 0 | 1.86 | 1.86 | 1/1 | 1 | 8.9e-01 |
| 21 | w25 MLO_recent (1312,1206) |  | 6 | 1 | 2.93 | 1 | 0 | 4.34 | 4.34 | 1/1 | 1 | 3.1e-01 |
| 22 | w27 MLO_recent (2187,1477) | T | 5 | 2 | 5.27 | 2 | 0 | 6.24 | 6.24 | 2/2 | 2 | 5.3e-02 |
| 23 | w28 CC_recent (2159,631) | T | 7 | 1 | 4.66 | 1 | 0 | 3.64 | 3.64 | 1/1 | 1 | 3.8e-01 |
| 24 | w28 CC_recent (2184,127) |  | 11 | 3 | 4.66 | 3 | 0 | 4.48 | 4.48 | 3/3 | 3 | 5.8e-02 |
| 25 | w32 CC_recent (2298,2189) |  | 4 | 0 | 6.27 | 0 | 0 | 0.00 | 0.00 | 0/0 | 0 | 1.0e+00 |
| 26 | w34 MLO_recent (2180,1460) | T | 4 | 0 | 2.20 | 0 | 0 | 0.00 | 0.00 | 0/0 | 0 | 1.0e+00 |
| 27 | w38 CC_recent (1855,2885) |  | 3 | 3 | 6.83 | 3 | 0 | 9.26 | 9.26 | 3/3 | 1 | 3.4e-01 |
| 28 | w38 CC_recent (3082,3041) |  | 9 | 1 | 6.83 | 1 | 0 | 1.99 | 1.99 | 1/1 | 1 | 5.9e-01 |
| 29 | w38 MLO_recent (2302,2666) |  | 3 | 3 | 4.33 | 3 | 0 | 9.47 | 9.47 | 3/3 | 1 | 2.6e-01 |

## A.5 Can P_e <= 0.01 be reached at all (all k members old)?

| k | groups (of 29) | reachable, lam coded | reachable, lam ex-own | reachable, ex-own area removed | of them target |
|---|---|---|---|---|---|
| 3 | 4 | 4 | 4 | 4 | 1 |
| 4 | 4 | 4 | 4 | 4 | 3 |
| 5 | 3 | 3 | 3 | 3 | 1 |
| 6+ | 18 | 18 | 18 | 18 | 11 |

All candidate discs of recent images in registered pairs (NFA_reg <= 1): one per centre point (its best disc of groups.best_discs, k >= 3, the group test's own members); k below = members counted by Pair.group in D(place of the centre point, r) at s (may differ from the test's k). "sig": the centre's own log10 NFA < 0.

| k (Pair.group) | discs | reachable (c) | reachable (x) | sig discs | sig reachable (c) | sig reachable (x) |
|---|---|---|---|---|---|---|
| 0 | 13 | 0 | 0 | 0 | 0 | 0 |
| 1 | 3 | 0 | 0 | 0 | 0 | 0 |
| 2 | 27 | 14 | 20 | 0 | 0 | 0 |
| 3 | 720 | 672 | 696 | 18 | 18 | 18 |
| 4 | 294 | 291 | 294 | 14 | 13 | 14 |
| 5 | 174 | 174 | 174 | 8 | 8 | 8 |
| 6+ | 371 | 371 | 371 | 139 | 139 | 139 |

# PART B

## B.0 Material

NFA_reg <= 1.0: 34 views of 25 women. Forward: 259 recent objects S >= ln 7 in the prior breast, 141 with their own prior trace (34 near a target region, excluded; 107 design side, of which 29 through the extent rule). Reversed: 207 prior objects S >= ln 7 in the recent breast, 120 with their own recent trace (21 with the partner near a target region, excluded; 99 design side, of which 26 through the extent rule).

NFA_reg <= 0.01: 11 views of 8 women. Forward: 130 recent objects S >= ln 7 in the prior breast, 81 with their own prior trace (19 near a target region, excluded; 62 design side, of which 24 through the extent rule). Reversed: 97 prior objects S >= ln 7 in the recent breast, 62 with their own recent trace (11 with the partner near a target region, excluded; 51 design side, of which 21 through the extent rule).

Views not registered at NFA <= 1: w01 CC (24), w01 MLO (21), w02 CC (1.3), w02 MLO (33), w04 MLO (13), w05 MLO (20), w06 CC (1.7), w06 MLO (6.4), w07 CC (64), w07 MLO (10), w08 CC (1.5), w10 MLO (40), w11 CC (3.1), w11 MLO (98), w12 MLO (3.5), w13 CC (1.1e+02), w14 MLO (44), w15 CC (7.5), w15 MLO (1.3), w16 CC (1), w16 MLO (21), w19 CC (8.2), w19 MLO (2.6e+02), w21 CC (3.5), w21 MLO (1.8), w22 CC (43), w23 MLO (1.3), w26 MLO (9.3), w27 CC (1.7), w28 MLO (12), w29 CC (16), w29 MLO (11), w30 CC (11), w31 CC (6.4), w31 MLO (2.3), w32 MLO (88), w33 CC (1), w34 CC (1.2), w36 CC (21), w36 MLO (2.6), w37 CC (6.4), w37 MLO (7.8)

## B.1 Distributions, NFA_reg <= 1.0 (design side; ln ratio = ln(recent / prior) always, so growth is > 0 in both directions)

**ln(A_recent / A_prior), both with a body**

| set | n | 1 % | 5 % | Q1 | median | Q3 | 95 % | 99 % | >= ln3 | >= ln5 | >= ln10 | >= ln16 | <= -ln3 | <= -ln5 | <= -ln10 | <= -ln16 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fwd all | 77 | -3.80 | -2.07 | -0.27 | 0.00 | 0.11 | 0.60 | 1.92 | 3 | 1 | 1 | 1 | 7 | 6 | 3 | 3 |
| fwd painted | 59 | -3.83 | -2.31 | -0.25 | 0.00 | 0.11 | 0.49 | 2.17 | 2 | 1 | 1 | 1 | 7 | 6 | 3 | 3 |
| fwd unpainted (image painted) | 16 | -0.72 | -0.64 | -0.19 | 0.01 | 0.13 | 0.62 | 1.27 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| fwd image without paint | 2 | -0.33 | -0.29 | -0.08 | 0.18 | 0.43 | 0.64 | 0.68 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| rev all | 77 | -3.43 | -1.31 | -0.17 | 0.01 | 0.13 | 1.01 | 1.55 | 4 | 0 | 0 | 0 | 5 | 4 | 2 | 2 |
| rev painted | 58 | -3.51 | -2.06 | -0.08 | 0.02 | 0.14 | 1.00 | 1.56 | 3 | 0 | 0 | 0 | 4 | 4 | 2 | 2 |
| rev unpainted (image painted) | 19 | -1.12 | -1.08 | -0.34 | 0.00 | 0.06 | 0.56 | 1.26 | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| rev image without paint | 0 | | | | | | | | | | | | | | | | |

**ln(g_recent / g_prior), grain half-contrast area**

| set | n | 1 % | 5 % | Q1 | median | Q3 | 95 % | 99 % | >= ln3 | >= ln5 | >= ln10 | >= ln16 | <= -ln3 | <= -ln5 | <= -ln10 | <= -ln16 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fwd all | 107 | -3.97 | -2.81 | -0.25 | 0.00 | 0.29 | 1.53 | 2.22 | 12 | 5 | 1 | 1 | 12 | 8 | 8 | 6 |
| fwd painted | 69 | -3.87 | -2.24 | -0.15 | 0.08 | 0.36 | 1.67 | 2.10 | 9 | 4 | 0 | 0 | 5 | 4 | 4 | 4 |
| fwd unpainted (image painted) | 34 | -3.63 | -2.71 | -0.54 | -0.04 | 0.18 | 1.39 | 2.58 | 3 | 1 | 1 | 1 | 7 | 4 | 4 | 2 |
| fwd image without paint | 4 | -0.57 | -0.53 | -0.33 | -0.00 | 0.32 | 0.47 | 0.50 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| rev all | 99 | -2.92 | -1.47 | -0.11 | 0.09 | 0.31 | 1.39 | 2.02 | 9 | 3 | 1 | 0 | 7 | 5 | 3 | 2 |
| rev painted | 64 | -3.30 | -1.07 | -0.10 | 0.09 | 0.34 | 1.30 | 1.91 | 6 | 2 | 0 | 0 | 3 | 3 | 2 | 2 |
| rev unpainted (image painted) | 30 | -2.46 | -1.67 | -0.19 | 0.11 | 0.28 | 1.14 | 2.09 | 2 | 1 | 1 | 0 | 3 | 2 | 1 | 0 |
| rev image without paint | 5 | -1.35 | -1.12 | 0.00 | 0.00 | 0.22 | 1.15 | 1.34 | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |

**S_recent - S_prior (score units; thresholds ln3.. applied to the difference as such)**

| set | n | 1 % | 5 % | Q1 | median | Q3 | 95 % | 99 % | >= ln3 | >= ln5 | >= ln10 | >= ln16 | <= -ln3 | <= -ln5 | <= -ln10 | <= -ln16 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fwd all | 107 | -13.39 | -11.02 | -2.70 | 0.82 | 5.97 | 16.74 | 35.05 | 51 | 47 | 46 | 41 | 34 | 30 | 28 | 27 |
| fwd painted | 69 | -14.08 | -12.10 | -5.27 | -0.10 | 6.11 | 19.23 | 31.64 | 25 | 23 | 22 | 21 | 28 | 27 | 25 | 24 |
| fwd unpainted (image painted) | 34 | -7.08 | -5.19 | -0.06 | 2.88 | 5.49 | 10.58 | 12.36 | 22 | 20 | 20 | 17 | 6 | 3 | 3 | 3 |
| fwd image without paint | 4 | 2.79 | 2.89 | 3.37 | 5.23 | 14.70 | 33.44 | 37.19 | 4 | 4 | 4 | 3 | 0 | 0 | 0 | 0 |
| rev all | 99 | -17.71 | -12.30 | -5.10 | -1.28 | 1.12 | 9.98 | 13.32 | 25 | 21 | 20 | 18 | 51 | 47 | 42 | 38 |
| rev painted | 64 | -19.74 | -12.57 | -6.36 | -0.58 | 1.88 | 9.89 | 15.55 | 19 | 17 | 16 | 15 | 31 | 30 | 28 | 26 |
| rev unpainted (image painted) | 30 | -13.43 | -9.86 | -4.60 | -1.45 | 0.08 | 8.65 | 12.46 | 6 | 4 | 4 | 3 | 17 | 14 | 12 | 11 |
| rev image without paint | 5 | -4.81 | -4.40 | -2.37 | -1.96 | -0.24 | -0.09 | -0.05 | 0 | 0 | 0 | 0 | 3 | 3 | 2 | 1 |

Body presence among the design-side pairs (recent body / prior body):

| direction | n | both | recent only | prior only | neither | g = 0 on either side |
|---|---|---|---|---|---|---|
| fwd | 107 | 77 | 20 | 3 | 7 | 0 |
| rev | 99 | 77 | 3 | 15 | 4 | 0 |

## B.1 Distributions, NFA_reg <= 0.01 (design side; ln ratio = ln(recent / prior) always, so growth is > 0 in both directions)

**ln(A_recent / A_prior), both with a body**

| set | n | 1 % | 5 % | Q1 | median | Q3 | 95 % | 99 % | >= ln3 | >= ln5 | >= ln10 | >= ln16 | <= -ln3 | <= -ln5 | <= -ln10 | <= -ln16 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fwd all | 48 | -3.85 | -2.93 | -0.22 | -0.01 | 0.06 | 0.54 | 1.51 | 2 | 0 | 0 | 0 | 6 | 5 | 3 | 3 |
| fwd painted | 45 | -3.85 | -3.10 | -0.23 | -0.01 | 0.06 | 0.44 | 1.14 | 1 | 0 | 0 | 0 | 6 | 5 | 3 | 3 |
| fwd unpainted (image painted) | 3 | -0.16 | -0.15 | -0.08 | 0.00 | 0.72 | 1.29 | 1.41 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| fwd image without paint | 0 | | | | | | | | | | | | | | | | |
| rev all | 49 | -3.55 | -1.77 | -0.10 | 0.00 | 0.07 | 1.09 | 1.56 | 3 | 0 | 0 | 0 | 4 | 3 | 2 | 2 |
| rev painted | 41 | -3.58 | -2.20 | -0.08 | 0.01 | 0.10 | 0.57 | 1.57 | 2 | 0 | 0 | 0 | 3 | 3 | 2 | 2 |
| rev unpainted (image painted) | 8 | -1.13 | -1.11 | -0.58 | -0.08 | 0.00 | 0.93 | 1.33 | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| rev image without paint | 0 | | | | | | | | | | | | | | | | |

**ln(g_recent / g_prior), grain half-contrast area**

| set | n | 1 % | 5 % | Q1 | median | Q3 | 95 % | 99 % | >= ln3 | >= ln5 | >= ln10 | >= ln16 | <= -ln3 | <= -ln5 | <= -ln10 | <= -ln16 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fwd all | 62 | -3.88 | -2.81 | -0.20 | 0.04 | 0.35 | 1.58 | 2.47 | 8 | 3 | 1 | 1 | 6 | 4 | 4 | 4 |
| fwd painted | 50 | -3.90 | -3.31 | -0.20 | 0.08 | 0.35 | 1.46 | 1.94 | 6 | 2 | 0 | 0 | 4 | 4 | 4 | 4 |
| fwd unpainted (image painted) | 12 | -1.16 | -1.15 | -0.19 | 0.00 | 0.48 | 2.19 | 2.97 | 2 | 1 | 1 | 1 | 2 | 0 | 0 | 0 |
| fwd image without paint | 0 | | | | | | | | | | | | | | | | |
| rev all | 51 | -3.44 | -0.84 | -0.11 | 0.09 | 0.36 | 1.45 | 1.93 | 6 | 2 | 0 | 0 | 3 | 2 | 2 | 2 |
| rev painted | 41 | -3.55 | -0.59 | -0.11 | 0.09 | 0.37 | 1.59 | 1.95 | 6 | 2 | 0 | 0 | 2 | 2 | 2 | 2 |
| rev unpainted (image painted) | 10 | -1.02 | -0.69 | -0.15 | 0.00 | 0.24 | 0.76 | 0.83 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| rev image without paint | 0 | | | | | | | | | | | | | | | | |

**S_recent - S_prior (score units; thresholds ln3.. applied to the difference as such)**

| set | n | 1 % | 5 % | Q1 | median | Q3 | 95 % | 99 % | >= ln3 | >= ln5 | >= ln10 | >= ln16 | <= -ln3 | <= -ln5 | <= -ln10 | <= -ln16 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fwd all | 62 | -12.79 | -11.04 | -2.83 | 0.37 | 5.82 | 17.38 | 28.32 | 27 | 24 | 23 | 21 | 23 | 20 | 19 | 18 |
| fwd painted | 50 | -12.91 | -11.40 | -5.03 | -0.07 | 4.68 | 19.09 | 28.63 | 18 | 16 | 15 | 14 | 21 | 20 | 19 | 18 |
| fwd unpainted (image painted) | 12 | -1.35 | -1.32 | 0.82 | 4.81 | 6.04 | 9.28 | 10.27 | 9 | 8 | 8 | 7 | 2 | 0 | 0 | 0 |
| fwd image without paint | 0 | | | | | | | | | | | | | | | | |
| rev all | 51 | -13.67 | -11.37 | -2.98 | -0.48 | 2.24 | 10.23 | 16.53 | 17 | 14 | 13 | 12 | 23 | 20 | 17 | 16 |
| rev painted | 41 | -12.74 | -11.04 | -3.14 | 0.01 | 3.74 | 11.12 | 17.28 | 15 | 13 | 12 | 12 | 17 | 16 | 15 | 14 |
| rev unpainted (image painted) | 10 | -13.28 | -10.78 | -1.97 | -1.36 | -0.24 | 2.09 | 2.63 | 2 | 1 | 1 | 0 | 6 | 4 | 2 | 2 |
| rev image without paint | 0 | | | | | | | | | | | | | | | | |

Body presence among the design-side pairs (recent body / prior body):

| direction | n | both | recent only | prior only | neither | g = 0 on either side |
|---|---|---|---|---|---|---|
| fwd | 62 | 48 | 9 | 1 | 4 | 0 |
| rev | 51 | 49 | 0 | 1 | 1 | 0 |

## B.2 w09 CC_recent, member near pixel (865,176)

recent object 1: place (px) (866,176), seed (874,180), S 10.48, A 1.294 mm2, g 0.706 mm2, registration NFA 0.042

prior objects (S >= -3) whose place lies within 40 px of (1056,268) in CC_prior, and their distance to the recent object after registration:

| prior obj | place px | seed px | S | A mm2 | g mm2 | r mm | distance to recent obj (mm) | minus larger radius |
|---|---|---|---|---|---|---|---|---|
| 2 | (1056,268) | (1056,268) | 2.99 | 0.083 | 0.044 | 0.16 | 0.92 | 0.28 |
| 29 | (1070,289) | (1070,289) | -1.33 | 0.000 | 3.704 | 0.00 | 2.63 | 1.99 |
| 31 | (1079,294) | (1079,294) | -2.50 | 0.000 | 0.054 | 0.00 | 3.31 | 2.67 |

forward pair (image-wide matching): prior obj 2 (pair), raw distance 0.92 mm, near target True. ln(A ratio) = 2.743 (ratio 15.5), ln(g ratio) = 2.773 (ratio 16.0), S difference = 7.49

| reference set | measure | n | pairs with growth >= this (fwd) | n rev | reversed pairs with shrinkage >= this |
|---|---|---|---|---|---|
| NFA <= 1.0, design side | ln A ratio | 77 | 1 | 77 | 2 |
| NFA <= 1.0, design side | ln g ratio | 107 | 1 | 99 | 2 |
| NFA <= 1.0, design side | S diff | 107 | 19 | 99 | 16 |
| NFA <= 0.01, design side | ln A ratio | 48 | 0 | 49 | 2 |
| NFA <= 0.01, design side | ln g ratio | 62 | 1 | 51 | 2 |
| NFA <= 0.01, design side | S diff | 62 | 10 | 51 | 6 |

## B.2b Design-side pairs (NFA_reg <= 1) with |ln A ratio| >= ln 5 or |ln g ratio| >= ln 5

| dir | w view | NFA_reg | recent obj (px) | prior obj (px) | kind | raw mm | paint | A_r | A_q | g_r | g_q | S_r | S_q | ln A ratio | ln g ratio |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fwd | w03 CC | 0.09 | 4 (1467,864) | 66 (1219,1107) | pair | 0.90 | 0 | 0.049 | 0.000 | 0.044 | 2.352 | 2.23 | -2.86 | nan | -3.98 |
| fwd | w03 MLO | 0.01 | 7 (2848,1471) | 239 (2793,1332) | pair | 1.26 | 0 | 0.049 | 0.000 | 0.044 | 0.823 | 3.74 | -0.24 | nan | -2.93 |
| fwd | w09 CC | 0.04 | 151 (2236,778) | 173 (2446,800) | pair | 1.11 | 0 | 0.000 | 0.000 | 0.235 | 3.023 | 2.35 | -2.67 | nan | -2.55 |
| fwd | w09 MLO | 0.9 | 2 (2624,1719) | 2 (2694,1556) | pair | 0.41 | 0 | 0.294 | 0.221 | 0.196 | 2.607 | 14.28 | 8.14 | 0.29 | -2.59 |
| rev | w09 MLO | 0.9 | 2 (2624,1719) | 2 (2694,1556) | pair | 0.41 | 0 | 0.294 | 0.221 | 0.196 | 2.607 | 14.28 | 8.14 | 0.29 | -2.59 |
| fwd | w17 MLO | 0.007 | 0 (2444,1544) | 0 (2110,1418) | ext | 0.18 | 1 | 11.717 | 2.400 | 5.175 | 0.817 | 30.18 | 29.98 | 1.59 | 1.85 |
| fwd | w17 MLO | 0.007 | 220 (2689,1702) | 182 (2330,1587) | pair | 0.99 | 0 | 0.000 | 0.000 | 1.515 | 0.064 | 2.57 | -2.25 | nan | 3.17 |
| rev | w17 MLO | 0.007 | 0 (2444,1544) | 0 (2110,1418) | ext | 0.18 | 1 | 11.717 | 2.400 | 5.175 | 0.817 | 30.18 | 29.98 | 1.59 | 1.85 |
| fwd | w18 CC | 0.0001 | 4 (1684,1684) | 103 (1916,2503) | pair | 0.99 | 1 | 2.097 | 0.000 | 0.784 | 29.772 | 14.90 | -2.73 | nan | -3.64 |
| fwd | w22 MLO | 0.8 | 2 (2283,1621) | 0 (2225,1488) | pair | 1.05 | 1 | 0.049 | 0.377 | 0.162 | 0.176 | 7.17 | 7.13 | -2.04 | -0.09 |
| rev | w22 MLO | 0.8 | 2 (2283,1621) | 0 (2225,1488) | pair | 1.05 | 1 | 0.049 | 0.377 | 0.162 | 0.176 | 7.17 | 7.13 | -2.04 | -0.09 |
| fwd | w23 CC | 0.6 | 12 (2472,1164) | 0 (2402,1224) | pair | 0.84 | 1 | 0.921 | 1.740 | 1.176 | 0.211 | 4.23 | 9.51 | -0.64 | 1.72 |
| fwd | w25 CC | 0.008 | 13 (2107,1222) | 4 (2441,1365) | pair | 0.55 | 1 | 0.025 | 0.221 | 0.044 | 0.059 | 4.29 | 6.88 | -2.20 | -0.29 |
| rev | w25 CC | 0.008 | 13 (2107,1222) | 4 (2441,1365) | pair | 0.55 | 1 | 0.025 | 0.221 | 0.044 | 0.059 | 4.29 | 6.88 | -2.20 | -0.29 |
| fwd | w28 CC | 0.005 | 0 (2274,1769) | 112 (2150,1764) | pair | 2.33 | 1 | 1.911 | 0.000 | 0.784 | 0.103 | 24.68 | -2.63 | nan | 2.03 |
| rev | w30 MLO | 0.3 | 34 (575,418) | 1 (651,403) | pair | 1.48 | 0 | 0.000 | 0.277 | 0.034 | 0.289 | -1.83 | 2.38 | nan | -2.14 |
| fwd | w33 MLO | 0.3 | 0 (2582,2880) | 139 (2213,2948) | pair | 0.63 | 1 | 1.024 | 0.000 | 0.549 | 0.059 | 14.88 | 0.22 | nan | 2.23 |
| fwd | w33 MLO | 0.3 | 3 (1970,1944) | 6 (1502,2052) | pair | 1.93 | 1 | 0.480 | 0.025 | 0.137 | 0.054 | 13.80 | 0.44 | 2.98 | 0.93 |
| rev | w33 MLO | 0.3 | 229 (3261,2729) | 3 (2864,2766) | pair | 1.43 | 1 | 0.000 | 1.671 | 0.078 | 0.627 | -0.84 | 16.75 | nan | -2.08 |
| rev | w35 CC | 0.08 | 11 (766,3097) | 2 (573,3268) | pair | 1.39 | 0 | 0.000 | 1.215 | 3.180 | 0.294 | 0.26 | 3.90 | nan | 2.38 |
| fwd | w38 CC | 4e-10 | 6 (1857,2881) | 3 (1984,2762) | ext | 0.54 | 1 | 0.162 | 4.484 | 0.059 | 3.136 | 8.92 | 10.15 | -3.32 | -3.98 |
| fwd | w38 CC | 4e-10 | 8 (1866,2894) | 3 (1984,2762) | ext | 0.66 | 1 | 0.088 | 4.484 | 0.069 | 3.136 | 2.83 | 10.15 | -3.93 | -3.82 |
| rev | w38 CC | 4e-10 | 6 (1857,2881) | 3 (1984,2762) | pair | 0.54 | 1 | 0.162 | 4.484 | 0.059 | 3.136 | 8.92 | 10.15 | -3.32 | -3.98 |
| fwd | w38 MLO | 2e-10 | 6 (2310,2667) | 7 (2398,2648) | ext | 0.47 | 1 | 0.103 | 4.410 | 0.054 | 0.980 | 11.29 | 19.06 | -3.76 | -2.90 |
| fwd | w38 MLO | 2e-10 | 7 (2298,2674) | 7 (2398,2648) | pair | 1.52 | 1 | 0.671 | 4.410 | 0.338 | 0.980 | 6.68 | 19.06 | -1.88 | -1.06 |
| rev | w38 MLO | 2e-10 | 4 (2744,2298) | 6 (2790,2240) | ext | 0.38 | 1 | 5.777 | 5.204 | 0.588 | 0.078 | 20.70 | 17.29 | 0.10 | 2.01 |
| rev | w38 MLO | 2e-10 | 6 (2310,2667) | 7 (2398,2648) | pair | 0.47 | 1 | 0.103 | 4.410 | 0.054 | 0.980 | 11.29 | 19.06 | -3.76 | -2.90 |

## B.3 Members of three groups

Members as Pair.group counts them: recent objects of score >= s, place in the prior breast, within D(c, r), c = group centroid, r = max(r of the test, reach of the test members from c) (operator.answer); prior traces S >= -3, matched to the members only (temporal.matched, the partner reconstructed). For a view whose registration has NFA > 1 the operator does not apply the rule; the matching shown there uses the rejected registration and is information only.

**w09 CC_recent group (900,194)** (asked (900,194)): test k 4, test members [1, 3, 24, 26], r 2.80 mm, s -1.5, score 1.87; registration NFA 0.042 -> registers (<= 1): the registered rule applies

| member obj | place px | S | A mm2 | g mm2 | prior trace (obj, place px, kind) | prior S | prior A mm2 | prior g mm2 | raw mm | raw - larger radius |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | (866,176) | 10.48 | 1.294 | 0.706 | 2, (1056,268), pair | 2.99 | 0.083 | 0.044 | 0.92 | 0.28 |
| 3 | (916,200) | 1.08 | 2.200 | 0.941 | 4, (1099,285), ext | 0.87 | 1.514 | 0.784 | 0.30 | -0.54 |
| 24 | (890,213) | -0.90 | 0.000 | 0.074 | 4, (1099,285), pair | 0.87 | 1.514 | 0.784 | 2.02 | 1.33 |
| 26 | (930,183) | 3.36 | 0.000 | 0.078 | 3, (1111,264), ext | 5.40 | 0.049 | 0.069 | 0.00 | -0.12 |

**w08 CC_recent group (2806,1210)** (asked (2806,1210)): test k 3, test members [7, 8, 176], r 1.40 mm, s 0.0, score 1.62; registration NFA 1.5 -> does NOT register at NFA <= 1 (the frame rules apply instead); matching below under the rejected registration

| member obj | place px | S | A mm2 | g mm2 | prior trace (obj, place px, kind) | prior S | prior A mm2 | prior g mm2 | raw mm | raw - larger radius |
|---|---|---|---|---|---|---|---|---|---|---|
| 7 | (2808,1216) | 3.40 | 0.049 | 0.069 | none (new) | | | | | |
| 8 | (2795,1208) | 2.49 | 0.921 | 0.862 | none (new) | | | | | |
| 176 | (2810,1200) | 0.97 | 0.000 | 0.044 | none (new) | | | | | |

**w34 CC_recent group (1767,1648)** (asked (1767,1648)): test k 3, test members [2, 4, 62], r 2.00 mm, s 1.5, score 1.20; registration NFA 1.2 -> does NOT register at NFA <= 1 (the frame rules apply instead); matching below under the rejected registration

| member obj | place px | S | A mm2 | g mm2 | prior trace (obj, place px, kind) | prior S | prior A mm2 | prior g mm2 | raw mm | raw - larger radius |
|---|---|---|---|---|---|---|---|---|---|---|
| 2 | (1766,1630) | 7.32 | 0.397 | 0.176 | 2, (1710,1468), ext | 7.53 | 0.255 | 0.142 | 0.15 | -0.21 |
| 4 | (1762,1656) | 4.87 | 0.745 | 0.255 | 2, (1710,1468), pair | 7.53 | 0.255 | 0.142 | 1.72 | 1.23 |
| 62 | (1774,1652) | 1.75 | 0.000 | 0.039 | 3, (1722,1460), pair | 7.00 | 0.191 | 0.225 | 2.10 | 1.85 |

