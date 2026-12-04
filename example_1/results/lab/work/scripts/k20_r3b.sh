#!/bin/bash
# k20_r3b.sh : SUP and CLEAR share one defining line in groups.py, so the one-line override of r2_run.py broke them (NameError, every image empty).
# Here each value is written into a copy of the frozen operator and run from the cache x1. -> work/r2/sweep3/eval_<tag>.txt
cd /lab
export OMP_NUM_THREADS=1 NUMBA_NUM_THREADS=1
W=$(for i in $(seq -w 1 38); do echo w$i; done)
for cfg in "SUP_10 10.0 10.0" "SUP_20 20.0 10.0" "CLEAR_7 15.0 7.0" "CLEAR_14 15.0 14.0"; do
  set -- $cfg; d=work/r2/op_$1; rm -rf $d; cp -r work/r2/op_F $d; rm -rf $d/__pycache__
  sed -i "s/^SUP = 15.0; CLEAR = 10.0/SUP = $2; CLEAR = $3/" $d/groups.py; grep -c "^SUP = $2; CLEAR = $3" $d/groups.py
  echo $W | tr ' ' '\n' | xargs -P 3 -I{} python work/scripts/r2_run.py q3_$1 x1 {} opdir=$d > work/r2/sweep3/log_$1.txt 2>&1
  python work/scripts/r2_eval.py work/r2/out_q3_$1 work/r2/out_X1d fast > work/r2/sweep3/eval_$1.txt 2>&1
  echo "$(date +%T) done $1 (copy)" >> work/r2/sweep3/all.log
done
