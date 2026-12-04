# Partial cover of the visible image: run `final_r3` (2026-11-29)

Sets cover_<p> (instruments.py): p%% of the pixels of every box replaced, in the visible image only, by straight strips 2-3 px wide at random orientations filled with texture of the same frame from outside all boxes; p = 0 is set dev (same frames). Recall = found / boxes at the operator threshold; FA = answers on no box. q_V med = median fitted visible show-probability.

| p % | frames | AP recall (all) | AT recall (all) | FA | morning AP / AT / FA | noon AP / AT / FA | afternoon AP / AT / FA | q_V med |
|---|---|---|---|---|---|---|---|---|
| 0 | 73 | 0.750 (93/124) | 0.964 (453/470) | 47 | 0.56 / 0.94 / 18 | 0.77 / 0.99 / 6 | 0.79 / 0.97 / 23 | 0.9422 |
| 25 | 73 | 0.444 (55/124) | 0.928 (436/470) | 41 | 0.56 / 0.92 / 21 | 0.43 / 0.98 / 6 | 0.42 / 0.85 / 14 | 0.9411 |
| 50 | 73 | 0.282 (35/124) | 0.826 (388/470) | 60 | 0.38 / 0.88 / 31 | 0.29 / 0.90 / 16 | 0.24 / 0.62 / 13 | 0.9273 |
| 75 | 73 | 0.226 (28/124) | 0.700 (329/470) | 51 | 0.44 / 0.87 / 27 | 0.21 / 0.69 / 17 | 0.16 / 0.44 / 7 | 0.9116 |
| 100 | 73 | 0.226 (28/124) | 0.615 (289/470) | 27 | 0.50 / 0.84 / 20 | 0.21 / 0.50 / 3 | 0.13 / 0.42 / 4 | 0.9058 |
