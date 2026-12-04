<div align="center">

# The Post-Learning Era Has Arrived

### Design of Nonlinear Imaging Operators by Mathematical Reasoning at Scale

**Diego Marcondes** &nbsp;·&nbsp; **Ulisses Braga-Neto**

<sub>The Australian National University &nbsp;·&nbsp; Texas A&M University</sub>

**[Read the paper](https://arxiv.org/abs/2612.05644)**

[The framework](#the-ai-morphologist) &nbsp;·&nbsp;
[The two examples](#the-two-examples) &nbsp;·&nbsp;
[Main files](#main-files) &nbsp;·&nbsp;
[Repository map](#repository-map) &nbsp;·&nbsp;
[How to read a run](#how-to-read-a-run) &nbsp;·&nbsp;
[Citation](#citation)

</div>

<p align="center">
  <img src="figures/fig1_framework.png" width="860" alt="The AI-Morphologist: a director agent designs an image operator, four independent reviewers review it in rounds, an author decides when to stop, and a writer then explains, proves and corrects the final operator before the sealed test and the benchmark.">
</p>
<p align="center"><em>The AI-Morphologist (Figure 1 of the paper).</em></p>

---

This repository is the record of the two lab runs reported in the paper. It holds every prompt the agents received,
the code that ran and sandboxed them, the lab folders as the agents left them (notes, scripts, reports, operators),
the reviews, rebuttals and replies of every round, the writers' reports, the transcripts and logs, and the scores on
the sealed test sets. In the code, logs and transcripts, the paths of the machines and the account identifiers were
replaced by placeholders (`/home/user`, `/lab`, `/lab_writer`, `<repo>`, `USER`, `PROJECT`). The usage notices and
the session metadata of the account were removed from the transcripts and logs; where a notice stood, the text reads
`[usage message removed]` or `[usage figures removed]`.

## Contents

- [The AI-Morphologist](#the-ai-morphologist)
- [The two examples](#the-two-examples)
- [Main files](#main-files)
- [Repository map](#repository-map)
- [How to read a run](#how-to-read-a-run)
- [Time and price](#time-and-price)
- [Data and licences](#data-and-licences)
- [Citation](#citation)

## The AI-Morphologist

The AI-Morphologist is a lab of AI agents that designs an image operator by mathematical reasoning, with no trained
models. A **director** agent studies the images, states a model of them and derives the operator from the model,
helped by agents that do its computing and review the literature. Four independent **reviewers** then read its report
and operator: a mathematician (M), an empiricist who re-runs and re-measures (E), a proposer of bolder ideas (P) and a
specialist of the application domain (S). The director answers them in a rebuttal, the reviewers reply, and an author
decides whether another round starts.

When the lab ends, an independent **writer** explains and proves each step of the final operator, checks its
assumptions on the data, corrects it and states where it is expected to fail. Its report is reviewed by another
agent and finished. The final operator is then evaluated on a sealed test set, whose results the lab never sees and
the writer sees only after its final version is frozen, and it is compared with neural networks.

## The two examples

| | [Example 1: mammography](example_1/) | [Example 2: landmines](example_2/) |
|---|---|---|
| **Problem** | Suspicious clusters of calcifications in screening mammograms | Surface-laid landmines in drone frames, visible and thermal |
| **Data** | Cyprus Breast Micro-Calcifications dataset: 38 women for the lab, 60 sealed for the test | AMLID: 217 January frames for the lab, 880 May frames sealed for the test |
| **Rounds** | 2 | 3 |
| **Final operator** | Mathematical morphology, then a-contrario statistics | Image geometry, then statistics of each frame's own extremes |
| **On the sealed test** | No woman with a suspicious region missed; 78% of the target regions found; AUC 0.932 | Average precision 0.868, against 0.877 for the best network |
| **Reasoning time and price** | 12.5 h, US$ 653 | 11.5 h, US$ 656 |
| **Details** | [example_1/README.md](example_1/README.md) | [example_2/README.md](example_2/README.md) |

## Main files

| | Example 1 | Example 2 |
|---|---|---|
| **Director prompt** | [LAB_PROMPT.md](example_1/prompts/LAB_PROMPT.md) | [LAB_PROMPT.md](example_2/prompts/LAB_PROMPT.md) |
| **Problem description** | [PROBLEM.md](example_1/prompts/PROBLEM.md) | [PROBLEM.md](example_2/prompts/PROBLEM.md) |
| **Reviewer prompts** | [M and E](example_1/prompts/REVIEWER_M_E.md) · [P](example_1/prompts/REVIEWER_P.md) · [S](example_1/prompts/REVIEWER_S.md) | [M and E](example_2/prompts/REVIEWER_M_E.md) · [P](example_2/prompts/REVIEWER_P.md) · [S](example_2/prompts/REVIEWER_S.md) |
| **Writer prompts** | [writer](example_1/prompts/WRITER_PROMPT.md) · [its reviewer](example_1/prompts/WRITER_REVIEWER_PROMPT.md) | [writer](example_2/prompts/WRITER_PROMPT.md) · [its reviewer](example_2/prompts/WRITER_REVIEWER_PROMPT.md) |
| **Round 1** | [report](example_1/results/round_1/FINAL_REPORT.md) · [reviews](example_1/results/round_1/reviews/) · [rebuttal](example_1/results/round_1/RESPONSE_1.md) · [operator](example_1/results/round_1/final_operator/) | [report](example_2/results/round_1/FINAL_REPORT.md) · [reviews](example_2/results/round_1/reviews/) · [rebuttal](example_2/results/round_1/RESPONSE_1.md) · [operator](example_2/results/round_1/final_operator/) |
| **Round 2** | [report](example_1/results/round_2/FINAL_REPORT.md) · [reviews](example_1/results/round_2/reviews/) · [rebuttal](example_1/results/round_2/RESPONSE_2.md) · [operator](example_1/results/round_2/final_operator/) | [report](example_2/results/round_2/FINAL_REPORT.md) · [reviews](example_2/results/round_2/reviews/) · [rebuttal](example_2/results/round_2/RESPONSE_2.md) · [operator](example_2/results/round_2/final_operator/) |
| **Round 3** | | [report](example_2/results/round_3/FINAL_REPORT.md) · [reviews](example_2/results/round_3/reviews/) · [rebuttal](example_2/results/round_3/RESPONSE_3.md) · [operator](example_2/results/round_3/final_operator/) |
| **Writer's report** | [REPORT.pdf](example_1/results/writer/REPORT.pdf) (59 pages) | [REPORT.pdf](example_2/results/writer/REPORT.pdf) (27 pages) |
| **Condensed report** | [CONDENSED_REPORT.pdf](example_1/condensed_report/CONDENSED_REPORT.pdf) | [CONDENSED_REPORT.pdf](example_2/condensed_report/CONDENSED_REPORT.pdf) |
| **Review of the writer's report** | [REVIEW.md](example_1/results/writer_review/REVIEW.md) · [response](example_1/results/writer_final/RESPONSE.md) · [changes](example_1/results/writer_final/CHANGES.md) | [REVIEW.md](example_2/results/writer_review/REVIEW.md) · [response](example_2/results/writer_final/RESPONSE.md) · [changes](example_2/results/writer_final/CHANGES.md) |
| **Final operator** | [operator/](example_1/results/writer_final/operator/) | [operator/](example_2/results/writer_final/operator/) |
| **Sealed-test results** | [test/](example_1/results/writer/test/) | [test/](example_2/results/writer/test/) |
| **Post-hoc analysis** | [code](example_1/code/posthoc/) · [scores](example_1/results/posthoc/) | |
| **Neural-network benchmarks** | [networks/](example_1/code/networks/) | [networks/](example_2/code/networks/) |
| **Orchestration and sandbox** | [orchestration/](example_1/code/orchestration/) · [sandbox/](example_1/code/sandbox/) | [orchestration/](example_2/code/orchestration/) · [sandbox/](example_2/code/sandbox/) |
| **Scoring** | [scoring/](example_1/code/scoring/) | [scoring/](example_2/code/scoring/) |
| **Time and price** | [accounting/](example_1/code/accounting/) | [accounting/](example_2/code/accounting/) |
| **Transcripts and logs** | [transcripts/](example_1/results/transcripts/) · [logs/](example_1/results/logs/) | [transcripts/](example_2/results/transcripts/) · [logs/](example_2/results/logs/) |

## Repository map

```text
.
├── README.md
├── figures/                 figures of the paper, as shown in these pages
├── example_1/               Example 1: mammographic calcification detection
│   ├── prompts/             every prompt the agents received
│   ├── data/                how to obtain the data, the split and the checksums
│   ├── code/                orchestration, sandbox, data preparation, scoring, networks, accounting, post-hoc analysis
│   ├── condensed_report/    a condensed version of the writer's report
│   └── results/             the lab folder, the rounds, the writer's work, transcripts, logs and test scores
└── example_2/               Example 2: landmine detection in drone images
    ├── prompts/
    ├── data/
    ├── code/
    ├── condensed_report/
    └── results/
```

Both examples have the same layout. Inside `results/`:

| Folder | Contents |
|---|---|
| `lab/` | The lab folder as the agents left it: notes, scripts, figures, reports, operators, reviews, rebuttals and replies |
| `round_<r>/` | The director's report and operator at the end of round r, with the four reviews, the rebuttal and the replies |
| `writer/` | The writer's report, operator, scripts, figures and notes, and the sealed-test results in `writer/test/` |
| `writer_review/` | The review of the writer's report, with the reviewer's own scripts |
| `writer_final/` | The writer's final report and operator, as they were before the test |
| `transcripts/` | The transcript of every agent, helpers included |
| `logs/` | The orchestration log, the proxy log and the error logs |

## How to read a run

1. Start with the **prompts**: the director prompt and the problem description say what the lab was asked to do.
2. Read the **report of round 1** (`results/round_1/FINAL_REPORT.md`): the director's model of the images and the
   operator derived from it.
3. Read the four **reviews** in `results/round_1/reviews/` (`REVIEW_<M|E|P|S>_1.md`), the director's **rebuttal**
   (`RESPONSE_1.md`) and the reviewers' **replies** (`REVIEW_<M|E|P|S>_1_reply1.md`).
4. Follow the next rounds in the same way.
5. Read the **writer's report** (`results/writer/REPORT.pdf`): the theory of the final operator, its proofs, its
   constants, where it is expected to fail and, in its last section, the results on the sealed test.
6. To go deeper, the lab's working notes and scripts are in `results/lab/`, and what each agent did, step by step, is
   in `results/transcripts/`.

## Time and price

The reasoning hours and the prices in the paper's tables are computed from the transcripts by the script
`code/accounting/run_accounting.py` of each example; the definitions, the commands and the numbers are in
[example_1/code/accounting/](example_1/code/accounting/README.md) and
[example_2/code/accounting/](example_2/code/accounting/README.md).

## Data and licences

The datasets are public and are not stored here; each `data/` folder says how to obtain them and gives the split and
the checksums.

| | Dataset | Licence | Instructions |
|---|---|---|---|
| Example 1 | Cyprus Breast Micro-Calcifications dataset (Loizidou et al.), Zenodo record 14859694 | CC BY 4.0 | [example_1/data/README.md](example_1/data/README.md) |
| Example 2 | AMLID (Gallagher and Oughton), Zenodo record 18001447 | CC BY 4.0 | [example_2/data/README.md](example_2/data/README.md) |

Image excerpts of these datasets appear in the figures, reports and notes of this repository, under the same licence.

The code of this repository is released under the [MIT licence](LICENSE).

## Citation

```bibtex
@misc{marcondes2026postlearning,
  author        = {Marcondes, Diego and Braga-Neto, Ulisses},
  title         = {The Post-Learning Era Has Arrived: Design of Nonlinear Imaging Operators by Mathematical Reasoning at Scale},
  year          = {2026},
  eprint        = {2612.05644},
  archivePrefix = {arXiv},
  primaryClass  = {cs.CV},
  url           = {https://arxiv.org/abs/2612.05644}
}
```

---

<p align="center">
  <a href="https://claude.com/claude-code"><img src="https://img.shields.io/badge/Built%20with-Claude%20Code-D97757?logo=claude&logoColor=white" alt="Built with Claude Code"></a>
</p>