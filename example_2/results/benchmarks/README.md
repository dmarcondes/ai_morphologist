# Benchmarks of Example 2

The scores of the six networks on the 880 May frames of the sealed test (2,241 anti-personnel and 6,474 anti-tank
mines), and the breakdown by material and by size of Table 2 of [the paper](https://www.alphaxiv.org/abs/2612.post-learning-era), for the operators and the two `rgb`
networks. The table is reproduced in the [README of the example](../../README.md). The code that produced these files is
in [../../code/networks/rfdetr_yolo/](../../code/networks/rfdetr_yolo/) and
[../../code/scoring/](../../code/scoring/).

<sub>[← back to the results](../README.md)</sub>

## Files

| File | Contents |
|---|---|
| `<run>/run.json` | The run: network, input, threshold, epochs, image size, numbers of frames, training and prediction time in seconds |
| `<run>/scores_test.json` | The three errors at the network's threshold, never added together, the average precision, the FROC and the share of mines found at 0.1, 0.27, 0.36, 0.5 and 1 false point per frame |
| `rfdetr_rgb/points_test.npz`, `yolo_rgb/points_test.npz` | The answer points `[y, x, score]` of the two `rgb` networks on each test frame |
| [summary_test.md](summary_test.md), [summary_train.md](summary_train.md) | The six networks side by side, on the test frames and on the 217 training frames |
| [material_altitude.json](material_altitude.json) | For the lab's operators of rounds 1–3, the writer's and the two `rgb` networks: the mines not found by material, and the errors and average precision by the median size of the frame's AT boxes |

The runs are `rfdetr_rgb`, `rfdetr_lwir`, `rfdetr_fuse30`, `yolo_rgb`, `yolo_lwir` and `yolo_fuse30`.

## From the files to Table 2

- **All frames.** From `scores_test.json` of `rfdetr_rgb` and `yolo_rgb`: the AP and AT mines not found, divided by
  2,241 and 6,474; the false points, divided by 880 frames; the average precision. For the operators, the same from
  `summary.json` and `test_scores.json` in [../writer/test/](../writer/test/).
- **Missed by material.** `material` in `material_altitude.json`: for each method, the mines not found and the mines of
  each kind (`ap_plastic`, `ap_metal`, `at_plastic`, `at_metal`).
- **Average precision by size.** `P5`, `P10`, `P15` and `P20` in `material_altitude.json`, field `avp`: the
  frames grouped by the median size of their AT boxes, which stands for the drone's height. The groups are the sizes
  above 34 px, 20–34, 15–20 and below 15 px of the table.
- **Running time.** `train_seconds` in `run.json`.

[../../code/scoring/table_material_altitude.py](../../code/scoring/table_material_altitude.py) recomputes
`material_altitude.json` from the operators' answers in [../writer/test/](../writer/test/), the networks' points and the
prepared test frames.

---

<p align="center">
  <a href="https://claude.com/claude-code"><img src="https://img.shields.io/badge/Built%20with-Claude%20Code-D97757?logo=claude&logoColor=white" alt="Built with Claude Code"></a>
</p>
