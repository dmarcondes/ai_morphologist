# Leave-one-session-out constants of kind E (lab/operators/final/model.py PARAMS)

Files: `params_heldout_{morning,noon,afternoon}.json`. Each is an override dict for PARAMS with exactly the kind-E keys:
tail_shape, prior_a, prior_q, unit_c, mines, obj_prior_a, obj_prior_q, and spacing.{pattern.m, pattern.s, ans, miss}.
Paths are relative to `lab/work/r3/` unless they start with `writer/`.

## Where they come from
- **The lab did not store the fold constants.** loso_final5.txt/.log print only c and the three Gamma priors to one
  decimal place (loso.py:19-20). runs/loso_final5/full.pkl and cache/loso_parts_final5.pkl hold answers only.
  So I re-ran the estimation.
- Run: final/suite1.sh:23, `loso.py fin2 final5 fin2` (cache fin2, base config cfg_final5).
- Fold inputs, as loso.py:10-17:
  - base flags from cfg_final5 (place, obj_group, obj_nlaw, obj_deconv, object_level; layout3 foreign/level/link/
    min_anchors/gate) (:11-12);
  - tail shapes `TS['loso_lab'][si]` from cache/tailshape_base.pkl (:10, :16). These are computed at tailshape.py:62
    (argmax over the 0.5:0.01:2.5 grid of the profile likelihood without session si; same labelled non-mine peaks,
    cache base). The JSON keeps the grid's float noise (1.0100000000000005) as the lab passed it;
  - mines_prior [1, 1/MEAN[S]] with MEAN = 11.38 / 11.69 / 11.54, typed in at loso.py:10 from
    tables/mines_in_view_repaired.txt:25-27 (mean of 'boxed' sites in view over the other two sessions);
  - `chain.estimate(fin2, b, 'r3', fids_of_other_two_sessions)` (:17): stage A priors chain.py:12-14, c :16-22,
    object priors :38-44, pattern law :49-52, spacing laws :53.
- Driver `writer/work/loso/run_folds.py` mirrors loso.py:8-17 line for line. It uses the code copies in `code/`:
  writer/work/repro/code with OUT -> writer/work/loso/out and nproc capped at 4; the lab's caches are read in place.
  Log: out/run_folds.log; the fold configs are in out/cache/cfg_loso_<S>.pkl.
