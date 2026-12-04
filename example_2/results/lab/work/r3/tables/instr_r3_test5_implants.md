# Implants: run `final_r3` (2026-11-29)

Instrument: work/r3/tests/instruments.py (doc string). Found = an answer above threshold assigned to the implant (implants appended to the boxes as squares of half-side r, +-2 px, one-to-one, best score first). c = 0: thermal rows from set imp_th_0 (therm_arclen grey, nothing added), visible rows from set dev (frame unchanged), scored against the same implant places. q_V = fitted probability that a mine shows in the visible image (median over frames of q[:,0].max()); q_Th = q[:,1].max(). Real boxes: AP missed / AT missed / FA (usual scoring, implants ignored); FA_ext = answers on neither a box nor an implant.

## thermal, AT size, random placement

| c | frames | placed | share found (all) | morning | noon | afternoon | q_V med | q_Th med | real AP/AT missed, FA | FA_ext |
|---|---|---|---|---|---|---|---|---|---|---|
| +0 | 73 | 292 | 0.00 (0) | 0.00 (0/100) | 0.00 (0/112) | 0.00 (0/80) | 0.9466 | 0.689 | 32 / 26 / 43 | 43 |

Half-detection contrast (c at share 0.5, interpolated linearly in log2|c|, from 0 to the first c linearly): 

## thermal, AT size, slot placement

| c | frames | placed | share found (all) | morning | noon | afternoon | q_V med | q_Th med | real AP/AT missed, FA | FA_ext |
|---|---|---|---|---|---|---|---|---|---|---|
| +0 | 70 | 256 | 0.00 (0) | 0.00 (0/94) | 0.00 (0/96) | 0.00 (0/66) | 0.9472 | 0.694 | 32 / 26 / 43 | 43 |

Half-detection contrast (c at share 0.5, interpolated linearly in log2|c|, from 0 to the first c linearly): 

## thermal, AP size, random placement

| c | frames | placed | share found (all) | morning | noon | afternoon | q_V med | q_Th med | real AP/AT missed, FA | FA_ext |
|---|---|---|---|---|---|---|---|---|---|---|
| +0 | 73 | 292 | 0.00 (0) | 0.00 (0/100) | 0.00 (0/112) | 0.00 (0/80) | 0.9466 | 0.689 | 32 / 26 / 43 | 43 |

Half-detection contrast (c at share 0.5, interpolated linearly in log2|c|, from 0 to the first c linearly): 

## thermal, AP size, slot placement

| c | frames | placed | share found (all) | morning | noon | afternoon | q_V med | q_Th med | real AP/AT missed, FA | FA_ext |
|---|---|---|---|---|---|---|---|---|---|---|
| +0 | 70 | 256 | 0.00 (0) | 0.00 (0/94) | 0.00 (0/96) | 0.00 (0/66) | 0.9472 | 0.694 | 32 / 26 / 43 | 43 |

Half-detection contrast (c at share 0.5, interpolated linearly in log2|c|, from 0 to the first c linearly): 

## visible, AT size, random placement

| c | frames | placed | share found (all) | morning | noon | afternoon | q_V med | q_Th med | real AP/AT missed, FA | FA_ext |
|---|---|---|---|---|---|---|---|---|---|---|
| +0 | 73 | 292 | 0.00 (0) | 0.00 (0/100) | 0.00 (0/112) | 0.00 (0/80) | 0.9422 | 0.695 | 32 / 19 / 47 | 47 |

Half-detection contrast (c at share 0.5, interpolated linearly in log2|c|, from 0 to the first c linearly): 

## visible, AT size, slot placement

| c | frames | placed | share found (all) | morning | noon | afternoon | q_V med | q_Th med | real AP/AT missed, FA | FA_ext |
|---|---|---|---|---|---|---|---|---|---|---|
| +0 | 70 | 256 | 0.00 (0) | 0.00 (0/94) | 0.00 (0/96) | 0.00 (0/66) | 0.9456 | 0.699 | 32 / 19 / 47 | 47 |

Half-detection contrast (c at share 0.5, interpolated linearly in log2|c|, from 0 to the first c linearly): 

## visible, AP size, random placement

| c | frames | placed | share found (all) | morning | noon | afternoon | q_V med | q_Th med | real AP/AT missed, FA | FA_ext |
|---|---|---|---|---|---|---|---|---|---|---|
| +0 | 73 | 292 | 0.00 (0) | 0.00 (0/100) | 0.00 (0/112) | 0.00 (0/80) | 0.9422 | 0.695 | 32 / 19 / 47 | 47 |

Half-detection contrast (c at share 0.5, interpolated linearly in log2|c|, from 0 to the first c linearly): 

## visible, AP size, slot placement

| c | frames | placed | share found (all) | morning | noon | afternoon | q_V med | q_Th med | real AP/AT missed, FA | FA_ext |
|---|---|---|---|---|---|---|---|---|---|---|
| +0 | 70 | 256 | 0.00 (0) | 0.00 (0/94) | 0.00 (0/96) | 0.00 (0/66) | 0.9456 | 0.699 | 32 / 19 / 47 | 47 |

Half-detection contrast (c at share 0.5, interpolated linearly in log2|c|, from 0 to the first c linearly): 

