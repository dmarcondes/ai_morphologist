# H3: re-run of m_noise, m_field, m_cells, h_body_loss (front end from the images)

All files are under `writer_review/rerun/H3/` (logs `*.log`, `/usr/bin/time -v` output `time_*.txt`, diffs `diff_*.txt`).
Python 3 (`/usr/bin/python3`), numba 0.64.0, numpy 2.3.5, scipy 1.16.3.
Environment for every run (`H3/env.sh`): `NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
PYTHONDONTWRITEBYTECODE=1 NUMBA_CACHE_DIR=writer_review/rerun/H3/numba_cache`, cwd `writer_review/rerun/H3`, `python3 -B`.
The scripts ran one after the other. Each ran in the background with its log in a file.
In the commands below, `W = /lab_writer`.

## Operator copies (md5-checked)
- `writer_review/rerun/op_H3/` = copy of `writer/operator/*.py`. The md5 of all 8 files equals the original and equals
  `writer/work/operator_md5.txt` (`H3/md5_operator_orig.txt`, `H3/md5_op_H3.txt`).
- `writer_review/rerun/op_H3_lab/` = copy of `writer/work/variants/lab/*.py`. The md5 of all 8 files equals the original
  (`H3/md5_lab_orig.txt`, `H3/md5_op_H3_lab.txt`).
- After all runs both copies still have the same md5 and contain only the 8 .py files (no `__pycache__`).

## Write checks
- Before each run I grepped the script for `open(`, `makedirs`, `savefig`, `dump` and `copy`:
  - m_noise: only `open(outp,'w')`.
  - m_field: only `open(OUT,'w')`.
  - m_cells: `makedirs(OPC)`, `shutil.copy` into OPC, `makedirs(CACHE)`, `pickle.dump` into CACHE and `open(out_txt,'w')`.
    OPC and CACHE were redirected (see 3).
  - h_body_loss: `open(OUT,'w')`, and `NUMBA_CACHE_DIR` = dirname(OUT)/h_body_loss_tmp/numba_cache.
- Operator: `body.py` and `morpho.py` use `@njit(cache=CACHE)`, where CACHE = "the module's directory is writable". The copies
  are writable, so numba's cache went to NUMBA_CACHE_DIR (my folder).
- After all runs, `find writer data lab organiser_run -newer H3/.start_marker` lists nothing. The file count in those folders
  is 10568 before and after.

## 1. m_noise.py  -> identical (107 lines)
Command:
`/usr/bin/time -v python3 -B W/writer/scripts/m_noise.py W/writer_review/rerun/H3/m_noise.txt W/data W/writer_review/rerun/op_H3`
- Operator: the final-operator copy. The script's default `writer/work/variants/lab` was not used.
- Run time 8:33 wall. Max RSS 103 MB (GNU time figure). The script uses 3 worker processes plus an idle parent.
- Exit 0. `diff writer/work/m_noise.txt H3/m_noise.txt`: no output. Identical (107 lines).
- Header question: the writer's saved `m_noise.txt` does NOT show which operator directory was used. The script prints no
  path, and the file contains no line with `variants`, `operator_dir` or `/home`.
- Not done: I did not run m_noise with the lab variant. I therefore cannot say whether the lab variant gives the same file.

## 2. m_field.py  -> numerically identical (411 lines); only line 1 (path) differs
Command:
`/usr/bin/time -v python3 -B W/writer/scripts/m_field.py W/writer_review/rerun/op_H3 W/data W/writer/work/runs/final W/writer_review/rerun/H3/m_field.txt`
- Run time 3:20 wall. Max RSS 258 MB. 2 worker processes. Exit 0.
- The diff has one line, the header path:
  - `< m_field: operator .../writer/work/tmp_m_field/op, data .../data, runs .../writer/work/runs/final; 152 images`
  - `> m_field: operator .../writer_review/rerun/op_H3, data .../data, runs .../writer/work/runs/final; 152 images`
