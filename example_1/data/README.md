# Data of Example 1

Example 1 uses the **Cyprus Breast Micro-Calcifications dataset** (Loizidou et al.), Zenodo record 14859694, version 3
(2025-02-13), licence CC BY 4.0: Hologic Lorad Selenia mammograms of 100 women, each with a recent and a prior exam in
the craniocaudal (CC) and mediolateral oblique (MLO) views, with the radiologists' marks of the suspicious regions.
The images are not stored in this repository; this folder holds the split, the identifiers of the women and the
checksums. Cite the dataset as its Zenodo record asks.

<sub>[← back to Example 1](../README.md)</sub>

## Obtaining the dataset

The archive is 3.0 GB compressed (10.9 GB uncompressed, 903 files) and Zenodo is its permanent home. Download
`Dataset_v3.zip` from the record and check it against [zenodo_files.txt](zenodo_files.txt) (MD5) and
[dataset_sha256.txt](dataset_sha256.txt) (SHA-256). The scripts in
[../code/data_preparation/](../code/data_preparation/) then rebuild the arrays the lab and the scorer read; the
commands are in the [Reproduce](../README.md#reproduce) section of the example.

## Files

| File | Contents |
|---|---|
| [zenodo_files.txt](zenodo_files.txt) | The files of the Zenodo record, with their sizes and MD5 |
| [dataset_sha256.txt](dataset_sha256.txt) | SHA-256 of the archive, of its README, of four preparation scripts (listed under `tools/`) and of the extracted targets |
| [split.json](split.json) | The split of the women of each group into observation, validation and test (seed 20261113): 10, 10 and 30 women of the 50 without a suspicious finding, and the same of the 50 with one |
| [units.json](units.json) | Each unit (`obs01`–`obs20`, `val01`–`val20`, `tst01`–`tst60`) with its group and patient number in the dataset |
| [lab_women_map.json](lab_women_map.json) | The 38 training women of the lab (`w01`–`w38`): the unit, the group and the patient number of each |

## Training and test sets

| | Women | With a suspicious region | Names |
|---|---|---|---|
| Training set, given to the lab | 38 | 19 | `w01`–`w38` |
| Sealed test set | 60 | 30 | `tst01`–`tst60` |

**Training set.** The 40 observation and validation units of the split less two, `obs07` and `val05`, renamed
`w01`–`w38` in a random order (seed 20261117).

**Test set.** The 60 test units of the split. They were never given to the lab, its reviewers, the writer or the
writer's reviewer; the organiser scored the operators on them after the writer's final version was frozen.

---

<p align="center">
  <a href="https://claude.com/claude-code"><img src="https://img.shields.io/badge/Built%20with-Claude%20Code-D97757?logo=claude&logoColor=white" alt="Built with Claude Code"></a>
</p>
