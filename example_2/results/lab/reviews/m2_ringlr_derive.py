"""Part 2 input: from /tmp/revM2/ringlr/tables_<name>.npz (Part-1 per-bin ML of eps, kappa and the log density ratio e)
build vis_<name>.npz for m2_ringlr_model.py. Smoothing: eps(w), kappa(w), e(w) made non-decreasing in w by weighted
isotonic regression (weights = pixel counts) at the bin mean of w; piecewise linear in w between bin means, constant
beyond the first and last; c0, c1, c2 computed from the interpolated eps, kappa on a grid of w (step 0.01).
Usage: python m2_ringlr_derive.py name [name ...]"""
import sys, numpy as np
from scipy.special import i0e
OUT = '/tmp/revM2/ringlr'; PSI = np.linspace(0, 2 * np.pi, 2048, endpoint=False); WG = np.arange(0, 13.0, 0.01)

def pava(v, w):
    v = list(map(float, v)); w = list(map(float, w)); g = [[i] for i in range(len(v))]; i = 0
    while i < len(v) - 1:
        if v[i] > v[i + 1] + 1e-12:
            t = w[i] + w[i + 1]; v[i] = (v[i] * w[i] + v[i + 1] * w[i + 1]) / t; w[i] = t; g[i] += g[i + 1]
            del v[i + 1], w[i + 1], g[i + 1]; i = max(i - 1, 0)
        else: i += 1
    out = np.zeros(sum(map(len, g)))
    for val, gg in zip(v, g): out[gg] = val
    return out

def build(name):
    z = np.load(f'{OUT}/tables_{name}.npz'); res = {}
    for o in (0, 1):
        t = z[f'o{o}']; n, wb, eps, kap, e = t[:, 0], t[:, 1], t[:, 4], t[:, 5], t[:, 10]
        eps_s, kap_s, e_s = pava(eps, n), pava(kap, n), pava(e, n)
        E = np.interp(WG, wb, eps_s); K = np.interp(WG, wb, kap_s); Eg = np.interp(WG, wb, e_s)
        h = np.log((1 - E)[:, None] + E[:, None] * np.exp(K[:, None] * (np.cos(PSI)[None] - 1)) / i0e(K)[:, None])
        c0 = h.mean(1); c1 = 2 * (h * np.cos(PSI)).mean(1); c2 = 2 * (h * np.cos(2 * PSI)).mean(1)
        res[f'w{o}'] = WG; res[f'c1_{o}'] = c1; res[f'c2_{o}'] = c2; res[f'c0e_{o}'] = c0 + Eg
        res[f'smooth{o}'] = np.column_stack([wb, eps_s, kap_s, e_s])
    np.savez(f'{OUT}/vis_{name}.npz', **res)
    return res

if __name__ == '__main__':
    for nm in sys.argv[1:]:
        r = build(nm); print(nm)
        for o in (0, 1):
            print(' order', o + 1, ' w:', ' '.join('%5.1f' % w for w in (0, 1, 2, 3, 4, 5, 6, 8, 10, 12)))
            for key in ('c1', 'c2', 'c0e'):
                print('  %-4s' % key, ' '.join('%5.2f' % np.interp(w, r[f'w{o}'], r[f'{key}_{o}']) for w in (0, 1, 2, 3, 4, 5, 6, 8, 10, 12)))
