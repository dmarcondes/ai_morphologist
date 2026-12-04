#!/bin/bash
#Run once on a login node: downloads the 111 pinned packages as wheels into wheels/ (no environment is kept on /scratch: each job builds it on the node's local disk) and the two pretrained weight files into weights/, checked by hash. Run: bash gadi_setup.sh
umask 077
module load python3/3.12.1
cd /scratch/PROJECT/USER/MinesNN || exit 1
mkdir -p wheels weights/rf Results/logs
python3 -m pip download --no-cache-dir --only-binary=:all: --no-deps -d wheels -r requirements_gadi.txt || { echo "wheel download FAILED"; exit 1; }
echo "wheels: $(ls wheels | wc -l) files (expected 111), $(du -sh wheels | cut -f1)"
ls wheels > Results/wheels_list.txt
[ -f weights/yolo11m.pt ] || curl -fL -o weights/yolo11m.pt https://github.com/ultralytics/assets/releases/download/v8.4.0/yolo11m.pt
[ -f weights/rf/rf-detr-medium.pth ] || curl -fL -o weights/rf/rf-detr-medium.pth https://repo.roboflow.com/rfdetr/medium_coco/checkpoint_best_regular.pth
sha256sum weights/yolo11m.pt | grep -q d5ffc1a674953a08e11a8d21e022781b1b23a19b730afc309290bd9fb5305b95 && echo "yolo11m.pt: hash OK" || echo "yolo11m.pt: HASH MISMATCH"
md5sum weights/rf/rf-detr-medium.pth | grep -q 7223f764a87b863f02eb8d52bf0ce2ee && echo "rf-detr-medium.pth: hash OK" || echo "rf-detr-medium.pth: HASH MISMATCH"
python3 -c "import numpy as np; d=np.load('data/train.npz'); t=np.load('data/test_images.npz'); print('data: train', len(d['ids']), 'frames,', int(d['nbox'].sum()), 'boxes; test', len(t['ids']), 'frames; keys in the test file:', t.files)" 2>/dev/null || { echo 'data check needs numpy (not in this module): files only'; ls -la data; }
