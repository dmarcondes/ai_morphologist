"""Detector: image field -> breast mask -> per octave: noise-equalising anamorphosis J -> thin top-hat W (width < w)
-> grains = regional maxima of W with dynamics >= h0 -> per grain, length-limited contrasts T_L = W - gamma^diam_L(W)
at the peak, and its half-contrast body in J. All image operators after the anamorphosis are flat."""
import numpy as np
from scipy import ndimage as ndi
from morpho import diam_open, dynamics, bodies
import body

N_OCT = 4          # octaves 0..3: pixel 2^k * px, objects thinner than W_SE * 2^k pixels
W_SE = 5           # diameter (px) of the disc of the thin opening
H1 = 1.5           # floor of the connected operators (noise units)
H0 = 2.5           # minimal dynamics of a grain (noise units)
MARGIN_MM = 2.0    # skin band where no grain is sought
LS = (8.0, 15.0, 30.0)   # lengths (px at the octave) of the diameter openings
TB = 4.0           # bodies are computed for grains with W >= TB (the only ones that can score)
RB = 24            # body window half-size (px at the octave)
GRID = 16          # pitch (px) of the low-resolution map of the distance to the breast edge
FINE_MASK = True   # K14: breast mask at the resolution of the skin line, air holes kept
SAT_BORDER = True  # K14: clipped sets touching the field border are not image
ATTACH = True      # K14: the excluded band (skin, field border) is a long structure: what continues into it is part of it
L_SAT = 4000       # grey level from which the detector is clipped (full scale 4095)
BODY_MAX_MM = 5.0  # largest calcified body of the model (M3)
HOLE_MM2 = 1.0     # holes of the mask smaller than this are noise, larger ones are air
BIG = 1e4          # value given to the excluded band in the connected operators
ABS_GRID = True    # K6: the pyramid is aligned on the field (multiples of 2^N_OCT), not on the breast's bounding box
CROSS = True       # K15: the contrast T_L is taken against the additive reference (a second fibre through the place is subtracted)
BODY = True        # K1: bodies (sharpest level sets at octave 0) of the grains with W >= TB
EXTENT = 1         # K2: extent of a body (body.select): 0 none, 1 the largest set of its chain that is itself a body, 2 hierarchical bar
COLS = ['y', 'x', 'oct', 'W', 'dyn', 'T8', 'T15', 'T30', 'dskin', 'gray', 'cg', 'barea', 'bext', 'leak',
        'h0', 'h1', 'h2', 'h3', 'G', 'body', 'sy', 'sx']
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


def breast_mask(a, px=0.07):
    """Breast = largest connected component of {5x5 mean > air value + 40}, holes smaller than HOLE_MM2 filled (larger
    holes are air: skin folds), minus the part of the field that is not image: connected sets of clipped pixels
    (>= L_SAT) that touch the border of the field and are longer than BODY_MAX_MM (the thorax entering the field at the
    chest side). FINE_MASK=False gives the mask of round 1 (31x31 mean, all holes filled)."""
    hist = np.bincount(a[::8, ::8].ravel().astype(np.int64), minlength=4096)
    bgv = int(np.argmax(hist[:1000]))
    if not FINE_MASK:
        m = ndi.uniform_filter(a.astype(np.float32), 31) > bgv+40
        lab, n = ndi.label(m[::4, ::4])
        if n == 0: return m
        sizes = ndi.sum(np.ones_like(lab), lab, range(1, n+1))
        big = ndi.binary_fill_holes(lab == 1+np.argmax(sizes))
        return np.kron(big, np.ones((4, 4), bool))[:a.shape[0], :a.shape[1]] & m
    m = ndi.uniform_filter(a.astype(np.float32), 5) > bgv+40
    if SAT_BORDER:
        lab, n = ndi.label(a >= L_SAT)
        if n:
            edge = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])); L = BODY_MAX_MM/px
            objs = ndi.find_objects(lab)
            kill = np.zeros(n+1, bool)
            for i in edge[edge > 0]:
                sl = objs[i-1]
                if max(sl[0].stop-sl[0].start, sl[1].stop-sl[1].start) >= L: kill[i] = True
            m &= ~kill[lab]
    lab, n = ndi.label(m[::2, ::2])
    if n == 0: return m
    sizes = np.bincount(lab.ravel()); sizes[0] = 0
    big = lab == np.argmax(sizes)
    inv, ni = ndi.label(~big)
    hs = np.bincount(inv.ravel()); small = hs < HOLE_MM2/(4*px*px); small[0] = False
    big |= small[inv]
    return np.kron(big, np.ones((2, 2), bool))[:a.shape[0], :a.shape[1]] & (m | np.kron(small[inv], np.ones((2, 2), bool))[:a.shape[0], :a.shape[1]])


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
    S = ndi.gaussian_filter(c, 1.0); lev = ndi.gaussian_filter(c, 8.0)
    Hb = S-ndi.gaussian_filter(c, 2.0)
    me = ndi.binary_erosion(mm, iterations=erode)
    if me.sum() < 10000: me = mm
    cen, sg = level_sigma(Hb, lev, me)
    g = np.arange(0, 4097, dtype=np.float64); sgi = np.interp(g, cen, sg)
    Phi = np.concatenate([[0], np.cumsum(1/sgi)[:-1]])
    J = np.interp(S, g, Phi).astype(np.float32)
    return J, S, (g, sgi, Phi)


