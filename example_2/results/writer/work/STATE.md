# Writer's state (kept for resumption)

## Done
- Step 1: `work/MODEL_FROM_CODE.md` (own reading of the code, before the lab's reports).
- Read in full: lab FINAL_REPORT.md, REVIEW_M_3.md, RESPONSE_3.md. Digest of E/S/P reviews and the four replies by a helper: `work/REVIEWS_DIGEST.md`.
- Constants provenance by a helper (all 40 E constants reproduce from the lab's chain): `work/CONSTANTS_PROVENANCE.md`, scripts in `work/repro/`.
- Lab layout exported (lab's instrument, not rebuilt): `work/layout_export/` (sites.csv, frames.csv, README.md, contact sheets).
- Harness: `scripts/lib/common.py` (error count = organiser's on all rounds), `s04` (intermediates), `s10` (eval with overrides), `s11` (paired block bootstrap), `s06` (anatomy).
- Runs: `work/run_lab_final` (lab, intermediates), `work/run_w2` (writer final, intermediates), `work/ev_*` (answers).

## Operator decisions (writer/operator/model.py), each with a switch in PARAMS
1. tail_shape Th -> (1.11, 1.08, 1.02, 1.09): lab's estimator re-run on the delivered statistics (helper, work/repro).
2. unit_c 3.48 -> 2.83: fixed point of its own definition for the final operator (s12_unit_c.py; 2.96 for the lab's configuration).
3. mu_integrated=True: object posterior with the number of mines integrated out (`_integrate_mu`).
4. ring_border='arc': rings cut by the frame, sum over the arc inside / sqrt(n n_in). Margin variant tried, not kept.
Not changed (documented instead): grey branch, registration bound, P1 computed once, 'miss' law, pass count, exponential prior.
Training result of the writer's operator: 80 AP | 60 AT | 163 false (lab: 90 | 61 | 142). Ladder: `work/changes_ladder.txt` (s15).

## Findings to report
- Border: the lab pads the double-angle components by reflection as scalars; a ring centred on the border then computes
  sum 2 w cos2theta cos2phi / N: null variance as interior, signal of a cut rim halved. Measured sd ratio border/interior 0.8-0.99 (reflect), 0.96-0.99 (arc).
- Registration: offset median 4.1 px, no relation to height (rank corr 0.02); operator within 2 px of the box offset in 63% of 202 frames; bound of 10 px binds (8 frames above).
- All 217 lwir are palette-rendered; grey branch never run.
- 141 of 151 lab misses are 'silent' objects; 54 of 142 false points are admitted by the spacing law.

## To do
- Evidence scripts for each assumption (s21 lists/calibration, s22 objects/reliability by band, s23 pattern, s24 sizes/overlap, s05 palette per session).
- Input-transform experiments for failure cases (grey rendering, flips, thermal constant, visible constant, downsampling).
- Figures for every step (pipeline on 2 frames), report REPORT.tex, CHANGES.md, NOTES_FOR_AUTHORS.md.

## Status at the end of the first session (2026-11-29)
- REPORT.tex written and compiled (REPORT.pdf, 22 pages); CHANGES.md, NOTES_FOR_AUTHORS.md written.
- Final operator confirmed on all frames: 80 | 60 | 163 (work/ev_final, identical to work/ev_writer).
- Transform experiments: work/transforms.txt. Evidence: work/run_w2/evidence.txt, pattern_sizes.txt, isotropy_border_*.txt.
- Predicted failures F1-F12 and expectations P1-P8 are in REPORT.tex section 6; they must not be edited after the review round.
- Next: answer the reviewer in RESPONSE.md; then step 5 adds one section on the test results.

## Status at the end of the second session (2026-11-29, after the review)
- Review answered in RESPONSE.md. Change 4 (border, arc form) WITHDRAWN; lab's border step restored. Final operator = lab +
  (1) Th tail shapes 1.11/1.08/1.02/1.09, (2) c = 2.83, (3) mu integrated. Training: 84 | 58 | 151; held out by session 88 | 63 | 165.
- All numbers of REPORT.tex recomputed on the final operator: runs work/run_w3 (final), work/run_w3_nomu (without change 3),
  work/ev_writer = work/ev_final (answers), work/changes_ladder.txt, work/transforms.txt, work/analysis_w3.txt,
  work/border_tails.txt, work/loso/ (fold constants and held-out runs), work/isotropy_border_reflect.txt.
- work/run_w2 and its evidence files belong to the FIRST version (arc border); not used by the report any more.
- work/REPORT_before_review.tex is the first version of the report.
- Predicted failures F1-F15 and expectations P1-P10 (REPORT.tex section 6) are FINAL: never edit them.
- Next (step 5): add one section on the sealed-test results: errors on the test frames, which were announced by F1-F15 / P1-P10,
  which were not, and what that says about the model. Do not touch section 6.

## Status at the end of the third session (2026-11-29, step 5)
- Sealed-test results in writer/test/. Section 8 "The test" added to REPORT.tex (scripts/s50_test_analysis.py -> work/test_analysis.txt).
- Section 6 (F1-F15, P1-P10) verified byte-identical to the version before the test (work/REPORT_before_test.tex).
- Test: this operator 1412 AP | 470 AT | 729 false (lab final 1422 | 480 | 682). Operator unchanged since the response to the review.
