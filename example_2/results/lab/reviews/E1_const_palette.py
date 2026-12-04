# Referee: thermal scalar (item 5). (a) grey test statistics per frame; (b) palette curve per session, independently
# ordered (geodesic on a kNN graph of colour bins from flat pixels), scalar monotonicity along it, origin of 160/60.
import numpy as np, json
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra, connected_components
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
L = '/lab'
rng = np.random.default_rng(0)
def scalar(C):
    C = np.asarray(C, float); R, G, B = C[..., 0], C[..., 1], C[..., 2]
    return R + G + B * np.clip((G - 160.0) / 60.0, 0, 1)
out = []
def P(*a):
    s = ' '.join(str(x) for x in a); print(s); out.append(s)

# ---- (a) grey test
rb = []; rg = []; tod = []; flat = {}; allp = {}
for i in range(1, 218):
    lw = np.load(f'{L}/data/f{i:04d}/lwir.npy'); t = json.load(open(f'{L}/data/f{i:04d}/frame.json'))['time_of_day']
    f = lw.astype(np.float32); rb.append(np.mean(np.abs(f[..., 0] - f[..., 2]))); rg.append(np.mean(np.abs(f[..., 0] - f[..., 1]))); tod.append(t)
    rng3 = sum(ndi.maximum_filter(f[..., c], 3) - ndi.minimum_filter(f[..., c], 3) for c in range(3))
    Pf = lw[rng3 <= 9].reshape(-1, 3)
    if len(Pf) > 4000: Pf = Pf[rng.choice(len(Pf), 4000, replace=False)]
    Pa = lw.reshape(-1, 3)[rng.choice(512 * 640, 4000, replace=False)]
    flat.setdefault(t, []).append(Pf); allp.setdefault(t, []).append(Pa)
rb = np.array(rb); rg = np.array(rg); tod = np.array(tod)
P('## (a) grey test: per-frame mean|R-B| and mean|R-G| (threshold 4 for grey)')
for s in ['morning', 'noon', 'afternoon', 'all']:
    m = (tod == s) if s != 'all' else np.ones(len(tod), bool)
    P(f'  {s:9s} mean|R-B| min {rb[m].min():.1f} median {np.median(rb[m]):.1f} max {rb[m].max():.1f};  mean|R-G| min {rg[m].min():.1f} median {np.median(rg[m]):.1f} max {rg[m].max():.1f}')
P(f'  frames classed grey by model.py: {int(np.sum((rb < 4) & (rg < 4)))} of 217; smallest max(mean|R-B|,mean|R-G|) = {np.maximum(rb, rg).min():.1f}; smallest min(.) = {np.minimum(rb,rg).min():.1f}')

# ---- (b) palette per session
def project(Pp, C):
    seg = C[1:] - C[:-1]; Lg = np.linalg.norm(seg, axis=1); cum = np.concatenate([[0], np.cumsum(Lg)])
    best = np.full(len(Pp), np.inf); tb = np.zeros(len(Pp)); ib = np.zeros(len(Pp), int)
    for i in range(len(seg)):
        if Lg[i] < 1e-9: continue
        a = np.clip(((Pp - C[i]) @ seg[i]) / Lg[i] ** 2, 0, 1); d = np.linalg.norm(Pp - (C[i] + a[:, None] * seg[i]), axis=1)
        m = d < best; best[m] = d[m]; tb[m] = cum[i] + a[m] * Lg[i]; ib[m] = i
    return tb, best, ib
