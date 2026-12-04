#!/bin/bash
# Organiser, on the AUTHOR'S ORDER only: the sealed test of the lab's frozen operators and the writer's, results to the
# writer's writer/test/, then TEST_READY (the writer adds its test section).
# Usage: run_sealed_test.sh <config.json>   (the deployed config: /home/user/organiser/config.json)
set -e
CFG="$1"; cfg() { python3 -c "import json;print(json.load(open('$CFG'))['$1'])"; }
HERE="$(cd "$(dirname "$0")" && pwd)"
ST=$(cfg state); W=$(cfg writer_root)/writer; T=$W/test; TEST=/home/user/labs/datasets/AMLID/prepared/test
[ -f "$ST/TEST_READY" ] && { echo "TEST_READY exists: the test was already given"; exit 1; }
PH=$(python3 -c "import json;print(json.load(open('$ST/orch_state.json'))['phase'])" 2>/dev/null || true)
[ "$PH" = test_gate ] || { echo "the orchestrator is not waiting for the test (phase: ${PH:-none})"; exit 1; }
for n in lab_final writer; do [ -d "$ST/frozen/$n" ] || { echo "no frozen operator $ST/frozen/$n"; exit 1; }; done
mkdir -p "$T"
# three frames at once: three operators at their 4 GB limit fit in the machine's memory
python3 -B "$HERE/run_test.py" "$CFG" "$TEST" "$T" --par 3 > "$ST/sealed_test.log" 2>&1 || { echo "the sealed test failed: see $ST/sealed_test.log (TEST_READY not written; re-run this script, finished operators are kept)"; exit 1; }
ls -d "$T"/lab_round_* >/dev/null 2>&1 && [ -f "$T/lab_final/summary.json" ] && [ -f "$T/writer/summary.json" ] || { echo "results missing in $T (TEST_READY not written)"; exit 1; }
cat > "$T/README.md" <<'MD'
# Sealed-test results (880 frames)

Each operator was run once on the 880 sealed frames by the organiser, as on the lab's frames (one fresh process per
frame, sandboxed, the two images and the metadata only), and its errors counted as `PROBLEM.md` counts them.

| Folder | Operator |
|---|---|
| `lab_round_<r>/` | the lab's operator at the end of round r |
| `lab_final/` | the lab's final operator |
| `writer/` | your final operator, as frozen after your response to the review |
| `cases/` | for every frame on which your operator made an error: the two images, the metadata and the targets |

In each operator's folder: `summary.json` (the three kinds of error at the operator's own threshold, never added
together; crashes, time, memory), `errors_by_frame.csv`, `test_scores.json` (threshold-free measures over all scores:
average precision, and the share of mines found at 0.1 to 4 false points per frame), `outputs/` (the answers, one
file per frame) and `logs/`.
MD
date -Is > "$ST/TEST_READY"
echo "sealed test done"
