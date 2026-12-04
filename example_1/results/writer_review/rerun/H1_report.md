# H1 report: re-run of the writer's light scripts

Working directory for every command: `/lab_writer`. Environment for every python call:
`PYTHONDONTWRITEBYTECODE=1 NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1`, python run as `python3 -B`.
At most 2 processes at a time. All outputs are in `writer_review/rerun/H1/`.

Operator copies:
- `writer_review/rerun/op_H1/` = `cp writer/operator/*.py`; its md5s equal `writer/work/operator_md5.txt` (checked at the start and again at the end).
- `writer_review/rerun/op_lab_H1/` = `cp writer/work/variants/lab/*.py`; md5s equal the originals (`H1/op_lab_H1_md5.txt`). Extra fact:
  all 8 files of `writer/work/variants/lab/` are byte-identical to `lab/operators/final/` (checked with `cmp`).

Scripts I wrote or copied (all in `writer_review/rerun/scripts/`):
- `below_t0_H1.py`: copy of `writer/scripts/below_t0.py`; ONLY line 5 changed: `'operator'` -> `'op_H1'` in the `sys.path.insert` line
  (so it imports `writer_review/rerun/op_H1`). Reason: `body.py` sets numba `cache=` to "operator directory is writable", and
  `writer/operator/` is writable, so importing it from there could write a cache in `writer/operator/`.
- `h1_cmp_org.py` (compares two evaluate csv files woman by woman), `h1_time_mem.py` (item 10). New, read-only on inputs.

Check at the end: `find writer organiser_run data -newermt "2026-11-22 19:55"` returns nothing; no `__pycache__` in `writer/`,
`organiser_run/`, `data/` (the `__pycache__` dirs present under `lab/` date from 2026-11-22 00:04-00:28, before this task).

## 1. md5 of the operator

    cd writer; md5sum operator/*.py > ../writer_review/rerun/H1/operator_md5.txt
    diff work/operator_md5.txt ../writer_review/rerun/H1/operator_md5.txt

Identical (8 files).

## 2. evaluate.py

    python3 -B writer/scripts/evaluate.py organiser_run/outputs   --csv H1/eval_organiser.csv > H1/eval_organiser.txt
    python3 -B writer/scripts/evaluate.py writer/work/runs/final  --csv H1/eval_final.csv     > H1/eval_final.txt
    python3 -B writer/scripts/evaluate.py writer/work/runs/lab    --csv H1/eval_lab.csv       > H1/eval_lab.txt

(b) `diff writer/work/eval_final.txt H1/eval_final.txt`: identical. Also `eval_final.csv`: identical. Result 0 / 3 / 5 / 16, 39 targets, 38 women.

(c) `diff writer/work/eval_lab.txt H1/eval_lab.txt`: the summary lines are identical (0 / 2 / 5 / 14, 39, 38); the writer's saved file
holds only the 6 summary lines (made with `--quiet` or equivalent), mine also the per-woman lines. Diff:

    0a1,14
    > w01 targets 2 not found 1 false regions 0
    > w02 targets 2 not found 0 false regions 1
    > w03 targets 2 not found 1 false regions 0
    > w08 targets 2 not found 1 false regions 0
    > w09 targets 2 not found 1 false regions 1
    > w11 targets 2 not found 1 false regions 0
    > w12 targets 0 not found 0 false regions 3  WOMAN FALSE
    > w13 targets 0 not found 0 false regions 1  WOMAN FALSE
    > w14 targets 2 not found 0 false regions 1
    > w17 targets 2 not found 0 false regions 1
    > w23 targets 2 not found 0 false regions 3
    > w25 targets 4 not found 0 false regions 1
    > w28 targets 2 not found 0 false regions 1
    > w34 targets 1 not found 0 false regions 1

`diff writer/work/eval_lab.csv H1/eval_lab.csv`: identical.

(a) organiser outputs: 0 / 3 / 5 / 16, target regions 39, women 38, women with a target 19 — the same as `organiser_run/summary.json`
(5, 16, 0, 3; women_with_suspicious_region 19; target_regions 39). Woman by woman:

    python3 -B writer_review/rerun/scripts/h1_cmp_org.py H1/eval_organiser.csv organiser_run/errors_by_woman.csv

-> "38 women compared on [target_regions, target_regions_not_found, false_regions, has_suspicious_region, diagnosed, woman_missed,
woman_false]; 0 differ". Also `H1/eval_organiser.txt` is identical to `writer/work/eval_final.txt` and `H1/eval_organiser.csv` to
`writer/work/eval_final.csv`.

## 3. compare_runs.py

    python3 -B writer/scripts/compare_runs.py organiser_run/outputs writer/work/runs/final  -> 152 images compared, 0 differ -> IDENTICAL
    python3 -B writer/scripts/compare_runs.py writer/work/runs/final organiser_run/outputs  -> 152 images compared, 0 differ -> IDENTICAL
    python3 -B writer/scripts/compare_runs.py writer/work/runs/lab writer/work/runs/final   -> H1/cmp_lab_vs_final.txt
    python3 -B writer/scripts/compare_runs.py writer/work/runs/final writer/work/runs/final_mixed -> H1/cmp_final_vs_mixed.txt
    python3 -B writer/scripts/compare_runs.py writer/work/runs/final writer/work/runs/r_c23       -> H1/cmp_final_vs_c23.txt

(I ran the organiser comparison both ways because the script only loops over the files of its first argument.)
Note: compare_runs.py compares region_scores, region_labels and mc only; it does not compare mc_threshold or region_threshold.

- lab vs final: `w38/CC_recent.npz scores [] -> [0.86]`, `w38/MLO_recent.npz scores [] -> [0.86]`, "152 images compared, 2 differ".
  Byte-identical (`cmp`) to `writer/work/cmp_final_vs_lab.txt` (the writer's file name says final_vs_lab, but its content is the
  lab -> final direction, same as my command).
- final vs final_mixed: 152 compared, 0 differ -> IDENTICAL; identical to `writer/work/cmp_final_vs_mixed.txt`.
- final vs r_c23: 152 compared, 0 differ -> IDENTICAL; identical to `writer/work/cmp_final_vs_c23.txt`.

What the other runs directories are, as far as the writer's files say (no guessing beyond them):
- `final_mixed` (w*/ files 18:00, dir 18:05; has internals.pkl, log.txt, columns.json = a full run): `writer/STATE.md` line 19:
  "full run of writer/operator, temporal.py edited mid-run (object area). Outputs identical to r_c23." (`writer/operator/temporal.py`
  mtime 18:03; `runs/final` w*/ files 18:08-18:13.)
