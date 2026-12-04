# Referee: knee of the lwir spectrum (two-line fit of log10 P vs f) and of lw/rgb ratio; zoomed slope figure (item 4).
import numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
d = np.load('/tmp/revE_const/spectra.npz')
out = []
def knee(f, y, lo=0.06, hi=0.49):
    m = (f >= lo) & (f <= hi); f = f[m]; y = y[m]; best = (np.inf, None)
    for k in f[5:-5]:
        X = np.column_stack([np.ones_like(f), f, np.maximum(f - k, 0)])
        c, res, *_ = np.linalg.lstsq(X, y, rcond=None); r = ((X @ c - y) ** 2).sum()
        if r < best[0]: best = (r, k, c)
    return best[1], best[2]
fig, axs = plt.subplots(1, 2, figsize=(13, 4.5))
for k, col in [('rgb', 'g'), ('lw', 'r')]:
    for ax, f, s, ls in [('x', np.abs(d['fx'][:321]), d[k + '_sx'][:321], '--'), ('y', np.abs(d['fy'][:257]), d[k + '_sy'][:257], ':')]:
        y = np.log10(s); kk, c = knee(f, y)
        out.append(f'{k} along {ax}: knee at {kk:.3f} cyc/px; slope before {c[1]:.1f} dex/(cyc/px), after {c[1]+c[2]:.1f}')
        g = np.gradient(y, f); g = np.convolve(g, np.ones(5) / 5, 'same')
        axs[0].plot(f, g, col + ls, label=f'{k} {ax}')
    rt = np.log10(d['lw_s' + 'x'][:321] / d['rgb_sx'][:321])
fx = np.abs(d['fx'][:321]); fy = np.abs(d['fy'][:257])
rx = d['lw_sx'][:321] / d['rgb_sx'][:321]; ry = d['lw_sy'][:257] / d['rgb_sy'][:257]
out.append(f'lw/rgb minimum along x at {fx[10:][np.argmin(rx[10:])]:.3f}, along y at {fy[10:][np.argmin(ry[10:])]:.3f} cyc/px (expected native Nyquist 336/640/2=0.2625 in x, 256/512/2=0.25 in y)')
for a in axs: a.axvline(0.2625, color='0.5', lw=0.8); a.axvline(0.25, color='0.7', lw=0.8, ls=':')
axs[0].set_ylim(-20, 3); axs[0].set_title('local slope of log10 P (smoothed)'); axs[0].legend(fontsize=8); axs[0].set_xlabel('cycles/px')
axs[1].semilogy(fx, rx / rx[3], 'k--', label='lw/rgb x'); axs[1].semilogy(fy, ry / ry[3], 'k:', label='lw/rgb y')
for s in [0.75, 1.0, 1.25]:
    axs[1].semilogy(fx, np.exp(-(2 * np.pi * s * fx) ** 2), color='b', alpha=0.4, lw=0.8)
    axs[1].text(0.05 + 0.03 * s, np.exp(-(2 * np.pi * s * 0.15) ** 2), f'Gauss rel. sigma {s}', fontsize=7, color='b')
axs[1].set_ylim(1e-3, 3); axs[1].set_title('lw/rgb spectral ratio and Gaussian MTF^2 for relative sigma'); axs[1].legend(fontsize=8); axs[1].set_xlabel('cycles/px')
plt.tight_layout(); plt.savefig('/lab/reviews/E1_const_spectra_knee.png', dpi=80)
print('\n'.join(out)); open('/tmp/revE_const/knee.txt', 'w').write('\n'.join(out))
