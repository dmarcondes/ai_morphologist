# r2: painted strokes recurring at the same detector position in different women

Script: reviews/S_scripts/r2_paint_recur.py. Tolerance 4 px on the centroid; partner = a stroke of another woman in an image of the same pixel size and shape (any view, any exam). Control = the same test with the partner displaced by 50 px along the rows; each control uses two displacements, so it over-states chance about twofold.

All painted strokes: 1330.

| pixel mm, rows, cols | images with paint | strokes | recur same position | recur mirrored column | control |
|---|---|---|---|---|---|
| 0.065238, 4096, 3328 | 29 | 338 | 87 | 0 | 4 |
| 0.07, 3328, 2560 | 4 | 46 | 0 | 0 | 0 |
| 0.07, 4084, 3328 | 2 | 43 | 0 | 0 | 0 |
| 0.07, 4096, 3328 | 87 | 903 | 10 | 14 | 14 |

## Images with at least two recurring strokes

| image | strokes | recurring | of these in a target region | area of recurring strokes mm2 (median, max) | columns (min-max) | recur also in |
|---|---|---|---|---|---|---|
| w11 CC prior | 19 | 11 | 0 | 0.01, 0.08 | 220-256 | w14_CC_prior w14_CC_recent w14_MLO_prior w14_MLO_recent |
| w11 CC recent | 17 | 8 | 0 | 0.03, 0.10 | 219-259 | w14_CC_prior w14_CC_recent w14_MLO_prior w14_MLO_recent |
| w11 MLO prior | 24 | 17 | 0 | 0.01, 0.15 | 218-254 | w14_CC_prior w14_CC_recent w14_MLO_prior w14_MLO_recent |
| w11 MLO recent | 15 | 8 | 0 | 0.01, 0.14 | 222-258 | w14_CC_prior w14_CC_recent w14_MLO_prior w14_MLO_recent |
| w14 CC prior | 21 | 11 | 0 | 0.03, 0.14 | 221-253 | w11_CC_prior w11_CC_recent w11_MLO_prior w11_MLO_recent |
| w14 CC recent | 21 | 10 | 0 | 0.01, 0.20 | 222-258 | w07_MLO_prior w11_CC_prior w11_CC_recent w11_MLO_prior w11_MLO_recent |
| w14 MLO prior | 28 | 12 | 0 | 0.02, 0.19 | 221-254 | w07_MLO_prior w11_CC_prior w11_CC_recent w11_MLO_prior w11_MLO_recent |
| w14 MLO recent | 26 | 9 | 1 | 0.02, 0.11 | 222-257 | w11_CC_prior w11_CC_recent w11_MLO_prior w11_MLO_recent |
| w25 MLO recent | 90 | 2 | 2 | 0.08, 0.13 | 893-945 | w23_MLO_recent w28_MLO_recent |

Recurring strokes in these images: 88, of which in a target region: 3.

## Recurring strokes inside target regions (all images)

- w02 MLO recent (1966, 491) area 0.37 mm2; partners w21_MLO_recent
- w08 CC recent (2814, 1207) area 0.03 mm2; partners w25_MLO_prior
- w14 MLO recent (2677, 222) area 0.02 mm2; partners w11_CC_prior w11_MLO_prior w11_MLO_recent
- w21 MLO recent (1968, 490) area 0.02 mm2; partners w02_MLO_recent
- w25 MLO recent (2225, 893) area 0.13 mm2; partners w28_MLO_recent
- w25 MLO recent (2573, 945) area 0.03 mm2; partners w23_MLO_recent
- w28 MLO recent (2225, 890) area 0.42 mm2; partners w25_MLO_recent
