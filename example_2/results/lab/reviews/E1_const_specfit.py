# Referee: fit P(f) = A f^-alpha exp(-(2 pi sigma f)^2) + N to the mean spectra (item 4); figures.
import numpy as np
from scipy.optimize import least_squares
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
d = np.load('/tmp/revE_const/spectra.npz'); e = d['edges']; fc = (e[1:] + e[:-1]) / 2
def fit(f, s, lo=0.02, hi=0.5):
    m = (f >= lo) & (f <= hi); f = f[m]; y = np.log(s[m])
    def r(p):
        A, al, sg, N = p; return np.log(np.exp(A) * f ** -al * np.exp(-(2 * np.pi * sg * f) ** 2) + np.exp(N)) - y
    best = None
    for s0 in [0.5, 1, 2, 3]:
        o = least_squares(r, [y[0], 1.0, s0, y[-1] - 1], bounds=([-50, -1, 0, -50], [50, 5, 10, 50]))
        if best is None or o.cost < best.cost: best = o
    return best.x, np.sqrt(np.mean(best.fun ** 2))
out = []
fig, axs = plt.subplots(1, 3, figsize=(18, 5))
for k, col in [('rgb', 'g'), ('lw', 'r')]:
    for nm, f, s, ls in [('radial', fc, d[k + '_rad'][:len(fc)], '-'), ('along x', np.abs(d['fx'][:321]), d[k + '_sx'][:321], '--'), ('along y', np.abs(d['fy'][:257]), d[k + '_sy'][:257], ':')]:
        p, rm = fit(f, s, 0.02, 0.5 if nm != 'radial' else 0.7)
        out.append(f'{k:3s} {nm:8s}: alpha {p[1]:.2f} sigma {p[2]:.2f} px  noise floor / signal at f=0.05: {np.exp(p[3]) / np.interp(0.05, f, s):.2e}  rms log-resid {rm:.3f}')
        axs[0].semilogy(f, s / np.interp(0.02, f, s), col + ls, label=f'{k} {nm}')
        # local slope
        g = np.gradient(np.log10(s), f)
        if nm != 'radial': axs[1].plot(f, g, col + ls, label=f'{k} {nm}')
# relative MTF^2 lw/rgb (same scene geometry, different modality: indicative only)
for nm, f, a, b, ls in [('x', np.abs(d['fx'][:321]), d['lw_sx'][:321], d['rgb_sx'][:321], '--'), ('y', np.abs(d['fy'][:257]), d['lw_sy'][:257], d['rgb_sy'][:257], ':')]:
    rt = (a / a[3]) / (b / b[3]); axs[2].semilogy(f, rt, 'k' + ls, label=f'lw/rgb {nm}')
    m = (f > 0.02) & (f < 0.3)
    c = np.polyfit((2 * np.pi * f[m]) ** 2, np.log(rt[m]), 1)
    out.append(f'lw/rgb ratio along {nm}: Gaussian fit 0.02-0.3 cyc/px gives relative sigma^2 = {-c[0]:.2f} -> sigma_rel {np.sqrt(max(-c[0],0)):.2f} px')
for a in axs[:2]:
    for v, t in [(0.2625, '336/640/2'), (0.25, '256/512/2')]: a.axvline(v, color='0.6', lw=0.8)
axs[0].set_title('mean power spectra (normalised at 0.02 cyc/px)'); axs[0].set_xlabel('cycles/px'); axs[0].legend(fontsize=7)
axs[1].set_title('local slope d log10 P / df'); axs[1].set_xlabel('cycles/px'); axs[1].legend(fontsize=7)
axs[2].set_title('ratio lw/rgb (along x, y)'); axs[2].set_xlabel('cycles/px'); axs[2].axvline(0.2625, color='0.6'); axs[2].legend(fontsize=7)
plt.tight_layout(); plt.savefig('/lab/reviews/E1_const_spectra.png', dpi=80)
# 8-px (JPEG) periodicity of the 2nd difference, and absence of 40-px / 2-row interpolation pattern
for k in ['rgb', 'lw']:
    p8 = d[k + '_px8'] / d[k + '_px8'].mean(); p40 = d[k + '_px40'] / d[k + '_px40'].mean()
    p40r = p40 / np.tile(p8, 5)   # residual after removing the 8-px pattern
    out.append(f'{k}: |2nd diff| by x mod 8 range {p8.min():.3f}-{p8.max():.3f}; mod 40 after removing mod-8: range {p40r.min():.3f}-{p40r.max():.3f}; rows even/odd {np.round(d[k+"_py2"]/d[k+"_py2"].mean(),3).tolist()}')
print('\n'.join(out)); open('/tmp/revE_const/specfit.txt', 'w').write('\n'.join(out))
