#!/usr/bin/env python3
"""Organiser, at the test: threshold-free measures of one operator's run on the sealed frames (run_test.py), from its
saved outputs, with the matching of PROBLEM.md (scoring/mines_eval.py) applied to every answer point whatever its score:
average precision of all mines, and the share of mines found (all, anti-personnel, anti-tank) at 0.1, 0.5, 1, 2 and
4 answer points per frame that found no mine. The three errors at the operator's own threshold are in the run's
summary.json; the kinds are never added together. A frame without a valid answer (errors_by_frame.csv: answered False)
is scored as an empty answer, as in the errors.
Usage: score_test.py <run dir> <test data>      Writes <run dir>/test_scores.json."""
import csv, json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import mines_eval as ME

if __name__ == "__main__":
    run, data = sys.argv[1], sys.argv[2]
    rows = list(csv.DictReader(open(os.path.join(run, "errors_by_frame.csv"))))
    pts, nap, nat = [], 0, 0
    for r in rows:
        u = r["frame"]; tg = np.load(os.path.join(data, u, "frame_target.npz"), allow_pickle=False)
        m = np.zeros((0, 3)); f = os.path.join(run, "outputs", f"{u}.npz")
        if r["answered"] == "True" and os.path.isfile(f): m = np.load(f, allow_pickle=False)["mines"]
        pts += ME.curve_rows(m, tg["boxes"], tg["classes"])
        cls = [str(c) for c in tg["classes"]]; nap += sum(c in ME.AP for c in cls); nat += sum(c in ME.AT for c in cls)
    out = ME.collect(pts, nap, nat, len(rows)); out["frames_without_valid_answer"] = sum(r["answered"] != "True" for r in rows)
    json.dump(out, open(os.path.join(run, "test_scores.json"), "w"), indent=1); print(json.dumps(out))
