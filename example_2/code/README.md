# Code of Example 2

This folder holds the code of Example 2: the orchestration of the lab and its sandbox, which are those of Example 1
adapted to frames and to the three kinds of error of [../prompts/PROBLEM.md](../prompts/PROBLEM.md), the preparation of
the dataset, the scoring of the sealed test, the accounting of time and price, and the neural-network benchmarks. The
scripts keep the paths they ran with, written with placeholders: `/home/user` for the home folder, `/lab` and
`/lab_writer` for the agents' working folders, `<repo>` for the repository root, and `USER` and `PROJECT` for the
cluster account. Replace them with your own before running a script.

<sub>[← back to Example 2](../README.md)</sub>

## Folders

| Folder | Contents |
|---|---|
| [orchestration/](orchestration/) | The run of the lab, from the first round to the writer's test section, and the organiser's runs of the operators |
| [sandbox/](sandbox/) | The agents' settings and the rules of their sandbox |
| [data_preparation/](data_preparation/) | From the archive of the dataset to the units the lab and the scorer read |
| [scoring/](scoring/) | The scorer of the problem, the sealed test of the operators and the breakdown of Table 2 |
| [accounting/](accounting/) | Reasoning hours and price from the transcripts ([README](accounting/README.md)) |
| [networks/rfdetr_yolo/](networks/rfdetr_yolo/) | RF-DETR and YOLO11m trained on the 217 training frames ([README](networks/rfdetr_yolo/README.md)) |

## Orchestration

| File | What it does |
|---|---|
| [orchestrate.py](orchestration/orchestrate.py) | Runs the rounds: the director's work, four isolated reviewers, the rebuttal, the isolated replies and the author's gate; then the writer, the writer's reviewer, the freeze of the writer's final version, the test gate and the writer's test section |
| [lab_shell.sh](orchestration/lab_shell.sh) | The bubblewrap sandbox. Modes: director; read-only lab with private writable mounts, for the reviewers and the writer; login |
| [proxy.py](orchestration/proxy.py), [blocklist.txt](orchestration/blocklist.txt), [forward.py](orchestration/forward.py) | The agents' only internet access, filtered by host and logged; ports 80 and 443 and public addresses only |
| [operator_run.py](orchestration/operator_run.py) | Runs a frozen operator once on a set of frames, one fresh sandboxed process per frame, three frames at a time, a frame over 1 minute or 4 GB counted as an empty answer, and counts its three kinds of error frame by frame. Used on the 217 training frames after each round, for the reviewers, on the writer's operator, for the writer's reviewer, and on the 880 test frames |
| [run_compare.py](orchestration/run_compare.py) | What changed in the operator and in its errors since the previous round, or since the lab's final operator for the writer's |
| [build_lab.py](orchestration/build_lab.py) | Builds the lab folder from the prepared training units |
| [check_sandbox.sh](orchestration/check_sandbox.sh) | 25 checks of the sandbox, with no model called |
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

## Sandbox

| File | Contents |
|---|---|
| [lab_settings.json](sandbox/lab_settings.json) | The agents' Claude settings, mounted read-only |
| [WEB_ACCESS.md](sandbox/WEB_ACCESS.md) | Web search is available to every agent; only the hosts where the test data could be found are blocked |
| [REVIEWER_ISOLATION.md](sandbox/REVIEWER_ISOLATION.md) | How a reviewer is kept from reading another reviewer's work of the same round and from changing the lab |

## Data preparation

| File | What it does |
|---|---|
| [amlid_prepare.py](data_preparation/amlid_prepare.py) | From the extracted archive to the units of [../data/split.json](../data/split.json): for each frame the visible and thermal images, its metadata and its boxes |
| [layout_match.py](data_preparation/layout_match.py) | Matches the labelled mine layouts of two frames, from their boxes only; not used by the run |

The commands are in the [Reproduce](../README.md#reproduce) section of the example.

## Scoring

| File | What it does |
|---|---|
| [mines_eval.py](scoring/mines_eval.py) | The three errors of the problem description (a point inside a box or within 2 pixels of it, one to one by score, the kinds never added together), the average precision and the FROC |
| [run_test.py](scoring/run_test.py) | At the test, runs every frozen operator of the lab and the writer's on the 880 test frames with `operator_run.py`, as on the training frames, and puts the results and the writer's error cases in `writer/test/` |
| [score_test.py](scoring/score_test.py) | The threshold-free measures of one operator's run on the test frames |
| [run_sealed_test.sh](scoring/run_sealed_test.sh) | The same test, gated on the orchestrator's state: it runs `run_test.py`, then writes `TEST_READY` |
| [table_material_altitude.py](scoring/table_material_altitude.py) | The columns "Missed by material" and "Avg. precision by size" of Table 2, for the operators and the two `rgb` networks |

The results of the sealed test are in [../results/writer/test/](../results/writer/test/) and those of the networks in
[../results/benchmarks/](../results/benchmarks/).

---

<p align="center">
  <a href="https://claude.com/claude-code"><img src="https://img.shields.io/badge/Built%20with-Claude%20Code-D97757?logo=claude&logoColor=white" alt="Built with Claude Code"></a>
</p>
