#!/usr/bin/env python3
"""Post-hoc analysis (after the sealed test). Runs the writer's frozen operator, from the copy in operator/, on one woman
twice: as tested (groups.MERGE = False: the 15 mm and 10 mm rules) and with the a-contrario merging test
(groups.MERGE = True). The front end (grains and objects) is computed once and reused by both runs; with MERGE = False
the outputs equal the tested operator's.

The input and outputs are those of the organiser's runs (orchestration/operator_run.py): the woman's four images and
their metadata, no target; per image an .npz with region_labels, region_scores and region_threshold.

Usage: python3 run_posthoc.py <woman's data folder> <output folder>      (writes <out>/{sup,merge}/<image>.npz, run.json)
Run it with OMP_NUM_THREADS=1 (and the other thread counts at 1), as the organiser does."""
import copy, importlib.util, json, os, sys, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); OPD = os.path.join(HERE, "operator")
SRC, OUT = sys.argv[1:3]
IMS = ("CC_recent", "MLO_recent", "CC_prior", "MLO_prior")
unit = {"id": "unit", "images": {}, "meta": {}}
for im in IMS:
    if os.path.exists(f"{SRC}/{im}.npy"):
        unit["images"][im] = np.load(f"{SRC}/{im}.npy", allow_pickle=False)
        unit["meta"][im] = json.load(open(f"{SRC}/{im}.json"))
sys.path.insert(0, OPD)                       # numpy is already loaded: the operator's operator.py cannot shadow the standard module
spec = importlib.util.spec_from_file_location("final_operator", f"{OPD}/operator.py")
op = importlib.util.module_from_spec(spec); spec.loader.exec_module(op)
import groups

CG, CO = {}, {}
_g, _o = op.grains, op.objects
def grains(a, px=0.07):                       # the same array object in both runs: computed once
    if id(a) not in CG: CG[id(a)] = _g(a, px=px)
    return copy.deepcopy(CG[id(a)])
def objects(gr, geo):
    key = (gr.shape, float(np.asarray(gr, float).sum()))
    if key not in CO: CO[key] = _o(gr, geo)
    return copy.deepcopy(CO[key])
op.grains, op.objects = grains, objects

rec = {}
for var, merge in (("sup", False), ("merge", True)):
    groups.MERGE = merge
    for d in (op.LOG, op.INFO, op.DISMISSED): d.clear()
    t0 = time.time(); out = op.run(unit); rec[var] = round(time.time()-t0, 1)
    os.makedirs(f"{OUT}/{var}", exist_ok=True)
    for im, o in out.items():
        np.savez_compressed(f"{OUT}/{var}/{im}.npz", region_labels=np.asarray(o["region_labels"]),
                            region_scores=np.asarray(o["region_scores"], float).ravel(), region_threshold=float(o["region_threshold"]))
    rec[var + "_regions"] = {im: int(len(o["region_scores"])) for im, o in out.items()}
json.dump(rec, open(f"{OUT}/run.json", "w"))
print(os.path.basename(os.path.normpath(SRC)), rec)
