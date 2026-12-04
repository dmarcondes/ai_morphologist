# Derived from reviews/P1_map_s1_build.py by referee P (copied unchanged except: output dir /lab/work/r2/layout/out -> work/r2/layout/out).
"""Stage 1b: chain pairwise registrations into one map per session, bundle-refine, add leftover frames by
frame->map RANSAC.  Map units: median AT box size (projected) = 1.
Output /lab/work/r2/layout/out/maps.pkl  {sess: dict(sites (complex), G {frame: (a,b) frame px -> map}, assign {frame: site idx per box (-1 none)},
how {frame: 'tree'|'map'|reason}) }"""
import numpy as np, pickle, collections
from scipy.sparse.csgraph import minimum_spanning_tree, connected_components
from scipy.sparse import csr_matrix
from P1_map_lib import load_frames, apply, inv, compose, fit_sim, one2one, ransac_sim, SESS
OUT = '/lab/work/r2/layout/out'
F = load_frames()
R = pickle.load(open(f'{OUT}/pairs.pkl', 'rb'))
TOLF = 0.35  # registration tolerance as fraction of frame median AT size
TOLA = 0.6   # box->site assignment tolerance after registration (fraction of AT)
MERGE = 0.8  # merge sites closer than this (AT units) that are never boxed in the same frame


def edge_ok(r):
    return r is not None and r['n'] >= 4 and r['n'] - r['second'] >= 2


def build(sess):
    K = [k for k in sorted(F) if F[k]['sess'] == sess]
    idx = {k: q for q, k in enumerate(K)}
    W = np.zeros((len(K), len(K)))
    for i in K:
        for j in K:
            if i < j and edge_ok(R[(i, j)]):
                r = R[(i, j)]
                W[idx[i], idx[j]] = r['n'] + 2 * (r['n'] - r['second'])
    ncomp, lab = connected_components(csr_matrix(W > 0), directed=False)
    big = np.argmax(np.bincount(lab))
    comp = [K[q] for q in range(len(K)) if lab[q] == big]
    # maximum spanning tree (negate weights)
    Wn = np.where(W > 0, W.max() + 1 - W, 0)
    T = minimum_spanning_tree(csr_matrix(Wn)).toarray()
    T = ((T + T.T) > 0)
    deg = (W > 0).sum(1)
    ref = max(comp, key=lambda k: (deg[idx[k]], len(F[k]['z'])))
    G = {ref: (1 + 0j, 0j)}
    q = collections.deque([ref])
    while q:
        u = q.popleft()
        for v in np.where(T[idx[u]])[0]:
            v = K[v]
            if v in G:
                continue
            # T_uv maps u px -> v px ; we want G_v : v px -> ref = G_u o inv(T_uv)
            if u < v:
                Tuv = R[(u, v)]['T']
            else:
                Tuv = inv(R[(v, u)]['T'])
            G[v] = compose(G[u], inv(Tuv))
            q.append(v)
    how = {k: 'tree' for k in G}
    info = dict(ncomp_edges=int(ncomp), comp_sizes=sorted(np.bincount(lab).tolist(), reverse=True), ref=ref)
    sites, assign = refine(G, ref, init=True)
    sites, assign = merge_and_refine(G, ref, sites, assign)
    # leftover frames -> register to map
    changed = True
    while changed:
        changed = False
        unit = np.median([F[f]['s'][b] * abs(G[f][0]) for f in G for b in range(len(F[f]['z'])) if F[f]['at'][b]])
        for k in K:
            if k in G or k in how and how[k].startswith('fail_nboxes'):
                continue
            f = F[k]
            if len(f['z']) < 3:
                how[k] = f'fail_nboxes={len(f["z"])}'
                continue
            s0 = unit / f['medAT']
            lo, hi = (1 / 1.5, 1.5) if f['hasAT'] else (1 / 2.2, 2.2)
            r = ransac_sim(f['z'], sites, TOLF * unit, s0 * lo, s0 * hi, min_pair=0.5 * f['medAT'])
            how[k] = f'fail_map n={r["n"]} second={r["second"]} nbox={len(f["z"])}'
            if r['n'] >= 4 and r['n'] - r['second'] >= 2 or (r['n'] >= 3 and r['n'] == len(f['z']) and r['n'] - r['second'] >= 1):
                G[k] = r['T']; how[k] = f'map n={r["n"]} second={r["second"]}'; changed = True
        if changed:
            sites, assign = refine(G, ref, init=True)
            sites, assign = merge_and_refine(G, ref, sites, assign)
    # final units: median AT size = 1
    unit = np.median([F[f]['s'][b] * abs(G[f][0]) for f in G for b in range(len(F[f]['z'])) if F[f]['at'][b]])
    c0 = sites.mean()
    S = (1 / unit, -c0 / unit)
    G = {k: compose(S, g) for k, g in G.items()}
    sites = apply(S, sites)
    # orient the map: principal axis of sites horizontal
    ev, evec = np.linalg.eigh(np.cov(np.stack([sites.real, sites.imag])))
    ang = np.arctan2(evec[1, -1], evec[0, -1])
    Rr = (np.exp(-1j * ang), 0j)
    G = {k: compose(Rr, g) for k, g in G.items()}
    sites = apply(Rr, sites)
    sites, assign = refine(G, None, init=False, sites=sites, assign=assign)
    sites, assign = merge_and_refine(G, None, sites, assign)
    return dict(sites=sites, G=G, assign=assign, how=how, info=info, K=K)