def curve(S, nk=80):
    """palette curve without using the lab scalar: diameter path of a kNN graph of colour bins (double sweep),
    oriented so that it starts at the purple/black end (palette semantics: black-purple-red-yellow-white),
    resampled to equal arc length, then refined as a principal curve (medians of the projected pixels)."""
    q = (S // 4).astype(int); key = q[:, 0] * 4096 + q[:, 1] * 64 + q[:, 2]
    u, inv, cnt = np.unique(key, return_inverse=True, return_counts=True)
    keep = cnt >= 3; cen = np.array([np.bincount(inv, S[:, c], len(u)) / cnt for c in range(3)]).T[keep]
    tr = cKDTree(cen); d, j = tr.query(cen, 11)
    I = np.repeat(np.arange(len(cen)), 10); J = j[:, 1:].ravel(); D = d[:, 1:].ravel()
    G = coo_matrix((D, (I, J)), shape=(len(cen), len(cen))).tocsr(); G = G.maximum(G.T)
    nc, lab = connected_components(G); big = np.flatnonzero(lab == np.argmax(np.bincount(lab)))
    d0 = dijkstra(G, indices=big[0]); d0[np.isinf(d0)] = -1; a = int(np.argmax(d0))
    da, pred = dijkstra(G, indices=a, return_predecessors=True); da[np.isinf(da)] = -1; b = int(np.argmax(da))
    path = [b]
    while path[-1] != a: path.append(pred[path[-1]])
    C = cen[path]
    if (C[-1, 2] - C[-1, 0]) > (C[0, 2] - C[0, 0]): C = C[::-1]      # start at the more purple (blue-minus-red) end
    def resample(C, n):
        Lg = np.linalg.norm(np.diff(C, axis=0), axis=1); cum = np.concatenate([[0], np.cumsum(Lg)])
        s = np.linspace(0, cum[-1], n); return np.array([np.interp(s, cum, C[:, k]) for k in range(3)]).T
    C = ndi.uniform_filter1d(C, 5, axis=0, mode='nearest'); C = resample(C, nk)
    for _ in range(5):
        t, dd, sg = project(S, C); Lg = np.linalg.norm(np.diff(C, axis=0), axis=1); cum = np.concatenate([[0], np.cumsum(Lg)])
        Cn = C.copy(); h = (cum[-1] / (nk - 1)) / 2
        for k in range(nk):
            m = np.abs(t - cum[k]) <= h
            if m.sum() >= 15: Cn[k] = np.median(S[m], 0)
        C = resample(ndi.uniform_filter1d(Cn, 3, axis=0, mode='nearest'), nk)
    return C
fig, axs = plt.subplots(2, 3, figsize=(18, 9))
curves = {}
for k, s in enumerate(['morning', 'noon', 'afternoon']):
    S = np.concatenate(flat[s]).astype(float); A = np.concatenate(allp[s]).astype(float)
    S = S[rng.choice(len(S), min(len(S), 120000), replace=False)]
    C = curve(S); curves[s] = C; T = scalar(C); dT = np.diff(T)
    t, dist, seg = project(A, C); tf, distf, segf = project(S, C)
    bad = dT <= 0; P(f'\n## (b) session {s}: {len(S)} flat px, {len(A)} random px; curve of {len(C)} knots, from {np.round(C[0]).astype(int).tolist()} to {np.round(C[-1]).astype(int).tolist()}')
    P(f'  residual distance of flat px to curve: median {np.median(distf):.1f} p90 {np.percentile(distf,90):.1f};  of random px: median {np.median(dist):.1f} p90 {np.percentile(dist,90):.1f}')
    P('  knots (R,G,B,scalar):', [tuple(int(round(v)) for v in (*c, sc)) for c, sc in zip(C, T)])
    P(f'  segments where the scalar does not increase: {np.flatnonzero(bad).tolist()}; sum of drops {dT[bad].sum():.1f} vs total rise {dT[~bad].sum():.1f}')
    P(f'  fraction of random px projected on such segments: {np.isin(seg, np.flatnonzero(bad)).mean():.3f}; of flat px: {np.isin(segf, np.flatnonzero(bad)).mean():.3f}')
    # monotone (isotonic) envelope: how much of the palette is in a region where scalar is below its running max (= overlaps an earlier colour)
    run = np.maximum.accumulate(T); amb = T < run - 1e-9
    P(f'  knots whose scalar is below an earlier knot (scalar ambiguous): {np.flatnonzero(amb).tolist()}; random px on those knots\' segments: {np.isin(seg, np.flatnonzero(amb[1:])).mean():.3f}')
    # where does B begin to rise in the last (yellow->white) leg?  B minimum after the R plateau
    iR = np.flatnonzero(C[:, 0] >= 245);
    if len(iR):
        j0 = iR[0] + np.argmin(C[iR[0]:, 2]);
        P(f'  last leg: R>=245 from knot {iR[0]}; B minimum at knot {j0} (G={C[j0,1]:.0f}, B={C[j0,2]:.0f}); G at end {C[-1,1]:.0f}, B at end {C[-1,2]:.0f}')
        rise = np.flatnonzero((np.arange(len(C)) > j0) & (C[:, 2] > C[j0, 2] + 15))
        if len(rise): P(f'  B exceeds its minimum by 15 from knot {rise[0]} (G={C[rise[0],1]:.0f}); G gain from there to the end: {C[-1,1]-C[rise[0],1]:.0f}')
    ax = axs[0, k]; ax.plot(C[:, 0], 'r'); ax.plot(C[:, 1], 'g'); ax.plot(C[:, 2], 'b'); ax2 = ax.twinx(); ax2.plot(T, 'k', lw=2); ax2.set_ylabel('lab scalar')
    for j in np.flatnonzero(bad): ax.axvspan(j, j + 1, color='0.8')
    ax.set_title(f'{s}: palette knots (R,G,B) and scalar (black); grey = scalar not increasing'); ax.set_xlabel('knot (independent ordering)')
    ax = axs[1, k]; h, e = np.histogram(t, 80); ax.bar((e[1:] + e[:-1]) / 2, h, width=e[1] - e[0], color='0.5')
    ax.set_title(f'{s}: random lwir pixels by arc length along the curve'); ax.set_xlabel('arc length')
plt.tight_layout(); plt.savefig(f'{L}/reviews/E1_const_palette.png', dpi=70)
# lab's curves for comparison
for n in ['palette_A', 'palette_B', 'palette_curve']:
    C = np.load(f'{L}/work/{n}.npy'); T = scalar(C); dT = np.diff(T)
    P(f'\nlab {n}: {len(C)} knots from {np.round(C[0]).astype(int).tolist()} to {np.round(C[-1]).astype(int).tolist()}; non-increasing scalar steps {np.flatnonzero(dT<=0).tolist()} (sum of drops {dT[dT<=0].sum():.0f}, total rise {dT[dT>0].sum():.0f})')
np.savez('/tmp/revE_const/palette_curves.npz', **curves)
open('/tmp/revE_const/palette.txt', 'w').write('\n'.join(out))
