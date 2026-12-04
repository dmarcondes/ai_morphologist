#!/bin/bash
#Short test on one H200: YOLO 3 epochs and RF-DETR 2 epochs on the rgb input, prediction on the 217 training frames and 20 test frames, run names tagged _test (kept apart from the real runs). Checks the pipeline offline and measures the time per epoch. Submit with: qsub gadi_test.sh
#PBS -N mn_test
#PBS -P PROJECT
#PBS -q gpuhopper
#PBS -l walltime=01:00:00
#PBS -l mem=96GB
#PBS -l ncpus=12
#PBS -l ngpus=1
#PBS -l jobfs=40GB
#PBS -l storage=scratch/PROJECT
#PBS -j oe
#PBS -o /scratch/PROJECT/USER/MinesNN/Results/logs/

source /scratch/PROJECT/USER/MinesNN/Code/env.sh
LOG=Results/logs/test.log
nvidia-smi >> $LOG 2>&1
python3 -c "import torch; print('torch', torch.__version__, 'cuda', torch.cuda.is_available(), torch.cuda.get_device_name(0) if torch.cuda.is_available() else '')" >> $LOG 2>&1
for M in yolo rfdetr; do
  E=3; [ $M = rfdetr ] && E=2
  python3 -u Code/nn_mines.py run $M rgb --epochs $E --frames-test 20 --tag _test >> $LOG 2>&1; rc=$?
  echo "$(date) $M test exit $rc" >> $LOG
done
ls -la Results/yolo_rgb_test Results/rfdetr_rgb_test work/rfdetr_rgb_test >> $LOG 2>&1
