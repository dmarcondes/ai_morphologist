# Camera rendering of the thermal image: run `final_r3` (2026-11-29)

Sets cam_<area>_<lin%> (instruments.py): t (r2 arc length) + warm bare-soil blob of area% of the frame (median raised to the frame's q90 of t), plateau equalisation (4096 bins, plateau 4 x mean count) blended with lin x linear map, unsharp detail filter 0.5 x (img - G3px), 8-bit grey. cam_0_100 = linear map + detail filter only (control). Reference rows r2:* are the r2 runs work/r2/runs/final_r3 (dev = colour palette, therm_arclen = grey arc length without detail filter). Cells: AP missed / AT missed / FA.

| set | frames | all | morning | noon | afternoon | 0-answer frames | q_V med |
|---|---|---|---|---|---|---|---|
| cam_20_0 | 217 | 109 / 210 / 98 | 21 / 182 / 30 | 58 / 3 / 32 | 30 / 25 / 36 | 4 | 0.9383 |
| cam_20_50 | 217 | 96 / 163 / 119 | 20 / 139 / 45 | 50 / 3 / 32 | 26 / 21 / 42 | 4 | 0.9427 |
| cam_40_0 | 217 | 100 / 217 / 96 | 23 / 190 / 31 | 50 / 2 / 32 | 27 / 25 / 33 | 4 | 0.9380 |
| cam_40_50 | 217 | 85 / 147 / 116 | 18 / 124 / 44 | 43 / 2 / 29 | 24 / 21 / 43 | 4 | 0.9414 |
| cam_0_100 | 217 | 82 / 86 / 131 | 17 / 65 / 51 | 45 / 2 / 31 | 20 / 19 / 49 | 4 | 0.9466 |
| r2:dev | 217 | 90 / 61 / 142 | 19 / 42 / 64 | 50 / 2 / 29 | 21 / 17 / 49 | 3 | nan |
| r2:therm_arclen | 217 | 85 / 79 / 136 | 16 / 59 / 50 | 48 / 2 / 36 | 21 / 18 / 50 | 4 | nan |
