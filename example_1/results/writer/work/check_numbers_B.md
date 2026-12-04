# Number check B: tex/50_failures.tex, tex/60_changes.tex, tex/70_results.tex

Sources read: work/m_errors.txt, eval_final.txt, eval_lab.txt/.csv, cmp_final_vs_{lab,c23,mixed}.txt, m_time.txt, m_views.txt,
m_cells.txt (+notes), m_groups(_final).txt, m_notime.txt, m_nopair.txt, minimal_group.txt (+scripts/minimal_group.py),
target_geometry.txt, h_body_loss.md, m_paint(_final).txt, m_field.txt (+notes), below_t0.txt, fig_back1/2 and fig_front1 .txt/notes,
AGAINST_LAB.md, operator/*.py, tex/20..40. I also read the LOG field of work/runs/lab/w*/internals.pkl (read-only, python3 -B) to
check the claims about the lab's run, and evaluated groups.disc_areas on the zone that minimal_group.py uses.

## 1. MISMATCH

1. **60_changes.tex:27**: "The count of new against lost objects, which decided no group in the lab's run, decides one under the proved test: the strongest group of w23 CC".
   The lab's run says otherwise. In work/runs/lab/w23/internals.pkl, LOG['CC_recent'], the group at (1386, 2475) with score 7.18 has
   k=11, n_old=4, **pe=0.00228** (<= ALPHA_E=0.01 in work/variants/lab/temporal.py:200), n_new=7, **pc=0.0069**, dismissed=False.
   So P_c kept this same group in the lab's run too. Over the lab's 29 groups it is the only one with pe<=0.01 and pc<=0.5.
   work/AGAINST_LAB.md:41 says "every group with P_e <= 0.01 has n_new = 0" in the lab's run, and that is false for the same reason.
   (Under the final run, m_time.txt:160 has P_e=0.0099, P_c=0.007, kept, so the "decides one" part matches.)
2. **50_failures.tex:67**: "One painted calcification of w19 CC lies $12\px$ from the border of the field and gives no grain."
   h_body_loss.md:11-22 gives the painted set at cols 3316..3326 and the field ending at col 3327. That places it 1 to 11 px from
   the field border. m_field.txt:358 puts the stroke centroid at (992, 3320), 7 px from the border. In h_body_loss.md, 12 px is the
   width of the excluded strip (7 px trimmed + 5 px band), not the distance of the calcification. Reworded, it would be "lies within
   the 12 px next to the field border".
3. **50_failures.tex:67**: "Twelve strokes of the training images lie in the excluded parts".
   m_field.txt:345: 12 is the count for (v), centroid at d < 6 mm. The union of (iii) skin band, (iv) border band and (v) is **14**
   strokes (list at m_field.txt:350-363). Two strokes are in the border band only: w15 CC_prior (3147,3321) and w19 CC_recent
   (992,3320). The second is the stroke named in the sentence just before. If "excluded parts" covers the border band, the number
   is 14.
4. **50_failures.tex:49**: "...$0.39$ at $0.14\mm$ and $0.22$ at $0.1\mm$".
   1 - exp(-(0.1/0.07)^2/8) = 0.22515, which rounds to **0.23**. 0.90, 0.64 and 0.39 recompute correctly (0.899, 0.640, 0.393).
   This is a minor rounding error.

## 2. NOT FOUND

1. **70_results.tex:72** (tab:false, w38 CC): "one calcification of $3\mm$". No size for this calcification appears in m_errors.txt,
   fig_back1.txt/notes (row 3: member radii 0.23, 0.68, 0.17 mm, P_B=0.00841), fig_back2.txt/notes, m_paint.txt or m_time.txt.
   It is not contradicted: P_B=0.00841 with |Q_c| <= pi(20 mm)^2 gives a prior-body radius <= 1.83 mm.
2. **60_changes.tex:23**: "three members matched give a value near $0.005$ in a typical neighbourhood (Proposition~\ref{prop:old})".
   The number is not in tex/33_time.tex (Prop. old, lines 79-96) or in m_time.txt. The training values of NFA_match for 3/3 matches
   are 0.00317 (w08 CC), 0.0396 (w34 CC) and 0.198 (w30 CC) (m_time.txt (e)). AGAINST_LAB.md:81 says "0.003 to 0.04 on these
   women", not 0.005.
3. **50_failures.tex:113**: "A disc of $5.6\mm$ holds $0.5$ of the $91$ faint objects ... and seven are a group there".
   0.5 checks: 91*pi*5.6^2/18793 = 0.477. minimal_group.txt has no 5.6 mm column. With the stated formula (interior disc,
   |Z|=18793), 77*91*P(Bin(90,0.00524) >= 5) = 0.84 < 1, so **six** already make a group. Seven is what gets answered alone
   (0.062 <= 1/4). The operator's local null could raise six to seven, but no saved output shows it.
4. **60_changes.tex:13**: "Of the $29$ groups that reach the rule, the lab's rule dismissed four", with \src{compare_runs.py}.
   cmp_final_vs_lab.txt holds only the 2 differing images. m_time.txt (c) gives 29 groups and 2 dismissed for the final run only.
   Lab: 4 is stated in AGAINST_LAB.md:41, and I confirmed it from the lab LOGs (29 groups; w09 CC, w25 CC, w38 CC, w38 MLO
   dismissed). The lab's P_e=0.002 and 0.0009 (line 13) are likewise found only in the lab LOG (0.00213 and 0.000875), not in a
   saved script output. All values match; only the cited source does not show them.

