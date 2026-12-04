"""Detector: image field -> breast mask -> per octave: noise-equalising anamorphosis J -> thin top-hat W (width < w)
-> grains = regional maxima of W with dynamics >= h0 -> per grain, length-limited contrasts T_L = W - gamma^diam_L(W)
at the peak, and its half-contrast body in J. All image operators after the anamorphosis are flat."""
import numpy as np
from scipy import ndimage as ndi
from morpho import diam_open, dynamics, bodies

N_OCT = 4          # octaves 0..3: pixel 2^k * px, objects thinner than W_SE * 2^k pixels
W_SE = 5           # diameter (px) of the disc of the thin opening
H1 = 1.5           # floor of the connected operators (noise units)
H0 = 2.5           # minimal dynamics of a grain (noise units)
MARGIN_MM = 2.0    # skin band where no grain is sought
LS = (8.0, 15.0, 30.0)   # lengths (px at the octave) of the diameter openings
TB = 4.0           # bodies are computed for grains with W >= TB (the only ones that can score)
RB = 24            # body window half-size (px at the octave)
G1 = 1.0           # sigma of the pre-smoothing of the anamorphosis (sweep copy: settable)
MASK_WIN = 31      # window of the mean filter of breast_mask (sweep copy: settable)
GRID = 16          # pitch (px) of the low-resolution map of the distance to the breast edge
COLS = ['y', 'x', 'oct', 'W', 'dyn', 'T8', 'T15', 'T30', 'dskin', 'gray', 'cg', 'barea', 'bext', 'leak',
        'h0', 'h1', 'h2', 'h3']
C = {c: i for i, c in enumerate(COLS)}


def field(a):
    """Rows and columns that carry image: a border row (column) is dead when fewer than 0.5 % of its pixels have a
    tissue value (above air, below saturation) or saturated pixels outnumber them. Returns r0, r1, c0, c1."""
    hist = np.bincount(a[::8, ::8].ravel().astype(np.int64), minlength=4096)
    bgv = int(np.argmax(hist[:1000])); sat = 4090
    t = (a > bgv+40) & (a < sat); b = a >= sat

    def span(tc, bc, n):
        live = np.nonzero((tc >= 0.005*n) & (tc > bc))[0]
        return (int(live[0]), int(live[-1])+1) if len(live) else (0, len(tc))
    r0, r1 = span(t.sum(1), b.sum(1), a.shape[1])
    c0, c1 = span(t[r0:r1].sum(0), b[r0:r1].sum(0), r1-r0)
    return r0, r1, c0, c1


def breast_mask(a):
    """largest connected component of {31x31 mean > air value + 40}, holes filled."""
    hist = np.bincount(a[::8, ::8].ravel().astype(np.int64), minlength=4096)
    bgv = int(np.argmax(hist[:1000]))
    m = ndi.uniform_filter(a.astype(np.float32), MASK_WIN) > bgv+40
    lab, n = ndi.label(m[::4, ::4])
    if n == 0: return m
    sizes = ndi.sum(np.ones_like(lab), lab, range(1, n+1))
    big = ndi.binary_fill_holes(lab == 1+np.argmax(sizes))
    return np.kron(big, np.ones((4, 4), bool))[:a.shape[0], :a.shape[1]] & m


def level_sigma(H, lev, mm, nb=24):
    """robust scale (1.4826 MAD) of the band H in nb quantile classes of the level lev: class centres, scales."""
    v = lev[mm]
    qs = np.quantile(v[::17], np.linspace(0, 1, nb+1))
    cen = []; sg = []
    for lo, hi in zip(qs[:-1], qs[1:]):
        s = mm & (lev >= lo) & (lev <= hi); h = H[s][::3]
        if h.size < 200: continue
        cen.append((lo+hi)/2); sg.append(1.4826*np.median(np.abs(h-np.median(h))))
    if not cen:
        h = H[mm]; cen = [float(np.median(v))]; sg = [1.4826*np.median(np.abs(h-np.median(h)))]
    return np.array(cen), np.maximum(np.array(sg), 1e-3)


