# N3: every number of 40_constants, 50_failures, 60_changes, 70_results and CHANGES.md traced to a source

Helper N3, 1 process, no heavy computing. Root `/lab_writer`.

## 0. What I did, and conventions

- I read the four tex files and `writer/CHANGES.md` line by line, the operator code `writer/operator/*.py`, the script
  outputs in `writer/work/` (not `check_numbers_A.md` / `check_numbers_B.md`), the scripts where needed, `organiser_run/summary.json`,
  `lab/reports/FINAL_REPORT.md`, `RESPONSE_2.md`, `lab/work/STATE.md`, `lab/work/r2/k21_front_{b3,x1}.txt`, `lab/operators/final/*.py`
  (line counts, md5, two formulas, one comment), `writer/REPORT.aux` / `REPORT.toc` (for the section, proposition and failure numbers
  quoted in CHANGES.md).
- I ran no script of the writer. I wrote and ran only small scripts in `writer_review/n3_scratch/` (nothing written elsewhere):
  - `PYTHONDONTWRITEBYTECODE=1 python3 -I -B peek.py writer/work/runs/final` (reads `runs/final/w25/internals.pkl` read-only: exact T30
    of the w25 CC vessel calcification = 7.0537, exact P_e of the dismissed w25 CC group = 0.0014464);
  - `PYTHONDONTWRITEBYTECODE=1 python3 -I -B derive.py` (all DERIVED values; reads G_SHAPE from `particles.py` by `ast`, no import);
  - `python3 -I -B kmin.py` (Table kmin vs `minimal_group.txt`, 48 cells, output `kmin_cells.txt`);
  - `python3 -I -B tfalse.py` (Table false vs `m_errors.csv`, 16 rows); `python3 -I -B count.py` (verdict counts of this file).
  Also `wc -l`, `md5sum`, `ls`, `grep` on the read-only trees.
- Abbreviations: `w/` = `writer/work/`, `op/` = `writer/operator/`, `40:7` = `writer/tex/40_constants.tex` line 7 (likewise 50, 60, 70),
  `CH:83` = `writer/CHANGES.md` line 83.
- MATCH means the tex value is the correct rounding of the source value at the precision written. DERIVED = I recomputed it in python
  (computation given). "Reading" counts are classifications the writer says are his own reading of the images; no script output
  gives them, so they are NOT FOUND even when consistent with the table.
- Not rowed: pure labels (wNN, CC/MLO, C1-C3, K-numbers, file names such as `k21_front.py`, list item numbers in CHANGES.md:69-72)
  and `\ref` cross-references inside the tex (they carry no numeral in the source). The numbers of report sections, propositions,
  assumptions and failures written out in CHANGES.md are rowed and checked against `REPORT.aux` / `REPORT.toc`.

## 1. Which of X.txt / X_final.txt the report rests on

| pair | headers | what the report uses |
|---|---|---|
| `m_paint.txt` / `m_paint_final.txt` | runs/lab / runs/final | numbers cited (7 %, 24 %, 60-75 %, 1306, 664, 39 targets with a stroke >= 0.3 mm) are identical in both; `m_paint_final.txt` (runs/final) is the matching one. The lab's w12/w13 statement (70:11) uses `m_paint.txt` (runs/lab), as it should |
| `m_groups.txt` / `m_groups_final.txt` | runs/lab (operator variants/lab) / runs/final | bodies identical, only line 1 differs; `m_groups_final.txt` matches (0.13+-0.07, g(r) 3.43 / 1.71) |
| `m_tissue.txt` / `m_tissue_final.txt` | runs/lab / runs/final | bodies identical, only line 1 differs; `m_tissue_final.txt` matches (1.7+-0.5, b 0.49, N 780) |
| `lab_rule.txt` / `lab_rule_final.txt` | runs/lab / runs/final | the lab's rule numbers (dismissed 4, P_e 0.002, 0.0009, 0.0023) are from `lab_rule.txt`; the proved rule numbers (dismissed 2, P_e 2.3e-4, 1.4e-3, 0.0099) from `lab_rule_final.txt`; both used as appropriate |
| `minimal_group.txt` / `minimal_group.log` | both runs/final | Table kmin and the caption's 58 mm match `minimal_group.txt`; the `.log` (centre 104.1 mm) differs in 34 of the 200 cells of its four tables and is not what the report uses |

All other outputs used have a single version; those with a runs header (`m_errors`, `m_time`, `m_cells`, `m_views`, `m_field`,
`m_nopair`, `m_notime`, `minimal_group`, `fig_front1`) name `writer/work/runs/final`. `h_body_loss.txt:1` names the operator copy
`writer/work/variants/lab` (its checks against the saved run print True).
