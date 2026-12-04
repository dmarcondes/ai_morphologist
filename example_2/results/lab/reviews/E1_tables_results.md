# E1 — Do the numbers of `reports/FINAL_REPORT.md` come from the scripts it names?

Reviewer E, helper task "tables". Date 2026-11-28.

## Method

- Copied `work/ operators/ data/ tools/ reports/` (and `PROBLEM.md`) to `/tmp/revE_tables/`. Every script ran there,
  from the copy root, so all writes went to the copy. Nothing in the lab was modified.
- Before running, deleted from the copy every output file to be regenerated, so any output present afterwards is new.
  Driver: `reviews/E1_tables_run.sh`. Logs, including `/usr/bin/time -v`, are in `/tmp/revE_tables/logs/`.
- Order of the runs:
  1. `data_facts.py`, `thermal_signs.py`, `sweep.py final_r1d -2 -1 0 1 2`
  2. `error_table.py 5 3` (5 workers instead of 9, to save memory; the worker count does not change the output)
  3. `recall_tables.py 3`, `calibration.py 3`, `catalogue_map.py 3`
  4. `reg_offset.py`, `ring_check.py`, `minefree.py`
- Comparison: `reviews/E1_tables_compare.py` diffs each regenerated file against
  `/lab/work/tables/`. It also compares `cands_final3.pkl` array by array, and the
  objects from `model.detect` against the saved run `work/runs/final_r1d/pred.npz`.
- Variant tables: `reviews/E1_tables_check_variants.py` maps each report row to its run name through the
  label→run map of `work/scripts/variants_md.py`. It then compares each row with `variants.tsv` and with
  `reports/variants_tables.md`, and recomputes the differences quoted in the text. `variants_md.py` was re-run in the
  copy before any variant re-run.
- Variant re-runs: `reviews/E1_tables_variants.sh` ran `run_variant.py` in the copy, one run at a time with
  `--nproc 4`, for `no_thermal` (`--no-thermal`), `wcap_8` (`w_cap=8`) and `k0_15` (`k0=15`).
- Report phrasings that say "never", where the script prints a percentile, were checked with
  `reviews/E1_tables_extra.py`.

## Scripts re-run: status and diff against the lab's file

