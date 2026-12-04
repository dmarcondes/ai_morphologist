#!/bin/bash
# usage: run_one.sh <name> <command...>   (run from writer_review/rerun/H2; times the command, log in logs/<name>.log)
R=/lab_writer/writer_review/rerun/H2
name=$1; shift
export NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
cd $R
echo "CMD: $*" > $R/logs/$name.cmd
t0=$(date +%s.%N)
"$@" > $R/logs/$name.log 2>&1
rc=$?
t1=$(date +%s.%N)
echo "rc=$rc seconds=$(echo "$t1 - $t0" | bc)" >> $R/logs/$name.cmd
