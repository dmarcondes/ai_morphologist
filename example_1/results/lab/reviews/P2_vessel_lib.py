"""Reviewer P round 2: the vessel as an object (morphological construction, no learning).
Library: thin bright set, gap-tolerant path-opening length map, orientation, parallel pairs,
gap-tolerant connected long structures.  Run from the lab root."""
import numpy as np, json
from scipy import ndimage as ndi
from skimage import morphology as morph
import numba as nb

D = 'data'; O = 'organiser_runs/round_2/outputs'

# ---------------- parameters (all in mm, converted with the pixel size) ----------------
P = dict(
    smooth_px=1.0,        # Gaussian sigma on log(raw), px
    tophat_diam_mm=1.5,   # white top-hat disc diameter
    noise_block_mm=5.0,   # block for the robust local noise scale
    k_sigma=3.0,          # thin bright set: TH - local median >= k * local robust sigma
    min_area_px=2,        # drop isolated specks smaller than this from the thin set (noise)
    gap_px=3,             # path may cross this many consecutive pixels off set and bridges
    bridge_mm=1.5,        # directional bridge from every set pixel, both ways, along its orientation
    orient_scales_mm=(0.7, 1.4, 2.8),  # structure tensor integration scales (best coherence)
    wall_min_mm=3.0,      # wall pixels used for pairing
    pair_dmin_mm=0.3, pair_dmax_mm=3.0, pair_dang_deg=15.0,
    pair_lumen_mm=0.14,   # partner must be separated by >= this many mm off the thin set (a lumen)
    pair_ownmax_mm=0.5,   # own wall at most this thick along the normal (one side)
    cont_min_mm=3.0,      # lines entering the continuation graph
    cont_link_mm=0.5,     # gap tolerance of the continuation graph (dilation radius = link/2)
)


def load(w, im):
    I = np.load(f'{D}/{w}/{im}.npy')
    px = json.load(open(f'{D}/{w}/{im}.json'))['pixel_size_mm']
    return I, px


# ---------------- 1. thin bright detail ----------------
def thin_bright(I, px, p=P):
    breast = I > 0
    breast = ndi.binary_erosion(breast, iterations=int(round(1.0 / px)))  # 1 mm off the edge
    L = np.log(I.astype(np.float32) + 1.0)
    L = ndi.gaussian_filter(L, p['smooth_px']).astype(np.float32)
    r = max(1, int(round(p['tophat_diam_mm'] / 2 / px)))
    # fill outside breast with local value to avoid edge artefacts of the opening
    Lf = L.copy(); Lf[~breast] = 0
    op = morph.opening(Lf, morph.disk(r, decomposition='sequence'))
    TH = (Lf - op).astype(np.float32); TH[~breast] = 0
    del op, Lf, L
    # robust local scale: median and MAD in blocks, inside breast, interpolated
    b = max(8, int(round(p['noise_block_mm'] / px)))
    H, W = TH.shape
    nby, nbx = (H + b - 1) // b, (W + b - 1) // b
    med = np.full((nby, nbx), np.nan, np.float32); sig = np.full((nby, nbx), np.nan, np.float32)
    for i in range(nby):
        for j in range(nbx):
            blk = TH[i*b:(i+1)*b, j*b:(j+1)*b]; m = breast[i*b:(i+1)*b, j*b:(j+1)*b]
            v = blk[m]
            if v.size > 0.3 * b * b:
                md = np.median(v); med[i, j] = md; sig[i, j] = 1.4826 * np.median(np.abs(v - md))
    # fill missing blocks by nearest valid
    for A in (med, sig):
        bad = np.isnan(A)
        if bad.all(): A[:] = 1
        elif bad.any():
            idx = ndi.distance_transform_edt(bad, return_distances=False, return_indices=True)
            A[:] = A[tuple(idx)]
    # smooth block maps a little (3x3 median) and upsample
    med = ndi.median_filter(med, 3); sig = ndi.median_filter(sig, 3)
    zy, zx = H / nby, W / nbx
    MED = ndi.zoom(med, (zy, zx), order=1)[:H, :W]; SIG = ndi.zoom(sig, (zy, zx), order=1)[:H, :W]
    MED = np.pad(MED, ((0, H - MED.shape[0]), (0, W - MED.shape[1])), mode='edge')
    SIG = np.pad(SIG, ((0, H - SIG.shape[0]), (0, W - SIG.shape[1])), mode='edge')
    Z = ((TH - MED) / np.maximum(SIG, 1e-6)).astype(np.float32); Z[~breast] = 0
    del MED, SIG
    B = Z >= p['k_sigma']
    if p['min_area_px'] > 1:
        B = morph.remove_small_objects(B, max_size=p['min_area_px'], connectivity=2)
    return TH, Z, B, breast


