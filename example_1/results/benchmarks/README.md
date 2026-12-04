# Benchmarks of Example 1

The scores of the three neural networks on the 60 women of the sealed test (30 with a suspicious region, 30 without;
64 target regions), from which the network rows of Table 1 of [the paper](https://www.alphaxiv.org/abs/2612.post-learning-era) are computed. The table is reproduced in the
[README of the example](../../README.md#results-on-the-sealed-test). The code that produced these files is in
[../../code/networks/](../../code/networks/) and [../../code/scoring/](../../code/scoring/).

<sub>[← back to the results](../README.md)</sub>

## Files

| File | Contents | Row of Table 1 |
|---|---|---|
| [nnunet/test_summary.json](nnunet/test_summary.json) | nnU-Net at its own operating point (every connected component of its segmentation is a flagged region): the errors, the women's AUC and the region FROC | nnU-Net |
| [nnunet/test_regions.json](nnunet/test_regions.json) | The regions, the women's scores and the FROC curve behind that summary | |
| [gmic.json](gmic.json) | GMIC (5 released models, averaged): the women's AUC, the score of each woman, and the women missed and falsely flagged at a threshold of 0.5 | GMIC, AUC |
| [gmic_trainthr.json](gmic_trainthr.json) | GMIC at the threshold set on the training women: women missed and falsely flagged, on the training and on the test women | GMIC, women |
| [hdogreg.json](hdogreg.json) | HDoGReg (INbreast weights) with every cluster kept: target regions missed, false regions, women missed and falsely flagged, the women's AUC and the region FROC | HDoGReg, AUC |
| [hdogreg_trainthr.json](hdogreg_trainthr.json) | HDoGReg at the threshold set on the training women: the same errors, on the training and on the test women | HDoGReg, regions and women |

The threshold of GMIC and of HDoGReg is the highest threshold that misses no training woman with a suspicious region
(`rule` and `threshold` in the two `*_trainthr.json` files).

## From the files to Table 1

The percentages of the table are the counts below divided by their totals. A flagged region is false when it finds
no target region, so the flagged regions are the target regions found plus the false regions.

| Row | Target regions not found | False regions, of the flagged | Women missed | Women falsely flagged | AUC |
|---|---|---|---|---|---|
| nnU-Net | `regions_not_found` 28 of 64 (44%) | `false_regions` 131 of 131 + 36 (78%) | `women_missed` 7 of 30 (23%) | `women_false` 3 of 30 (10%) | `women_auc` 0.835 |
| GMIC | – | – | `test.women_missed` 1 of 30 (3%) | `test.women_false` 16 of 30 (53%) | `women_auc` 0.92 |
| HDoGReg | `test.target_regions_missed` 18 of 64 (28%) | `test.false_regions_per_recent_image` 1.608 on 120 images, which is 193 regions, of 193 + 46 (81%) | `test.women_missed` 0 of 30 | `test.women_false` 15 of 30 (50%) | `women_auc` 0.728 |

GMIC is scored on women only (a woman's score is her highest predicted probability of malignancy), so it has no
region errors. The training time of nnU-Net in the table is in the
[README of its code](../../code/networks/nnunet/README.md).

---

<p align="center">
  <a href="https://claude.com/claude-code"><img src="https://img.shields.io/badge/Built%20with-Claude%20Code-D97757?logo=claude&logoColor=white" alt="Built with Claude Code"></a>
</p>
