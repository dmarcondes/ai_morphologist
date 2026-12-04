# Reviewer M, reply 1. For a group whose disc D(c, R) holds no particle of score >= s besides its own k (m = k), the local
# null of groups.best_discs is P_l = (r/R)^(2(k-1)) (zone effects apart) and the single-view score moves by exactly
# 2 (k-1) log10(R'/R) when R goes to R'. Test on the sweep runs RLOC 15 and 30 against the delivered run (RLOC 20):
# which answer regions have a score that is this geometric quantity. Classes from reviews/M1/struct_groups.csv.
import json, math, csv
O = '/tmp/reviewM/out'
B = json.load(open(f'{O}/base.json'))['women']; A = json.load(open(f'{O}/sweep_RLOC_15.0.json'))['women']; C = json.load(open(f'{O}/sweep_RLOC_30.0.json'))['women']
def near(L, cy, cx, tol=40):
    c = [x for x in L if abs(x[0]-cy) < tol and abs(x[1]-cx) < tol]
    return min(c, key=lambda x: abs(x[0]-cy)+abs(x[1]-cx)) if c else None
rows = list(csv.DictReader(open('/lab/reviews/M1/struct_groups.csv')))
out = ['# Answer regions whose single-view score is the geometric quantity (r/R)^(2(k-1)) (Reviewer M, reply 1)', '',
       '"geo15" / "geo30": the group has the same (k, s, r) at R = 15 / 30 mm and its score differs from the delivered one by 2(k-1) log10(R/20) within 0.02.',
       'Either one means that the 20 mm disc holds no other particle at the group\'s threshold (m = k). "?" = the group is absent or different at that R.', '',
       '| class | woman | image | final | single | k | s | r | at R = 15 | at R = 30 | m = k |', '|---|---|---|---|---|---|---|---|---|---|---|']
cnt = {}
for x in rows:
    w, im, cls = x['woman'], x['image'], x['cls']; cy, cx = float(x['cy']), float(x['cx'])
    g = near(B[w][im]['groups'], cy, cx)
    if g is None: continue
    k, s, r = g[3], g[4], g[5]; res = []
    for D, R in ((A, 15.0), (C, 30.0)):
        h = near(D[w][im]['groups'], g[0], g[1])
        if h is None or (h[3], h[4], h[5]) != (k, s, r): res.append('?'); continue
        d = h[2]-g[2]; p = 2*(k-1)*math.log10(R/20)
        res.append(f'{d:+.2f} = geometric' if abs(d-p) < 0.02 else f'{d:+.2f} (geometric {p:+.2f})')
    geo = any('= geometric' in t for t in res)
    cnt.setdefault(cls, [0, 0]); cnt[cls][1] += 1; cnt[cls][0] += geo
    if geo: out.append(f"| {cls} | {w} | {im} | {float(x['final']):.2f} | {g[2]:.2f} | {k} | {s:.1f} | {r:.1f} | {res[0]} | {res[1]} | yes |")
out += ['', 'Counts (m = k / regions): '+', '.join(f'{c}: {a} / {b}' for c, (a, b) in sorted(cnt.items()))]
open('/lab/reviews/M1/reply_rloc.md', 'w').write('\n'.join(out)+'\n'); print('\n'.join(out))
