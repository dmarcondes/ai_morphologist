#!/bin/bash
# Each change of the writer measured alone against the lab's operator, and all together. Writes writer/work/changes_ladder.txt
cd "$(dirname "$0")/../.."; S=writer/scripts; W=writer/work; LABTS='{"V":[1.01,1.03,1.04,1.10],"Th":[1.11,1.07,1.02,1.08]}'
OFF='"ring_border":"reflect","mu_integrated":false,"unit_c":3.48,"tail_shape":'$LABTS
{
echo "== lab operator (organiser's run reproduced)"; python3 $S/s10_eval.py lab/operators/final $W/ev_lab | head -1
echo "== writer's code with the four changes switched off (must equal the lab)"; python3 $S/s10_eval.py writer/operator $W/ev_off "{$OFF}" | head -1; python3 $S/s11_compare.py $W/ev_lab $W/ev_off | tail -1
echo "== change 1 alone: thermal tail shapes re-estimated on the delivered statistics"; python3 $S/s10_eval.py writer/operator $W/ev_c1 '{"ring_border":"reflect","mu_integrated":false,"unit_c":3.48}' | head -1; python3 $S/s11_compare.py $W/ev_lab $W/ev_c1 | tail -1
echo "== change 2 alone: c = 2.96 (its fixed point for the lab's configuration)"; python3 $S/s10_eval.py writer/operator $W/ev_c2 '{"ring_border":"reflect","mu_integrated":false,"unit_c":2.96,"tail_shape":'$LABTS'}' | head -1; python3 $S/s11_compare.py $W/ev_lab $W/ev_c2 | tail -1
echo "== change 3 alone: number of mines integrated out in the object posterior"; python3 $S/s10_eval.py writer/operator $W/ev_c3 '{"ring_border":"reflect","mu_integrated":true,"unit_c":3.48,"tail_shape":'$LABTS'}' | head -1; python3 $S/s11_compare.py $W/ev_lab $W/ev_c3 | tail -1
echo "== change 4 alone: rings cut by the frame (arc normalisation)"; python3 $S/s10_eval.py writer/operator $W/ev_c4 '{"ring_border":"arc","mu_integrated":false,"unit_c":3.48,"tail_shape":'$LABTS'}' | head -1; python3 $S/s11_compare.py $W/ev_lab $W/ev_c4 | tail -1
echo "== all four (writer's operator)"; python3 $S/s10_eval.py writer/operator $W/ev_writer; python3 $S/s11_compare.py $W/ev_lab $W/ev_writer | tail -1
echo "== border account"; python3 $S/s13_border_account.py $W/ev_lab $W/ev_c4; python3 $S/s13_border_account.py $W/ev_writer $W/ev_writer | head -1
} > $W/changes_ladder.txt 2>&1
