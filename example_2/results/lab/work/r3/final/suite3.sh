#!/bin/bash
cd /lab; T=work/r3/tables
nice python3 work/r3/tests/run_instruments.py operators/final final_r3 cam --nproc 4 > $T/instr_final_r3_cam.log 2>&1
nice python3 work/r3/tests/run_instruments.py operators/final final_r3 cover --nproc 4 --every 3 > $T/instr_final_r3_cover.log 2>&1
nice python3 work/r3/tests/run_instruments.py operators/final final_r3 implants --nproc 4 --every 3 > $T/instr_final_r3_implants.log 2>&1
sed "s/prior_q=((3.896, 1.3011), (2.7186, 2.3053)),   # Beta of q across frames/prior_q=((2.0, 2.0), (2.7186, 2.3053)),   # VARIANT (referee M): visible q under a flat prior, predictive form/" operators/final/model.py > work/r3/final/op_qpred/model.py
nice python3 work/r3/tests/run_instruments.py work/r3/final/op_qpred final_r3_qpred imp_th_0 imp_th_at_+4 imp_th_at_+8 imp_th_at_+16 imp_th_at_+32 imp_th_at_-8 imp_th_at_-16 --nproc 4 --every 3 > $T/instr_final_r3_qpred.log 2>&1
echo suite3 done
