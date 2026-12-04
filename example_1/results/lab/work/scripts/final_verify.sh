#!/bin/bash
# final_verify.sh : the delivered operator operators/final end to end from the images (no cache) on the 38 women -> work/r2/out_FINAL;
# compared with the adopted run out_X1d (k6_compare.py) and evaluated (r2_eval.py). 4 processes, 1 thread each.
cd /lab
export OMP_NUM_THREADS=1 NUMBA_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
W=$(for i in $(seq -w 1 38); do echo w$i; done)
echo $W | tr ' ' '\n' | xargs -P 4 -I{} python work/scripts/r2_run.py FINAL - {} opdir=operators/final > work/r2/run_FINAL.log 2>&1
echo "$(date +%T) ALL DONE" >> work/r2/run_FINAL.log
