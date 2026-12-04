# RF-DETR and YOLO11m benchmarks of Example 2

Two detectors trained on exactly what the lab is given, the 217 January frames with the same boxes and the same four
classes, run once on the 880 May frames of the sealed test and scored with the lab's own scorer
([../../scoring/mines_eval.py](../../scoring/mines_eval.py)). The job scripts are written for the PBS queues of the NCI
Gadi cluster, with `USER` and `PROJECT` in place of the account; on another cluster they must be adapted.

<sub>[← back to the code of Example 2](../../README.md)</sub>

## Models

- **Networks:** YOLO11m (ultralytics 8.4.220) and RF-DETR Medium (rfdetr 1.12.1), the best YOLO version and the best
  architecture of the AMLID benchmark, both from the COCO-pretrained weights their authors released.
- **Inputs,** one network per input, six networks in all: `rgb` (the visible image); `lwir` (the thermal display image,
  as delivered); `fuse30` = 0.7 rgb + 0.3 lwir, the alpha blend of the AMLID benchmark.
- **No validation set,** as for the lab: a fixed number of epochs, and the last weights are used.
  - YOLO11m: 200 epochs at 1280 px (2× upsampling, because the smallest anti-personnel mines span a few pixels),
    batch 8, default augmentation.
  - RF-DETR Medium: 100 epochs at 1024 px, batch 4 with 4 steps of accumulation, default augmentation, EMA weights.
- **Answers:** each detection becomes one answer point `[y, x, score]` (the centre of its box and its confidence), as the
  lab's operator answers, with class-agnostic NMS for YOLO and at most 300 points per frame.
- **Threshold,** fixed in advance: each library's default (YOLO 0.25, RF-DETR 0.5).
- **Measures:** the three errors of `PROBLEM.md` at that threshold, never added together; the average precision and the
  FROC; the share of mines found at given numbers of false points per frame (`--rates`).

## Files

| File | What it does |
|---|---|
| [Code/pack_data.py](Code/pack_data.py) | Packs the prepared frames into `data/train.npz` (the 217 training frames with their boxes and classes) and `data/test_images.npz` (the 880 test frames, images only) |
| [Code/nn_mines.py](Code/nn_mines.py) | Run in a job: writes the image dataset to the node's local disk, trains (skipped if done, resumed after a walltime stop) and predicts the training and test frames. Writes `Results/<model>_<input>/points_{train,test}.npz` and `run.json`; the checkpoints stay in `work/` |
| [Code/env.sh](Code/env.sh) | Sourced by every job: builds the environment in `$PBS_JOBFS` from `wheels/`, keeps every library offline and every cache on the node's local disk |
| [Code/score_local.py](Code/score_local.py) | Scores the answer points against the prepared targets; writes `Results/<run>/scores_<split>.json` and `Results/summary_<split>.md` |
| [requirements_gadi.txt](requirements_gadi.txt) | The 111 pinned packages for Python 3.12 (binary wheels only) |
| [gadi_setup.sh](gadi_setup.sh) | Once, on a login node: downloads the wheels and the two pretrained weight files and checks their hashes |
| [gadi_test.sh](gadi_test.sh) | Short test, at most 1 h: YOLO 3 epochs and RF-DETR 2 epochs on `rgb`, 20 test frames, run names tagged `_test` |
| [gadi_train.sh](gadi_train.sh) | One network: `qsub -v MODEL=yolo,INPUT=rgb gadi_train.sh` (`MODEL` is `yolo` or `rfdetr`; `INPUT` is `rgb`, `lwir` or `fuse30`) |
| [check_gadi.sh](check_gadi.sh) | Read-only status of the runs on the cluster: hashes of the code and data against the local copy, the setup, the queue and the logs |

**Pretrained weights,** checked by hash in `gadi_setup.sh`: `yolo11m.pt` from ultralytics/assets v8.4.0 and
`rf-detr-medium.pth` from repo.roboflow.com.

## Order

The working folder on the cluster, `/scratch/PROJECT/USER/MinesNN/`, is a copy of this folder.

1. Pack the prepared frames, then copy this folder and `data/` to the working folder, private to the owner:
   ```bash
   python3 Code/pack_data.py <data>/prepared <data>/nn_upload/data
   ```
2. On a login node: `bash gadi_setup.sh`. Expect "111 files", two "hash OK" and the test keys `['ids', 'rgb', 'lwir']`.
3. `qsub gadi_test.sh`. In `Results/logs/test.log`: CUDA available, the epoch times, "test exit 0" for both models and
   `points_test.npz` in both `_test` folders.
4. The six trainings, `qsub -v MODEL=…,INPUT=… gadi_train.sh`, each at most 4 h. Each log ends with "STATUS: finished".
5. Copy `Results/` back and score it:
   ```bash
   python3 Code/score_local.py <data>/prepared Results --split test --rates 0.1 0.27 0.36 0.5 1
   python3 Code/score_local.py <data>/prepared Results --split train --rates 0.1 0.27 0.36 0.5 1
   ```

## The run of the paper

All six networks ran every epoch (YOLO 200, RF-DETR 100) on one H200 GPU: training took 15–16 min for YOLO and 24–25
min for RF-DETR (the 0.3 h and 0.4 h of Table 2). Their run descriptions, scores and summaries are in
[../../../results/benchmarks/](../../../results/benchmarks/), with the answer points of the two `rgb` networks, which
Table 2 compares with the operators.

**Test: the 880 May frames** (2,241 AP mines, 6,474 AT mines). Errors at each library's default threshold, never added
together; FROC@1: share of mines found at 1 false point per frame.

| Network | AP mines not found | AT mines not found | False points | Average precision | FROC@1 all / AP / AT |
|---|---|---|---|---|---|
| RF-DETR rgb | 1676 | 520 | 217 | 0.878 | 0.80 / 0.36 / 0.95 |
| RF-DETR fuse30 | 1770 | 885 | 232 | 0.790 | 0.73 / 0.26 / 0.89 |
| RF-DETR lwir | 2191 | 3310 | 788 | 0.417 | 0.38 / 0.02 / 0.50 |
| YOLO11m rgb | 1806 | 1193 | 536 | 0.722 | 0.68 / 0.23 / 0.84 |
| YOLO11m fuse30 | 2041 | 2257 | 453 | 0.592 | 0.54 / 0.11 / 0.69 |
| YOLO11m lwir | 2210 | 5113 | 666 | 0.200 | 0.17 / 0.02 / 0.23 |

**In-sample: the 217 January frames** (399 AP, 1,364 AT mines). Every network except the two `lwir` ones almost
memorises its training set (RF-DETR rgb: 2 / 0 / 0; YOLO11m rgb: 1 / 0 / 32), so these numbers say nothing about
generalisation.

The best network is RF-DETR on `rgb`. Adding the thermal image never helped: `fuse30` is worse than `rgb` for both
models, and `lwir` alone is far worse. Training is not deterministic, so a new training gives close but not identical
numbers.

---

<p align="center">
  <a href="https://claude.com/claude-code"><img src="https://img.shields.io/badge/Built%20with-Claude%20Code-D97757?logo=claude&logoColor=white" alt="Built with Claude Code"></a>
</p>
