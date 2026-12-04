#!/bin/bash
# final_checks.sh : on the frozen final operator work/r2/op_F: (1) all candidates (REGION_THRESHOLD = -9) from the cache gr_x1 -> out_Fall;
# (2) end to end from the images (no cache) -> out_Fscratch; (3) the same with the first 16 rows removed -> out_Ftrim. 3 processes, 1 thread each.
cd /lab
export OMP_NUM_THREADS=1 NUMBA_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
W=$(for i in $(seq -w 1 38); do echo w$i; done)
echo $W | tr ' ' '\n' | xargs -P 3 -I{} python work/scripts/r2_run.py Fall x1 {} opdir=work/r2/op_F operator.REGION_THRESHOLD=-9.0 > work/r2/run_Fall.log 2>&1
echo $W | tr ' ' '\n' | xargs -P 3 -I{} python work/scripts/r2_run.py Fscratch - {} opdir=work/r2/op_F > work/r2/run_Fscratch.log 2>&1
echo $W | tr ' ' '\n' | xargs -P 3 -I{} python work/scripts/r2_run.py Ftrim - {} opdir=work/r2/op_F trim=16 > work/r2/run_Ftrim.log 2>&1
echo "$(date +%T) ALL DONE" >> work/r2/run_Fscratch.log
