"""P2_thermal_run.py KIND WORKER NWORKERS  -- resumable worker; one result file per frame / variant.
KIND: check (10 frames, unmodified operator), A (visible-only cover, 217 frames), B (grey thermal implants, 60 frames).
Outputs: /tmp/p2/thermal/{check,A,B}/..."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import P2_thermal_common as C
import numpy as np
from scipy import ndimage as ndi

def save(path, **kw):
    tmp = path + '.tmp.npz'; np.savez(tmp, **kw); os.replace(tmp, path)

CHECK_FIDS = ['f%04d' % i for i in (1, 23, 45, 67, 89, 111, 133, 155, 177, 199)]

def job_check(fid):
    p = f'{C.OUT}/check/{fid}.npz'
    if os.path.exists(p): return
    rgb, lw, b, c, m = C.load(fid); t = time.time(); M, thr = C.run_op(rgb, lw, m)
    save(p, mines=M, threshold=thr, sec=time.time() - t)

def job_A(fid):
    p = f'{C.OUT}/A/{fid}.npz'
    if os.path.exists(p): return
    rgb, lw, boxes, cls, m = C.load(fid); n = int(fid[1:])
    rng = np.random.default_rng(200000 + n)       # the harness's minefree seed: visible image identical to set 'minefree'
    rgb2, lw2, log = C.ts().cover(rgb, lw, boxes, list(range(len(boxes))), rng)
    if rgb2 is None:
        save(p, failed=str(log)); return
    t = time.time(); M, thr = C.run_op(rgb2, lw.copy(), m)     # thermal: the ORIGINAL lwir, untouched
    save(p, mines=M, threshold=thr, sec=time.time() - t, n_small=sum(L['mode'] == 'small' for L in log),
         lw_changed_by_cover=int((lw2 != lw).any(axis=2).sum()))

# ------------------------------------------------------------------ Test B
def b_frames():
    out = []
    for s, (a, e) in C.ts().SESS.items():
        ids = ['f%04d' % i for i in range(a, e + 1)]
        def has_at(f): return any(str(x).startswith('at') for x in np.load(f'{C.ROOT}/data/{f}/frame_target.npz', allow_pickle=True)['classes'])
        sel = [f for f in ids[::4] if has_at(f)][:20]
        extra = [f for f in ids[2::4] if has_at(f)]        # fill-in when every 4th frame gives < 20 (documented)
        sel += extra[:20 - len(sel)]
        out += sorted(sel)
    return out

def grey_of(lw, fid):
    return C.ts().thermal('therm_arclen', lw, fid)[0]

def frame_params(fid):
    rgb, lw, boxes, cls, m = C.load(fid)
    S = np.sqrt((boxes[:, 2] - boxes[:, 0] + 1.0) * (boxes[:, 3] - boxes[:, 1] + 1.0))
    at = np.array([c.startswith('at') for c in cls])
    R_AT = (np.median(S[at]) - 4) / 2
    g = grey_of(lw, fid)[..., 0].astype(np.float64)
    res = g - ndi.median_filter(g, 31, mode='reflect')
    s = 1.4826 * np.median(np.abs(res - np.median(res)))
    return rgb, lw, boxes, cls, m, g, R_AT, s

def dist_to_box(p, boxes):
    dy = np.maximum(np.maximum(boxes[:, 0] - p[0], p[0] - boxes[:, 2]), 0)
    dx = np.maximum(np.maximum(boxes[:, 1] - p[1], p[1] - boxes[:, 3]), 0)
    return np.hypot(dy, dx)

def place_random(fid, boxes, ans, R_AT, n=6):
    rng = np.random.default_rng(500000 + int(fid[1:])); P = []
    H, W = 512, 640; m = 3 * R_AT
    for _ in range(50000):
        y, x = rng.uniform(m, H - 1 - m), rng.uniform(m, W - 1 - m)
        if len(boxes) and dist_to_box((y, x), boxes).min() < 3 * R_AT: continue
        if P and np.hypot(*(np.array(P) - (y, x)).T).min() < 3 * R_AT: continue
        if len(ans) and np.hypot(ans[:, 0] - y, ans[:, 1] - x).min() < 2 * R_AT: continue
        P.append((y, x))
        if len(P) == n: break
    return np.array(P).reshape(-1, 2)

def place_pattern(fid, boxes, R_AT, nmax=4):
    cy = (boxes[:, 0] + boxes[:, 2]) / 2.0; cx = (boxes[:, 1] + boxes[:, 3]) / 2.0; ctr = np.c_[cy, cx]
    if len(ctr) < 2: return np.zeros((0, 2)), np.nan
    D = np.hypot(*(ctr[:, None] - ctr[None]).transpose(2, 0, 1)); np.fill_diagonal(D, np.inf)
    nn = D.argmin(1); d0 = float(np.median(D.min(1)))
    cand = []
    for j in range(len(ctr)):
        u = ctr[nn[j]] - ctr[j]; u /= np.linalg.norm(u); pvec = np.array([-u[1], u[0]])
        for sg in (1, -1):
            q = ctr[j] + sg * d0 * pvec
            if not (2 * R_AT <= q[0] <= 511 - 2 * R_AT and 2 * R_AT <= q[1] <= 639 - 2 * R_AT): continue
            if dist_to_box(q, boxes).min() < 0.7 * d0: continue
            cand.append(q)
    rng = np.random.default_rng(600000 + int(fid[1:])); rng.shuffle(cand) if cand else None
    P = []
    for q in cand:
        if P and np.hypot(*(np.array(P) - q).T).min() < 3 * R_AT: continue
        P.append(q)
        if len(P) == nmax: break
    return np.array(P).reshape(-1, 2), d0

def implant(g, P, R, A):
    yy, xx = np.mgrid[0:512, 0:640]; D = np.zeros_like(g)
    for y, x in P: D[(yy - y) ** 2 + (xx - x) ** 2 <= R * R] = 1.0
    D = ndi.gaussian_filter(D, 2.0)
    out = np.clip(g + A * D, 0, 255)
    return np.repeat(np.round(out).astype(np.uint8)[..., None], 3, 2)

CS = [2, 4, 8, -2, -4, -8]
def job_B(fid):
    d = f'{C.OUT}/B'; os.makedirs(d, exist_ok=True)
    rgb, lw, boxes, cls, m, g, R_AT, s = frame_params(fid)
    pb = f'{d}/{fid}_base.npz'
    if not os.path.exists(pb):
        G = np.repeat(np.round(g).astype(np.uint8)[..., None], 3, 2)
        t = time.time(); M, thr = C.run_op(rgb, G, m); save(pb, mines=M, threshold=thr, sec=time.time() - t, R_AT=R_AT, s=s)
    o = np.load(pb); M, thr = o['mines'], float(o['threshold']); ans = M[M[:, 2] >= thr]
    P = place_random(fid, boxes, ans, R_AT)
    Ppat, d0 = place_pattern(fid, boxes, R_AT)
    jobs = [('rand', rc, c) for rc in ('R1', 'R04') for c in CS] + [('pat', 'R1', c) for c in (4, 8)]
    for kind, rc, c in jobs:
        p = f'{d}/{fid}_{kind}_{rc}_{c:+d}.npz'
        if os.path.exists(p): continue
        R = R_AT if rc == 'R1' else max(0.4 * R_AT, 2.0)
        PP = P if kind == 'rand' else Ppat
        if len(PP) == 0:
            save(p, mines=np.zeros((0, 3)), threshold=thr, P=PP, R=R, A=c * s, R_AT=R_AT, s=s, d0=d0, empty=1); continue
        G = implant(g, PP, R, c * s)
        t = time.time(); M2, thr2 = C.run_op(rgb, G, m)
        save(p, mines=M2, threshold=thr2, P=PP, R=R, A=c * s, R_AT=R_AT, s=s, d0=d0, sec=time.time() - t, empty=0)

if __name__ == '__main__':
    kind, w, nw = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    for k in ('check', 'A', 'B'): os.makedirs(f'{C.OUT}/{k}', exist_ok=True)
    if kind == 'check': L, f = CHECK_FIDS, job_check
    elif kind == 'A': L, f = C.fids(), job_A
    elif kind == 'B': L, f = b_frames(), job_B
    for i, fid in enumerate(L):
        if nw == 0:      # dynamic: claim a frame by a lock file (delete /tmp/p2/thermal/locks/ before a restart)
            os.makedirs(f'{C.OUT}/locks', exist_ok=True)
            try: os.close(os.open(f'{C.OUT}/locks/{kind}_{fid}', os.O_CREAT | os.O_EXCL))
            except FileExistsError: continue
        elif i % nw != w: continue
        t = time.time(); f(fid); print(kind, fid, '%.1fs' % (time.time() - t), flush=True)
