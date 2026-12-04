# Sealed-test results (880 May frames: 235 morning, 354 noon, 291 afternoon; 2,241 AP and 6,474 AT boxes)

Each operator was run once on the 880 sealed frames by the organiser, as on the 217 frames (one fresh process per frame,
sandboxed, no network, one thread, the two images and the metadata only, the limits of `PROBLEM.md`), and its errors
counted as `PROBLEM.md` counts them.

| Folder | Operator |
|---|---|
| `round_1/` | the lab's operator at the end of round 1 |
| `round_2/` | the lab's operator at the end of round 2 |
| `lab_final/` | the lab's operator at the end of round 3, which is the lab's final operator (the same files) |
| `writer/` | your final operator, as frozen after your response to the review |
| `frames.csv` | for each test frame: its time of day and size, from its metadata |

In each operator's folder:
- `summary.json`: the three kinds of error at the operator's own threshold, never added together; crashes, time, memory.
- `errors_by_frame.csv`: the same, frame by frame, with the number of AP and AT boxes in the frame and the answer points kept.
- `test_scores.json`: the threshold-free measures of the lab's scorer (average precision, FROC, the share of boxes
  found at given numbers of answer points on no box per frame), and the same three errors.
- `outputs/<id>.npz`: the answers (`mines`, `threshold`); `logs/`: time, memory and printed output per frame.

The test frames' images and boxes are not given.
