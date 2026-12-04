# S2_F results (reviewer computation; scripts reviews/S2_F_tophat_run.py, S2_F_tophat_rank.py, S2_F_ring.py)

## Summary
- Part 1 (top-hat on CIELAB L): FAILS as a remedy for the missed small mines. Of 110 missed boxes with hs<8 (81 AP, 29 AT), the top-hat ranks them first in their frame in 19% (21), <=3 in 24%, median rank 24, versus the operator's own rank: =1 in 24%, <=3 in 45%, median 4. Pairwise: top-hat rank better than operator rank in 27/110, worse in 77, tied 6. Morning: top-hat useless (0/31 at rank <=10, median 380; operator median 8). Noon: top-hat worse (median 10 vs 2). Afternoon: top-hat comparable/better (rank 1 in 14/33 vs operator 5/33; median 4 vs 7; better in 17, worse in 13). The signal is real (null boxes: rank<=10 in 1%, median 1374) and strong for FOUND noon/afternoon small boxes (63-74% rank 1), but not where the operator fails.
- Part 2 (core/rim C, ring R vs disc K, thermal): FAILS for the missed morning metal mine. morning:10 MISSED (n=27): C>p95 15% (4/27), C>p99 0%; R 15%/0%; K 0%/0%. C pushes the missed boxes up (median null percentile 68 vs 42 for K) but not into the tail. Where the ring is visible (f0001-f0021, some f0056-f0062) the boxes are mostly already found and K also fires. C is not specific: morning at_plastic C>p95 69% (n=480), morning:11 (other metal AT) 92%.
- Per-box morning:10 C percentiles (frame found C K hs) are in ring_boxes.tsv; missed with C>=95th: f0036, f0049, f0061, f0062.

## Pairwise top-hat vs operator rank, missed small boxes
| session | n | TH<OP | TH>OP | tie | TH<=3 & OP>3 | TH=1 & OP>1 |
|---|---|---|---|---|---|---|
| morning | 31 | 1 | 30 | 0 | 0 | 0 |
| noon | 46 | 9 | 34 | 3 | 3 | 5 |
| afternoon | 33 | 17 | 13 | 3 | 9 | 11 |
| ALL | 110 | 27 | 77 | 6 | 12 | 16 |

## Part 1: top-hat rank of small boxes (hs < 8 px)

TH = top-hat rank: 1 + number of background dots (same scale and polarity, >2 px from every box) with a larger value than the best dot inside the box (+2 px); best over scales 0.3hs<=s<=hs and both polarities. OP = operator rank: 1 + number of operator objects on no box with a higher score than the best operator object on the box (-inf if none). found/MISSED = operator at its threshold, organiser matcher.


### by session x operator found/missed

| group | n | TH r=1 | TH <=3 | TH <=10 | TH <=30 | TH med || OP r=1 | OP <=3 | OP <=10 | OP <=30 | OP med |
|---|---|---|---|---|---|---||---|---|---|---|---|
| morning found | 91 | 1% | 2% | 5% | 11% | 260 || 97% | 100% | 100% | 100% | 1 |
| morning MISSED | 31 | 0% | 0% | 0% | 6% | 380 || 6% | 23% | 55% | 77% | 8 |
| noon found | 197 | 63% | 68% | 81% | 88% | 1 || 99% | 100% | 100% | 100% | 1 |
| noon MISSED | 46 | 15% | 24% | 50% | 67% | 10 || 41% | 65% | 80% | 91% | 2 |
| afternoon found | 182 | 74% | 77% | 84% | 88% | 1 || 92% | 100% | 100% | 100% | 1 |
| afternoon MISSED | 33 | 42% | 45% | 64% | 76% | 4 || 15% | 39% | 61% | 82% | 7 |
| ALL found | 470 | 55% | 59% | 67% | 73% | 1 || 96% | 100% | 100% | 100% | 1 |
| ALL MISSED | 110 | 19% | 24% | 40% | 53% | 24 || 24% | 45% | 67% | 85% | 4 |


### by class x found/missed (all sessions)

| group | n | TH r=1 | TH <=3 | TH <=10 | TH <=30 | TH med || OP r=1 | OP <=3 | OP <=10 | OP <=30 | OP med |
|---|---|---|---|---|---|---||---|---|---|---|---|
| ap_metal found | 56 | 52% | 59% | 70% | 77% | 1 || 98% | 100% | 100% | 100% | 1 |
| ap_metal MISSED | 33 | 21% | 24% | 39% | 58% | 21 || 36% | 61% | 73% | 79% | 2 |
| ap_plastic found | 148 | 60% | 67% | 82% | 88% | 1 || 95% | 100% | 100% | 100% | 1 |
| ap_plastic MISSED | 48 | 12% | 19% | 40% | 52% | 23 || 23% | 44% | 73% | 88% | 4 |
| at_metal found | 29 | 28% | 31% | 45% | 62% | 12 || 100% | 100% | 100% | 100% | 1 |
| at_metal MISSED | 8 | 0% | 0% | 0% | 0% | 325 || 0% | 38% | 50% | 100% | 10 |
| at_plastic found | 237 | 57% | 57% | 61% | 65% | 1 || 95% | 100% | 100% | 100% | 1 |
| at_plastic MISSED | 21 | 38% | 43% | 57% | 67% | 5 || 14% | 29% | 52% | 81% | 10 |


