#!/bin/bash
#Downloads the pinned packages as wheel files into wheels/ (about 60 files; PROJECT /scratch has a file-count limit, so no environment is kept there). Each job builds its environment from them on the node's local disk. Run once on a login node: bash gadi_setup.sh
umask 077
module load python3/3.12.1
cd /scratch/PROJECT/USER/CyprusNN
mkdir -p wheels Results
python3 -m pip download --no-cache-dir --only-binary=:all: -d wheels pip torch==2.8.0 torchvision==0.23.0 nnunetv2==2.8.1 SimpleITK
echo "wheels: $(ls wheels | wc -l) files, $(du -sh wheels | cut -f1)"
ls wheels > Results/wheels_list.txt
