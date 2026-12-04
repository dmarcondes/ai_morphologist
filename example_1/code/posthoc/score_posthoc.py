#!/usr/bin/env python3
"""Post-hoc analysis: the four kinds of error of PROBLEM.md for the runs of run_posthoc.py (sup = as tested, merge = with
the a-contrario merging test), under two matching rules on the recent images:
  centroid: the problem card's rule (../scoring/regions.py, match): an answer region, in decreasing score, finds the
            target nearest its centroid if the centroid is inside it or within 2 mm, and that target is not yet found;
  set:      a target is found when some answer region lies within 2 mm of it, as sets of pixels (Euclidean distance
            between the nearest pixels <= 2 mm); an answer region is false when no target lies within 2 mm of it.
            No one-to-one condition.
Women's errors and the AUC (a woman's score: her highest region score on the recent images) do not depend on the rule.
Usage: python3 score_posthoc.py <runs folder> <list file> <name>     (writes <runs>/scores_<name>.json)
The list file has one line per woman: <name><TAB><data folder with the targets>."""
import importlib.util, json, os, sys
import numpy as np
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
s = importlib.util.spec_from_file_location("regions", os.path.join(HERE, "..", "scoring", "regions.py"))
RG = importlib.util.module_from_spec(s); s.loader.exec_module(RG)
RUNS, LST, NAME = sys.argv[1:4]
VARS = sys.argv[4].split(",") if len(sys.argv) > 4 else ["sup", "merge"]
women = [l.rstrip("\n").split("\t") for l in open(LST) if l.strip()]


def set_match(L, sc, ref, ps):
    """number of targets, targets found, false regions under the set rule"""
    rl, rn = ndimage.label(ref)
    keep = [j for j in range(len(sc)) if (L == j+1).any()]
    near = {j: set() for j in keep}
    for t in range(1, rn+1):
        d = ndimage.distance_transform_edt(rl != t)
        for j in keep:
            if d[L == j+1].min() <= 2.0/ps: near[j].add(t)
    found = set().union(*near.values()) if near else set()
    return rn, len(found), sum(1 for j in keep if not near[j])


out = {}
for var in VARS:
    recs = []; setc = dict(n=0, found=0, false=0); W = {}
    for name, src in women:
        best = -np.inf; truth = False; dx = False
        for v in RG.VIEWS:
            im = f"{v}_recent"
            ref = np.load(os.path.join(src, f"{im}_target.npz"))["region_mask"].astype(bool)
            ps = json.load(open(os.path.join(src, f"{im}.json")))["pixel_size_mm"]
            z = np.load(os.path.join(RUNS, name, var, f"{im}.npz"))
            sc = np.asarray(z["region_scores"], float); L = np.asarray(z["region_labels"]).astype(np.int64)
            assert (sc >= float(z["region_threshold"])).all(), (name, im)
            regs, rn = RG.match(L, sc, ref, ps)
            recs.append({"woman": name, "view": v, "n_target": int(rn), "regions": regs})
            n, fd, fl = set_match(L, sc, ref, ps)
            setc["n"] += n; setc["found"] += fd; setc["false"] += fl
            truth |= rn > 0; dx |= len(sc) > 0
            if len(sc): best = max(best, float(sc.max()))
        W[name] = dict(truth=truth, dx=dx, score=best)
    e, _ = RG.errors(recs, 0.0)
    pos = [d["score"] for d in W.values() if d["truth"]]; neg = [d["score"] for d in W.values() if not d["truth"]]
    auc = sum(1.0 if p > q else 0.5 if p == q else 0.0 for p in pos for q in neg)/(len(pos)*len(neg)) if pos and neg else None
    out[var] = {"answer_regions": sum(len(r["regions"]) for r in recs), "women_missed": e["women_missed"],
                "women_false": e["women_false"], "women_with": e["n_women_with_region"],
                "women_without": e["n_women"]-e["n_women_with_region"], "auc": None if auc is None else round(auc, 4),
                "centroid": {"targets_not_found": e["regions_not_found"], "false_regions": e["false_regions"], "targets": e["n_target_regions"]},
                "set": {"targets_not_found": setc["n"]-setc["found"], "false_regions": setc["false"], "targets": setc["n"]}}
json.dump(out, open(os.path.join(RUNS, f"scores_{NAME}.json"), "w"), indent=1)
print(NAME, json.dumps(out, indent=1))
