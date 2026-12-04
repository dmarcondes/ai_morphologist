# Round-2 tests: run `ls_LS2` (operator `work/r2/op`)

Last row per set of `work/r2/tables/tests_ls_LS2.tsv`. Counts: AP/AT boxes, missed boxes, answers on no box (FA) at the operator's threshold.
Per session: AP missed / AT missed / FA. "0-ans" = frames with no answer above threshold; "max s" = max operator seconds per frame.

| set | frames | AP | AT | AP missed | AT missed | FA | morning | noon | afternoon | 0-ans frames | max s |
|---|---|---|---|---|---|---|---|---|---|---|---|
| dev | 217 | 399 | 1364 | 134 | 118 | 91 | 21 / 90 / 48 | 79 / 4 / 13 | 34 / 24 / 30 | 0 | 11.28 |
| therm_arclen | 217 | 399 | 1364 | 132 | 135 | 70 | 21 / 106 / 33 | 76 / 4 / 18 | 35 / 25 / 19 | 0 | 10.65 |
| therm_rank | 217 | 399 | 1364 | 139 | 233 | 53 | 22 / 198 / 27 | 77 / 3 / 12 | 40 / 32 / 14 | 1 | 10.47 |
