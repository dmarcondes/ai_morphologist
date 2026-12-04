#!/bin/bash
#One network on one input: trains on the 217 January frames (skipped if already trained; resumes from the last checkpoint after a walltime stop), then predicts the 217 training frames and the 880 test frames. Submit with: qsub -v MODEL=yolo,INPUT=rgb gadi_train.sh   (MODEL: yolo | rfdetr; INPUT: rgb | lwir | fuse30)
#PBS -N mn_train
#PBS -P PROJECT
#PBS -q gpuhopper
#PBS -l walltime=04:00:00
#PBS -l mem=96GB
#PBS -l ncpus=12
#PBS -l ngpus=1
#PBS -l jobfs=40GB
#PBS -l storage=scratch/PROJECT
#PBS -j oe
#PBS -o /scratch/PROJECT/USER/MinesNN/Results/logs/

: "${MODEL:?submit with qsub -v MODEL=...,INPUT=... gadi_train.sh}"; : "${INPUT:?submit with qsub -v MODEL=...,INPUT=... gadi_train.sh}"
source /scratch/PROJECT/USER/MinesNN/Code/env.sh
LOG=Results/logs/train_${MODEL}_${INPUT}.log
echo "$(date) start $MODEL $INPUT job $PBS_JOBID" >> $LOG
python3 -u Code/nn_mines.py run $MODEL $INPUT >> $LOG 2>&1
if [ -f Results/${MODEL}_${INPUT}/points_test.npz ] && [ -f Results/${MODEL}_${INPUT}/run.json ]; then echo "$(date) STATUS: finished" >> $LOG
else echo "$(date) STATUS: NOT finished (resubmit the same command; training resumes)" >> $LOG; fi
