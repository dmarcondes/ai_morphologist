# H2: re-run of six measurement scripts on writer/work/runs/final

Root: `/lab_writer` (abbreviated `$R` below). Everything written is under `$R/writer_review/rerun/H2/`.

## Setup
- Operator copy: `cp writer/operator/*.py writer_review/rerun/H2/op/`. md5sum of the 8 files of the copy equals the original
  (`H2/op_md5_orig.txt` = `H2/op_md5_copy.txt`; same values as `writer/work/operator_md5.txt`). After copying I made the copy
  read-only (`chmod a-w`) so that no numba cache is written into it. Its md5 was unchanged after all runs.
- Environment of each run: `NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1`,
  `python3 -B` (Python 3.14.4), cwd `$R/writer_review/rerun/H2`, 2 processes at a time (`xargs -P 2`, wrapper `H2/run_one.sh`).
  Wall-clock times below were measured with 2 jobs running concurrently on a machine shared with other helpers.
- Write check before the runs: I grepped all six scripts plus `replay.py` and `evaluate.py` for `open(`, `makedirs`, `savefig`, `dump`,
  `shutil`, `write`. The only writes are the output file(s) given as arguments. `m_errors.py` also has its operator copy (see below).
  `replay.load_operator` and `evaluate.evaluate` only read. The `pickle.dump`/`makedirs` in `replay.replay()` and the `--csv` write
  in `evaluate.main()` are never called.
- Check after the runs: a listing (path, size, mtime) of `writer/ lab/ data/ organiser_run/` taken before and after the runs is
  identical (`H2/logs/snapshot_before.txt`, `snapshot_after.txt`), so nothing was written there. No `__pycache__` was created.
- m_errors.py has hard-coded paths, so I ran a copy instead: `writer_review/rerun/H2/scripts/m_errors.py` (I put it under `H2/`, not
  under `rerun/scripts/` as the common brief says, because the task asks for everything under `H2/`). I changed two lines and
  nothing else (`diff` of the copy against the original shows only these two):
  - line 34: `HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = ...` became
    `HERE = '/lab_writer/writer/scripts'; ROOT = os.path.dirname(os.path.dirname(HERE))`.
    Without this change, ROOT would point to `writer_review` (wrong data path), and evaluate/replay would not be importable.
    With it, `writer/scripts` stays importable through the script's own `sys.path.insert(0, HERE)`, and only reading happens there.
  - line 60: `tmp = os.path.join(ROOT, 'writer', 'work', 'tmp_m_errors', 'op')` became
    `tmp = os.path.join(ROOT, 'writer_review', 'rerun', 'H2', 'tmp_m_errors', 'op')`. The copy made there has the same md5 as the
    original.
- Outputs: `H2/out/`; stdout/stderr: `H2/logs/<name>.log`; command and time: `H2/logs/<name>.cmd`. All six exited with rc=0.
  For m_paint, m_tissue and m_groups, stdout is identical to the output file.

Below, `$W = $R/writer`, `$H = $R/writer_review/rerun/H2`, `RUNS = $R/writer/work/runs/final`.

## 1. m_paint.py
Command: `python3 -B $W/scripts/m_paint.py RUNS $H/out/m_paint_final.txt` (run time 334.9 s)
Diff against `writer/work/m_paint_final.txt`: **identical (128 lines)**, header line included.

