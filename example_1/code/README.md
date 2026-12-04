# Code of Example 1

This folder holds the code of Example 1: the orchestration of the lab and its sandbox, the preparation of the dataset,
the scoring of the sealed test, the accounting of time and price, the neural-network benchmarks and the post-hoc
analysis. The scripts keep the paths they ran with, written with placeholders: `/home/user` for the home folder, `/lab`
and `/lab_writer` for the agents' working folders, `<repo>` for the repository root, and `USER` and `PROJECT` for the
cluster account. Replace them with your own before running a script.

<sub>[← back to Example 1](../README.md)</sub>

## Folders

| Folder | Contents |
|---|---|
| [orchestration/](orchestration/) | The run of the lab, from the first round to the writer's test section, and the organiser's runs of the operators |
| [sandbox/](sandbox/) | The agents' settings and the rules of their sandbox |
| [data_preparation/](data_preparation/) | From the archive of the dataset to the units the lab and the scorer read |
| [scoring/](scoring/) | The sealed test of the operators and the measures of Table 1 |
| [accounting/](accounting/) | Reasoning hours and price from the transcripts ([README](accounting/README.md)) |
| [networks/nnunet/](networks/nnunet/) | nnU-Net trained on the 38 training women ([README](networks/nnunet/README.md)) |
| [networks/gmic_hdogreg/](networks/gmic_hdogreg/) | GMIC and HDoGReg with their released weights ([README](networks/gmic_hdogreg/README.md)) |
| [posthoc/](posthoc/) | The writer's operator with an a-contrario merging test, and its scores ([README](posthoc/README.md)) |

## Orchestration

| File | What it does |
|---|---|
| [orchestrate.py](orchestration/orchestrate.py) | Runs the rounds: the director's work, four isolated reviewers, the rebuttal, the isolated replies and the author's gate; then the writer, the writer's reviewer, the freeze of the writer's final version, the test gate and the writer's test section |
| [lab_shell.sh](orchestration/lab_shell.sh) | The bubblewrap sandbox. Modes: director; read-only lab with private writable mounts, for the reviewers and the writer; login |
| [proxy.py](orchestration/proxy.py), [blocklist.txt](orchestration/blocklist.txt), [forward.py](orchestration/forward.py) | The agents' only internet access, filtered by host and logged |
| [operator_run.py](orchestration/operator_run.py) | Runs a frozen operator once on a set of women, one fresh sandboxed process per woman, and counts its four kinds of error woman by woman. Used on the 38 training women after each round, for the reviewers, on the writer's operator, for the writer's reviewer, and on the 60 test women |
| [run_compare.py](orchestration/run_compare.py) | What changed in the operator and in its errors since the previous round, or since the lab's final operator for the writer's |
| [build_lab.py](orchestration/build_lab.py) | Builds the lab folder from the prepared units and [../data/lab_women_map.json](../data/lab_women_map.json); with `--verify`, checks every file against a reference copy |
| [check_sandbox.sh](orchestration/check_sandbox.sh) | 21 checks of the sandbox, with no model called: director, two reviewers at once, writer, writer's reviewer and network |
| [launch.sh](orchestration/launch.sh) | The launcher: `deploy`, `build`, `prompts`, `services`, `login`, `check`, `run`, `status`, `stop` |
| [scheduled_launch.sh](orchestration/scheduled_launch.sh) | The launch at a set time, after checking the prompts, the deployed code and the sandbox |
| [fivehour_guard.py](orchestration/fivehour_guard.py) | Pauses the sessions of the run and resumes them later; no process is killed |
| [pgrep_shim.py](orchestration/pgrep_shim.py) | The `pgrep` of the lab's sandbox: a wait loop on `pgrep -f` does not find itself |
| [config.json](orchestration/config.json) | The configuration: folders, models, effort and the maximal number of rounds |

**Order of launch.** `launch.sh deploy`, `build`, `services`, `login`, `prompts`, `check`, `run`. The orchestrator
waits at two kinds of gate. After each round the author decides whether another round starts or the writer does (a
file `GO_round_<r>` or `GO_writer` in the state folder). After the writer's final version is frozen, the organiser
scores the frozen operators on the sealed test with [scoring/run_test.py](scoring/run_test.py), which puts the results
in `writer/test/`, and the file `TEST_READY` lets the writer add its test section.

**Writer.** After the lab's last round, the writer and its reviewer see the lab read-only (`lab/`), the data and
`PROBLEM.md`. Their prompts are in [../prompts/](../prompts/) and their outputs in
[../results/writer/](../results/writer/) and [../results/writer_review/](../results/writer_review/).

## Sandbox

| File | Contents |
|---|---|
| [lab_settings.json](sandbox/lab_settings.json) | The agents' Claude settings, mounted read-only |
| [WEB_ACCESS.md](sandbox/WEB_ACCESS.md) | Web search is available to every agent; only the hosts where the test data could be found are blocked |
| [REVIEWER_ISOLATION.md](sandbox/REVIEWER_ISOLATION.md) | How a reviewer is kept from reading another reviewer's work of the same round and from changing the lab |

## Data preparation

| File | What it does |
|---|---|
| [inventory.py](data_preparation/inventory.py) | Reads the DICOM headers and counts the marks of every image: `inventory.csv` |
| [align_ncc.py](data_preparation/align_ncc.py), [align_check.py](data_preparation/align_check.py) | Measure the shift between each DICOM image and its annotated copy: `alignment_ncc.csv`, `alignment.csv` |
| [extract_targets.py](data_preparation/extract_targets.py) | Converts the radiologists' marks into targets in the pixel coordinates of the DICOM image |
| [cyprus_prepare.py](data_preparation/cyprus_prepare.py) | Writes the units of [../data/units.json](../data/units.json): for each image the array, its metadata and its target masks |

The commands are in the [Reproduce](../README.md#reproduce) section of the example.

## Scoring

| File | What it does |
|---|---|
| [run_test.py](scoring/run_test.py) | At the test, runs every frozen operator of the lab and the writer's on the sealed women with `operator_run.py`, as on the 38 training women, and puts the results and the writer's error cases in `writer/test/` |
| [score_test.py](scoring/score_test.py) | The women's AUC and the region FROC of one run |
| [regions.py](scoring/regions.py) | The matching of regions, the kinds of error, the FROC and the AUC; also scores the nnU-Net predictions |
| [thr_from_training.py](scoring/thr_from_training.py) | The decision threshold of GMIC and of HDoGReg, set on the training women, and their errors on the test women at that threshold |

The results of the sealed test are in [../results/writer/test/](../results/writer/test/) and those of the networks in
[../results/benchmarks/](../results/benchmarks/).

---

<p align="center">
  <a href="https://claude.com/claude-code"><img src="https://img.shields.io/badge/Built%20with-Claude%20Code-D97757?logo=claude&logoColor=white" alt="Built with Claude Code"></a>
</p>
