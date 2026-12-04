#!/bin/bash
# k20_r3.sh : K20, sensitivity of the FINAL operator (frozen copy work/r2/op_F, grain tables gr_x1) to every constant downstream of the
# objects: each constant at two values around its own (or a rule switched off), all 38 women, r2_eval.py fast against out_X1d. Overrides by
# source patching (r2_run.py, fixed harness). -> work/r2/sweep3/eval_<tag>.txt ; table by k20_r2_tab.py sweep3 k20_r3.sh.
cd /lab
export OMP_NUM_THREADS=1 NUMBA_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
mkdir -p work/r2/sweep3
W=$(for i in $(seq -w 1 38); do echo w$i; done)
while read -r tag sets; do
  [ -z "$tag" ] && continue
  [ -f work/r2/sweep3/eval_$tag.txt ] && continue
  echo $W | tr ' ' '\n' | xargs -P 4 -I{} python work/scripts/r2_run.py q3_$tag x1 {} opdir=work/r2/op_F $sets > work/r2/sweep3/log_$tag.txt 2>&1
  if [ $(ls work/r2/out_q3_$tag/*.pkl 2>/dev/null | wc -l) -eq 38 ]; then
    python work/scripts/r2_eval.py work/r2/out_q3_$tag work/r2/out_X1d fast > work/r2/sweep3/eval_$tag.txt 2>> work/r2/sweep3/log_$tag.txt
    rm -rf work/r2/out_q3_$tag
  else echo "FAILED $tag" >> work/r2/sweep3/all.log; fi
  echo "$(date +%T) done $tag" >> work/r2/sweep3/all.log
done <<'L'
base
E_SINGLE_0.25 operator.E_SINGLE=0.25
E_SINGLE_1.0 operator.E_SINGLE=1.0
E_PAIR_0.25 operator.E_PAIR=0.25
E_PAIR_1.0 operator.E_PAIR=1.0
E_NEW_0.25 operator.E_NEW=0.25
E_NEW_1.0 operator.E_NEW=1.0
E_ALL_0.25 operator.E_SINGLE=0.25 operator.E_PAIR=0.25 operator.E_NEW=0.25
E_ALL_1.0 operator.E_SINGLE=1.0 operator.E_PAIR=1.0 operator.E_NEW=1.0
MU_MAX_0.5 operator.MU_MAX=0.5
MU_MAX_2.0 operator.MU_MAX=2.0
D_ZONE_4 operator.D_ZONE=4.0
D_ZONE_8 operator.D_ZONE=8.0
RHO_MIN_1 operator.RHO_MIN=1.0
RHO_MIN_3 operator.RHO_MIN=3.0
VIEW_PAIRS_any operator.ONE_TO_ONE=False
RLOC_15 groups.RLOC=15.0
RLOC_30 groups.RLOC=30.0
KMIN_4 groups.KMIN=4
SUP_10 groups.SUP=10.0
SUP_20 groups.SUP=20.0
CLEAR_7 groups.CLEAR=7.0
CLEAR_14 groups.CLEAR=14.0
TOL_V_15 views.TOL_V=15.0
TOL_V_25 views.TOL_V=25.0
RES_1.5 temporal.RES=1.5
RES_3.0 temporal.RES=3.0
T_MAX_10 temporal.T_MAX=10.0
T_MAX_20 temporal.T_MAX=20.0
A_MAX_10 temporal.A_MAX=10
A_MAX_30 temporal.A_MAX=30
R_LOC_15 temporal.R_LOC=15.0
R_LOC_30 temporal.R_LOC=30.0
S_TRACE_-4 temporal.S_TRACE=-4.0
S_TRACE_-2 temporal.S_TRACE=-2.0
ALPHA_E_0.001 temporal.ALPHA_E=0.001
ALPHA_E_0.05 temporal.ALPHA_E=0.05
A_NEW_0.5 temporal.A_NEW=0.5
A_NEW_2.0 temporal.A_NEW=2.0
FAC_2 temporal.FAC=2.0
FAC_4 temporal.FAC=4.0
EPS_GROUP_0.1 temporal.EPS_GROUP=0.1
EPS_GROUP_10 temporal.EPS_GROUP=10.0
EPS_NEW_0.001 temporal.EPS_NEW=0.001
EPS_NEW_0.1 temporal.EPS_NEW=0.1
Q_NEW_half temporal.Q_NEW=0.75/65
Q_NEW_double temporal.Q_NEW=3.0/65
TIME_PAIRS_any temporal.ONE_TO_ONE=False
TOL_T_10 temporal.TOL_T=10.0
TOL_T_20 temporal.TOL_T=20.0
RHO_0.5 temporal.RHO=0.5
RHO_2.0 temporal.RHO=2.0
SD_S_2.9 temporal.SD_S=2.9
SD_S_4.9 temporal.SD_S=4.9
Z_INC_1.28 temporal.Z_INC=1.28
Z_INC_2.33 temporal.Z_INC=2.33
OLD_NIPPLE temporal.OLD_NIPPLE=True
no_REGISTERED operator.REGISTERED=False
no_NEW_BODY operator.NEW_BODY=False
FRAME_never operator.FRAME_RULES='never'
FRAME_always operator.FRAME_RULES='always'
L
echo "$(date +%T) ALL DONE" >> work/r2/sweep3/all.log
