#!/bin/bash
# R5: rerun the stress sets built before the driver saved per-frame errors (needed for the paired bootstrap).
cd /lab
L=work/r3/stats/logs
until grep -q "pipeline done" $L/colour3_pipeline.log; do sleep 20; done
for S in green_both green_round jpeg40; do
  /usr/bin/time -f "$S wall %e s" python3 work/r3/stats/colour3_drive.py $S D,A1,A2,B1,B2,B3 A2,B3 > $L/colour3_${S}_rerun.log 2>&1
done
python3 work/r3/stats/colour3_deviation.py > $L/colour3_deviation.log 2>&1
echo "pipeline2 done" >> $L/colour3_pipeline.log
