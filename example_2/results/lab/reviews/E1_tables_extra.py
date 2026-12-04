"""Reviewer E1: quantities the report states as min/max where data_facts.py prints percentiles.
Same definitions as work/scripts/data_facts.py. Run from the lab copy root (reads data/ only)."""
import numpy as np, glob, json
nn = []; gmin = {}; gp1 = {}; nnf = []
for d in sorted(glob.glob('data/f*')):
    t = np.load(d + '/frame_target.npz', allow_pickle=True); b = t['boxes'].astype(float); c = np.array([str(x) for x in t['classes']])
    tod = json.load(open(d + '/frame.json'))['time_of_day']
    s = np.sqrt((b[:, 2] - b[:, 0] + 1) * (b[:, 3] - b[:, 1] + 1)); inner = (b[:, 0] > 2) & (b[:, 1] > 2) & (b[:, 2] < 509) & (b[:, 3] < 637); at = np.char.startswith(c, 'at')
    if (at & inner).sum() >= 2:
        m = np.median(s[at & inner])
        if len(b) >= 2:
            cy = (b[:, 0] + b[:, 2]) / 2; cx = (b[:, 1] + b[:, 3]) / 2; D = np.hypot(cy[:, None] - cy[None], cx[:, None] - cx[None]) / m; np.fill_diagonal(D, np.inf)
            if len(b) >= 6: nn += list(D.min(1))
            nnf += list(D.min(1))
    lw = np.load(d + '/lwir.npy'); gmin.setdefault(tod, []).append(int(lw[..., 1].min())); gp1.setdefault(tod, []).append(np.percentile(lw[..., 1], 1))
nn = np.array(nn); nnf = np.array(nnf)
print('nearest neighbour (frames >=6 boxes, as data_facts.py): n=%d min %.2f p1 %.2f median %.2f; count < 1.4: %d' % (len(nn), nn.min(), np.percentile(nn, 1), np.median(nn), (nn < 1.4).sum()))
print('nearest neighbour (all frames with >=2 boxes and an AT median): n=%d min %.2f median %.2f; count < 1.4: %d' % (len(nnf), nnf.min(), np.median(nnf), (nnf < 1.4).sum()))
for k in gmin: print('green channel %s: true minimum over frame, median %d (min %d, max %d); frames with min 0: %d/%d' % (k, np.median(gmin[k]), min(gmin[k]), max(gmin[k]), sum(v == 0 for v in gmin[k]), len(gmin[k])))
