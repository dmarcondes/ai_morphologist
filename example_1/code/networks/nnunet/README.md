# nnU-Net benchmark of Example 1

A network trained on exactly what the lab is given: the recent CC and MLO images of the 38 training women, with the
suspicious regions as labels, and one model on all 38 women. On the sealed test it is compared with the lab's
operators at its own operating point and without thresholds (women's AUC, region FROC, sensitivity at a given rate of
false regions). The job scripts are written for the PBS queues of the NCI Gadi cluster, with `USER` and `PROJECT` in
place of the account; on another cluster they must be adapted.

<sub>[← back to the code of Example 1](../../README.md)</sub>

## Files

| File | What it does |
|---|---|
| [gadi_setup.sh](gadi_setup.sh) | Once, on a login node: downloads nnU-Net 2.8.1, PyTorch 2.8.0, torchvision 0.23.0 and SimpleITK as wheels into `wheels/`. Each job builds its environment from them on the node's local disk, because `/scratch` has a limit on the number of files |
| [gadi_preprocess.sh](gadi_preprocess.sh) | CPU job: conversion to NIfTI, nnU-Net planning (ResEnc L, 2d) and preprocessing, and the split grouped by woman |
| [gadi_test.sh](gadi_test.sh) | One H200 GPU for up to 1 h: 5 epochs of fold 0 with validation. It checks the pipeline and gives the time per epoch |
| [gadi_train.sh](gadi_train.sh) | One H200 GPU: 1000 epochs on all 38 women (fold `all`), about 12.3 h. It resumes from the last checkpoint and skips a finished training |
| [gadi_predict_test.sh](gadi_predict_test.sh) | The model predicts the recent images of the 60 test women, with the probabilities saved |
| [Code/env.sh](Code/env.sh) | Sourced by every job: builds the environment in `$PBS_JOBFS`, sets the nnU-Net folders under `work/` and the guards |
| [Code/prepare_nnunet.py](Code/prepare_nnunet.py) | The conversion, `dataset.json` and the grouped split; its `test` mode converts the test images |
| [Code/regions.py](Code/regions.py) | From the nnU-Net outputs to regions, the errors of the problem description at nnU-Net's operating point, the women's AUC and the region FROC |

The job scripts run from the working folder on the cluster, `/scratch/PROJECT/USER/CyprusNN/`, which is a copy of this
folder.

## Data

The network reads the same files the lab sees. In the working folder, `data/` has one folder for each woman,
`w01`–`w38`, with the recent images (`CC_recent.npy`, `MLO_recent.npy`), their metadata (`.json`) and their targets
(`_target.npz`); below, `<data>/nn_upload/data/` is a local copy of it. `work/` holds the nnU-Net folders (raw,
preprocessed, results with the checkpoints and the test predictions) and `Results/` holds what is copied back: logs,
plans and training curves.

## Order

1. Copy this folder, then the data, to the working folder on the cluster, and make them private to the owner:
   ```bash
   rsync -av --exclude 'Results/' <repo>/example_1/code/networks/nnunet/ USER@gadi.nci.org.au:/scratch/PROJECT/USER/CyprusNN/
   rsync -av <data>/nn_upload/data/ USER@gadi.nci.org.au:/scratch/PROJECT/USER/CyprusNN/data/
   ```
   ```bash
   chmod -R go-rwx /scratch/PROJECT/USER/CyprusNN
   ```
2. On a login node: `cd /scratch/PROJECT/USER/CyprusNN && bash gadi_setup.sh`.
3. `qsub gadi_preprocess.sh`. The log `Results/logs/preprocess.log` must end with "preprocess done".
4. `qsub gadi_test.sh`. In `Results/logs/test.log`: CUDA available, "Using splits from existing split file", 62
   training and 14 validation cases, the epoch time, and 14 npz files.
5. `qsub gadi_train.sh`. Resubmit it if it runs out of time: it resumes.
6. Copy `Results/` back.

## Test

1. Put the recent images of the 60 test women, `CC_recent.npy/.json` and `MLO_recent.npy/.json`, without their
   targets, in `test_images/tst01`–`tst60` of the working folder.
2. `qsub gadi_predict_test.sh` (one H200 GPU, at most 3 h; it can be resubmitted). The log
   `Results/logs/predict_test.log` must end with "predicted: 120 of 120" and "STATUS: prediction finished".
3. Copy `work/test_pred/` back.
4. Score locally, with a Python that has SimpleITK:
   ```bash
   python3 Code/regions.py test --pred <predictions> --data <data>/prepared/test --out <output folder>
   ```
   It writes `test_summary.json` and `test_regions.json`. Those of [the paper](https://www.alphaxiv.org/abs/2612.post-learning-era) are in
   [../../../results/benchmarks/nnunet/](../../../results/benchmarks/nnunet/).

The lab's operators are scored on the same test with the same functions (`regions.froc`, `sens_at`, `auc`), by
[../../scoring/score_test.py](../../scoring/score_test.py); `Code/regions.py` is a copy of
[../../scoring/regions.py](../../scoring/regions.py).

## The run of the paper

| Job | Result |
|---|---|
| `gadi_preprocess.sh` | 76 cases; plans ResEnc L 2d, patch 1024×640, batch 14, 8 stages; split of 7, 8, 8, 8 and 7 women |
| `gadi_test.sh` | H200 GPU, 62 training and 14 validation cases, 43.1 s per epoch, 14 npz files |
| `gadi_train.sh` | Fold `all`, 1000 epochs, about 42 s per epoch; walltime 12:09:49 (the 12.2 h of Table 1), 1,094.72 SU, GPU utilisation 83%, 23 GB of GPU memory, 30 GB of RAM. The pseudo Dice of the last epochs, 0.997, is measured on the training images, so it is not a measure of the model |

On the 60 test women, at its own operating point, the model does not find 28 of the 64 target regions, flags 131
false regions, misses 7 of the 30 women with a suspicious region and falsely flags 3 of the 30 others; the women's
AUC is 0.835. Training is not deterministic, so a new training gives close but not identical numbers.

---

<p align="center">
  <a href="https://claude.com/claude-code"><img src="https://img.shields.io/badge/Built%20with-Claude%20Code-D97757?logo=claude&logoColor=white" alt="Built with Claude Code"></a>
</p>
