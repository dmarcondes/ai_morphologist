#!/bin/bash
#CPU job: converts the 38 women to the nnU-Net raw format, plans (ResEnc L, 2d) and preprocesses, writes the split grouped by woman. Safe to resubmit. Submit with: qsub gadi_preprocess.sh
#PBS -N cy_prep
#PBS -P PROJECT
#PBS -q normal
#PBS -l walltime=02:00:00
#PBS -l mem=48GB
#PBS -l ncpus=12
#PBS -l jobfs=40GB
#PBS -l storage=scratch/PROJECT
#PBS -j oe
#PBS -o /scratch/PROJECT/USER/CyprusNN/Results/logs/

source /scratch/PROJECT/USER/CyprusNN/Code/env.sh
set -e
LOG=Results/logs/preprocess.log
python3 -u Code/prepare_nnunet.py raw --data data --raw $nnUNet_raw >> $LOG 2>&1
if [ "$(n_preprocessed)" -ne 76 ]; then
  nnUNetv2_plan_and_preprocess -d $DS -c $CFG -pl nnUNetPlannerResEncL -np 8 -npfp 8 --verify_dataset_integrity >> $LOG 2>&1
fi
[ "$(n_preprocessed)" -eq 76 ] || { echo "preprocessing incomplete: $(n_preprocessed)/76" >> $LOG; exit 1; }
python3 -u Code/prepare_nnunet.py splits --data data --preprocessed $nnUNet_preprocessed >> $LOG 2>&1
mkdir -p Results/plans
cp $PRE/$PLANS.json $PRE/dataset_fingerprint.json $PRE/splits_final.json $PRE/folds_by_woman.json Results/plans/
echo "preprocess done" >> $LOG
