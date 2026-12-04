# What changed from round_1

## The operator

Added: body.py.  
Removed: none.  
Changed: detect.py, operator.py, particles.py, temporal.py.

The full diff of its text files is in `CHANGES_FROM_round_1.diff` (1230 lines).

## tools/library

Added: 0 files.  
Removed: 0 files.  
Changed: 0 files.

## Errors on the 38 women (organiser's runs; the four kinds are never added together)

| Kind | round_1 | now |
|---|---|---|
| target regions not found | 4 | 5 |
| answer regions that found none | 15 | 14 |
| women with a suspicious region left undiagnosed | 0 | 0 |
| women without one diagnosed | 3 | 2 |

Women whose result changed: w01, w08, w10, w12, w13, w18, w21, w23, w25, w31, w34, w38. Woman by woman: `ERRORS_VS_round_1.csv`.
