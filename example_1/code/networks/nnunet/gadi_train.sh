#!/bin/bash
#Trains the nnU-Net (ResEnc L, 2d, 1000 epochs, default trainer) on all 38 women: fold "all". Measured 43 s per epoch on an H200 (about 12.3 h, walltime 16 h). Resumes from the last checkpoint (saved every 50 epochs) and skips a finished training, so resubmit if it runs out of time. Submit with: qsub gadi_train.sh
#PBS -N cy_train
#PBS -P PROJECT
#PBS -q gpuhopper
#PBS -l walltime=16:00:00
#PBS -l mem=96GB
#PBS -l ncpus=12
#PBS -l ngpus=1
#PBS -l jobfs=40GB
#PBS -l storage=scratch/PROJECT
#PBS -j oe
#PBS -o /scratch/PROJECT/USER/CyprusNN/Results/logs/

source /scratch/PROJECT/USER/CyprusNN/Code/env.sh
LOG=Results/logs/train_all.log
ready_to_train >> $LOG 2>&1
OUT=$nnUNet_results/Dataset901_CyprusRegions/nnUNetTrainer__${PLANS}__${CFG}/fold_all
if [ -f $OUT/checkpoint_final.pth ]; then
  echo "$(date) training on all women already finished: skipped" >> $LOG
elif [ -f $OUT/checkpoint_latest.pth ]; then
  echo "$(date) resumed from checkpoint_latest" >> $LOG
  nnUNetv2_train $DS $CFG all -p $PLANS --c >> $LOG 2>&1
else
  echo "$(date) started" >> $LOG
  nnUNetv2_train $DS $CFG all -p $PLANS >> $LOG 2>&1
fi
mkdir -p Results/training_logs/fold_all
cp $OUT/training_log_*.txt $OUT/progress.png Results/training_logs/fold_all/ 2>/dev/null
if [ -f $OUT/checkpoint_final.pth ]; then echo "$(date) STATUS: training finished" >> $LOG; else echo "$(date) STATUS: NOT finished (resubmit: qsub gadi_train.sh)" >> $LOG; fi
exit 0
