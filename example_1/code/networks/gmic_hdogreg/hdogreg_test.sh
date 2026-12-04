#!/bin/bash
# At the test: HDoGReg (INbreast weights, released parameters) on the 60 sealed women's recent views, in two halves.
PY=/home/user/cnn_ref/venv/bin/python; N=/home/user/medical_data/networks; R=$N/runs/hdogreg_test; mkdir -p $R; cd $N
A=$(ls /home/user/medical_data/cyprus/prepared/test | head -30); B=$(ls /home/user/medical_data/cyprus/prepared/test | tail -30)
THREADS=5 $PY run_hdogreg_test.py test $R $A > $R/log_a.txt 2>&1 &
THREADS=5 $PY run_hdogreg_test.py test $R $B > $R/log_b.txt 2>&1 &
wait; echo "$(date +%Y-%m-%dT%H:%M:%S%z) | test | HDoGReg finished: $(ls $R/*/*.npz | wc -l) of 120 images" >> $N/runs/run.log
