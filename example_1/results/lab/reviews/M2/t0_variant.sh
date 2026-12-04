#!/bin/bash
# Reviewer M2 (T0 task). t0_variant.sh <T0> : operator copy /tmp/M2/t0/op_T<T0> = operators/final with particles.T0 = <T0>, its two
# T0-dependent tables re-estimated the lab's way on cache gr_x1 and written into the copy, the calibration, the 38 women, the evaluation.
# Lab order (work/STATE.md, K15 build): k21_front (B_PRIOR) -> r2_tables prior -> k21_shape (G_SHAPE, uses the new B_PRIOR) -> r2_tables shape.
# Everything is written in /tmp/M2/t0/. One process at a time.
set -e
cd /lab
export PYTHONDONTWRITEBYTECODE=1
t=$1; D=/tmp/M2/t0; OP=$D/op_T$t; L=$D/variant_T$t.log
rm -rf $OP; cp -r operators/final $OP; rm -rf $OP/__pycache__
sed -i "s/^T0 = 4.0$/T0 = $t/" $OP/particles.py
grep -q "^T0 = $t$" $OP/particles.py
echo "$(date +%T) T0 = $t: k21_front" > $L
python reviews/M2/t0_k21_front.py x1 $t $OP $D/prior_T$t.json > $D/k21_front_T$t.txt 2>&1
python reviews/M2/t0_r2_tables.py $D/prior_T$t.json prior $OP/particles.py "x1, T0 = $t (reviews/M2/t0_k21_front.py)" >> $L 2>&1
echo "$(date +%T) k21_shape" >> $L
python reviews/M2/t0_k21_shape.py x1 $OP $D/G_T$t.json > $D/k21_shape_T$t.txt 2>&1
python reviews/M2/t0_r2_tables.py $D/G_T$t.json shape $OP/particles.py "x1, T0 = $t (reviews/M2/t0_k21_shape.py)" >> $L 2>&1
echo "$(date +%T) k21_calib" >> $L
python reviews/M2/t0_k21_calib.py x1 $OP > $D/k21_calib_T$t.txt 2>&1
echo "$(date +%T) run" >> $L
reviews/M2/t0_runset.sh T$t $OP 1
echo "$(date +%T) VARIANT DONE" >> $L