- I checked the writer's `writer/work/tmp_m_field/op/*.py` (read only). Its md5 equals `writer/operator`.

## 3. m_cells.py  -> numerically identical (140 lines); only line 1 (path) differs
- Script copied to `writer_review/rerun/scripts/m_cells_H3.py`. The only change is line 43:
  - original: `TMP = os.path.join(WRITER, 'work', 'tmp_m_cells'); OPC = os.path.join(TMP, 'op'); CACHE = os.path.join(TMP, 'cache')`
  - new: `TMP = '/lab_writer/writer_review/rerun/H3/tmp_m_cells'; OPC = os.path.join(TMP, 'op'); CACHE = os.path.join(TMP, 'cache')`
- So OPC = `H3/tmp_m_cells/op` and CACHE = `H3/tmp_m_cells/cache`. CACHE did not exist before the run, so all 38 women were
  recomputed. The writer's cache was not used.
- Command:
  `/usr/bin/time -v python3 -B W/writer_review/rerun/scripts/m_cells_H3.py W/writer_review/rerun/op_H3 W/writer/work/runs/final W/data W/writer_review/rerun/H3/m_cells.txt 2`
- Run time 16:32 wall. Max RSS 1.22 GB. 2 worker processes. Exit 0.
- The log has 152 lines "reproduced rec_ok". The output gives 152 / 152 images equal to the saved object table.
- The diff has one line, the header path:
  - `< m_cells.py: operator .../writer/operator, runs .../writer/work/runs/final, data .../data`
  - `> m_cells.py: operator .../writer_review/rerun/op_H3, runs .../writer/work/runs/final, data .../data`
- Copy check: `H3/tmp_m_cells/op` has the same md5 as `writer/operator`. The writer's `writer/work/tmp_m_cells/op` (read
  only) also has the same md5.

## 4. h_body_loss.py
- Writer's saved file, line 1: `# h_body_loss: five painted calcifications without an object; operator /lab_writer/writer/work/variants/lab`
  - The file does not print the runs dir.
  - All 5 "check:" lines say `objects == saved run: True`. I ran it with `runs/lab`, as in the docstring example.

(a) Lab variant -> numerically identical (208 lines); only line 1 (path) differs.
Command:
`/usr/bin/time -v python3 -B W/writer/scripts/h_body_loss.py W/writer_review/rerun/op_H3_lab W/data W/writer/work/runs/lab W/writer_review/rerun/H3/hbl_lab/h_body_loss.txt`
- Run time 2:50 wall. Max RSS 1.61 GB. 1 process. Exit 0.
- All 5 "check:" lines: `replayed grain table == detect.grains: True | objects == saved run: True`.
- The diff has one line, the header path:
  - `< ... operator /lab_writer/writer/work/variants/lab`
  - `> ... operator /lab_writer/writer_review/rerun/op_H3_lab`

(b) Final operator with runs/final -> FAILED, no output.
Command:
`/usr/bin/time -v python3 -B W/writer/scripts/h_body_loss.py W/writer_review/rerun/op_H3 W/data W/writer/work/runs/final W/writer_review/rerun/H3/hbl_final/h_body_loss.txt`
- Exit 1 after 1.7 s. Error (`H3/hbl_final.log`):
  ```
  File ".../writer/scripts/h_body_loss.py", line 127, in main
    out, geo, I = front(a, px, detect, morpho, body)
  File ".../writer/scripts/h_body_loss.py", line 52, in front
    if y1 == af.shape[0] or D.ABS_GRID: band[-w:] = True
  AttributeError: module 'detect' has no attribute 'ABS_GRID'
  ```
- Fact: the final `detect.py` has no `ABS_GRID`. The lab variant's `detect.py` has `ABS_GRID = True`, `RB` and `FINE_MASK`, and
  imports `bodies` from morpho.
- I stopped on this item. I did not modify the script. h_body_loss has no output for the final operator.

## Not done
- m_noise was not run with the lab variant.
- h_body_loss with the final operator did not run (error above).
