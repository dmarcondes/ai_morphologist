#!/bin/bash
#At the test only, on the author's order: the model trained on all 38 women predicts the recent images of the 60 sealed women (images only, uploaded to test_images/; their targets stay on the organiser's machine). Probabilities are saved for regions.py. Submit with: qsub gadi_predict_test.sh
#PBS -N cy_pred
#PBS -P PROJECT
#PBS -q gpuhopper
#PBS -l walltime=03:00:00
#PBS -l mem=96GB
#PBS -l ncpus=12
#PBS -l ngpus=1
#PBS -l jobfs=40GB
#PBS -l storage=scratch/PROJECT
#PBS -j oe
#PBS -o /scratch/PROJECT/USER/CyprusNN/Results/logs/

source /scratch/PROJECT/USER/CyprusNN/Code/env.sh
LOG=Results/logs/predict_test.log
python3 -u Code/prepare_nnunet.py test --data test_images --out work/test_raw >> $LOG 2>&1
[ "$(ls work/test_raw/*_0000.nii.gz | wc -l)" -eq 120 ] || { echo "expected 120 test images" >> $LOG; exit 1; }
nnUNetv2_predict -i work/test_raw -o work/test_pred -d $DS -c $CFG -p $PLANS -f all --save_probabilities --continue_prediction >> $LOG 2>&1
echo "predicted: $(ls work/test_pred/*.npz | wc -l) of 120" >> $LOG
if [ "$(ls work/test_pred/*.npz 2>/dev/null | wc -l)" -eq 120 ] && [ "$(ls work/test_pred/*.nii.gz 2>/dev/null | wc -l)" -eq 120 ]; then echo "$(date) STATUS: prediction finished" >> $LOG; else echo "$(date) STATUS: NOT finished (resubmit: qsub gadi_predict_test.sh)" >> $LOG; fi
