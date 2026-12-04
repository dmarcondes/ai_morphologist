#!/bin/bash
cd /lab; T=work/r3/tables; R="nice python3 work/r3/tests/run_instruments.py"
$R operators/final final_r3 imp_th_0 imp_th_at_+4 imp_th_at_+8 imp_th_at_+16 imp_th_at_+32 imp_th_at_-8 imp_th_at_-16 imp_vis_at_+4 imp_vis_at_+8 imp_vis_at_+16 --nproc 4 --every 3 > $T/instr_final_r3_implants.log 2>&1
$R operators/final final_r3 cover --nproc 4 --every 3 > $T/instr_final_r3_cover.log 2>&1
$R operators/final final_r3 cam_40_0 cam_40_50 cam_0_100 --nproc 4 > $T/instr_final_r3_cam2.log 2>&1
$R operators/final final_r3 imp_th_ap_+8 imp_th_ap_+16 imp_th_ap_+32 imp_th_ap_-16 imp_vis_ap_+8 imp_vis_ap_+16 imp_th_at_+8_slot imp_th_at_+16_slot imp_th_at_+32_slot imp_vis_at_+8_slot imp_vis_at_+16_slot --nproc 4 --every 3 > $T/instr_final_r3_implants2.log 2>&1
echo suite3b done
