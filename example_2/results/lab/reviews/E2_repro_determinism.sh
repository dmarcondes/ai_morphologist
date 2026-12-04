#!/bin/bash
# E2: fresh single-thread process per frame, sequential (clean timing). bash reviews/E2_repro_determinism.sh -> /tmp/revE2/determinism.jsonl
# Second pass: same frames in a different order, 5 in parallel, PYTHONHASHSEED varied -> /tmp/revE2/determinism_par.jsonl
ROOT=/lab
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 NUMBA_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
FR="f0005 f0040 f0070 f0100 f0130 f0164 f0191 f0196 f0200 f0217"
cd /tmp/revE2
: > determinism.jsonl
for f in $FR; do python3 -I -B $ROOT/reviews/E2_repro_runone.py $ROOT $f >> determinism.jsonl; done
: > determinism_par.jsonl
echo $FR | tr ' ' '\n' | tac | xargs -P 5 -I{} env PYTHONHASHSEED=$RANDOM python3 -I -B $ROOT/reviews/E2_repro_runone.py $ROOT {} >> determinism_par.jsonl
