"""Task 1: independent palette inversion. Fits a 1-D principal curve in RGB to pooled lwir colours
(global and per session), defines s = arc-length position (0..1) of the nearest curve point.
Outputs to /tmp/revP/thermal/: palette_curve_{all,morning,noon,afternoon}.npy, palette.png, palette_stats.txt"""
import numpy as np, json
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
L = '/lab'; O = '/tmp/revP/thermal'
SES = ['morning', 'noon', 'afternoon']

def session_of(i):
    return json.load(open(f'{L}/data/f{i:04d}/frame.json'))['time_of_day']

def tau(c):
    c = np.asarray(c, float)
    return c[..., 0] + c[..., 1] + c[..., 2] * np.clip((c[..., 1] - 160) / 60, 0, 1)

def sample(n_per=4000, seed=0, smooth_frac=0.4):
    # pixels from locally smooth areas (5x5 colour std in the lowest 40% of the frame): fewer JPEG edge colours
    from scipy.ndimage import uniform_filter
    rng = np.random.default_rng(seed); P = []; S = []
    for i in range(1, 218):
        lw = np.load(f'{L}/data/f{i:04d}/lwir.npy').astype(float)
        v = sum(uniform_filter(lw[..., k] ** 2, 5) - uniform_filter(lw[..., k], 5) ** 2 for k in range(3)).ravel()
        m = np.where(v <= np.quantile(v, smooth_frac))[0]
        P.append(lw.reshape(-1, 3)[rng.choice(m, n_per)]); S += [SES.index(session_of(i))] * n_per
    return np.concatenate(P).astype(float), np.array(S)


def resample(C, K):
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    t = np.linspace(0, d[-1], K)
    return np.stack([np.interp(t, d, C[:, k]) for k in range(3)], 1)