### by session x AP class x found/missed

| group | n | TH r=1 | TH <=3 | TH <=10 | TH <=30 | TH med || OP r=1 | OP <=3 | OP <=10 | OP <=30 | OP med |
|---|---|---|---|---|---|---||---|---|---|---|---|
| morning ap_plastic found | 2 | 0% | 0% | 0% | 0% | 426 || 100% | 100% | 100% | 100% | 1 |
| morning ap_plastic MISSED | 10 | 0% | 0% | 0% | 0% | 1383 || 0% | 0% | 60% | 80% | 8 |
| morning ap_metal found | 2 | 0% | 0% | 0% | 0% | 827 || 100% | 100% | 100% | 100% | 1 |
| morning ap_metal MISSED | 6 | 0% | 0% | 0% | 33% | 108 || 0% | 17% | 50% | 50% | 20 |
| noon ap_plastic found | 96 | 57% | 66% | 85% | 93% | 1 || 98% | 100% | 100% | 100% | 1 |
| noon ap_plastic MISSED | 28 | 14% | 25% | 54% | 68% | 8 || 32% | 57% | 79% | 93% | 2 |
| noon ap_metal found | 30 | 57% | 60% | 67% | 70% | 1 || 100% | 100% | 100% | 100% | 1 |
| noon ap_metal MISSED | 16 | 12% | 12% | 38% | 62% | 20 || 62% | 81% | 88% | 88% | 1 |
| afternoon ap_plastic found | 50 | 68% | 72% | 78% | 82% | 1 || 88% | 100% | 100% | 100% | 1 |
| afternoon ap_plastic MISSED | 10 | 20% | 20% | 40% | 60% | 23 || 20% | 50% | 70% | 80% | 4 |
| afternoon ap_metal found | 24 | 50% | 62% | 79% | 92% | 2 || 96% | 100% | 100% | 100% | 1 |
| afternoon ap_metal MISSED | 11 | 45% | 55% | 64% | 64% | 3 || 18% | 55% | 64% | 82% | 3 |


### NULL: random background boxes of similar sizes (300)

| group | n | TH r=1 | TH <=3 | TH <=10 | TH <=30 | TH med || OP r=1 | OP <=3 | OP <=10 | OP <=30 | OP med |
|---|---|---|---|---|---|---||---|---|---|---|---|
| morning | 105 | 1% | 1% | 2% | 2% | 1184 || 0% | 1% | 3% | 6% | 576 |
| noon | 113 | 0% | 0% | 1% | 3% | 1310 || 0% | 1% | 2% | 3% | 637 |
| afternoon | 82 | 0% | 0% | 1% | 5% | 1568 || 0% | 0% | 1% | 4% | 610 |
| ALL | 300 | 0% | 0% | 1% | 3% | 1374 || 0% | 1% | 2% | 4% | 620 |


### polarity and scale of the best rank, missed small boxes

- W: s=1: 14, s=2: 39, s=3: 18, s=4: 6, s=6: 3
- B: s=1: 0, s=2: 14, s=3: 6, s=4: 7, s=6: 3

### false-alarm cost of a threshold at the median missed small mine

| session | n missed small | median TH rank | => bg dots in own frame above it (median rank-1) | median over missed of mean bg dots/frame above its value (session frames, its pol/scale) | same for operator: median OP rank-1 |
|---|---|---|---|---|---|
| morning | 31 | 380 | 379 | 418 | 7 |
| noon | 46 | 10 | 8 | 580 | 1 |
| afternoon | 33 | 4 | 3 | 494 | 6 |
| ALL | 110 | 24 | 24 | 483 | 4 |

Background dots per frame (all, before any threshold), mean over frames: W1: 17246, W2: 19023, W3: 30352, W4: 32321, W6: 50609, B1: 17601, B2: 19112, B3: 29440, B4: 31263, B6: 48034

Check: small missed boxes found by this script: 110 (AP 81, AT 29); small boxes total 580.

## Part 2: core/rim thermal statistic (AT boxes)

Per box: max over +-6 px centre shifts; compared with the same max at up to 2000 random centres per frame and r (centres farther than 1.1r+6 px from every box). gt95/gt99 = share of boxes above the frame null 95th/99th percentile. Chance level: 5% / 1%.


### per site (>=15 boxes)

