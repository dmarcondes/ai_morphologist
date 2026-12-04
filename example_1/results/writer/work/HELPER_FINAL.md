# Addendum for helpers working on the FINAL operator (read after HELPER_COMMON.md; this file wins where they differ)

- The operator is now frozen in `writer/operator/` (read only for you). Import it from there, the way `writer/scripts/run_one.py`
  and `writer/scripts/replay.py` load an operator directory. Do not use `writer/work/variants/lab` unless the task says so.
  If you run code of the operator, set `NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1` and never leave a
  `__pycache__` inside `writer/operator/` (run python with `-B` or `PYTHONDONTWRITEBYTECODE=1`; numba caching there is disabled when
  the directory is not writable, otherwise remove `writer/operator/__pycache__` only if you created it and nobody else is running).
  Simplest: copy `writer/operator/*.py` to a scratch directory of your own under `writer/work/tmp_<yourtask>/op/` and import from the
  copy (say in the script's docstring that the operator directory is an argument; default `writer/operator`).
- Its run on the 38 women: `writer/work/runs/final/` (same format as `runs/lab`; `columns.json` gives the column names; internals
  have in addition `time` and `maxrss_mb`). Take the runs directory and the operator directory as arguments, defaults
  `writer/work/runs/final` and `writer/operator`.
- What changed against the lab's operator (so that MODEL_FROM_CODE.md stays readable): dead code removed (no output changes); in
  `temporal.register` p = n_q pi RES^2 / area; in `temporal.Pair.group` the test "the group was there" is new: nu (maximum matching
  between members and distinct prior traces), P_A, P_B, P_e = min(1, 2 min(P_A, P_B)); the dict returned by `group` has keys
  k, n_old, pe, n_new, n_gone, pi, pc, nu, pa, pb. Read `writer/operator/temporal.py` and `writer/operator/operator.py` if your task
  touches the time rules.
- Use at most 2 processes. Long computations: run them in the background and wait for them; do not poll in a loop.
- Figures: PNG at 200 dpi in `writer/figs/` (names given in the task), made by a script in `writer/scripts/` that calls the
  operator's own functions for everything it shows (do not re-implement a step; if an intermediate image is not returned by the
  operator's functions, call the same sub-functions with the same arguments as the operator does and say so in the docstring).
  Grey images: `cmap='gray'`, no smoothing (`interpolation='nearest'`), a scale bar in mm, small sans-serif labels, no titles inside
  the figure beyond panel letters (a), (b), ...; overlays in colours that survive greyscale printing poorly are fine but say in your
  notes which colour is what. Width of a figure: 16 cm or less at the given dpi. Paint (`mc_mask`) and target regions
  (`region_mask`) may be drawn as contours when the task says so.
  For each figure write an entry in `writer/work/<yourtask>_notes.md`: file name, woman / image / pixel window, what each panel is
  and which function of the operator produced it, the colour code, and every number a caption could quote (also printed by the
  script into `writer/work/<yourtask>.txt`).
- Look at each figure you produce (open the PNG) and fix what is unreadable before you finish.
