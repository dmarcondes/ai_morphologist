"""Reviewer M round 2: natural clipping. The recolouring test loses its false answers at pixels clipped to [0, 255]
(m2_recolour_*). How many pixels of the frames AS GIVEN sit at 0 or 255 in some channel, and do the operator's answers
(organiser run) sit on them? For every answer: is there a pixel with a channel at 0 or 255 within 2 px."""
import sys, numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, 'reviews'); import m2_lib as ml
tot = {s: [0, 0, 0.0, 0.0, 0] for s in ['morning', 'noon', 'afternoon']}; rows = []
for i in range(1, 218):
    f = 'f%04d' % i; rgb = np.load('data/%s/rgb.npy' % f); hi = (rgb == 255).any(2); lo = (rgb == 0).any(2); sat = hi | lo
    near = ndi.maximum_filter(sat.astype(np.uint8), 5) > 0
    o = np.load('organiser_runs/round_2/outputs/%s.npz' % f)['mines']; B, cl = ml.targets(f); c = ml.ev.count(o, 0.0, B, cl); k = c['kept']
    s = ml.session(f); t = tot[s]; t[2] += hi.mean(); t[3] += lo.mean(); t[4] += 1
    for (y, x, sc), a in zip(k, c['assign']):
        rows.append((s, a < 0, near[int(round(y)), int(round(x))], sc))
    ev = np.cov(rgb.reshape(-1, 3)[::9].T.astype(float)); t[0] += np.sqrt(np.linalg.eigvalsh(ev)[0])
out = []
for s, t in tot.items(): out.append('%-9s frames %d: mean share of pixels with a channel at 255: %.4f, at 0: %.4f; mean sd of the weakest colour direction %.1f grey levels' % (s, t[4], t[2] / t[4], t[3] / t[4], t[0] / t[4]))
R = np.array([(r[1], r[2], r[3]) for r in rows], float); S = np.array([r[0] for r in rows])
for s in ['morning', 'noon', 'afternoon', 'all']:
    m = (S == s) if s != 'all' else np.ones(len(S), bool); fa = m & (R[:, 0] > 0); tp = m & (R[:, 0] == 0)
    out.append('%-9s answers on a box: %d, of which within 2 px of a saturated pixel %.2f ; false answers: %d, of which %.2f' % (s, tp.sum(), R[tp, 1].mean(), fa.sum(), R[fa, 1].mean()))
open('/tmp/revM2/saturation.txt', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
