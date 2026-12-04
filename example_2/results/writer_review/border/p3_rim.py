"""Part 3: the rim statistic of s20 part (c) at the boxes and at random background positions, FRAMES[::3], border 'arc'.
Output: p3_rim.npz in this directory."""
import os, sys
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[v] = '1'
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
ROOTR = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOTR, 'writer', 'scripts', 'lib')); from common import *
from multiprocessing import Pool
OPDIR = os.path.join(ROOTR, 'writer', 'operator'); ARC = True; PM = 'constant'; H, W = 512, 640; NRAND = 20

def box_ks(boxes, radii):
    """s20's choice: centre, k nearest to the half-size, kept if the centre is at least 2 r_k from the border"""
    out = []
    for b in boxes:
        cy, cx = int(round((b[0] + b[2]) / 2)), int(round((b[1] + b[3]) / 2)); hs = 0.25 * ((b[2] - b[0] + 1) + (b[3] - b[1] + 1)); k = int(np.argmin(np.abs(radii - hs)))
        if min(cy, cx, H - 1 - cy, W - 1 - cx) < 2 * radii[k]: continue
        out.append((cy, cx, k))
    return out

def one(arg):
    fi, f, kdist = arg
    M = load_model(OPDIR); P = M.PARAMS; u = load(f); rgb = u['rgb']; radii = P['radii']; nr = len(radii)
    cv = M.Conv((H, W), int(2.5 * radii.max()) + 4); Y = M.whiten(rgb); ch = [Y[..., c] for c in range(3)]
    e1, e2 = M.orientation_field(ch, P['sigma_v'], P['w_cap']); l1, l2 = M.line_field(ch, P['sigma_v'], P['w_cap'])
    FV = (cv.fft(e1 + l1, PM), cv.fft(e2 + l2, PM)); yy, xx = np.mgrid[0:H, 0:W]; db = np.minimum(np.minimum(yy, H - 1 - yy), np.minimum(xx, W - 1 - xx))
    inbox = np.zeros((H, W), bool)
    for b in u['boxes'].astype(int): inbox[max(b[0] - 30, 0):b[2] + 31, max(b[1] - 30, 0):b[3] + 31] = True
    cache = {}
    def Ak(k):
        if k not in cache:
            A = M.ring_alignment(cv, FV[0], FV[1], radii[k], P['ring_hw'], ARC); cache[k] = (A, A[~inbox].std())
        return cache[k]
    def stats(cy, cx, k):
        best = -9
        for kk in (max(k - 1, 0), k, min(k + 1, nr - 1)):
            A, sd = Ak(kk); best = max(best, A[max(cy - 3, 0):cy + 4, max(cx - 3, 0):cx + 4].max() / sd)
        A, sd = Ak(k); return best, A[cy, cx] / sd
    box = [(k,) + stats(cy, cx, k) for cy, cx, k in box_ks(u['boxes'], radii)]
    rng = np.random.default_rng(12345 + fi); ks = rng.choice(np.arange(nr), size=NRAND, p=kdist); rnd = []
    for k in ks:
        ok = np.argwhere(~inbox & (db >= 2 * radii[k]))
        if len(ok) == 0: continue
        cy, cx = ok[rng.integers(len(ok))]; rnd.append((k,) + stats(int(cy), int(cx), int(k)))
    return np.array(box).reshape(-1, 3), np.array(rnd).reshape(-1, 3)

if __name__ == '__main__':
    fr = FRAMES[::3]; radii = load_model(OPDIR).PARAMS['radii']
    kb = np.array([k for f in fr for _, _, k in box_ks(targets(f)[0], radii)])
    kdist = np.bincount(kb, minlength=len(radii)) / len(kb)
    with Pool(2) as p: R = p.map(one, [(i, f, kdist) for i, f in enumerate(fr)], chunksize=1)
    B = np.concatenate([r[0] for r in R]); Rn = np.concatenate([r[1] for r in R])
    np.savez(os.path.join(HERE, 'p3_rim.npz'), box=B, rnd=Rn, kdist=kdist, frames=np.array(fr))
    print('boxes', len(B), 'random', len(Rn))
