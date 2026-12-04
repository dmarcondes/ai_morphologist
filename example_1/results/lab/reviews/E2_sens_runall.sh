#!/bin/bash
# Reviewer E2 sensitivity: run every (variant, woman) job, 5 single-threaded processes under nice, fresh process per woman.
# Variants in priority order (base, FIELD_EDGE asked by Reviewer E, then the list; RING/LEVELS last: dropped first if time runs out).
# Usage: nohup bash E2_sens_runall.sh > /tmp/reviewE2/sens/runall.log 2>&1 &
export OMP_NUM_THREADS=1 NUMBA_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
ROOT=/tmp/reviewE2/sens
ONE=/lab/reviews/E2_sens_one.py
cd /tmp
VARIANTS="base FIELD_EDGE W_SE_4 W_SE_6 G0_2.5 G0_3.5 T0_3.5 T0_4.5 RLOC_15 Q_NEW_3of65 H1_1.0 H1_2.0 MARGIN_1.5 MARGIN_3.0 RING_345 RING_567 LEVELS_2"
: > $ROOT/queue.txt
for v in $VARIANTS; do
  for i in $(seq -w 1 38); do
    w=w$i
    [ -f $ROOT/$v/logs/$w.json ] && continue
    echo "$v $w" >> $ROOT/queue.txt
  done
done
echo "start $(date) jobs $(wc -l < $ROOT/queue.txt)"
xargs -P 5 -L 1 -a $ROOT/queue.txt bash -c 'mkdir -p '$ROOT'/$0/logs; nice -n 10 python3 -P -B '$ONE' "$0" "$1" > '$ROOT'/$0/logs/$1.out 2>&1; echo "$(date +%T) done $0 $1"'
echo "ALLDONE $(date)"
