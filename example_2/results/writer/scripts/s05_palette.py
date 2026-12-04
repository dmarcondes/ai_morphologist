"""The palette of the lwir display image, read from the training frames, and the operator's scalar along it.
For bins of the scalar s = thermal_scalar(lwir): the median colour and the spread of the colours around it (an injective
scalar gives one colour per value, up to JPEG noise). Writes writer/work/palette_curve.npz and writer/figs/palette.pdf"""
import numpy as np, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'lib')); from common import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
M = load_model(os.path.join(ROOT, sys.argv[1] if len(sys.argv) > 1 else 'lab/operators/final'))
X = []; S = []; grey = 0
for f in FRAMES[::3]:
    lw = np.load(os.path.join(DATA, f, 'lwir.npy')); s = M.thermal_scalar(lw); X.append(lw.reshape(-1, 3)[::7]); S.append(s.ravel()[::7])
    R, G, B = [lw[..., i].astype(float) for i in range(3)]; grey += int(np.mean(np.abs(R - B)) < 4 and np.mean(np.abs(R - G)) < 4)
X = np.concatenate(X).astype(float); S = np.concatenate(S)
print('frames read', len(FRAMES[::3]), 'grey by the operator test', grey, 'pixels', len(S), 'scalar range', S.min(), S.max())
edges = np.arange(0, 770, 5); idx = np.digitize(S, edges) - 1; med = np.full((len(edges), 3), np.nan); spread = np.full(len(edges), np.nan); cnt = np.zeros(len(edges), int)
for b in range(len(edges)):
    m = idx == b; cnt[b] = m.sum()
    if cnt[b] >= 30: med[b] = np.median(X[m], 0); spread[b] = np.percentile(np.linalg.norm(X[m] - med[b], axis=1), 90)
ok = cnt >= 30; step = np.linalg.norm(np.diff(med[ok], axis=0), axis=1)
print('bins with data', ok.sum(), 'of', len(edges), '| 90 pct colour spread around the bin median: median %.1f max %.1f' % (np.nanmedian(spread), np.nanmax(spread)))
print('largest colour step between consecutive bins', step.max().round(1), 'at s =', edges[ok][1:][np.argmax(step)])
np.savez(os.path.join(ROOT, 'writer/work/palette_curve.npz'), edges=edges, med=med, spread=spread, cnt=cnt)
fig, ax = plt.subplots(1, 3, figsize=(13, 3.4))
for i, c in enumerate('rgb'): ax[0].plot(edges[ok] + 2.5, med[ok, i], c)
ax[0].set_xlabel('scalar $s$'); ax[0].set_ylabel('median R, G, B'); ax[0].set_title('palette colour against the scalar')
ax[1].plot(edges[ok] + 2.5, spread[ok], 'k'); ax[1].set_xlabel('scalar $s$'); ax[1].set_ylabel('90 pct distance to the median colour'); ax[1].set_title('spread of colours at one scalar value')
ax[2].semilogy(edges + 2.5, np.maximum(cnt, 1) / cnt.sum(), 'k'); ax[2].set_xlabel('scalar $s$'); ax[2].set_ylabel('share of pixels'); ax[2].set_title('use of the scale')
plt.tight_layout(); plt.savefig(os.path.join(ROOT, 'writer/figs/palette.pdf')); plt.savefig(os.path.join(ROOT, 'writer/work/palette.png'), dpi=80)
# arc length of the palette curve against s: is s close to proportional to arc length (i.e. to the camera's scaled value if the palette is uniform)?
arc = np.concatenate([[0], np.cumsum(step)]); sc = edges[ok] + 2.5
print('arc length total', arc[-1].round(0)); 
for q in (0.1, 0.25, 0.5, 0.75, 0.9): print('  s at arc fraction', q, np.interp(q * arc[-1], arc, sc).round(0), ' (linear would be', round(q * 765), ')')
