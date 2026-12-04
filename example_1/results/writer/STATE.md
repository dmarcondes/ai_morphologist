# Writer state (kept up to date; read first on resume)

## Steps
- [x] Harness: scripts/run_one.py, run_all.py, evaluate.py, replay.py, compare_runs.py
- [x] Step 1: work/MODEL_FROM_CODE.md
- [x] Step 2: work/AGAINST_LAB.md (updated in session 4 with the numbers of the definitive run)
- [x] Step 3 (operator): writer/operator/ frozen (md5 in work/operator_md5.txt). C1 dead code, C2 hard-core p, C3 "was there"
      (two proved statistics, object area). C4 (ln_tail below T0) void: no object is scored below T0 (work/below_t0.txt).
- [x] Step 3 (CHANGES.md)
- [x] Step 4: REPORT.tex built by `bash scripts/build_report.sh` from tex/NN_*.tex (edit the section files, never REPORT.tex);
      figs/; NOTES_FOR_AUTHORS.md. Number check by two helpers: work/check_numbers_A.md, work/check_numbers_B.md.
- [ ] Review answer: RESPONSE.md (then rebuild REPORT.tex). The predicted failures F1-F15 (tex/50_failures.tex) are fixed once
      the final version is delivered: never edit them afterwards.
- [ ] Step 5: test section (new file tex/80_test.tex; one section only)

## Runs
- work/runs/lab : lab's final operator. 0 women missed / 2 women false / 5 targets missed / 14 false regions.
- work/runs/r_c23 : replay with C2 + C3 (before the object-area fix). 0 / 3 / 5 / 16.
- work/runs/final_mixed : full run of writer/operator, temporal.py edited mid-run (object area). Outputs identical to r_c23.
- work/runs/final : DEFINITIVE full run of the frozen operator (eval_final.txt, cmp_final_vs_{c23,lab,mixed}.txt).

## Helpers (results in work/, scripts in scripts/)
- done: m_noise (H4), h_body_loss (H1), m_tissue (H3), m_paint (H2), m_groups (H5, on runs/lab), references_checked.md
- launched on runs/final: m_time (H6), m_views (H7), m_errors (H8), fig_front1, fig_front2, fig_back1, fig_back2
- to re-run by me on runs/final: m_paint, m_tissue, m_groups (third arg = operator dir)

## Log
- session 1: code read, Step 1, baseline run, replay harness.
- session 2: lab reports read, AGAINST_LAB, C1-C3, helpers H1-H5.
- session 3: definitive run, helpers H6-H8 and figures, report writing.
- session 4: sections 50/60/70 written, figures inserted, m_nopair (1/3/7/11), bibliography, build script, CHANGES.md,
  NOTES_FOR_AUTHORS.md, number check by helpers, whole report re-read in the PDF.

## Variant runs (replays, nothing refitted)
- work/runs/v_notime : prior exam ignored. 1 / 4 / 5 / 18 (scripts/m_notime.py).
- work/runs/v_nopair : no pair formed. 1 / 3 / 7 / 11 (scripts/m_nopair.py).
- work/runs/v_c2_regp : C2 alone on the lab's tables: identical to work/runs/lab.
- session 4 (end): corrections of the two number checks applied (work/check_numbers_A.md, work/check_numbers_B.md).
  Notable: (i) the count P_c decides the same single group (w23 CC) in the lab's run and in mine (scripts/lab_rule.py,
  work/lab_rule.txt, work/lab_rule_final.txt); the earlier statement "decided none in the lab's run" was wrong and is corrected
  in the report, CHANGES.md, NOTES_FOR_AUTHORS.md and AGAINST_LAB.md. (ii) scripts/minimal_group.py placed the cluster at the
  array edge (disc cut in half); fixed to the point of the zone farthest from its border and rerun (6 min); Table 5 (tab:kmin)
  updated; the old output (work/minimal_group_edge.txt) was stale and was deleted in session 5. (iii) w25 P_e is 1.4e-3; strokes in excluded parts 14;
  nipple prominence measured on the 76 recent images.
  Report rebuilt (47 pages, no undefined references). Operator md5 verified, no __pycache__. DELIVERED FOR REVIEW.
  Next: RESPONSE.md after the review; then Step 5 (tex/80_test.tex). REPORT.tex is generated: edit tex/*.tex and run
  bash scripts/build_report.sh.

## Session 5: answer to the review (writer_review/REVIEW.md) -- DELIVERED, FINAL VERSION
- RESPONSE.md answers the ten findings; all accepted, two details of the review made more exact (findings 6 and 8).
- Operator UNCHANGED (md5 = work/operator_md5.txt, no __pycache__). Training errors 0 / 3 / 5 / 16, confirmed by the
  organiser's run (organiser_run/summary.json).
- Decision: the division of the level of the rule "it was there" stays w = 1/2 (temporal.py:340), now declared as a
  judgement (class J). w38 is lost by this division, not by the proof: with w = 0.1 the outputs equal the lab's
  (work/variants/split, work/cmp_split_vs_lab.txt, 0 / 2 / 5 / 14). Not adopted: it would be chosen with w38 known.
- The lab's rule measured on foreign priors: 26/2331 at 0.01 (work/m_time_lab.txt); proved rule 2/2331 (work/m_time.txt);
  Table 6 of the report. "Level unknown" withdrawn.
- Proposition 3 restated (bottleneck matching only); counterexample in scripts/check_dynamics.py.
- The four estimates of the lab reproduced (scripts/lab_estimates.sh, work/check_lab_estimates.md). SD_S = 11.9 changes
  no output (work/variants/sds119).
- Predicted failures: F1 to F15. Statements of F10 (failed step) and F11 (event B: no tolerance; size) corrected in this
  session. THEY ARE NOW FIXED: never edit tex/50_failures.tex statements again.
- New scripts: derived_numbers.py, event_B.py, check_dynamics.py, lab_estimates.sh. Report: 50 pages, no undefined reference.
- Next: Step 5 only. Add one section (tex/80_test.tex; the build script takes every tex/NN_*.tex in order) with the sealed-test
  results of the lab's operators and of mine; each kind of error on its own, in the order of the problem card; compare with
  the predictions of Section 5 without editing them.

## Session 6: Step 5, the sealed test -- DELIVERED, SESSION ENDED
- Organiser's results in test/ (read-only). Counts (undiagnosed / women without target diagnosed / targets not found /
  false regions): lab round 1 2/7/21/54, lab final 0/10/14/44, writer 0/10/14/47.
- Scripts added: test_recent.py (operator on the recent images of the 27 case women, tables saved in work/test/recent),
  test_errors.py (work/test_errors.txt, .pkl), test_missed_groups.py (work/test_missed_groups.txt), test_prior_answer.py
  (work/test_prior_answer.txt, .pkl), test_reading.py (my reading of the 47 false regions; work/test_reading.txt),
  fig_test.py (figs/f_test_missed.png, f_test_false_a.png, f_test_false_b.png).
- Report: tex/80_test.tex = Section 8 (one section); one pointer sentence added to tex/10_task.tex. Nothing else edited;
  tex/50_failures.tex untouched. 59 pages, no undefined reference, no overfull box over 5 pt.
- Operator untouched (md5sum -c work/operator_md5.txt). NOTES_FOR_AUTHORS.md: section 3b on the test.
