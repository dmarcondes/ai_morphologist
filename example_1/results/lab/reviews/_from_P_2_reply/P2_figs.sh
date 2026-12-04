#!/bin/bash
# Reviewer P, round 2: regenerates every figure and table cited in reports/REVIEW_P_2.md into /tmp/p2 (the lab is read-only for me, so
# no figure is stored in it). Run from the lab root: bash reviews/P2_figs.sh [all]
# Without "all" only the quick ones are made (crops, overviews, tables: a few minutes); "all" also runs the four long measurements.
set -e
export PYTHONDONTWRITEBYTECODE=1
mkdir -p /tmp/p2
P="python -B"

# --- crops: left the image, right the same with paint (red), target outline (yellow), operator region (green), operator marks (cyan)
c() { $P reviews/P2_crop.py "$@"; }

# --- "reply": only what reports/REVIEW_P_2_reply1.md cites (about a minute)
if [ "$1" = "reply" ]; then
  # groups the time rules dismissed rightly, then and now: w30 CC (three unchanged specks), w38 (one ring calcification, both views)
  c w30 CC_recent  1345  845 110 /tmp/p2/R_w30_CC_recent.png 2
  c w30 CC_prior   1460  852 110 /tmp/p2/R_w30_CC_prior.png 2
  c w38 CC_recent  1850 2889  90 /tmp/p2/R_w38_CC_recent.png 2
  c w38 CC_prior   1981 2761  90 /tmp/p2/R_w38_CC_prior.png 2
  c w38 MLO_recent 2301 2671  90 /tmp/p2/R_w38_MLO_recent.png 2
  $P reviews/P2_reply_dismissed.py    > /tmp/p2/reply_dismissed.txt 2>/tmp/p2/reply_dismissed.err    # my amount at the right dismissals
  $P reviews/P2_reply_height_rank.py  > /tmp/p2/reply_height_rank.txt 2>/dev/null   # height of large target strokes against like strokes
  $P reviews/P2_reply_new_promoted.py > /tmp/p2/reply_new_promoted.txt              # members called new against members promoted
  exit 0
fi
# the five missed targets and their found partners
c w01 MLO_recent 1447 2738 110 /tmp/p2/w01_MLO_T.png 1.5
c w01 CC_recent  2135 2956 110 /tmp/p2/w01_CC_T.png 1.5
c w08 CC_recent  2801 1233 110 /tmp/p2/w08_CC_T.png 1.5
c w09 CC_recent   888  233 130 /tmp/p2/w09_CC_T.png 1.5
c w03 MLO_recent 1826 1086 130 /tmp/p2/w03_MLO_T.png 1.5
c w03 CC_recent  1223  296 130 /tmp/p2/w03_CC_T.png 1.5
c w11 MLO_recent 2024  972 130 /tmp/p2/w11_MLO_T.png 1.5
# the false regions
c w12 CC_recent  3320 2846 160 /tmp/p2/F_w12_CC_recent_3320.png 1.5
c w12 CC_recent  1332 2607 160 /tmp/p2/F_w12_CC_recent_1332.png 1.5
c w12 MLO_recent 2566 2646 160 /tmp/p2/F_w12_MLO_recent_2566.png 1.5
c w28 CC_recent  2184  128 200 /tmp/p2/F_w28_CC_recent_2184.png 1.5
c w23 CC_recent  2466 1165 200 /tmp/p2/F_w23_CC_recent_2466.png 1.5
c w23 MLO_recent 2616  951 200 /tmp/p2/F_w23_MLO_recent_2616.png 1.5
c w23 CC_recent  1987 1229 120 /tmp/p2/F_w23_CC_recent_1987.png 1.5
c w13 CC_recent  3089   56 160 /tmp/p2/F_w13_CC_recent_3089.png 1.5
c w02 MLO_recent  225  481 160 /tmp/p2/F_w02_MLO_recent_225.png 1.5
c w17 MLO_recent 1501 1854 160 /tmp/p2/F_w17_MLO_recent_1501.png 1.5
c w09 CC_recent  1812 1464 160 /tmp/p2/F_w09_CC_recent_1812.png 1.5
c w14 MLO_recent 2759 1058 130 /tmp/p2/F_w14_MLO_recent_2759.png 1.5
c w34 CC_recent  2069 1566 130 /tmp/p2/F_w34_CC_recent_2069.png 1.5
c w34 CC_recent  1767 1648 130 /tmp/p2/F_w34_CC_recent_1767.png 1.5
c w25 MLO_recent 2599 1100 260 /tmp/p2/F_w25_MLO_recent_2599.png 1.5
# w08 CC then and now, wide
c w08 CC_recent  2801 1233 330 /tmp/p2/W_w08_CC_recent.png 1
c w08 CC_prior   2644 1156 330 /tmp/p2/W_w08_CC_prior.png 1
# a group the registered rule dismissed rightly: w25 CC, recent and its place in the prior (found through the large oval body)
c w25 CC_recent  2100 1234 120 /tmp/p2/D_w25_CC_recent.png 2
c w25 CC_recent  2100 1234 400 /tmp/p2/D_w25_CC_recent_wide.png 1
c w25 CC_prior   2190 1185 400 /tmp/p2/D_w25_CC_prior_wide2.png 1

