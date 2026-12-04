# Round-2 development pipeline (work/r2/pipe)

`m3.py` is the pipeline; `run3.py` builds candidate tables and fits/evaluates on the 217 dev frames.

## Chain
1. **Statistics**: a function `fields(rgb, lwir, P) -> {name: stack}` returns, for each statistic, a float32 array of
   shape (13, 512, 640): one map per radius of `P['radii']` (2 ... 29.1 px). Larger = more mine-like. The default is
   `m3.default_fields` = `{'V': ..., 'Th': ...}` from `operators/final/model.py:statistics` (each map already passed
   through `tail_logp`, i.e. -ln of its own per-scale tail). `P` is the parameter dict (`m3.P3`, a superset of
   `operators/final/model.py:PARAMS`).
2. **Candidates**: the local maxima ("peaks") of each statistic in each of the 4 radius bands (`P['bands']`). Every
   candidate carries a *reading* of every statistic: the maximum of that statistic over the radii of the candidate's
   band within r_band/3 pixels of the candidate.
3. **Evidence**: each reading is turned into nats under the background law of the peaks of that statistic and band
   (`fit_law`/`apply_law`). Statistics can be put in **groups** of alternatives (`P['groups']`, e.g.
   `[["V","D"],["Th","Tc"]]`): the group keeps the largest evidence; default: every statistic is its own group.
   The first group is "visible", the others "thermal" (their show-probability q is fitted per band).
4. **Mixture**: per frame, zero-inflated two-population mixture over the group evidences (`em`, `em_modes`),
   optional hierarchical prior (`--prior FILE`, made by `hyper3.py`).
5. **Objects**: candidates in decreasing posterior, merged by body overlap (`objects_by_score`).

## Commands (run from the lab root; use at most 3 processes)
```
# candidate tables with your statistics (3 = processes). Strings need JSON quotes.
python3 work/r2/pipe/run3.py build MYCACHE 3 'stats="work/r2/stats/mystats.py:fields"' 'groups=[["V","D"],["Th"]]'
# fit without prior, estimate the prior of the mine law from this run, fit again with it
python3 work/r2/pipe/run3.py fit MYCACHE MYRUN0 _stages=1 _level2=true
python3 work/r2/pipe/hyper3.py MYRUN0
python3 work/r2/pipe/run3.py fit MYCACHE MYRUN --prior work/r2/cache/prior_MYRUN0.pkl _stages=1 _level2=true
# errors by physical mine (session layouts)
python3 work/r2/layout/account.py work/r2/runs/MYRUN/dev.npz 0 work/r2/tables/account_MYRUN
```
`fit` prints: the triple *AP missed / AT missed / answers on no box* at the model threshold (posterior 1/2), per
session; the answers on no box split by the layout (on an unboxed physical mine / non-mine); recall by number of
boxes in the frame; the triple at fixed numbers of answers on no box (45, 90, 150); the reliability of the posterior;
and writes `work/r2/runs/MYRUN/{dev.npz, fit.pkl, report.txt}`.

**Reference to beat (default statistics, cache `o3`, run `c4_P`)**: 135 / 120 / 62; by session morning 22/92/30,
noon 80/6/13, afternoon 33/22/19; at 45 answers on no box: 139 / 137.

## Tests on transformed frames (few-mine and mine-free composites, thermal renderings, degraded thermal)
Write a config `work/r2/cfg/NAME.json`:
`{"P": {...}, "prior": "work/r2/cache/prior_X.pkl", "stats": "work/r2/stats/mystats.py:fields", "stages": 1, "level2": true, "post": null}`
then `R2_CFG=work/r2/cfg/NAME.json python3 work/r2/tests/run_tests.py work/r2/op NAME [set ...] --nproc 3`
(sets: dev fewmine minefree therm_arclen therm_rank therm_gauss therm_arclen_inv therm_const therm_sat30 therm_q16;
tables in `work/r2/tables/tests_NAME.*`). Reference tables: `tests_delivered.md` (round-1 operator), `tests_c1.md`.

## Rules
- Never use the targets (`frame_target.npz`) or the layouts inside a statistic. They are for evaluation only.
- No constant may be tuned on the dev error counts: every constant needs a stated origin (physics, resolution, a
  convention). Report every variant you measured, including the ones that did not help.
- Do not modify `m3.py`, `run3.py`, `operators/`, `reports/`, `reviews/`, `data/`.

## Final configuration (round 2, as delivered in operators/final)

Cache of candidate tables with the round-1 statistics: `o3` (`python3 work/r2/pipe/run3.py build o3 4`).
Flags of the final mixture: `_stages=1 _level2=true norm_shown=true tie_v=true pred_r=true map_obj=true mines_rate=0.117`,
priors `work/r2/cache/prior_c8_A.pkl` (from `hyper3.py c8_A`), spacing laws `work/r2/cache/layout_c10_P.pkl` (from
`hyper_layout.py c10_P`). Pipeline run: `c10_P` (sensors only) and `c10_P_lay` (with the spacing law, `eval_layout.py c10_P`).
`python3 work/r2/pipe/check_port.py operators/final/model.py 24` checks that the self-contained operator gives the
same log-odds as this pipeline. `work/r2/stats/staged.py:fields` exposes the operator's statistics with the
switched-off options (`eta_two=0.65`, `orders="cov"`) for run3.py.