| group | n | C>p95 | C>p99 | R>p95 | R>p99 | K>p95 | K>p99 | med pct C | med pct K |
|---|---|---|---|---|---|---|---|---|---|
| afternoon:4 (at_plastic) | 21 | 10% | 10% | 24% | 14% | 14% | 0% | 74 | 54 |
| afternoon:5 (at_plastic) | 17 | 12% | 6% | 53% | 24% | 82% | 65% | 43 | 100 |
| afternoon:6 (at_plastic) | 19 | 42% | 11% | 58% | 26% | 58% | 21% | 93 | 97 |
| afternoon:7 (at_plastic) | 22 | 59% | 36% | 68% | 50% | 95% | 73% | 96 | 100 |
| afternoon:9 (at_plastic) | 28 | 61% | 36% | 82% | 57% | 93% | 89% | 98 | 100 |
| afternoon:10 (at_plastic) | 22 | 41% | 14% | 59% | 32% | 64% | 41% | 91 | 98 |
| afternoon:11 (at_plastic) | 31 | 29% | 6% | 32% | 13% | 39% | 19% | 83 | 94 |
| afternoon:12 (at_plastic) | 30 | 53% | 27% | 60% | 40% | 97% | 80% | 96 | 100 |
| afternoon:13 (at_plastic) | 31 | 65% | 45% | 90% | 77% | 94% | 90% | 98 | 100 |
| afternoon:14 (at_plastic) | 16 | 50% | 38% | 88% | 62% | 88% | 62% | 89 | 100 |
| afternoon:15 (at_metal) | 30 | 23% | 10% | 23% | 20% | 33% | 27% | 78 | 73 |
| morning:0 (at_plastic) | 36 | 47% | 33% | 97% | 86% | 100% | 100% | 85 | 100 |
| morning:1 (at_plastic) | 45 | 47% | 44% | 91% | 76% | 100% | 100% | 94 | 100 |
| morning:2 (at_plastic) | 44 | 64% | 39% | 95% | 77% | 100% | 100% | 97 | 100 |
| morning:3 (at_plastic) | 48 | 94% | 79% | 100% | 94% | 100% | 100% | 100 | 100 |
| morning:4 (at_plastic) | 45 | 78% | 47% | 100% | 78% | 100% | 89% | 99 | 100 |
| morning:5 (at_plastic) | 44 | 70% | 57% | 95% | 82% | 100% | 100% | 100 | 100 |
| morning:6 (at_plastic) | 45 | 96% | 71% | 100% | 98% | 100% | 100% | 100 | 100 |
| morning:7 (at_plastic) | 45 | 24% | 13% | 33% | 18% | 42% | 22% | 83 | 84 |
| morning:8 (at_plastic) | 51 | 98% | 92% | 100% | 100% | 100% | 98% | 100 | 100 |
| morning:9 (at_plastic) | 50 | 68% | 28% | 96% | 78% | 100% | 100% | 98 | 100 |
| morning:10 (at_metal) | 50 | 26% | 8% | 30% | 10% | 12% | 4% | 68 | 52 |
| morning:11 (at_metal) | 48 | 92% | 75% | 100% | 98% | 100% | 100% | 100 | 100 |
| noon:5 (at_plastic) | 35 | 3% | 0% | 3% | 3% | 9% | 0% | 64 | 75 |
| noon:6 (at_plastic) | 40 | 8% | 0% | 5% | 0% | 40% | 2% | 75 | 92 |
| noon:7 (at_metal) | 46 | 22% | 4% | 24% | 4% | 28% | 4% | 81 | 89 |
| noon:8 (at_plastic) | 46 | 0% | 0% | 0% | 0% | 9% | 0% | 65 | 83 |
| noon:9 (at_plastic) | 42 | 2% | 0% | 2% | 2% | 0% | 0% | 29 | 28 |
| noon:10 (at_plastic) | 41 | 46% | 12% | 56% | 22% | 88% | 66% | 92 | 100 |
| noon:11 (at_plastic) | 39 | 0% | 0% | 0% | 0% | 0% | 0% | 27 | 22 |
| noon:12 (at_plastic) | 37 | 41% | 22% | 65% | 38% | 100% | 95% | 83 | 100 |
| noon:13 (at_plastic) | 41 | 20% | 7% | 39% | 27% | 100% | 100% | 73 | 100 |
| noon:14 (at_plastic) | 36 | 11% | 6% | 25% | 3% | 86% | 69% | 46 | 100 |
| noon:16 (at_plastic) | 30 | 3% | 0% | 0% | 0% | 33% | 10% | 82 | 88 |
| noon:17 (at_metal) | 30 | 7% | 0% | 0% | 0% | 53% | 40% | 69 | 98 |


### per session x class

| group | n | C>p95 | C>p99 | R>p95 | R>p99 | K>p95 | K>p99 | med pct C | med pct K |
|---|---|---|---|---|---|---|---|---|---|
| morning at_metal | 99 | 57% | 39% | 63% | 52% | 54% | 48% | 97 | 99 |
| morning at_plastic | 480 | 69% | 51% | 91% | 79% | 94% | 91% | 99 | 100 |
| noon at_metal | 58 | 17% | 3% | 12% | 3% | 43% | 24% | 74 | 92 |
| noon at_plastic | 425 | 13% | 5% | 19% | 9% | 45% | 32% | 64 | 92 |
| afternoon at_metal | 27 | 37% | 15% | 56% | 41% | 63% | 52% | 84 | 99 |
| afternoon at_plastic | 275 | 40% | 22% | 58% | 37% | 69% | 54% | 91 | 99 |


### per session x class x operator found/missed