- **Kept at the all-frames value by the lab's LOSO** (not re-estimated per fold):
  - mines shape 1.0 (a choice);
  - the fin2 candidate tables themselves: statistics with all-frames model-R weights, and thermal registration done
    with earlier all-frames priors (statcfg_fin2). loso.py's docstring asks for a CACHE_LO with per-session weights,
    but suite1.sh ran it on fin2;
  - the repaired layout (built from all sessions' boxes), which defines the labels for the tail shapes and priors.

## Check of my fold log against the lab's log (staged pipeline, held-out frames only)
All three lines reproduce loso_final5.log exactly: c 3.28 / 3.67 / 3.51; a_V, a_Th and object a as printed;
sensors-only 22/82/57, 64/2/36, 32/19/30; final **20/49/67, 51/2/34, 20/17/50 = 91/68/151**.

## Lab's delivered operator with these overrides (writer harness)
`s10_eval_p4.py` is writer/scripts/s10_eval.py with Pool(10) -> Pool(4) and an absolute lib path; nothing else
changed. Output in lab_heldout_<S>/errors.csv, summed over rows with tod = held-out session (table.py):

| held out | lab (loso_final5) | delivered operator + fold JSON |
|---|---|---|
| morning | 20/49/67 | 19/49/66 |
| noon | 51/2/34 | 51/2/35 |
| afternoon | 20/17/50 | 20/17/50 |
| total | 91/68/151 (310) | 90/68/151 (309) |

compare_frames.py: exactly two frames differ. **f0008**: staged (1,0,1), delivered (0,0,0). **f0105**: staged (0,0,0),
delivered (0,0,1). Cause: the delivered `candidates()` re-runs the thermal registration with P's prior_a, prior_q,
tail_shape, unit_c and mines (model.py:202-203). The thermal offset therefore moves with the fold constants:
f0008 (6,4) -> (4,-1), f0105 (-5,4) -> (-6,4). The lab's staged LOSO reused fin2's fixed tables. With PARAMS, the
delivered operator and the staged run agree on both frames (writer/work/ev_lab = 90/61/142).

## Fold constants next to the all-frames PARAMS (`python3 -B table.py`)
| constant | all frames (PARAMS) | held out morning | held out noon | held out afternoon |
|---|---|---|---|---|
| tail_shape.V | (1.01, 1.03, 1.04, 1.10) | (1.01, 1.02, 1.04, 1.08) | (1.01, 1.04, 1.04, 1.12) | (1.01, 1.03, 1.03, 1.10) |
| tail_shape.Th | (1.11, 1.07, 1.02, 1.08) | (1.17, 1.12, 1.01, 1.07) | (1.07, 1.02, 1.01, 1.09) | (1.11, 1.08, 1.04, 1.10) |
| prior_a | ((8.178, 88.99), (1.844, 9.241)) | ((7.509, 98.05), (2.028, 8.212)) | ((13.04, 123.4), (1.936, 10.96)) | ((8.922, 95.54), (1.897, 10.47)) |
| prior_q | ((3.896, 1.301), (2.719, 2.305)) | ((2.802, 1.082), (2.717, 3.195)) | ((4.373, 1.545), (3.717, 2.441)) | ((4.57, 1.371), (2.648, 2.114)) |
| unit_c | 3.48 | 3.28 | 3.67 | 3.51 |
| mines | (1, 0.0867) | (1, 0.08787) | (1, 0.08554) | (1, 0.08666) |
| obj_prior_a | (10.32, 140.7) | (8.605, 124.4) | (11.05, 135.9) | (18.61, 260.3) |
| obj_prior_q | (3.624, 1.21) | (2.694, 1.113) | (3.421, 1.271) | (5.626, 1.29) |
| spacing.pattern.m | (-2.463, -1.707) | (-2.039, -1.593) | (-2.725, -1.763) | (-2.629, -1.774) |
| spacing.pattern.s | (1.164, 0.5992) | (0.8348, 0.5873) | (1.295, 0.4959) | (1.265, 0.6496) |
| spacing.ans (m, s, m2, s2) | (0.0075, 0.0722, -0.0128, 0.3327) | (-0.0022, 0.0393, -0.0057, 0.3097) | (0.0037, 0.0950, -0.0281, 0.3172) | (0.0062, 0.0807, -0.0093, 0.3606) |
| spacing.ans.w | (0.5195, 0.5326, 0.4434) | (0.7236, 0.7419, 0.6447) | (0.3863, 0.3759, 0.3353) | (0.4189, 0.4565, 0.3402) |
| spacing.miss (m, s, m2, s2) | (-0.1164, 0.2769, -1.599, 0.2769) | (-0.2416, 0.2539, 0.1838, 0.2539) | (-0.0371, 0.2524, -0.7396, 0.4958) | (-0.0955, 0.2739, -0.3205, 0.2739) |
| spacing.miss.w | (0.0011, 0.0005, 0.0071) | (0.2484, 0.1237, 0.1193) | (0.0722, 0.0640, 0.0445) | (0.0959, 0.1105, 0.0950) |

## Uncertain / notes
- The JSONs hold full-precision values, not values rounded as in PARAMS. PARAMS itself is a rounding of cfg_final5.
- The afternoon fold mean of mines (11.54) equals the all-frames mean by coincidence (table line 27 vs 20).
- spacing.miss changes most: the all-frames wide part (m2 -1.60, w ~0.001) is a near-empty component. In each fold
  it becomes a real second component (w 0.04-0.25).
- The delivered-operator check differs from the lab's staged count by 2 answers on 2 frames, for the registration
  reason above. The constants themselves are confirmed by the exact staged reproduction.
