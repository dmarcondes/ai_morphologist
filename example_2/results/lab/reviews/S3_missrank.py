"""Reviewer S, round 3. Are the missed boxes lost in the ranking or at the threshold?
For every missed box: its best returned row (any score) in the box or within 2 px, and how many returned rows of the
same frame that are on no box AND on no site of the repaired layout (registered frames; tolerance 0.5 AT) score higher.
Organiser's round-3 outputs; errors by the rule of PROBLEM.md."""
import sys, csv, numpy as np, collections
D = '/lab'
sys.path.insert(0, D + '/work/r3/layout'); import layout_tools as lt
E = list(csv.DictReader(open(D + '/reviews/S3_errors.tsv'), delimiter='\t'))
miss = [e for e in E if e['kind'].startswith('miss')]
def dist_box(p, b):
    y, x = p; y0, x0, y1, x1 = b; return (max(y0 - y, y - y1, 0) ** 2 + max(x0 - x, x - x1, 0) ** 2) ** .5
out = []
for e in miss:
    fid = e['fid']; t = np.load(f'{D}/data/{fid}/frame_target.npz', allow_pickle=True); B = t['boxes']
    m = np.load(f'{D}/organiser_runs/round_3/outputs/{fid}.npz')['mines'].reshape(-1, 3)
    cy, cx = float(e['y']), float(e['x']); k = int(np.argmin([abs((b[0] + b[2]) / 2 - cy) + abs((b[1] + b[3]) / 2 - cx) for b in B])); b = B[k]
    inb = np.array([dist_box(p[:2], b) <= 2 for p in m]); best = m[inb, 2].max() if inb.any() else -np.inf
    free = np.array([min(dist_box(p[:2], bb) for bb in B) > 2 for p in m])
    if lt.registered(fid) and len(m):
        c = lt.classify_points(fid, m[:, :2], 0.5); onsite = np.asarray(c['site'] if isinstance(c, dict) else c[0]) >= 0
        free &= ~onsite
    out.append((e['kind'], e['session'], e['site'], float(e['half']) if 'half' in e else np.nan, best, int((m[free, 2] > best).sum()), int((m[free, 2] >= 0).sum())))
def summ(rows, name):
    r = np.array([o[5] for o in rows]); b = np.array([o[4] for o in rows])
    print(f'{name:28s} n={len(rows):3d} | no non-mine object above it: {(r == 0).sum():3d} ({(r == 0).mean():.0%}) | at most 2 above: {(r <= 2).sum():3d} ({(r <= 2).mean():.0%}) | more than 10 above: {(r > 10).sum():3d} | median rank {np.median(r):.0f} | best score >= -1: {(b >= -1).sum()}, >= -2: {(b >= -2).sum()}')
summ(out, 'all missed boxes')
for k in ('missAP', 'missAT'): summ([o for o in out if o[0] == k], k)
for s in ('morning', 'noon', 'afternoon'): summ([o for o in out if o[1] == s], s)
g = collections.defaultdict(list)
for o in out: g[o[2]].append(o)
for k, v in sorted(g.items(), key=lambda kv: -len(kv[1]))[:8]: summ(v, 'site ' + k)