def _fit(lo, hi, n, q):
    """extend [lo,hi) to a multiple of q inside [0,n) (into the air side when possible), else trim.
    ABS_GRID: the interval of the grid of pitch q (from 0) that covers [lo,hi), trimmed to the last whole cell inside n."""
    if ABS_GRID:
        a = (lo//q)*q
        return a, max(min(-(-hi//q)*q, (n//q)*q), a)
    size = -(-(hi-lo)//q)*q
    if size <= n:
        if lo+size <= n: return lo, lo+size
        return n-size, n
    size = ((hi-lo)//q)*q
    return lo, lo+size


_ANG = np.deg2rad(np.arange(0, 360, 15)); _RING = (4.0, 5.0, 6.0)      # K15: the ring around a grain (px of the octave; the grain is thinner than W_SE)
_DY = np.rint(np.outer(_RING, np.sin(_ANG))).astype(np.int64); _DX = np.rint(np.outer(_RING, np.cos(_ANG))).astype(np.int64)
_SEP = np.array([[min(abs(i-j), 24-abs(i-j))*15 for j in range(24)] for i in range(24)])


def second_fibre(gam, py, px_, W):
    """K15. gam = diameter opening of W' at length L; (py, px_) grains of peak value W. Under M1 attenuations add: where two fibres of
    heights a >= b cross, the peak is a + b and gam = a, so the residue W - gam credits the place with b. The ring of gam around the
    grain shows the fibres through the place as arms: arm 1 = the largest value on the ring (the fibre under the grain), arm 2 = the
    largest at 60 degrees or more from arm 1 (its other side, a bend allowed); returns l3 = the largest value at 30 degrees or more
    from both: the height of a second fibre (0 when there is none; the excluded band is not a fibre; never more than W)."""
    H, Wd = gam.shape; g = np.zeros((len(py), 24), np.float32)
    for r in range(len(_RING)):
        v = gam[np.clip(py[:, None]+_DY[r][None], 0, H-1), np.clip(px_[:, None]+_DX[r][None], 0, Wd-1)]
        g = np.maximum(g, np.where(v >= BIG/2, 0, v))
    g = np.minimum(g, W[:, None])
    a1 = g.argmax(1); a2 = np.where(_SEP[a1] >= 60, g, -1).argmax(1)
    return np.where((_SEP[a1] >= 30) & (_SEP[a2] >= 30), g, 0).max(1)


def grains(a, px=0.07):
    """a: image (uint16). Returns the grain table (columns COLS, coordinates in pixels of a) and
    geo = dict(off=(y, x) origin of the low-resolution grid in a, q = grid pitch in mm, d = distance (mm) to the breast
    edge on that grid, area = breast area in mm2)."""
    r0, r1, c0, c1 = field(a)
    a = a[r0:r1, c0:c1].astype(np.float32)
    m = breast_mask(a, px); ys, xs = np.nonzero(m)
    if len(ys) == 0:
        return np.zeros((0, len(COLS))), dict(off=(r0, c0), q=GRID*px, d=np.zeros((1, 1), np.float32), area=0.0,
                                              bodies=np.zeros((0, len(body.MB))), gfit=(1, 0.5, np.inf))
    w = W_SE; q = 2**N_OCT
    y0, y1 = _fit(ys.min(), ys.max()+1, a.shape[0], q); x0, x1 = _fit(xs.min(), xs.max()+1, a.shape[1], q)
    c = a[y0:y1, x0:x1]; mm = m[y0:y1, x0:x1]
    rows = []; bmaps = []; pos = []; off = [0]; geo = None; J0 = None
    for k in range(N_OCT):
        f = 2**k
        J, S, (gg, sgi, Phi) = anamorphosis(c, mm, erode=max(4, 30//f))
        Wt = J-ndi.grey_opening(J, footprint=disc(w))
        dsk = ndi.distance_transform_edt(np.pad(mm, 1, mode='edge'))[1:-1, 1:-1]*f*px   # distance to the breast edge (mm)
        if k == 0:
            J0, S0, an0 = J, S, (gg, sgi, Phi)
            geo = dict(off=(r0+y0, c0+x0), q=GRID*px, d=dsk[GRID//2::GRID, GRID//2::GRID].astype(np.float32),
                       area=float(m.sum())*px*px)
        band = dsk < MARGIN_MM+w*f*px                  # skin band, and the SE must fit inside the breast
        # at a border of the image field the objects are censored: exclude one SE width
        if y0 == 0 or ABS_GRID: band[:w] = True          # (a crop edge in air changes nothing; one that cuts the breast censors)
        if x0 == 0 or ABS_GRID: band[:, :w] = True
        if y1 == a.shape[0] or ABS_GRID: band[-w:] = True
        if x1 == a.shape[1] or ABS_GRID: band[:, -w:] = True
        Wt[band] = 0
        if ATTACH: Wt[band & ndi.binary_dilation(~band, structure=np.ones((3, 3), bool))] = BIG   # the rim of the band stands for it
        g = dynamics(Wt, H1, H0)
        g = g[~band[g[:, 0].astype(np.int64), g[:, 1].astype(np.int64)]]
        g = g[np.argsort(-g[:, 2], kind='stable')]
        py = g[:, 0].astype(np.int64); px_ = g[:, 1].astype(np.int64); n = len(g)
        nb = int((g[:, 2] >= TB).sum()); Ts = []
        for L in LS:
            gam = diam_open(Wt, H1, L) if n else None; t = g[:, 2]-gam[py, px_] if n else np.zeros(0)
            if CROSS and nb: t[:nb] = np.maximum(t[:nb]-second_fibre(gam, py[:nb], px_[:nb], g[:nb, 2]), 0)
            Ts.append(t)
        ar, ex, lk, ho, bmap = bodies(J, py[:nb], px_[:nb], g[:nb, 2].astype(np.float32), RB)
        pad = lambda v, fill: np.concatenate([v, np.full(n-nb, fill)])
        gray = S[py, px_]
        rows.append(np.column_stack([(py+0.5)*f-0.5+y0+r0, (px_+0.5)*f-0.5+x0+c0, np.full(n, k), g[:, 2], g[:, 3], *Ts,
                                     dsk[py, px_], gray, g[:, 2]*np.interp(gray, gg, sgi), pad(ar*f*f, 0), pad(ex*f, 0),
                                     pad(lk, 0), pad(np.where(ho >= 0, ho+off[-1], -1), -1), *[np.full(n, -1.0)]*3,
                                     *[np.zeros(n)]*4]))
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
    geo['bodies'] = np.zeros((0, len(body.MB))); geo['gfit'] = (1, 0.5, np.inf)
    if BODY and len(out):
        oy, ox = r0+y0, c0+x0; s = np.nonzero(out[:, C['W']] >= TB)[0]
        if len(s):
            G, hold, sy, sx, tab, own, fit = body.bodies(J0, S0, np.round(out[s, 0]-oy), np.round(out[s, 1]-ox), 2**out[s, C['oct']],
                                                         int(np.pi*(BODY_MAX_MM/2/px)**2), L_SAT, an0, EXTENT)
            out[s, C['G']] = G; out[s, C['body']] = hold; out[s, C['sy']] = sy+oy; out[s, C['sx']] = sx+ox
            for c in ('sy', 'cy', 'y0', 'y1', 'ey0', 'ey1'): tab[:, body.B[c]] += oy
            for c in ('sx', 'cx', 'x0', 'x1', 'ex0', 'ex1'): tab[:, body.B[c]] += ox
            geo['bodies'] = tab; geo['gfit'] = fit
    return out, geo
