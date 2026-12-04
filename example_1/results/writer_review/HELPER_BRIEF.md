# Common brief for the reviewer's helpers (read first)

Root: `/lab_writer`. An external reviewer is checking a technical report (`writer/REPORT.pdf`,
sources `writer/tex/*.tex`) on an image operator (`writer/operator/*.py`) that detects calcifications and suspicious regions
in screening mammograms. You help with one bounded task; write the result to the file named in your task and end.

Rules (strict)
- Write ONLY inside `writer_review/` (your scripts, copies, scratch, results). Never write, create, cache or delete anything
  in `writer/`, `lab/`, `data/`, `organiser_run/`. Run python with `-B` and `PYTHONDONTWRITEBYTECODE=1` so no `__pycache__`
  appears there. If a script of the writer writes into `writer/` by default (output file, copy of the operator, cache,
  figure), give it arguments that redirect it; if it has hard-coded paths, copy the script to
  `writer_review/rerun/scripts/` and change ONLY those paths (and say exactly which lines you changed in your result file).
  Never reuse a cache of the writer (e.g. `writer/work/tmp_*/cache`): the point is to recompute.
- If you need to import the operator, use a copy: `cp writer/operator/*.py writer_review/rerun/op_<task>/` (check with md5sum
  that the copy equals the original) and point scripts at the copy. Do not modify the copy.
- No network. Do not look for any copy of this dataset or its annotations outside `data/`, and do not touch any sealed
  test. Data: `data/wNN/{CC,MLO}_{recent,prior}.npy`, `.json`, `_target.npz` (38 women).
- Environment: `NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1`. The machine (12 cores,
  15 GB) is shared with other helpers: use at most the number of processes given in your task. Start anything that takes more
  than a minute in the background with its output in a file and wait for it to finish (no polling loops).
- Saved runs (read only): `writer/work/runs/final/` = the writer's full run of the final operator (per woman `internals.pkl`
  and `<image>.npz`; `columns.json`); `writer/work/runs/lab/` = the same for the lab's operator;
  `organiser_run/outputs/<woman>/<image>.npz` = the organiser's independent run of the final operator.
  The writer's helper notes `writer/work/HELPER_COMMON.md` and `writer/work/HELPER_FINAL.md` describe the formats.
- Report facts only: what you ran (exact command lines), what came out, what differs. Do not interpret, do not smooth over a
  difference, do not fix anything. If something fails to run, give the error and stop on that item. Say plainly what you
  did not do.
- Final reply to the reviewer: at most 25 lines: path of the result file, the key numbers, every difference found, anything
  you could not do.
