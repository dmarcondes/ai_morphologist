"""Members of every region the final operator answers on the recent images (organiser run, round 2): number of answered marks inside the
region, how many carry the group's promoted score (the most frequent score value, shared by >= 2 marks), how many answer on their own
(any other score >= threshold), the largest own score. Kind T: centroid in / within 2 mm of a target region; F: false.
CAUTION (found while checking the review): the operator writes max(S, ln 7 - ln mu) for a member, so a mark carrying the shared score
is either promoted (S < ln 7) or passes by itself with S below the shared score. "promoted" here is therefore an UPPER BOUND of the
promoted members. The exact numbers are in the lab's record of its final run and are tabulated by P2_promoted_lines.py."""
import json, numpy as np, scipy.ndimage as ndi
from collections import Counter
O = 'organiser_runs/round_2/outputs'
for i in range(1, 39):
    w = f'w{i:02d}'
    for im in ('CC_recent', 'MLO_recent'):
        o = np.load(f'{O}/{w}/{im}.npz'); t = np.load(f'data/{w}/{im}_target.npz'); px = json.load(open(f'data/{w}/{im}.json'))['pixel_size_mm']
        rl = o['region_labels']; rm = t['region_mask']; mc = o['mc']; thr = float(o['mc_threshold']); pm = ndi.binary_dilation(t['mc_mask'], iterations=3)
        for k, s in enumerate(o['region_scores']):
            if s < float(o['region_threshold']): continue
            ys, xs = np.nonzero(rl == k+1); cy, cx = ys.mean(), xs.mean()
            y0, y1, x0, x1 = max(int(cy)-60, 0), int(cy)+60, max(int(cx)-60, 0), int(cx)+60
            kind = 'F'
            if rm.any():
                yy, xx = np.nonzero(rm); kind = 'T' if np.min(np.hypot(yy-cy, xx-cx))*px <= 2.0 else 'F'
            m = mc[(mc[:, 2] >= thr) & (rl[mc[:, 0].astype(int), mc[:, 1].astype(int)] == k+1)]
            c = Counter(np.round(m[:, 2], 3)); v, n = c.most_common(1)[0] if c else (0, 0)
            prom = m[np.round(m[:, 2], 3) == v] if n >= 2 else m[:0]; own = m[np.round(m[:, 2], 3) != v] if n >= 2 else m
            onp = int(pm[own[:, 0].astype(int), own[:, 1].astype(int)].sum()) if len(own) else 0
            print(f'{w} {im:10s} ({cy:4.0f},{cx:4.0f}) {kind} score {s:5.2f} | marks {len(m):2d} promoted {len(prom):2d} own {len(own):2d} (on paint {onp}) max own {own[:, 2].max() if len(own) else float("nan"):5.1f}')
