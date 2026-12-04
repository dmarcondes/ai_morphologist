# Reviewer P, round 2. For every region answered on a recent image:
#   how many of its group's answered members pass the grain threshold ln 7 BY THEMSELVES, and how many are promoted (S < ln 7). Source: the
#   lab's own record of its final run, work/r2/out_FINAL/wNN.pkl, field 'groups' = (cy, cx, final, k, mu, s, r, answered, mu1, answered
#   with S < threshold). The output files of the run do not hold this: a member's written score is max(S, ln 7 - ln mu), so the shared
#   score counted by P2_members.py is an upper bound of the promoted ones, not their number.
#   f05 = fraction of the region's answered marks within 0.5 mm of a thin line >= 5 mm long, constructions A and B (P2_vessel_*.py);
#   hit / false as matched by PROBLEM.md's rule in /tmp/p2/vessel/regions.csv.
# usage: python -B reviews/P2_promoted_lines.py
import csv, glob, os, pickle
def load(p): return [r for r in csv.DictReader(open(p)) if r['unit'] == 'op' and r['im'].endswith('recent')]
A = load('/tmp/p2/vessel/regions.csv'); B = load('/tmp/p2/vessel/var_B/regions.csv')
G = {}
for f in sorted(glob.glob('work/r2/out_FINAL/w*.pkl')):
    w = os.path.basename(f)[:3]; r = pickle.load(open(f, 'rb'))
    for im in ('CC_recent', 'MLO_recent'):
        for g in r.get('groups', {}).get(im, []): G.setdefault((w, im), []).append(g)
rows = []
for a in A:
    cy, cx = float(a['cy']), float(a['cx'])
    b = min((r for r in B if r['w'] == a['w'] and r['im'] == a['im']), key=lambda r: abs(float(r['cy'])-cy) + abs(float(r['cx'])-cx))
    g = min(G.get((a['w'], a['im']), []), key=lambda g: abs(g[0]-cy) + abs(g[1]-cx), default=None)
    if g is None or abs(g[0]-cy) + abs(g[1]-cx) > 90: own = prom = -1
    else: prom = g[9]; own = g[7] - g[9]
    rows.append((own, a['kind'], a['w'], a['im'], cy, cx, float(a['score']), prom, float(a['f05']), float(b['f05'])))
print('kind w image (centroid) score | members that pass ln 7 by themselves, promoted members | marks on a line: A, B')
for own, kind, w, im, cy, cx, sc, prom, fa, fb in sorted(rows, key=lambda r: (r[0], r[1], r[2])):
    print(f'{kind:6s} {w} {im:10s} ({cy:4.0f},{cx:4.0f}) {sc:5.2f} | own {own:2d} promoted {prom:2d} | A {fa:.2f}  B {fb:.2f}')
for lim in (0, 1, 2):
    F = [r for r in rows if r[1] == 'false' and 0 <= r[0] <= lim]; T = [r for r in rows if r[1] == 'op_hit' and 0 <= r[0] <= lim]
    print(f'at most {lim} member(s) passing by themselves: false {len(F)} of {sum(r[1] == "false" for r in rows)}, hits {len(T)} of {sum(r[1] == "op_hit" for r in rows)}'
          f' | of these with A >= 0.75: false {sum(r[8] >= .75 for r in F)}, hits {sum(r[8] >= .75 for r in T)} | with B >= 0.6: false {sum(r[9] >= .6 for r in F)}, hits {sum(r[9] >= .6 for r in T)}')