- `r_c23` (17:50-17:51; npz + back.pkl only = a replay; `writer/work/r_c23.log` 17:51 "replayed 38 women -> .../runs/r_c23"):
  STATE.md line 18: "replay with C2 + C3 (before the object-area fix). 0 / 3 / 5 / 16." Which operator directory it replayed and from
  which internals is not recorded in the log.
- `replay_lab` (17:38; replay; `replay_lab.log` "replayed 38 women -> .../runs/replay_lab"): CHANGES.md line 22-23: replaying the
  lab's tables through the lab's back end "reproduces the lab's run on all 152 images (work/runs/replay_lab)".
- `replay_lab_rg` (17:39; replay; `replay_lab_rg.log` "replayed 38 women -> .../runs/replay_lab_rg"): no document in writer/ describes
  it. I cannot tell from the files whether `--regroup` was used (the log line does not record arguments).
- `v_c2_regp` (17:40; replay): STATE.md line 37 "C2 alone on the lab's tables: identical to work/runs/lab"; CHANGES.md line 55 same.
  `writer/work/variants/c2_regp/` (files 17:40:19) differs from `variants/lab/` only in temporal.py line 184
  (`p = 1-np.exp(...)` -> `p = min(1.0, ...)`).
- Times for reference: runs/lab w*/ 17:28 (runs_lab.log 17:34), variants/lab files 17:47, eval_lab.txt 17:35.

## 4. lab_rule.py

    python3 -B writer/scripts/lab_rule.py writer/work/runs/lab   H1/lab_rule_lab.txt
    python3 -B writer/scripts/lab_rule.py writer/work/runs/final H1/lab_rule_final.txt

- `diff writer/work/lab_rule.txt H1/lab_rule_lab.txt`: only line 1 differs (path as typed):
  `< lab_rule: runs = work/runs/lab` / `> lab_rule: runs = writer/work/runs/lab`. All other lines identical.