| group | n | C>p95 | C>p99 | R>p95 | R>p99 | K>p95 | K>p99 | med pct C | med pct K |
|---|---|---|---|---|---|---|---|---|---|
| morning at_metal found | 68 | 75% | 57% | 82% | 74% | 75% | 68% | 100 | 100 |
| morning at_metal MISSED | 31 | 16% | 0% | 19% | 3% | 6% | 6% | 69 | 47 |
| morning at_plastic found | 467 | 69% | 52% | 91% | 80% | 95% | 92% | 99 | 100 |
| morning at_plastic MISSED | 13 | 62% | 31% | 69% | 69% | 69% | 62% | 99 | 100 |
| noon at_metal found | 58 | 17% | 3% | 12% | 3% | 43% | 24% | 74 | 92 |
| noon at_plastic found | 422 | 14% | 5% | 19% | 9% | 45% | 32% | 64 | 92 |
| noon at_plastic MISSED | 3 | 0% | 0% | 0% | 0% | 33% | 33% | 8 | 20 |
| afternoon at_metal found | 27 | 37% | 15% | 56% | 41% | 63% | 52% | 84 | 99 |
| afternoon at_plastic found | 260 | 42% | 23% | 60% | 38% | 72% | 56% | 92 | 99 |
| afternoon at_plastic MISSED | 15 | 13% | 7% | 33% | 20% | 27% | 13% | 68 | 87 |


### per session x class x half-size

| group | n | C>p95 | C>p99 | R>p95 | R>p99 | K>p95 | K>p99 | med pct C | med pct K |
|---|---|---|---|---|---|---|---|---|---|
| morning at_metal hs <9 | 37 | 49% | 30% | 49% | 43% | 43% | 43% | 93 | 64 |
| morning at_metal hs 9-13 | 40 | 52% | 28% | 62% | 42% | 48% | 42% | 96 | 94 |
| morning at_metal hs >=13 | 22 | 77% | 77% | 86% | 82% | 82% | 68% | 100 | 100 |
| morning at_plastic hs <9 | 148 | 80% | 64% | 85% | 78% | 86% | 82% | 100 | 100 |
| morning at_plastic hs 9-13 | 195 | 71% | 52% | 93% | 76% | 96% | 92% | 99 | 100 |
| morning at_plastic hs >=13 | 137 | 53% | 37% | 94% | 85% | 99% | 99% | 97 | 100 |
| noon at_metal hs <9 | 16 | 12% | 0% | 19% | 0% | 31% | 6% | 66 | 83 |
| noon at_metal hs 9-13 | 23 | 17% | 9% | 13% | 9% | 61% | 35% | 84 | 98 |
| noon at_metal hs >=13 | 19 | 21% | 0% | 5% | 0% | 32% | 26% | 52 | 88 |
| noon at_plastic hs <9 | 119 | 24% | 10% | 26% | 10% | 33% | 25% | 64 | 71 |
| noon at_plastic hs 9-13 | 141 | 13% | 4% | 17% | 6% | 50% | 35% | 72 | 95 |
| noon at_plastic hs >=13 | 165 | 6% | 1% | 16% | 11% | 48% | 34% | 59 | 94 |
| afternoon at_metal hs <9 | 9 | 11% | 0% | 33% | 11% | 22% | 0% | 76 | 69 |
| afternoon at_metal hs 9-13 | 12 | 42% | 8% | 50% | 33% | 75% | 67% | 88 | 100 |
| afternoon at_metal hs >=13 | 6 | 67% | 50% | 100% | 100% | 100% | 100% | 98 | 100 |
| afternoon at_plastic hs <9 | 133 | 47% | 23% | 53% | 30% | 60% | 41% | 94 | 98 |
| afternoon at_plastic hs 9-13 | 62 | 37% | 15% | 55% | 29% | 69% | 55% | 87 | 100 |
| afternoon at_plastic hs >=13 | 80 | 31% | 26% | 70% | 56% | 84% | 75% | 82 | 100 |


### morning:10 by found/missed and half-size

| group | n | C>p95 | C>p99 | R>p95 | R>p99 | K>p95 | K>p99 | med pct C | med pct K |
|---|---|---|---|---|---|---|---|---|---|
| found hs <9 | 6 | 0% | 0% | 0% | 0% | 0% | 0% | 22 | 27 |
| found hs 9-13 | 12 | 42% | 0% | 50% | 8% | 17% | 0% | 93 | 93 |
| found hs >=13 | 5 | 80% | 80% | 100% | 80% | 80% | 40% | 100 | 99 |
| MISSED hs <9 | 14 | 14% | 0% | 14% | 0% | 0% | 0% | 66 | 42 |
| MISSED hs 9-13 | 10 | 20% | 0% | 20% | 0% | 0% | 0% | 66 | 40 |
| MISSED hs >=13 | 3 | 0% | 0% | 0% | 0% | 0% | 0% | 69 | 73 |
| found all | 23 | 39% | 17% | 48% | 22% | 26% | 9% | 68 | 88 |
| MISSED all | 27 | 15% | 0% | 15% | 0% | 0% | 0% | 68 | 42 |


### morning:11 by found/missed and half-size

