#!/usr/bin/env python3
"""Organiser: build the lab folder and the organiser's state folder of a run (refuses to overwrite either).

  lab/data/wNN/   the 38 training women, copied from the prepared units named in data/lab_women_map.json
                  (optionally verified file by file against a reference copy: --verify <folder of wNN>)
  lab/            LAB_PROMPT.md, PROBLEM.md, tools/README.md (read-only), tools/library/, operators/, reports/,
                  reviews/, work/, organiser_runs/ (mounted read-only for the director: the organiser's runs of its
                  operator), and an empty .claude/ (mounted read-only: the lab cannot add Claude settings)
  state/          claude_config/settings.json = code/sandbox/lab_settings.json, proxy/,
                  PROMPTS.sha256 (every prompt of the run)
Usage: build_lab.py <config.json> <prepared_units_dir> [--verify <dir>]"""
import hashlib, json, os, shutil, sys

C = json.load(open(sys.argv[1])); PREP = sys.argv[2]
VER = sys.argv[sys.argv.index("--verify") + 1] if "--verify" in sys.argv else None
LAB, ST, REPO = C["lab"], C["state"], C["repo"]
PR = os.path.join(REPO, "prompts")
for d in (LAB, ST):
    if os.path.exists(d): sys.exit(f"{d} exists; refusing to overwrite")
def sha(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()

M = json.load(open(os.path.join(REPO, "data", "lab_women_map.json")))
os.makedirs(os.path.join(LAB, "data"))
bad = []
for w, m in sorted(M.items()):
    src = os.path.join(PREP, m["split"], m["unit"]); dst = os.path.join(LAB, "data", w)
    shutil.copytree(src, dst)
    if VER:
        for f in sorted(os.listdir(dst)):
            ref = os.path.join(VER, w, f)
            if not os.path.exists(ref) or sha(ref) != sha(os.path.join(dst, f)): bad.append(f"{w}/{f}")
        if sorted(os.listdir(dst)) != sorted(os.listdir(os.path.join(VER, w))): bad.append(f"{w}: file list")
if bad: sys.exit(f"data differ from the reference copy: {bad[:10]} ({len(bad)} in all); lab left at {LAB} for inspection")
for root, dirs, files in os.walk(os.path.join(LAB, "data")):
    for f in files: os.chmod(os.path.join(root, f), 0o444)

for d in ("tools/library", "operators", "reports", "reviews", "work", "organiser_runs", ".claude"): os.makedirs(os.path.join(LAB, d))
for src, dst in (("LAB_PROMPT.md", "LAB_PROMPT.md"), ("PROBLEM.md", "PROBLEM.md"), ("TOOLS_README.md", "tools/README.md")):
    shutil.copy(os.path.join(PR, src), os.path.join(LAB, dst)); os.chmod(os.path.join(LAB, dst), 0o444)

os.makedirs(os.path.join(ST, "claude_config")); os.makedirs(os.path.join(ST, "proxy"))
shutil.copy(os.path.join(REPO, "code", "sandbox", "lab_settings.json"), os.path.join(ST, "claude_config", "settings.json"))
with open(os.path.join(ST, "PROMPTS.sha256"), "w") as f:
    for p in sorted(os.listdir(PR)): f.write(f"{sha(os.path.join(PR, p))}  prompts/{p}\n")
print(f"lab built at {LAB} ({len(M)} women{', verified against ' + VER if VER else ''}); state at {ST}")
