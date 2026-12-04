#!/bin/bash
# HDoGReg on the 19 training women with a lesion, which are all its threshold needs (thr_from_training.py)
PY=/home/user/cnn_ref/venv/bin/python; cd /home/user/medical_data/networks; R=/home/user/medical_data/networks/runs/hdogreg_train
THREADS=4 $PY run_hdogreg_any.py /lab/data $R w01 w02 w03 w07 w08 w09 w11 > $R/log_p1.txt 2>&1 &
THREADS=4 $PY run_hdogreg_any.py /lab/data $R w14 w15 w17 w18 w19 w21 > $R/log_p2.txt 2>&1 &
THREADS=4 $PY run_hdogreg_any.py /lab/data $R w23 w25 w27 w28 w31 w34 > $R/log_p3.txt 2>&1 &
wait
echo "$(date +%Y-%m-%dT%H:%M:%S%z) | training | HDoGReg on the 19 training women with a lesion finished" >> /home/user/medical_data/networks/runs/run.log
