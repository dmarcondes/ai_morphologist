# Round-2 tests: run `th2_V7` (operator `work/r2/op`)

Last row per set of `work/r2/tables/tests_th2_V7.tsv`. Counts: AP/AT boxes, missed boxes, answers on no box (FA) at the operator's threshold.
Per session: AP missed / AT missed / FA. "0-ans" = frames with no answer above threshold; "max s" = max operator seconds per frame.

| set | frames | AP | AT | AP missed | AT missed | FA | morning | noon | afternoon | 0-ans frames | max s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| therm_arclen | 217 | 399 | 1364 | 126 | 132 | 66 | 22 / 107 / 30 | 66 / 3 / 18 | 38 / 22 / 18 | 0 | 14.01 |
| therm_rank | 217 | 399 | 1364 | 141 | 234 | 43 | 23 / 203 / 21 | 74 / 3 / 13 | 44 / 28 / 9 | 2 | 12.98 |
| therm_gauss | 217 | 399 | 1364 | 129 | 180 | 61 | 22 / 151 / 23 | 66 / 3 / 22 | 41 / 26 / 16 | 0 | 12.62 |
