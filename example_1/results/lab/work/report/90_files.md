## 9. Files

**Operator** (`operators/final/`): `operator.py` (run, decision, drawing), `detect.py` (field, breast, anamorphosis, grains), `morpho.py` (diameter opening, dynamics, bodies; numba), `particles.py` (scores, particles, size-class shift), `groups.py` (group tests, extraction, members), `temporal.py` (frame, stability, constellation), `views.py` (pairs).

**Reproduction** (from the lab root; single thread per process):
`python work/scripts/final_run.py wNN` for each woman → `work/final_out/wNN.pkl`, log line in `work/final_run.log`; then `python work/scripts/final_eval.py > work/final_eval.txt`, `mcstats.py`, `members.py`, `errors.py`, `nontarget.py` likewise.

| output | script | content |
|---|---|---|
| `work/final_eval.txt` | `final_eval.py` | the four error kinds, timing, memory, agreement with the cache |
| `work/errors.txt` | `errors.py` | every false, missed and found region with scores |
| `work/mcstats.txt`, `mcmiss.txt`, `members.txt` | `mcstats.py`, `mcmiss.py`, `members.py` | calcification answer against the paint |
| `work/tiny1.txt`, `tiny2.txt` | `tiny1.py`, `tiny2.py` | what lies under strokes, by size, with control |
| `work/facts.txt`, `zonearea.txt` | `facts.py`, `zonearea.py` | dataset facts |
| `work/calib7.txt` | `calib7.py` | calibration of the grain null |
| `work/octpaint.txt`, `octpaint2.txt` | `octpaint.py`, `octpaint2.py` | size-class shift and its split-half values |
| `work/ablate7.txt`, `grp7_*.txt`, `grp6_*.txt` | `grp7.py`, `ablate7.sh`, `grp6.py` | ablations of the single-view pipeline |
| `work/disp1.txt`, `disp2*.txt` | `disp1.py`, `disp2.py` | over-dispersion of tissue grains |
| `work/time7.txt` … `time14.txt` | `time7.py` … `time14.py` | registration, stability, constellation, σ_S |
| `work/tv7.txt`, `tv8*.txt` | `tv7.py`, `tv8.py` | two views: nipple distances, pair rule, allowances |
| `work/nontarget.txt` | `nontarget.py` | regions on women without targets |
| `work/readonly_test.txt` | – | run from a read-only copy |
| `work/fig/` | `fview.py`, `viewo.py` and others | the image sheets read for §1 and §5 |

**History and state**: `work/STATE.md` (dated log of every stage, with numbers and decisions); archives of earlier operators `work/final_out_*/` with their `final_eval_*.txt`. **Literature**: `reports/literature.md`.
