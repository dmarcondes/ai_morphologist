# Round-2 tests: run `final_r3` (operator `operators/final`)

Last row per set of `work/r2/tables/tests_final_r3.tsv`. Counts: AP/AT boxes, missed boxes, answers on no box (FA) at the operator's threshold.
Per session: AP missed / AT missed / FA. "0-ans" = frames with no answer above threshold; "max s" = max operator seconds per frame.

| set | frames | AP | AT | AP missed | AT missed | FA | morning | noon | afternoon | 0-ans frames | max s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| dev | 217 | 399 | 1364 | 90 | 66 | 148 | 20 / 46 / 69 | 49 / 2 / 30 | 21 / 18 / 49 | 3 | 32.42 |
| fewmine | 194 | 93 | 293 | 32 | 31 | 99 | 4 / 19 / 73 | 17 / 1 / 12 | 11 / 11 / 14 | 17 | 13.35 |
| minefree | 217 | 0 | 0 | 0 | 0 | 144 | 0 / 0 / 122 | 0 / 0 / 2 | 0 / 0 / 20 | 186 | 12.62 |
| therm_arclen | 217 | 399 | 1364 | 94 | 86 | 138 | 18 / 65 / 53 | 52 / 2 / 34 | 24 / 19 / 51 | 4 | 17.1 |
| therm_rank | 217 | 399 | 1364 | 112 | 216 | 100 | 20 / 188 / 36 | 58 / 2 / 34 | 34 / 26 / 30 | 4 | 12.95 |
| therm_gauss | 217 | 399 | 1364 | 104 | 148 | 122 | 22 / 124 / 37 | 53 / 2 / 38 | 29 / 22 / 47 | 4 | 9.9 |
| therm_arclen_inv | 217 | 399 | 1364 | 93 | 85 | 140 | 18 / 64 / 55 | 51 / 2 / 34 | 24 / 19 / 51 | 4 | 9.22 |
| therm_const | 217 | 399 | 1364 | 108 | 253 | 81 | 24 / 216 / 36 | 58 / 4 / 14 | 26 / 33 / 31 | 4 | 8.12 |
| therm_sat30 | 217 | 399 | 1364 | 117 | 236 | 85 | 24 / 204 / 31 | 62 / 2 / 19 | 31 / 30 / 35 | 5 | 8.46 |
| therm_q16 | 217 | 399 | 1364 | 96 | 53 | 239 | 18 / 35 / 90 | 54 / 2 / 34 | 24 / 16 / 115 | 3 | 8.39 |
