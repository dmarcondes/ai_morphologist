"""R5 (iii): share of pixels with a channel at 0 or 255 per session in the frames as given, and share of boxes containing
one. Reuses referee E's reviews/E2r_saturated.py (same counts; session by frame number instead of frame.json, checked
equal), and adds the mean share, the share of pixels at 255 / at 0 separately, the sd of the weakest colour direction
(after referee M's reviews/m2_saturation.py) and the share of pixels whose A2 vote is set to zero (saturated pixel
within 2 px, 5x5 square).  -> work/r3/tables/colour3_saturation.txt"""
import os, sys, json, numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import lab
S = {s: [] for s in lab.SE}; B = {s: [0, 0] for s in lab.SE}; agree = True
for f in lab.FIDS:
    d = os.path.join(lab.ROOT, 'data', f); x = np.load(d + '/rgb.npy'); s = lab.session(f)
    agree &= json.load(open(d + '/frame.json')).get('time_of_day', s) == s
    hi = (x == 255).any(2); lo = (x == 0).any(2); m = hi | lo; near = ndi.maximum_filter(m.astype(np.uint8), 5) > 0
    ev = np.linalg.eigvalsh(np.cov(x.reshape(-1, 3)[::9].T.astype(float)))
    S[s].append((m.mean(), hi.mean(), lo.mean(), near.mean(), np.sqrt(ev[0])))
    for b in np.load(d + '/frame_target.npz', allow_pickle=True)['boxes']:
        B[s][0] += 1; B[s][1] += bool(m[b[0]:b[2] + 1, b[1]:b[3] + 1].any())
out = ['session by frame number agrees with frame.json time_of_day: %s' % agree,
       'session    frames | pixels with a channel at 0/255: median %, mean %, max % ; at 255 mean % ; at 0 mean % | frames with any | boxes containing one | A2 zero-vote pixels mean % | sd of weakest colour direction (mean, grey levels)']
for s in lab.SE:
    v = np.array(S[s])
    out.append('%-9s %4d | %.4f %.4f %.3f ; %.4f ; %.4f | %d | %d/%d (%.1f%%) | %.2f | %.2f' % (s, len(v), 100 * np.median(v[:, 0]), 100 * v[:, 0].mean(), 100 * v[:, 0].max(), 100 * v[:, 1].mean(), 100 * v[:, 2].mean(), (v[:, 0] > 0).sum(), B[s][1], B[s][0], 100 * B[s][1] / B[s][0], 100 * v[:, 3].mean(), v[:, 4].mean()))
open(os.path.join(lab.ROOT, 'work', 'r3', 'tables', 'colour3_saturation.txt'), 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