`m_paint.txt` vs `m_paint_final.txt` (writer's files):
- `m_paint.txt` header: runs = `.../writer/work/runs/lab`. `m_paint_final.txt` header: runs = `.../writer/work/runs/final`.
  `m_paint_final.txt` and `m_paint_final.log` are identical.
- Diff (6 changed lines): the header line, plus section (e):
  ```
  m_paint.txt (lab):        line 127   "  w38      n     0      -   0.96"   (at the end of the table)
  m_paint_final.txt (final): line 106  "  w38      n     2   0.86   0.96"   (higher up the sorted table)
  m_paint.txt (lab):        "women with target 19: answered 19, a target found 19; women without 19: answered 2"
  m_paint_final.txt (final): "women with target 19: answered 19, a target found 19; women without 19: answered 3"
  ```
  All other lines are equal.

## 2. m_tissue.py
Command: `python3 -B $W/scripts/m_tissue.py RUNS $H/out/m_tissue_final.txt` (run time 98.3 s)
Diff against `writer/work/m_tissue_final.txt`: **only the header line (line 1) differs, and only in the path** (39 lines each):
```
< m_tissue.py  runs=work/runs/final  images=152  away = >8 px from paint (body: whole extent bbox: True)
> m_tissue.py  runs=/lab_writer/writer/work/runs/final  images=152  away = >8 px from paint (body: whole extent bbox: True)
```
(The script prints the runs argument as given. The writer gave the relative path `work/runs/final`.) No numeric differences.

`m_tissue.txt` vs `m_tissue_final.txt` (writer's files): `m_tissue.txt` was made from `writer/work/runs/lab` (header
`runs=writer/work/runs/lab`) and `m_tissue_final.txt` from `work/runs/final`. Only line 1 differs (the runs path). The other
38 lines are identical. `m_tissue_final.txt` = `m_tissue_final.log`.

## 3. m_groups.py
Command: `python3 -B $W/scripts/m_groups.py RUNS $H/out/m_groups_final.txt $H/op` (run time 432.0 s)
Diff against `writer/work/m_groups_final.txt`: **only the header line differs, and only in the operator path** (34 lines each):
```
< ... runs = /lab_writer/writer/work/runs/final; operator = /lab_writer/writer/operator. women: 19 with target regions, 19 without.
> ... runs = /lab_writer/writer/work/runs/final; operator = /lab_writer/writer_review/rerun/H2/op. women: 19 with target regions, 19 without.
```
No numeric differences. Section (c), with the regrouping and the uniform relocations (fixed seeds), was reproduced exactly.

`m_groups.txt` vs `m_groups_final.txt` (writer's files): `m_groups.txt` header has runs = `writer/work/runs/lab` and operator =
`writer/work/variants/lab`. `m_groups_final.txt` has runs = `writer/work/runs/final` and operator = `writer/operator`.
Only line 1 differs. The other 33 lines are identical. `m_groups_final.txt` = `m_groups_final.log`.

## 4. m_time.py
Command: `python3 -B $W/scripts/m_time.py RUNS $H/op $H/out/m_time.txt` (run time 330.7 s)
Diff against `writer/work/m_time.txt`: **only the header line differs, and only in the operator path** (279 lines each):
```
< H6 m_time: runs = .../writer/work/runs/final  operator = /lab_writer/writer/work/tmp_m_time/op
> H6 m_time: runs = .../writer/work/runs/final  operator = /lab_writer/writer_review/rerun/H2/op
```
No numeric differences. Today, `writer/work/tmp_m_time/op/*.py` has the same md5 as `writer/operator` (I checked; I only read it).
I cannot check what it held when the writer ran the script.

## 5. m_views.py
Command: `python3 -B $W/scripts/m_views.py RUNS $H/out/m_views.txt $H/op` (run time 398.0 s)
Diff against `writer/work/m_views.txt`: **only the header line differs, and only in the operator path** (102 lines each):
```
< m_views: runs=.../writer/work/runs/final operator=/lab_writer/writer/work/tmp_m_views/op
> m_views: runs=.../writer/work/runs/final operator=/lab_writer/writer_review/rerun/H2/op
```
No numeric differences. Today, `writer/work/tmp_m_views/op/*.py` has the same md5 as `writer/operator`.

## 6. m_errors.py (copy with lines 34 and 60 changed, see Setup)
Command: `python3 -B $H/scripts/m_errors.py RUNS $H/op $H/out/m_errors.txt $H/out/m_errors.csv` (run time 178.7 s)
- `m_errors.txt` vs `writer/work/m_errors.txt`: **only the header line differs, and only in the operator path** (254 lines each):
  ```
  < H8: errors of the operator on the 38 training women. runs: writer/work/runs/final  operator: writer/operator
  > H8: errors of the operator on the 38 training women. runs: writer/work/runs/final  operator: writer_review/rerun/H2/op
  ```
  Line 2, the replay check, reads "... for 38 of 38 women" in both files.
- `m_errors.csv` vs `writer/work/m_errors.csv`: **identical (676 lines)**.
- Today, `writer/work/tmp_m_errors/op/*.py` has the same md5 as `writer/operator`.

## Not done
- I did not run the scripts on `runs/lab`, so I did not regenerate `m_paint.txt`, `m_tissue.txt` or `m_groups.txt`. I only diffed the
  writer's saved files for those.
- I did not interpret any number.
