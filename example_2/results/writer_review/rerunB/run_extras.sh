#!/bin/bash
cd "$(dirname "$0")"; S=writer/scripts; W=writer/work
{
echo "== X1 nomu"; python3 -B $S/s10_eval.py writer/operator $W/ev_x_nomu '{"mu_integrated": false}'; python3 -B $S/s11_compare.py $W/ev_writer $W/ev_x_nomu | tail -1; python3 -B $S/s13_border_account.py $W/ev_x_nomu $W/ev_x_nomu | head -1
echo "== X2 reflect"; python3 -B $S/s10_eval.py writer/operator $W/ev_x_reflect '{"ring_border": "reflect"}'; python3 -B $S/s11_compare.py $W/ev_writer $W/ev_x_reflect | tail -1; python3 -B $S/s13_border_account.py $W/ev_x_reflect $W/ev_x_reflect | head -1
echo "== X3 c348"; python3 -B $S/s10_eval.py writer/operator $W/ev_x_c348 '{"unit_c": 3.48}'; python3 -B $S/s11_compare.py $W/ev_writer $W/ev_x_c348 | tail -1; python3 -B $S/s13_border_account.py $W/ev_x_c348 $W/ev_x_c348 | head -1
echo "== X4 labk"; python3 -B $S/s10_eval.py writer/operator $W/ev_x_labk '{"tail_shape": {"V":[1.01,1.03,1.04,1.10],"Th":[1.11,1.07,1.02,1.08]}}'; python3 -B $S/s11_compare.py $W/ev_writer $W/ev_x_labk | tail -1; python3 -B $S/s13_border_account.py $W/ev_x_labk $W/ev_x_labk | head -1
} > $W/extras.txt 2>&1
