#!/bin/bash
# Reviewer E1: re-run three variant rows of work/tables/variants.tsv in the lab COPY (/tmp/revE_tables), one at a time.
# Same arguments as work/scripts/batch_variants.sh; only --nproc differs (memory). Appends to the copy's variants.tsv.
C=/tmp/revE_tables; cd "$C" || exit 1; mkdir -p logs
for spec in "no_thermal --no-thermal" "wcap_8 w_cap=8" "k0_15 k0=15"; do
  set -- $spec; n=$1
  echo "START var_$n $(date +%T)" >> logs/progress_var.txt
  /usr/bin/time -v python3 work/scripts/run_variant.py "$@" --nproc ${NPROC_V:-4} > logs/var_$n.out 2> logs/var_$n.err
  echo "END var_$n rc=$? $(date +%T)" >> logs/progress_var.txt
done
echo VAR_DONE >> logs/progress_var.txt
