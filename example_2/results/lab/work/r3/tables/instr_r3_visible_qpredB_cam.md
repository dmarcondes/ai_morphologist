# Camera rendering of the thermal image: run `final_r3_qpredB` (2026-11-29)

Sets cam_<area>_<lin%> (instruments.py): t (r2 arc length) + warm bare-soil blob of area% of the frame (median raised to the frame's q90 of t), plateau equalisation (4096 bins, plateau 4 x mean count) blended with lin x linear map, unsharp detail filter 0.5 x (img - G3px), 8-bit grey. cam_0_100 = linear map + detail filter only (control). Reference rows r2:* are the r2 runs work/r2/runs/final_r3_qpredB (dev = colour palette, therm_arclen = grey arc length without detail filter). Cells: AP missed / AT missed / FA.

| set | frames | all | morning | noon | afternoon | 0-answer frames | q_V med |
|---|---|---|---|---|---|---|---|
