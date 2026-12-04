<div align="center">

# Example 1: Mammographic calcification detection

**Suspicious clusters of calcifications in screening mammograms, detected by an operator designed by the AI-Morphologist**

[The problem](#the-problem) &nbsp;·&nbsp;
[The run](#the-run) &nbsp;·&nbsp;
[The final operator](#the-final-operator) &nbsp;·&nbsp;
[Results](#results-on-the-sealed-test) &nbsp;·&nbsp;
[Main files](#main-files) &nbsp;·&nbsp;
[Folders](#folders)

<sub>[← back to the main page](../README.md) &nbsp;·&nbsp; [Read the paper](https://www.alphaxiv.org/abs/2612.post-learning-era)</sub>

</div>

<p align="center">
  <img src="../figures/fig2_example1_operator.png" width="900" alt="The nine steps of the final operator of Example 1 on one woman of the training set: four mathematical morphology steps that isolate the candidate calcifications, then statistical tests on each speck, on their clustering, on what is new since the prior exam and on the agreement of the two views.">
</p>
<p align="center"><em>The final operator applied to one woman of the training set (Figure 2 of <a href="https://www.alphaxiv.org/abs/2612.post-learning-era">the paper</a>).</em></p>

---

## Contents

- [The problem](#the-problem)
- [The run](#the-run)
- [The final operator](#the-final-operator)
- [Results on the sealed test](#results-on-the-sealed-test)
- [Main files](#main-files)
- [Folders](#folders)
- [Reproduce](#reproduce)
- [Models](#models)

## The problem

Calcifications are deposits of calcium in the breast that appear as small bright objects in a mammogram. Most are
benign, but clusters of small irregular calcifications, in particular when they follow a duct or are new since the
previous exam, are among the earliest signs of breast cancer.

The lab worked on the **Cyprus Breast Micro-Calcifications dataset**: 100 women, each with four images of one breast,
the craniocaudal (CC) and mediolateral oblique (MLO) views of a recent screening and of the previous one. Half of the
women have a suspicious finding (BI-RADS 4–5), whose regions the radiologists circled; these regions are the targets.

| | Women | With a suspicious region | Target regions |
|---|---|---|---|
| Training set, given to the lab | 38 | 19 | |
| Sealed test set | 60 | 30 | 64 |

The operator receives the four images of a woman and returns the calcifications it finds and the suspicious regions,
each with a score. Four kinds of error are counted: target regions not found, falsely flagged regions, women with a
suspicious region not flagged, and women without one who are flagged. The full statement is in
[prompts/PROBLEM.md](prompts/PROBLEM.md).

## The run

| Stage | What happened | Where |
|---|---|---|
| **Round 1** | The director modelled the images and derived a first operator; four reviewers reviewed it, the director answered and the reviewers replied | [results/round_1/](results/round_1/) |
| **Round 2** | The director rebuilt the operator around the reviewers' diagnosis: the calcification as an object, and the two exams compared through registered objects | [results/round_2/](results/round_2/) |
| **Writer** | An independent agent checked every statement against the code, proved or corrected it, classified every constant and derived where the operator fails | [results/writer/](results/writer/) |
| **Review of the writer** | Another agent reviewed the writer's report; the writer answered and finished it | [results/writer_review/](results/writer_review/) · [results/writer_final/](results/writer_final/) |
| **Sealed test** | The operators were run on the 60 test women, and the writer added the test section to its report | [results/writer/test/](results/writer/test/) |
| **Benchmarks** | nnU-Net, GMIC and HDoGReg on the same test women | [code/networks/](code/networks/) |
| **Post-hoc analysis** | The authors replaced one rule of the clustering step by an a-contrario merging test | [code/posthoc/](code/posthoc/) · [results/posthoc/](results/posthoc/) |

## The final operator

The operator has two parts.

**Mathematical morphology.** The image is smoothed and transformed so that contrast is measured in units of the noise
at each grey level. A white top-hat by a small disc removes the background, and the regional maxima of sufficient
dynamics are kept as candidate specks, at four scales. A diameter opening then discounts the specks that sit on long
structures such as fibres, vessels and ducts, and the specks of one calcified body form one object.

**Statistics.** Most decisions are a-contrario tests, which keep a structure only if its number of false alarms under
a model of chance is small. Each object is scored against the specks of the tissue. The operator then tests whether a
cluster of candidates is closer together than chance allows, whether it is new or has grown since the prior exam, and
whether a cluster in one view is matched in the other view at the same distance from the nipple.

The code is in [results/writer_final/operator/](results/writer_final/operator/), and the theory, with the proof of
what each step computes, in the writer's report, [results/writer/REPORT.pdf](results/writer/REPORT.pdf). A
condensed version of the report is in [condensed_report/CONDENSED_REPORT.pdf](condensed_report/CONDENSED_REPORT.pdf).

## Results on the sealed test

<table>
  <thead>
    <tr>
      <th rowspan="2" align="left">Method</th>
      <th colspan="2">Target regions</th>
      <th colspan="3">Women</th>
      <th colspan="2">Time (h)</th>
      <th rowspan="2">Price<br>(US$)</th>
    </tr>
    <tr>
      <th>not found (%)</th>
      <th>false (%)</th>
      <th>missed (%)</th>
      <th>false (%)</th>
      <th>AUC</th>
      <th>reasoning</th>
      <th>running</th>
    </tr>
  </thead>
  <tbody align="center">
    <tr><td align="left">Lab, round 1</td><td>33</td><td>56</td><td>7</td><td>23</td><td>0.920</td><td>2.0</td><td>6.3</td><td>64</td></tr>
    <tr><td align="left">Lab, round 2</td><td>22</td><td><b>47</b></td><td><b>0</b></td><td>33</td><td>0.932</td><td>7.2</td><td>15.7</td><td>309</td></tr>
    <tr><td align="left">Writer (final)</td><td>22</td><td>48</td><td><b>0</b></td><td>33</td><td>0.932</td><td>12.5</td><td>24.5</td><td>653</td></tr>
    <tr><td align="left">Author intervention (post-hoc)</td><td><b>17</b></td><td>48</td><td><b>0</b></td><td>33</td><td><b>0.938</b></td><td>–</td><td>–</td><td>–</td></tr>
    <tr><td colspan="9"></td></tr>
    <tr><td align="left">nnU-Net</td><td>44</td><td>78</td><td>23</td><td><b>10</b></td><td>0.835</td><td>–</td><td>12.2</td><td>–</td></tr>
    <tr><td align="left">GMIC</td><td>–</td><td>–</td><td>3</td><td>53</td><td>0.920</td><td>–</td><td>–</td><td>–</td></tr>
    <tr><td align="left">HDoGReg</td><td>28</td><td>81</td><td><b>0</b></td><td>50</td><td>0.728</td><td>–</td><td>–</td><td>–</td></tr>
  </tbody>
</table>

<sub>Errors on the sealed test of Example 1 (Table 1 of <a href="https://www.alphaxiv.org/abs/2612.post-learning-era">the paper</a>). AUC: area under the ROC curve of the women's
scores (highest region score of each woman). Reasoning: cumulative hours during which at least one agent was
generating a reply (tool runs and waits excluded). Running: cumulative wall-clock hours of the lab's work. Price:
estimated list API price up to that round. nnU-Net: training time on one H200 GPU.</sub>

## Main files

| | |
|---|---|
| **Prompts** | [director](prompts/LAB_PROMPT.md) · [problem](prompts/PROBLEM.md) · [reviewers M and E](prompts/REVIEWER_M_E.md) · [reviewer P](prompts/REVIEWER_P.md) · [reviewer S](prompts/REVIEWER_S.md) · [writer](prompts/WRITER_PROMPT.md) · [writer's reviewer](prompts/WRITER_REVIEWER_PROMPT.md) · [the lab's tools](prompts/TOOLS_README.md) |
| **Round 1** | [report](results/round_1/FINAL_REPORT.md) · reviews [M](results/round_1/reviews/REVIEW_M_1.md) [E](results/round_1/reviews/REVIEW_E_1.md) [P](results/round_1/reviews/REVIEW_P_1.md) [S](results/round_1/reviews/REVIEW_S_1.md) · [rebuttal](results/round_1/RESPONSE_1.md) · replies [M](results/round_1/reviews/REVIEW_M_1_reply1.md) [E](results/round_1/reviews/REVIEW_E_1_reply1.md) [P](results/round_1/reviews/REVIEW_P_1_reply1.md) [S](results/round_1/reviews/REVIEW_S_1_reply1.md) · [operator](results/round_1/final_operator/) |
| **Round 2** | [report](results/round_2/FINAL_REPORT.md) · reviews [M](results/round_2/reviews/REVIEW_M_2.md) [E](results/round_2/reviews/REVIEW_E_2.md) [P](results/round_2/reviews/REVIEW_P_2.md) [S](results/round_2/reviews/REVIEW_S_2.md) · [rebuttal](results/round_2/RESPONSE_2.md) · replies [M](results/round_2/reviews/REVIEW_M_2_reply1.md) [E](results/round_2/reviews/REVIEW_E_2_reply1.md) [P](results/round_2/reviews/REVIEW_P_2_reply1.md) [S](results/round_2/reviews/REVIEW_S_2_reply1.md) · [operator](results/round_2/final_operator/) |
| **Writer** | [report (PDF, 59 pages)](results/writer/REPORT.pdf) · [condensed version (PDF)](condensed_report/CONDENSED_REPORT.pdf) · [report before the test (source)](results/writer_final/REPORT.tex) · [changes to the operator](results/writer_final/CHANGES.md) · [review](results/writer_review/REVIEW.md) · [response to the review](results/writer_final/RESPONSE.md) |
| **Final operator** | [results/writer_final/operator/](results/writer_final/operator/) |
| **Sealed test** | [results/writer/test/](results/writer/test/) · [the 27 women with an error, case by case](results/writer/test/cases/) |
| **Post-hoc analysis** | [code](code/posthoc/) · [test scores](results/posthoc/scores_test.json) · [training scores](results/posthoc/scores_train.json) |
| **Networks** | [nnU-Net](code/networks/nnunet/) · [GMIC and HDoGReg](code/networks/gmic_hdogreg/) |
| **Time and price** | [the script and its numbers](code/accounting/README.md) |
| **Record** | [orchestration log](results/logs/run.log) · [transcripts](results/transcripts/) · [the lab folder](results/lab/) |

## Folders

| Folder | Contents |
|---|---|
| [prompts/](prompts/) | Every prompt the agents received: director, problem description, the lab's tools, reviewers, organiser messages, writer and writer's reviewer |
| [data/](data/) | How to obtain the dataset, the split, the identifiers of the training and test women, and the checksums ([README](data/README.md)) |
| [code/](code/) | Orchestration and sandbox, data preparation, scoring, accounting, neural-network benchmarks and the post-hoc analysis ([README](code/README.md)) |
| [results/](results/) | The lab folder, the rounds, the writer's work, the transcripts, the logs and the test scores ([README](results/README.md)) |
| [condensed_report/](condensed_report/) | A condensed version of the writer's report, written by an AI agent from the full report after the run: the model, the operator step by step, the constants, the expected failures and the test, with pointers to the full report |

## Reproduce

The commands run from the folder of the example. `<data>` is a folder outside the repository, for the dataset and what
is derived from it.

**1. The data.** Download `Dataset_v3.zip` from the Zenodo record (see [data/](data/README.md)), check it against
`data/zenodo_files.txt` and extract it to `<data>/extracted/`. Then:

```bash
python3 code/data_preparation/inventory.py <data>/extracted/Dataset_v3 <data>/inventory
python3 code/data_preparation/align_ncc.py <data>/extracted/Dataset_v3 <data>/inventory
python3 code/data_preparation/extract_targets.py <data>/extracted/Dataset_v3 <data>/inventory <data>/targets
```

Copy `data/split.json` to `<data>/`, set `C = "<data>"` at the top of `code/data_preparation/cyprus_prepare.py` and run
it: it writes the units of the split to `<data>/prepared/`.

**2. The lab.** The run needs Linux with bubblewrap and systemd, Claude Code logged in to an account with access to the
models of the run, and the folders of [code/orchestration/config.json](code/orchestration/config.json) (`/lab`,
`/lab_writer`, the state folder and the repository) set to your own. Then, with
[code/orchestration/launch.sh](code/orchestration/launch.sh):

```bash
bash code/orchestration/launch.sh deploy
bash code/orchestration/launch.sh build
bash code/orchestration/launch.sh services
bash code/orchestration/launch.sh login
bash code/orchestration/launch.sh prompts
bash code/orchestration/launch.sh check
bash code/orchestration/launch.sh run
```

`build` builds the lab folder from `<data>/prepared/` and [data/lab_women_map.json](data/lab_women_map.json); `check`
runs the 21 checks of the sandbox. After each round the orchestrator waits for the author's decision, a file
`GO_round_<r>` (another round) or `GO_writer` (the writer) in the state folder. The agents' work is not deterministic,
so a new run gives a different lab, operator and report.

**3. The sealed test.** After the writer's final version is frozen, run every frozen operator on the 60 test women,
then put the file `TEST_READY` in the state folder so that the writer adds its test section:

```bash
python3 code/scoring/run_test.py code/orchestration/config.json <data>/prepared/test /lab_writer/writer/test
```

**4. Time and price.** See [code/accounting/](code/accounting/README.md).

**5. The networks and the post-hoc analysis.** See [code/networks/nnunet/](code/networks/nnunet/README.md),
[code/networks/gmic_hdogreg/](code/networks/gmic_hdogreg/README.md) and [code/posthoc/](code/posthoc/README.md).

## Models

The director, reviewers M, P and S, the writer and the writer's reviewer ran on Claude Fable 5.2
(`claude-fable-5-2`) with high effort. Reviewer E and the helpers ran on Claude Opus 5.5 (`claude-opus-5-5`). All
agents ran in Claude Code, in a sandbox.

---

<p align="center"><sub><a href="../README.md">← back to the main page</a></sub></p>
<p align="center">
  <a href="https://claude.com/claude-code"><img src="https://img.shields.io/badge/Built%20with-Claude%20Code-D97757?logo=claude&logoColor=white" alt="Built with Claude Code"></a>
</p>
