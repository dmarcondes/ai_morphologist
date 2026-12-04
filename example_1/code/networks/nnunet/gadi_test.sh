#!/bin/bash
#Short test on one H200: 5 epochs of fold 0 with validation, to check the pipeline and measure the time per epoch. Submit after gadi_preprocess.sh with: qsub gadi_test.sh
#PBS -N cy_test
#PBS -P PROJECT
#PBS -q gpuhopper
#PBS -l walltime=01:00:00
#PBS -l mem=96GB
#PBS -l ncpus=12
#PBS -l ngpus=1
#PBS -l jobfs=40GB
#PBS -l storage=scratch/PROJECT
#PBS -j oe
#PBS -o /scratch/PROJECT/USER/CyprusNN/Results/logs/

source /scratch/PROJECT/USER/CyprusNN/Code/env.sh
LOG=Results/logs/test.log
ready_to_train >> $LOG 2>&1
nvidia-smi >> $LOG 2>&1
python3 -c "import torch; print('torch', torch.__version__, 'cuda available', torch.cuda.is_available(), torch.cuda.get_device_name(0) if torch.cuda.is_available() else '')" >> $LOG 2>&1
nvidia-smi --query-gpu=timestamp,utilization.gpu,memory.used --format=csv -l 60 > Results/logs/test_gpu_use.csv 2>&1 &
GPUMON=$!
nnUNetv2_train $DS $CFG 0 -p $PLANS -tr nnUNetTrainer_5epochs --npz >> $LOG 2>&1
kill $GPUMON 2>/dev/null
D=$nnUNet_results/Dataset901_CyprusRegions/nnUNetTrainer_5epochs__${PLANS}__${CFG}/fold_0
echo "== checks ==" >> $LOG
grep -h "Using splits from existing split file\|training and .* validation cases\|Epoch time\|compile" $D/training_log_*.txt >> $LOG 2>&1
echo "validation files: $(ls $D/validation/*.npz 2>/dev/null | wc -l) npz (expected 14)" >> $LOG
