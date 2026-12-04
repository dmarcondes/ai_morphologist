# Partial cover of the visible image: run `final_r3` (2026-11-28)

Sets cover_<p> (instruments.py): p%% of the pixels of every box replaced, in the visible image only, by straight strips 2-3 px wide at random orientations filled with texture of the same frame from outside all boxes; p = 0 is set dev (same frames). Recall = found / boxes at the operator threshold; FA = answers on no box. q_V med = median fitted visible show-probability.

| p % | frames | AP recall (all) | AT recall (all) | FA | morning AP / AT / FA | noon AP / AT / FA | afternoon AP / AT / FA | q_V med |
|---|---|---|---|---|---|---|---|---|
| 0 | 217 | 0.774 (309/399) | 0.952 (1298/1364) | 148 | 0.57 / 0.92 / 69 | 0.78 / 1.00 / 30 | 0.84 / 0.94 / 49 | 0.9447 |
| 25 | 217 | 0.539 (215/399) | 0.911 (1243/1364) | 135 | 0.55 / 0.88 / 71 | 0.52 / 0.98 / 30 | 0.57 / 0.85 / 34 | 0.9411 |
| 50 | 217 | 0.333 (133/399) | 0.796 (1086/1364) | 190 | 0.47 / 0.82 / 101 | 0.31 / 0.86 / 48 | 0.32 / 0.65 / 41 | 0.9283 |
| 75 | 217 | 0.251 (100/399) | 0.660 (900/1364) | 171 | 0.38 / 0.80 / 95 | 0.23 / 0.63 / 50 | 0.24 / 0.44 / 26 | 0.9134 |
| 100 | 217 | 0.213 (85/399) | 0.559 (763/1364) | 107 | 0.38 / 0.77 / 83 | 0.17 / 0.41 / 10 | 0.22 / 0.40 / 14 | 0.9058 |
