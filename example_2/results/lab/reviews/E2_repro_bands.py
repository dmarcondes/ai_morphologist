"""E2: distance of answer points / all rows to the nearest box, and matching contention.
python3 -I reviews/E2_repro_bands.py  (from the lab root) -> /tmp/revE2/bands.txt"""
import os, sys, glob
import numpy as np
sys.path.insert(0, os.path.join(os.getcwd(), 'reviews'))
from E2_repro_eval import box_dist, load_frame, OUT

fids = sorted(os.path.basename(f)[:-4] for f in glob.glob(os.path.join(OUT, '*.npz')))
edges = [0, 1e-9, 1 + 1e-9, 2 + 1e-9, 3 + 1e-9, 4 + 1e-9, 5 + 1e-9, 10 + 1e-9, 1e9]
H_ans = np.zeros(len(edges) - 1, int); H_all = np.zeros(len(edges) - 1, int)
multi_t = 0; contested = 0; n_ans = 0; overlap_boxes = 0
for fid in fids:
    mines, thr, boxes, cls, tod = load_frame(fid)
    if len(boxes) == 0 or len(mines) == 0:
        continue
    D = box_dist(mines[:, :2], boxes); dmin = D.min(1)
    H_all += np.histogram(dmin, edges)[0]
    a = mines[:, 2] >= thr
    H_ans += np.histogram(dmin[a], edges)[0]
    C = D[a] <= 2
    n_ans += a.sum(); multi_t += int((C.sum(1) > 1).sum()); contested += int((C.sum(0) > 1).sum())
lab = ['d=0 (inside)', '(0,1]', '(1,2]', '(2,3]', '(3,4]', '(4,5]', '(5,10]', '>10']
L = ['distance of points to the nearest box (px): bin  answers(score>=thr)  all rows']
for l, h1, h2 in zip(lab, H_ans, H_all):
    L.append('  %-13s %5d  %7d' % (l, h1, h2))
L.append('answers able to find >1 target: %d of %d; targets reachable by >1 answer: %d' % (multi_t, n_ans, contested))
txt = '\n'.join(L); open('/tmp/revE2/bands.txt', 'w').write(txt + '\n'); print(txt)
