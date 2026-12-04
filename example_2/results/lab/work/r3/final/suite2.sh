#!/bin/bash
cd /lab; T=work/r3/tables
nice python3 work/r2/tests/run_tests.py operators/final final_r3 dev fewmine minefree therm_arclen therm_arclen_inv therm_q16 therm_gauss therm_rank therm_sat30 therm_const vis_lowc vis_gamma vis_blur vis_log vis_green vis_jpeg --nproc 5 > $T/harness_final_r3.log 2>&1
echo suite2 done
