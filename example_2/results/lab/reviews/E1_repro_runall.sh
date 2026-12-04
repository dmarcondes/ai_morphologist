#!/bin/bash
# E1 repro: tasks 3-4, one fresh single-thread process per run; results in /tmp/revE_repro/runs.jsonl
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1
S=/lab/reviews/E1_repro_runone.py; D=/tmp/revE_repro
cd $D; : > runs.jsonl
for m in f0005 f0030 f0070 f0100 f0141 f0160 f0190 f0215 zeros noise grey:f0019 lw128:f0019 f0019; do
  /usr/bin/time -f "WALL $m %e s maxrss %M KB" python -I $S $m $D/out_${m/:/_}.npz >> runs.jsonl 2>> time.log
done
echo DONE >> runs.jsonl
