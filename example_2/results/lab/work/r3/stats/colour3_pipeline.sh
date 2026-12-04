#!/bin/bash
# R5 pipeline after the dev build: dev post-processing, then the stress sets (D, A1, B1, B2 on all frames; A2, B3 on
# every third frame). One job at a time (3 processes).
cd /lab
L=work/r3/stats/logs
while pgrep -f "colour3_drive.py dev" > /dev/null; do sleep 20; done
bash work/r3/stats/colour3_post_dev.sh > $L/colour3_post_dev.log 2>&1
for S in green_both green_round jpeg40 green_clip green_float lowc; do
  /usr/bin/time -f "$S wall %e s" python3 work/r3/stats/colour3_drive.py $S D,A1,A2,B1,B2,B3 A2,B3 > $L/colour3_$S.log 2>&1
done
echo "pipeline done" >> $L/colour3_pipeline.log
