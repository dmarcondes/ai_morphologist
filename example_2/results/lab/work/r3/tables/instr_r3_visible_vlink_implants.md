# Implants: run `final_r3_vlink` (2026-11-29)

Instrument: work/r3/tests/instruments.py (doc string). Found = an answer above threshold assigned to the implant (implants appended to the boxes as squares of half-side r, +-2 px, one-to-one, best score first). c = 0: thermal rows from set imp_th_0 (therm_arclen grey, nothing added), visible rows from set dev (frame unchanged), scored against the same implant places. q_V = fitted probability that a mine shows in the visible image (median over frames of q[:,0].max()); q_Th = q[:,1].max(). Real boxes: AP missed / AT missed / FA (usual scoring, implants ignored); FA_ext = answers on neither a box nor an implant.

## thermal, AT size, random placement

| c | frames | placed | share found (all) | morning | noon | afternoon | q_V med | q_Th med | real AP/AT missed, FA | FA_ext |
|---|---|---|---|---|---|---|---|---|---|---|
| +16 | 73 | 292 | 0.60 (175) | 0.69 (69/100) | 0.58 (65/112) | 0.51 (41/80) | 0.8082 | 0.718 | 27 / 21 / 262 | 87 |
| +32 | 73 | 292 | 0.68 (198) | 0.81 (81/100) | 0.62 (69/112) | 0.60 (48/80) | 0.7607 | 0.724 | 27 / 18 / 308 | 110 |
| -16 | 73 | 292 | 0.62 (182) | 0.71 (71/100) | 0.60 (67/112) | 0.55 (44/80) | 0.8373 | 0.717 | 28 / 23 / 252 | 70 |

Half-detection contrast (c at share 0.5, interpolated linearly in log2|c|, from 0 to the first c linearly): warm all <=16; warm morning <=16; warm noon <=16; warm afternoon <=16; cold all <=16; cold morning <=16; cold noon <=16; cold afternoon <=16

