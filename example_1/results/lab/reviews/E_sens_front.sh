#!/bin/bash
# Reviewer E: front-end perturbations (new grains), then the operator from those grains. 4 single-threaded processes.
export OMP_NUM_THREADS=1 NUMBA_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
cd /tmp
G=/lab/reviews/E_sens_grains.py; R=/lab/reviews/E_sens_run.py
for spec in H0=2.0 H0=3.0 W_SE=7; do
  n=${spec/=/_}; d=/tmp/reviewE/sens/grains_$n
  [ -f /tmp/reviewE/sens/res/$n.json ] && continue
  for s in 0 1 2 3; do python $G $s 4 $spec OUT=$d > /tmp/reviewE/sens/logs/grains_${n}_$s.log 2>&1 & done; wait
  [ "$(ls $d | grep -v tmp | grep -c 'npz$')" -ge 152 ] || { echo "grains $n incomplete"; continue; }
  python $R $n GRAINS=$d > /tmp/reviewE/sens/logs/$n.log 2>&1
  echo "$n done"
done
echo FRONTDONE
