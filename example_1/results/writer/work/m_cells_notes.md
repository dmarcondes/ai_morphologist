# m_cells: notes

Script: `writer/scripts/m_cells.py` (args: operator_dir, runs_dir, data_dir, out_txt, n_proc; defaults writer/operator,
writer/work/runs/final, data, writer/work/m_cells.txt, 2). Output: `writer/work/m_cells.txt`. Operator copy in
`writer/work/tmp_m_cells/op/`; per-woman cache in `writer/work/tmp_m_cells/cache/` (delete it to recompute); log `tmp_m_cells/run.log`.

How it works
- The grain table is the one `detect.grains(a, px)` returns, and that table is what `operator.analyse` passes to
  `particles.objects`. `detect.grains` is called unchanged. It includes `body.bodies`, which is needed for the per-grain columns
  G, body, sy, sx. `detect.second_fibre` is wrapped (it calls the original and returns the same value) so that W, the
  contrast before the correction (W - gamma_L(peak), the same expression) and l3 are recorded at every call. This takes the
  place of the replay in fig_front1.py and gives the same numbers.
- Check: `particles.objects(table, geo)` is exactly equal (o, S, ib) to the saved tables on 152 / 152 images. The recomputed
  geo['bodies'] equals the saved one on 152 / 152. max(Tb - l3, 0) equals the table's T_L for every grain with W >= TB on 152 / 152.
- Table without the correction: same rows, same body/sy/sx/G columns, same geo, and T8/T15/T30 of the grains with W >= TB set
  to the recorded values from before the correction. It goes through `particles.objects`, so N_c and b_c are refitted.
  Bodies are not re-run for it (they do not depend on T). Groups and the time rules are not run.
- x* comes from brentq on ln_tail(x) = -(S_c + ln N_c). b_image and w are recomputed with the expressions of tail_fit
  (tail_fit does not return them), and (N, b) are checked against particles.score on 152 / 152 images.
- At paint means the rounded object place is <= 6 px from mc_mask; away means > 8 px. Objects at 6-8 px are in "all" only.
  Women with targets: 19 (non-empty region_mask on a recent image). The per-image means use the 76 images of the other 19 women.

Main numbers (all printed in m_cells.txt)
- (a) b_c / b0 median about 1.00 in every cell. Over the 6 cells its 5-95 % range is 0.91-1.09 at the widest (octave 1, L = 30).
  At S_c = ln 7, x* > x_m in 134-150 of the 152 images, depending on the cell. At S_c = 0 that happens in 1 image (octave 1,
  L = 30); at S_c = -3, in none.
  Median T* at ln 7: 10.6 / 11.5 / 12.5 (octave 0, L = 8/15/30) and 9.0 / 12.1 / 14.2 (octave 1).
  The 127 fine objects with S >= ln 7 all have their best cell at x > x_m.
- (b) 1,047,805 grains evaluated, octaves 0-1. Pooled share with l3 > 0: 0.557 / 0.325 / 0.113 for L = 8/15/30. T30 goes from
  >= T0 to < T0 for 0.045 of them (octave 0: 0.035, octave 1: 0.083).
  Fine objects with S >= ln 7, with correction vs without: 127 vs 134 (paint 25 vs 25, away 102 vs 108).
  Recent: 67 vs 74. Prior: 60 vs 60.
  Women without targets, per image: 0.51 +- 0.08 vs 0.57 +- 0.08.

Not done / limits
- Distances use the object place only (fine objects have no body extent).
- Fine objects are counted only. The effect on bodies (ib >= 0) is not reported.
