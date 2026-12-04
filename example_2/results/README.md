# Results of Example 2

This folder holds everything the run of Example 2 produced: the lab folder as the agents left it, the report, operator
and reviews of each round, the writer's work and its review, the transcripts and logs, the results of the sealed test
and the scores of the neural networks on the same test frames.

<sub>[← back to Example 2](../README.md)</sub>

## Folders

| Folder | Contents |
|---|---|
| [lab/](lab/) | The lab folder as the agents left it: notes, scripts, figures, reports, operators, reviews, rebuttals and replies. `lab/organiser_runs/` holds the organiser's runs of the operators as the lab saw them |
| [round_1/](round_1/), [round_2/](round_2/), [round_3/](round_3/) | The director's report (`FINAL_REPORT.md`) and operator (`final_operator/`) at the end of the round, as frozen, with the four reviews and the replies (`reviews/`) and the rebuttal (`RESPONSE_<r>.md`). `organiser_run/` and `organiser_run.json`: the organiser's run of that operator on the 217 training frames, as the sealed test runs it, with its errors frame by frame |
| [lab_final_operator.json](lab_final_operator.json) | The hash of the lab's final operator, that of round 3 |
| [writer/](writer/) | The writer's report (`REPORT.pdf`, `REPORT.tex`), operator, changes to the operator (`CHANGES.md`), response to its reviewer (`RESPONSE.md`), scripts, figures and notes |
| [writer/test/](writer/test/) | The results of the sealed test, described below |
| [writer_first/](writer_first/) | The organiser's run of the writer's first operator on the 217 training frames, with what changed against the lab's final operator |
| [writer_review/](writer_review/) | The review of the writer's report (`REVIEW.md`), with the reviewer's own scripts and notes |
| [writer_final/](writer_final/) | The writer's final version as frozen before the test: report (`REPORT.tex`), operator, changes and response; `REPORT_with_test.tex` is the report with its test section |
| [transcripts/](transcripts/) | The transcript of every agent: `director_*`, `review_<r>_first_<M,E,P,S>_*`, `review_<r>_reply_<M,E,P,S>_*`, `writer_*` and `wreview_*`. `transcripts/sessions/` holds every session, helpers included |
| [logs/](logs/) | The orchestration log (`run.log`), the proxy's log (`proxy.log`) and its record of every request (`fetch_log.jsonl`), the error logs (`*.err`), the log of the scheduled launch and the hashes of the prompts (`prompts.sha256`) |
| [benchmarks/](benchmarks/) | The scores of RF-DETR and YOLO11m on the 880 test frames, and the breakdown of Table 2 by material and size ([README](benchmarks/README.md)) |

## Sealed test

The test set has the 880 May frames, 235 in the morning, 354 at noon and 291 in the afternoon, with 2,241
anti-personnel and 6,474 anti-tank mines. Each operator was run on them by the organiser as on the 217 training
frames: one fresh process per frame, in a sandbox, with its two images and its metadata only, within the limits of
`PROBLEM.md`. The errors are counted as `PROBLEM.md` counts them.

| Folder | Operator |
|---|---|
| [writer/test/round_1/](writer/test/round_1/) | The lab's operator at the end of round 1 |
| [writer/test/round_2/](writer/test/round_2/) | The lab's operator at the end of round 2 |
| [writer/test/lab_final/](writer/test/lab_final/) | The lab's operator at the end of round 3, which is the lab's final operator |
| [writer/test/writer/](writer/test/writer/) | The writer's final operator |

Each operator's folder holds `summary.json` (the three kinds of error at the operator's own threshold, never added
together; crashes, time and memory), `errors_by_frame.csv` (the same, frame by frame), `test_scores.json` (the
average precision, the FROC and the share of mines found at given numbers of false points per frame), `outputs/` (the
answer of each frame: its points and threshold) and `logs/` (time, memory and printed output for each frame).
[writer/test/frames.csv](writer/test/frames.csv) gives the time of day and size of each test frame.

---

<p align="center">
  <a href="https://claude.com/claude-code"><img src="https://img.shields.io/badge/Built%20with-Claude%20Code-D97757?logo=claude&logoColor=white" alt="Built with Claude Code"></a>
</p>
