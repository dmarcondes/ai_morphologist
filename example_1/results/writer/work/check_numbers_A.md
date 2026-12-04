# Check of the numbers in tex/10_task ... tex/40_constants against script outputs and operator code (checker A)

Sources read: work/eval_final.txt, eval_lab.txt, cmp_final_vs_lab.txt, data_overview.csv, m_field.txt, m_noise.txt,
m_cells.txt (+notes), m_tissue.txt (= m_tissue_final.txt apart from the header), m_errors.txt, m_paint_final.txt,
m_groups.txt (= m_groups_final.txt apart from the header), m_time.txt, m_views.txt, minimal_group.txt, target_geometry.txt,
h_body_loss.md, fig_front1/2.txt (+notes), fig_back1/2.txt (+notes), operator/*.py. Lab-quoted numbers were read in
../lab/reports/FINAL_REPORT.md and ../lab/work/STATE.md. Formulas were recomputed with python3 -B.

## MISMATCH

1. tex/31_objects.tex:37. Text: "the ratio $b_c/b_0$ has median $1.00$ in each of the six cells".
   Found: work/m_cells.txt:50 (cell octave 1, L = 8): `b_c / b0 ... 0.994` median, which rounds to 0.99. The other five cells
   have 1.000, 0.997, 0.999, 0.998, 0.999 (m_cells.txt:14, 26, 38, 62, 74). m_cells_notes.md:24 itself says only "about 1.00".

2. tex/33_time.tex:65 (caption of f_wasthere, second row) and tex/33_time.tex:73. Text: "w25: $k=5$, $\nu=5$,
   $P_e=1.5\times10^{-3}$" (twice).
   Found: work/fig_back1.txt:56 and work/m_time.txt:168: P_A = 0.000723, P_e = 0.00145. In the code P_e = min(1, 2 min(P_A, P_B))
   (temporal.py:340) with P_B = 1, so P_e = 2 x 0.000723 = 0.001446 (0.001445 to 0.001447 given the printed precision of P_A).
   That rounds to 1.4e-3, not 1.5e-3.

3. tex/33_time.tex:5. Text: "On the $152$ training images the prominence is never zero; its median is $76\mm$ and its minimum
   $1.1\mm$ (w19 MLO recent)".
   Found: work/m_views.txt:26-28 measures the recent images only: "nipple prominence ..., recent images: min 1.12 mm; n=76 ...
   q50=76.2", "images with prominence 0: 0". The values match for those 76 images. The script never measures the 76 prior images
   (scripts/m_views.py:154-162 loops over the recent images only), so the claim for 152 images has no source.

## NOT FOUND (or unsure)

1. tex/20_model.tex:23. Text: "a threshold in noise units is up to about $20\,\%$ too strict or too lax from place to place at
   octave~0, and more at octave~1". No script prints this figure. It is an inference, and it fits m_noise.txt:14 (median
   q95/q05 after equalisation 1.396, about +-18 %), :19-22 (block scale 0.91 near the edge against 1.00-1.07 elsewhere) and
   :66 (1.905 at octave 1).

2. tex/20_model.tex:85. Text: "The residuals of the matched landmarks have median $0.84\mm$ and 95th percentile $1.87\mm$, with
   $59\,\%$ under $1\mm$". These numbers are the ones over all 76 pairs (m_time.txt:97: q0.5 0.837, q0.95 1.872, share<=1mm 0.594).
   The sentence opens with "can be checked only where the operator finds a displacement", which may mean the registered pairs
   only. For those, m_time.txt:98 gives q0.5 0.837, q0.95 1.920, share 0.572 (that is 1.92 mm and 57 %). It is unclear which set
   is meant.

3. tex/31_objects.tex:37. Text: "and of $10$ to $300$ beyond ten units". Not printed in work/fig_front2.txt. The only source is
   fig_front2_notes.md:23 ("the rise of the ratio to 10-300 beyond x of about 8-10"), which was read off the plot and puts the
   threshold at about 8-10 units, not 10.

4. tex/31_objects.tex:37. Text: "With $\lambda$ between $0.4$ and $0.9$ and $x^*$ between $8$ and $13$, an error of $5\,\%$ in
   $b_c$ moves the score at the threshold by $0.25$ to $0.5$". I recomputed lambda*x*eta with eta = ln 1.05. Per cell, using the
   tail slopes 0.398, 0.699, 0.804, 0.872, 0.681, 0.844 (from particles.G_SHAPE, as ln_tail computes them) and the median x*
   (m_cells.txt:15, 27, 39, 51, 63, 75), the shifts are 0.25, 0.40, 0.45, 0.34, 0.33, 0.40, which fits "0.25 to 0.5". Using the
   ranges written in the sentence independently gives 0.16 to 0.57.

5. tex/33_time.tex:22. Text: "which multiplies $p$ by a factor of up to about four". There is no script output, and the text does
   not give the formula in full. The half-diagonal of the translation cell alone gives (2+sqrt2)^2/4 = 2.9. Adding half the
   rotation step (0.5 deg) at 60-100 mm from the nipple (0.5-0.9 mm) gives 3.9-4.6. So the claim is plausible but not checkable
   exactly.

6. tex/34_views_decision.tex:46. Text: "the prominence found is $1.1\mm$ in one training image and more than $5\mm$ in the
   others". m_views.txt:26-28 covers the 76 recent images only ("under 5 mm (incl. 0): 1", w19 MLO_recent 1.12 mm). Nothing was
   measured on the prior images (same scope problem as Mismatch 3).

7. tex/40_constants.tex:7. Text: "the lab's figures show the scale falling by $20\,\%$ from $3$ to $4$ and by a further $8\,\%$
   up to $6$". No writer script covers this. The lab text has "b falls 20 % from 3 to 4, then stays within 8 %"
   (../lab/reports/FINAL_REPORT.md:176; ../lab/work/STATE.md:458-459, ratios b(T0)/b(4) of 1.20-1.26 at 3, 0.93-0.96 at 4.5,
   0.92-0.97 at 5, 1.02 at 6). The 20 % matches. "A further 8 % up to 6" does not match those ratios: they show a dip of up to
   8 % at 5 and +2 % at 6, not a further fall. I did not see the lab's figures themselves.

## Matched

About 640 numbers matched: empirical values, table and caption entries, operator constants and recomputed formulas such as
0.761, 0.67, 21 px, 4.47 px, [0.785, 1.11], w = 0.16, N_T = 9225, 6e^{-s}, 201 mm2, 0.072, 0.13, n_t <= 10 and 35 %. This is
an estimate from the sentence-by-sentence check, not an itemised tally.
