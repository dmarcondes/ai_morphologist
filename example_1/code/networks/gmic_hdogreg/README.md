# GMIC and HDoGReg benchmarks of Example 1

Two networks with public weights, used as released, without fine-tuning on these data, and given only the recent
images of each woman:

- **GMIC** (Shen et al., *Medical Image Analysis*, 2021), the five released models averaged. It gives a probability of
  malignancy for each view; a woman's score is her highest one. It does not give regions, so it is scored on women only.
- **HDoGReg** (Marasinou et al., 2023), a micro-calcification detector with the weights trained on INbreast. Its
  calcifications are grouped into regions: three or more calcifications linked within the radius of a disc of 1 cm²,
  the region being their convex hull dilated by 1 mm, with the mean score of its calcifications.

The threshold of each network is the highest one that misses no training woman with a suspicious region, set on the 38
training women. The scripts keep the paths they ran with (`/home/user/...` for the folder of the networks and of the
prepared data, `/lab/data` for the training women); replace them with your own.

<sub>[← back to the code of Example 1](../../README.md)</sub>

## Files

| File | What it does |
|---|---|
| [prep_gmic_any.py](prep_gmic_any.py) | Writes the recent views of a set of women as GMIC inputs (16-bit PNG, chest wall on the left) and GMIC's exam list |
| [gmic_train.sh](gmic_train.sh), [gmic_test.sh](gmic_test.sh) | GMIC on the training women and on the test women, on CPU: cropping, optimal centres and the ensemble of the five models |
| [convert_fpn.py](convert_fpn.py) | Converts HDoGReg's released FPN model into a state dictionary that a current `segmentation_models_pytorch` loads |
| [run_hdogreg_any.py](run_hdogreg_any.py), [run_hdogreg_test.py](run_hdogreg_test.py) | HDoGReg on a set of women: each image is mapped onto INbreast's range of intensities, then the released detector runs with its released parameters; one `.npz` per image with the calcifications and their scores |
| [hdogreg_train_pos.sh](hdogreg_train_pos.sh), [hdogreg_test.sh](hdogreg_test.sh) | HDoGReg on the 19 training women with a suspicious region (all the threshold needs) and on the 60 test women |
| [score_networks_test.py](score_networks_test.py) | Scores GMIC (women) and HDoGReg (regions and women) on the test women with [../../scoring/regions.py](../../scoring/regions.py), every kind of error separately |
| [../../scoring/thr_from_training.py](../../scoring/thr_from_training.py) | The threshold of each network set on the training women, and its errors on the training and test women at that threshold |

## Order

1. Install GMIC and HDoGReg from their authors' releases, with their weights, in one folder (`/home/user/medical_data/networks`
   in the scripts), and a Python environment with PyTorch, `segmentation_models_pytorch`, `albumentations`, SciPy and
   scikit-image (`/home/user/cnn_ref/venv` in the scripts). Run `convert_fpn.py` once from that folder.
2. Training women: `gmic_train.sh` and `hdogreg_train_pos.sh`.
3. Test women: `gmic_test.sh` and `hdogreg_test.sh`.
4. Scores:
   ```bash
   python3 score_networks_test.py gmic
   python3 score_networks_test.py hdogreg
   ```
   ```bash
   python3 ../../scoring/thr_from_training.py gmic
   python3 ../../scoring/thr_from_training.py hdogreg
   ```
   They write `gmic.json`, `hdogreg.json`, `gmic_trainthr.json` and `hdogreg_trainthr.json`. Those of [the paper](https://www.alphaxiv.org/abs/2612.post-learning-era) are in
   [../../../results/benchmarks/](../../../results/benchmarks/), with how Table 1 is read from them.

---

<p align="center">
  <a href="https://claude.com/claude-code"><img src="https://img.shields.io/badge/Built%20with-Claude%20Code-D97757?logo=claude&logoColor=white" alt="Built with Claude Code"></a>
</p>
