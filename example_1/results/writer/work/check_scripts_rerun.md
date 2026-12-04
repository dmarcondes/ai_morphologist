# Rerun of h_body_loss.py and m_noise.py on the delivered operator (writer/operator)

Environment: `python3 -B`, PYTHONDONTWRITEBYTECODE=1, OMP/OPENBLAS/MKL/NUMBA_NUM_THREADS=1, NUMBA_CACHE_DIR=work/h_body_loss_tmp/numba_cache.
writer/operator is unchanged: the md5 values match work/operator_md5.txt, and there is no __pycache__ in it.
The original scripts and notes were copied to work/h_body_loss_tmp/orig_scripts/ (h_body_loss.py, m_noise.py, h_body_loss.md.orig).

## A. scripts/h_body_loss.py

writer/operator/detect.py `grains` is not the lab's `grains` with ABS_GRID removed. The lab's per-octave `morpho.bodies`
call (RB), the columns barea/bext/leak/h0..h3 and the host loop are also gone from it, and COLS has 15 columns instead of 22.
The replay `front()` therefore now follows writer/operator/detect.py:142-192 statement by statement. Changed lines (old -> new):
- docstring usage, 2 lines -> 3 lines:
  `python3 h_body_loss.py [<operator_dir> [<data_dir> [<runs_dir> [<out_txt>]]]]`,
  `defaults: writer/operator (the delivered operator), data, writer/work/runs/final, no file (stdout only)`,
  `e.g. python3 writer/scripts/h_body_loss.py writer/operator data writer/work/runs/final writer/work/h_body_loss.txt`
- docstring: list of functions `..., second_fibre, morpho.bodies, body.seeds,` -> `..., second_fibre, down2, body.seeds,`
- added: `ROOT = ...` (writer/), `DEFAULTS = [writer/operator, data, writer/work/runs/final]`
- `if OUT: os.environ['NUMBA_CACHE_DIR'] = ...` -> always set (next to OUT, else work/h_body_loss_tmp/numba_cache), so numba never
  writes into operator/
- `rows = []; bmaps = []; pos = []; off = [0]; geo = None` -> `rows = []; geo = None` (detect.py:151)
- the 4 lines `if y0 == 0 or D.ABS_GRID: band[:w] = True` ... `if x1 == af.shape[1] or D.ABS_GRID: band[:, -w:] = True` ->
  `band[:w] = True; band[:, :w] = True; band[-w:] = True; band[:, -w:] = True` (detect.py:164)
- removed `ar, ex, lk, ho, bmap = morpho.bodies(..., D.RB)` and `pad = lambda ...`
- `rows.append(np.column_stack([... g[:, 2]*np.interp(gray, gg, sgi), pad(ar*f*f, 0), pad(ex*f, 0), pad(lk, 0), pad(...ho...), *[np.full(n, -1.0)]*3, *[np.zeros(n)]*4]))`
  -> `rows.append(np.column_stack([... g[:, 2]*np.interp(gray, gg, sgi), *[np.zeros(n)]*4]))` (detect.py:177-178)
- removed `bmaps.append(bmap); pos.append((py, px_)); off.append(off[-1]+n)`
- removed the host loop (`hc = D.C['h1']`, `for j in range(D.N_OCT): ...`, 6 lines)
- `opdir, ddir, rdir = (os.path.abspath(p) for p in sys.argv[1:4])` -> `... for p in (sys.argv[1:4]+DEFAULTS[len(sys.argv[1:4]):])`
- header: the operator path was already printed. Added the line `P('# data', ddir, '| saved run', rdir)`.

The self-checks are kept: replayed grain table == detect.grains, and particles.objects == the saved run work/runs/final. Both are True for all 5 images.

Run: `python3 -B writer/scripts/h_body_loss.py writer/operator data writer/work/runs/final writer/work/h_body_loss.txt`, 239 s.
Old output: work/h_body_loss_lab.txt (variants/lab, runs/lab).

Diff of work/h_body_loss_lab.txt against work/h_body_loss.txt (complete):
```
1c1,2
< # h_body_loss: five painted calcifications without an object; operator /lab_writer/writer/work/variants/lab
---
> # h_body_loss: five painted calcifications without an object; operator /lab_writer/writer/operator
> # data /lab_writer/data | saved run /lab_writer/writer/work/runs/final
```
No numeric difference. The output contains no code line numbers.

### work/h_body_loss.md: line numbers corrected for writer/operator

