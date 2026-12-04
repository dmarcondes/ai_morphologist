# Round-2 tests: run `ls_LS1` (operator `work/r2/op`)

Last row per set of `work/r2/tables/tests_ls_LS1.tsv`. Counts: AP/AT boxes, missed boxes, answers on no box (FA) at the operator's threshold.
Per session: AP missed / AT missed / FA. "0-ans" = frames with no answer above threshold; "max s" = max operator seconds per frame.

| set | frames | AP | AT | AP missed | AT missed | FA | morning | noon | afternoon | 0-ans frames | max s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| dev | 217 | 399 | 1364 | 132 | 255 | 88 | 21 / 218 / 49 | 74 / 3 / 13 | 37 / 34 / 26 | 0 | 11.05 |
| therm_arclen | 217 | 399 | 1364 | 132 | 246 | 89 | 22 / 206 / 53 | 74 / 4 / 18 | 36 / 36 / 18 | 0 | 10.36 |
| therm_rank | 217 | 399 | 1364 | 135 | 260 | 57 | 23 / 219 / 29 | 76 / 5 / 13 | 36 / 36 / 15 | 0 | 8.43 |
| therm_gauss | 217 | 399 | 1364 | 132 | 246 | 66 | 22 / 207 / 37 | 75 / 4 / 13 | 35 / 35 / 16 | 0 | 9.06 |
| therm_const | 217 | 399 | 1364 | 143 | 291 | 41 | 28 / 244 / 21 | 77 / 8 / 9 | 38 / 39 / 11 | 1 | 7.07 |
| therm_sat30 | 217 | 399 | 1364 | 140 | 287 | 84 | 28 / 244 / 39 | 74 / 6 / 20 | 38 / 37 / 25 | 0 | 10.12 |
| therm_q16 | 217 | 399 | 1364 | 144 | 257 | 58 | 27 / 216 / 22 | 79 / 5 / 16 | 38 / 36 / 20 | 1 | 9.19 |
