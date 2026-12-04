#!/usr/bin/env python3
"""From nnU-Net outputs to regions, the errors of PROBLEM.md, and the threshold-free comparisons.

Operating point: nnU-Net's own segmentation. Every connected component (8-connectivity) of label 1 is an answer region;
its score is the largest log-odds ln p1 - ln p0 inside it (every region scores >= 0, the threshold is 0).
A woman is diagnosed with a suspicious region when one of her recent images has an answer region.

Threshold-free: women's AUC (a woman's score = the largest log-odds over her recent images); region FROC from
candidate regions = connected components of {probability of label 1 >= 0.05}, scored by their largest log-odds; region sensitivity at a given false-region rate per image.

Matching (the organiser's rule): regions are taken in decreasing order of
score; a region finds the target region nearest its centroid if the centroid lies inside it or within 2 mm of it, and
that target is not yet found. Errors: target regions not found, answer regions that found none, women missed and
women falsely diagnosed (each kind reported separately).

  test: python3 Code/regions.py test --pred <predict dir> --data <test data with targets> --out <dir>
        [--fp_rate <false regions per recent image>]      (on the author's order only)"""
import argparse, glob, json, os
import numpy as np
from scipy import ndimage

VIEWS = ("CC", "MLO")


def read_case(seg_file):
    import SimpleITK as sitk
    seg = sitk.GetArrayFromImage(sitk.ReadImage(seg_file))
    prob = np.load(seg_file[: -len(".nii.gz")] + ".npz")["probabilities"]
    seg = np.squeeze(seg); prob = np.squeeze(prob)            # (H, W) and (2, H, W)
    assert seg.ndim == 2 and prob.ndim == 3 and prob.shape[1:] == seg.shape, (seg_file, seg.shape, prob.shape)
    # scores are the log-odds ln p1 - ln p0 (same order as p1, but p1 rounds to exactly 1.0 in float32 once
    # the logit gap exceeds ~17, which would tie many regions and women; p0 keeps the gap).
    tiny = np.finfo(np.float32).tiny
    L = np.log(np.maximum(prob[1], tiny)) - np.log(np.maximum(prob[0], tiny))
    return seg, L, prob[1]


def components(seg, score_map):
    lab, k = ndimage.label(seg == 1, structure=np.ones((3, 3), bool))
    if k == 0:
        return lab, np.zeros(0)
    return lab, np.asarray(ndimage.maximum(score_map, lab, index=np.arange(1, k + 1)), float)


def match(lab, scores, ref, ps):
    """Per region (in decreasing score): (score, hit target id or 0). Also the number of target regions."""
    rl, rn = ndimage.label(ref)
    k = len(scores); out = []
    if k == 0:
        return out, rn
    if rn:
        dist, ind = ndimage.distance_transform_edt(~ref, return_indices=True)
    objs = ndimage.find_objects(lab); matched = set()
    for j in np.argsort(-scores):
        sl = objs[j]
        if sl is None: continue
        m = lab[sl] == j + 1; cy, cx = ndimage.center_of_mass(m)
        y, x = int(round(sl[0].start + cy)), int(round(sl[1].start + cx))
        y = min(max(y, 0), ref.shape[0] - 1); x = min(max(x, 0), ref.shape[1] - 1)
        hit = 0
        if rn and dist[y, x] <= 2.0 / ps:
            r = int(rl[ind[0][y, x], ind[1][y, x]])
            if r not in matched: hit = r
        if hit: matched.add(hit)
        out.append((float(scores[j]), hit))
    return out, rn


def case_record(seg_file, data, case):
    w, v = case.rsplit("_", 1)
    ref = np.load(os.path.join(data, w, f"{v}_recent_target.npz"))["region_mask"].astype(bool)
    ps = json.load(open(os.path.join(data, w, f"{v}_recent.json")))["pixel_size_mm"]
    seg, L, _ = read_case(seg_file)
    assert seg.shape == ref.shape, (case, seg.shape, ref.shape)
    lab, sc = components(seg, L)
    regs, rn = match(lab, sc, ref, ps)
    return {"woman": w, "view": v, "n_target": int(rn), "regions": regs}


def errors(recs, t):
    missed = false = 0; W = {}
    for r in recs:
        found = {h for s, h in r["regions"] if h and s >= t}
        missed += r["n_target"] - len(found)
        false += sum(1 for s, h in r["regions"] if not h and s >= t)
        d = W.setdefault(r["woman"], {"truth": False, "dx": False, "score": 0.0})
        d["truth"] |= r["n_target"] > 0
        d["dx"] |= any(s >= t for s, _ in r["regions"])
        d["score"] = max([d["score"]] + [s for s, _ in r["regions"]])
    fn = sum(1 for d in W.values() if d["truth"] and not d["dx"]); fp = sum(1 for d in W.values() if not d["truth"] and d["dx"])
    return {"regions_not_found": missed, "false_regions": false, "women_missed": fn, "women_false": fp,
            "women_wrong": fn + fp, "total": missed + false + fn + fp,
            "n_target_regions": sum(r["n_target"] for r in recs), "n_women": len(W),
            "n_women_with_region": sum(d["truth"] for d in W.values())}, W


