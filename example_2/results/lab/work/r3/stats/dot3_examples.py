"""R10 check by eye: visible crop and the Dot maximum over radii (k = 0..5) for f0195, f0206, f0118, boxes drawn.
Also times the Dot field alone in one process (3 repeats per frame) -> work/r3/tables/dot3_timing_examples.txt.
Crop: 224 x 280 px around the median centre of the frame's boxes (inside the frame)."""
import os, sys, time
import numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
_HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _HERE); sys.path.insert(0, os.path.dirname(_HERE))
import lab, dot3
P = lab.params(); FR = ['f0195', 'f0206', 'f0118']; CH, CW = 224, 280
fig, ax = plt.subplots(2, 3, figsize=(16, 9)); tim = []
for j, f in enumerate(FR):
    rgb = np.load(f'{lab.ROOT}/data/{f}/rgb.npy'); b, c = lab.targets()[f]
    ts = []
    for _ in range(3):
        t = time.time(); D = dot3.dot_field(rgb, P); ts.append(time.time() - t)
    tim.append('%s: Dot field %.2f s (min of 3; all %s)' % (f, min(ts), ' '.join('%.2f' % x for x in ts)))
    Dm = D[:6].max(0)
    cy = int(np.median((b[:, 0] + b[:, 2]) / 2)); cx = int(np.median((b[:, 1] + b[:, 3]) / 2))
    y0 = min(max(cy - CH // 2, 0), 512 - CH); x0 = min(max(cx - CW // 2, 0), 640 - CW)
    for i, (im, kw) in enumerate([(rgb, {}), (Dm, dict(cmap='magma', vmin=0, vmax=np.percentile(Dm, 99.9)))]):
        a = ax[i, j]; a.imshow(im[y0:y0 + CH, x0:x0 + CW], **kw)
        for bb, cc in zip(b, c):
            a.add_patch(Rectangle((bb[1] - x0 - 0.5, bb[0] - y0 - 0.5), bb[3] - bb[1] + 1, bb[2] - bb[0] + 1, fill=False,
                                  ec='cyan' if cc.startswith('ap') else 'lime', lw=1))
        a.set_xlim(-0.5, CW - 0.5); a.set_ylim(CH - 0.5, -0.5)
        a.set_title('%s %s crop y%d x%d' % (f, 'visible' if i == 0 else 'Dot max over k=0..5 (nats)', y0, x0), fontsize=9)
        a.set_xticks([]); a.set_yticks([])
fig.suptitle('R10 Dot (size-selected lightness top-hat, both polarities, tail_logp); boxes: cyan AP, green AT')
fig.tight_layout(); fig.savefig(f'{lab.ROOT}/work/r3/tables/dot3_examples.png', dpi=90)
open(f'{lab.ROOT}/work/r3/tables/dot3_timing_examples.txt', 'w').write('\n'.join(tim) + '\n'); print('\n'.join(tim))
