"""S2-G compute: 'absorptance law' test. Per frame: background Spearman(L, tau) at sigma 2/4; random background
centres (r in 3,5,8,12): dLb (L disc r - annulus 1.5r..2.5r) and zb (z1-type, S2_C normalisation); per box dL (same
geometry, r = sqrt(h*w)/2) and z1/z2 (S2_C definitions). Shift = S2_C stored frame shift unless on +-8 border (then 0),
applied identically to boxes and background. -> /tmp/S2/G/raw.pkl"""
import sys, os, csv, pickle, numpy as np
from multiprocessing import Pool
from scipy.ndimage import gaussian_filter
from scipy.stats import spearmanr
from scipy import fft as sfft
from skimage.color import rgb2lab
sys.path.insert(0, '/lab/reviews')
import S2_C_compute as C

D = C.D; OUT = '/tmp/S2/G'; H, W = 512, 640
RB = [3.0, 5.0, 8.0, 12.0]
NB = 3000

SHIFT = {}
for row in csv.DictReader(open('/tmp/S2/C/boxes.tsv'), delimiter='\t'):
    SHIFT[row['frame']] = (int(row['shift_y']), int(row['shift_x']))


def Lfields(L, r):
    M = np.zeros((C.PH, C.PW)); M[:H, :W] = 1
    Z = np.zeros((C.PH, C.PW)); Z[:H, :W] = L
    FM, FZ = sfft.rfft2(M), sfft.rfft2(Z)
    kd, ka = C.kern(-1, r), C.kern(1.5 * r, 2.5 * r)
    cd = sfft.irfft2(FM * kd, s=(C.PH, C.PW))[:H, :W]; ca = sfft.irfft2(FM * ka, s=(C.PH, C.PW))[:H, :W]
    md = sfft.irfft2(FZ * kd, s=(C.PH, C.PW))[:H, :W] / np.maximum(cd, 1e-6)
    ma = sfft.irfft2(FZ * ka, s=(C.PH, C.PW))[:H, :W] / np.maximum(ca, 1e-6)
    return md - ma, ca / np.real(ka[0, 0])