| group | n | C>p95 | C>p99 | R>p95 | R>p99 | K>p95 | K>p99 | med pct C | med pct K |
|---|---|---|---|---|---|---|---|---|---|
| found hs <9 | 16 | 100% | 69% | 100% | 100% | 100% | 100% | 99 | 100 |
| found hs 9-13 | 15 | 87% | 73% | 100% | 100% | 100% | 100% | 100 | 100 |
| found hs >=13 | 15 | 93% | 93% | 100% | 100% | 100% | 100% | 100 | 100 |
| MISSED hs 9-13 | 2 | 50% | 0% | 100% | 50% | 100% | 100% | 96 | 99 |
| found all | 46 | 93% | 78% | 100% | 100% | 100% | 100% | 100 | 100 |
| MISSED all | 2 | 50% | 0% | 100% | 50% | 100% | 100% | 96 | 99 |

## Files
- /tmp/S2/F/tophat_missed_small.tsv (110 missed boxes hs<8: frame, site, class, hs, op best, op rank, top-hat rank, polarity, scale, value, session, bg dots/frame above value)
- /tmp/S2/F/tophat_small_boxes_all.tsv (all 580 boxes hs<8), /tmp/S2/F/tophat_null_boxes.tsv (300 null boxes)
- /tmp/S2/F/ring_boxes.tsv (1364 AT boxes: C, R, K, null percentiles, found, site, hs), /tmp/S2/F/metal_ring.png
- per-frame dots: /tmp/S2/F/th/<fid>.npz
Notes: OP rank 1 on a missed box means no off-box operator object outscores it, so the miss is due to the threshold. Null centres for Part 2 lie >1.1r+6 px from every box; percentiles are per frame and per r (r rounded to 0.5 px).
## Part 1: top-hat rank of small boxes (hs < 8 px)

TH = top-hat rank: 1 + number of background dots (same scale and polarity, >2 px from every box) with a larger value than the best dot inside the box (+2 px); best over scales 0.3hs<=s<=hs and both polarities. OP = operator rank: 1 + number of operator objects on no box with a higher score than the best operator object on the box (-inf if none). found/MISSED = operator at its threshold, organiser matcher.


### by session x operator found/missed

| group | n | TH r=1 | TH <=3 | TH <=10 | TH <=30 | TH med || OP r=1 | OP <=3 | OP <=10 | OP <=30 | OP med |
|---|---|---|---|---|---|---||---|---|---|---|---|
| morning found | 91 | 1% | 2% | 5% | 11% | 260 || 97% | 100% | 100% | 100% | 1 |
| morning MISSED | 31 | 0% | 0% | 0% | 6% | 380 || 6% | 23% | 55% | 77% | 8 |
| noon found | 197 | 63% | 68% | 81% | 88% | 1 || 99% | 100% | 100% | 100% | 1 |
| noon MISSED | 46 | 15% | 24% | 50% | 67% | 10 || 41% | 65% | 80% | 91% | 2 |
| afternoon found | 182 | 74% | 77% | 84% | 88% | 1 || 92% | 100% | 100% | 100% | 1 |
| afternoon MISSED | 33 | 42% | 45% | 64% | 76% | 4 || 15% | 39% | 61% | 82% | 7 |
| ALL found | 470 | 55% | 59% | 67% | 73% | 1 || 96% | 100% | 100% | 100% | 1 |
| ALL MISSED | 110 | 19% | 24% | 40% | 53% | 24 || 24% | 45% | 67% | 85% | 4 |


### by class x found/missed (all sessions)

| group | n | TH r=1 | TH <=3 | TH <=10 | TH <=30 | TH med || OP r=1 | OP <=3 | OP <=10 | OP <=30 | OP med |
|---|---|---|---|---|---|---||---|---|---|---|---|
| ap_metal found | 56 | 52% | 59% | 70% | 77% | 1 || 98% | 100% | 100% | 100% | 1 |
| ap_metal MISSED | 33 | 21% | 24% | 39% | 58% | 21 || 36% | 61% | 73% | 79% | 2 |
| ap_plastic found | 148 | 60% | 67% | 82% | 88% | 1 || 95% | 100% | 100% | 100% | 1 |
| ap_plastic MISSED | 48 | 12% | 19% | 40% | 52% | 23 || 23% | 44% | 73% | 88% | 4 |
| at_metal found | 29 | 28% | 31% | 45% | 62% | 12 || 100% | 100% | 100% | 100% | 1 |
| at_metal MISSED | 8 | 0% | 0% | 0% | 0% | 325 || 0% | 38% | 50% | 100% | 10 |
| at_plastic found | 237 | 57% | 57% | 61% | 65% | 1 || 95% | 100% | 100% | 100% | 1 |
| at_plastic MISSED | 21 | 38% | 43% | 57% | 67% | 5 || 14% | 29% | 52% | 81% | 10 |


### by session x AP class x found/missed

