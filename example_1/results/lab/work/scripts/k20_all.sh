#!/bin/bash
# k20_all.sh : the K20 front-end sweep, one configuration after the other (each with k20_sweep.sh, 4 processes at a time).
# Detect constants go to the grain tables only (no later stage of the operator reads them: see work/r2/sweep/K20_frontend.md);
# particles constants go to r2_run.py on the s_base grain tables.
cd /lab
S=work/scripts/k20_sweep.sh
run() { echo "$(date +%T) start $1"; $S "$@" || echo "$(date +%T) FAILED $1"; echo "$(date +%T) end $1"; }
run s_W_SE_3 s_W_SE_3 "W_SE=3" ""
run s_W_SE_7 s_W_SE_7 "W_SE=7" ""
run s_G1_0.7 s_G1_0.7 "G1=0.7" ""
run s_G1_1.4 s_G1_1.4 "G1=1.4" ""
run s_H0_2.0 s_H0_2.0 "H0=2.0" ""
run s_H0_3.0 s_H0_3.0 "H0=3.0" ""
run s_H1_1.0 s_H1_1.0 "H1=1.0" ""
run s_H1_2.0 s_H1_2.0 "H1=2.0" ""
run s_LS_small s_LS_small "LS=(6.0,11.0,22.0)" ""
run s_LS_large s_LS_large "LS=(11.0,21.0,42.0)" ""
run s_RB_16 s_RB_16 "RB=16" ""
run s_RB_36 s_RB_36 "RB=36" ""
run s_MASK_WIN_21 s_MASK_WIN_21 "MASK_WIN=21" ""
run s_MASK_WIN_45 s_MASK_WIN_45 "MASK_WIN=45" ""
run s_MARGIN_MM_1.5 s_MARGIN_MM_1.5 "MARGIN_MM=1.5" ""
run s_MARGIN_MM_3.0 s_MARGIN_MM_3.0 "MARGIN_MM=3.0" ""
run s_B_RATIO_1.0 s_base "" "particles.B_RATIO=1.0"
run s_B_RATIO_1.5 s_base "" "particles.B_RATIO=1.5"
run s_T0_3.5 s_base "" "particles.T0=3.5"
run s_T0_5.0 s_base "" "particles.T0=5.0"
echo "$(date +%T) ALL DONE"
