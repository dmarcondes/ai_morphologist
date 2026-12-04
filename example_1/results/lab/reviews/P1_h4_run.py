"""P1_h4: additive vs sup line residue at lab grains near ROIs (outputs /tmp/rp/h4/).
Per image (one with a dump and an ROI): rebuild Wt at octaves 0,1 as detect.grains does; on ROI windows compute
line openings G_theta (plain) and R_theta (25th-percentile erosion, then dilation, min Wt) for L in (15,30), 12
orientations; g1 = max_theta, A = max over pairs >=30 deg apart of G1+G2 capped at Wt. Evaluate at grains.
Usage: python P1_h4_run.py [w_view ...]   (default: all images with an ROI whose dump exists and not yet done)."""
import sys, os, csv, json, pickle
import numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, '/lab/operators/final')
from detect import field, breast_mask, _fit, anamorphosis, disc, down2, W_SE, N_OCT, MARGIN_MM

LAB = '/lab'
OUT = '/tmp/rp/h4/img'
LSET = (15, 30)
THETAS = np.arange(0, 180, 15)
HALF_MM = 10.0
MARGIN = 40
KEEPWIN = {'w02_MLO_F2', 'w09_CC_F1', 'w10_MLO_F1', 'w34_CC_F1', 'w34_CC_F2', 'w34_CC_F3',
           'w11_CC_T1', 'w08_MLO_T1', 'w07_CC_T1', 'w15_CC_T1'}


def line_fp(L, th):
    """1-px-wide discrete segment of Euclidean length ~L at angle th (deg, counter-clockwise from +x, y down),
    symmetric about the centre."""
    h = (L-1)/2.0
    t = np.linspace(0, h, int(np.ceil(h*8))+1)
    c, s = np.cos(np.deg2rad(th)), np.sin(np.deg2rad(th))
    dx = np.floor(t*c+0.5).astype(int); dy = np.floor(-t*s+0.5).astype(int)
    R = int(np.ceil(h))+1
    fp = np.zeros((2*R+1, 2*R+1), bool)
    fp[R+dy, R+dx] = True; fp[R-dy, R-dx] = True
    return fp


FPS = {(L, th): line_fp(L, th) for L in LSET for th in THETAS}
PAIRS = [(i, j) for i in range(len(THETAS)) for j in range(i+1, len(THETAS))
         if min(abs(THETAS[i]-THETAS[j]), 180-abs(THETAS[i]-THETAS[j])) >= 30]


