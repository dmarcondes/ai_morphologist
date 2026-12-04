#!/usr/bin/env python3
"""Organiser, at the test: run every frozen operator on the 880 sealed frames exactly as the organiser's runs on the
lab's frames were made (orchestration/operator_run.py: one fresh process per frame in its own sandbox, no network, one
thread, the operator read-only where its authors saw it, the two images and the metadata only), count the three kinds
of error as PROBLEM.md counts them, score the threshold-free measures (score_test.py), and put the results where the
writer reads them.

Operators (default, from the orchestrator's state folder):
  lab_round_<r>  state/frozen/round_<r>   seen at <lab>/operators/final, with state/frozen/round_<r>_library
  lab_final      state/frozen/lab_final   seen at <lab>/operators/final, with state/frozen/lab_final_library
  writer         state/frozen/writer      seen at <writer root>/writer/operator, with state/frozen/lab_final_library
or a JSON list [{"name", "lab", "op_src", "lib_src", "op_dst"}] given with --operators.

For each operator: <out>/<name>/ with summary.json, errors_by_frame.csv, outputs/, logs/ (operator_run.py), and
test_scores.json (score_test.py). For the writer's operator, <out>/cases/<unit>/: the two images, the metadata and the
targets of every frame on which it made an error. Usage:
  run_test.py <config.json> <test data> <out (the writer's writer/test/)> [--operators ops.json] [--only name ...] [--par 3]
Exits 1 if any operator's run failed or left no summary.json / test_scores.json, or if no operator was found."""
import argparse, csv, glob, json, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
RUNNER_REPO = os.path.join(HERE, "..", "orchestration", "operator_run.py")   # fallback; the deployed copy (next to the config's lab_shell) is used when present
SCORE = os.path.join(HERE, "score_test.py")


def default_operators(C):
    st, lab = C["state"], C["lab"]
    fz = lambda n: os.path.join(st, "frozen", n)
    ops = []
    for d in sorted(glob.glob(fz("round_*")), key=lambda p: int(p.rsplit("_", 1)[1]) if p.rsplit("_", 1)[1].isdigit() else 0):
        r = d.rsplit("_", 1)[1]
        if r.isdigit(): ops.append(dict(name=f"lab_round_{r}", lab=lab, op_src=d, lib_src=fz(f"round_{r}_library"), op_dst=f"{lab}/operators/final"))
    if os.path.isdir(fz("lab_final")):
        ops.append(dict(name="lab_final", lab=lab, op_src=fz("lab_final"), lib_src=fz("lab_final_library"), op_dst=f"{lab}/operators/final"))
    if os.path.isdir(fz("writer")):
        ops.append(dict(name="writer", lab=lab, op_src=fz("writer"), lib_src=fz("lab_final_library"),
                        op_dst=os.path.join(C["writer_root"], "writer", "operator")))
    return ops


def cases(test, run, dst):
    """The images, metadata and targets of every frame on which the operator made an error (or crashed)."""
    rows = list(csv.DictReader(open(os.path.join(run, "errors_by_frame.csv"))))
    bad = [r["frame"] for r in rows if r["crash"] == "True" or int(r["ap_missed"]) or int(r["at_missed"]) or int(r["false_mines"])]
    for u in bad:
        os.makedirs(os.path.join(dst, u), exist_ok=True)
        for f in ("rgb.npy", "lwir.npy", "frame.json", "frame_target.npz"): shutil.copy(os.path.join(test, u, f), os.path.join(dst, u))
    return bad


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("config"); ap.add_argument("test"); ap.add_argument("out")
    ap.add_argument("--operators"); ap.add_argument("--only", nargs="*"); ap.add_argument("--par", type=int, default=3)
    a = ap.parse_args(); C = json.load(open(a.config))
    dep = os.path.join(os.path.dirname(C.get("lab_shell", "")), "operator_run.py")
    RUNNER = dep if os.path.isfile(dep) else RUNNER_REPO; print("runner", RUNNER, flush=True)
    ops = json.load(open(a.operators)) if a.operators else default_operators(C)
    if a.only: ops = [o for o in ops if o["name"] in a.only]
    os.makedirs(a.out, exist_ok=True)
    if not ops: print("no operator found"); sys.exit(1)
    failed = []
    for o in ops:
        dst = os.path.join(a.out, o["name"])
        if not os.path.isfile(os.path.join(dst, "summary.json")):
            cmd = [sys.executable, RUNNER, o["lab"], dst, "--par", str(a.par), "--data", a.test, "--op-src", o["op_src"], "--op-dst", o["op_dst"],
                   "--what", f"`{o['name']}`"] + (["--lib-src", o["lib_src"]] if o.get("lib_src") and os.path.isdir(o["lib_src"]) else [])
            q = subprocess.run(cmd, capture_output=True, text=True)
            print(o["name"], "exit", q.returncode, q.stdout.strip()[-400:], q.stderr.strip()[-400:], flush=True)
            if q.returncode: failed.append(o["name"]); continue
        else:
            print(o["name"], "already run", flush=True)
        if not os.path.isfile(os.path.join(dst, "test_scores.json")):
            subprocess.run([sys.executable, SCORE, dst, a.test], check=False)
        if o["name"] == "writer" and not os.path.isdir(os.path.join(a.out, "cases")):
            print("writer: cases", len(cases(a.test, dst, os.path.join(a.out, "cases"))), flush=True)
    for o in ops:
        dst = os.path.join(a.out, o["name"])
        if not all(os.path.isfile(os.path.join(dst, f)) for f in ("summary.json", "test_scores.json")) and o["name"] not in failed: failed.append(o["name"])
    if failed: print("FAILED:", " ".join(failed), flush=True); sys.exit(1)
    print("all operators run and scored:", " ".join(o["name"] for o in ops), flush=True)
