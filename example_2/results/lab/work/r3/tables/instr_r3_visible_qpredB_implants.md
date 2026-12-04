# Implants: run `final_r3_qpredB` (2026-11-29)

Instrument: work/r3/tests/instruments.py (doc string). Found = an answer above threshold assigned to the implant (implants appended to the boxes as squares of half-side r, +-2 px, one-to-one, best score first). c = 0: thermal rows from set imp_th_0 (therm_arclen grey, nothing added), visible rows from set dev (frame unchanged), scored against the same implant places. q_V = fitted probability that a mine shows in the visible image (median over frames of q[:,0].max()); q_Th = q[:,1].max(). Real boxes: AP missed / AT missed / FA (usual scoring, implants ignored); FA_ext = answers on neither a box nor an implant.

## thermal, AT size, random placement

| c | frames | placed | share found (all) | morning | noon | afternoon | q_V med | q_Th med | real AP/AT missed, FA | FA_ext |
|---|---|---|---|---|---|---|---|---|---|---|
| +0 | 73 | 292 | 0.00 (0) | 0.00 (0/100) | 0.00 (0/112) | 0.00 (0/80) | 0.7897 | 0.679 | 26 / 20 / 73 | 73 |
| +4 | 73 | 292 | 0.02 (5) | 0.02 (2/100) | 0.00 (0/112) | 0.04 (3/80) | 0.7927 | 0.679 | 25 / 17 / 76 | 71 |
| +8 | 73 | 292 | 0.30 (89) | 0.31 (31/100) | 0.27 (30/112) | 0.35 (28/80) | 0.7492 | 0.696 | 24 / 20 / 181 | 92 |
| +16 | 73 | 292 | 0.56 (163) | 0.66 (66/100) | 0.57 (64/112) | 0.41 (33/80) | 0.6518 | 0.701 | 27 / 19 / 323 | 160 |
| +32 | 73 | 292 | 0.60 (174) | 0.67 (67/100) | 0.59 (66/112) | 0.51 (41/80) | 0.6150 | 0.707 | 27 / 16 / 358 | 184 |
| -8 | 73 | 292 | 0.27 (79) | 0.24 (24/100) | 0.27 (30/112) | 0.31 (25/80) | 0.7574 | 0.698 | 27 / 21 / 166 | 87 |
| -16 | 73 | 292 | 0.61 (177) | 0.66 (66/100) | 0.67 (75/112) | 0.45 (36/80) | 0.6495 | 0.699 | 28 / 19 / 324 | 147 |

Half-detection contrast (c at share 0.5, interpolated linearly in log2|c|, from 0 to the first c linearly): warm all 13.6; warm morning 11.7; warm noon 13.6; warm afternoon 29.3; cold all 12.8; cold morning 12.3; cold noon 11.9; cold afternoon >16

## thermal, AT size, slot placement

| c | frames | placed | share found (all) | morning | noon | afternoon | q_V med | q_Th med | real AP/AT missed, FA | FA_ext |
|---|---|---|---|---|---|---|---|---|---|---|
| +0 | 70 | 256 | 0.00 (1) | 0.00 (0/94) | 0.00 (0/96) | 0.02 (1/66) | 0.7963 | 0.686 | 26 / 20 / 73 | 72 |
| +4 | 70 | 256 | 0.04 (9) | 0.02 (2/94) | 0.01 (1/96) | 0.09 (6/66) | 0.7980 | 0.693 | 25 / 17 / 81 | 72 |

Half-detection contrast (c at share 0.5, interpolated linearly in log2|c|, from 0 to the first c linearly): warm all >4; warm morning >4; warm noon >4; warm afternoon >4

## thermal, AP size, random placement

| c | frames | placed | share found (all) | morning | noon | afternoon | q_V med | q_Th med | real AP/AT missed, FA | FA_ext |
|---|---|---|---|---|---|---|---|---|---|---|
| +0 | 73 | 292 | 0.00 (0) | 0.00 (0/100) | 0.00 (0/112) | 0.00 (0/80) | 0.7897 | 0.679 | 26 / 20 / 73 | 73 |

Half-detection contrast (c at share 0.5, interpolated linearly in log2|c|, from 0 to the first c linearly): 

## thermal, AP size, slot placement

| c | frames | placed | share found (all) | morning | noon | afternoon | q_V med | q_Th med | real AP/AT missed, FA | FA_ext |
|---|---|---|---|---|---|---|---|---|---|---|
| +0 | 70 | 256 | 0.00 (1) | 0.00 (0/94) | 0.00 (0/96) | 0.02 (1/66) | 0.7963 | 0.686 | 26 / 20 / 73 | 72 |

Half-detection contrast (c at share 0.5, interpolated linearly in log2|c|, from 0 to the first c linearly): 

