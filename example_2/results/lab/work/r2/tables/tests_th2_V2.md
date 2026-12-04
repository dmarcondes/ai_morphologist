# Round-2 tests: run `th2_V2` (operator `work/r2/op`)

Last row per set of `work/r2/tables/tests_th2_V2.tsv`. Counts: AP/AT boxes, missed boxes, answers on no box (FA) at the operator's threshold.
Per session: AP missed / AT missed / FA. "0-ans" = frames with no answer above threshold; "max s" = max operator seconds per frame.

| set | frames | AP | AT | AP missed | AT missed | FA | morning | noon | afternoon | 0-ans frames | max s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| therm_arclen | 217 | 399 | 1364 | 133 | 135 | 58 | 22 / 105 / 31 | 77 / 6 / 13 | 34 / 24 / 14 | 1 | 17.25 |
| therm_rank | 217 | 399 | 1364 | 143 | 247 | 45 | 23 / 213 / 22 | 79 / 3 / 11 | 41 / 31 / 12 | 1 | 6.15 |
| therm_gauss | 217 | 399 | 1364 | 139 | 198 | 56 | 22 / 168 / 26 | 78 / 3 / 15 | 39 / 27 / 15 | 0 | 5.85 |
