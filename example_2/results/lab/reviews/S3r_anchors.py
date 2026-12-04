"""Reviewer S, round 3, reply. Do the answered flowers serve as anchors of the pattern (my unverified reading)?
Runs of reviews/S3_flowers_run.py (cache /tmp/S3/flowers/cache). For each frame: the answers on no box and not on a
flower, with 10 yellow flowers (all answered) and with 10 white ones at the same places (none answered). If the flowers
act as anchors, the extra answers of the yellow run sit near flowers, at about one spacing; otherwise they sit anywhere.
Distance of each such answer to the nearest flower, in units of d0 = median nearest-neighbour distance of the frame's
boxes (frames with >= 4 boxes)."""
import numpy as np
D = '/lab'; C = '/tmp/S3/flowers/cache'
def dbox(p, b):
    return (max(b[0] - p[0], p[0] - b[2], 0) ** 2 + max(b[1] - p[1], p[1] - b[3], 0) ** 2) ** .5
out = {'yellow': [], 'white': []}; new = []; n_new = 0; n_frames = 0
for i in range(1, 218, 3):
    fid = 'f%04d' % i; t = np.load(f'{D}/data/{fid}/frame_target.npz', allow_pickle=True); B = t['boxes']
    if len(B) < 4: continue
    c = np.stack([(B[:, 0] + B[:, 2]) / 2, (B[:, 1] + B[:, 3]) / 2], 1); dd = np.hypot(*(c[:, None] - c[None]).transpose(2, 0, 1)); np.fill_diagonal(dd, 1e9)
    d0 = np.median(dd.min(1)); n_frames += 1
    ctrl = np.load(f'{C}/{fid}_control_0.npz'); mc = ctrl['mines'].reshape(-1, 3); mc = mc[mc[:, 2] >= float(ctrl['threshold'])]
    for cond in ('yellow', 'white'):
        z = np.load(f'{C}/{fid}_{cond}_10.npz'); m = z['mines'].reshape(-1, 3); m = m[m[:, 2] >= float(z['threshold'])]; P = z['pts'][:, :2]; r = float(z['r'])
        for y, x, s in m:
            if min(dbox((y, x), b) for b in B) <= 2: continue
            df = np.hypot(P[:, 0] - y, P[:, 1] - x).min()
            if df <= r + 2: continue
            isnew = len(mc) == 0 or np.hypot(mc[:, 0] - y, mc[:, 1] - x).min() > 3
            out[cond].append((df / d0, isnew))
for cond in ('yellow', 'white'):
    A = np.array(out[cond]); d = A[:, 0]; nw = A[:, 1] > 0
    print(f'{cond:6s} 10: answers on no box and not on a flower: {len(d)} (of which not answered in the control: {nw.sum()}); distance to the nearest flower / d0: quartiles {np.quantile(d, [.25, .5, .75]).round(2)}; share within 0.6-1.4 d0: {np.mean((d > .6) & (d < 1.4)):.2f}; among the new ones: median {np.median(d[nw]) if nw.any() else float("nan"):.2f}, share within 0.6-1.4 d0 {np.mean((d[nw] > .6) & (d[nw] < 1.4)) if nw.any() else float("nan"):.2f}')
print('frames', n_frames)
