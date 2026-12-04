#!/bin/bash
# Reviewer M2, Part A: the final operator (operators/final) from the lab's front-end cache work/r2/gr_x1, 3 processes,
# outputs /tmp/M2/out_<tag>, logs /tmp/M2/run_<tag>.log, evaluation /tmp/M2/eval_<tag>.txt (work/scripts/r2_eval.py, read-only).
cd /lab
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 NUMBA_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
W=$(for i in $(seq -w 1 38); do echo w$i; done)
run() { tag=$1; shift
  echo $W | tr ' ' '\n' | xargs -P 3 -I{} python reviews/M2/r2_run_M2.py $tag x1 {} opdir=operators/final "$@" > /tmp/M2/run_$tag.log 2>&1
  python work/scripts/r2_eval.py /tmp/M2/out_$tag work/r2/out_FINAL fast > /tmp/M2/eval_$tag.txt 2>&1; }
run M2base
run M2nopair operator.E_PAIR=1e-30
run M2notol views.TOL_V=-1.0
run M2many operator.ONE_TO_ONE=False
run M2allbase operator.REGION_THRESHOLD=-9.0
echo "$(date +%T) ALL DONE" >> /tmp/M2/run_M2base.log
