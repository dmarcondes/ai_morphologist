#!/usr/bin/env python3
"""Organiser: build the lab folder (refuses to overwrite it) and the organiser's state folder of a run (an existing state
folder, which holds the author's login, is kept: only what it lacks is added).

  lab/data/<id>/  the 217 frames of data/split.json ("train"), hard links to the prepared units (rgb.npy, lwir.npy,
                  frame.json, frame_target.npz; read-only, mounted read-only in every sandbox), verified against data/dataset_sha256.txt
  lab/            LAB_PROMPT.md, PROBLEM.md, tools/README.md (read-only), tools/library/, operators/,
                  reports/, reviews/, work/, organiser_runs/ (mounted
                  read-only for the director: the organiser's runs of its operator), and an empty .claude/ (mounted
                  read-only: the lab cannot add Claude settings)
  state/          claude_config/settings.json = code/sandbox/lab_settings.json, proxy/,
                  PROMPTS.sha256 (every prompt of the run)
Usage: build_lab.py <config.json> <prepared_units_dir>"""
import hashlib, json, os, shutil, sys

C = json.load(open(sys.argv[1])); PREP = sys.argv[2]
LAB, ST, REPO = C["lab"], C["state"], C["repo"]
PR = os.path.join(REPO, "prompts"); HERE = os.path.dirname(os.path.abspath(__file__))
if os.path.exists(LAB): sys.exit(f"{LAB} exists; refusing to overwrite")
if os.path.exists(os.path.join(ST, "orch_state.json")): sys.exit(f"the run in {ST} has started; refusing to rebuild its lab")
def sha(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()

ids = json.load(open(os.path.join(REPO, "data", "split.json")))["train"]
ref = dict(l.split("  ")[::-1] for l in open(os.path.join(REPO, "data", "dataset_sha256.txt")).read().split("\n") if l)
os.makedirs(os.path.join(LAB, "data"))
bad = []
for i in ids:
    dst = os.path.join(LAB, "data", i); os.makedirs(dst); src = os.path.join(PREP, "train", i)
    for f in sorted(os.listdir(src)):
        try: os.link(os.path.join(src, f), os.path.join(dst, f))   # no second copy on disk
        except OSError: shutil.copy(os.path.join(src, f), os.path.join(dst, f))
    for f in sorted(os.listdir(dst)):
        if ref.get(f"train/{i}/{f}") != sha(os.path.join(dst, f)): bad.append(f"{i}/{f}")
if bad: sys.exit(f"data differ from data/dataset_sha256.txt: {bad[:10]} ({len(bad)} in all); lab left at {LAB} for inspection")
for root, dirs, files in os.walk(os.path.join(LAB, "data")):
    for f in files: os.chmod(os.path.join(root, f), 0o444)

for d in ("tools/library", "operators", "reports", "reviews", "work", "organiser_runs", ".claude"): os.makedirs(os.path.join(LAB, d))
for src, dst in ((os.path.join(PR, "LAB_PROMPT.md"), "LAB_PROMPT.md"), (os.path.join(PR, "PROBLEM.md"), "PROBLEM.md"),
                 (os.path.join(PR, "TOOLS_README.md"), "tools/README.md")):
    shutil.copy(src, os.path.join(LAB, dst)); os.chmod(os.path.join(LAB, dst), 0o444)

os.makedirs(os.path.join(ST, "claude_config"), exist_ok=True); os.makedirs(os.path.join(ST, "proxy"), exist_ok=True)
shutil.copy(os.path.join(REPO, "code", "sandbox", "lab_settings.json"), os.path.join(ST, "claude_config", "settings.json"))   # the agents' settings only, never the login
with open(os.path.join(ST, "PROMPTS.sha256"), "w") as f:
    for p in sorted(os.listdir(PR)): f.write(f"{sha(os.path.join(PR, p))}  prompts/{p}\n")
print(f"lab built at {LAB} ({len(ids)} frames, verified against data/dataset_sha256.txt); state at {ST}")
