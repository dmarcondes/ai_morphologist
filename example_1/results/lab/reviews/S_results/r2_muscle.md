# Round 2: MLO contact sheets for pectoral-muscle review

Script: reviews/S_scripts/r2_muscle_sheets.py. Figures: reviews/S_fig/r2/muscle/sheet_NN.png (3 women per sheet, recent then prior, panel index 1-6 left to right) and clean_<w>_MLO_<rnd>.png (no overlays, 900 px high, same crop).

Panel image height 620 px (+16 px title bar), gap 4 px. Images not flipped or rotated. Columns cropped only on the side opposite the chest wall (chest-side edge kept; ~3 mm margin beyond the breast). Display window: percentiles (0.5, 99.9) of the foreground (breast + muscle, background excluded), linear (gamma 1.0). Downsampling: integer block mean (factor f) then box resampling to the panel height; "scale" = full-res px per display px.

Overlays: open circle r=4 display px at each painted stroke centroid (mc_mask 8-connected component): CYAN = centroid outside every target region, ORANGE = inside; GREEN = target region outline; RED = operator answered region (score >= region_threshold) outline. Title "<w> MLO <rnd>  strokes: n_out / n_in". Stroke positions: r2_muscle_strokes.csv (panel_x/panel_y within the panel image, excluding the title bar; sheet_x/sheet_y on the sheet).

No muscle segmentation and no judgement of what lies over the muscle was attempted.

