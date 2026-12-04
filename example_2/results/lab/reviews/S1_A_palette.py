"""S1-A0: palette index t in [0,1] for the lwir display images.
Fits an ordered cold->hot RGB polyline per rendering variant (A: f0001-f0158, B: f0159-f0217),
projects pixels on it (nearest point, metric weights W), parameter = Euclidean RGB arc length / total.
usage: python reviews/S1_A_palette.py   -> /tmp/S1/A_palette_{A,B}.npy, checks printed"""
import numpy as np, json
D = '/lab'
W = np.array([1.0, 1.0, 0.35])   # B is spatially blurred / noisy given R (see report): down-weighted for assignment


def variant(fid):
    return 'A' if fid <= 158 else 'B'


def project(P, C, w=W):
    """nearest point of polyline C (k,3) to points P (n,3) in metric w; returns arc-length param (unweighted RGB) and dist"""
    Pw = P * w; Cw = C * w
    seg = Cw[1:] - Cw[:-1]; L2 = (seg ** 2).sum(1)
    Lr = np.linalg.norm(C[1:] - C[:-1], axis=1); cum = np.concatenate([[0], np.cumsum(Lr)])
    best = np.full(len(P), np.inf); tb = np.zeros(len(P))
    for i in range(len(seg)):
        if L2[i] < 1e-9: continue
        a = np.clip(((Pw - Cw[i]) @ seg[i]) / L2[i], 0, 1)
        d = ((Pw - (Cw[i] + a[:, None] * seg[i])) ** 2).sum(1)
        m = d < best; best[m] = d[m]; tb[m] = cum[i] + a[m] * Lr[i]
    return tb / cum[-1], np.sqrt(best)


def lab_scalar(P):
    R, G, B = P[..., 0], P[..., 1], P[..., 2]
    return R + G + B * np.clip((G - 160.0) / 60.0, 0, 1)


_cache = {}


def tau_frame(lw, var):
    """palette index image for one frame (unique-colour lookup)"""
    if var not in _cache: _cache[var] = np.load(f'/tmp/S1/A_palette_{var}.npy')
    C = _cache[var]
    flat = lw.reshape(-1, 3).astype(np.int64)
    key = flat[:, 0] * 65536 + flat[:, 1] * 256 + flat[:, 2]
    u, inv = np.unique(key, return_inverse=True)
    U = np.stack([u // 65536, (u // 256) % 256, u % 256], 1).astype(float)
    t, _ = project(U, C)
    return t[inv].reshape(lw.shape[:2])


def fit(ids, rng):
    S = []
    for i in ids:
        lw = np.load(f'{D}/data/f{i:04d}/lwir.npy').reshape(-1, 3).astype(float)
        S.append(lw[rng.choice(len(lw), 3000, replace=False)])
    S = np.concatenate(S)
    # order by the lab scalar (monotone along an R-then-G-then-B palette), median colour per bin,
    # then impose the palette prior: R and G non-decreasing cold->hot (cumulative max), B smoothed.
    # (A free median polyline zig-zags in B, because B scatters +-20 at fixed R; see report.)
    u = lab_scalar(S)
    e = np.linspace(u.min(), u.max(), 121)
    C, cnt = [], []
    for a, b in zip(e[:-1], e[1:]):
        m = (u >= a) & (u <= b)
        if m.sum() >= 15: C.append(np.median(S[m], 0)); cnt.append(m.sum())
    C = np.array(C)
    from scipy.ndimage import gaussian_filter1d
    C = gaussian_filter1d(C, 2.0, axis=0, mode='nearest')
    C[:, 0] = np.maximum.accumulate(C[:, 0]); C[:, 1] = np.maximum.accumulate(C[:, 1])
    t, d = project(S, C)
    return C, S, t, d


if __name__ == '__main__':
    rng = np.random.default_rng(0)
    lab = np.load(f'{D}/work/palette_curve.npy')
    seg = np.diff(lab, axis=0)
    print('lab palette_curve: %d knots, ends %s -> %s; sign changes of dB along it: %d, of dR: %d' % (
        len(lab), lab[0], lab[-1], (np.diff(np.sign(seg[:, 2][seg[:, 2] != 0])) != 0).sum(),
        (np.diff(np.sign(seg[:, 0][seg[:, 0] != 0])) != 0).sum()))
    for var, ids in (('A', range(1, 159)), ('B', range(159, 218))):
        C, S, t, d = fit(ids, rng)
        np.save(f'/tmp/S1/A_palette_{var}.npy', C)
        print(var, 'knots', len(C), 'resid (weighted) median %.1f p90 %.1f p99 %.1f' % tuple(np.percentile(d, [50, 90, 99])))
        print(' knots every 6:', np.round(C[::6]).astype(int).tolist(), np.round(C[-1]).astype(int).tolist())
        # lab scalar vs t along the curve: compression = share of lab-scalar range per 0.1 of t
        tc, _ = project(C, C); sc = lab_scalar(C)
        grid = np.linspace(0, 1, 11); sg = np.interp(grid, tc, sc)
        print(' lab scalar at t=0,.1..1:', np.round(sg).astype(int).tolist())
        print(' d(lab)/dt per tenth, normalised to mean 1:', np.round(np.diff(sg) / np.diff(sg).mean(), 2).tolist())