# ---------------- 2. gap-tolerant path-opening length map ----------------
# Four cones (Talbot-Appleton).  Within a cone a path advances by one of three steps; the
# length of a path is its extent along the cone axis (axis 0: rows, 1: cols, 2: diagonal y=x,
# 3: antidiagonal).  Paths may cross up to G consecutive non-set pixels (robust path opening,
# Cokelaer et al. 2012); a path starts and ends on set pixels.  For each set pixel, the length
# of the longest such path through it = forward extent + backward extent + 1 (in axis units).
SQ = np.float32(np.sqrt(0.5))


@nb.njit(cache=True)
def _dp(B, Dg, steps, wts, G, ox):
    """Forward DP, rows top-down; every step has dy in {0,1}; steps with dy=0 have dx sign ox,
    columns are scanned in direction ox.  B: set pixels (a path starts/ends only on them);
    Dg: bridge pixels (directional extensions of the set along its own orientation), crossed
    freely; any other pixel may be crossed for at most G consecutive steps.
    Rolling 2-row buffer of states S[k] = best extent of a path (started on B) whose last
    B-or-bridge pixel is followed by k other pixels ending here.  Returns ext[p] = best extent
    of a path ending at set pixel p (0 for a path of one pixel), -1 elsewhere."""
    H, W = B.shape
    NEG = np.float32(-1e9)
    S = np.full((2, G + 1, W), NEG, np.float32)
    ext = np.full((H, W), np.float32(-1.0))
    for y in range(H):
        cur = y & 1; prv = 1 - cur
        for k in range(G + 1):
            for x in range(W):
                S[cur, k, x] = NEG
        for xx in range(W):
            x = xx if ox > 0 else W - 1 - xx
            isB = B[y, x]
            if isB or Dg[y, x]:
                best = np.float32(0.0) if isB else NEG
                for s in range(3):
                    qy = y - steps[s, 0]; qx = x - steps[s, 1]
                    if qy < 0 or qx < 0 or qx >= W:
                        continue
                    r = cur if steps[s, 0] == 0 else prv
                    for k in range(G + 1):
                        v = S[r, k, qx]
                        if v > NEG / 2:
                            c = v + wts[s]
                            if c > best:
                                best = c
                S[cur, 0, x] = best
                if isB:
                    ext[y, x] = best
            else:
                for k in range(1, G + 1):
                    bk = NEG
                    for s in range(3):
                        qy = y - steps[s, 0]; qx = x - steps[s, 1]
                        if qy < 0 or qx < 0 or qx >= W:
                            continue
                        r = cur if steps[s, 0] == 0 else prv
                        v = S[r, k - 1, qx]
                        if v > NEG / 2:
                            c = v + wts[s]
                            if c > bk:
                                bk = c
                    S[cur, k, x] = bk
    return ext


@nb.njit(cache=True)
def _bridge(B, th, g):
    """Directional extension: from every set pixel, a 1-px segment of g px both ways along its
    own line direction th (radians, x right, y down)."""
    H, W = B.shape
    D = np.zeros((H, W), np.bool_)
    for y in range(H):
        for x in range(W):
            if B[y, x]:
                c = np.cos(th[y, x]); s = np.sin(th[y, x])
                for sg in (-1.0, 1.0):
                    for t in range(1, g + 1):
                        qx = int(round(x + sg * t * c)); qy = int(round(y + sg * t * s))
                        if 0 <= qy < H and 0 <= qx < W:
                            D[qy, qx] = True
    return D


