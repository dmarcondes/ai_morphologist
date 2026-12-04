# The organiser's run of the delivered operator

The organiser ran the writer's `writer/operator/` once on the 38 women, as the sealed test will run it: one fresh process per
woman, in a sandbox with no network and one thread, with the operator and `tools/library/` read-only, the
woman's four images and their metadata only (no target file), and the limits of `PROBLEM.md` recorded (30 minutes,
4 GB). Operator hash (as delivered): `de62665eaffeaad0ebafd21dd8d2eb14079351f8268417c4a71621a2a35f5a33`. Run 2026-11-22 19:36 to 2026-11-22 19:49.

- `summary.json`: the four kinds of error on the 38 women, counted as `PROBLEM.md` counts them on the test, at the
  operator's own thresholds; they are never added together. Also crashes, time and memory.
- `errors_by_woman.csv`: the same, woman by woman.
- `outputs/<woman>/<image>.npz`: the operator's answer for each image (`mc`, `region_labels`, `region_scores`,
  `mc_threshold`, `region_threshold`), loadable with `numpy.load`.
- `logs/<woman>.json`: time (wall clock, without pauses of the whole run), CPU time, peak memory, crash traceback if
  any, and per image whether it was answered and its counts; `logs/<woman>.log`: the operator's printed output (last
  megabyte). A recent image the operator did not answer, or a woman on whom it crashed, keeps her target regions: they
  count as not found, and she counts as undiagnosed if she has one.

Matching: an answer region (score at or above `region_threshold`) finds the target region nearest its centroid if the
centroid lies inside it or within 2 mm of it; each target region is found once, by the highest-scoring answer region.
Calcifications are not counted (`PROBLEM.md`); the number answered per image is in the logs.
When there is an earlier operator to compare with, `CHANGES_FROM_<earlier>.md` lists what changed in the code and in
the errors, with the full diff in `CHANGES_FROM_<earlier>.diff` and the errors woman by woman in `ERRORS_VS_<earlier>.csv`.
