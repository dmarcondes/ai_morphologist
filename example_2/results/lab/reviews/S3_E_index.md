# S3_E: errors of organiser round_3 (contact sheets)

Totals reproduced: missAP 90, missAT 61, FA 142; per-frame counts equal to `organiser_runs/round_3/errors_by_frame.csv` in 217/217 frames.

Table: `reviews/S3_errors.tsv` (column idx = tile number). Sheets in `/tmp/S3/E/` (regenerate with `python3 reviews/S3_E_sheets.py`). Tile: RGB on top (red corner ticks = missed box; magenta side ticks = FA), LWIR below (white box found, red box missed, green cross matched answer, magenta cross unmatched answer, cyan circle layout site with no box). Label: idx fid site / class half-size AT / best_in_box score, displaced answer (score@distance), bd = distance to border.

## Sheets

| sheet | idx | sites |
|---|---|---|
| miss_morning_01.png | 1–12 | morning:2, morning:6, morning:7, morning:8, morning:9, morning:10 |
| miss_morning_02.png | 13–24 | morning:10 |
| miss_morning_03.png | 25–36 | morning:10 |
| miss_morning_04.png | 37–48 | morning:10, morning:11, morning:12 |
| miss_morning_05.png | 49–60 | morning:12, morning:16, morning:18, slip, none |
| miss_morning_06.png | 61–61 | none |
| miss_noon_01.png | 62–73 | noon:0, noon:1 |
| miss_noon_02.png | 74–85 | noon:1, noon:2 |
| miss_noon_03.png | 86–97 | noon:3, noon:4, noon:9, noon:13, noon:15 |
| miss_noon_04.png | 98–109 | noon:15, noon:18, noon:20 |
| miss_noon_05.png | 110–113 | noon:20, none |
| miss_afternoon_01.png | 114–125 | afternoon:0, afternoon:1, afternoon:2, afternoon:3, afternoon:8, afternoon:9, afternoon:10 |
| miss_afternoon_02.png | 126–137 | afternoon:11, afternoon:13, afternoon:14, afternoon:15, afternoon:19, afternoon:20 |
| miss_afternoon_03.png | 138–149 | none |
| miss_afternoon_04.png | 150–151 | none |
| fa_morning_01.png | 152–163 | morning:5, morning:6, morning:9, morning:16 |
| fa_morning_02.png | 164–175 | morning:16 |
| fa_morning_03.png | 176–187 | morning:18, morning:21, morning:22, morning:90 |
| fa_morning_04.png | 188–199 | morning:90, morning:91, (near morning:0), (near morning:1), (near morning:2) |
| fa_morning_05.png | 200–211 | (near morning:2), (near morning:4), (near morning:7), (near morning:12), (near morning:18), (near morning:21) |
| fa_morning_06.png | 212–215 | (near morning:21), (near morning:22), unregistered |
| fa_noon_01.png | 216–227 | noon:15, noon:20, (near noon:0) |
| fa_noon_02.png | 228–239 | (near noon:0), (near noon:5), (near noon:14), (near noon:17) |
| fa_noon_03.png | 240–244 | (near noon:17), (near noon:18) |
| fa_afternoon_01.png | 245–256 | afternoon:2, afternoon:3, afternoon:5, afternoon:8, afternoon:16 |
| fa_afternoon_02.png | 257–268 | afternoon:16, afternoon:17, afternoon:20, (near afternoon:0), (near afternoon:1), (near afternoon:3) |
| fa_afternoon_03.png | 269–280 | (near afternoon:4), (near afternoon:5), (near afternoon:9), (near afternoon:10), (near afternoon:11), (near afternoon:12), (near afternoon:13) |
| fa_afternoon_04.png | 281–292 | (near afternoon:16), (near afternoon:17), (near afternoon:18), unregistered |
| fa_afternoon_05.png | 293–293 | unregistered |

## Misses by session × site (missed / boxes of that site in the session)

**morning** (61 missed): morning:10 28/50, morning:12 10/15, morning:6 4/45, none 4/23, morning:9 3/52, morning:18 3/9, slip 3/3, morning:11 2/48, morning:2 1/47, morning:7 1/45, morning:8 1/52, morning:16 1/4

**noon** (52 missed): noon:1 15/39, noon:15 14/27, noon:2 5/30, noon:0 4/27, noon:3 3/39, none 3/30, noon:4 2/39, noon:18 2/2, noon:20 2/2, noon:9 1/42, noon:13 1/41

**afternoon** (38 missed): none 14/38, afternoon:14 3/29, afternoon:20 3/7, afternoon:2 2/20, afternoon:3 2/14, afternoon:8 2/14, afternoon:9 2/28, afternoon:10 2/22, afternoon:11 2/31, afternoon:13 2/31, afternoon:0 1/13, afternoon:1 1/11, afternoon:15 1/32, afternoon:19 1/1

## Misses by box half-size and class

| half-size | ap_metal | ap_plastic | at_metal | at_plastic | all |
|---|---|---|---|---|---|
| <3 | 1 | 2 | 0 | 0 | 3 |
| 3–4 | 6 | 12 | 0 | 1 | 19 |
| 4–6 | 9 | 17 | 1 | 10 | 37 |
| 6–10 | 17 | 20 | 21 | 11 | 69 |
| >10 | 5 | 1 | 10 | 7 | 23 |

(bins are [a, b) in px, half of the larger side)

## FAs by session × classification

| session | unboxed_site | boxed_site | no_site | unregistered | all |
|---|---|---|---|---|---|
| morning | 43 | 0 | 19 | 2 | 64 |
| noon | 8 | 0 | 21 | 0 | 29 |
| afternoon | 21 | 0 | 26 | 2 | 49 |
| all | 72 | 0 | 66 | 4 | 142 |

unboxed_site by site: morning:5 at_plastic (5), morning:6 at_plastic (1), morning:9 at_plastic (1), morning:16 ap_metal (17), morning:18 ap_metal (6), morning:21 ap_metal (3), morning:22 ap_metal (2), morning:90 unknown (4), morning:91 unknown (4), noon:15 ap_metal (1), noon:20 ap_metal (7), afternoon:2 ap_plastic (1), afternoon:3 at_plastic (2), afternoon:5 at_plastic (1), afternoon:8 ap_metal (1), afternoon:16 ap_metal (12), afternoon:17 ap_plastic (2), afternoon:20 ap_metal (2)

## FAs within 12 px of the border: 11 of 142

#152 f0043 (1 px, unboxed_site), #189 f0035 (11 px, unboxed_site), #196 f0040 (0 px, no_site), #201 f0042 (0 px, no_site), #211 f0031 (4 px, no_site), #214 f0009 (5 px, unregistered), #241 f0142 (6 px, no_site), #245 f0183 (7 px, unboxed_site), #247 f0190 (9 px, unboxed_site), #278 f0202 (3 px, no_site), #293 f0217 (2 px, unregistered)
