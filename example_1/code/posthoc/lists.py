#!/usr/bin/env python3
"""Writes the list files of the post-hoc runs: train.lst (the 38 training women w01-w38, from ../../data/lab_women_map.json)
and test.lst (the 60 sealed women tst01-tst60), one line per woman: <name><TAB><prepared data folder>.
Usage: python3 lists.py <prepared data root, with observation/, validation/ and test/> <output folder>"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT, OUT = sys.argv[1:3]
os.makedirs(OUT, exist_ok=True)
m = json.load(open(os.path.join(HERE, "..", "..", "data", "lab_women_map.json")))
with open(os.path.join(OUT, "train.lst"), "w") as f:
    for w, v in sorted(m.items()): f.write(f"{w}\t{os.path.join(ROOT, v['split'], v['unit'])}\n")
with open(os.path.join(OUT, "test.lst"), "w") as f:
    for w in sorted(d for d in os.listdir(os.path.join(ROOT, "test")) if d.startswith("tst")):
        f.write(f"{w}\t{os.path.join(ROOT, 'test', w)}\n")
print("written", os.path.join(OUT, "train.lst"), os.path.join(OUT, "test.lst"))