| group | n | TH r=1 | TH <=3 | TH <=10 | TH <=30 | TH med || OP r=1 | OP <=3 | OP <=10 | OP <=30 | OP med |
|---|---|---|---|---|---|---||---|---|---|---|---|
| morning ap_plastic found | 2 | 0% | 0% | 0% | 0% | 426 || 100% | 100% | 100% | 100% | 1 |
| morning ap_plastic MISSED | 10 | 0% | 0% | 0% | 0% | 1383 || 0% | 0% | 60% | 80% | 8 |
| morning ap_metal found | 2 | 0% | 0% | 0% | 0% | 827 || 100% | 100% | 100% | 100% | 1 |
| morning ap_metal MISSED | 6 | 0% | 0% | 0% | 33% | 108 || 0% | 17% | 50% | 50% | 20 |
| noon ap_plastic found | 96 | 57% | 66% | 85% | 93% | 1 || 98% | 100% | 100% | 100% | 1 |
| noon ap_plastic MISSED | 28 | 14% | 25% | 54% | 68% | 8 || 32% | 57% | 79% | 93% | 2 |
| noon ap_metal found | 30 | 57% | 60% | 67% | 70% | 1 || 100% | 100% | 100% | 100% | 1 |
| noon ap_metal MISSED | 16 | 12% | 12% | 38% | 62% | 20 || 62% | 81% | 88% | 88% | 1 |
| afternoon ap_plastic found | 50 | 68% | 72% | 78% | 82% | 1 || 88% | 100% | 100% | 100% | 1 |
| afternoon ap_plastic MISSED | 10 | 20% | 20% | 40% | 60% | 23 || 20% | 50% | 70% | 80% | 4 |
| afternoon ap_metal found | 24 | 50% | 62% | 79% | 92% | 2 || 96% | 100% | 100% | 100% | 1 |
| afternoon ap_metal MISSED | 11 | 45% | 55% | 64% | 64% | 3 || 18% | 55% | 64% | 82% | 3 |


### NULL: random background boxes of similar sizes (300)

| group | n | TH r=1 | TH <=3 | TH <=10 | TH <=30 | TH med || OP r=1 | OP <=3 | OP <=10 | OP <=30 | OP med |
|---|---|---|---|---|---|---||---|---|---|---|---|
| morning | 105 | 1% | 1% | 2% | 2% | 1184 || 0% | 1% | 3% | 6% | 576 |
| noon | 113 | 0% | 0% | 1% | 3% | 1310 || 0% | 1% | 2% | 3% | 637 |
| afternoon | 82 | 0% | 0% | 1% | 5% | 1568 || 0% | 0% | 1% | 4% | 610 |
| ALL | 300 | 0% | 0% | 1% | 3% | 1374 || 0% | 1% | 2% | 4% | 620 |


### polarity and scale of the best rank, missed small boxes

- W: s=1: 14, s=2: 39, s=3: 18, s=4: 6, s=6: 3
- B: s=1: 0, s=2: 14, s=3: 6, s=4: 7, s=6: 3

### false-alarm cost of a threshold at the median missed small mine

| session | n missed small | median TH rank | => bg dots in own frame above it (median rank-1) | median over missed of mean bg dots/frame above its value (session frames, its pol/scale) | same for operator: median OP rank-1 |
|---|---|---|---|---|---|
| morning | 31 | 380 | 379 | 418 | 7 |
| noon | 46 | 10 | 8 | 580 | 1 |
| afternoon | 33 | 4 | 3 | 494 | 6 |
| ALL | 110 | 24 | 24 | 483 | 4 |

Background dots per frame (all, before any threshold), mean over frames: W1: 17246, W2: 19023, W3: 30352, W4: 32321, W6: 50609, B1: 17601, B2: 19112, B3: 29440, B4: 31263, B6: 48034

Check: small missed boxes found by this script: 110 (AP 81, AT 29); small boxes total 580.
## Part 2: core/rim thermal statistic (AT boxes)

Per box: max over +-6 px centre shifts; compared with the same max at up to 2000 random centres per frame and r (centres farther than 1.1r+6 px from every box). gt95/gt99 = share of boxes above the frame null 95th/99th percentile. Chance level: 5% / 1%.


### per site (>=15 boxes)