def _cone_len(B, Dg, steps, wts, G):
    """Length (axis units, px) of the longest path of this cone through each set pixel."""
    ox = 1 if (steps[steps[:, 0] == 0, 1] >= 0).all() else -1
    f = _dp(B, Dg, steps, wts, G, ox)
    Br = np.ascontiguousarray(B[::-1, ::-1]); Dr = np.ascontiguousarray(Dg[::-1, ::-1])
    b = _dp(Br, Dr, steps, wts, G, ox)[::-1, ::-1]   # 180-degree rotation = reversed steps
    return np.where(B, f + b + 1.0, 0).astype(np.float32)


def path_length(B, px, th=None, p=P, gap_px=None, bridge_mm=None, extra=None):
    """Gap-tolerant path-opening length map.  Returns Lmm (float32, mm; 0 off the set) and the
    index of the best cone (0 vertical, 1 horizontal, 2 diagonal down-right, 3 down-left).
    If th is given, set pixels are extended by bridges of bridge_mm along th."""
    G = int(p['gap_px'] if gap_px is None else gap_px)
    Bc = np.ascontiguousarray(B.astype(np.bool_))
    if th is not None:
        g = int(round((p['bridge_mm'] if bridge_mm is None else bridge_mm) / px))
        Dg = _bridge(Bc, np.ascontiguousarray(th.astype(np.float32)), g)
    else:
        Dg = np.zeros_like(Bc)
    if extra is not None:
        Dg = Dg | extra   # e.g. the low-threshold set (hysteresis): crossed freely, never an end
    best = np.zeros(B.shape, np.float32); cone = np.full(B.shape, -1, np.int8)
    V = np.array([[1, -1], [1, 0], [1, 1]], np.int64); w1 = np.ones(3, np.float32)
    DG = np.array([[1, 0], [0, 1], [1, 1]], np.int64); AD = np.array([[1, 0], [0, -1], [1, -1]], np.int64)
    wd = np.array([SQ, SQ, 2 * SQ], np.float32)
    for c in range(4):
        if c == 0: L = _cone_len(Bc, Dg, V, w1, G)
        elif c == 1: L = np.ascontiguousarray(_cone_len(np.ascontiguousarray(Bc.T), np.ascontiguousarray(Dg.T), V, w1, G).T)
        elif c == 2: L = _cone_len(Bc, Dg, DG, wd, G)
        else: L = _cone_len(Bc, Dg, AD, wd, G)
        upd = L > best
        best[upd] = L[upd]; cone[upd] = c
        del L
    return best * px, cone, Dg


# ---------------- orientation ----------------
def orientation(TH, px, p=P, strip=800):
    """Strip-wise (memory) wrapper of _orientation; strips overlap by 4 x the largest scale."""
    H = TH.shape[0]; ov = int(4 * max(p['orient_scales_mm']) / px)
    th = np.zeros(TH.shape, np.float32); coh = np.zeros(TH.shape, np.float32)
    for a in range(0, H, strip):
        b = min(H, a + strip); a0 = max(0, a - ov); b0 = min(H, b + ov)
        t_, c_ = _orientation(TH[a0:b0], px, p)
        th[a:b] = t_[a - a0:a - a0 + (b - a)]; coh[a:b] = c_[a - a0:a - a0 + (b - a)]
    return th, coh


