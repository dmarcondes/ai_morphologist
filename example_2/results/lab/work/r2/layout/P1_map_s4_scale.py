# Derived from reviews/P1_map_s4_scale.py by referee P (copied unchanged except: output dir /lab/work/r2/layout/out -> work/r2/layout/out).
"""Stage 4: frame scale. median AT box size (px) vs map->frame similarity scale (px per map unit);
histogram of scales / relative heights.  Outputs /lab/work/r2/layout/out/scale.png, scale.txt, scales.csv"""
import numpy as np, pickle, csv, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from P1_map_lib import load_frames, SESS
OUT = '/lab/work/r2/layout/out'
F = load_frames(); M = pickle.load(open(f'{OUT}/maps.pkl', 'rb'))
LO = {r['frame']: r for r in csv.DictReader(open(f'{OUT}/lofo_frames.csv'))}
rows = []
for k in sorted(F):
    f = F[k]; m = M[f['sess']]
    sc = 1 / abs(m['G'][k][0]) if k in m['G'] else np.nan
    est = float(LO[k]['est_scale']) if LO[k]['est_scale'] not in ('', None) and int(LO[k]['inl']) >= 4 else np.nan
    rows.append(dict(frame=k, sess=f['sess'], medAT_px=round(f['medAT'], 2) if f['hasAT'] else np.nan, nAT=int(f['at'].sum()),
                     map_scale_px_per_AT=round(sc, 2), lofo_est_scale=round(est, 2)))
with open(f'{OUT}/scales.csv', 'w') as fh:
    w = csv.DictWriter(fh, list(rows[0].keys())); w.writeheader(); [w.writerow(r) for r in rows]
a = np.array([r['medAT_px'] for r in rows], float); b = np.array([r['map_scale_px_per_AT'] for r in rows], float)
e = np.array([r['lofo_est_scale'] for r in rows], float)
ok = np.isfinite(a) & np.isfinite(b)
ratio = a[ok] / b[ok]
sl = np.polyfit(np.log(b[ok]), np.log(a[ok]), 1)[0]
lines = [f'Frames with AT boxes and registration: {ok.sum()}',
         f'medAT_px / map_scale: median {np.median(ratio):.3f}, IQR {np.percentile(ratio,25):.3f}-{np.percentile(ratio,75):.3f}, '
         f'5-95% {np.percentile(ratio,5):.3f}-{np.percentile(ratio,95):.3f}; log-log slope {sl:.3f}; corr(log) {np.corrcoef(np.log(a[ok]),np.log(b[ok]))[0,1]:.4f}']
for s in SESS:
    q = ok & np.array([r['sess'] == s for r in rows])
    lines.append(f'  {s}: ratio median {np.median(a[q]/b[q]):.3f} (sd {np.std(a[q]/b[q]):.3f}, n={q.sum()})')
ok2 = np.isfinite(e) & np.isfinite(b)
lines.append(f'LOFO (operator-points-only) scale estimate / true map scale (frames aligned >=4 inliers, n={ok2.sum()}): median {np.median(e[ok2]/b[ok2]):.3f}, '
             f'5-95% {np.percentile(e[ok2]/b[ok2],5):.3f}-{np.percentile(e[ok2]/b[ok2],95):.3f}')
for s in SESS:
    q = np.isfinite(a) & np.array([r['sess'] == s for r in rows])
    lines.append(f'  {s}: medAT px quantiles 0/10/25/50/75/90/100 = {np.round(np.percentile(a[q],[0,10,25,50,75,90,100]),1).tolist()}')
# clusters: sorted medAT with gaps
sa = np.sort(a[np.isfinite(a)])
lines.append('All medAT (px), sorted: ' + ' '.join(f'{x:.0f}' for x in sa))
# runs within flights: consecutive frames
open(f'{OUT}/scale.txt', 'w').write('\n'.join(lines)); print('\n'.join(lines))

fig, ax = plt.subplots(1, 3, figsize=(18, 5))
for s, c in zip(SESS, ['tab:blue', 'tab:orange', 'tab:green']):
    q = ok & np.array([r['sess'] == s for r in rows])
    ax[0].loglog(b[q], a[q], 'o', ms=4, c=c, label=s)
x = np.array([8, 60]); ax[0].plot(x, x * np.median(ratio), 'k--', lw=0.8)
ax[0].set_xlabel('map->frame similarity scale (px per map unit)'); ax[0].set_ylabel('median AT box size (px)'); ax[0].legend()
bins = np.arange(4, 62, 1.5)
ax[1].hist([a[np.isfinite(a) & np.array([r['sess'] == s for r in rows])] for s in SESS], bins=bins, stacked=True, label=SESS)
ax[1].set_xlabel('median AT box size per frame (px)'); ax[1].legend()
aa = a[np.isfinite(a)]; ref = np.median(aa[aa > 35])
rh = 5 * ref / aa
ax[2].hist(rh, bins=np.arange(3, 40, 0.5)); ax[2].set_xlabel(f'implied height (m) = 5 m x {ref:.1f}px / medAT  (assumes the >35px mode is 5 m)')
for v in (5, 10, 15, 20):
    ax[2].axvline(v, c='r', lw=0.6)
lines.append(f'Implied height if the low-altitude mode (median of medAT>35px = {ref:.1f}px) is 5 m: quantiles ' + str(np.round(np.percentile(rh,[0,10,25,50,75,90,100]),1).tolist()))
hist, edges = np.histogram(rh, bins=np.arange(3, 40, 1.0))
lines.append('Implied-height histogram (1 m bins from 3 m): ' + ' '.join(f'{int(e)}:{h}' for e, h in zip(edges[:-1], hist) if h))
open(f'{OUT}/scale.txt', 'w').write('\n'.join(lines)); print('\n'.join(lines[-2:]))
ax[1].set_title('frame scale histogram'); ax[2].set_title('red lines: 5/10/15/20 m')
plt.tight_layout(); plt.savefig(f'{OUT}/scale.png', dpi=80)
# in-flight-order plot
fig, ax = plt.subplots(figsize=(16, 4))
ax.plot([F[r['frame']]['n'] for r in rows], a, '.-'); ax.set_xlabel('frame id'); ax.set_ylabel('median AT px'); ax.grid(alpha=.3)
plt.tight_layout(); plt.savefig(f'{OUT}/scale_vs_frame.png', dpi=80)
