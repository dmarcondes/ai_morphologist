# Round-2 tests: run `c5` (operator `work/r2/op`)

Last row per set of `work/r2/tables/tests_c5.tsv`. Counts: AP/AT boxes, missed boxes, answers on no box (FA) at the operator's threshold.
Per session: AP missed / AT missed / FA. "0-ans" = frames with no answer above threshold; "max s" = max operator seconds per frame.

| set | frames | AP | AT | AP missed | AT missed | FA | morning | noon | afternoon | 0-ans frames | max s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| dev | 217 | 399 | 1364 | 105 | 77 | 88 | 21 / 58 / 43 | 62 / 3 / 11 | 22 / 16 / 34 | 0 | 10.27 |
| fewmine | 194 | 93 | 293 | 30 | 28 | 76 | 4 / 17 / 42 | 16 / 1 / 15 | 10 / 10 / 19 | 10 | 17.57 |
| minefree | 217 | 0 | 0 | 0 | 0 | 106 | 0 / 0 / 58 | 0 / 0 / 22 | 0 / 0 / 26 | 152 | 17.1 |
| therm_const | 217 | 399 | 1364 | 107 | 262 | 62 | 25 / 227 / 25 | 61 / 5 / 10 | 21 / 30 / 27 | 1 | 11.94 |
