"""P2_pattern_lib.py: shared helpers for the pattern measurement (read-only on the lab)."""
import sys, os, pickle, numpy as np
from scipy import ndimage as ndi
from scipy.spatial import ConvexHull
ROOT = '/lab'
sys.path.insert(0, ROOT + '/reviews')
from P2_panel import match
H, W = 512, 640
G = 2                                   # grid step (px)
gy, gx = np.mgrid[G // 2:H:G, G // 2:W:G]
GY = gy.ravel().astype(float); GX = gx.ravel().astype(float)
CELL = G * G

def session(fid):
    k = int(fid[1:])
    return 'morning' if k <= 75 else ('noon' if k <= 158 else 'afternoon')

def load_target(fid):
    t = np.load(f'{ROOT}/data/{fid}/frame_target.npz', allow_pickle=True)
    return t['boxes'].astype(float), [str(c) for c in t['classes']]

def load_lab():
    F = pickle.load(open(f'{ROOT}/work/r2/runs/final_r2/full.pkl', 'rb'))
    Lb = pickle.load(open(f'{ROOT}/work/r2/runs/final_r2/labels.pkl', 'rb'))
    return F, Lb

def errors(boxes, cls, y, x, score, lab=None):
    """returns (AP missed, AT missed, answers on no box, dict label->count of answers on no box)"""
    a = score >= 0
    pts = np.column_stack([y[a], x[a], score[a]])
    tf, pu = match(boxes, pts)
    ap = sum(1 for j in range(len(boxes)) if tf[j] < 0 and cls[j].startswith('ap'))
    at = sum(1 for j in range(len(boxes)) if tf[j] < 0 and cls[j].startswith('at'))
    fa = int((pu < 0).sum()); split = {}
    if lab is not None:
        la = lab[a][pu < 0]
        for v in (1, 0, -1, 2, 3): split[v] = int((la == v).sum())
    return ap, at, fa, split

def nn_dist(P, Q):
    """distance from each row of P to nearest row of Q"""
    if len(Q) == 0: return np.full(len(P), np.inf)
    return np.sqrt(((P[:, None, :] - Q[None, :, :]) ** 2).sum(-1)).min(1)

def lognorm_pdf(r, m, s):
    r = np.maximum(r, 1e-9)
    return np.exp(-0.5 * ((np.log(r) - m) / s) ** 2) / (r * s * np.sqrt(2 * np.pi))

class Frame:
    """grid geometry for one anchor set A (n,2 [y,x]) and unit d0"""
    def __init__(self, A, d0, core=0.45, rbin=0.05):
        self.A = np.asarray(A, float); self.d0 = d0
        self.rho_g = nn_dist(np.column_stack([GY, GX]), self.A) / d0
        self.out = self.rho_g >= core; self.core = core
        self.Aout = self.out.sum() * CELL
        self.rbin = rbin
        nb = int(self.rho_g.max() / rbin) + 2
        h = np.bincount((self.rho_g / rbin).astype(int), minlength=nb).astype(float)
        self.fbg = (h + 1e-3) / h.sum() / rbin          # density of rho for a uniform point of the frame
    def rho(self, P):
        return nn_dist(np.asarray(P, float), self.A) / self.d0
    def fbg_at(self, r):
        return self.fbg[np.clip((r / self.rbin).astype(int), 0, len(self.fbg) - 1)]
    # ---- ring
    def ring_setup(self, m, s):
        w = np.where(self.out, lognorm_pdf(self.rho_g, m, s) / self.fbg_at(self.rho_g), 0.0)
        return dict(m=m, s=s, Z=w.sum() * CELL, w=w)
    def ln_ring(self, R, P):
        r = self.rho(P)
        v = lognorm_pdf(r, R['m'], R['s']) / self.fbg_at(r)
        with np.errstate(divide='ignore'):
            return np.where(r >= self.core, np.log(v / R['Z'] * self.Aout), -np.inf)
    # ---- lattice
    def sites(self, vmax=1.6, excl=0.3):
        A = self.A; d0 = self.d0
        D = A[None, :, :] - A[:, None, :]                       # D[i,k] = a_k - a_i
        dd = np.sqrt((D ** 2).sum(-1)); np.fill_diagonal(dd, np.inf)
        V = D[dd <= vmax * d0]                                  # both signs automatically
        if len(V) == 0: return np.zeros((0, 2)), np.zeros(0, int)
        S = (A[:, None, :] + V[None, :, :]).reshape(-1, 2)
        gen = np.repeat(np.arange(len(A)), len(V))
        keep = nn_dist(S, A) > excl * d0
        return S[keep], gen[keep]
    def lat_setup(self, s, weighted=False):
        S, gen = self.sites(); sig = s * self.d0
        if len(S) == 0: return None
        if weighted:   # number of distinct generating anchors among sites within s d0
            dS = np.sqrt(((S[:, None, :] - S[None, :, :]) ** 2).sum(-1)) <= sig
            wts = np.array([len(np.unique(gen[dS[k]])) for k in range(len(S))], float)
        else: wts = np.ones(len(S))
        # grid field: deposit (bilinear) then Gaussian filter; used only for the normaliser
        dep = np.zeros(gy.shape)
        cy = (S[:, 0] - G // 2) / G; cx = (S[:, 1] - G // 2) / G
        iy = np.floor(cy).astype(int); ix = np.floor(cx).astype(int); fy = cy - iy; fx = cx - ix
        for oy, ox, ww in ((0, 0, (1 - fy) * (1 - fx)), (1, 0, fy * (1 - fx)), (0, 1, (1 - fy) * fx), (1, 1, fy * fx)):
            yy = iy + oy; xx = ix + ox; ok = (yy >= 0) & (yy < gy.shape[0]) & (xx >= 0) & (xx < gy.shape[1])
            np.add.at(dep, (yy[ok], xx[ok]), (wts * ww)[ok])
        fld = ndi.gaussian_filter(dep, sig / G, mode='constant', truncate=5.0) / CELL
        fld = fld.ravel()
        Z = (fld * self.out).sum() * CELL
        return dict(S=S, w=wts, sig=sig, Z=Z, fld=fld)
    def ln_lat(self, Lt, P):
        P = np.asarray(P, float)
        if Lt is None: return np.zeros(len(P))
        d2 = ((P[:, None, :] - Lt['S'][None, :, :]) ** 2).sum(-1)
        v = (Lt['w'][None, :] * np.exp(-0.5 * d2 / Lt['sig'] ** 2)).sum(1) / (2 * np.pi * Lt['sig'] ** 2)
        r = self.rho(P)
        with np.errstate(divide='ignore'):
            return np.where(r >= self.core, np.log(v / Lt['Z'] * self.Aout), -np.inf)

def hull_dist(A, P):
    """signed-free: 0 inside convex hull of A, else Euclidean distance to the hull polygon"""
    A = np.asarray(A, float); P = np.asarray(P, float)
    try: h = ConvexHull(A); V = A[h.vertices]
    except Exception: V = A
    if len(V) < 3:
        # degenerate: distance to segment set
        segs = [(V[i], V[(i + 1) % len(V)]) for i in range(len(V))]
        return np.min([_segdist(P, a, b) for a, b in segs], 0)
    from matplotlib.path import Path
    inside = Path(V[:, ::-1]).contains_points(P[:, ::-1])
    dmin = np.min([_segdist(P, V[i], V[(i + 1) % len(V)]) for i in range(len(V))], 0)
    return np.where(inside, 0.0, dmin)

def _segdist(P, a, b):
    ab = b - a; t = np.clip(((P - a) @ ab) / max(ab @ ab, 1e-12), 0, 1)
    return np.sqrt(((P - (a + t[:, None] * ab)) ** 2).sum(1))

def perp(A, P):
    """|perpendicular coordinate| of P w.r.t. the principal axis of A (through A's mean)"""
    A = np.asarray(A, float); mu = A.mean(0)
    w, U = np.linalg.eigh(np.cov((A - mu).T)); u2 = U[:, 0]   # smallest-variance direction
    return np.abs((np.asarray(P, float) - mu) @ u2)

def auc(pos, neg):
    pos = np.asarray(pos, float); neg = np.asarray(neg, float)
    pos = pos[~np.isnan(pos)]; neg = neg[~np.isnan(neg)]
    if len(pos) == 0 or len(neg) == 0: return np.nan
    from scipy.stats import rankdata
    allv = np.concatenate([pos, neg]); allv = np.where(np.isneginf(allv), -1e300, allv)
    r = rankdata(allv)
    return (r[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg))
