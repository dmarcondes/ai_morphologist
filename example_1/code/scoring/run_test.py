#!/usr/bin/env python3
"""Organiser, at the test: run every frozen operator on the 60 sealed women exactly as the organiser's runs on the 38
women were made (orchestration/operator_run.py: one fresh process per woman in its own sandbox, no network, one thread,
the operator read-only where its authors saw it, the images and metadata only), count the four kinds of error as
PROBLEM.md counts them, and put the results where the writer reads them.

Operators (default, from the orchestrator's state folder):
  round_<r>  state/frozen/round_<r>      seen at <lab>/operators/final, with state/frozen/round_<r>_library
  lab_final      state/frozen/lab_final      seen at <lab>/operators/final, with state/frozen/lab_final_library
  writer          state/frozen/writer         seen at <writer root>/writer/operator, with state/frozen/lab_final_library
or a JSON list [{"name", "lab", "op_src", "lib_src", "op_dst"}] given with --operators.

For each operator: <out>/<name>/ with summary.json, errors_by_woman.csv, outputs/, logs/ (operator_run.py) and
test_scores.json (score_test.py). For the writer's operator, <out>/cases/<woman>/: the recent images, their metadata
and targets of every woman on whom it made an error. Usage:
  run_test.py <config.json> <test data> <out (the writer's writer/test/)> [--operators ops.json] [--only name ...] [--par 3]"""
import argparse, csv, glob, json, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
RUNNER = os.path.join(HERE, "..", "orchestration", "operator_run.py")
SCORE = os.path.join(HERE, "score_test.py")


def default_operators(C):
    st, lab = C["state"], C["lab"]
    fz = lambda n: os.path.join(st, "frozen", n)
    ops = []
    for d in sorted(glob.glob(fz("round_*")), key=lambda p: int(p.rsplit("_", 1)[1]) if p.rsplit("_", 1)[1].isdigit() else 0):
        r = d.rsplit("_", 1)[1]
        if r.isdigit(): ops.append(dict(name=f"round_{r}", lab=lab, op_src=d, lib_src=fz(f"round_{r}_library"), op_dst=f"{lab}/operators/final"))
    if os.path.isdir(fz("lab_final")):
        ops.append(dict(name="lab_final", lab=lab, op_src=fz("lab_final"), lib_src=fz("lab_final_library"), op_dst=f"{lab}/operators/final"))
    if os.path.isdir(fz("writer")):
        ops.append(dict(name="writer", lab=lab, op_src=fz("writer"), lib_src=fz("lab_final_library"),
                        op_dst=os.path.join(C["writer_root"], "writer", "operator")))
    return ops


def cases(test, run, dst):
    """The recent images, metadata and targets of every woman on whom the operator made an error."""
    rows = list(csv.DictReader(open(os.path.join(run, "errors_by_woman.csv"))))
    bad = [r["woman"] for r in rows if r["crash"] == "True" or int(r["target_regions_not_found"]) or int(r["false_regions"])
           or r["woman_missed"] == "True" or r["woman_false"] == "True"]
    for w in bad:
        os.makedirs(os.path.join(dst, w), exist_ok=True)
        for f in glob.glob(os.path.join(test, w, "*_recent*")): shutil.copy(f, os.path.join(dst, w))
    return bad


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("config"); ap.add_argument("test"); ap.add_argument("out")
    ap.add_argument("--operators"); ap.add_argument("--only", nargs="*"); ap.add_argument("--par", type=int, default=3)
    a = ap.parse_args(); C = json.load(open(a.config))
    ops = json.load(open(a.operators)) if a.operators else default_operators(C)
    if a.only: ops = [o for o in ops if o["name"] in a.only]
    os.makedirs(a.out, exist_ok=True)
    for o in ops:
        dst = os.path.join(a.out, o["name"])
        if os.path.isfile(os.path.join(dst, "summary.json")): print(o["name"], "already run", flush=True); continue
        cmd = [sys.executable, RUNNER, o["lab"], dst, "--par", str(a.par), "--data", a.test, "--op-src", o["op_src"], "--op-dst", o["op_dst"],
               "--what", f"`{o['name']}`"] + (["--lib-src", o["lib_src"]] if o.get("lib_src") and os.path.isdir(o["lib_src"]) else [])
        q = subprocess.run(cmd, capture_output=True, text=True)
        print(o["name"], "exit", q.returncode, q.stdout.strip()[-400:], q.stderr.strip()[-400:], flush=True)
        if q.returncode == 0:
            subprocess.run([sys.executable, SCORE, dst, a.test], check=False)
            if o["name"] == "writer": print("writer: cases", cases(a.test, dst, os.path.join(a.out, "cases")), flush=True)
