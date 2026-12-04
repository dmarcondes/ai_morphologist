# Partial cover of the visible image: run `final_r3` (2026-11-29)

Sets cover_<p> (instruments.py): p%% of the pixels of every box replaced, in the visible image only, by straight strips 2-3 px wide at random orientations filled with texture of the same frame from outside all boxes; p = 0 is set dev (same frames). Recall = found / boxes at the operator threshold; FA = answers on no box. q_V med = median fitted visible show-probability.

| p % | frames | AP recall (all) | AT recall (all) | FA | morning AP / AT / FA | noon AP / AT / FA | afternoon AP / AT / FA | q_V med |
|---|---|---|---|---|---|---|---|---|
| 0 | 73 | 0.750 (93/124) | 0.964 (453/470) | 48 | 0.56 / 0.94 / 18 | 0.77 / 0.99 / 7 | 0.79 / 0.97 / 23 | 0.9422 |
| 25 | 73 | 0.452 (56/124) | 0.926 (435/470) | 40 | 0.62 / 0.92 / 21 | 0.43 / 0.98 / 6 | 0.42 / 0.85 / 13 | 0.9411 |
| 50 | 73 | 0.290 (36/124) | 0.832 (391/470) | 61 | 0.44 / 0.90 / 33 | 0.29 / 0.90 / 16 | 0.24 / 0.62 / 12 | 0.9273 |
| 75 | 73 | 0.202 (25/124) | 0.691 (325/470) | 54 | 0.44 / 0.87 / 28 | 0.20 / 0.69 / 16 | 0.11 / 0.41 / 10 | 0.9116 |
| 100 | 73 | 0.202 (25/124) | 0.609 (286/470) | 32 | 0.38 / 0.82 / 25 | 0.20 / 0.50 / 3 | 0.13 / 0.42 / 4 | 0.9058 |
