# Camera rendering of the thermal image: run `final_r3` (2026-11-29)

Sets cam_<area>_<lin%> (instruments.py): t (r2 arc length) + warm bare-soil blob of area% of the frame (median raised to the frame's q90 of t), plateau equalisation (4096 bins, plateau 4 x mean count) blended with lin x linear map, unsharp detail filter 0.5 x (img - G3px), 8-bit grey. cam_0_100 = linear map + detail filter only (control). Reference rows r2:* are the r2 runs work/r2/runs/final_r3 (dev = colour palette, therm_arclen = grey arc length without detail filter). Cells: AP missed / AT missed / FA.

| set | frames | all | morning | noon | afternoon | 0-answer frames | q_V med |
|---|---|---|---|---|---|---|---|
| cam_20_0 | 217 | 110 / 209 / 96 | 21 / 181 / 27 | 59 / 3 / 32 | 30 / 25 / 37 | 4 | 0.9383 |
| cam_20_50 | 217 | 96 / 162 / 118 | 20 / 138 / 44 | 50 / 3 / 32 | 26 / 21 / 42 | 4 | 0.9427 |
| cam_40_0 | 217 | 101 / 217 / 92 | 23 / 190 / 31 | 51 / 2 / 30 | 27 / 25 / 31 | 4 | 0.9380 |
| cam_40_50 | 217 | 84 / 147 / 118 | 18 / 124 / 45 | 42 / 2 / 30 | 24 / 21 / 43 | 4 | 0.9414 |
| cam_0_100 | 217 | 83 / 86 / 135 | 17 / 65 / 52 | 45 / 2 / 30 | 21 / 19 / 53 | 4 | 0.9466 |
| r2:dev | 217 | 89 / 63 / 146 | 19 / 44 / 65 | 50 / 2 / 29 | 20 / 17 / 52 | 3 | nan |
| r2:therm_arclen | 217 | 84 / 82 / 135 | 16 / 62 / 48 | 48 / 2 / 37 | 20 / 18 / 50 | 4 | nan |
