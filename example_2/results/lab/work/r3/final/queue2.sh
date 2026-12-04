#!/bin/bash
# second queue of final measurements (run from the lab root): tables, sensitivity, R11 on the final statistics, implants under the predictive q_V
cd /lab
while [ ! -f work/r3/tables/final_run_final_r3.txt ]; do sleep 20; done
python3 work/r3/final/final_tables.py final_r3 > /dev/null 2> work/r3/tables/final_final_r3.err
nice python3 work/r3/sens.py fin2 final3 5 > work/r3/tables/sens_final3.log 2>&1
nice python3 - > work/r3/tables/build_fin2_two.log 2>&1 <<'PY'
import sys; sys.path.insert(0, 'work/r3'); import lab
over = dict(lab.load_cache('fin2')['over'], eta_two=0.65, two_gate='morning'); C = lab.build('fin2_two', over, 5); print('fin2_two built', C['names'])
PY
nice python3 work/r3/quick.py fin2_two g_two2 'place="visible"' 'obj_group="L"' 'obj_nlaw=null' 'obj_deconv=1' 'tail_shape={"V":[1.01,1.03,1.04,1.10],"Th":[1.11,1.07,1.02,1.08]}' 'mines_prior=[1.0,0.0867]' > work/r3/tables/quick_g_two2.txt 2>&1
python3 work/r3/lab.py cmp final3 g_two2 > /dev/null 2>&1
python3 work/r3/sitecurves.py g_two2 106 112 110 215 > work/r3/tables/sitesel_g_two2.txt 2>&1
python3 work/r3/sitecurves.py final3 106 112 110 215 > work/r3/tables/sitesel_final3.txt 2>&1
while pgrep -f "[r]un_instruments.py operators/final final_r3" > /dev/null; do sleep 30; done
nice python3 work/r3/tests/run_instruments.py work/r3/final/op_qpred final_r3_qpred implants_th --nproc 4 --every 3 > work/r3/tables/instr_final_r3_qpred.log 2>&1
echo queue2 done