| note cited (lab copy) | what | writer/operator |
|---|---|---|
| directory `writer/work/variants/lab` (frozen copy) | operator | `writer/operator` (delivered operator) |
| detect.py:121-126 | `_fit` | detect.py:111-115 |
| :166 | `_fit` call in grains | :149 |
| detect.py:179 (2 places) | band comment | detect.py:162-163 |
| detect.py:183 | `band[:, -w:] = True` | detect.py:164 |
| :184 | `Wt[band] = 0` | :165 |
| detect.py:187 | `g = g[~band[...]]` | detect.py:168 |
| particles.py:20 | SMIN | particles.py:19 |
| particles.py:146 (5 places) | `m = cand & (bid == 0) & (S >= SMIN) & ...` | particles.py:95 |
| particles.py:133 / :133 (5 places) | `S = np.where(oc <= 1, S, -np.inf)` | particles.py:83 |
| body.py:274-277 | select | unchanged (body.py is identical) |

Text the notes still contain that no longer matches writer/operator. Only line numbers were fixed, as asked, so the authors must decide on these:
- The w19 verdict and Conclusion 1 call the detect.py comment inexact because it says "at a border of the image field". The
  delivered comment (detect.py:162-163) says "at a border of the crop ... (... one that cuts the breast, the border of the field,
  censors)". So the "inexact comment" finding no longer applies to the delivered code.
- "always on with ABS_GRID" (w19) and "the ABS_GRID trim" (Conclusion 2) name a switch that writer/operator no longer has.
- "particles.py:83, COARSE = 'body'" (w03): writer/operator/particles.py has no COARSE switch. The line is unconditional.

## B. scripts/m_noise.py

Changed lines:
- docstring `Defaults: ..., operator_dir = <root>/writer/work/variants/lab.` -> `..., operator_dir = <root>/writer/operator (the delivered operator).`
- `OPDIR = os.path.join(ROOT, 'writer', 'work', 'variants', 'lab')` -> `OPDIR = os.path.join(ROOT, 'writer', 'operator')`
- added header line `P(f'operator: {os.path.abspath(opdir)}')`
- `Pool(3, ...)` -> `Pool(2, ...)`, and the docstring "3 worker processes" -> "2 worker processes". This keeps to the 2-process limit.
  The result does not depend on it (ordered `map`, deterministic).

Run: `python3 -B writer/scripts/m_noise.py writer/work/m_noise.txt` (default data and operator), 389 s, 2 processes.
Old output: work/m_noise_lab.txt. Diff (complete):
```
1a2
> operator: /lab_writer/writer/operator
```
No numeric difference.

## C. Other scripts (not changed)

All copies work/tmp_*/op/*.py are byte-identical to writer/operator/*.py.

| script | default operator dir | saved output(s) in work/ | names the operator? |
|---|---|---|---|
| below_t0.py | writer/operator (hard-coded, no argument) | below_t0.txt | no (and not the run either) |
| compare_runs.py | none | cmp_final_vs_*.txt | n/a (no operator) |
| data_overview.py | none | data_overview.csv | n/a |
| evaluate.py | none | eval_*.txt/csv | n/a (the run dir is not named either) |
| fig_back1.py | writer/operator (copied to work/tmp_fb1/op) | fig_back1.txt | yes |
| fig_back2.py | work/tmp_fb2/op (copy of writer/operator) | fig_back2.txt | yes (work/tmp_fb2/op) |
| fig_front1.py | writer/operator | fig_front1.txt | yes |
| fig_front2.py | writer/operator | fig_front2.txt | yes |
| lab_rule.py | none (reads LOG only); default runs work/runs/lab | lab_rule.txt, lab_rule_final.txt | n/a (names the runs) |
| m_cells.py | writer/operator | m_cells.txt | yes |
| m_errors.py | writer/operator | m_errors.txt/csv | yes |
| m_field.py | work/tmp_m_field/op (copy of writer/operator) | m_field.txt | yes (tmp_m_field/op) |
| m_groups.py | **work/variants/lab** | m_groups.txt (lab), m_groups_final.txt (writer/operator) | yes, both |
| m_nopair.py | writer/operator | m_nopair.txt | yes |
| m_notime.py | writer/operator | m_notime.txt | yes |
| m_paint.py | none (reads runs only) | m_paint.txt (runs/lab), m_paint_final.txt | n/a (names the runs) |
| m_time.py | writer/operator | m_time.txt | yes (work/tmp_m_time/op) |
| m_tissue.py | none (reads runs only) | m_tissue.txt (runs/lab), m_tissue_final.txt | n/a (names the runs) |
| m_views.py | writer/operator | m_views.txt | yes (work/tmp_m_views/op) |
| minimal_group.py | `operator`, relative to cwd (= writer/operator from writer/) | minimal_group.txt, minimal_group_edge.txt | no (names the runs only) |
| quicklook.py | none | look/*.png | n/a |
| replay.py | required argument | runs/replay_lab*/ (+ replay_*.log) | no (the logs name the output dir only) |
| run_all.py / run_one.py | required argument | runs/*/wNN/log.txt, runs_*.log | no (the logs name the output dir only) |
| target_geometry.py | none (reads runs) | target_geometry.txt | n/a (the runs are not named either) |

## Run times
h_body_loss.py 239 s (1 process); m_noise.py 389 s (2 processes); run one after the other.
