<div align="center">

# Example 2: Landmine detection in drone images

**Surface-laid landmines in visible and thermal drone frames, detected by an operator designed by the AI-Morphologist**

[The problem](#the-problem) &nbsp;·&nbsp;
[The run](#the-run) &nbsp;·&nbsp;
[The final operator](#the-final-operator) &nbsp;·&nbsp;
[Results](#results-on-the-sealed-test) &nbsp;·&nbsp;
[Main files](#main-files) &nbsp;·&nbsp;
[Folders](#folders)

<sub>[← back to the main page](../README.md) &nbsp;·&nbsp; [Read the paper](https://www.alphaxiv.org/abs/2612.post-learning-era)</sub>

</div>

<p align="center">
  <img src="../figures/fig3_example2_operator.png" width="900" alt="The ten steps of the final operator of Example 2 on one frame of the sealed test set: geometry steps on the visible and thermal images, the alignment of the two cameras, then statistical steps that score every peak against the frame's own background and give each object its probability of being a mine.">
</p>
<p align="center"><em>The final operator applied to one frame of the sealed test set (Figure 3 of <a href="https://www.alphaxiv.org/abs/2612.post-learning-era">the paper</a>).</em></p>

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

Anti-personnel (AP) mines span a few pixels among the many small compact objects on the ground, and the thermal
contrast of a mine changes with the season and the time of day, and can vanish or reverse.

The lab worked on the **AMLID dataset**: drone frames of a field with AP and anti-tank (AT) mines, made of plastic or
metal, from flights in the morning, at noon and in the afternoon. Each frame has a visible image and a thermal image
registered to it, and the mines are labelled by a box. The lab was given the January frames and the test set is the
May frames, so the test also measures robustness to a change of season.

| | Frames | AP boxes | AT boxes |
|---|---|---|---|
| Training set, given to the lab (January) | 217 | 399 | 1,364 |
| Sealed test set (May) | 880 | 2,241 | 6,474 |

The operator receives the two images of a frame and returns scored points and a threshold. A point flags a mine if it
lies inside its box or within 2 pixels of it. Three kinds of error are counted: AP mines not flagged, AT mines not
flagged, and flagged points that match no mine. The full statement is in [prompts/PROBLEM.md](prompts/PROBLEM.md).

## The run

| Stage | What happened | Where |
|---|---|---|
| **Round 1** | The director modelled a mine as a small compact object with a regular rim, seen as edges along a circle in the visible image and as a warmer or colder body in the thermal one | [results/round_1/](results/round_1/) |
| **Round 2** | The director used the regular pattern in which the mines were laid, which a reviewer had reconstructed from the frames, and fixed its statistical model | [results/round_2/](results/round_2/) |
| **Round 3** | The director repaired the scores, relied on the pattern only as far as the mines of a frame follow one, and corrected the residual misalignment of the thermal image | [results/round_3/](results/round_3/) |
| **Writer** | An independent agent checked the theory against the code, corrected constants and one step, and derived the situations in which the operator fails | [results/writer/](results/writer/) |
| **Review of the writer** | Another agent reviewed the writer's report; the writer answered and finished it | [results/writer_review/](results/writer_review/) · [results/writer_final/](results/writer_final/) |
| **Sealed test** | The operators were run on the 880 test frames, and the writer added the test section to its report | [results/writer/test/](results/writer/test/) |
| **Benchmarks** | RF-DETR and YOLO11m trained on the visible images of the same 217 frames | [code/networks/rfdetr_yolo/](code/networks/rfdetr_yolo/) |

## The final operator

The operator has two parts.

**Image geometry.** The colours of each frame are whitened by their covariance, and each pixel votes for the
orientation of its edge or thin line, with a weight that says how rare its contrast is in the frame. A statistic of
the visible image measures how well these orientations follow circles of 13 radii, and a statistic of the thermal
image adds the contrast of a disc against its surround. The thermal image is first aligned with the visible one.

**Statistics.** Each candidate is assessed against the background of its own frame. The peaks of both statistics are
scored by how unusual they are among the frame's own peaks, and a mixture of background and mines, fitted in each
frame, gives each object its probability of being a mine. The regular spacing of the mines is used as further
evidence, as far as the mines of a frame follow a pattern.

The code is in [results/writer_final/operator/](results/writer_final/operator/), and the theory, with the proof of
what each step computes, in the writer's report, [results/writer/REPORT.pdf](results/writer/REPORT.pdf). A
condensed version of the report is in [condensed_report/CONDENSED_REPORT.pdf](condensed_report/CONDENSED_REPORT.pdf).

## Results on the sealed test

<table>
  <thead>
    <tr>
      <th rowspan="3" align="left">Method</th>
      <th colspan="4">Missed by material (%)</th>
      <th colspan="4">Avg. precision by size (px)</th>
      <th colspan="4">All frames</th>
      <th colspan="2">Time (h)</th>
      <th rowspan="3">Price<br>(US$)</th>
    </tr>
    <tr>
      <th colspan="2">AP</th>
      <th colspan="2">AT</th>
      <th rowspan="2">&gt;34</th>
      <th rowspan="2">20–34</th>
      <th rowspan="2">15–20</th>
      <th rowspan="2">&lt;15</th>
      <th rowspan="2">AP<br>(%)</th>
      <th rowspan="2">AT<br>(%)</th>
      <th rowspan="2">False<br>/frame</th>
      <th rowspan="2">Avg.<br>prec.</th>
      <th rowspan="2">reas.</th>
      <th rowspan="2">run.</th>
    </tr>
    <tr>
      <th>plastic</th>
      <th>metal</th>
      <th>plastic</th>
      <th>metal</th>
    </tr>
  </thead>
  <tbody align="center">
    <tr><td align="left">Lab, round 1</td><td>71</td><td>84</td><td>8.4</td><td>46.1</td><td>0.844</td><td>0.859</td><td>0.838</td><td>0.768</td><td>77</td><td>14.4</td><td>0.38</td><td>0.833</td><td>1.5</td><td>6.9</td><td>47</td></tr>
    <tr><td align="left">Lab, round 2</td><td>65</td><td>72</td><td>4.9</td><td>34.2</td><td>0.842</td><td>0.873</td><td>0.863</td><td>0.819</td><td>68</td><td>9.5</td><td>0.78</td><td>0.856</td><td>4.6</td><td>13.6</td><td>212</td></tr>
    <tr><td align="left">Lab, round 3</td><td><b>61</b></td><td>67</td><td>3.1</td><td>30.5</td><td>0.837</td><td>0.871</td><td><b>0.871</b></td><td><b>0.878</b></td><td><b>63</b></td><td>7.4</td><td>0.78</td><td>0.867</td><td>8.2</td><td>23.1</td><td>437</td></tr>
    <tr><td align="left">Writer (final)</td><td><b>61</b></td><td><b>66</b></td><td><b>3.0</b></td><td>30.1</td><td>0.843</td><td>0.871</td><td><b>0.871</b></td><td>0.877</td><td><b>63</b></td><td><b>7.3</b></td><td>0.83</td><td>0.868</td><td>11.5</td><td>29.1</td><td>656</td></tr>
    <tr><td colspan="16"></td></tr>
    <tr><td align="left">RF-DETR</td><td>69</td><td>82</td><td>5.4</td><td><b>22.4</b></td><td><b>0.912</b></td><td><b>0.883</b></td><td>0.869</td><td>0.848</td><td>75</td><td>8.0</td><td><b>0.25</b></td><td><b>0.877</b></td><td>–</td><td>0.4</td><td>–</td></tr>
    <tr><td align="left">YOLO11m</td><td>82</td><td>79</td><td>13.6</td><td>44.0</td><td>0.806</td><td>0.779</td><td>0.673</td><td>0.617</td><td>81</td><td>18.4</td><td>0.61</td><td>0.722</td><td>–</td><td>0.3</td><td>–</td></tr>
  </tbody>
</table>

<sub>Errors on the sealed test of Example 2 (Table 2 of <a href="https://www.alphaxiv.org/abs/2612.post-learning-era">the paper</a>). Average precision: area under the precision–recall
curve of all scored points returned, whatever the threshold, pooled over the frames. Size: average precision of all
mines in the frames grouped by the median size of their AT boxes, a proxy of the drone's height. All frames: AP and AT
mines not found (%), flagged points per frame that matched no mine, and average precision of all mines. RF-DETR and
YOLO11m: trained on the visible images of the same 217 frames. Reasoning: cumulative hours during which at least one
agent was generating a reply (tool runs and waits excluded). Running: cumulative wall-clock hours of the lab's work.
Price: estimated list API price up to that round. Networks: training time on one H200 GPU.</sub>

## Main files

| | |
|---|---|
| **Prompts** | [director](prompts/LAB_PROMPT.md) · [problem](prompts/PROBLEM.md) · [reviewers M and E](prompts/REVIEWER_M_E.md) · [reviewer P](prompts/REVIEWER_P.md) · [reviewer S](prompts/REVIEWER_S.md) · [writer](prompts/WRITER_PROMPT.md) · [writer's reviewer](prompts/WRITER_REVIEWER_PROMPT.md) · [the lab's tools](prompts/TOOLS_README.md) |
| **Round 1** | [report](results/round_1/FINAL_REPORT.md) · reviews [M](results/round_1/reviews/REVIEW_M_1.md) [E](results/round_1/reviews/REVIEW_E_1.md) [P](results/round_1/reviews/REVIEW_P_1.md) [S](results/round_1/reviews/REVIEW_S_1.md) · [rebuttal](results/round_1/RESPONSE_1.md) · replies [M](results/round_1/reviews/REVIEW_M_1_reply1.md) [E](results/round_1/reviews/REVIEW_E_1_reply1.md) [P](results/round_1/reviews/REVIEW_P_1_reply1.md) [S](results/round_1/reviews/REVIEW_S_1_reply1.md) · [operator](results/round_1/final_operator/) |
| **Round 2** | [report](results/round_2/FINAL_REPORT.md) · reviews [M](results/round_2/reviews/REVIEW_M_2.md) [E](results/round_2/reviews/REVIEW_E_2.md) [P](results/round_2/reviews/REVIEW_P_2.md) [S](results/round_2/reviews/REVIEW_S_2.md) · [rebuttal](results/round_2/RESPONSE_2.md) · replies [M](results/round_2/reviews/REVIEW_M_2_reply1.md) [E](results/round_2/reviews/REVIEW_E_2_reply1.md) [P](results/round_2/reviews/REVIEW_P_2_reply1.md) [S](results/round_2/reviews/REVIEW_S_2_reply1.md) · [operator](results/round_2/final_operator/) |
| **Round 3** | [report](results/round_3/FINAL_REPORT.md) · reviews [M](results/round_3/reviews/REVIEW_M_3.md) [E](results/round_3/reviews/REVIEW_E_3.md) [P](results/round_3/reviews/REVIEW_P_3.md) [S](results/round_3/reviews/REVIEW_S_3.md) · [rebuttal](results/round_3/RESPONSE_3.md) · replies [M](results/round_3/reviews/REVIEW_M_3_reply1.md) [E](results/round_3/reviews/REVIEW_E_3_reply1.md) [P](results/round_3/reviews/REVIEW_P_3_reply1.md) [S](results/round_3/reviews/REVIEW_S_3_reply1.md) · [operator](results/round_3/final_operator/) |
| **Writer** | [report (PDF, 27 pages)](results/writer/REPORT.pdf) · [condensed version (PDF)](condensed_report/CONDENSED_REPORT.pdf) · [report before the test (source)](results/writer_final/REPORT.tex) · [changes to the operator](results/writer_final/CHANGES.md) · [review](results/writer_review/REVIEW.md) · [response to the review](results/writer_final/RESPONSE.md) |
| **Final operator** | [results/writer_final/operator/](results/writer_final/operator/) |
| **Sealed test** | [results/writer/test/](results/writer/test/) · [errors frame by frame](results/writer/test/frames.csv) |
| **Networks** | [RF-DETR and YOLO11m](code/networks/rfdetr_yolo/) |
| **Time and price** | [the script and its numbers](code/accounting/README.md) |
| **Record** | [orchestration log](results/logs/run.log) · [transcripts](results/transcripts/) · [the lab folder](results/lab/) |

## Folders

| Folder | Contents |
|---|---|
| [prompts/](prompts/) | Every prompt the agents received: director, problem description, the lab's tools, reviewers, organiser messages, writer and writer's reviewer |
| [data/](data/) | How to obtain the dataset, the split and the checksums ([README](data/README.md)) |
| [code/](code/) | Orchestration and sandbox, data preparation, scoring, accounting and neural-network benchmarks ([README](code/README.md)) |
| [results/](results/) | The lab folder, the rounds, the writer's work, the transcripts, the logs and the test scores ([README](results/README.md)) |
| [condensed_report/](condensed_report/) | A condensed version of the writer's report, written by an AI agent from the full report after the run: the model, the operator step by step, the constants, the expected failures and the test, with pointers to the full report |

## Reproduce

The commands run from the folder of the example. `<data>` is a folder outside the repository, for the dataset and what
is derived from it.

**1. The data.** Download the archive from the Zenodo record (see [data/](data/README.md)), check it against
`data/AMLID.7z.md5` and extract it to `<data>/`. Then:

```bash
python3 code/data_preparation/amlid_prepare.py "<data>/landmine_final - Copy" <data>/prepared
```

The prepared units can be checked against `data/dataset_sha256.txt`.

**2. The lab.** As in [Example 1](../example_1/README.md#reproduce): Linux with bubblewrap and systemd, Claude Code
logged in to an account with access to the models of the run, the folders of
[code/orchestration/config.json](code/orchestration/config.json) set to your own, then `launch.sh` with `deploy`,
`build`, `services`, `login`, `prompts`, `check` and `run`. The agents' work is not deterministic, so a new run gives a
different lab, operator and report.

**3. The sealed test.** After the writer's final version is frozen, run every frozen operator on the 880 test frames,
then put the file `TEST_READY` in the state folder so that the writer adds its test section:

```bash
python3 code/scoring/run_test.py code/orchestration/config.json <data>/prepared/test /lab_writer/writer/test
```

**4. Table 2.** The breakdown by material and by size, from the operators' answers in
[results/writer/test/](results/writer/test/) and the networks' points in [results/benchmarks/](results/benchmarks/):
set `DATA` at the top of [code/scoring/table_material_altitude.py](code/scoring/table_material_altitude.py) to
`<data>/prepared/test`, then

```bash
python3 code/scoring/table_material_altitude.py
```

**5. Time and price.** See [code/accounting/](code/accounting/README.md).

**6. The networks.** See [code/networks/rfdetr_yolo/](code/networks/rfdetr_yolo/README.md).

## Models

The director, reviewers M, P and S, the writer and the writer's reviewer ran on Claude Fable 5.2
(`claude-fable-5-2`) with high effort. Reviewer E and the helpers ran on Claude Opus 5.5 (`claude-opus-5-5`). All
agents ran in Claude Code, in a sandbox.

---

<p align="center"><sub><a href="../README.md">← back to the main page</a></sub></p>
<p align="center">
  <a href="https://claude.com/claude-code"><img src="https://img.shields.io/badge/Built%20with-Claude%20Code-D97757?logo=claude&logoColor=white" alt="Built with Claude Code"></a>
</p>
