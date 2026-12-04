# Camera rendering of the thermal image: run `final_r2` (2026-11-28)

Sets cam_<area>_<lin%> (instruments.py): t (r2 arc length) + warm bare-soil blob of area% of the frame (median raised to the frame's q90 of t), plateau equalisation (4096 bins, plateau 4 x mean count) blended with lin x linear map, unsharp detail filter 0.5 x (img - G3px), 8-bit grey. cam_0_100 = linear map + detail filter only (control). Reference rows r2:* are the r2 runs work/r2/runs/final_r2 (dev = colour palette, therm_arclen = grey arc length without detail filter). Cells: AP missed / AT missed / FA.

| set | frames | all | morning | noon | afternoon | 0-answer frames | q_V med |
|---|---|---|---|---|---|---|---|
| cam_20_0 | 217 | 102 / 190 / 104 | 20 / 167 / 44 | 58 / 3 / 19 | 24 / 20 / 41 | 1 | 0.9979 |
| cam_20_50 | 217 | 98 / 137 / 108 | 19 / 116 / 49 | 55 / 3 / 17 | 24 / 18 / 42 | 1 | 0.9982 |
| cam_40_0 | 217 | 101 / 181 / 111 | 19 / 156 / 46 | 58 / 4 / 23 | 24 / 21 / 42 | 1 | 0.9979 |
| cam_40_50 | 217 | 100 / 134 / 114 | 21 / 113 / 46 | 54 / 3 / 22 | 25 / 18 / 46 | 1 | 0.9982 |
| cam_0_100 | 217 | 98 / 81 / 130 | 22 / 62 / 59 | 51 / 3 / 19 | 25 / 16 / 52 | 0 | 0.9985 |
| r2:dev | 217 | 91 / 62 / 138 | 21 / 44 / 67 | 48 / 3 / 18 | 22 / 15 / 53 | 0 | nan |
| r2:therm_arclen | 217 | 98 / 81 / 128 | 20 / 61 / 61 | 53 / 3 / 19 | 25 / 17 / 48 | 0 | nan |
