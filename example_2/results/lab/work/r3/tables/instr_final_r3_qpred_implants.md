# Implants: run `final_r3_qpred` (2026-11-29)

Instrument: work/r3/tests/instruments.py (doc string). Found = an answer above threshold assigned to the implant (implants appended to the boxes as squares of half-side r, +-2 px, one-to-one, best score first). c = 0: thermal rows from set imp_th_0 (therm_arclen grey, nothing added), visible rows from set dev (frame unchanged), scored against the same implant places. q_V = fitted probability that a mine shows in the visible image (median over frames of q[:,0].max()); q_Th = q[:,1].max(). Real boxes: AP missed / AT missed / FA (usual scoring, implants ignored); FA_ext = answers on neither a box nor an implant.

## thermal, AT size, random placement

| c | frames | placed | share found (all) | morning | noon | afternoon | q_V med | q_Th med | real AP/AT missed, FA | FA_ext |
|---|---|---|---|---|---|---|---|---|---|---|
| +0 | 73 | 292 | 0.00 (0) | 0.00 (0/100) | 0.00 (0/112) | 0.00 (0/80) | 0.7897 | 0.679 | 25 / 19 / 76 | 76 |
| +4 | 73 | 292 | 0.02 (6) | 0.03 (3/100) | 0.00 (0/112) | 0.04 (3/80) | 0.7927 | 0.679 | 24 / 16 / 82 | 76 |
| +8 | 73 | 292 | 0.37 (108) | 0.37 (37/100) | 0.29 (33/112) | 0.47 (38/80) | 0.7492 | 0.696 | 23 / 18 / 189 | 81 |
| +16 | 73 | 292 | 0.72 (211) | 0.86 (86/100) | 0.68 (76/112) | 0.61 (49/80) | 0.6518 | 0.701 | 23 / 19 / 327 | 116 |
| +32 | 73 | 292 | 0.83 (242) | 0.95 (95/100) | 0.78 (87/112) | 0.75 (60/80) | 0.6150 | 0.707 | 26 / 16 / 356 | 114 |
| -8 | 73 | 292 | 0.33 (96) | 0.29 (29/100) | 0.29 (33/112) | 0.42 (34/80) | 0.7574 | 0.698 | 24 / 19 / 174 | 78 |
| -16 | 73 | 292 | 0.75 (220) | 0.83 (83/100) | 0.79 (88/112) | 0.61 (49/80) | 0.6495 | 0.699 | 25 / 18 / 333 | 113 |

Half-detection contrast (c at share 0.5, interpolated linearly in log2|c|, from 0 to the first c linearly): warm all 10.3; warm morning 9.6; warm noon 11.6; warm afternoon 9.1; cold all 10.6; cold morning 10.5; cold noon 10.7; cold afternoon 10.6

## thermal, AT size, slot placement

| c | frames | placed | share found (all) | morning | noon | afternoon | q_V med | q_Th med | real AP/AT missed, FA | FA_ext |
|---|---|---|---|---|---|---|---|---|---|---|
| +0 | 70 | 256 | 0.00 (1) | 0.00 (0/94) | 0.00 (0/96) | 0.02 (1/66) | 0.7963 | 0.686 | 25 / 19 / 76 | 75 |

Half-detection contrast (c at share 0.5, interpolated linearly in log2|c|, from 0 to the first c linearly): 

## thermal, AP size, random placement

| c | frames | placed | share found (all) | morning | noon | afternoon | q_V med | q_Th med | real AP/AT missed, FA | FA_ext |
|---|---|---|---|---|---|---|---|---|---|---|
| +0 | 73 | 292 | 0.00 (0) | 0.00 (0/100) | 0.00 (0/112) | 0.00 (0/80) | 0.7897 | 0.679 | 25 / 19 / 76 | 76 |

Half-detection contrast (c at share 0.5, interpolated linearly in log2|c|, from 0 to the first c linearly): 

## thermal, AP size, slot placement

| c | frames | placed | share found (all) | morning | noon | afternoon | q_V med | q_Th med | real AP/AT missed, FA | FA_ext |
|---|---|---|---|---|---|---|---|---|---|---|
| +0 | 70 | 256 | 0.00 (1) | 0.00 (0/94) | 0.00 (0/96) | 0.02 (1/66) | 0.7963 | 0.686 | 25 / 19 / 76 | 75 |

Half-detection contrast (c at share 0.5, interpolated linearly in log2|c|, from 0 to the first c linearly): 

