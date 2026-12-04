#!/bin/bash
# Reviewer E1: re-run the report's table scripts on a COPY of the lab at /tmp/revE_tables (never in the lab).
# Sequential, to keep memory low. Each step's stdout/stderr and exit code go to /tmp/revE_tables/logs/.
set -u
C=/tmp/revE_tables
cd "$C" || exit 1
mkdir -p logs
T=work/tables
# remove the outputs to be regenerated (in the copy only), so that a file present afterwards is new
rm -f $T/data_facts.txt $T/thermal_signs.txt $T/reg_offset.txt $T/ring_check.txt $T/minefree.txt \
      $T/recall_tables3.txt $T/calibration3.txt $T/error_catalogue_final3.tsv $T/error_catalogue_final_counts3.txt \
      $T/errors_final3.tsv $T/targets_final3.tsv $T/cands_final3.pkl $T/final_r1d_sweep.txt
step() { local n=$1; shift; echo "START $n $(date +%T)" >> logs/progress.txt
  /usr/bin/time -v "$@" > logs/$n.out 2> logs/$n.err; echo "END $n rc=$? $(date +%T)" >> logs/progress.txt; }
step data_facts python3 work/scripts/data_facts.py
step thermal_signs python3 work/scripts/thermal_signs.py
step sweep python3 work/scripts/sweep.py final_r1d -2 -1 0 1 2
cp logs/sweep.out $T/final_r1d_sweep.txt
step error_table python3 work/scripts/error_table.py ${NPROC_ET:-5} 3
step recall_tables python3 work/scripts/recall_tables.py 3
step calibration python3 work/scripts/calibration.py 3
step catalogue_map python3 work/scripts/catalogue_map.py 3
step reg_offset python3 work/scripts/reg_offset.py
step ring_check python3 work/scripts/ring_check.py
step minefree python3 work/scripts/minefree.py
echo CHAIN_DONE >> logs/progress.txt
