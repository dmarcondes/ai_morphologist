# Round-2 tests: run `th2_V0` (operator `work/r2/op`)

Last row per set of `work/r2/tables/tests_th2_V0.tsv`. Counts: AP/AT boxes, missed boxes, answers on no box (FA) at the operator's threshold.
Per session: AP missed / AT missed / FA. "0-ans" = frames with no answer above threshold; "max s" = max operator seconds per frame.

| set | frames | AP | AT | AP missed | AT missed | FA | morning | noon | afternoon | 0-ans frames | max s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| dev | 217 | 399 | 1364 | 135 | 120 | 62 | 22 / 92 / 30 | 80 / 6 / 13 | 33 / 22 / 19 | 0 | 6.97 |
| therm_arclen | 217 | 399 | 1364 | 133 | 135 | 58 | 22 / 105 / 31 | 77 / 6 / 13 | 34 / 24 / 14 | 1 | 6.81 |
| therm_rank | 217 | 399 | 1364 | 143 | 247 | 45 | 23 / 213 / 22 | 79 / 3 / 11 | 41 / 31 / 12 | 1 | 6.54 |
| therm_gauss | 217 | 399 | 1364 | 139 | 198 | 57 | 22 / 168 / 27 | 78 / 3 / 15 | 39 / 27 / 15 | 0 | 7.37 |
| therm_sat30 | 217 | 399 | 1364 | 150 | 258 | 39 | 27 / 222 / 20 | 80 / 4 / 9 | 43 / 32 / 10 | 1 | 6.4 |
