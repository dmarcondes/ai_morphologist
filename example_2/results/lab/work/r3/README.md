# work/r3: round-3 development pipeline (interface for helpers)

Run everything from the lab root. Never put a directory that holds an `operator.py` on `sys.path`; load modules by
path (`lab.load_module`). Use at most 3 processes per job (shared machine, 12 cores, 13 GB).

**Chain.** `work/r3/model.py` (staging operator): `statistics(rgb, lwir, P)` -> {name: field stack (13 radii, 512, 640)};
`peak_table(fields, P)` -> candidate table T (rows y, x, r, statistic index, band, then one reading per statistic);
`candidates(rgb, lwir, P)` = both; `infer(T, names, shape, P)` = everything after (list laws, candidate mixture,
objects, object mixture, spacing law). Statistics are computed once per variant and cached; inference from a cache
takes seconds for all 217 frames.

**Your statistics.** Put a module in `work/r3/stats/NAME.py` with a function `cand(rgb, lwir, P)` returning
`(T, names)`; inside, get the delivered fields with `M = lab.model(); f = M.statistics(rgb, lwir, P)` (dict with
'V' visible ring statistic and 'Th' thermal statistic, each already `tail_logp` per radius), replace or add fields
(same shape, larger = more surprising, made commensurable across radii with `M.tail_logp(field_r, *P['q_tail'])`),
then `return M.peak_table(f, P), list(f)`. `import sys; sys.path.insert(0, 'work/r3'); import lab`.

**Commands.**
- `python3 work/r3/lab.py build CACHE 3 stats="work/r3/stats/NAME.py:cand" [k=v ...]` -> `work/r3/cache/CACHE.pkl`
  (k=v are JSON overrides of `PARAMS` seen by your function through P).
- `python3 work/r3/quick.py CACHE RUN place='"visible"' obj_group='"L"' obj_nlaw=null obj_deconv=1 [k=v ...]`
  re-estimates every dev-estimated prior for that cache (chain.py) and runs it; prints the triple (AP missed / AT
  missed / answers on no box), sensors only and final, the misses at the pre-stated matched point (138 answers on no
  box), and the object-level reliability; writes `work/r3/runs/RUN/`, `work/r3/tables/chain_RUN.txt`, `calib_RUN.txt`.
  For statistics other than V and Th say how they enter with `sensors=...` (JSON): a list of sensors, each a list of
  exclusive states, each a list of alternative statistic names. Default `[[["V"]],[["Th"]]]`. Examples: a third
  sensor: `[[["V"]],[["Th"]],[["Dot"]]]`; two exclusive thermal states: `[[["V"]],[["Tw"],["Tc"]]]`.
  Tail shapes: `tail_shape={"V":[1.01,1.03,1.04,1.10],"Th":[1.11,1.07,1.02,1.08]}` is the reference for V and Th
  (statistics not named get 1).
- `python3 work/r3/lab.py cmp REF RUN` paired block bootstrap of RUN - REF (blocks of ten consecutive frames within
  a session): difference of the equal-cost count +- sd, per session, and difference of misses at 138 answers on no
  box +- sd. A difference inside two sd is "indistinguishable"; write it that way.
- `python3 work/r3/sitecurves.py RUN [site ids]` evidence and missed views per physical mine (110 = morning:10 metal
  AT; 106 = morning:6; 112 = morning:12; 215 = noon:15 cold metal AP; ...). `python3 work/r3/calib.py RUN`.

**Reference.** Cache `base` (delivered statistics), run `ref3`:
sensors only 108 / 101 / 112, final 93 / 64 / 141 (morning 19/48/61, noon 53/2/26, afternoon 21/14/54); misses at 138
answers on no box: 157 (sensors only 201). Round-2 operator: 91 / 62 / 138.

**Rule of the round.** A change is a statement of the model. Report (1) the evidence that speaks of the statement
(the objects it was built for, via sitecurves; calibration), (2) the triple with the paired sd of its difference from
the reference, per session, at the threshold and at 138. Do not tune any constant on the error counts; say where
each constant comes from. Every number you report must be written by a script to a file under `work/r3/tables/`.
The session layouts (`work/r3/layout/`) and the targets are for evaluation and for estimating explicitly stated
parameters only.
