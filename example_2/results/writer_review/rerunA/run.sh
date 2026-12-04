#!/bin/bash
# usage: run.sh <logname> <script> [args...]   (cwd = mirror root)
M=/lab_writer/writer_review/rerunA
cd $M; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
log=$1; shift; s=$1; shift
t0=$(date +%s)
/usr/bin/python3 -B writer/scripts/$s "$@" > logs/$log.log 2>&1; rc=$?
echo "$log | python3 -B writer/scripts/$s $* | exit $rc | $(( $(date +%s)-t0 )) s" >> logs/STATUS.txt
