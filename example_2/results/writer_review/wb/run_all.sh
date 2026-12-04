#!/bin/bash
# sequential: wait for the baseline re-run, then each transform one after another
R=/lab_writer; W=/lab_writer/writer_review/wb; export OMP_NUM_THREADS=1
until [ -f $W/out/base/errors.csv ]; do sleep 5; done
cd $W
for t in wb_a wb_b wb_c expo_up expo_down gamma; do
  /usr/bin/python3 -B scripts/s10_eval.py $R/writer/operator $W/out/$t '' $t > $W/out/$t.log 2>&1
  /usr/bin/python3 -B scripts/s11_compare.py $R/writer/work/ev_writer $W/out/$t > $W/out/$t.cmp 2>&1
  echo "== $t"; cat $W/out/$t.log $W/out/$t.cmp
done
