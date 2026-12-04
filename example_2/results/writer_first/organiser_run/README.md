# The organiser's run of the delivered operator

The organiser ran the writer's `writer/operator/` once on the 217 frames, as the sealed test will run it: one fresh process per frame, in a sandbox with no network and
one thread, with the operator and `tools/library/` read-only, the frame's two images and its metadata only (no target
file), and the limits of `PROBLEM.md` (1 minute, 4 GB): a frame over either counts as an empty answer. Operator hash (as delivered): `fb3f68d73edd9033ac8556cf845c879f73d223c52d5781df0f39c7853cd82a4f`. Run 2026-11-29 07:54 to 2026-11-29 08:00.

- `summary.json`: the three kinds of error on the 217 frames, counted as `PROBLEM.md` counts them on the test, at the
  operator's own threshold; they are never added together. Also crashes, time and memory.
- `errors_by_frame.csv`: the same, frame by frame, with the mines of each class and the answer points kept.
- `outputs/<id>.npz`: the operator's answer for each frame (`mines`, `threshold`), loadable with `numpy.load`.
- `logs/<id>.json`: time (wall clock, without pauses of the whole run), CPU time, peak memory, crash traceback or the
  reason an answer is invalid or over a limit, if any; `logs/<id>.log`: the operator's printed output (last megabyte).
  A frame without a valid answer, or over a limit, counts as an empty answer: every mine of the frame not found (its
  answer, if any, is still kept in `outputs/`).

When there is an earlier operator to compare with, `CHANGES_FROM_<earlier>.md` lists what changed in the code and in
the errors, with the full diff in `CHANGES_FROM_<earlier>.diff` and the errors frame by frame in `ERRORS_VS_<earlier>.csv`.
