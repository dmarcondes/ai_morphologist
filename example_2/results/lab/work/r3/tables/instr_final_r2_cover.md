# Partial cover of the visible image: run `final_r2` (2026-11-28)

Sets cover_<p> (instruments.py): p%% of the pixels of every box replaced, in the visible image only, by straight strips 2-3 px wide at random orientations filled with texture of the same frame from outside all boxes; p = 0 is set dev (same frames). Recall = found / boxes at the operator threshold; FA = answers on no box. q_V med = median fitted visible show-probability.

| p % | frames | AP recall (all) | AT recall (all) | FA | morning AP / AT / FA | noon AP / AT / FA | afternoon AP / AT / FA | q_V med |
|---|---|---|---|---|---|---|---|---|
| 0 | 73 | 0.734 (91/124) | 0.957 (450/470) | 46 | 0.50 / 0.92 / 18 | 0.76 / 0.99 / 5 | 0.79 / 0.97 / 23 | 0.9986 |
| 25 | 73 | 0.444 (55/124) | 0.917 (431/470) | 39 | 0.50 / 0.90 / 19 | 0.44 / 0.99 / 5 | 0.42 / 0.83 / 15 | 0.9981 |
| 50 | 73 | 0.282 (35/124) | 0.830 (390/470) | 53 | 0.44 / 0.87 / 22 | 0.26 / 0.89 / 17 | 0.26 / 0.68 / 14 | 0.9974 |
| 75 | 73 | 0.210 (26/124) | 0.723 (340/470) | 76 | 0.38 / 0.84 / 22 | 0.19 / 0.72 / 39 | 0.18 / 0.54 / 15 | 0.9972 |
| 100 | 73 | 0.266 (33/124) | 0.666 (313/470) | 29 | 0.44 / 0.82 / 14 | 0.30 / 0.61 / 4 | 0.13 / 0.50 / 11 | 0.9966 |
