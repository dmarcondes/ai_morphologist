# Round-2 tests: run `c1` (operator `work/r2/op`)

Last row per set of `work/r2/tables/tests_c1.tsv`. Counts: AP/AT boxes, missed boxes, answers on no box (FA) at the operator's threshold.
Per session: AP missed / AT missed / FA. "0-ans" = frames with no answer above threshold; "max s" = max operator seconds per frame.

| set | frames | AP | AT | AP missed | AT missed | FA | morning | noon | afternoon | 0-ans frames | max s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| dev | 217 | 399 | 1364 | 135 | 120 | 62 | 22 / 92 / 30 | 80 / 6 / 13 | 33 / 22 / 19 | 0 | 3.96 |
| fewmine | 194 | 93 | 293 | 30 | 27 | 74 | 4 / 16 / 40 | 16 / 1 / 15 | 10 / 10 / 19 | 10 | 4.76 |
| minefree | 217 | 0 | 0 | 0 | 0 | 107 | 0 / 0 / 59 | 0 / 0 / 22 | 0 / 0 / 26 | 152 | 15.71 |
| therm_arclen | 217 | 399 | 1364 | 133 | 135 | 58 | 22 / 105 / 31 | 77 / 6 / 13 | 34 / 24 / 14 | 1 | 15.24 |
| therm_rank | 217 | 399 | 1364 | 143 | 247 | 45 | 23 / 213 / 22 | 79 / 3 / 11 | 41 / 31 / 12 | 1 | 11.27 |
| therm_gauss | 217 | 399 | 1364 | 139 | 198 | 57 | 22 / 168 / 27 | 78 / 3 / 15 | 39 / 27 / 15 | 0 | 9.37 |
| therm_arclen_inv | 217 | 399 | 1364 | 133 | 135 | 58 | 22 / 105 / 31 | 77 / 6 / 13 | 34 / 24 / 14 | 1 | 11.81 |
| therm_const | 217 | 399 | 1364 | 142 | 296 | 37 | 28 / 248 / 18 | 78 / 8 / 8 | 36 / 40 / 11 | 1 | 7.98 |
| therm_sat30 | 217 | 399 | 1364 | 150 | 258 | 39 | 27 / 222 / 20 | 80 / 4 / 9 | 43 / 32 / 10 | 1 | 7.29 |
| therm_q16 | 217 | 399 | 1364 | 132 | 119 | 70 | 21 / 88 / 35 | 78 / 6 / 14 | 33 / 25 / 21 | 1 | 7.22 |
