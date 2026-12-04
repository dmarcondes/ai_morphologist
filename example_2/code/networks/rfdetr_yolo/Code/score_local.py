#!/usr/bin/env python3
"""Organiser, locally: score the networks' answer points (Results/<run>/points_<split>.npz, copied back from Gadi) with
the lab's own scorer (code/scoring/mines_eval.py): the three errors of PROBLEM.md at the network's fixed threshold (never
added together), the average precision, the FROC, and the share of mines found at given rates of false points per frame
(--rates, e.g. the lab operator's own rate, for a comparison at the same operating point).
The targets are read here only (train: the lab's 217 January frames; test: the 880 sealed May frames).
Usage: score_local.py <prepared dir> <Results dir> [--split test|train] [--rates 0.36 ...]
Writes Results/<run>/scores_<split>.json and Results/summary_<split>.md."""
import argparse, glob, json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "code", "scoring"))
import mines_eval as ME


def sens_at(rows, n_ap, n_at, n_frames, rate):
    """Share of mines found (all, AP, AT) at the lowest threshold whose false points per frame are at most rate."""
    rows = sorted(rows, key=lambda r: -r[0]); tp = ap = at = fp = 0; best = (0, 0, 0)
    for k, (s, c) in enumerate(rows):
        if c: tp += 1; ap += c == "ap"; at += c == "at"
        else: fp += 1
        if (k + 1 == len(rows) or rows[k + 1][0] < s) and fp <= rate * n_frames: best = (tp, ap, at)
    n = n_ap + n_at
    return {"all": round(best[0] / n, 4), "anti-personnel": round(best[1] / n_ap, 4), "anti-tank": round(best[2] / n_at, 4)}


def score(run, data, split, rates):
    pts = np.load(os.path.join(run, f"points_{split}.npz"), allow_pickle=False)
    info = json.load(open(os.path.join(run, "run.json"))); thr = info["threshold"]
    units = sorted(os.listdir(os.path.join(data, split)))
    missing = [u for u in units if u not in pts.files]
    E = {"anti-personnel mines not found": 0, "anti-tank mines not found": 0, "answer points that found no mine": 0}
    rows, nap, nat, npts = [], 0, 0, 0
    for u in units:
        tg = np.load(os.path.join(data, split, u, "frame_target.npz"), allow_pickle=False)
        m = pts[u] if u in pts.files else np.zeros((0, 3))
        e = ME.errors_at(m, thr, tg["boxes"], tg["classes"])
        E["anti-personnel mines not found"] += e["ap_missed"]; E["anti-tank mines not found"] += e["at_missed"]
        E["answer points that found no mine"] += e["false_mines"]; npts += e["answer_points"]
        nap += e["mines_ap"]; nat += e["mines_at"]; rows += ME.curve_rows(m, tg["boxes"], tg["classes"])
    out = {"run": os.path.basename(run), "split": split, "threshold": thr, "frames": len(units), "frames_without_points": missing,
           "answer_points_at_threshold": npts, "errors (three kinds, never added together)": E}
    out.update(ME.collect(rows, nap, nat, len(units)))
    out["found_at_false_rate"] = {str(r): sens_at(rows, nap, nat, len(units), r) for r in rates}
    json.dump(out, open(os.path.join(run, f"scores_{split}.json"), "w"), indent=1)
    return out


if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("data"); a.add_argument("results")
    a.add_argument("--split", default="test", choices=["test", "train"]); a.add_argument("--rates", type=float, nargs="*", default=[])
    x = a.parse_args(); res = []
    for run in sorted(glob.glob(os.path.join(x.results, "*"))):
        if run.endswith("_test"): continue      # the short Gadi test (2-3 epochs, 20 test frames): not a result
        if os.path.isfile(os.path.join(run, f"points_{x.split}.npz")) and os.path.isfile(os.path.join(run, "run.json")):
            res.append(score(run, x.data, x.split, x.rates)); print(json.dumps(res[-1])[:600], flush=True)
    L = [f"# Network baseline, {x.split} frames", "", "Errors at each network's fixed threshold (three kinds, never added together); "
         "AP = average precision; FROC = share of mines found at 1 false point per frame" + (f"; at r = share found at r false points per frame" if x.rates else "") + ".", "",
         "| Run | Threshold | AP mines not found | AT mines not found | False points | AP | FROC@1 all / AP / AT |" + "".join(f" at {r}: all / AP / AT |" for r in x.rates),
         "|---|---|---|---|---|---|---|" + "---|" * len(x.rates)]
    for o in res:
        e = o["errors (three kinds, never added together)"]; f = o["froc_sensitivity"]["1 false per frame"]
        L.append(f"| {o['run']} | {o['threshold']} | {e['anti-personnel mines not found']} of {o['anti-personnel']} | {e['anti-tank mines not found']} of {o['anti-tank']} | "
                 f"{e['answer points that found no mine']} | {o['average_precision']} | {f['all']} / {f['anti-personnel']} / {f['anti-tank']} |"
                 + "".join(f" {v['all']} / {v['anti-personnel']} / {v['anti-tank']} |" for v in o["found_at_false_rate"].values()))
    open(os.path.join(x.results, f"summary_{x.split}.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))
