# Camera rendering of the thermal image: run `final_r3` (2026-11-29)

Sets cam_<area>_<lin%> (instruments.py): t (r2 arc length) + warm bare-soil blob of area% of the frame (median raised to the frame's q90 of t), plateau equalisation (4096 bins, plateau 4 x mean count) blended with lin x linear map, unsharp detail filter 0.5 x (img - G3px), 8-bit grey. cam_0_100 = linear map + detail filter only (control). Reference rows r2:* are the r2 runs work/r2/runs/final_r3 (dev = colour palette, therm_arclen = grey arc length without detail filter). Cells: AP missed / AT missed / FA.

| set | frames | all | morning | noon | afternoon | 0-answer frames | q_V med |
|---|---|---|---|---|---|---|---|
| cam_20_0 | 217 | 117 / 221 / 96 | 22 / 190 / 33 | 61 / 3 / 29 | 34 / 28 / 34 | 4 | 0.9383 |
| cam_20_50 | 217 | 103 / 172 / 118 | 21 / 145 / 47 | 53 / 3 / 33 | 29 / 24 / 38 | 4 | 0.9427 |
| cam_40_0 | 217 | 108 / 221 / 95 | 22 / 191 / 36 | 54 / 2 / 28 | 32 / 28 / 31 | 4 | 0.9380 |
| cam_40_50 | 217 | 94 / 157 / 113 | 20 / 133 / 46 | 45 / 2 / 26 | 29 / 22 / 41 | 4 | 0.9414 |
| cam_0_100 | 217 | 91 / 86 / 137 | 18 / 65 / 59 | 50 / 2 / 30 | 23 / 19 / 48 | 4 | 0.9466 |
| r2:dev | 217 | 90 / 66 / 148 | 20 / 46 / 69 | 49 / 2 / 30 | 21 / 18 / 49 | 3 | nan |
| r2:therm_arclen | 217 | 94 / 86 / 138 | 18 / 65 / 53 | 52 / 2 / 34 | 24 / 19 / 51 | 4 | nan |