## 3. Internal inconsistencies / formula checks

1. **tab:kmin vs the stated formula (50_failures.tex:16-23, 40).** All 48 cells equal minimal_group.txt:43-66 (uniform
   background, rho = 0.9/1.9/3.9/7.9 mm). The text says the quantity is "$77\,n(s)P_g$ for a disc inside the zone" and
   NFA >= 77 n(s) P_g. Recomputing that binomial with |Z|=18793 puts several table cells **below** the lower bound:
   - NFA<1: n=200 at 4 mm, table 6 vs formula 7; n=200 at 8 mm, table 10 vs 12.
   - NFA<=1/4: n=100 at 2 mm, 4 vs 5; n=200 at 4 mm, 7 vs 8; n=200 at 8 mm, 10 vs 12.

   Cause: scripts/minimal_group.py:48 takes the cluster centre at argmax of distance_transform_edt(Z). The zone touches the array
   edge (199 cells of column 0 are in Z), so that point is (102, 0), on the array border. There, groups.disc_areas returns
   |D∩Z| = 0.67, 0.59 and 0.55 of pi r^2 at r = 2, 4 and 8 mm. The logged "centre at 104.1 mm from the border of Z"
   (minimal_group.txt:15) ignores the array edge; the true largest distance is 58.2 mm. With those truncated areas the formula is
   at or below the table in every cell. So the table is the operator's test at a disc cut about in half by the chest-side edge,
   not "a disc inside the zone". The other differences from the formula are cells where the table is higher (e.g. n=5 at 8 mm:
   5 vs 3; n=10 at 8 mm, alone: 6 vs 4). The local null can explain those, since the formula is only a lower bound.
   Text claims recomputed with the interior formula:
   - w11 MLO (n=93, k=3): 0.83 at r=1, 3.2 at r=1.4, so the claim "needs 1.4 mm and fails" matches.
   - w03 MLO (n=44, r=5.6): k=4 gives 5.1 and k=5 gives 0.27, so "five or more needed" matches.
   - "fewer than about 95 objects" (k=3 within 1 mm): the formula limit is n <= 98; consistent.
   - "S>=0 three within 2 mm" (n=10): 0.012; matches.
2. **70_results.tex:42 vs tab:false.** 6 linear + 3 painted + 3 one structure + 1 second region + 3 no cause = 16. The rows agree,
   with one exception. Of the three "no cause" regions, w09 CC and w13 CC have an empty Failure cell, but w23 CC (pair, scattered)
   has \ref{F:pair}. The paragraph and the table classify that row differently.
3. **50_failures.tex:107 vs 70_results.tex:42.** 50 counts **six** regions "made of painted calcium" (w23 x2, w38 x2, w14 MLO,
   w25 MLO). 70 counts **three** "groups of painted calcifications" (w14 MLO, w23 CC, w23 MLO) and puts w38 and w25 under other
   causes. The two counts are each consistent with the table's At-paint column (3, 7, 5, 11, 3, 3), but the reader sees "six" in
   one section and "three" in the other for overlapping categories.
4. **50_failures.tex:13** "three targets are of this kind" (fewer than three objects with S>=-3 within 8 mm). target_geometry.txt:43
   prints only **2** targets with k<3 at t=-3 (w01 MLO, w18 MLO). The third, w18 CC, has k=3 but r3 = 8.92 mm > 8 mm (line 22).
   So the count is 3 only through the 8 mm condition, and the script output does not print it as 3.
5. **50_failures.tex:55** heights 12, 16, 20 (31 at 5 px). These come from the rounded borders 1.9, 2.6 and 3.2 px times 6.26. With
   the unrounded medians of h_body_loss.md (1.85, 2.64, 3.18 px) they are 11.6, **16.5** and 19.9. Minor.
6. Checked and consistent:
   - 16 = 9 single + 7 pair (m_errors (c)), in 11 women.
   - 34 = 21 + 11 + 2 = 39 - 5.
   - Five pair-only false regions (w12 MLO, w23 CC, w23 MLO, w34 CC, w38 MLO): m_views.txt:60-65, m_nopair 16 -> 11, and the
     table's "alone" < 0.
   - 19 of 21 pair-found targets would be found alone (m_errors:251).
   - Five groups removed by time rules out of 63 (29 registered + 34 frame; w08 CC, w09 CC in targets; w25 CC, w30 CC, w34 CC
     outside).
   - Women lists: margins under 1/2 (w18, w09, w03, w31); w12/w13/w38 diagnosed, lab w12/w13; w32 -0.30 and w36 -0.29; w08 CC and
     w09 CC lost by time rules and found in the other view; w31 pair-only; w38 P_e 0.017/0.77; w34 CC unregistered (1.18), 0 at
     paint; w23 CC kept by P_c; w30 CC removed by the stable rule; w25 MLO second region in target #2 (313.3 mm^2).
   All of these agree across 50/60/70 and m_errors.txt / m_time.txt.

## 4. Count

Numbers that matched: about 445. Counted per occurrence, with each tab:kmin cell, each tab:missed and tab:false cell and each
formula recomputation counted once. The tally is approximate: about 233 in 50_failures, 35 in 60_changes and 178 in 70_results.
