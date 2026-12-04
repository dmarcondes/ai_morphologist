#!/bin/bash
# k20_sweep.sh tag grtag "grain sets" "run sets" : one configuration of the K20 front-end sweep (run from the lab root).
#   grain sets (detect.NAME=value without the "detect." prefix, space separated) are passed to k20_grains.py when the grain
#   tables work/r2/gr_<grtag> do not exist yet; run sets (module.NAME=value) are passed to r2_run.py with opdir=work/r2/sweep/op.
#   Then r2_eval.py against work/final_out -> work/r2/sweep/eval_<tag>.txt. 4 processes at a time, one thread each.
set -e
cd /lab
export OMP_NUM_THREADS=1 NUMBA_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
tag=$1; grtag=$2; gsets=$3; rsets=$4
W=$(for i in $(seq -w 1 38); do echo w$i; done)
L=work/r2/sweep/log_$tag.txt; : > $L
if [ ! -f work/r2/gr_$grtag/w38.pkl ] || [ $(ls work/r2/gr_$grtag/*.pkl | wc -l) -lt 38 ]; then
  t0=$(date +%s)
  echo $W | tr ' ' '\n' | xargs -P 4 -I{} python work/scripts/k20_grains.py $grtag {} $gsets >> $L 2>&1
  echo "grains $grtag: $(( $(date +%s)-t0 )) s wall" >> $L
fi
[ $(ls work/r2/gr_$grtag/*.pkl | wc -l) -eq 38 ] || { echo "missing grain tables for $grtag" >> $L; exit 1; }
t0=$(date +%s)
echo $W | tr ' ' '\n' | xargs -P 4 -I{} python work/scripts/r2_run.py $tag $grtag {} opdir=work/r2/sweep/op $rsets >> $L 2>&1
echo "run $tag: $(( $(date +%s)-t0 )) s wall" >> $L
[ $(ls work/r2/out_$tag/*.pkl | wc -l) -eq 38 ] || { echo "missing outputs for $tag" >> $L; exit 1; }
t0=$(date +%s)
python work/scripts/r2_eval.py work/r2/out_$tag work/final_out > work/r2/sweep/eval_$tag.txt 2>> $L
echo "eval $tag: $(( $(date +%s)-t0 )) s wall" >> $L
echo "done $tag" >> $L
