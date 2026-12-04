#!/bin/bash
# Reviewer E: run the baseline and all one-at-a-time perturbations, 4 single-threaded processes.
export OMP_NUM_THREADS=1 NUMBA_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
cd /tmp
R=/lab/reviews/E_sens_run.py
mkdir -p /tmp/reviewE/sens/logs
cat > /tmp/reviewE/sens/specs.txt <<'S'
baseline SAVE=1
DELTA_COARSE_0 DELTA_COARSE=0
DELTA_COARSE_2.77 DELTA_COARSE=2.77
DELTA_COARSE_3.00 DELTA_COARSE=3.00
DELTA_COARSE_3.72 DELTA_COARSE=3.72
DELTA_COARSE_3.81 DELTA_COARSE=3.81
T0_3.5 T0=3.5
T0_4.5 T0=4.5
D_ZONE_5 D_ZONE=5
D_ZONE_7 D_ZONE=7
RLOC_15 RLOC=15
RLOC_25 RLOC=25
TOL_T_10 TOL_T=10
TOL_T_20 TOL_T=20
TOL_V_15 TOL_V=15
TOL_V_25 TOL_V=25
SUP_12 SUP=12
SUP_18 SUP=18
CLEAR_8 CLEAR=8
CLEAR_12 CLEAR=12
RHO_0.75 RHO=0.75
RHO_1.5 RHO=1.5
SD_S_3.0 SD_S=3.0
SD_S_5.0 SD_S=5.0
E_0.25_0.75 E_SINGLE=0.25 E_PAIR=0.75
E_0.75_0.25 E_SINGLE=0.75 E_PAIR=0.25
S
while read n args; do
  [ -f /tmp/reviewE/sens/res/$n.json ] && continue
  echo "$n $args"
done < /tmp/reviewE/sens/specs.txt | xargs -P 4 -L 1 bash -c 'python '$R' "$0" "$@" > /tmp/reviewE/sens/logs/$0.log 2>&1'
echo ALLDONE