| group | n | C>p95 | C>p99 | R>p95 | R>p99 | K>p95 | K>p99 | med pct C | med pct K |
|---|---|---|---|---|---|---|---|---|---|
| afternoon:4 (at_plastic) | 21 | 10% | 10% | 24% | 14% | 14% | 0% | 74 | 54 |
| afternoon:5 (at_plastic) | 17 | 12% | 6% | 53% | 24% | 82% | 65% | 43 | 100 |
| afternoon:6 (at_plastic) | 19 | 42% | 11% | 58% | 26% | 58% | 21% | 93 | 97 |
| afternoon:7 (at_plastic) | 22 | 59% | 36% | 68% | 50% | 95% | 73% | 96 | 100 |
| afternoon:9 (at_plastic) | 28 | 61% | 36% | 82% | 57% | 93% | 89% | 98 | 100 |
| afternoon:10 (at_plastic) | 22 | 41% | 14% | 59% | 32% | 64% | 41% | 91 | 98 |
| afternoon:11 (at_plastic) | 31 | 29% | 6% | 32% | 13% | 39% | 19% | 83 | 94 |
| afternoon:12 (at_plastic) | 30 | 53% | 27% | 60% | 40% | 97% | 80% | 96 | 100 |
| afternoon:13 (at_plastic) | 31 | 65% | 45% | 90% | 77% | 94% | 90% | 98 | 100 |
| afternoon:14 (at_plastic) | 16 | 50% | 38% | 88% | 62% | 88% | 62% | 89 | 100 |
| afternoon:15 (at_metal) | 30 | 23% | 10% | 23% | 20% | 33% | 27% | 78 | 73 |
| morning:0 (at_plastic) | 36 | 47% | 33% | 97% | 86% | 100% | 100% | 85 | 100 |
| morning:1 (at_plastic) | 45 | 47% | 44% | 91% | 76% | 100% | 100% | 94 | 100 |
| morning:2 (at_plastic) | 44 | 64% | 39% | 95% | 77% | 100% | 100% | 97 | 100 |
| morning:3 (at_plastic) | 48 | 94% | 79% | 100% | 94% | 100% | 100% | 100 | 100 |
| morning:4 (at_plastic) | 45 | 78% | 47% | 100% | 78% | 100% | 89% | 99 | 100 |
| morning:5 (at_plastic) | 44 | 70% | 57% | 95% | 82% | 100% | 100% | 100 | 100 |
| morning:6 (at_plastic) | 45 | 96% | 71% | 100% | 98% | 100% | 100% | 100 | 100 |
| morning:7 (at_plastic) | 45 | 24% | 13% | 33% | 18% | 42% | 22% | 83 | 84 |
| morning:8 (at_plastic) | 51 | 98% | 92% | 100% | 100% | 100% | 98% | 100 | 100 |
| morning:9 (at_plastic) | 50 | 68% | 28% | 96% | 78% | 100% | 100% | 98 | 100 |
| morning:10 (at_metal) | 50 | 26% | 8% | 30% | 10% | 12% | 4% | 68 | 52 |
| morning:11 (at_metal) | 48 | 92% | 75% | 100% | 98% | 100% | 100% | 100 | 100 |
| noon:5 (at_plastic) | 35 | 3% | 0% | 3% | 3% | 9% | 0% | 64 | 75 |
| noon:6 (at_plastic) | 40 | 8% | 0% | 5% | 0% | 40% | 2% | 75 | 92 |
| noon:7 (at_metal) | 46 | 22% | 4% | 24% | 4% | 28% | 4% | 81 | 89 |
| noon:8 (at_plastic) | 46 | 0% | 0% | 0% | 0% | 9% | 0% | 65 | 83 |
| noon:9 (at_plastic) | 42 | 2% | 0% | 2% | 2% | 0% | 0% | 29 | 28 |
| noon:10 (at_plastic) | 41 | 46% | 12% | 56% | 22% | 88% | 66% | 92 | 100 |
| noon:11 (at_plastic) | 39 | 0% | 0% | 0% | 0% | 0% | 0% | 27 | 22 |
| noon:12 (at_plastic) | 37 | 41% | 22% | 65% | 38% | 100% | 95% | 83 | 100 |
| noon:13 (at_plastic) | 41 | 20% | 7% | 39% | 27% | 100% | 100% | 73 | 100 |
| noon:14 (at_plastic) | 36 | 11% | 6% | 25% | 3% | 86% | 69% | 46 | 100 |
| noon:16 (at_plastic) | 30 | 3% | 0% | 0% | 0% | 33% | 10% | 82 | 88 |
| noon:17 (at_metal) | 30 | 7% | 0% | 0% | 0% | 53% | 40% | 69 | 98 |


### per session x class

| group | n | C>p95 | C>p99 | R>p95 | R>p99 | K>p95 | K>p99 | med pct C | med pct K |
|---|---|---|---|---|---|---|---|---|---|
| morning at_metal | 99 | 57% | 39% | 63% | 52% | 54% | 48% | 97 | 99 |
| morning at_plastic | 480 | 69% | 51% | 91% | 79% | 94% | 91% | 99 | 100 |
| noon at_metal | 58 | 17% | 3% | 12% | 3% | 43% | 24% | 74 | 92 |
| noon at_plastic | 425 | 13% | 5% | 19% | 9% | 45% | 32% | 64 | 92 |
| afternoon at_metal | 27 | 37% | 15% | 56% | 41% | 63% | 52% | 84 | 99 |
| afternoon at_plastic | 275 | 40% | 22% | 58% | 37% | 69% | 54% | 91 | 99 |


### per session x class x operator found/missed

| group | n | C>p95 | C>p99 | R>p95 | R>p99 | K>p95 | K>p99 | med pct C | med pct K |
|---|---|---|---|---|---|---|---|---|---|
| morning at_metal found | 68 | 75% | 57% | 82% | 74% | 75% | 68% | 100 | 100 |
| morning at_metal MISSED | 31 | 16% | 0% | 19% | 3% | 6% | 6% | 69 | 47 |
| morning at_plastic found | 467 | 69% | 52% | 91% | 80% | 95% | 92% | 99 | 100 |
| morning at_plastic MISSED | 13 | 62% | 31% | 69% | 69% | 69% | 62% | 99 | 100 |
| noon at_metal found | 58 | 17% | 3% | 12% | 3% | 43% | 24% | 74 | 92 |
| noon at_plastic found | 422 | 14% | 5% | 19% | 9% | 45% | 32% | 64 | 92 |
| noon at_plastic MISSED | 3 | 0% | 0% | 0% | 0% | 33% | 33% | 8 | 20 |
| afternoon at_metal found | 27 | 37% | 15% | 56% | 41% | 63% | 52% | 84 | 99 |
| afternoon at_plastic found | 260 | 42% | 23% | 60% | 38% | 72% | 56% | 92 | 99 |
| afternoon at_plastic MISSED | 15 | 13% | 7% | 33% | 20% | 27% | 13% | 68 | 87 |


