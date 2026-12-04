#!/bin/bash
# H5: re-run of the writer's four figure scripts. Batch 1: front1, back1, back2 in parallel (3 processes);
# batch 2: front2 alone (its own Pool(2) => parent + 2 workers = 3 processes).
R=/lab_writer
H=$R/writer_review/rerun/H5
cd $H
export PYTHONDONTWRITEBYTECODE=1 NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 MPLBACKEND=Agg
RUNS=$R/writer/work/runs/final
DATA=$R/data

run() {  # name, command...
  local name=$1; shift
  local t0=$(date +%s.%N)
  echo "START $(date -Is) $*" > $H/logs/$name.cmd
  NUMBA_CACHE_DIR=$H/numba_cache/$name "$@" > $H/logs/$name.log 2>&1
  local rc=$?
  local t1=$(date +%s.%N)
  echo "END $(date -Is) rc=$rc elapsed_s=$(echo "$t1 - $t0" | bc)" >> $H/logs/$name.cmd
}

run front1 python3 -B $H/scripts/fig_front1.py $H/op $RUNS $DATA $H/figs/front1 &
run back1  python3 -B $H/scripts/fig_back1.py  $H/op $RUNS $DATA $H/figs/back1 &
run back2  python3 -B $R/writer/scripts/fig_back2.py $H/op $RUNS $DATA $H/figs/back2 --txt $H/out/fig_back2.txt &
wait
run front2 python3 -B $H/scripts/fig_front2.py $H/op $RUNS $DATA $H/figs/front2
echo ALLDONE
