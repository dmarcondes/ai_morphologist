#!/bin/bash
# Reviewer M2 (T0 task). t0_runset.sh <tag> <opdir> <procs> : the operator copy <opdir> on the 38 women from the grain cache gr_x1
# (reviews/M2/t0_run.py, copy of work/scripts/r2_run.py) -> /tmp/M2/t0/out_<tag>/, log /tmp/M2/t0/run_<tag>.log;
# then the evaluation (reviews/M2/t0_eval.py, copy of work/scripts/r2_eval.py) -> /tmp/M2/t0/eval_<tag>.txt. Run from the lab directory.
cd /lab
export PYTHONDONTWRITEBYTECODE=1
tag=$1; opdir=$2; procs=${3:-1}
W=$(seq -f 'w%02g' 1 38)
echo $W | tr ' ' '\n' | xargs -P $procs -I{} python reviews/M2/t0_run.py $tag x1 {} opdir=$opdir > /tmp/M2/t0/run_$tag.log 2>&1
python reviews/M2/t0_eval.py /tmp/M2/t0/out_$tag > /tmp/M2/t0/eval_$tag.txt 2>&1
echo "$(date +%T) DONE $tag" >> /tmp/M2/t0/run_$tag.log
