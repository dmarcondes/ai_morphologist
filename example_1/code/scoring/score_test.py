#!/usr/bin/env python3
"""Organiser, at the test: the threshold-free scores of one operator's run on the sealed women (run_test.py), from its
saved outputs: women's AUC (a woman's score is the highest region score on her recent images), the region FROC and the
sensitivity at given rates of false regions per recent image, with regions.py's matching (the same rule as PROBLEM.md).
The errors at the operator's own thresholds are in the run's summary.json; the kinds of error are never added together.
A woman without output (crash) is scored as an empty answer. Usage: score_test.py <run dir> <test data>"""
import importlib.util, json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
s = importlib.util.spec_from_file_location("regions", os.path.join(HERE, "regions.py")); RG = importlib.util.module_from_spec(s); s.loader.exec_module(RG)
RUN, DATA = sys.argv[1], sys.argv[2]
women = sorted(d for d in os.listdir(DATA) if d.startswith(("tst", "w")))
recs, ths = [], set()
for w in women:
    for v in RG.VIEWS:
        im = f"{v}_recent"
        ref = np.load(os.path.join(DATA, w, f"{im}_target.npz"))["region_mask"].astype(bool)
        ps = json.load(open(os.path.join(DATA, w, f"{im}.json")))["pixel_size_mm"]
        f = os.path.join(RUN, "outputs", w, f"{im}.npz")
        if os.path.isfile(f):
            z = np.load(f, allow_pickle=False); sc = np.asarray(z["region_scores"], float).ravel(); ths.add(float(z["region_threshold"]))
            L = np.asarray(z["region_labels"]).astype(np.int64); L[(L < 0) | (L > len(sc))] = 0
            if L.shape != ref.shape: L = np.zeros(ref.shape, np.int64); sc = np.zeros(0)
        else:
            L = np.zeros(ref.shape, np.int64); sc = np.zeros(0)
        regs, rn = RG.match(L, sc, ref, ps)
        recs.append({"woman": w, "view": v, "n_target": int(rn), "regions": regs})
_, W = RG.errors(recs, np.inf)
for r in recs:   # a woman's score: her highest region score (none: -inf)
    W[r["woman"]].setdefault("best", -np.inf)
    for s_, _ in r["regions"]: W[r["woman"]]["best"] = max(W[r["woman"]]["best"], s_)
for d in W.values(): d["score"] = d["best"]
ts, sens, fpi = RG.froc(recs, len(recs))
out = {"women": len(W), "women_with_suspicious_region": int(sum(d["truth"] for d in W.values())),
       "region_thresholds_used": sorted(ths), "women_auc": RG.auc(W),
       "women_without_any_region": int(sum(d["score"] == -np.inf for d in W.values())),
       "froc_ceiling_sensitivity": sens[-1] if sens else 0.0,
       "froc_sensitivity_at (sensitivity, curve reaches rate)": {str(x): RG.sens_at(sens, fpi, x) for x in (0.05, 0.1, 0.25, 0.5, 1.0)}}
json.dump(out, open(os.path.join(RUN, "test_scores.json"), "w"), indent=1, default=float)
json.dump({"regions": recs, "women": {w: dict(truth=d["truth"], score=d["score"]) for w, d in W.items()}, "froc": list(zip(ts, sens, fpi))},
          open(os.path.join(RUN, "test_regions.json"), "w"), indent=0, default=float)
print(json.dumps(out, default=float))
