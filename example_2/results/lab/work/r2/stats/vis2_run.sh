#!/bin/bash
# usage: vis2_run.sh NAME FUNC [extra build args...]   (run from the lab root) ; cache/run names vis2_NAME
cd /lab
N=$1; F=$2; shift 2
L=work/r2/stats/logs/vis2_$N.log
{
echo "== build $N $F $(date)"; t0=$(date +%s)
/usr/bin/time -v python3 work/r2/pipe/run3.py build vis2_$N 3 "stats=\"work/r2/stats/visible2.py:$F\"" "$@" 2> >(grep -E "Maximum resident|Elapsed" >&2)
echo "build seconds $(( $(date +%s)-t0 ))"
python3 work/r2/pipe/run3.py fit vis2_$N vis2_${N}0 _stages=1 _level2=true | head -4
python3 work/r2/pipe/hyper3.py vis2_${N}0 > /dev/null
python3 work/r2/pipe/run3.py fit vis2_$N vis2_$N --prior work/r2/cache/prior_vis2_${N}0.pkl _stages=1 _level2=true | head -4
python3 work/r2/layout/account.py work/r2/runs/vis2_$N/dev.npz 0 work/r2/tables/account_vis2_$N > /dev/null
echo "== done $N $(date)"
} > $L 2>&1