### per session x class x half-size

| group | n | C>p95 | C>p99 | R>p95 | R>p99 | K>p95 | K>p99 | med pct C | med pct K |
|---|---|---|---|---|---|---|---|---|---|
| morning at_metal hs <9 | 37 | 49% | 30% | 49% | 43% | 43% | 43% | 93 | 64 |
| morning at_metal hs 9-13 | 40 | 52% | 28% | 62% | 42% | 48% | 42% | 96 | 94 |
| morning at_metal hs >=13 | 22 | 77% | 77% | 86% | 82% | 82% | 68% | 100 | 100 |
| morning at_plastic hs <9 | 148 | 80% | 64% | 85% | 78% | 86% | 82% | 100 | 100 |
| morning at_plastic hs 9-13 | 195 | 71% | 52% | 93% | 76% | 96% | 92% | 99 | 100 |
| morning at_plastic hs >=13 | 137 | 53% | 37% | 94% | 85% | 99% | 99% | 97 | 100 |
| noon at_metal hs <9 | 16 | 12% | 0% | 19% | 0% | 31% | 6% | 66 | 83 |
| noon at_metal hs 9-13 | 23 | 17% | 9% | 13% | 9% | 61% | 35% | 84 | 98 |
| noon at_metal hs >=13 | 19 | 21% | 0% | 5% | 0% | 32% | 26% | 52 | 88 |
| noon at_plastic hs <9 | 119 | 24% | 10% | 26% | 10% | 33% | 25% | 64 | 71 |
| noon at_plastic hs 9-13 | 141 | 13% | 4% | 17% | 6% | 50% | 35% | 72 | 95 |
| noon at_plastic hs >=13 | 165 | 6% | 1% | 16% | 11% | 48% | 34% | 59 | 94 |
| afternoon at_metal hs <9 | 9 | 11% | 0% | 33% | 11% | 22% | 0% | 76 | 69 |
| afternoon at_metal hs 9-13 | 12 | 42% | 8% | 50% | 33% | 75% | 67% | 88 | 100 |
| afternoon at_metal hs >=13 | 6 | 67% | 50% | 100% | 100% | 100% | 100% | 98 | 100 |
| afternoon at_plastic hs <9 | 133 | 47% | 23% | 53% | 30% | 60% | 41% | 94 | 98 |
| afternoon at_plastic hs 9-13 | 62 | 37% | 15% | 55% | 29% | 69% | 55% | 87 | 100 |
| afternoon at_plastic hs >=13 | 80 | 31% | 26% | 70% | 56% | 84% | 75% | 82 | 100 |


### morning:10 by found/missed and half-size

| group | n | C>p95 | C>p99 | R>p95 | R>p99 | K>p95 | K>p99 | med pct C | med pct K |
|---|---|---|---|---|---|---|---|---|---|
| found hs <9 | 6 | 0% | 0% | 0% | 0% | 0% | 0% | 22 | 27 |
| found hs 9-13 | 12 | 42% | 0% | 50% | 8% | 17% | 0% | 93 | 93 |
| found hs >=13 | 5 | 80% | 80% | 100% | 80% | 80% | 40% | 100 | 99 |
| MISSED hs <9 | 14 | 14% | 0% | 14% | 0% | 0% | 0% | 66 | 42 |
| MISSED hs 9-13 | 10 | 20% | 0% | 20% | 0% | 0% | 0% | 66 | 40 |
| MISSED hs >=13 | 3 | 0% | 0% | 0% | 0% | 0% | 0% | 69 | 73 |
| found all | 23 | 39% | 17% | 48% | 22% | 26% | 9% | 68 | 88 |
| MISSED all | 27 | 15% | 0% | 15% | 0% | 0% | 0% | 68 | 42 |


### morning:11 by found/missed and half-size

| group | n | C>p95 | C>p99 | R>p95 | R>p99 | K>p95 | K>p99 | med pct C | med pct K |
|---|---|---|---|---|---|---|---|---|---|
| found hs <9 | 16 | 100% | 69% | 100% | 100% | 100% | 100% | 99 | 100 |
| found hs 9-13 | 15 | 87% | 73% | 100% | 100% | 100% | 100% | 100 | 100 |
| found hs >=13 | 15 | 93% | 93% | 100% | 100% | 100% | 100% | 100 | 100 |
| MISSED hs 9-13 | 2 | 50% | 0% | 100% | 50% | 100% | 100% | 96 | 99 |
| found all | 46 | 93% | 78% | 100% | 100% | 100% | 100% | 100 | 100 |
| MISSED all | 2 | 50% | 0% | 100% | 50% | 100% | 100% | 96 | 99 |
