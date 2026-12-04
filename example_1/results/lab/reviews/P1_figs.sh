#!/bin/bash
# Reviewer P, round 1: regenerates every figure cited in reports/REVIEW_P_1.md into /tmp/rp/fig/.
# Run from the lab's root: bash reviews/P1_figs.sh
# Overlay of P1_panels.py: red = paint, yellow = target outline, green = answer regions of the organiser's run,
# cyan = the operator's calcifications at or above its threshold; ":raw" = no overlay. Panels are w:image:cy:cx:half(px).
F=/tmp/rp/fig; mkdir -p $F; P="python3 reviews/P1_panels.py"
$P $F/w18_body.png "w18: the 4 mm body of the target (recent) and its place in the prior, aligned on the stable bodies" \
  w18:CC_recent:1438:2048:220 w18:CC_prior:1672:2874:220 w18:MLO_recent:1980:2207:220 w18:MLO_prior:2050:3010:260 \
  w18:CC_recent:1438:2048:220:raw w18:CC_prior:1672:2874:220:raw w18:MLO_recent:1980:2207:220:raw w18:MLO_prior:2050:3010:260:raw
$P $F/grow_w09_w15.png "grown: w09 CC target (missed) recent | prior; w15 CC target recent | prior" \
  w09:CC_recent:900:191:110 w09:CC_prior:1086:280:110 w15:CC_recent:1420:2475:150 w15:CC_prior:1471:2298:150
$P $F/same_w38_w18.png "false regions, recent | prior: w38 CC (false woman); w18 MLO" \
  w38:CC_recent:1859:2891:120 w38:CC_prior:1975:2760:120 w18:MLO_recent:1597:2055:120 w18:MLO_prior:1680:2869:120
$P $F/same_w21_w12_w31.png "false regions, recent | prior: w21 MLO; w12 CC (false woman); w31 MLO" \
  w21:MLO_recent:3062:1313:70 w21:MLO_prior:3030:1293:70 w12:CC_recent:3320:2846:150 w12:CC_prior:3215:2745:150 \
  w31:MLO_recent:668:2477:100 w31:MLO_prior:918:2822:100
$P $F/w28_line.png "w28 CC false region: beads along one line (recent), and the prior around the same place" \
  w28:CC_recent:2186:160:160 w28:CC_recent:2186:160:160:raw w28:CC_prior:2150:160:160:raw w28:CC_prior:2150:300:300:raw
$P $F/miss_w03_w11.png "misses w03 MLO and w11 MLO, each beside the same woman's other view (found)" \
  w03:MLO_recent:1826:1086:150 w03:CC_recent:1227:277:150 w11:MLO_recent:2002:971:110 w11:CC_recent:2509:829:110
$P $F/tex_w10_w02.png "texture false regions, recent | prior: w10 MLO (false woman); w02 MLO" \
  w10:MLO_recent:714:2451:200 w10:MLO_prior:734:2540:300 w02:MLO_recent:406:485:160 w02:MLO_prior:317:708:300
$P $F/w10_fold.png "w10 MLO false region: where it is in the breast" w10:MLO_recent:714:2451:700 w10:MLO_recent:2048:1664:2100
$P $F/wide_false.png "false regions seen from afar (half-width 49 mm)" \
  w02:MLO_recent:406:485:700 w09:CC_recent:1807:1469:700 w17:MLO_recent:2994:1627:700 w34:CC_recent:2877:1635:700 \
  w28:CC_recent:2186:100:700 w14:MLO_recent:2386:1298:700 w23:MLO_recent:2596:940:700 w12:CC_recent:3320:2846:700
$P $F/forms.png "forms: w23 MLO false (rods) | w23 MLO target | w15 CC target | w19 MLO target || w14 MLO false | w28 CC false | w12 CC false | w21 MLO false" \
  w23:MLO_recent:2596:940:150 w23:MLO_recent:1825:2131:150 w15:CC_recent:1430:2470:90 w19:MLO_recent:1338:2942:110 \
  w14:MLO_recent:2386:1298:150 w28:CC_recent:2186:160:160 w12:CC_recent:3320:2846:110 w21:MLO_recent:3062:1313:50
$P $F/w34_three.png "w34: the three false regions of CC, the MLO target, and the priors" \
  w34:CC_recent:1768:1646:110 w34:CC_recent:2069:1566:110 w34:CC_recent:2877:1635:200 w34:MLO_recent:2919:1594:110 \
  w34:CC_prior:1716:1468:110 w34:CC_prior:2020:1389:160 w34:CC_prior:2828:1458:260 w34:MLO_prior:2919:1594:300
