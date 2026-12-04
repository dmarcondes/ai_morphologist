# Data of Example 2

**Source.** AMLID, a dataset of drone frames of landmines on the ground (Gallagher and Oughton, 2025,
arXiv:2512.18738), Zenodo record 18001447, licence CC BY 4.0. Each frame is one capture: a visible image and a thermal
image registered to it, kept at 11 fusion levels, with boxes of four classes of mine (anti-personnel or anti-tank,
plastic or metal). Cite the dataset as its Zenodo record asks.

<sub>[← back to Example 2](../README.md)</sub>

The images are not stored here: Zenodo is their permanent home. Download the archive from the record, check it against
`AMLID.7z.md5`, extract it, and run `../code/data_preparation/amlid_prepare.py` on the extracted folder; the prepared
units can be checked against `dataset_sha256.txt`.

| File | Contents |
|---|---|
| `AMLID.7z.md5` | MD5 of the archive |
| `dataset_sha256.txt` | SHA-256 of every file of the prepared units (`train/<unit>/` and `test/<unit>/`) |
| `split.json` | `train`: the 217 training units; `test`: each of the 880 test units and its source in the archive; `train_sources`: the source of each training unit; `left_out`: the 9 frames left out; `box_mismatch`: frames whose boxes differ between fusion levels (none) |

Each unit holds `rgb.npy` (the visible image, level 0), `lwir.npy` (the thermal display image, level 100, grey or in
the colour palette, as delivered), `frame.json` (size, month, time of day) and `frame_target.npz` (the boxes and their
classes, which the lab and the scorer read; the operators are never given them).

**Training set (the lab).** Every January frame, `f0001`–`f0217`: three flights (morning, noon, afternoon), 1,763
boxes (399 anti-personnel, 1,364 anti-tank).

**Test set (sealed).** Every May frame, `t001`–`t880`: 235 morning, 354 noon and 291 afternoon frames, 8,715 boxes
(2,241 anti-personnel, 6,474 anti-tank). They were never given to the lab, its reviewers, the writer or the writer's
reviewer; the organiser ran and scored the operators on them after the writer's final version was frozen. Nine May noon frames exist in the archive only at
fusion level 40 and are left out.

**Repeated frames.** 66 of the 880 test frames are 22 images each present three
times, with identical visible and thermal pixels (for example `t255`, labelled noon, and `t722`, labelled afternoon).
None repeats a training frame. The test keeps the frames as delivered, so these 22 images count three times in every
method's scores.

---

<p align="center">
  <a href="https://claude.com/claude-code"><img src="https://img.shields.io/badge/Built%20with-Claude%20Code-D97757?logo=claude&logoColor=white" alt="Built with Claude Code"></a>
</p>
