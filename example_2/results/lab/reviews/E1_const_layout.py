# Referee: close pairs of boxes (item 8 supplement): overlaps and centre distances below the larger half-size.
import numpy as np
L = '/lab'; ov = 0; npair = 0; close = []; lt14 = 0; nn_n = 0
for i in range(1, 218):
    z = np.load(f'{L}/data/f{i:04d}/frame_target.npz'); b = z['boxes'].astype(float); c = np.array([str(x) for x in z['classes']])
    n = len(b); cy = (b[:, 0] + b[:, 2]) / 2; cx = (b[:, 1] + b[:, 3]) / 2; r = ((b[:, 2] - b[:, 0] + 1) + (b[:, 3] - b[:, 1] + 1)) / 4
    for p in range(n):
        for q in range(p + 1, n):
            npair += 1
            inter = (min(b[p, 2], b[q, 2]) >= max(b[p, 0], b[q, 0])) and (min(b[p, 3], b[q, 3]) >= max(b[p, 1], b[q, 1]))
            ov += inter; d = np.hypot(cy[p] - cy[q], cx[p] - cx[q])
            if d < max(r[p], r[q]) * 1.0 or inter: close.append((f'f{i:04d}', c[p], c[q], round(d, 1), r[p], r[q], bool(inter)))
print('box pairs', npair, 'overlapping boxes', ov)
print('pairs with centre distance < larger (h+w)/4 or overlapping:', len(close))
for x in close[:20]: print('  ', x)