def _orientation(TH, px, p=P):
    """Line direction (radians in [0, pi), x right, y down) from the structure tensor of the
    top-hat; at each pixel the integration scale (among orient_scales_mm) of highest coherence."""
    gy = ndi.sobel(TH, 0); gx = ndi.sobel(TH, 1)
    gxx = gx * gx; gyy = gy * gy; gxy = gx * gy
    del gx, gy
    best_th = None; best_coh = None
    for sc in p['orient_scales_mm']:
        s = sc / px
        Jxx = ndi.gaussian_filter(gxx, s); Jyy = ndi.gaussian_filter(gyy, s); Jxy = ndi.gaussian_filter(gxy, s)
        phi = 0.5 * np.arctan2(2 * Jxy, Jxx - Jyy)          # dominant gradient direction
        th = ((phi + np.pi / 2) % np.pi).astype(np.float32)  # line direction
        coh = (np.sqrt((Jxx - Jyy) ** 2 + 4 * Jxy ** 2) / (Jxx + Jyy + 1e-12)).astype(np.float32)
        del Jxx, Jyy, Jxy, phi
        if best_th is None:
            best_th, best_coh = th, coh
        else:
            u = coh > best_coh
            best_th[u] = th[u]; best_coh[u] = coh[u]
    return best_th, best_coh


# ---------------- 3. parallel pairs ----------------
@nb.njit(cache=True)
def _pair(W, Bs, th, dmin, dmax, dang, mingap, maxown):
    """Parallel partner of wall pixel p: walk along the normal (both sides, 0.5 px steps):
    leave p's own wall (thin set Bs; at most maxown px), cross a lumen of >= mingap px off the
    thin set, and the FIRST thin-set pixel met must be a wall pixel (W) at distance in
    [dmin, dmax] with direction within dang.  A wide object can no longer pair with itself."""
    H, Wd = W.shape
    out = np.zeros((H, Wd), np.bool_)
    sep = np.zeros((H, Wd), np.float32)
    ca = np.cos(dang)
    for y in range(H):
        for x in range(Wd):
            if not W[y, x]:
                continue
            t = th[y, x]
            ny = np.cos(t); nx = -np.sin(t)  # normal (dx,dy)=(-sin t, cos t), x right, y down
            found = False
            for sgn in (-1.0, 1.0):
                if found:
                    break
                d = 0.5; phase = 0; gap = 0.0
                while d <= dmax:
                    qx = int(round(x + sgn * d * nx)); qy = int(round(y + sgn * d * ny))
                    if qy < 0 or qy >= H or qx < 0 or qx >= Wd:
                        break
                    inb = Bs[qy, qx]
                    if phase == 0:
                        if inb:
                            if d > maxown:
                                break
                        else:
                            phase = 1; gap = 0.5
                    else:
                        if not inb:
                            gap += 0.5
                        else:
                            if d >= dmin and gap >= mingap and W[qy, qx] and abs(np.cos(th[qy, qx] - t)) >= ca:
                                found = True; sep[y, x] = d
                            break
                    d += 0.5
            out[y, x] = found
    return out, sep


def pairs(Lmm, th, px, p=P, B=None):
    W = Lmm >= p['wall_min_mm']
    Bs = (Lmm > 0) if B is None else B
    pr, sep = _pair(W, Bs, th, p['pair_dmin_mm'] / px, p['pair_dmax_mm'] / px, np.deg2rad(p['pair_dang_deg']),
                    p['pair_lumen_mm'] / px, p['pair_ownmax_mm'] / px)
    Lp, _, _ = path_length(pr, px, th, p=p)
    return pr, sep * px, Lp


# ---------------- 4. continuation ----------------
def continuation(Lmm, px, p=P):
    """Gap-tolerant connected components of the line set (L >= cont_min_mm).
    Returns label image of the dilated set and, per component, skeleton length (mm)."""
    S = Lmm >= p['cont_min_mm']
    r = max(1, int(round(p['cont_link_mm'] / 2 / px)))
    Sd = ndi.binary_dilation(S, morph.disk(r))
    lab, n = ndi.label(Sd, structure=np.ones((3, 3)))
    sk = morph.skeletonize(Sd)
    # skeleton length: pixels weighted by 1 (axis) / sqrt2 (diag-only neighbours) approx -> count * px * 1.12
    cnt = np.bincount(lab[sk], minlength=n + 1).astype(np.float64)
    return lab, cnt * px * 1.12, sk
