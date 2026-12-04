#!/usr/bin/env python3
"""The errors of PROBLEM.md for one frame, and the threshold-free curves of the test.

An answer is `mines`, an array (n, 3) of rows [y, x, score] in pixels of the frame (pixel (i, j) is the point (i, j)),
and `threshold`; the rows with score >= threshold are the answer. A target is a box [y0, x0, y1, x1] of inclusive pixel
coordinates. An answer point can find a target if it lies inside the box or within MARGIN pixels of it (Euclidean
distance from the point to the box). Matching is one-to-one: the answer points are taken in decreasing score (ties in
row order), and each takes, among the targets it can find that are still free, the nearest (to the box, then to the
box's centre). So when several points could find one target, the one with the highest score gets it.
Errors (never added together): anti-personnel mines not found, anti-tank mines not found, answer points that found no
target."""
import numpy as np

MARGIN = 2.0
MAX_POINTS = 5000            # an answer with more rows is invalid
AP = ("ap_plastic", "ap_metal"); AT = ("at_plastic", "at_metal")


def check_answer(mines, threshold):
    """None if the answer is in the form of tools/README.md, else the reason."""
    try: m = np.asarray(mines, dtype=np.float64)
    except Exception: return "mines is not a numeric array"
    if m.ndim != 2 or m.shape[1] != 3: return f"mines has shape {m.shape}, expected (n, 3)"
    if m.shape[0] > MAX_POINTS: return f"mines has {m.shape[0]} rows, more than {MAX_POINTS}"
    if not np.isfinite(m).all(): return "mines has values that are not finite"
    try: t = float(threshold)
    except Exception: return "threshold is not a number"
    if not np.isfinite(t): return "threshold is not finite"
    return None


def _dist(p, b):
    y, x = p; y0, x0, y1, x1 = b
    dy = max(y0 - y, 0.0, y - y1); dx = max(x0 - x, 0.0, x - x1)
    return float(np.hypot(dy, dx))


def match(mines, boxes):
    """Greedy one-to-one matching of all the points (any score). Returns, for each point in the order of decreasing
    score, (score, index of the target it found or -1). Points of higher score are matched first, so the matches of the
    points kept at any threshold are the same as if the lower points were absent."""
    m = np.asarray(mines, dtype=np.float64).reshape(-1, 3); B = np.asarray(boxes, dtype=np.float64).reshape(-1, 4)
    order = sorted(range(len(m)), key=lambda i: (-m[i, 2], i))
    free = np.ones(len(B), bool); out = []
    cy = (B[:, 0] + B[:, 2]) / 2; cx = (B[:, 1] + B[:, 3]) / 2
    for i in order:
        p = m[i, :2]; best, bk = -1, None
        for j in np.flatnonzero(free):
            d = _dist(p, B[j])
            if d <= MARGIN:
                k = (d, float(np.hypot(p[0] - cy[j], p[1] - cx[j])), j)
                if bk is None or k < bk: best, bk = j, k
        if best >= 0: free[best] = False
        out.append((float(m[i, 2]), best))
    return out


def errors_at(mines, threshold, boxes, classes):
    """The errors of one frame at the threshold, and the counts they are made of."""
    cls = [str(c) for c in np.asarray(classes).reshape(-1)]
    is_ap = np.array([c in AP for c in cls], bool); is_at = np.array([c in AT for c in cls], bool)
    found = np.zeros(len(cls), bool); kept = false = 0
    for s, j in match(mines, boxes):
        if s < threshold: continue
        kept += 1
        if j >= 0: found[j] = True
        else: false += 1
    return {"mines_ap": int(is_ap.sum()), "mines_at": int(is_at.sum()), "answer_points": kept,
            "ap_missed": int((is_ap & ~found).sum()), "at_missed": int((is_at & ~found).sum()), "false_mines": false}


def curve_rows(mines, boxes, classes):
    """For the threshold-free measures: one row (score, found class: 'ap', 'at' or '' for a false point) per point."""
    cls = [str(c) for c in np.asarray(classes).reshape(-1)]
    return [(s, "" if j < 0 else ("ap" if cls[j] in AP else "at")) for s, j in match(mines, boxes)]


def collect(rows, n_ap, n_at, n_frames):
    """Threshold-free measures over a set of frames from the pooled rows of curve_rows: average precision of all mines
    (area under the precision-recall curve, all points), and the FROC: sensitivity (all, anti-personnel, anti-tank) at
    0.1, 0.5, 1, 2 and 4 false points per frame."""
    rows = sorted(rows, key=lambda r: -r[0]); n = n_ap + n_at
    tp = ap = at = fp = 0; pts = []
    for s, c in rows:
        if c: tp += 1; ap += c == "ap"; at += c == "at"
        else: fp += 1
        pts.append((s, tp, ap, at, fp))
    # average precision: precision interpolated (max to the right), summed over each new true point
    prec = [p[1] / (p[1] + p[4]) for p in pts]
    for k in range(len(prec) - 2, -1, -1): prec[k] = max(prec[k], prec[k + 1])
    avp = sum(prec[k] for k in range(len(pts)) if pts[k][1] > (pts[k - 1][1] if k else 0)) / n if n else None
    froc = {}
    for f in (0.1, 0.5, 1, 2, 4):
        lim = f * n_frames; best = (0, 0, 0)
        for s, t, a, b, q in pts:
            if q <= lim: best = (t, a, b)
        froc[f"{f} false per frame"] = {"all": round(best[0] / n, 4) if n else None, "anti-personnel": round(best[1] / n_ap, 4) if n_ap else None,
                                        "anti-tank": round(best[2] / n_at, 4) if n_at else None}
    return {"frames": n_frames, "mines": n, "anti-personnel": n_ap, "anti-tank": n_at,
            "average_precision": round(avp, 4) if avp is not None else None, "froc_sensitivity": froc,
            "max_sensitivity": round(tp / n, 4) if n else None, "false_points_at_max": fp}


if __name__ == "__main__":   # self-check
    B = [[10, 10, 20, 20], [50, 50, 54, 54]]; K = ["at_plastic", "ap_metal"]
    M = [[15, 15, .9], [21.5, 15, .8], [52, 56, .7], [100, 100, .6]]
    e = errors_at(M, 0.5, B, K); assert e == {"mines_ap": 1, "mines_at": 1, "answer_points": 4, "ap_missed": 0, "at_missed": 0, "false_mines": 2}, e
    e = errors_at(M, 0.75, B, K); assert e["ap_missed"] == 1 and e["false_mines"] == 1, e
    assert check_answer(np.zeros((0, 3)), 0.5) is None and check_answer([[1, 2]], 0.5)
    print(collect(curve_rows(M, B, K), 1, 1, 1)); print("ok")