def merge_and_refine(G, ref, sites, assign):
    for rnd in range(5):
        unit = np.median([F[f]['s'][b] * abs(G[f][0]) for f in G for b in range(len(F[f]['z'])) if F[f]['at'][b]])
        n = len(sites); nmerge = 0
        while True:
            n = len(sites)
            co = np.zeros((n, n), bool); nob = np.zeros(n)
            for k, a in assign.items():
                a = a[a >= 0]; nob[a] += 1; co[np.ix_(a, a)] = True
            D = np.abs(sites[:, None] - sites[None]) / unit
            D[co] = np.inf; np.fill_diagonal(D, np.inf)
            i, j = np.unravel_index(np.argmin(D), D.shape)
            if D[i, j] > MERGE:
                break
            i, j = min(i, j), max(i, j)
            sites[i] = (sites[i] * nob[i] + sites[j] * nob[j]) / (nob[i] + nob[j])
            sites = np.delete(sites, j)
            for k in assign:
                a = assign[k].copy(); a[a == j] = i; a[a > j] -= 1; assign[k] = a
            nmerge += 1
        sites, assign = refine(G, ref, init=False, sites=sites, assign=assign)
        if nmerge == 0:
            break
    return sites, assign


def refine(G, ref, init=True, sites=None, assign=None, iters=15):
    order = sorted(G, key=lambda k: -len(F[k]['z']))
    tol = {k: TOLA * F[k]['medAT'] * abs(G[k][0]) for k in G}
    if init:
        P, C = [], []  # site sums
        sites = np.zeros(0, complex); cnt = np.zeros(0)
        assign = {}
        for k in order:
            p = apply(G[k], F[k]['z']); a = -np.ones(len(p), int)
            m, _ = one2one(p, sites / np.maximum(cnt, 1), tol[k])
            for bi, si in m:
                a[bi] = si; sites[si] += p[bi]; cnt[si] += 1
            for bi in np.where(a < 0)[0]:
                a[bi] = len(sites); sites = np.append(sites, p[bi]); cnt = np.append(cnt, 1)
            assign[k] = a
        sites = sites / cnt
    for it in range(iters):
        # refit frame transforms (keep ref fixed if given)
        for k in G:
            if k == ref:
                continue
            a = assign[k]; ok = a >= 0
            if ok.sum() >= 2:
                g = fit_sim(F[k]['z'][ok], sites[a[ok]])
                r = np.abs(apply(g, F[k]['z'][ok]) - sites[a[ok]])
                tk = TOLA * F[k]['medAT'] * abs(g[0])
                good = r <= tk
                if good.sum() >= 2 and good.sum() < ok.sum():
                    g = fit_sim(F[k]['z'][ok][good], sites[a[ok]][good])
                G[k] = g
        tol = {k: TOLA * F[k]['medAT'] * abs(G[k][0]) for k in G}
        # reassign + new sites
        acc = collections.defaultdict(list)
        newassign = {}
        extra = []
        for k in order:
            p = apply(G[k], F[k]['z']); a = -np.ones(len(p), int)
            m, _ = one2one(p, sites, tol[k])
            for bi, si in m:
                a[bi] = si; acc[si].append(p[bi])
            for bi in np.where(a < 0)[0]:
                # try extra sites created this round
                d = [abs(p[bi] - np.mean(e[1])) for e in extra]
                used = set(a[a >= 0].tolist())
                j = int(np.argmin(d)) if d else -1
                if j >= 0 and d[j] <= tol[k] and (len(sites) + j) not in used:
                    extra[j][1].append(p[bi]); a[bi] = len(sites) + j
                else:
                    a[bi] = len(sites) + len(extra); extra.append((k, [p[bi]]))
            newassign[k] = a
        allsites = list(sites) + [np.mean(e[1]) for e in extra]
        for si, v in acc.items():
            allsites[si] = np.mean(v)
        for j, e in enumerate(extra):
            acc[len(sites) + j] = e[1]
        keep = [si for si in range(len(allsites)) if si in acc]
        remap = -np.ones(len(allsites), int); remap[keep] = np.arange(len(keep))
        sites = np.array([allsites[s] for s in keep])
        assign = {k: remap[a] for k, a in newassign.items()}
    return sites, assign


if __name__ == '__main__':
    M = {}
    for s in SESS:
        M[s] = build(s)
        n_reg = len(M[s]['G']); print(s, 'frames', len(M[s]['K']), 'registered', n_reg, 'sites', len(M[s]['sites']), M[s]['info'])
        fails = {k: v for k, v in M[s]['how'].items() if not (v == 'tree' or v.startswith('map'))}
        print('  not registered:', fails)
    pickle.dump(M, open(f'{OUT}/maps.pkl', 'wb'))
