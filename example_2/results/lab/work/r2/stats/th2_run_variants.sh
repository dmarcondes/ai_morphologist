#!/bin/bash
# th2: build / fit (no prior) / hyper3 / fit (prior) / account for the variants given as arguments (V1..V7).
# usage: bash work/r2/stats/th2_run_variants.sh NPROC V1 V2 ...   (from the lab root)
cd /lab
NP=$1; shift
declare -A G
G[V1]='[["V"],["Th","Tc"]]'; G[V2]='[["V"],["Th"]]'; G[V3]='[["V"],["Th","Tc"]]'; G[V4]='[["V"],["Th","Tc","Th2","Tc2"]]'
G[V5]='[["V"],["Th","Tc"]]'; G[V6]='[["V"],["Th","Tc","Th2","Tc2"]]'; G[V7]='[["V"],["Th","Tc","Th2","Tc2"]]'
for V in "$@"; do
  N=th2_$V; L=work/r2/tables/th2_log_$V.txt
  rm -f work/r2/tables/th2_shifts_$V.log
  echo "== $V $(date)" > $L
  ( time TH2_SHIFT_LOG=work/r2/tables/th2_shifts_$V.log python3 work/r2/pipe/run3.py build $N $NP "stats=\"work/r2/stats/thermal2.py:fields_$V\"" "groups=${G[$V]}" ) >> $L 2>&1
  python3 work/r2/pipe/run3.py fit $N ${N}_0 _stages=1 _level2=true >> $L 2>&1
  python3 work/r2/pipe/hyper3.py ${N}_0 >> $L 2>&1
  python3 work/r2/pipe/run3.py fit $N $N --prior work/r2/cache/prior_${N}_0.pkl _stages=1 _level2=true >> $L 2>&1
  python3 work/r2/layout/account.py work/r2/runs/$N/dev.npz 0 work/r2/tables/account_$N > /dev/null 2>&1
  echo "== done $V $(date)" >> $L
done
