#!/bin/bash
# k24_loo.sh : K24 (ii). For each woman: a copy of the final operator (work/r2/op_F) with B_PRIOR and G_SHAPE estimated WITHOUT her
# (k24_loo.py -> r2_tables.py loo/<w>), run on her (grain cache gr_x1: the grains do not depend on the tables) -> work/r2/out_LOO/<w>.pkl;
# then r2_eval.py fast against the adopted run -> work/r2/k24_loo_eval.txt.
cd /lab
export OMP_NUM_THREADS=1 NUMBA_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
mkdir -p work/r2/loo
one() { w=$1; d=work/r2/loo/op_$w; rm -rf $d; cp -r work/r2/op_F $d; rm -rf $d/__pycache__
  python work/scripts/r2_tables.py loo/$w prior $d/particles.py > /dev/null && python work/scripts/r2_tables.py loo/$w shape $d/particles.py > /dev/null && python work/scripts/r2_run.py LOO x1 $w opdir=$d; }
export -f one
for i in $(seq -w 1 38); do echo w$i; done | xargs -P 2 -I{} bash -c 'one {}' > work/r2/run_LOO.log 2>&1
python work/scripts/r2_eval.py work/r2/out_LOO work/r2/out_X1d fast > work/r2/k24_loo_eval.txt 2>&1
rm -rf work/r2/loo
