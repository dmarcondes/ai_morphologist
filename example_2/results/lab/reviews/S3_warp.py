"""Reviewer S, round 3. Is the thermal/visible misregistration one vector per frame (M7), or does it vary across
the frame (a scale / distortion mismatch between the two cameras)?
Per AT box (half-size >= 7 px, box >= 14 px from the border): the shift t (|t| <= 10 px) that maximises the two-sided
contrast |mean tau on the disc of the box's radius - mean on the annulus 1.3r..2r| read at box centre + t; kept only if
that contrast at its best shift is at least 2.5 times the median of the same statistic over the 21 x 21 search window
(a peak, not a plateau) and the best shift is not at the bound.
Then, per session: regression of t on the box position relative to the frame centre, with a frame-specific intercept:
t_y = a_f + s_y (y - 256), t_x = b_f + s_x (x - 320)   (s = relative magnification of the thermal image; within-frame
differences only, so a frame's own offset drops out)."""
import numpy as np, sys
from scipy import ndimage as ndi
D = '/lab'
def tau(lw):
    lw = lw.astype(np.float32); R, G, B = lw[..., 0], lw[..., 1], lw[..., 2]
    return R + G + B * np.clip((G - 160) / 60, 0, 1)
def kernel(r):
    h = int(np.ceil(2 * r)) + 1; yy, xx = np.mgrid[-h:h + 1, -h:h + 1]; rho = np.hypot(yy, xx)
    d = (rho <= r).astype(np.float32); a = ((rho > 1.3 * r) & (rho <= 2 * r)).astype(np.float32)
    return d / d.sum() - a / a.sum()
rows = []
rng = np.random.default_rng(0)
for i in range(1, 218):
    fid = 'f%04d' % i; t = np.load(f'{D}/data/{fid}/frame_target.npz', allow_pickle=True)
    T = None
    for (y0, x0, y1, x1), c in zip(t['boxes'], t['classes']):
        r = (y1 - y0 + x1 - x0 + 2) / 4
        if not str(c).startswith('at') or r < 7 or y0 < 14 or x0 < 14 or y1 > 497 or x1 > 625: continue
        if T is None: T = tau(np.load(f'{D}/data/{fid}/lwir.npy'))
        cy, cx = int(round((y0 + y1) / 2)), int(round((x0 + x1) / 2)); h = int(np.ceil(2 * r)) + 12
        ya, yb, xa, xb = max(cy - h, 0), min(cy + h + 1, 512), max(cx - h, 0), min(cx + h + 1, 640)
        K = np.abs(ndi.correlate(T[ya:yb, xa:xb], kernel(r), mode='reflect'))
        w = K[cy - ya - 10:cy - ya + 11, cx - xa - 10:cx - xa + 11]; k = np.unravel_index(np.argmax(w), w.shape)
        ty, tx = k[0] - 10, k[1] - 10
        if w.max() < 2.5 * np.median(w) or max(abs(ty), abs(tx)) == 10: continue
        rows.append((i, cy, cx, r, ty, tx))
A = np.array(rows, float); np.save('/tmp/S3/warp.npy', A); print('boxes kept', len(A))
for name, lo, hi in (('morning', 1, 75), ('noon', 76, 158), ('afternoon', 159, 217), ('all', 1, 217)):
    S = A[(A[:, 0] >= lo) & (A[:, 0] <= hi)]
    num = np.zeros(2); den = np.zeros(2); res0 = []; res1 = []; n = 0
    for f in np.unique(S[:, 0]):
        Q = S[S[:, 0] == f]
        if len(Q) < 3: continue
        for k, (pc, tc) in enumerate(((1, 4), (2, 5))):
            p = Q[:, pc] - Q[:, pc].mean(); v = Q[:, tc] - Q[:, tc].mean(); num[k] += (p * v).sum(); den[k] += (p * p).sum()
        n += len(Q)
    s = num / den
    # residual spread with and without the scale term; bootstrap over frames for the se of s
    fr = [f for f in np.unique(S[:, 0]) if (S[:, 0] == f).sum() >= 3]; bs = []
    for b in range(300):
        pick = rng.choice(fr, len(fr)); nu = np.zeros(2); de = np.zeros(2)
        for f in pick:
            Q = S[S[:, 0] == f]
            for k, (pc, tc) in enumerate(((1, 4), (2, 5))):
                p = Q[:, pc] - Q[:, pc].mean(); v = Q[:, tc] - Q[:, tc].mean(); nu[k] += (p * v).sum(); de[k] += (p * p).sum()
        bs.append(nu / de)
    se = np.std(bs, 0)
    for f in fr:
        Q = S[S[:, 0] == f]
        for k, (pc, tc) in enumerate(((1, 4), (2, 5))):
            p = Q[:, pc] - Q[:, pc].mean(); v = Q[:, tc] - Q[:, tc].mean(); res0 += list(v); res1 += list(v - s[k] * p)
    print(f'{name:10s} frames {len(fr):3d} boxes {n:4d} | s_y = {100*s[0]:+.2f}% (se {100*se[0]:.2f})  s_x = {100*s[1]:+.2f}% (se {100*se[1]:.2f}) | within-frame sd of box shifts {np.std(res0):.2f} px -> {np.std(res1):.2f} px with the scale term | implied shift difference centre-to-edge: {abs(s[0])*256:.1f} px (y), {abs(s[1])*320:.1f} px (x)')