- `diff writer/work/lab_rule_final.txt H1/lab_rule_final.txt`: only line 1 (`work/runs/final` vs `writer/work/runs/final`).
- First line of the writer's saved files: `lab_rule.txt` -> `lab_rule: runs = work/runs/lab`; `lab_rule_final.txt` ->
  `lab_rule: runs = work/runs/final`.
- The two saved files are NOT byte-identical (md5 e2312d67... vs a7afba46...; same size 2611 bytes). Last lines:
  lab: "groups at the rule: 29; dismissed: 4; with pe <= 0.01: 5; ... (kept by the count): 1";
  final: "groups at the rule: 29; dismissed: 2; with pe <= 0.01: 3; ... (kept by the count): 1".
  They differ on line 1, on the summary line, and on 21 of the 29 group lines (pe column; also the dismissed column for
  w38 CC 1855/2886 and w38 MLO 2303/2667, "yes" in lab, "no" in final).

## 5. m_nopair.py / m_notime.py (replays)

    python3 -B writer/scripts/m_nopair.py writer_review/rerun/op_H1 writer/work/runs/final H1/v_nopair H1/m_nopair.txt
    python3 -B writer/scripts/m_notime.py writer_review/rerun/op_H1 writer/work/runs/final H1/v_notime H1/m_notime.txt

stderr empty for both. `diff writer/work/m_nopair.txt H1/m_nopair.txt` and `diff writer/work/m_notime.txt H1/m_notime.txt`: only
line 1 (operator path and output dir) differs; all other lines identical.

    python3 -B writer/scripts/compare_runs.py H1/v_nopair writer/work/runs/v_nopair  -> 152 images compared, 0 differ -> IDENTICAL
    python3 -B writer/scripts/compare_runs.py writer/work/runs/v_nopair H1/v_nopair  -> 152, 0 differ -> IDENTICAL
    python3 -B writer/scripts/compare_runs.py H1/v_notime writer/work/runs/v_notime  -> 152, 0 differ -> IDENTICAL
    python3 -B writer/scripts/compare_runs.py writer/work/runs/v_notime H1/v_notime  -> 152, 0 differ -> IDENTICAL

## 6. below_t0.py

    python3 -B writer_review/rerun/scripts/below_t0_H1.py writer/work/runs/final > H1/below_t0.txt

(copy with line 5 changed, see top). `diff writer/work/below_t0.txt H1/below_t0.txt`: identical
(objects 38826, 0 below T0; S >= -3: 15187, 0; group members 731, 0).

## 7. minimal_group.py

    python3 -B writer/scripts/minimal_group.py writer/work/runs/final writer_review/rerun/op_H1 H1/minimal_group.txt

(about 6-10 min). `diff writer/work/minimal_group.txt H1/minimal_group.txt`: only the two path lines differ:

    1c1
    < minimal_group: runs = work/runs/final; images 152
    > minimal_group: runs = writer/work/runs/final; images 152
    15c15
    < zone used: work/runs/final/w09/internals.pkl CC_prior: |Z| = 18793 mm2, grid pitch 1.120 mm; centre at 58.2 mm from the border of Z
    > zone used: writer/work/runs/final/w09/internals.pkl CC_prior: |Z| = 18793 mm2, grid pitch 1.120 mm; centre at 58.2 mm from the border of Z

All four k-tables identical to `minimal_group.txt`.

The writer's three saved files: `minimal_group.log` (18:37:59) and `minimal_group_edge.txt` (19:25:35) are byte-identical
(md5 eb15f8ea...). `minimal_group.txt` (19:31:42, md5 adcc9e18...) differs from both in line 15 and in table rows; my rerun
matches `minimal_group.txt`, not the .log/_edge files. `diff minimal_group.txt minimal_group.log` (same as vs _edge), first 40 lines:

    15c15
    < zone used: ... CC_prior: |Z| = 18793 mm2, grid pitch 1.120 mm; centre at 58.2 mm from the border of Z
    > zone used: ... CC_prior: |Z| = 18793 mm2, grid pitch 1.120 mm; centre at 104.1 mm from the border of Z
    22c22
    <      7 |     3     3     3     3     5
    >      7 |     3     3     3     4     5
    25,28c25,28
    <     50 |     3     3     4     5     6
    <    100 |     4     4     4     6     8
    <    200 |     4     4     5     7    12
    <    400 |     5     5     6     9    17
    ---
    >     50 |     3     3     3     4     6
    >    100 |     4     4     4     5     7
    >    200 |     4     4     5     6     9
    >    400 |     5     5     6     8    12
    37c37
    <     20 |     3     3     3     4     6
    >     20 |     3     3     4     4     6
    39,41c39,41
    <    100 |     4     4     5     6     9
    <    200 |     4     4     5     8    12
    <    400 |     5     5     7    10    18
    ---
    >    100 |     4     4     4     5     7
    >    200 |     4     4     5     7    10
    >    400 |     5     5     6     8    13
    48c48
    <      7 |     3     3     3     3     5
    >      7 |     3     3     3     4     5
    52,54c52,54
    <    100 |     4     4     4     6     9
    <    200 |     4     4     5     7    11
    <    400 |     5     5     6     8    14
    ---
    >    100 |     4     4     4     6     8
    >    200 |     4     4     5     6    10
    >    400 |     5     5     6     8    13
    (further hunk 63,67c63,67: rows n = 20, 50, 100, 200, 400 of the 4th table differ)

