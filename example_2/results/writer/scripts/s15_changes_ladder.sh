#!/bin/bash
# Each change of the writer measured alone against the lab's operator, the three together (the writer's operator), and the two
# forms of the border step that were built and not kept, measured on the writer's operator. Writes writer/work/changes_ladder.txt
cd "$(dirname "$0")/../.."; S=writer/scripts; W=writer/work; LABTS='{"V":[1.01,1.03,1.04,1.10],"Th":[1.11,1.07,1.02,1.08]}'
{
echo "== lab operator (organiser's run reproduced)"; python3 $S/s10_eval.py lab/operators/final $W/ev_lab | head -1
echo "== writer's code with the three changes switched off (must equal the lab)"; python3 $S/s10_eval.py writer/operator $W/ev_off '{"mu_integrated":false,"unit_c":3.48,"tail_shape":'$LABTS'}' | head -1; python3 $S/s11_compare.py $W/ev_lab $W/ev_off | tail -1
echo "== change 1 alone: thermal tail shapes re-estimated"; python3 $S/s10_eval.py writer/operator $W/ev_c1 '{"mu_integrated":false,"unit_c":3.48}' | head -1; python3 $S/s11_compare.py $W/ev_lab $W/ev_c1 | tail -1
echo "== change 2 alone: c = 2.96 (the value of its definition on the lab's operator)"; python3 $S/s10_eval.py writer/operator $W/ev_c2 '{"mu_integrated":false,"unit_c":2.96,"tail_shape":'$LABTS'}' | head -1; python3 $S/s11_compare.py $W/ev_lab $W/ev_c2 | tail -1
echo "== change 3 alone: number of mines integrated out in the object posterior"; python3 $S/s10_eval.py writer/operator $W/ev_c3 '{"mu_integrated":true,"unit_c":3.48,"tail_shape":'$LABTS'}' | head -1; python3 $S/s11_compare.py $W/ev_lab $W/ev_c3 | tail -1
echo "== all three (writer's operator)"; python3 $S/s10_eval.py writer/operator $W/ev_writer; python3 $S/s11_compare.py $W/ev_lab $W/ev_writer | tail -1
echo "== writer's operator without change 3 (changes 1 and 2 only)"; python3 $S/s10_eval.py writer/operator $W/ev_c12 '{"mu_integrated":false}' | head -1; python3 $S/s11_compare.py $W/ev_c12 $W/ev_writer | tail -1
echo "== not kept: writer's operator with the arc form of the border (one law for the frame)"; python3 $S/s10_eval.py writer/operator $W/ev_arc '{"ring_border":"arc","border_law":false}' | head -1; python3 $S/s11_compare.py $W/ev_writer $W/ev_arc | tail -1
echo "== not kept: the arc form with the law read in border zones"; python3 $S/s10_eval.py writer/operator $W/ev_arczone '{"ring_border":"arc","border_law":true}' | head -1; python3 $S/s11_compare.py $W/ev_writer $W/ev_arczone | tail -1
echo "== border account"; python3 $S/s13_border_account.py $W/ev_lab $W/ev_writer; python3 $S/s13_border_account.py $W/ev_arc $W/ev_arczone
} > $W/changes_ladder.txt 2>&1