def fit_curve(P, K=200, iters=3, step=6, rad=26.0, mincnt=1):
    """Geodesic (Isomap-like) ordering of the dense colour tube, then a few principal-curve refinements.
    1) quantise colours (step), keep bins with >= mincnt pixels (drops sparse JPEG off-palette colours);
    2) graph between bin means closer than rad, edge weight = dist / sqrt(min count) (prefers the dense core);
    3) geodesic distance from the darkest bin = crude order; 4) median colour in order-bins -> initial curve;
    5) principal-curve iterations with fixed small smoothing (no folding: start is already ordered)."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import dijkstra
    q = (P // step).astype(int); key = q[:, 0] * 10**6 + q[:, 1] * 10**3 + q[:, 2]
    u, inv, cnt = np.unique(key, return_inverse=True, return_counts=True)
    X = np.zeros((len(u), 3)); np.add.at(X, inv, P); X /= cnt[:, None]
    keep = cnt >= mincnt; Xk = X[keep]; ck = cnt[keep]
    pr = cKDTree(Xk).query_pairs(rad, output_type='ndarray')
    d = np.linalg.norm(Xk[pr[:, 0]] - Xk[pr[:, 1]], axis=1) / np.sqrt(np.minimum(ck[pr[:, 0]], ck[pr[:, 1]]))
    n = len(Xk); Gm = coo_matrix((np.r_[d, d], (np.r_[pr[:, 0], pr[:, 1]], np.r_[pr[:, 1], pr[:, 0]])), shape=(n, n)).tocsr()
    # backbone = density-weighted shortest path from the coldest colour (min R) to the hottest (max G+B/2)
    src = np.argmin(Xk[:, 0] + 0.1 * Xk[:, 2]); dst = np.argmax(Xk[:, 0] + Xk[:, 1] + 0.1 * Xk[:, 2])
    geo, pred = dijkstra(Gm, indices=src, return_predecessors=True)
    if not np.isfinite(geo[dst]):   # hottest bin not connected: take the farthest reachable among the high-G bins
        ok = np.isfinite(geo); dst = np.where(ok)[0][np.argmax(Xk[ok, 0] + Xk[ok, 1] + 0.1 * Xk[ok, 2])]
    path = [dst]
    while path[-1] != src: path.append(pred[path[-1]])
    C0 = Xk[path[::-1]]
    C = resample(gaussian_filter1d(resample(C0, K), 2.0, axis=0, mode='nearest'), K)
    for it in range(iters):
        _, j = cKDTree(C).query(Xk)
        num = np.zeros((K, 3)); den = np.zeros(K)
        np.add.at(num, j, Xk * ck[:, None]); np.add.at(den, j, ck)
        num = gaussian_filter1d(num, 2.0, axis=0, mode='nearest'); den = gaussian_filter1d(den, 2.0, mode='nearest')
        newC = np.where(den[:, None] > 1e-3, num / np.maximum(den, 1e-9)[:, None], C)
        newC[0] = C[0]; newC[-1] = C[-1]
        C = resample(newC, K)
    # heat proxy h = R + G (+0.1B to separate the cold end) is monotone along this palette family
    # (R rises black->red, then G rises red->white). Remove folds: cut after the max of h and drop nodes
    # that fall below the running maximum.
    h = C[:, 0] + C[:, 1] + 0.1 * C[:, 2]
    C = C[:np.argmax(h) + 1]; h = h[:len(C)]
    keep = h >= np.maximum.accumulate(h) - 2.0
    return resample(C[keep], K)

def arclen(C):
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; return d / d[-1]

class Palette:
    def __init__(self, C, K=2000):
        self.C = resample(C, K); self.t = arclen(self.C); self.tree = cKDTree(self.C)
    def s(self, lw):
        sh = lw.shape[:-1]; d, j = self.tree.query(lw.reshape(-1, 3).astype(float))
        return self.t[j].reshape(sh), d.reshape(sh)

GROUPS = ['morning', 'noon-A', 'noon-B', 'afternoon']
_PAL = {}
def extend_hot(C):
    # a group whose sample never reached the hot end (afternoon stops at orange-yellow) would saturate s on hot spots:
    # continue it with a straight segment to white (the palette's end colour seen in morning/noon)
    if C[-1].sum() < 600:
        C = np.vstack([C, C[-1] + (np.array([255., 255., 250.]) - C[-1]) * np.linspace(0, 1, 30)[1:, None]])
    return C

def load_palette(name):
    if name not in _PAL: _PAL[name] = Palette(extend_hot(np.load(f'{O}/palette_curve_{name}.npy')))
    return _PAL[name]

def frame_group(i):
    return GROUPS[int(np.load(f'{O}/palette_groups.npy')[i])]

def s_frame(lw, i, presmooth=0.7):
    """s map of frame i: nearest point (arc length 0..1) on the curve of the frame's palette group; the colour image
    is lightly smoothed first (JPEG chroma noise)."""
    from scipy.ndimage import gaussian_filter
    x = np.stack([gaussian_filter(lw[..., k].astype(float), presmooth) for k in range(3)], -1) if presmooth else lw
    return load_palette(frame_group(i)).s(x)[0]

def kcurves(P, F, S, iters=4):
    """k-curves clustering of frames: start from session (noon split by the blue level of R~180 magenta), fit one curve
    per group, reassign every frame to the curve with the smallest median pixel distance, repeat."""
    g = np.zeros(218, int)
    for i in range(1, 218):
        s = int(S[F == i][0])
        if s == 0: g[i] = 0
        elif s == 2: g[i] = 3
        else:
            p = P[F == i]; m = (p[:, 0] >= 175) & (p[:, 0] < 190) & (p[:, 1] < 30)
            g[i] = 2 if (m.sum() > 15 and np.median(p[m, 2]) < 160) else 1
    log = []
    for it in range(iters):
        curves = [fit_curve(P[np.isin(F, np.where(g == k)[0])]) for k in range(4)]
        pals = [Palette(c) for c in curves]; D = np.full((218, 4), np.inf)
        for k in range(4):
            d = pals[k].s(P)[1]
            for i in range(1, 218): D[i, k] = np.median(d[F == i])
        ng = D.argmin(1); ng[0] = 0
        log.append(f'iter {it}: frames changing group {(ng[1:] != g[1:]).sum()}')
        g = ng
    curves = [fit_curve(P[np.isin(F, np.where(g == k)[0])]) for k in range(4)]
    pals = [Palette(c) for c in curves]
    for k in range(4):
        d = pals[k].s(P)[1]
        for i in range(1, 218): D[i, k] = np.median(d[F == i])
    return g, curves, D, log

if __name__ == '__main__':
    import os
    if os.path.exists(f'{O}/palette_sample.npy'):
        A = np.load(f'{O}/palette_sample.npy'); P, S = A[:, :3], A[:, 3].astype(int)
    else:
        P, S = sample(); np.save(f'{O}/palette_sample.npy', np.c_[P, S])
    F = np.repeat(np.arange(1, 218), len(P) // 217)
    lines = []
    # 1) pooled curve and per-session curves
    cs = {'all': fit_curve(P)}
    for k, nm in enumerate(SES): cs[nm] = fit_curve(P[S == k])
    for k, v in cs.items(): np.save(f'{O}/palette_curve_{k}.npy', v)
    ps = {k: Palette(v) for k, v in cs.items()}
    lines.append('== pooled vs per-session curves: median pixel distance (RGB units) to each curve')
    for k, nm in enumerate(SES):
        X = P[S == k]
        lines.append(f'{nm:9s} pixels: ' + ', '.join(f'{c}: {np.median(ps[c].s(X)[1]):.1f}' for c in ['all'] + SES))
    # 2) k-curve groups
    g, curves, D, log = kcurves(P, F, S)
    np.save(f'{O}/palette_groups.npy', g)
    for k, nm in enumerate(GROUPS): np.save(f'{O}/palette_curve_{nm}.npy', curves[k])
    pal = {nm: Palette(curves[k]) for k, nm in enumerate(GROUPS)}
    lines += ['', '== k-curves (4 groups) ' + '; '.join(log)]
    for k, nm in enumerate(GROUPS):
        fr = np.where(g == k)[0]; fr = fr[fr > 0]
        ses = sorted(set(session_of(i) for i in fr))
        lines.append(f'{nm}: {len(fr)} frames ({ses}); frames: ' + (','.join(map(str, fr)) if len(fr) < 30 else f'{fr.min()}..{fr.max()}'))
        lines.append(f'     curve {curves[k][0].astype(int)} -> {curves[k][-1].astype(int)}; per-frame median distance to own curve: '
                     f'median {np.median(D[fr, k]):.1f}, max {D[fr, k].max():.1f}; to the other curves (median over frames): '
                     + ', '.join(f'{GROUPS[j]} {np.median(D[fr, j]):.1f}' for j in range(4) if j != k))
        C = curves[k]
        for R0 in (140, 180, 210):
            j = np.where(C[:, 0] >= R0)[0]
            if len(j): lines.append(f'     first node with R>={R0}: {C[j[0]].astype(int)}')
        lines.append(f'     G level along the purple-red part: {np.median(C[(C[:,1]<40)&(C[:,0]>120),1]):.1f}; max R before G>40: {C[C[:,1]<40,0].max():.0f}')
    lines.append('')
    # 3) tau along each group curve: monotonicity and sensitivity
    for k, nm in enumerate(GROUPS):
        G = pal[nm]; tg = tau(G.C); ds = np.gradient(tg, G.t)
        speed = np.linalg.norm(np.gradient(G.C, G.t, axis=0), axis=1); rel = ds / speed / np.sqrt(3)
        X = P[np.isin(F, np.where(g == k)[0])]; sp, dp = G.s(X); relp = np.interp(sp, G.t, rel)
        rs = np.corrcoef(np.argsort(np.argsort(sp)), np.argsort(np.argsort(tau(X))))[0, 1]
        lines.append(f'{nm}: tau monotone along curve: {bool(np.all(ds > -1e-6))} (min dtau/ds {ds.min():.0f}, share of curve length with dtau/ds<0: '
                     f'{np.mean(ds<0):.3f}); Spearman(tau,s) over pixels {rs:.4f}; pixel s p1/5/50/95/99 '
                     + '/'.join(f'{np.percentile(sp,q):.3f}' for q in (1, 5, 50, 95, 99)))
        lines.append(f'     pixel share with relative tau sensitivity <0.25 (flat): {np.mean(relp<0.25):.3f}; <0 (inverted): {np.mean(relp<0):.3f}; median rel {np.median(relp):.2f}')
        for a in np.arange(0, 1, .1):
            m = (G.t >= a) & (G.t < a + .1); mp = (sp >= a) & (sp < a + .1)
            lines.append(f'       s[{a:.1f},{a+.1:.1f}) colour {G.C[m][0].astype(int)}->{G.C[m][-1].astype(int)}  tau {tg[m][0]:.0f}->{tg[m][-1]:.0f}  '
                         f'median rel {np.median(rel[m]):+.2f}  pixel share {mp.mean():.3f}')
    for f in ('palette_curve', 'palette_A', 'palette_B'):
        lab = np.load(f'{L}/work/{f}.npy')
        lines.append(f'lab work/{f}.npy ({len(lab)} nodes) -> my curves, median node distance: ' +
                     ', '.join(f'{nm} {np.median(pal[nm].tree.query(lab)[0]):.1f}' for nm in GROUPS))
    open(f'{O}/palette_stats.txt', 'w').write('\n'.join(lines) + '\n'); print('\n'.join(lines))

    fig, ax = plt.subplots(2, 4, figsize=(22, 9.5))
    for c, nm in enumerate(GROUPS):
        G = pal[nm]; a = ax[0, c]
        for k, col in zip(range(3), 'rgb'): a.plot(G.t, G.C[:, k], col, lw=2)
        a.imshow(G.C[None].astype(np.uint8), extent=(0, 1, -25, -5), aspect='auto'); a.set_ylim(-27, 260); a.set_xlim(0, 1)
        X = P[np.isin(F, np.where(g == c)[0])]; sp, _ = G.s(X); h, e = np.histogram(sp, 50, (0, 1))
        a2 = a.twinx(); a2.bar(e[:-1], h / h.sum(), width=.02, align='edge', alpha=.25, color='gray'); a2.set_yticks([])
        a.set_title(f'{nm} ({(g[1:]==c).sum()} frames): R,G,B vs s; grey = pixel share', fontsize=10); a.set_xlabel('s')
        a = ax[1, c]; tg = tau(G.C)
        r = np.random.default_rng(1).choice(len(X), min(15000, len(X)), replace=False)
        a.scatter(sp[r], tau(X[r]), s=1, c=X[r] / 255, alpha=.5)
        a.plot(G.t, tg, 'k', lw=2)
        ds = np.gradient(tg, G.t); speed = np.linalg.norm(np.gradient(G.C, G.t, axis=0), axis=1); rel = ds / speed / np.sqrt(3)
        a3 = a.twinx(); a3.plot(G.t, rel, 'm', lw=1); a3.axhline(0.25, color='m', ls=':'); a3.axhline(0, color='m', lw=.5); a3.set_ylim(-1, 2)
        a3.set_ylabel('relative sensitivity of tau (magenta)')
        a.set_xlabel('s'); a.set_ylabel('lab tau'); a.set_title(f'{nm}: lab tau vs s (pixels; black = tau on curve)', fontsize=10); a.set_xlim(0, 1)
    plt.tight_layout(); fig.savefig(f'{O}/palette.png', dpi=80)
