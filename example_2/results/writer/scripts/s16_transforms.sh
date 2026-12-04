#!/bin/bash
# The writer's operator on transformed copies of the training frames. Writes writer/work/transforms.txt
cd "$(dirname "$0")/../.."; S=writer/scripts; W=writer/work
{
for t in grey_scalar grey_arc grey_arc_inverted flip_lr thermal_constant visible_constant thermal_shift12 half wb_a wb_c bright130 dark060 gamma07; do
  echo "== $t"; python3 $S/s10_eval.py writer/operator $W/tr_$t '' $t; python3 $S/s11_compare.py $W/ev_writer $W/tr_$t | tail -1
done
} > $W/transforms.txt 2>&1