def wt_octaves(a, px):
    """Wt at octaves 0,1 exactly as in detect.grains (before dynamics). Returns list of Wt and the offset."""
    r0, r1, c0, c1 = field(a)
    a = a[r0:r1, c0:c1].astype(np.float32)
    m = breast_mask(a); ys, xs = np.nonzero(m)
    w = W_SE; q = 2**N_OCT
    y0, y1 = _fit(ys.min(), ys.max()+1, a.shape[0], q); x0, x1 = _fit(xs.min(), xs.max()+1, a.shape[1], q)
    c = a[y0:y1, x0:x1]; mm = m[y0:y1, x0:x1]
    Ws = []
    for k in range(2):
        f = 2**k
        J, S, _ = anamorphosis(c, mm, erode=max(4, 30//f))
        Wt = J-ndi.grey_opening(J, footprint=disc(w))
        dsk = ndi.distance_transform_edt(np.pad(mm, 1, mode='edge'))[1:-1, 1:-1]*f*px
        Wt[dsk < MARGIN_MM+w*f*px] = 0
        if y0 == 0: Wt[:w] = 0
        if x0 == 0: Wt[:, :w] = 0
        if y1 == a.shape[0]: Wt[-w:] = 0
        if x1 == a.shape[1]: Wt[:, -w:] = 0
        Ws.append(Wt)
        c = down2(c); mm = down2(mm.astype(np.float32)) > 0.99
    return Ws, (r0+y0, c0+x0)


def to_oct(y, x, f, off):
    return (np.rint((y-off[0]+0.5)/f-0.5).astype(int), np.rint((x-off[1]+0.5)/f-0.5).astype(int))


def residues(Wwin):
    """dict (L, 'plain'|'robust') -> (g1, A) arrays on the window."""
    res = {}
    for L in LSET:
        Gp = []; Gr = []
        for th in THETAS:
            fp = FPS[(L, th)]
            Gp.append(ndi.grey_opening(Wwin, footprint=fp))
            e = ndi.percentile_filter(Wwin, 25, footprint=fp)
            Gr.append(np.minimum(ndi.grey_dilation(e, footprint=fp), Wwin))
        for name, G in (('plain', Gp), ('robust', Gr)):
            G = np.stack(G)
            g1 = G.max(0)
            A = np.full(Wwin.shape, -np.inf, np.float32)
            for i, j in PAIRS:
                np.maximum(A, G[i]+G[j], out=A)
            A = np.minimum(A, Wwin)
            res[(L, name)] = (g1.astype(np.float32), A.astype(np.float32))
    return res


def process(w, view, rois):
    tag = f'{w}_{view}'
    a = np.load(f'{LAB}/data/{w}/{view}_recent.npy')
    px = json.load(open(f'{LAB}/data/{w}/{view}_recent.json'))['pixel_size_mm']
    d = pickle.load(open(f'/tmp/rp/dump/{w}_{view}_recent.pkl', 'rb'))
    o = d['o']; col = {c: i for i, c in enumerate(d['cols'])}
    Ws, off = wt_octaves(a, px)
    # reconstruction check: all octave-0/1 grains
    chk = {}
    for k in range(2):
        sel = np.nonzero(o[:, col['oct']] == k)[0]
        py, px_ = to_oct(o[sel, col['y']], o[sel, col['x']], 2**k, off)
        diff = np.abs(Ws[k][py, px_]-o[sel, col['W']])
        chk[k] = (len(sel), float(diff.max()) if len(sel) else 0.0, float(np.median(diff)) if len(sel) else 0.0)
    out = dict(tag=tag, off=off, px=px, chk=chk, rois={})
    for r in rois:
        cy, cx = float(r['cy']), float(r['cx'])
        ent = {}
        for k in range(2):
            f = 2**k
            hw = int(np.ceil(HALF_MM/(px*f)))+MARGIN
            if r['id'] in KEEPWIN and k == 0: hw = max(hw, 150+MARGIN)
            oy, ox = to_oct(np.array([cy]), np.array([cx]), f, off); oy, ox = int(oy[0]), int(ox[0])
            H, Wd = Ws[k].shape
            ya, yb = max(0, oy-hw), min(H, oy+hw+1); xa, xb = max(0, ox-hw), min(Wd, ox+hw+1)
            Wwin = Ws[k][ya:yb, xa:xb].astype(np.float32)
            res = residues(Wwin)
            # grains of this octave within 10 mm of the centre
            sel = np.nonzero((o[:, col['oct']] == k) &
                             (np.hypot(o[:, col['y']]-cy, o[:, col['x']]-cx)*px <= HALF_MM))[0]
            py, px_ = to_oct(o[sel, col['y']], o[sel, col['x']], f, off)
            ly, lx = py-ya, px_-xa
            ok = (ly >= 0) & (ly < Wwin.shape[0]) & (lx >= 0) & (lx < Wwin.shape[1])
            vals = {'idx': sel[ok], 'Wt': Wwin[ly[ok], lx[ok]]}
            for key, (g1, A) in res.items():
                vals[key] = (g1[ly[ok], lx[ok]], A[ly[ok], lx[ok]])
            ent[k] = vals
            if r['id'] in KEEPWIN and k == 0:
                ent['win'] = dict(ya=ya, xa=xa, Wwin=Wwin, g1=res[(15, 'robust')][0], A=res[(15, 'robust')][1])
        out['rois'][r['id']] = ent
    pickle.dump(out, open(f'{OUT}/{tag}.pkl', 'wb'))
    print(tag, chk, flush=True)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    rois = list(csv.DictReader(open('/tmp/rp/rois.csv')))
    by = {}
    for r in rois: by.setdefault(f"{r['woman']}_{r['view']}", []).append(r)
    todo = sys.argv[1:] or sorted(by)
    for tag in todo:
        w, view = tag.split('_')
        if not os.path.exists(f'/tmp/rp/dump/{tag}_recent.pkl'):
            print(tag, 'dump missing', flush=True); continue
        if os.path.exists(f'{OUT}/{tag}.pkl') and not sys.argv[1:]: continue
        process(w, view, by[tag])
