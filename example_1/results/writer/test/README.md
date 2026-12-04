# Sealed-test results (60 women: 30 with a suspicious region, 30 without; 64 target regions)

Each operator was run once on the 60 sealed women by the organiser, as on the 38 women (one fresh process per woman,
sandboxed, images and metadata only), and its errors counted as `PROBLEM.md` counts them.

| Folder | Operator |
|---|---|
| `round_1/` | the lab's operator at the end of round 1 |
| `lab_final/` | the lab's operator at the end of round 2, which is the lab's final operator (the same files) |
| `writer/` | your final operator, as frozen after your response to the review |
| `cases/` | for every woman on whom your operator made an error: her recent images, their metadata and her targets |

In each operator's folder: `summary.json` (the four kinds of error at the operator's own thresholds, never added
together; crashes, time, memory), `errors_by_woman.csv`, `test_scores.json` (women's AUC; region FROC), `outputs/`
(the answers, one file per image) and `logs/`.
