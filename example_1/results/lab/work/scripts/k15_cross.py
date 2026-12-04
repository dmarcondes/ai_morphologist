# k15_cross.py <w> [grtag] : K15. Ring arms of the diameter opening around the fine objects of octaves 0-1 (see STATE.md entry 22:44).
#   -> work/r2/k15/<w>.pkl : rows (image index, y, x, oct, j, W, T, l1, l2, l3, S, paint (1 within 4 px, 0 >= 8 px away, 2 between, -1 no paint), inreg, check)
import sys, json, pickle, os, numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, 'operators/r2')
import detect, body, particles, morpho
from detect import field, breast_mask, _fit, anamorphosis, disc, down2, W_SE, N_OCT, MARGIN_MM, H1, LS, BIG, C
w = sys.argv[1]; tag = sys.argv[2] if len(sys.argv) > 2 else 'b3'
IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']
G = pickle.load(open(f'work/r2/gr_{tag}/{w}.pkl', 'rb'))
ANG = np.deg2rad(np.arange(0, 360, 15)); RAD = (4.0, 5.0, 6.0)
DY = np.rint(np.outer(RAD, np.sin(ANG))).astype(int); DX = np.rint(np.outer(RAD, np.cos(ANG))).astype(int)      # (3, 24)
sep = lambda i, j: min(abs(i-j), 24-abs(i-j))*15
rows = []
for ii, im in enumerate(IM):
    gr, geo = G[im]; a = np.load(f'data/{w}/{im}.npy'); px = json.load(open(f'data/{w}/{im}.json'))['pixel_size_mm']
    o, S, ib = particles.objects(gr, geo); _, fits = particles.score(gr)
    sel = np.nonzero((ib < 0) & (S >= 0) & (o[:, C['oct']] <= 1))[0]
    tg = np.load(f'data/{w}/{im}_target.npz'); mm_ = tg['mc_mask'] > 0; dp = ndi.distance_transform_edt(~mm_) if mm_.any() else None; rg = tg['region_mask'] > 0
    # the front end up to W' (detect.grains), octaves 0-1
    r0, r1, c0, c1 = field(a); a = a[r0:r1, c0:c1].astype(np.float32); m = breast_mask(a, px); ys, xs = np.nonzero(m); q = 2**N_OCT
    y0, y1 = _fit(ys.min(), ys.max()+1, a.shape[0], q); x0, x1 = _fit(xs.min(), xs.max()+1, a.shape[1], q); c = a[y0:y1, x0:x1]; mm = m[y0:y1, x0:x1]
    for k in range(2):
        f = 2**k; J, _, _ = anamorphosis(c, mm, erode=max(4, 30//f)); Wt = J-ndi.grey_opening(J, footprint=disc(W_SE))
        dsk = ndi.distance_transform_edt(np.pad(mm, 1, mode='edge'))[1:-1, 1:-1]*f*px; band = dsk < MARGIN_MM+W_SE*f*px
        band[:W_SE] = True; band[:, :W_SE] = True; band[-W_SE:] = True; band[:, -W_SE:] = True
        Wt[band] = 0; Wt[band & ndi.binary_dilation(~band, structure=np.ones((3, 3), bool))] = BIG
        s = sel[o[sel, C['oct']] == k]
        if len(s):
            py = ((np.round(o[s, 0]).astype(int)-r0-y0) >> k); pxx = ((np.round(o[s, 1]).astype(int)-c0-x0) >> k)
            Tc = np.c_[o[s, C['T8']], o[s, C['T15']], o[s, C['T30']]]
            sc = np.full((len(s), 3), -np.inf)
            for j in range(3):
                N, b = fits[(k, particles.TL[j])]; sc[:, j] = -particles.ln_tail((Tc[:, j]-particles.T0)/b, (k, j))-np.log(N)
            jb = sc.argmax(1)
            for j in range(3):
                t = np.nonzero(jb == j)[0]
                if len(t) == 0: continue
                gam = morpho.diam_open(Wt, H1, LS[j]); H_, W_ = gam.shape; N, b = fits[(k, particles.TL[j])]
                for i in t:
                    yy = np.clip(py[i]+DY, 0, H_-1); xx = np.clip(pxx[i]+DX, 0, W_-1); g = gam[yy, xx].max(0); g = np.minimum(g, o[s[i], C['W']])
                    a1 = int(np.argmax(g)); far = np.array([sep(a1, u) >= 60 for u in range(24)]); a2 = int(np.argmax(np.where(far, g, -1)))
                    oth = np.array([sep(a1, u) >= 30 and sep(a2, u) >= 30 for u in range(24)]); l3 = float(np.where(oth, g, 0).max())
                    Y, X = int(round(o[s[i], 0])), int(round(o[s[i], 1]))
                    pt = -1 if dp is None else (1 if dp[Y, X] <= 4 else (0 if dp[Y, X] >= 8 else 2))
                    Tx = max(Tc[i, j]-l3, 0.0); Sx = float(-particles.ln_tail((Tx-particles.T0)/b, (k, j))-np.log(N)) if Tx >= particles.T0 else -np.inf
                    chk = o[s[i], C['W']]-Tc[i, j]-gam[py[i], pxx[i]]            # 0 when the front end is replicated exactly
                    rows.append((ii, Y, X, k, j, o[s[i], C['W']], Tc[i, j], g[a1], g[a2], l3, S[s[i]], Sx, pt, bool(rg[Y, X]), chk))
        c = down2(c); mm = down2(mm.astype(np.float32)) > 0.99
os.makedirs('work/r2/k15', exist_ok=True); pickle.dump(np.array(rows, float), open(f'work/r2/k15/{w}.pkl', 'wb'))
R = np.array(rows, float); print(w, len(R), 'objects | replication check: max |W - T - gamma(peak)| = %.3f' % (np.abs(R[:, -1]).max() if len(R) else 0))