| woman | rnd | shape (rows x cols) | pixel mm | sheet scale | block f | clean scale | chest side | cols kept | strokes out | strokes in | targets | answered regions | sheet | panel |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| w01 | recent | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | right | 1861-3328 | 0 | 3 | 1 | 0 | sheet_01.png | 1 |
| w01 | prior | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | right | 1845-3328 | 0 | 0 | 0 | 0 | sheet_01.png | 2 |
| w02 | recent | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | left | 0-1139 | 0 | 5 | 1 | 2 | sheet_01.png | 3 |
| w02 | prior | 3328x2560 | 0.07 | 5.368 | 5 | 3.698 | left | 0-1283 | 0 | 0 | 0 | 0 | sheet_01.png | 4 |
| w03 | recent | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | left | 0-1811 | 1 | 3 | 1 | 0 | sheet_01.png | 5 |
| w03 | prior | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | left | 0-1707 | 1 | 0 | 0 | 1 | sheet_01.png | 6 |
| w04 | recent | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | right | 1373-3328 | 0 | 0 | 0 | 0 | sheet_02.png | 1 |
| w04 | prior | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | right | 1357-3328 | 0 | 0 | 0 | 0 | sheet_02.png | 2 |
| w05 | recent | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | left | 0-2003 | 0 | 0 | 0 | 0 | sheet_02.png | 3 |
| w05 | prior | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | left | 0-1939 | 1 | 0 | 0 | 0 | sheet_02.png | 4 |
| w06 | recent | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | right | 1021-3328 | 0 | 0 | 0 | 0 | sheet_02.png | 5 |
| w06 | prior | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | right | 885-3328 | 0 | 0 | 0 | 0 | sheet_02.png | 6 |
| w07 | recent | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | left | 0-1507 | 3 | 6 | 1 | 1 | sheet_03.png | 1 |
| w07 | prior | 4096x3328 | 0.065238 | 6.606 | 6 | 4.551 | left | 0-1475 | 4 | 0 | 0 | 0 | sheet_03.png | 2 |
| w08 | recent | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | left | 0-2875 | 3 | 2 | 1 | 1 | sheet_03.png | 3 |
| w08 | prior | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | left | 0-2883 | 3 | 0 | 0 | 0 | sheet_03.png | 4 |
| w09 | recent | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | left | 0-1979 | 0 | 2 | 1 | 1 | sheet_03.png | 5 |
| w09 | prior | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | left | 0-1923 | 3 | 0 | 0 | 1 | sheet_03.png | 6 |
| w10 | recent | 4096x3328 | 0.065238 | 6.606 | 6 | 4.551 | right | 941-3328 | 3 | 0 | 0 | 0 | sheet_04.png | 1 |
| w10 | prior | 4096x3328 | 0.065238 | 6.606 | 6 | 4.551 | right | 949-3328 | 6 | 0 | 0 | 0 | sheet_04.png | 2 |
| w11 | recent | 4096x3328 | 0.065238 | 6.606 | 6 | 4.551 | left | 0-1579 | 12 | 3 | 1 | 0 | sheet_04.png | 3 |
| w11 | prior | 4096x3328 | 0.065238 | 6.606 | 6 | 4.551 | left | 0-1675 | 24 | 0 | 0 | 0 | sheet_04.png | 4 |
| w12 | recent | 4096x3328 | 0.065238 | 6.606 | 6 | 4.551 | right | 1541-3328 | 22 | 0 | 0 | 1 | sheet_04.png | 5 |
| w12 | prior | 4096x3328 | 0.065238 | 6.606 | 6 | 4.551 | right | 1621-3328 | 7 | 0 | 0 | 0 | sheet_04.png | 6 |
| w13 | recent | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | left | 0-1363 | 0 | 0 | 0 | 0 | sheet_05.png | 1 |
| w13 | prior | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | left | 0-1347 | 0 | 0 | 0 | 0 | sheet_05.png | 2 |
| w14 | recent | 4096x3328 | 0.065238 | 6.606 | 6 | 4.551 | left | 0-1635 | 19 | 7 | 1 | 2 | sheet_05.png | 3 |
| w14 | prior | 4096x3328 | 0.065238 | 6.606 | 6 | 4.551 | left | 0-1723 | 28 | 0 | 0 | 2 | sheet_05.png | 4 |
| w15 | recent | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | right | 1525-3328 | 13 | 21 | 1 | 1 | sheet_05.png | 5 |
| w15 | prior | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | right | 1429-3328 | 30 | 0 | 0 | 1 | sheet_05.png | 6 |
| w16 | recent | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | right | 1405-3328 | 1 | 0 | 0 | 0 | sheet_06.png | 1 |
| w16 | prior | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | right | 1589-3328 | 1 | 0 | 0 | 0 | sheet_06.png | 2 |
| w17 | recent | 4096x3328 | 0.065238 | 6.606 | 6 | 4.551 | right | 1141-3328 | 3 | 6 | 1 | 2 | sheet_06.png | 3 |
| w17 | prior | 4096x3328 | 0.065238 | 6.606 | 6 | 4.551 | right | 1005-3328 | 4 | 0 | 0 | 0 | sheet_06.png | 4 |
| w18 | recent | 3328x2560 | 0.07 | 5.368 | 5 | 3.698 | right | 1165-2560 | 18 | 3 | 1 | 1 | sheet_06.png | 5 |
| w18 | prior | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | right | 1957-3328 | 15 | 0 | 0 | 0 | sheet_06.png | 6 |
| w19 | recent | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | right | 2237-3328 | 2 | 7 | 1 | 1 | sheet_07.png | 1 |
| w19 | prior | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | right | 2125-3328 | 4 | 0 | 0 | 0 | sheet_07.png | 2 |
| w20 | recent | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | right | 1077-3328 | 0 | 0 | 0 | 0 | sheet_07.png | 3 |
| w20 | prior | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | right | 1125-3328 | 2 | 0 | 0 | 0 | sheet_07.png | 4 |
| w21 | recent | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | left | 0-1859 | 39 | 32 | 1 | 1 | sheet_07.png | 5 |
| w21 | prior | 4084x3328 | 0.07 | 6.587 | 6 | 4.538 | left | 0-2443 | 19 | 0 | 0 | 1 | sheet_07.png | 6 |
| w22 | recent | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | left | 0-1923 | 1 | 0 | 0 | 0 | sheet_08.png | 1 |
| w22 | prior | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | left | 0-1787 | 1 | 0 | 0 | 0 | sheet_08.png | 2 |
| w23 | recent | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | right | 677-3328 | 6 | 11 | 1 | 2 | sheet_08.png | 3 |
| w23 | prior | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | right | 733-3328 | 1 | 0 | 0 | 1 | sheet_08.png | 4 |
| w24 | recent | 4096x3328 | 0.065238 | 6.606 | 6 | 4.551 | right | 1429-3328 | 1 | 0 | 0 | 0 | sheet_08.png | 5 |
| w24 | prior | 4096x3328 | 0.065238 | 6.606 | 6 | 4.551 | right | 1413-3328 | 5 | 0 | 0 | 0 | sheet_08.png | 6 |
| w25 | recent | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | left | 0-2059 | 16 | 74 | 2 | 3 | sheet_09.png | 1 |
| w25 | prior | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | left | 0-2091 | 23 | 0 | 0 | 1 | sheet_09.png | 2 |
| w26 | recent | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | left | 0-2283 | 2 | 0 | 0 | 0 | sheet_09.png | 3 |
| w26 | prior | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | left | 0-2307 | 2 | 0 | 0 | 0 | sheet_09.png | 4 |
| w27 | recent | 3328x2560 | 0.07 | 5.368 | 5 | 3.698 | right | 1077-2560 | 4 | 3 | 1 | 1 | sheet_09.png | 5 |
| w27 | prior | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | right | 1829-3328 | 4 | 0 | 0 | 0 | sheet_09.png | 6 |
| w28 | recent | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | left | 0-2075 | 4 | 3 | 1 | 1 | sheet_10.png | 1 |
| w28 | prior | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | left | 0-2227 | 4 | 0 | 0 | 0 | sheet_10.png | 2 |
| w29 | recent | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | right | 1197-3328 | 0 | 0 | 0 | 0 | sheet_10.png | 3 |
| w29 | prior | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | right | 1309-3328 | 0 | 0 | 0 | 0 | sheet_10.png | 4 |
| w30 | recent | 4096x3328 | 0.065238 | 6.606 | 6 | 4.551 | left | 0-1691 | 0 | 0 | 0 | 0 | sheet_10.png | 5 |
| w30 | prior | 4096x3328 | 0.065238 | 6.606 | 6 | 4.551 | left | 0-1675 | 14 | 0 | 0 | 1 | sheet_10.png | 6 |
| w31 | recent | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | right | 1749-3328 | 0 | 3 | 1 | 1 | sheet_11.png | 1 |
| w31 | prior | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | right | 1773-3328 | 0 | 0 | 0 | 1 | sheet_11.png | 2 |
| w32 | recent | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | right | 1829-3328 | 0 | 0 | 0 | 0 | sheet_11.png | 3 |
| w32 | prior | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | right | 1797-3328 | 0 | 0 | 0 | 0 | sheet_11.png | 4 |
| w33 | recent | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | right | 1437-3328 | 5 | 0 | 0 | 0 | sheet_11.png | 5 |
| w33 | prior | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | right | 1461-3328 | 5 | 0 | 0 | 0 | sheet_11.png | 6 |
| w34 | recent | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | right | 1053-3328 | 4 | 3 | 1 | 1 | sheet_12.png | 1 |
| w34 | prior | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | right | 957-3328 | 3 | 0 | 0 | 0 | sheet_12.png | 2 |
| w35 | recent | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | right | 1381-3328 | 15 | 0 | 0 | 0 | sheet_12.png | 3 |
| w35 | prior | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | right | 1525-3328 | 9 | 0 | 0 | 0 | sheet_12.png | 4 |
| w36 | recent | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | left | 0-1379 | 2 | 0 | 0 | 0 | sheet_12.png | 5 |
| w36 | prior | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | left | 0-1347 | 4 | 0 | 0 | 1 | sheet_12.png | 6 |
| w37 | recent | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | right | 0-3328 | 1 | 0 | 0 | 0 | sheet_13.png | 1 |
| w37 | prior | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | right | 69-3328 | 2 | 0 | 0 | 0 | sheet_13.png | 2 |
| w38 | recent | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | right | 1765-3328 | 9 | 0 | 0 | 0 | sheet_13.png | 3 |
| w38 | prior | 4096x3328 | 0.07 | 6.606 | 6 | 4.551 | right | 1757-3328 | 8 | 0 | 0 | 0 | sheet_13.png | 4 |

## Missing images

None (all 76 MLO images present).

## Problems

- none recorded by the script
