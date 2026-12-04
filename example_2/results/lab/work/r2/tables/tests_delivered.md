# Round-2 tests: run `delivered` (operator `operators/final`)

Last row per set of `work/r2/tables/tests_delivered.tsv`. Counts: AP/AT boxes, missed boxes, answers on no box (FA) at the operator's threshold.
Per session: AP missed / AT missed / FA. "0-ans" = frames with no answer above threshold; "max s" = max operator seconds per frame.

| set | frames | AP | AT | AP missed | AT missed | FA | morning | noon | afternoon | 0-ans frames | max s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| dev | 217 | 399 | 1364 | 149 | 128 | 45 | 23 / 91 / 24 | 82 / 9 / 7 | 44 / 28 / 14 | 5 | 7.23 |
| fewmine | 194 | 93 | 293 | 33 | 31 | 63 | 5 / 17 / 41 | 18 / 3 / 9 | 10 / 11 / 13 | 16 | 4.89 |
| minefree | 217 | 0 | 0 | 0 | 0 | 81 | 0 / 0 / 52 | 0 / 0 / 9 | 0 / 0 / 20 | 180 | 5.51 |
| therm_arclen | 217 | 399 | 1364 | 152 | 144 | 45 | 23 / 109 / 25 | 82 / 8 / 8 | 47 / 27 / 12 | 4 | 5.4 |
| therm_rank | 217 | 399 | 1364 | 153 | 250 | 32 | 23 / 212 / 18 | 82 / 3 / 6 | 48 / 35 / 8 | 5 | 4.99 |
| therm_gauss | 217 | 399 | 1364 | 157 | 204 | 43 | 23 / 169 / 20 | 82 / 4 / 11 | 52 / 31 / 12 | 4 | 5.44 |
| therm_arclen_inv | 217 | 399 | 1364 | 152 | 144 | 45 | 23 / 109 / 25 | 82 / 8 / 8 | 47 / 27 / 12 | 4 | 5.96 |
| therm_const | 217 | 399 | 1364 | 392 | 1276 | 3154 | 46 / 552 / 1078 | 220 / 425 / 1208 | 126 / 299 / 868 | 0 | 6.02 |
| therm_sat30 | 217 | 399 | 1364 | 158 | 258 | 25 | 30 / 222 / 13 | 80 / 4 / 6 | 48 / 32 / 6 | 5 | 4.27 |
| therm_q16 | 217 | 399 | 1364 | 151 | 125 | 47 | 24 / 87 / 24 | 82 / 9 / 8 | 45 / 29 / 15 | 4 | 6.92 |
