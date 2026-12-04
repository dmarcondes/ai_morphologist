# Reviewer P, round 2, reply to the rebuttal (commitment L9: "a body below the law's 0.05 quantile for its width is an aggregate").
# Where do the large target strokes stand in the distribution of H among strokes of like area OUTSIDE target regions (all four images of
# every woman: the lab's design material as far as the paint goes)? H and area as in P2_height.py (whose code is run here unchanged).
# For each target stroke >= 1.5 mm2: n = strokes outside targets with area within a factor 1.5, and the share of them with lower H.
# usage: python -B reviews/P2_reply_height_rank.py > /tmp/p2/reply_height_rank.txt
import io, contextlib, numpy as np
g = {}
with contextlib.redirect_stdout(io.StringIO()):
    exec(open('reviews/P2_height.py').read(), g)
rows = g['rows']
D = np.array([(r[4], r[5]) for r in rows if not r[6]])
COUNTERPART = {(3, 'MLO_prior', 1968, 958), (9, 'CC_prior', 1099, 284), (9, 'MLO_prior', 2019, 410)}   # the same lesions, earlier exam
D2 = np.array([(r[4], r[5]) for r in rows if not r[6] and (r[0], r[7], r[2], r[3]) not in COUNTERPART])
print('target strokes >= 1.5 mm2: area, H | like strokes outside targets (area within a factor 1.5): n, share with lower H')
k05 = k10 = 0; T = [r for r in rows if r[6] and r[4] >= 1.5]
for r in sorted(T, key=lambda r: r[5]):
    s = (D[:, 0] >= r[4]/1.5) & (D[:, 0] <= r[4]*1.5); f = np.mean(D[s, 1] < r[5])
    s2 = (D2[:, 0] >= r[4]/1.5) & (D2[:, 0] <= r[4]*1.5); f2 = np.mean(D2[s2, 1] < r[5])
    k05 += f2 < 0.05; k10 += f2 < 0.10
    print(f'  w{r[0]:02d} {r[7]:10s} ({r[2]:4d},{r[3]:4d}) area {r[4]:5.2f} H {r[5]:.2f} | n {s.sum():3d} share lower {f:.3f} | without the 3 prior counterparts of targets: {f2:.3f}')
print(f'below the 0.05 quantile of like strokes: {k05} of {len(T)}; below the 0.10 quantile: {k10} of {len(T)}')
for lo, hi in ((1.5, 3), (3, 99)):
    s = (D2[:, 0] >= lo) & (D2[:, 0] < hi)
    print(f'outside targets, area {lo}-{hi} mm2: n {s.sum()}, H quantiles 0.05 / 0.10 / 0.25 / 0.50 = ' + ' / '.join(f'{q:.2f}' for q in np.quantile(D2[s, 1], [.05, .1, .25, .5])))