STATE.md says the old (edge) output was kept as `minimal_group_edge.txt`; the `.log` is the same content.

## 8. target_geometry.py

    python3 -B writer/scripts/target_geometry.py writer/work/runs/final data H1/target_geometry.txt

`diff writer/work/target_geometry.txt H1/target_geometry.txt`: identical.

## 9. Replay checks (C1/C3 isolation)

    python3 -B writer/scripts/replay.py writer_review/rerun/op_H1     writer/work/runs/final H1/replay_final
    python3 -B writer/scripts/compare_runs.py H1/replay_final writer/work/runs/final             -> 152 images compared, 0 differ -> IDENTICAL
    python3 -B writer/scripts/replay.py writer_review/rerun/op_lab_H1 writer/work/runs/lab   H1/replay_lab
    python3 -B writer/scripts/compare_runs.py H1/replay_lab writer/work/runs/lab                 -> 152 images compared, 0 differ -> IDENTICAL
    python3 -B writer/scripts/replay.py writer_review/rerun/op_H1     writer/work/runs/lab   H1/replay_finalop_on_lab
    python3 -B writer/scripts/compare_runs.py H1/replay_finalop_on_lab writer/work/runs/final    -> 152 images compared, 0 differ -> IDENTICAL

All three replays exited 0 with "replayed 38 women". The third replay ran without error although the column layouts differ:
`runs/lab/columns.json` COLS has 22 columns (y x oct W dyn T8 T15 T30 dskin gray cg barea bext leak h0 h1 h2 h3 G body sy sx),
`runs/final/columns.json` has 15 (y x oct W dyn T8 T15 T30 dskin gray cg G body sy sx); the first 11 (y..cg) are at the same
positions, G/body/sy/sx are not. MB lists are the same. I did not check which columns the back end reads.
Extra (not asked): `compare_runs.py H1/replay_lab writer/work/runs/replay_lab` -> IDENTICAL; `compare_runs.py H1/replay_final
writer/work/runs/r_c23` -> IDENTICAL.

## 10. Time and memory

    python3 -B writer_review/rerun/scripts/h1_time_mem.py organiser_run/logs writer/work/runs/final > H1/time_mem.txt

| source | quantity | min | median | max (woman) |
|---|---|---|---|---|
| organiser_run/logs/*.json | time_s (wall) | 25.1 (w02) | 45.2 | 101.2 (w37) |
| organiser_run/logs/*.json | peak_memory_mb | 674 (w02) | 894 | 1293 (w37) |
| runs/final internals.pkl | time | 19.5 (w19) | 53.2 | 152.9 (w37) |
| runs/final internals.pkl | maxrss_mb | 557.0 (w02) | 791.4 | 1199.4 (w37) |

Per-woman table in `H1/time_mem.txt`. The report's "median 53 s, at most 153 s, at most 1.2 GB (median 0.8)" matches the
internals of `runs/final` (53.2 s, 152.9 s, 1199.4 MB, 791.4 MB). The organiser's run gives median 45.2 s, max 101.2 s, max
1293 MB, median 894 MB (organiser summary.json: longest_s 101.2, largest_memory_mb 1293).

## Not done
- I did not run below_t0, target_geometry or minimal_group on `runs/lab` (not asked).
- I did not inspect which object-table columns the back end reads (item 9, third replay).
- I did not compare thresholds (mc_threshold, region_threshold) between runs; compare_runs.py does not either.