# --- whole-image overviews of both recent views (targets, paint, answered regions, nipple, distances from the nipple)
$P reviews/P2_whole.py w03 /tmp/p2/whole_w03.png
$P reviews/P2_whole.py w34 /tmp/p2/whole_w34.png

# --- tables
$P reviews/P2_table.py     > /tmp/p2/table.txt      # every answered region and every target, recent images
$P reviews/P2_members.py   > /tmp/p2/members.txt    # marks of every answered region ("promoted" = upper bound, see the script's head)
$P reviews/P2_then_now.py  > /tmp/p2/then_now.txt   # marks and paint, then and now, at clusters matched by eye
$P reviews/P2_height.py    > /tmp/p2/height.txt 2>/dev/null     # attenuation height for size, target strokes vs other paint
$P reviews/P2_lobes.py 0.5 > /tmp/p2/lobes.txt 2>/dev/null      # form of the large strokes (drawing)
$P reviews/P2_lobes_img.py 0.5 > /tmp/p2/lobes_img.txt 2>/dev/null  # grey-level maxima inside the large strokes (image)

[ "$1" = "all" ] || exit 0
# --- long measurements (each writes its own RESULT.md; see the head of each script for what it does)
$P reviews/P2_u1_false.py                                    # /tmp/p2/u1_false.txt  (about 3 min)
for s in reviews/P2_noise_AB.py reviews/P2_noise_C.py reviews/P2_noise_Ctab.py reviews/P2_noise_D.py; do $P $s; done   # /tmp/p2/noise/
$P reviews/P2_axis_prep.py && $P reviews/P2_axis_analyse.py && $P reviews/P2_axis_report.py                        # /tmp/p2/axis/
$P reviews/P2_time_match.py && $P reviews/P2_time_report.py                                                        # /tmp/p2/time/
$P reviews/P2_mass_run.py && $P reviews/P2_mass_th.py && $P reviews/P2_mass_stats.py && $P reviews/P2_mass_sheet.py  # /tmp/p2/mass/
$P reviews/P2_dismissed_amount.py > /tmp/p2/dismissed_amount.txt   # the same amount at a group the lab dismissed rightly (w25 CC)
# vessel as a long thin line (about 80 s per image, 0.7 GB per process; two shards). RESULT.md of that directory was written by hand
# from analysis.md; the variants B and C are the same scripts with other thresholds (see the head of P2_vessel_lib.py).
$P reviews/P2_vessel_regions.py
$P reviews/P2_vessel_run.py 0 2 & $P reviews/P2_vessel_run.py 1 2 & wait
$P reviews/P2_vessel_repair.py 0 2 & $P reviews/P2_vessel_repair.py 1 2 & wait
$P reviews/P2_vessel_null.py && $P reviews/P2_vessel_analyse.py                                                    # /tmp/p2/vessel/
$P reviews/P2_vessel_figs.py w28 CC_recent 2184 128 w12 CC_recent 1332 2607 w12 CC_recent 3320 2846 w23 CC_recent 2466 1165 w14 CC_recent 1962 424
$P reviews/P2_promoted_lines.py > /tmp/p2/promoted_lines.txt       # members passing by themselves / promoted (lab's record), and marks on a line
