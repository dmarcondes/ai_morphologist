# Results of Example 1

This folder holds everything the run of Example 1 produced: the lab folder as the agents left it, the report, operator
and reviews of each round, the writer's work and its review, the transcripts and logs, the scores on the sealed test,
the scores of the neural networks on the same test women, and the scores of the post-hoc analysis.

<sub>[← back to Example 1](../README.md)</sub>

## Folders

| Folder | Contents |
|---|---|
| [lab/](lab/) | The lab folder as the agents left it: notes, scripts, figures, reports, operators, reviews, rebuttals and replies. `lab/organiser_runs/` holds the organiser's runs of the operators as the lab saw them |
| [round_1/](round_1/), [round_2/](round_2/) | The director's report (`FINAL_REPORT.md`) and operator (`final_operator/`) at the end of the round, as frozen, with the four reviews and the replies (`reviews/`) and the rebuttal (`RESPONSE_<r>.md`). `organiser_run/` and `organiser_run.json`: the organiser's run of that operator on the 38 training women, as the sealed test runs it, with its errors woman by woman |
| [lab_final_operator.json](lab_final_operator.json) | The hash of the lab's final operator, that of round 2 |
| [writer/](writer/) | The writer's report (`REPORT.pdf`, `REPORT.tex`, `tex/`), operator, changes to the operator (`CHANGES.md`), response to its reviewer (`RESPONSE.md`), scripts, figures and notes |
| [writer/test/](writer/test/) | The results of the sealed test, described below |
| [writer_first/](writer_first/) | The organiser's run of the writer's first operator on the 38 training women, with what changed against the lab's final operator |
| [writer_review/](writer_review/) | The review of the writer's report (`REVIEW.md`), with the reviewer's own scripts and notes |
| [writer_final/](writer_final/) | The writer's final version as frozen before the test: report (`REPORT.tex`), operator, changes and response; `REPORT_with_test.tex` is the report with its test section |
| [transcripts/](transcripts/) | The transcript of every agent: `director_*`, `review_<r>_first_<M,E,P,S>_*`, `review_<r>_reply_<M,E,P,S>_*`, `writer_*` and `wreview_*`. `transcripts/sessions/` holds every session, helpers included |
| [logs/](logs/) | The orchestration log (`run.log`), the proxy's log (`proxy.log`) and its record of every request (`fetch_log.jsonl`), the error logs (`*.err`), the log of the scheduled launch and the hashes of the prompts (`prompts.sha256`) |
| [benchmarks/](benchmarks/) | The scores of nnU-Net, GMIC and HDoGReg on the 60 test women ([README](benchmarks/README.md)) |
| [posthoc/](posthoc/) | The scores of the writer's operator as tested and with the a-contrario merging test, on the test women (`scores_test.json`) and on the training women (`scores_train.json`), under two matching rules; the code is in [../code/posthoc/](../code/posthoc/README.md) |

## Sealed test

The test set has 60 women, 30 with a suspicious region and 30 without, and 64 target regions. Each operator was run
on them by the organiser as on the 38 training women: one fresh process per woman, in a sandbox, with her images and
their metadata only. The errors are counted as `PROBLEM.md` counts them.

| Folder | Operator |
|---|---|
| [writer/test/round_1/](writer/test/round_1/) | The lab's operator at the end of round 1 |
| [writer/test/lab_final/](writer/test/lab_final/) | The lab's operator at the end of round 2, which is the lab's final operator |
| [writer/test/writer/](writer/test/writer/) | The writer's final operator |
| [writer/test/cases/](writer/test/cases/) | The 27 women on whom the writer's operator made an error |

Each operator's folder holds `summary.json` (the four kinds of error at the operator's own thresholds, never added
together; crashes, time and memory), `errors_by_woman.csv` (the same, woman by woman), `test_scores.json` (the women's
AUC and the region FROC), `test_regions.json` (the regions and scores behind them) and `logs/` (time, memory and
printed output for each woman).

---

<p align="center">
  <a href="https://claude.com/claude-code"><img src="https://img.shields.io/badge/Built%20with-Claude%20Code-D97757?logo=claude&logoColor=white" alt="Built with Claude Code"></a>
</p>