def auc(W):
    pos = [d["score"] for d in W.values() if d["truth"]]; neg = [d["score"] for d in W.values() if not d["truth"]]
    if not pos or not neg: return None
    s = sum(1.0 if p > q else 0.5 if p == q else 0.0 for p in pos for q in neg)
    return s / (len(pos) * len(neg))


LOW = float(np.log(0.05 / 0.95))   # candidate regions for the FROC: components of {p1 >= 0.05}, i.e. log-odds >= LOW


def froc(recs, n_images):
    """recs: per image {"n_target", "regions": [(score, hit)]}. Returns (thresholds, sensitivity, false per image),
    one point per distinct score, from the highest threshold to the lowest."""
    # The matching does not depend on the threshold (each target is hit at most once), so the regions found at
    # threshold t are the hits with score >= t, and the false ones the non-hits with score >= t.
    n_t = sum(r["n_target"] for r in recs)
    ev = np.array([(s, 1 if h else 0) for r in recs for s, h in r["regions"]], float).reshape(-1, 2)
    if len(ev) == 0:
        return [], [], []
    ev = ev[np.argsort(-ev[:, 0], kind="stable")]
    hits = np.cumsum(ev[:, 1]); false = np.cumsum(1 - ev[:, 1])
    last = np.r_[ev[1:, 0] != ev[:-1, 0], True]          # last event of each distinct score
    ts = ev[last, 0].tolist()
    sens = (hits[last] / n_t if n_t else np.full(last.sum(), np.nan)).tolist()
    fpi = (false[last] / n_images).tolist()
    return ts, sens, fpi


def sens_at(sens, fpi, rate):
    """largest sensitivity with false regions per image <= rate; also whether the curve reaches that rate"""
    ok = [s for s, f in zip(sens, fpi) if f <= rate]
    return (max(ok) if ok else 0.0), bool(fpi and max(fpi) >= rate)


def cmd_test(a):
    op, cand, wscore, ones = [], [], {}, {}
    files = sorted(glob.glob(os.path.join(a.pred, "*.nii.gz")))
    assert len(files) == a.n_expected, f"expected {a.n_expected} predicted images, got {len(files)}"
    for sf in files:
        case = os.path.basename(sf)[: -len(".nii.gz")]
        w, v = case.rsplit("_", 1)
        ref = np.load(os.path.join(a.data, w, f"{v}_recent_target.npz"))["region_mask"].astype(bool)
        ps = json.load(open(os.path.join(a.data, w, f"{v}_recent.json")))["pixel_size_mm"]
        seg, L, p1 = read_case(sf)
        assert seg.shape == ref.shape, (case, seg.shape, ref.shape)
        lab, sc = components(seg, L); regs, rn = match(lab, sc, ref, ps)
        op.append({"woman": w, "view": v, "n_target": int(rn), "regions": regs})
        lab, sc = components((L >= LOW).astype(np.uint8), L); regs, rn = match(lab, sc, ref, ps)
        cand.append({"woman": w, "view": v, "n_target": int(rn), "regions": regs})
        wscore[w] = max(wscore.get(w, -np.inf), float(L.max())); ones[w] = ones.get(w, False) or bool((p1 >= 1.0).any())
        print(case, "targets", rn, "answer regions", len(op[-1]["regions"]), "candidates", len(regs), flush=True)
    e, W = errors(op, 0.0)                     # log-odds 0 = probability 0.5: every answer region
    for w in W: W[w]["score"] = wscore[w]
    ts, sens, fpi = froc(cand, len(cand))
    out = {"operating_point": {"threshold_log_odds": 0.0, "errors": e}, "women_auc": auc(W), "n_images": len(op),
           "women_with_p1_exactly_1": int(sum(ones.values())), "n_candidates": int(sum(len(r["regions"]) for r in cand)),
           "froc_ceiling_sensitivity": (sens[-1] if sens else 0.0),
           "froc_sensitivity_at (sensitivity, curve reaches rate)": {str(r): sens_at(sens, fpi, r) for r in (0.05, 0.1, 0.25, 0.5, 1.0)}}
    if a.fp_rate is not None: out["sensitivity_at_operator_fp_rate"] = {"fp_rate": a.fp_rate, "sensitivity, curve reaches rate": sens_at(sens, fpi, a.fp_rate)}
    os.makedirs(a.out, exist_ok=True)
    json.dump(out, open(os.path.join(a.out, "test_summary.json"), "w"), indent=1, default=float)
    json.dump({"operating_point": op, "candidates": cand, "woman_score": wscore, "froc": list(zip(ts, sens, fpi))},
              open(os.path.join(a.out, "test_regions.json"), "w"), indent=0, default=float)
    print(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("cmd", choices=["test"])
    p.add_argument("--pred", required=True); p.add_argument("--data", required=True); p.add_argument("--out", required=True)
    p.add_argument("--fp_rate", type=float); p.add_argument("--n_expected", type=int, default=120)
    a = p.parse_args()
    cmd_test(a)