def down2(a):
    H, W = a.shape; H2, W2 = H//2*2, W//2*2
    return a[:H2, :W2].reshape(H2//2, 2, W2//2, 2).mean((1, 3))


def disc(d):
    r = (d-1)/2; y, x = np.mgrid[:d, :d]-r
    return (x*x+y*y) <= (r+0.25)**2


def anamorphosis(c, mm, erode=30):
    """J = Phi(G1*c), Phi(g) = int dg / sigma(g); sigma = level-conditional robust scale of the DoG(1,2) band."""
    S = ndi.gaussian_filter(c, G1); lev = ndi.gaussian_filter(c, 8.0)
    Hb = S-ndi.gaussian_filter(c, 2.0)
    me = ndi.binary_erosion(mm, iterations=erode)
    if me.sum() < 10000: me = mm
    cen, sg = level_sigma(Hb, lev, me)
    g = np.arange(0, 4097, dtype=np.float64); sgi = np.interp(g, cen, sg)
    Phi = np.concatenate([[0], np.cumsum(1/sgi)[:-1]])
    J = np.interp(S, g, Phi).astype(np.float32)
    return J, S, (g, sgi, Phi)


def _fit(lo, hi, n, q):
    """extend [lo,hi) to a multiple of q inside [0,n) (into the air side when possible), else trim."""
    size = -(-(hi-lo)//q)*q
    if size <= n:
        if lo+size <= n: return lo, lo+size
        return n-size, n
    size = ((hi-lo)//q)*q
    return lo, lo+size


def grains(a, px=0.07):
    """a: image (uint16). Returns the grain table (columns COLS, coordinates in pixels of a) and
    geo = dict(off=(y, x) origin of the low-resolution grid in a, q = grid pitch in mm, d = distance (mm) to the breast
    edge on that grid, area = breast area in mm2)."""
    r0, r1, c0, c1 = field(a)
    a = a[r0:r1, c0:c1].astype(np.float32)
    m = breast_mask(a); ys, xs = np.nonzero(m)
    if len(ys) == 0:
        return np.zeros((0, len(COLS))), dict(off=(r0, c0), q=GRID*px, d=np.zeros((1, 1), np.float32), area=0.0)
    w = W_SE; q = 2**N_OCT
    y0, y1 = _fit(ys.min(), ys.max()+1, a.shape[0], q); x0, x1 = _fit(xs.min(), xs.max()+1, a.shape[1], q)
    c = a[y0:y1, x0:x1]; mm = m[y0:y1, x0:x1]
    rows = []; bmaps = []; pos = []; off = [0]; geo = None
    for k in range(N_OCT):
        f = 2**k
        J, S, (gg, sgi, Phi) = anamorphosis(c, mm, erode=max(4, 30//f))
        Wt = J-ndi.grey_opening(J, footprint=disc(w))
        dsk = ndi.distance_transform_edt(np.pad(mm, 1, mode='edge'))[1:-1, 1:-1]*f*px   # distance to the breast edge (mm)
        if k == 0:
            geo = dict(off=(r0+y0, c0+x0), q=GRID*px, d=dsk[GRID//2::GRID, GRID//2::GRID].astype(np.float32),
                       area=float(m.sum())*px*px)
        Wt[dsk < MARGIN_MM+w*f*px] = 0                  # skin band, and the SE must fit inside the breast
        # at a border of the image field the objects are censored: exclude one SE width
        if y0 == 0: Wt[:w] = 0
        if x0 == 0: Wt[:, :w] = 0
        if y1 == a.shape[0]: Wt[-w:] = 0
        if x1 == a.shape[1]: Wt[:, -w:] = 0
        g = dynamics(Wt, H1, H0)
        g = g[np.argsort(-g[:, 2], kind='stable')]
        py = g[:, 0].astype(np.int64); px_ = g[:, 1].astype(np.int64); n = len(g)
        Ts = [g[:, 2]-diam_open(Wt, H1, L)[py, px_] for L in LS] if n else [np.zeros(0)]*3
        nb = int((g[:, 2] >= TB).sum())
        ar, ex, lk, ho, bmap = bodies(J, py[:nb], px_[:nb], g[:nb, 2].astype(np.float32), RB)
        pad = lambda v, fill: np.concatenate([v, np.full(n-nb, fill)])
        gray = S[py, px_]
        rows.append(np.column_stack([(py+0.5)*f-0.5+y0+r0, (px_+0.5)*f-0.5+x0+c0, np.full(n, k), g[:, 2], g[:, 3], *Ts,
                                     dsk[py, px_], gray, g[:, 2]*np.interp(gray, gg, sgi), pad(ar*f*f, 0), pad(ex*f, 0),
                                     pad(lk, 0), pad(np.where(ho >= 0, ho+off[-1], -1), -1), *[np.full(n, -1.0)]*3]))
        bmaps.append(bmap); pos.append((py, px_)); off.append(off[-1]+n)
        if k < N_OCT-1:
            c = down2(c); mm = down2(mm.astype(np.float32)) > 0.99
    out = np.concatenate(rows)
    hc = C['h1']
    for j in range(N_OCT):                      # hosts at coarser octaves: the body (if any) holding the grain's peak
        py, px_ = pos[j]
        for k in range(j+1, N_OCT):
            hid = bmaps[k][py >> (k-j), px_ >> (k-j)]
            out[off[j]:off[j+1], hc+k-j-1] = np.where(hid > 0, hid-1+off[k], -1)
    return out, geo
