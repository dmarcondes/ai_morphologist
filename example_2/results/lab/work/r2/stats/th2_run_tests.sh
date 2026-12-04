#!/bin/bash
# th2: thermal rendering tests with the harness, one set per call (so the shift log is per set).
# usage: bash work/r2/stats/th2_run_tests.sh CFG [CFG ...]   (CFG = th2_V0, th2_V6, ...; config work/r2/cfg/CFG.json)
cd /lab
for C in "$@"; do
  for S in dev therm_arclen therm_rank therm_gauss therm_sat30 therm_q16 therm_const; do
    rm -f work/r2/tables/th2_shifts_${C}_$S.log
    TH2_SHIFT_LOG=work/r2/tables/th2_shifts_${C}_$S.log R2_CFG=work/r2/cfg/$C.json python3 work/r2/tests/run_tests.py work/r2/op $C $S --nproc 3 >> work/r2/tables/th2_tests_log_$C.txt 2>&1
  done
done
