"""Reviewer S, round 3. Which AGC rendered the January thermal display? Per frame: histogram of the palette position
(lab's work/r2/stats/thermal2.palette_position, 256 bins): entropy relative to a flat histogram (1 = perfectly
equalised), share of pixels in the top/bottom 2% of the range (tail rejection / saturation), occupied range,
skewness, and the position (in rank) of the boxed mines' hottest pixel. Read-only on the lab."""
import sys, numpy as np
D = '/lab'
sys.path.insert(0, D + '/work/r2/stats'); sys.path.insert(0, D + '/work/r2/pipe'); sys.path.insert(0, D + '/operators/round1')
import thermal2 as T2
out = []
for i in range(1, 218):
    fid = 'f%04d' % i; lw = np.load(f'{D}/data/{fid}/lwir.npy'); t = np.asarray(T2.palette_position(lw), float)
    h = np.bincount(np.clip((t * 255).round().astype(int), 0, 255).ravel(), minlength=256) / t.size
    nz = h[h > 0]; ent = -(nz * np.log(nz)).sum() / np.log(256)
    q = np.quantile(t, [.001, .01, .5, .99, .999]); sk = ((t - t.mean()) ** 3).mean() / t.std() ** 3
    bx = np.load(f'{D}/data/{fid}/frame_target.npz', allow_pickle=True)['boxes']
    rk = [float((t < t[max(y0, 0):y1 + 1, max(x0, 0):x1 + 1].max()).mean()) for y0, x0, y1, x1 in bx]
    out.append((i, ent, h[:5].sum(), h[-5:].sum(), q[0], q[1], q[2], q[3], q[4], sk, np.median(rk), (h > 1e-4).sum()))
A = np.array(out); np.save('/tmp/S3/agc.npy', A)
for name, lo, hi in (('morning', 1, 75), ('noon', 76, 158), ('afternoon', 159, 217)):
    s = (A[:, 0] >= lo) & (A[:, 0] <= hi); m = lambda k: '%.2f [%.2f-%.2f]' % (np.median(A[s, k]), np.quantile(A[s, k], .1), np.quantile(A[s, k], .9))
    print(f'{name}: entropy/ln256 {m(1)} | share in lowest 5 levels {m(2)} | highest 5 levels {m(3)} | q0.1% {m(4)} q1% {m(5)} median {m(6)} q99% {m(7)} q99.9% {m(8)} | skew {m(9)} | rank of hottest pixel in a box {m(10)} | levels occupied {m(11)}')