def frame(fid):
    fs = f'f{fid:04d}'; fn = f'{D}/data/{fs}'
    lw = np.load(f'{fn}/lwir.npy'); rgb = np.load(f'{fn}/rgb.npy')
    t = np.load(f'{fn}/frame_target.npz', allow_pickle=True)
    boxes = np.asarray(t['boxes']).reshape(-1, 4); cls = [str(c) for c in t['classes']]
    ses = C.session(fid)
    tau, _ = C.tau_of(lw)
    L = rgb2lab(rgb)[..., 0]
    sy, sx = SHIFT.get(fs, (0, 0))
    border = abs(sy) == 8 or abs(sx) == 8
    if border: sy, sx = 0, 0
    rng = np.random.default_rng(7000 + fid)
    inbox = np.zeros((H, W), bool); near = np.zeros((H, W), bool)
    for (y0, x0, y1, x1) in boxes:
        inbox[max(y0, 0):y1 + 1, max(x0, 0):x1 + 1] = True
        s = 1.5 * max(y1 - y0 + 1, x1 - x0 + 1); s = int(np.ceil(s))
        near[max(y0 - s, 0):y1 + 1 + s, max(x0 - s, 0):x1 + 1 + s] = True
    yy, xx = np.mgrid[0:H, 0:W]
    shv = (yy + sy >= 0) & (yy + sy < H) & (xx + sx >= 0) & (xx + sx < W)   # shifted position inside frame
    # 1. background correlation
    corr = {}
    ok = np.flatnonzero((~near & shv).ravel())
    idx = rng.choice(ok, min(20000, len(ok)), replace=False) if len(ok) else np.array([], int)
    iy, ix = idx // W, idx % W
    for sg in (2, 4):
        Ls = gaussian_filter(L, sg); Ts = gaussian_filter(tau, sg)
        corr[sg] = spearmanr(Ls[iy, ix], Ts[iy + sy, ix + sx])[0] if len(idx) > 100 else np.nan
    # thermal fields for all needed r
    hh = boxes[:, 2] - boxes[:, 0]; ww = boxes[:, 3] - boxes[:, 1]
    rr = 0.5 * np.sqrt(np.maximum(hh * ww, 1))
    cy = (boxes[:, 0] + boxes[:, 2]) / 2; cx = (boxes[:, 1] + boxes[:, 3]) / 2
    rk = np.array([C.rclass(r) for r in rr])
    need = sorted(set(rk.tolist()) | set(RB))
    F = {}
    for r in need:
        k1, k2, cov = C.fields(tau, r)
        okn = np.flatnonzero((~inbox & (cov >= .6)).ravel())
        j = rng.choice(okn, C.NR, replace=len(okn) < C.NR)
        v1, v2 = k1.ravel()[j], k2.ravel()[j]
        s1 = 1.4826 * np.median(np.abs(v1 - np.median(v1))); s2 = 1.4826 * np.median(np.abs(v2 - np.median(v2)))
        F[r] = (k1 / s1, k2 / s2, cov)

    def readz(r, y, x, k=0):
        iy, ix = int(round(y + sy)), int(round(x + sx))
        if 0 <= iy < H and 0 <= ix < W: return F[r][k][iy, ix]
        return np.nan
    # 2. background centres
    bg = {}; p95 = {}
    for r in RB:
        dLf, covL = Lfields(L, r)
        covT = np.zeros((H, W)); covT[:] = 0
        ys0, ys1 = max(sy, 0), H + min(sy, 0); xs0, xs1 = max(sx, 0), W + min(sx, 0)
        covT[ys0 - sy:ys1 - sy, xs0 - sx:xs1 - sx] = F[r][2][ys0:ys1, xs0:xs1]
        okb = np.flatnonzero((~near & shv & (covL >= .6) & (covT >= .6)).ravel())
        if len(okb) < 50:
            bg[r] = (np.array([]), np.array([]), np.array([])); p95[r] = np.nan; continue
        j = rng.choice(okb, NB, replace=len(okb) < NB); by, bx = j // W, j % W
        dLb = dLf[by, bx]; zb1 = F[r][0][by + sy, bx + sx]; zb2 = F[r][1][by + sy, bx + sx]
        bg[r] = (dLb, zb1, zb2); p95[r] = np.percentile(np.abs(dLb), 95)
    # 3. boxes
    rows = []
    for i in range(len(boxes)):
        inner = C.disc_stats(L[..., None], cy[i], cx[i], -1, rr[i])[0]
        ring = C.disc_stats(L[..., None], cy[i], cx[i], 1.5 * rr[i], 2.5 * rr[i])[0]
        rows.append(dict(frame=fs, ses=ses, box=i, cls=cls[i], r=rr[i], rk=rk[i], cy=cy[i], cx=cx[i],
                         dL=inner - ring, z1=readz(rk[i], cy[i], cx[i], 0), z2=readz(rk[i], cy[i], cx[i], 1),
                         rb=RB[int(np.argmin(np.abs(np.array(RB) - rr[i])))]))
    return dict(frame=fs, ses=ses, sy=sy, sx=sx, border=border, corr=corr, bg=bg, p95=p95, rows=rows)


def main():
    os.makedirs(OUT, exist_ok=True)
    ids = list(range(1, 218)) if len(sys.argv) < 2 else [int(a) for a in sys.argv[1:]]
    with Pool(4) as p:
        res = p.map(frame, ids, chunksize=2)
    sys.path.insert(0, f'{D}/work/r2/layout'); import layout_tools as lt
    for fr in res:
        bs = lt.box_sites(fr['frame'])
        for r in fr['rows']:
            r['site'] = int(bs[r['box']]) if len(bs) else -1
            r['site_label'] = lt.site_label(r['site']) if r['site'] >= 0 else 'NO_SITE'
    pickle.dump(res, open(f'{OUT}/raw.pkl', 'wb'))
    print(len(res), 'frames', sum(len(f['rows']) for f in res), 'boxes', sum(f['border'] for f in res), 'border->0')


if __name__ == '__main__':
    main()
