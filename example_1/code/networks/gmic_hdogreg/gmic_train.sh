#!/bin/bash
# GMIC (5 released models, averaged) on the 38 training women's recent views, CPU, as released (its threshold: thr_from_training.py)
set -e; PY=/home/user/cnn_ref/venv/bin/python; N=/home/user/medical_data/networks; R=$N/runs/gmic_train
mkdir -p $R/images $R/seg $R/out; cd $N/GMIC; export PYTHONPATH=$(pwd):$PYTHONPATH
[ -f $R/exam_list_before_cropping.pkl ] || $PY $N/prep_gmic_any.py /lab/data $R
$PY src/cropping/crop_mammogram.py --input-data-folder $R/images --output-data-folder $R/cropped --exam-list-path $R/exam_list_before_cropping.pkl --cropped-exam-list-path $R/cropped/cropped_exam_list.pkl --num-processes 4
$PY src/optimal_centers/get_optimal_centers.py --cropped-exam-list-path $R/cropped/cropped_exam_list.pkl --data-prefix $R/cropped --output-exam-list-path $R/data.pkl --num-processes 4
$PY src/scripts/run_model.py --model-path models/ --data-path $R/data.pkl --image-path $R/cropped --segmentation-path $R/seg --output-path $R/out --device-type cpu --gpu-number 0 --model-index ensemble
echo GMIC DONE
