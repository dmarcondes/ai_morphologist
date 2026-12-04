# Derived from reviews/P1_map_lib.py by referee P (copied unchanged except: output dir /lab/work/r2/layout/out -> work/r2/layout/out; match() inlined from reviews/P1_panel.py, no sys.path to reviews/).
"""P1_map_lib: shared helpers for the field-map (layout) analysis.
Points are complex numbers z = x + 1j*y (image coords). A similarity is (a, b): z' = a*z + b
(a complex: scale |a|, rotation arg(a); no reflection)."""
import numpy as np, json, sys
from scipy.optimize import linear_sum_assignment
L = '/lab'


def match(boxes, pts, thr):
    """verbatim copy of reviews/P1_panel.py:match (first box in list order within 2 px, answers by decreasing score)."""
    pts=pts[pts[:,2]>=thr] if len(pts) else pts
    order=np.argsort(-pts[:,2]) if len(pts) else []
    found=-np.ones(len(boxes),int); used=np.zeros(len(pts),bool)
    for j in order:
        y,x=pts[j,:2]
        for k,b in enumerate(boxes):
            if found[k]<0 and b[0]-2<=y<=b[2]+2 and b[1]-2<=x<=b[3]+2:
                found[k]=j; used[j]=True; break
    return pts,found,used


AP_AT_RATIO = 0.45  # median AP box size / median AT box size (frames with both), measured
SESS = ['morning', 'noon', 'afternoon']


def fid(i):
    return f'f{i:04d}'


def load_frames():
    F = {}
    for i in range(1, 218):
        k = fid(i)
        t = np.load(f'{L}/data/{k}/frame_target.npz', allow_pickle=True)
        b = t['boxes'].astype(float).reshape(-1, 4); c = np.array([str(x) for x in t['classes']])
        m = json.load(open(f'{L}/data/{k}/frame.json'))
        z = (b[:, 1] + b[:, 3]) / 2 + 1j * (b[:, 0] + b[:, 2]) / 2
        s = np.sqrt(np.maximum(b[:, 2] - b[:, 0], 1) * np.maximum(b[:, 3] - b[:, 1], 1))
        at = np.array([x.startswith('at') for x in c], bool)
        if at.any():
            med = float(np.median(s[at]))
        elif len(s):
            med = float(np.median(s)) / AP_AT_RATIO
        else:
            med = np.nan
        o = np.load(f'{L}/organiser_runs/round_1/outputs/{k}.npz')
        F[k] = dict(id=k, n=i, sess=m['time_of_day'], boxes=t['boxes'].reshape(-1, 4), cls=c, z=z, s=s, at=at,
                    medAT=med, hasAT=bool(at.any()), mines=o['mines'], thr=float(o['threshold']))
    return F


def apply(T, z):
    return T[0] * z + T[1]


def inv(T):
    return (1 / T[0], -T[1] / T[0])


def compose(T2, T1):  # T2 after T1
    return (T2[0] * T1[0], T2[0] * T1[1] + T2[1])


def fit_sim(zs, ws):
    """LS similarity a*zs+b ~ ws."""
    zs = np.asarray(zs); ws = np.asarray(ws)
    zm, wm = zs.mean(), ws.mean()
    dz, dw = zs - zm, ws - wm
    den = (np.abs(dz) ** 2).sum()
    a = (np.conj(dz) * dw).sum() / den if den > 0 else 1
    return (a, wm - a * zm)


def one2one(P, B, tol):
    """greedy-optimal (Hungarian) one-to-one match of projected points P to B within tol."""
    if len(P) == 0 or len(B) == 0:
        return np.zeros((0, 2), int), np.zeros(0)
    D = np.abs(P[:, None] - B[None, :])
    C = np.where(D <= tol, D, 1e6)
    r, c = linear_sum_assignment(C)
    ok = C[r, c] < 1e5
    return np.stack([r[ok], c[ok]], 1), D[r[ok], c[ok]]


def ransac_sim(A, B, tol, smin, smax, min_pair=0.0, chunk=20000, topk=40, Bmask_inside=None):
    """Exhaustive 2-point hypotheses mapping A->B.  tol in B units.
    Returns dict(best T, n inliers, matches, resid, second (best distinct count), Tsecond)."""
    A = np.asarray(A); B = np.asarray(B)
    nA, nB = len(A), len(B)
    out = dict(T=None, n=0, m=np.zeros((0, 2), int), res=np.zeros(0), second=0, T2=None)
    if nA < 2 or nB < 2:
        return out
    ia, ja = np.triu_indices(nA, 1)
    dA = A[ja] - A[ia]
    keep = np.abs(dA) >= min_pair
    ia, ja, dA = ia[keep], ja[keep], dA[keep]
    kb, lb = np.where(~np.eye(nB, dtype=bool))
    dB = B[lb] - B[kb]
    # scale filter
    absA = np.abs(dA); absB = np.abs(dB)
    hyps = []
    for p in range(len(ia)):
        s = absB / absA[p]
        q = np.where((s >= smin) & (s <= smax))[0]
        if len(q):
            a = dB[q] / dA[p]
            b = B[kb[q]] - a * A[ia[p]]
            hyps.append(np.stack([a, b], 1))
    if not hyps:
        return out
    H = np.concatenate(hyps)
    cnt = np.empty(len(H), int); rsum = np.empty(len(H))
    for c0 in range(0, len(H), chunk):
        h = H[c0:c0 + chunk]
        P = h[:, :1] * A[None, :] + h[:, 1:]
        d = np.abs(P[:, :, None] - B[None, None, :]).min(2)
        inl = d <= tol
        cnt[c0:c0 + chunk] = inl.sum(1)
        rsum[c0:c0 + chunk] = np.where(inl, d, 0).sum(1)
    order = np.lexsort((rsum, -cnt))[:20000]
    # pick up to topk mutually distinct raw hypotheses (dedupe by projection of A)
    Pw = H[order, :1] * A[None, :] + H[order, 1:]
    alive = np.ones(len(order), bool); sel = []
    while alive.any() and len(sel) < topk:
        q = np.argmax(alive)
        sel.append(order[q])
        dup = np.median(np.abs(Pw - Pw[q]), 1) <= tol
        alive &= ~dup
    # refine selected hypotheses with one-to-one matching + LS refit
    cands = []
    for o in sel:
        T = (H[o, 0], H[o, 1])
        for _ in range(3):
            m, r = one2one(apply(T, A), B, tol)
            if len(m) < 2:
                break
            T = fit_sim(A[m[:, 0]], B[m[:, 1]])
            s_ = abs(T[0])
            if not (smin * 0.8 <= s_ <= smax * 1.25):
                break
        m, r = one2one(apply(T, A), B, tol)
        cands.append((len(m), r.sum() if len(m) else 0, T, m, r))
    cands.sort(key=lambda c: (-c[0], c[1]))
    best = cands[0]
    PA = apply(best[2], A)
    second, T2 = 0, None
    for c in cands[1:]:
        if np.median(np.abs(apply(c[2], A) - PA)) > tol:
            second, T2 = c[0], c[2]
            break
    out.update(T=best[2], n=best[0], m=best[3], res=best[4], second=second, T2=T2)
    return out