| script | exit | wall time | regenerated output vs lab original |
|---|---|---|---|
| `data_facts.py` | 0 | 1 s | `data_facts.txt` IDENTICAL |
| `thermal_signs.py` | 0 | 28 s | `thermal_signs.txt` IDENTICAL |
| `sweep.py final_r1d -2 -1 0 1 2` (stdout → file) | 0 | <1 s | `final_r1d_sweep.txt` IDENTICAL |
| `error_table.py 5 3` | 0 | 2 min 54 s | `errors_final3.tsv`, `targets_final3.tsv` IDENTICAL; `cands_final3.pkl`: 217/217 frames, 0 arrays differ; objects = `final_r1d/pred.npz` in 217/217 frames |
| `recall_tables.py 3` | 0 | <1 s | `recall_tables3.txt` IDENTICAL |
| `calibration.py 3` | 0 | 2 s | `calibration3.txt` IDENTICAL |
| `catalogue_map.py 3` | 0 | <1 s | `error_catalogue_final3.tsv`, `error_catalogue_final_counts3.txt` IDENTICAL |
| `reg_offset.py` | 0 | 1 min 13 s | `reg_offset.txt` IDENTICAL (the lab's file, 08:47, predates the last edit of `operators/final/model.py`, 09:32; it reproduces anyway) |
| `ring_check.py` | 0 | 30 s | `ring_check.txt` IDENTICAL |
| `minefree.py` | 0 | 3 min 05 s | `minefree.txt` IDENTICAL |
| `variants_md.py` | 0 | <1 s | `reports/variants_tables.md` IDENTICAL |

No script failed. The `error_table.py` stage peaked at about 330 MB per worker.

**Scripts that use the operator's statistics at the target boxes (allowed, but stated here):**
- `reg_offset.py`: V and Th from `model.statistics`, maximised within ±10 px of each box centre.
- `ring_check.py`: the raw ring statistic A, maximised inside each box.
- `error_table.py`: evidences u_V, u_Th, u_S and the log-odds of the most probable candidate inside each box (±2 px),
  plus an `inbox` label for every candidate.
- `recall_tables.py` and `calibration.py`: they consume those per-box quantities and the `inbox` labels. The
  calibration's background set is "outside every box".
- `thermal_signs.py`: the operator's `thermal_scalar` read at the boxes (the scalar only, not the statistic).
- `minefree.py`: uses the box positions to pick target-free halves, then runs the full operator.
- `catalogue_map.py`: carries the visual categories over to the errors by position.

`data_facts.py` and `sweep.py` use the targets for counting and evaluation only.

## Claim-by-claim check

### §1 data facts (`data_facts.txt`, regenerated identical)

| claim | report value | regenerated value | match? |
|---|---|---|---|
| frames / boxes | 217 / 1,763 | 217 / 1763 | yes |
| boxes per frame | 8.1 (1 to 16) | mean 8.1, min 1, max 16 | yes |
| boxes touching the border | 93 | 93 | yes |
| AT box size across frames | 7 to 59 px | per-frame median AT size: min 6.9, max 59.2 | yes. It is the per-frame *median* AT size; single boxes can be smaller or larger |
| AT boxes within a frame | ±20% | AT/frame median: 10th–90th percentile 0.82–1.18 (2nd–98th 0.73–1.32) | yes, as a 10–90% range |
| AP/AT size | 0.25–0.7 | AP/frame median AT: 2nd percentile 0.25, 90th 0.70 (98th 1.10) | yes, as a 2–90% range. §4.8 says "0.25–0.75" instead: internal inconsistency |
| nearest neighbour, median | 3.1 AT sizes | 3.10 | yes |
| nearest neighbour, "never less than 1.4" | 1.4 | the file gives the **1st percentile** 1.41. The true minimum is **0.81**, and 15 of 1,527 boxes are below 1.4 (`E1_tables_extra.py`) | **NO**: "never less than" is false; it should read "1% below 1.4" |
| green channel, afternoon: "never goes below 8–15" | 8–15 | 1st percentile: median 10 (8–15). The true per-frame **minimum is 0 in 40 of 59 afternoon frames** (max 12) | **NO** as worded: 8–15 is the 1st percentile, not a floor |
| green channel, morning and noon: "0 elsewhere" | 0 | 1st percentile 0 in all 158 frames | yes |
| class counts | 1,180 AT plastic, 184 AT metal, 276 AP plastic, 123 AP metal | 1180 / 184 / 276 / 123 (`recall_tables3.txt` totals) | yes |
| AP / AT totals | 399 / 1,364 | 399 / 1364 | yes |

### §1 thermal signs (`thermal_signs.txt`, regenerated identical)

All 12 rows × 5 numbers (n, warmer, colder, neither, median z) match the file exactly.

| session / class | report | regenerated | match? |
|---|---|---|---|
| morning AT plastic | 433, 96, 0, 4, 8.8 | 433, 96, 0, 4, 8.8 | yes |
| morning AT metal | 87, 63, 0, 37, 3.2 | 87, 63, 0, 37, 3.2 | yes |
| morning AP plastic | 24, 21, 29, 50, −1.4 | 24, 21, 29, 50, −1.4 | yes |
| morning AP metal | 14, 50, 0, 50, 1.9 | 14, 50, 0, 50, 1.9 | yes |
| noon AT plastic | 369, 39, 14, 47, 0.4 | 369, 39, 14, 47, 0.4 | yes |
| noon AT metal | 46, 17, 48, 35, −1.6 | 46, 17, 48, 35, −1.6 | yes |
| noon AP plastic | 161, 40, 7, 53, 0.9 | 161, 40, 7, 53, 0.9 | yes |
| noon AP metal | 52, 4, 15, 81, −0.7 | 52, 4, 15, 81, −0.7 | yes |
| afternoon AT plastic | 243, 58, 2, 40, 2.9 | 243, 58, 2, 40, 2.9 | yes |
| afternoon AT metal | 24, 58, 0, 42, 2.4 | 24, 58, 0, 42, 2.4 | yes |
| afternoon AP plastic | 78, 28, 0, 72, 0.5 | 78, 28, 0, 72, 0.5 | yes |
| afternoon AP metal | 43, 37, 0, 63, 0.7 | 43, 37, 0, 63, 0.7 | yes |
| §6.2: 63% of morning metal AT warmer; 81% / 53% of noon AP metal / plastic show nothing | 63 / 81 / 53 | 63 / 81 / 53 | yes |

The table's n sums to 1,574 of 1,763 boxes: the script skips boxes whose 2× surround leaves the frame. The report
does not say so.

### §1 registration (`reg_offset.txt`, regenerated identical)

| claim | report value | regenerated value | match? |
|---|---|---|---|
| median offset thermal vs visible | 3.2 px | 3.2 (n = 137 targets with V>12, Th>25) | yes |
| 90th percentile | 7.1 px | 7.1 | yes |
| per-frame common part | qualitative | 22 frames with per-frame medians listed | consistent |

### §4.3 ring check (`ring_check.txt`, regenerated identical)

| claim | report value | regenerated value | match? |
|---|---|---|---|
| frames | 55 | 55 (every 4th frame) | yes |
| background median of A | 0.00 at every radius | −0.002 to 0.004 | yes |
| robust sd for r ≤ 6 px | 0.32–0.39 | 0.320–0.385 | yes |
| robust sd at 29 px | 0.20 | 0.200 | yes |
| below bound 2/√(πr) at every radius | yes | yes at all 13 radii (closest: 0.200 vs 0.21 at 29 px) | yes |
| target median of A, 3.9–23 px | 2.5–3.7 | 3.7, **3.8**, 3.29, 3.36, 3.2, 2.46, 3.06, 3.46, 2.79, i.e. 2.46–3.8 | **minor NO**: the upper end is 3.8 (at 4.9 px), not 3.7 |
| small ring about twice the background spread of a large one | ~2× | 0.385 / 0.200 = 1.9 | yes |

### §0 / §5.1 result, sweep, mine-free

| claim | report value | regenerated value | match? |
|---|---|---|---|
| errors / AP missed / AT missed / FA | 322 / 149 / 128 / 45 | `error_table.py` re-run: 277 misses (149 AP + 128 AT), 45 FA; objects identical to `final_r1d/pred.npz` | yes |
| per-session (morning, noon, afternoon) | 23/47, 91/579, 24, 138; 82/223, 9/483, 7, 98; 44/129, 28/302, 14, 86 | same (`final_r1d/summary.txt`; `base` row of `variants.tsv`; the `no_thermal` re-run matches the same base) | yes |
| sweep L = −2 / −1 / 0 / +1 / +2 | 433 / 312 / 322 / 360 / 409 | 433 / 312 / 322 / 360 / 409 | yes |
| "within 10 errors of the best" | 10 | 322 − 312 = 10 | yes |
| mine-free frames | 37 | 37 | yes |
| answers | 27 | 27 | yes |
| on the mirror seam | 5 | 5 (x = 317–320: f0027, f0102 ×2, f0178, f0207) | yes |
| 11 objects seen twice | 22 = 11 × 2 | 22 answers in 11 mirror pairs | yes |
| 0.3 answered objects per mine-free frame | 0.3 | 11 / 37 = 0.30 | yes |
| "(1 in 11 morning frames, …)" | 1 morning | the only morning answer (f0027, x = 319) is a **seam** answer, i.e. one of the 5 excluded, so 0 of the 11 objects are in the morning | **NO**: internal inconsistency |
| full-frame FA rate | 45/217 = 0.21 | 0.207 | yes |
| time / memory | 1.6–1.9 s, 330 MB | `time_mem.txt` (not re-run; not asked) | not re-run |

### §5.2 recall (`recall_tables3.txt`, regenerated identical)

| claim | report value | regenerated value | match? |
|---|---|---|---|
| AT plastic, morning / noon / afternoon / all | 439/480 (0.91), 421/425 (0.99), 248/275 (0.90), 1108/1180 (0.94) | same | yes |
| AT metal | 49/99 (0.49), 53/58 (0.91), 26/27 (0.96), 128/184 (0.70) | same | yes |
| AP plastic | 11/25 (0.44), 119/168 (0.71), 54/83 (0.65), 184/276 (0.67) | same | yes |
| AP metal | 13/22 (0.59), 22/55 (0.40), 31/46 (0.67), 66/123 (0.54) | same | yes |
| size table, 9 bins (found/total) | 0/9, 10/39, 41/77, 64/111, 254/327, 475/536, 283/303, 185/186, 174/175 | same | yes |
| size table recalls | 0.00, 0.26, 0.53, 0.58, 0.78, 0.89, 0.93, 0.99, 0.99 | same | yes |
| §0: recall ≥14 px / 8–14 px / <6 px | 0.99 / 0.89–0.93 / <0.6 | 0.99 / 0.89–0.93 / ≤0.58 | yes |
| median u_V, half-size <4 / 4–6 / 6–8 / >11 | 5.0 / 9.4 / 12.7 / 15.1 | 5.0 / 9.4 / 12.7 / 15.1 | yes. The value is that of the *most probable* candidate in the box, which the report calls "the best candidate" |
| strongest background candidate per frame, median u_V | 5.2–6.0 in every band | 6.0, 5.6, 5.4, 5.2 | yes |
| <4 px targets with <6 nats in both sensors | 56% | 0.56 | yes |
| border boxes found | 72/93 (0.77) vs 0.85 inside | 72/93 (0.77); interior 1414/1670 (0.85) | yes |
| §6.2(a): 50 of 99 morning metal AT missed; 49% found | 50 / 49% | 99 − 49 = 50; 0.49 | yes |

### §5.3 calibration (`calibration3.txt`, regenerated identical)

| claim | report value | regenerated value | match? |
|---|---|---|---|
| background candidates | 639,374 | 639374 | yes |
| u_V tail, t = 1, 2, 3, 4, 5, 6, 8 | 0.209, 0.069, 0.021, 0.0066, 0.0022, 0.0008, 0.0001 | 0.2086, 0.0685, 0.0208, 0.0066, 0.0022, 0.0008, 0.0001 | yes |
| u_Th tail | 0.237, 0.080, 0.026, 0.0073, 0.0022, 0.0007, 0.0001 | 0.2365, 0.0795, 0.0256, 0.0073, 0.0022, 0.0007, 0.0001 | yes (0.2365 → 0.237 is a rounding call) |
| u_S tail | 0.360, 0.123, 0.034, 0.0058, 0.0004, 0, 0 | 0.3599, 0.1234, 0.0343, 0.0058, 0.0004, 0.0000, 0.0000 | yes |
| e^{−t} row | 0.368 … 0.0003 | 0.3679 … 0.0003 | yes |
| "tails below nominal by a factor 2–3" | 2–3 | u_V: 1.8 (t=1) to 3.1 (t=6); u_Th: 1.6 to 3.6; u_S: about 1.0 at t ≤ 2 | approximate. True for V and Th at t ≥ 2; not for u_S, which the report treats separately |
| independence ratio (1,1), (2,2), (3,3), (4,4) | 0.69, 0.82, 1.27, 2.9 | 0.69, 0.82, 1.27, 2.92 | yes |
| posterior bins: objects | 138,138; 7,198; 694; 126; 53; 76; 100; 132; 222; 979 | same | yes |
| posterior bins: mean posterior | 0.001 … 1.000 (10 values) | same | yes |
| posterior bins: fraction targets | 0.000, 0.010, 0.112, 0.405, 0.736, 0.816, 0.890, 0.962, 0.977, 0.996 | same | yes |
| §0: 0.6–0.8 → 82%; 0.95–0.99 → 96% | 82% / 96% | 0.816 / 0.962 | yes |
| median a_V morning / noon / afternoon | 0.12 / 0.08 / 0.10 | 0.12 / 0.08 / 0.1 | yes |
| median a_Th | 0.15 / 0.34 / 0.25 | 0.15 / 0.34 / 0.25 | yes |
| median a_S | 0.61 / 0.62 / 0.70 | 0.61 / 0.62 / 0.7 | yes |
| π_b for the four bands | ≈ 0.0012, 0.010, 0.015, 0.012 | per-session medians: band 0: 0.0012/0.0012/0.0015; band 1: 0.0111/0.0097/0.0080; band 2: 0.0183/0.0153/0.0135; band 3: 0.0111/0.0123/0.0123 | yes, as a rough summary (no pooled median is printed) |

### §6 catalogue (`error_catalogue_final_counts3.txt`, regenerated identical)

| claim | report value (morning, noon, afternoon, all, AP, AT) | regenerated value | match? |
|---|---|---|---|
| clear | 70, 31, 23, 124, 51, 73 | same | yes |
| a dot | 1, 48, 29, 78, 66, 12 | M-tiny: same | yes |
| faint | 27, 5, 14, 46, 23, 23 | M-lowcontrast: same | yes |
| cut by the border | 12, 6, 5, 23, 7, 16 | same | yes |
| nothing visible | 1, 1, 0, 2, 1, 1 | same | yes |
| not catalogued | 3, 0, 1, 4, 1, 3 | same | yes |
| misses / FA catalogued | 273 of 277 / 42 of 45 | 277 − 4 / 45 − 3 | yes |
| catalogued misses found by the final rule | 12, 10 clear | 12, {'M-clear': 10, 'M-tiny': 2} | yes |
| §6.3 FA categories | mine 14, thermal 8, hole 6, stone 5, tuft 3, soil 2, border 2, other 2, uncatalogued 3 | same | yes |

### §5.4 / §5.5 / §7 variant tables (`variants.tsv`, not re-run except three rows)

| claim | report value | value in the TSV | match? |
|---|---|---|---|
| ablation table (7 rows × 7 numbers) | — | `variants.tsv` and `variants_tables.md` | 7/7 rows equal |
| sensitivity table (29 rows) | — | same | 29/29 rows equal |
| stress table (10 rows) | — | same | 10/10 rows equal |
| `reports/variants_tables.md` | — | regenerated by `variants_md.py` in the copy | IDENTICAL |
| derived numbers in the text: thermal worth 162 (noon 5), line vote 102, context 12, k₀=15 +33, cap 8 +43 found / +24 FA, thresholds −10 / +38, green +31 (morning 16), gamma +12, log +26 (morning −17), blur +47, JPEG +104 | — | recomputed from the TSV | all equal |
| "21 of the 27 changes of convention move the result by ≤ 6" | 21 | 21 of 27 | yes |
| §4.6: refit context 316, without thermal 842 vs 484 | 316 / 842 / 484 | `context_em` 316, `no_thermal_context_em` 842, `no_thermal` 484 | yes |
| §7 colour contrast: misses 221, FA 589 (810); 3-population 811 | 221 / 589 / 810 / 811 | `work/runs/v5_ci_A,CI/summary.txt`: 98 + 123 = 221, 589, 810; `v5_ci3_o0`: 811 | yes (from run summaries, not from the 4 TSVs) |
| §7 union (Bonferroni) | 534 | `v5_ci_A\|CI`: 534 | yes |
| §7 square4: 361; +28 AT, +13 AP missed | 361 / 28 / 13 | 361; 156 − 128 = 28; 162 − 149 = 13 | yes |
| §7 square4: time ×2.5 | ×2.5 | max per-frame time 14.9 s vs 5.1 s = ×2.9 (a noisy max under parallel load) | approximate; not a reproducible quantity |
| §7 square6: 368 vs 316 at that stage | 368 / 316 | `variants_r1c_emcontext.tsv`: square6 368, base 316 | yes |
| §7 shift10: 320; −8 AT missed, +6 FA | 320 / 8 / 6 | 320; 128 − 120 = 8; 51 − 45 = 6 | yes |
| §7 local normalisation: 472 (σ=8), 423 (σ=16) vs 422 | 472 / 423 / 422 | `v5_local8` 472, `v5_local16` 423; 422 = `base` of `variants_oldbase.tsv` | yes |
| §7 best band per sensor: 490 vs 450 | 490 / 450 | `v5_d3_x1` 490, `v5_d3_x0` 450 | yes |
| §7 thermal line vote `line_vt`: 337 vs 328, cited as `variants_explore.tsv` | 337 / 328 | `line_vt` 337 and `line_v` 328 exist **only in `variants_oldbase.tsv`**, not in `variants_explore.tsv` | numbers yes; **citation wrong** |
| §7 / §4.8: 0.7 px, weight 2, three scales: 310, 305, 315 vs 328 (`variants_explore.tsv`) | 310 / 305 / 315 / 328 | explore: `L_sl0.7` 310, `L_wt2` 305, `L_ms3` 315; the 328 baseline is `line_v` in `variants_oldbase.tsv` | numbers yes; baseline file mis-cited |
| §7 log votes: 354 alone, 324 added; morning 138 → 124–125, afternoon 86 → 99–110 | — | `exp_logonly` 354 (125, 110), `exp_logvote` 324 (124, 99) | yes |
| §7 zero-inflated: 312, AT −10, FA +3 | 312 / 10 / 3 | `exp_zi` 312; 118 vs 128; 48 vs 45 | yes |
| `variants_partial_r1c.tsv` | (cited in §9 only) | a single `base` row, 316 = the r1c stage | consistent |

### Variant re-runs in the copy (`run_variant.py`, 4 processes)

| variant (run name, arguments) | errors, AP, AT, FA, morning, noon, afternoon in `variants.tsv` | regenerated | match? |
|---|---|---|---|
| `no_thermal` (`--no-thermal`) | 484, 106, 217, 161, 283, 103, 98 | 484, 106, 217, 161, 283, 103, 98 | yes |
| `wcap_8` (`w_cap=8`) | 303, 124, 110, 69, 139, 91, 73 | 303, 124, 110, 69, 139, 91, 73 | yes |
| `k0_15` (`k0=15`) | 355, 163, 156, 36, 155, 110, 90 | 355, 163, 156, 36, 155, 110, 90 | yes |

For all three runs, `work/runs/var_<name>/pred.npz` in the copy equals the lab's file: 434/434 arrays, every object
(y, x, score) of every frame. All three exited with code 0, taking 8.4, 14.1 and 14.5 min with 4 processes on a machine
at load ~36. Only the last TSV column (maximum time per frame: 19.8 / 28.1 / 24.9 s vs 5.3 / 6.2 / 6.2 s) differs, as
expected from the load.

## Mismatches and unsupported wording (complete list)

1. **§2.2 M5 "never less than 1.4" (nearest neighbour).** `data_facts.txt` prints the 1st percentile (1.41). The minimum
   is 0.81 AT sizes, and 15 boxes lie below 1.4.
2. **§1 "the green channel never goes below 8–15 there".** 8–15 is the range of the per-frame 1st percentile. The
   per-frame minimum is 0 in 40 of 59 afternoon frames. The rendering difference is real, but "never goes below" is
   wrong.
3. **§4.3 "median of A is 2.5–3.7 at every radius from 3.9 to 23 px".** The file gives 2.46–3.8; 3.8 is at 4.9 px.
   Minor.
4. **§5.1 mine-free "(1 in 11 morning frames …)".** The only morning answer is on the mirror seam, i.e. one of the 5
   excluded, so none of the "11 objects" is in the morning. Internal inconsistency.
5. **§7 `line_vt` 337 vs 328, and the "328 at that stage" baseline of §4.8 / §7.** Both are cited as
   `variants_explore.tsv` but are in `work/tables/variants_oldbase.tsv`. The numbers are correct.
6. **§4.8 bands row "AP/AT 0.25–0.75" vs §1 "0.25–0.7".** The file gives 0.70 at the 90th percentile. Internal
   inconsistency.
7. **Approximate only:** "square rims time ×2.5" (the TSV gives ×2.9, from a noisy max over a parallel run); "tails
   below nominal by a factor 2–3" (1.6–3.6 for V and Th, about 1 for u_S at small t); π_b medians (a rough pooled
   summary not printed by the script).

**Numbers not found in any output of the named scripts:** none of the quoted numbers is missing. The §7 colour-contrast,
local-normalisation and best-band numbers come from `work/runs/v5_*/summary.txt`, not from a TSV; the report cites
them as "runs", which is accurate.

**Scripts that failed:** none.
