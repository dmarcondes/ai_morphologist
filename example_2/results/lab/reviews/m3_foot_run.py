"""Reviewer M3, footprint study: per frame, compute fields once; keep box/control footprints, readings, and the
variant candidate tables (4: visible reads Th in b,b+1; thermal reads V in b,b-1; 4b: only the visible half).
  python3 reviews/m3_foot_run.py   -> /tmp/revM3/foot/frames.pkl"""
import os, sys, pickle
for k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[k] = '1'
import numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m3_lib as L
M = L.M; P = M.PARAMS; R = P['radii']; BANDS = P['bands']; OUT = '/tmp/revM3/foot'; os.makedirs(OUT, exist_ok=True)
HB = [max(1, int(round(R[(a + b) // 2] / 3))) for a, b in BANDS]

def peak_table_var(fields, up_v=True, down_t=True):
    """as M.peak_table; visible peak of band b<3 reads Th = max(F_Th[b], F_Th[b+1]); thermal peak of band b>0 reads
    V = max(F_V[b], F_V[b-1]) (if down_t); windows of each band's own h"""
    names = list(fields); K = len(names); rows = []
    Mx = [[fields[n_][a:b].max(0) for n_ in names] for a, b in BANDS]
    Fx = [[ndi.maximum_filter(Mx[bi][j], 2 * HB[bi] + 1) for j in range(K)] for bi in range(4)]
    iv = names.index('V'); it = names.index('Th')
    for bi, (a, b) in enumerate(BANDS):
        for k in range(K):
            if Mx[bi][k].max() <= 0: continue
            p = M.peaks(fields[names[k]][a:b], R[a:b], P['peak_max'])
            if len(p) == 0: continue
            yi = p[:, 0].astype(int); xi = p[:, 1].astype(int); cols = []
            for j in range(K):
                if j == k: cols.append(Mx[bi][k][yi, xi]); continue
                v = Fx[bi][j][yi, xi]
                if up_v and k == iv and j == it and bi < 3: v = np.maximum(v, Fx[bi + 1][j][yi, xi])
                if down_t and k == it and j == iv and bi > 0: v = np.maximum(v, Fx[bi - 1][j][yi, xi])
                cols.append(v)
            rows.append(np.column_stack([p, np.full(len(p), k), np.full(len(p), bi), np.column_stack(cols)]))
    return np.concatenate(rows) if rows else np.zeros((0, 5 + K))

def win(A, y, x, h):
    H, W = A.shape[-2:]; y0 = max(int(y) - h, 0); x0 = max(int(x) - h, 0)
    return A[..., y0:min(int(y) + h, H - 1) + 1, x0:min(int(x) + h, W - 1) + 1]

def boxwin(A, b):
    H, W = A.shape[-2:]; y0 = max(int(np.floor(b[0] - 2)), 0); x0 = max(int(np.floor(b[1] - 2)), 0)
    y1 = min(int(np.ceil(b[2] + 2)), H - 1); x1 = min(int(np.ceil(b[3] + 2)), W - 1)
    return A[..., y0:y1 + 1, x0:x1 + 1], y0, x0

def contrast_sign(T, y, x, r):
    """disc mean - annulus mean of the thermal scalar at (y, x) (thermal coordinates), radius r; reflect padding"""
    y = min(max(int(y), 0), T.shape[0] - 1); x = min(max(int(x), 0), T.shape[1] - 1)   # clamp as the edge padding of _translate
    a0, a1 = P['annulus']; pad = int(np.ceil(a1 * r)) + 2; Tp = np.pad(T, pad, mode='reflect')
    yy, xx = np.mgrid[-pad:pad + 1, -pad:pad + 1]; rr = np.hypot(yy, xx); patch = Tp[int(y):int(y) + 2 * pad + 1, int(x):int(x) + 2 * pad + 1]
    return float(patch[rr <= r].mean() - patch[(rr > a0 * r) & (rr <= a1 * r)].mean())

def job(f):
    d = L.ROOT + '/data/' + f; rgb = np.load(d + '/rgb.npy'); lw = np.load(d + '/lwir.npy')
    fields = M.statistics(rgb, lw); t = M.registration(fields); ms = int(P['register']['smax'])
    fields['Th'] = M._translate(fields['Th'], t, ms); V = fields['V']; Th = fields['Th']
    T0 = M.peak_table(fields); same = T0.shape == L.cache()[f].shape and np.allclose(T0, L.cache()[f])
    T4 = peak_table_var(fields, True, True); T4b = peak_table_var(fields, True, False)
    TS = M.thermal_scalar(lw); B, cl = L.targets(f)
    # band maxima of Th (and filtered at 4 px, square window as the operator's maximum_filter)
    ThB = np.stack([Th[a:b].max(0) for a, b in BANDS])
    ThB4 = np.stack([ndi.maximum_filter(ThB[i], 9) for i in range(4)])
    ThArg4 = None
    boxes = []
    for j, b in enumerate(B):
        Vw, y0, x0 = boxwin(V, b); Tw, _, _ = boxwin(Th, b)
        iv = np.unravel_index(np.argmax(Vw), Vw.shape); itn = np.unravel_index(np.argmax(Tw), Tw.shape)
        Bw, _, _ = boxwin(ThB, b)
        boxes.append(dict(j=j, rv=int(iv[0]), vy=y0 + iv[1], vx=x0 + iv[2], vmax=float(Vw[iv]), rt=int(itn[0]), ty=y0 + itn[1], tx=x0 + itn[2],
                          tmax=float(Tw[itn]), tband=[float(Bw[i].max()) for i in range(4)],
                          sign=contrast_sign(TS, y0 + itn[1] + t[0], x0 + itn[2] + t[1], R[itn[0]])))
    # per visible peak of T0: readings needed for item 2 (next band within 4 px, any band within 4 px)
    vis = T0[:, 3] == 0; yi = T0[:, 0].astype(int); xi = T0[:, 1].astype(int); bb = T0[:, 4].astype(int)
    nxt = np.where(bb < 3, ThB4[np.minimum(bb + 1, 3), yi, xi], np.nan)
    anyv = ThB4[:, yi, xi]; anyb = anyv.argmax(0); anyv = anyv.max(0)
    # control footprint: radius of largest Th within 3 px of the peak
    rt3 = np.array([int(np.unravel_index(np.argmax(win(Th, y, x, 3)), win(Th, y, x, 3).shape)[0]) for y, x in zip(yi, xi)])
    rv = np.array([int(np.argmin(np.abs(R - r))) for r in T0[:, 2]])
    return f, dict(t=t, same=same, T0=T0, T4=T4, T4b=T4b, boxes=boxes, nxt=nxt, anyv=anyv, anyb=anyb, rt3=rt3, rv=rv)

if __name__ == '__main__':
    import multiprocessing as mp
    with mp.get_context('fork').Pool(4) as p: Rr = dict(p.imap_unordered(job, L.FIDS, chunksize=1))
    pickle.dump(Rr, open(OUT + '/frames.pkl', 'wb')); print('done', len(Rr), 'identical to cache:', sum(v['same'] for v in Rr.values()))
