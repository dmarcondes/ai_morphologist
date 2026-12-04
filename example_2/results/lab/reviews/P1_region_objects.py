"""P1_region_objects: merge candidates into objects, compute scores (a priori, no targets).
candidate score s = max(z,0) * solidity * stab
merge: greedy in decreasing s; a candidate joins an object if centroid distance < d_rep/3 and
       d ratio in [1/1.5, 1.5]; the representative is the first (highest s) member.
npairs: distinct (scalar, polarity) among members.
bullseye depth (alternating polarity): depth(c) = max over candidates j nested in c
       (dist < 0.25 d_c, area_j < 0.6 area_c, polarity_j != polarity_c) of 1 + depth(j); object depth =
       max over members, capped at 3.  depth_any: same without the polarity condition (reported only).
scores: S = s_rep ; S_nested = S*(1+depth) ; S_multi = S*sqrt(npairs)
"""
import numpy as np, os, sys
import numba
from multiprocessing import Pool
C = '/tmp/revP/region/cand'; O = '/tmp/revP/region/obj'
COLS = 'si pol li cy cx area d sol stab z border seed y0 x0 y1 x1'.split()
ix = {c: i for i, c in enumerate(COLS)}


@numba.njit(cache=False)
def merge(cy, cx, d):
    n = len(cy)
    obj = -np.ones(n, np.int64)
    rep = np.empty(n, np.int64); m = 0
    for i in range(n):           # assumed sorted by decreasing s
        for k in range(m):
            r = rep[k]
            if d[i] / d[r] > 1.5 or d[r] / d[i] > 1.5: continue
            dy = cy[i] - cy[r]; dx = cx[i] - cx[r]
            if dy * dy + dx * dx < (d[r] / 3) ** 2:
                obj[i] = k; break
        if obj[i] < 0:
            rep[m] = i; obj[i] = m; m += 1
    return obj, rep[:m]


@numba.njit(cache=False)
def depth(cy, cx, d, area, pol, alt):
    n = len(cy)
    order = np.argsort(area)
    dep = np.zeros(n, np.int64)
    for a in range(n):
        i = order[a]
        best = 0
        for b in range(a):
            j = order[b]
            if area[j] >= 0.6 * area[i]: break
            if alt and pol[j] == pol[i]: continue
            dy = cy[i] - cy[j]; dx = cx[i] - cx[j]
            if dy * dy + dx * dx < (0.25 * d[i]) ** 2:
                if 1 + dep[j] > best: best = 1 + dep[j]
        dep[i] = best
    return dep


def run(fid):
    R = np.load(f'{C}/{fid}.npz')['c']
    s = np.maximum(R[:, ix['z']], 0) * R[:, ix['sol']] * R[:, ix['stab']]
    o = np.argsort(-s, kind='stable'); R = R[o]; s = s[o]
    cy, cx, d, area, pol = (np.ascontiguousarray(R[:, ix[k]]) for k in ('cy', 'cx', 'd', 'area', 'pol'))
    obj, rep = merge(cy, cx, d)
    dalt = np.minimum(depth(cy, cx, d, area, pol, True), 3)
    dany = np.minimum(depth(cy, cx, d, area, pol, False), 3)
    m = len(rep)
    Dalt = np.zeros(m, int); Dany = np.zeros(m, int); npairs = np.zeros(m, int); nmem = np.bincount(obj, minlength=m)
    np.maximum.at(Dalt, obj, dalt); np.maximum.at(Dany, obj, dany)
    pair = (R[:, ix['si']] * 2 + (R[:, ix['pol']] > 0)).astype(int)
    pm = np.zeros((m, 10), bool); pm[obj, pair] = True; npairs = pm.sum(1)
    S = s[rep]
    np.savez_compressed(f'{O}/{fid}.npz', rep=R[rep], S=S, S_nested=S * (1 + Dalt), S_multi=S * np.sqrt(npairs),
                        depth=Dalt, depth_any=Dany, npairs=npairs, nmem=nmem)
    return fid, len(R), m


if __name__ == '__main__':
    os.makedirs(O, exist_ok=True)
    ids = sys.argv[1:] or sorted(f[:-4] for f in os.listdir(C))
    with Pool(4) as p:
        for r in p.imap_unordered(run, ids):
            print(*r, flush=True)
