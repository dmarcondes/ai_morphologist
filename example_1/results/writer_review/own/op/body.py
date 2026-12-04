"""The calcified body (model M3'): a connected set of the image bounded by a border as sharp as the detector allows.

chain(J, y0, x0, amax, ...)  the nested components C(t) of {J >= t} that contain the seed, t decreasing from J(seed), by
    priority flood (the pixels in the order in which they enter), with the perimeter after each pixel.
rings(...)  the chain cut in rings of about half a pixel (area step = half the perimeter), and for each ring the
    sharpness  G = dt * (pi/4) * L / dA  (noise units per pixel).

Coarea formula: -dA/dt = integral over the level line {J = t} of ds / |grad J|, so L(t) / (-A'(t)) is the harmonic
mean of |grad J| along the level line. For a body of height h on a slowly varying ground seen through a Gaussian point
spread of scale s the profile across the border is h * Phi(x / s): the gradient is largest on the half-height line and
equals h / (s * sqrt(2 pi)) there. The body is the set of the chain at the sharpest ring; its edge width is
e = h / G* = s * sqrt(2 pi) whatever its size, whereas a soft bump of width w has e proportional to w."""
import os
import numpy as np
from numba import njit

CACHE = os.access(os.path.dirname(os.path.abspath(__file__)), os.W_OK)
CROFTON = 0.7853981633974483   # pi/4: the 4-neighbour edge count of a digital contour is 4/pi times its length


@njit(cache=CACHE)
def chain(J, y0, x0, amax, stamp, sid, oy, ox, ov, ol, hv, hi):
    """Priority flood from (y0, x0), 8-connectivity, until amax pixels. oy, ox: the pixels in order of entry; ov[i]: the
    level of the set of the first i+1 pixels (running minimum); ol[i]: its perimeter (4-neighbour edges). stamp is a
    work image (int32), sid a positive number never used before on it. Returns the number of pixels."""
    H, Wd = J.shape
    a = 2*sid; b = 2*sid+1          # in the heap / in the set
    hn = 1; hv[0] = J[y0, x0]; hi[0] = y0*Wd+x0; stamp[y0, x0] = a
    n = 0; L = 0; lev = J[y0, x0]
    while hn > 0 and n < amax:
        v = hv[0]; p = hi[0]; hn -= 1
        if hn > 0:                    # sift down the last element
            lv = hv[hn]; lp = hi[hn]; i = 0
            while True:
                c = 2*i+1
                if c >= hn: break
                if c+1 < hn and hv[c+1] > hv[c]: c += 1
                if hv[c] <= lv: break
                hv[i] = hv[c]; hi[i] = hi[c]; i = c
            hv[i] = lv; hi[i] = lp
        y = p//Wd; x = p-y*Wd
        stamp[y, x] = b
        if v < lev: lev = v
        k = 0
        if y > 0 and stamp[y-1, x] == b: k += 1
        if y < H-1 and stamp[y+1, x] == b: k += 1
        if x > 0 and stamp[y, x-1] == b: k += 1
        if x < Wd-1 and stamp[y, x+1] == b: k += 1
        L += 4-2*k
        oy[n] = y; ox[n] = x; ov[n] = lev; ol[n] = L; n += 1
        for dy in range(-1, 2):
            yy = y+dy
            if yy < 0 or yy >= H: continue
            for dx in range(-1, 2):
                xx = x+dx
                if xx < 0 or xx >= Wd: continue
                s = stamp[yy, xx]
                if s == a or s == b: continue
                stamp[yy, xx] = a
                i = hn; hn += 1; vv = J[yy, xx]
                while i > 0:
                    q = (i-1)//2
                    if hv[q] >= vv: break
                    hv[i] = hv[q]; hi[i] = hi[q]; i = q
                hv[i] = vv; hi[i] = yy*Wd+xx
    return n


@njit(cache=CACHE)
def rings(ov, ol, n, ra, rt, rl, rg):
    """Cut the chain in rings: areas A_0 = 1, A_{j+1} = A_j + max(2, L(A_j)/2). ra, rt, rl: area, level and perimeter
    at the ring borders; rg[j] = sharpness of the ring between borders j and j+1. Returns the number of borders."""
    m = 0; A = 1
    while A <= n and m < len(ra):
        ra[m] = A; rt[m] = ov[A-1]; rl[m] = ol[A-1]; m += 1
        A += max(2, ol[A-1]//2)
    for j in range(m-1):
        rg[j] = (rt[j]-rt[j+1])*CROFTON*0.5*(rl[j]+rl[j+1])/(ra[j+1]-ra[j])
    return m


@njit(cache=CACHE)
def sharpest(ra, rt, rg, m, amax):
    """The sharpest ring j of the chain among those inside area amax, the edge = the run of rings around it with
    G >= G*/2, and the height of a step with that edge: h = (level drop over the edge) / 0.761 (the part of a Gaussian
    edge where the gradient exceeds half its maximum carries 76.1 % of the step). Returns j, ja, jb (edge rings ja..jb),
    G*, h."""
    j = -1; g = 0.0
    for i in range(m-1):
        if ra[i+1] > amax: break
        if rg[i] > g: g = rg[i]; j = i
    if j < 0: return -1, 0, 0, 0.0, 0.0
    ja = j
    while ja > 0 and rg[ja-1] >= 0.5*g: ja -= 1
    jb = j
    while jb < m-2 and rg[jb+1] >= 0.5*g: jb += 1
    return j, ja, jb, g, (rt[ja]-rt[jb+1])/0.761


@njit(cache=CACHE)
def _cut(ov, a):
    """largest i <= a at which the first i pixels of the chain are a whole component (the next pixel lowers the level)."""
    i = a
    while i > 1 and not ov[i] < ov[i-1]: i -= 1
    return i


@njit(cache=CACHE)
def chain_stop(J, y0, x0, amax, stamp, sid, oy, ox, ov, ol, hv, hi, owner):
    """chain() that stops before taking a pixel that belongs to a body (owner > 0): the nodes of the seed's branch that
    do not contain that body."""
    H, Wd = J.shape
    a = 2*sid; b = 2*sid+1
    hn = 1; hv[0] = J[y0, x0]; hi[0] = y0*Wd+x0; stamp[y0, x0] = a
    n = 0; L = 0; lev = J[y0, x0]
    while hn > 0 and n < amax:
        v = hv[0]; p = hi[0]; hn -= 1
        y = p//Wd; x = p-y*Wd
        if owner[y, x] > 0: break
        if hn > 0:
            lv = hv[hn]; lp = hi[hn]; i = 0
            while True:
                c = 2*i+1
                if c >= hn: break
                if c+1 < hn and hv[c+1] > hv[c]: c += 1
                if hv[c] <= lv: break
                hv[i] = hv[c]; hi[i] = hi[c]; i = c
            hv[i] = lv; hi[i] = lp
        stamp[y, x] = b
        if v < lev: lev = v
        k = 0
        if y > 0 and stamp[y-1, x] == b: k += 1
        if y < H-1 and stamp[y+1, x] == b: k += 1
        if x > 0 and stamp[y, x-1] == b: k += 1
        if x < Wd-1 and stamp[y, x+1] == b: k += 1
        L += 4-2*k
        oy[n] = y; ox[n] = x; ov[n] = lev; ol[n] = L; n += 1
        for dy in range(-1, 2):
            yy = y+dy
            if yy < 0 or yy >= H: continue
            for dx in range(-1, 2):
                xx = x+dx
                if xx < 0 or xx >= Wd: continue
                s = stamp[yy, xx]
                if s == a or s == b: continue
                stamp[yy, xx] = a
                i = hn; hn += 1; vv = J[yy, xx]
                while i > 0:
                    q = (i-1)//2
                    if hv[q] >= vv: break
                    hv[i] = hv[q]; hi[i] = hi[q]; i = q
                hv[i] = vv; hi[i] = yy*Wd+xx
    return n


@njit(cache=CACHE)
def _fill(oy, ox, n, owner, bid, work):
    """give the set (first n pixels) and its holes to body bid in the owner image; returns the filled area. work: int32
    scratch of the image size (left zero)."""
    y0 = oy[0]; y1 = oy[0]; x0 = ox[0]; x1 = ox[0]
    for i in range(n):
        if oy[i] < y0: y0 = oy[i]
        if oy[i] > y1: y1 = oy[i]
        if ox[i] < x0: x0 = ox[i]
        if ox[i] > x1: x1 = ox[i]
    H, Wd = owner.shape
    for i in range(n): work[oy[i], ox[i]] = 1
    # flood the complement inside the bounding box from its border (4-connectivity): what is not reached is a hole
    h = y1-y0+3; w = x1-x0+3
    st = np.empty(h*w*2+4, np.int32); sp = 0
    out = np.zeros((h, w), np.bool_)
    for yy in range(h):
        for xx in range(w):
            if yy == 0 or yy == h-1 or xx == 0 or xx == w-1:
                if not out[yy, xx]:
                    out[yy, xx] = True; st[2*sp] = yy; st[2*sp+1] = xx; sp += 1
    while sp > 0:
        sp -= 1; yy = st[2*sp]; xx = st[2*sp+1]
        for d in range(4):
            y2 = yy+(1 if d == 0 else (-1 if d == 1 else 0)); x2 = xx+(1 if d == 2 else (-1 if d == 3 else 0))
            if y2 < 0 or y2 >= h or x2 < 0 or x2 >= w or out[y2, x2]: continue
            gy = y0-1+y2; gx = x0-1+x2
            if gy >= 0 and gy < H and gx >= 0 and gx < Wd and work[gy, gx] == 1: continue
            out[y2, x2] = True; st[2*sp] = y2; st[2*sp+1] = x2; sp += 1
    af = 0
    for yy in range(1, h-1):
        for xx in range(1, w-1):
            if not out[yy, xx]:
                gy = y0-1+yy; gx = x0-1+xx
                if gy >= 0 and gy < H and gx >= 0 and gx < Wd:
                    af += 1
                    if owner[gy, gx] == 0: owner[gy, gx] = bid
    for i in range(n): work[oy[i], ox[i]] = 0
    return af


@njit(cache=CACHE)
def first_pass(J, sy, sx, amax_body, amax_chain):
    """sharpness of the chain of every seed: G*, and the height h of its edge."""
    n = len(sy); H, Wd = J.shape
    stamp = np.zeros((H, Wd), np.int32)
    oy = np.empty(amax_chain, np.int32); ox = np.empty(amax_chain, np.int32); ov = np.empty(amax_chain, np.float32); ol = np.empty(amax_chain, np.int32)
    hv = np.empty(8*amax_chain+64, np.float32); hi = np.empty(8*amax_chain+64, np.int64)
    ra = np.empty(600, np.int64); rt = np.empty(600, np.float32); rl = np.empty(600, np.int64); rg = np.empty(600, np.float32)
    G = np.zeros(n, np.float32); Hh = np.zeros(n, np.float32)
    for s in range(n):
        m = chain(J, sy[s], sx[s], amax_chain, stamp, s+1, oy, ox, ov, ol, hv, hi)
        m = rings(ov, ol, m, ra, rt, rl, rg)
        j, ja, jb, g, h = sharpest(ra, rt, rg, m, amax_body)
        if j >= 0: G[s] = g; Hh[s] = h
    return G, Hh


NB = 24   # columns of the body table
# id, seed y, seed x, G*, h, area, filled area, perimeter, base level, top level, cy, cx, ymin, ymax, xmin, xmax,
# main (id of the object the body is part of), extent area, filled extent area, base level of the extent, extent ymin, ymax, xmin, xmax


@njit(cache=CACHE)
def _fill_area(oy, ox, n, work):
    """filled area and bounding box of the set of the first n pixels (holes included). work: int32 scratch (left zero)."""
    y0 = oy[0]; y1 = oy[0]; x0 = ox[0]; x1 = ox[0]
    for i in range(n):
        if oy[i] < y0: y0 = oy[i]
        if oy[i] > y1: y1 = oy[i]
        if ox[i] < x0: x0 = ox[i]
        if ox[i] > x1: x1 = ox[i]
    H, Wd = work.shape
    for i in range(n): work[oy[i], ox[i]] = 1
    h = y1-y0+3; w = x1-x0+3
    st = np.empty(h*w*2+4, np.int32); sp = 0
    out = np.zeros((h, w), np.bool_)
    for yy in range(h):
        for xx in range(w):
            if yy == 0 or yy == h-1 or xx == 0 or xx == w-1:
                out[yy, xx] = True; st[2*sp] = yy; st[2*sp+1] = xx; sp += 1
    while sp > 0:
        sp -= 1; yy = st[2*sp]; xx = st[2*sp+1]
        for d in range(4):
            y2 = yy+(1 if d == 0 else (-1 if d == 1 else 0)); x2 = xx+(1 if d == 2 else (-1 if d == 3 else 0))
            if y2 < 0 or y2 >= h or x2 < 0 or x2 >= w or out[y2, x2]: continue
            gy = y0-1+y2; gx = x0-1+x2
            if gy >= 0 and gy < H and gx >= 0 and gx < Wd and work[gy, gx] == 1: continue
            out[y2, x2] = True; st[2*sp] = y2; st[2*sp+1] = x2; sp += 1
    af = 0
    for yy in range(1, h-1):
        for xx in range(1, w-1):
            if not out[yy, xx]: af += 1
    for i in range(n): work[oy[i], ox[i]] = 0
    return af, y0, y1, x0, x1


@njit(cache=CACHE)
def select(J, sy, sx, G, gmin, g0, b, p0, amax_body, amax_chain, ext):
    """Phase 1, bodies = nodes of maximal sharpness: seeds in decreasing order of G* (those with G* >= gmin); a seed
    inside an accepted body is part of it; a chain is stopped where it would take in an accepted body, and if that
    changes its sharpest ring the seed waits its turn with the new sharpness.
    Phase 2 (ext > 0), extent of a body = the set of its (unstopped) chain at the outermost ring beyond the body that is
    still an edge. ext = 1: G >= gmin, the extent is the largest set of the chain that is itself a body. ext = 2:
    G >= g0 + b ln+(nb p0) (hierarchical bar: nb bodies are tested; a background chain exceeds g0 with probability p0;
    measured: too weak, bodies stand on pedestals, work/r2/k9_size_b2.txt). A maximum inside the extent (a seed, another body)
    is part of the object when it is not resolved from it: the dip between them stays above the half height of the
    lower of the two over the base of the extent. Bodies in decreasing order of their top.
    Returns the body table, the owner image (body id of each pixel, holes filled) and for every seed the object that
    holds it (id of its main body; 0: none)."""
    n = len(sy); H, Wd = J.shape
    stamp = np.zeros((H, Wd), np.int32); owner = np.zeros((H, Wd), np.int32); work = np.zeros((H, Wd), np.int32)
    oy = np.empty(amax_chain, np.int32); ox = np.empty(amax_chain, np.int32); ov = np.empty(amax_chain, np.float32); ol = np.empty(amax_chain, np.int32)
    hv = np.empty(8*amax_chain+64, np.float32); hi = np.empty(8*amax_chain+64, np.int64)
    ra = np.empty(600, np.int64); rt = np.empty(600, np.float32); rl = np.empty(600, np.int64); rg = np.empty(600, np.float32)
    g = G.copy(); done = np.zeros(n, np.bool_)
    tab = np.zeros((n, NB), np.float64); nb = 0; sid = 0
    while True:
        s = -1; best = gmin
        for i in range(n):
            if not done[i] and g[i] >= best: best = g[i]; s = i
        if s < 0: break
        done[s] = True
        if owner[sy[s], sx[s]] > 0: continue
        sid += 1
        m = chain_stop(J, sy[s], sx[s], amax_chain, stamp, sid, oy, ox, ov, ol, hv, hi, owner)
        if m < 3: continue
        mr = rings(ov, ol, m, ra, rt, rl, rg)
        j, ja, jb, gs, h = sharpest(ra, rt, rg, mr, amax_body)
        if j < 0: continue
        if gs < g[s]-1e-4:                      # the chain met a body: the seed's own branch is less sharp
            g[s] = gs
            if gs >= gmin: done[s] = False
            continue
        a = _cut(ov, (ra[j]+ra[j+1])//2)
        nb += 1
        af = _fill(oy, ox, a, owner, nb, work)
        cy = 0.0; cx = 0.0; y0 = oy[0]; y1 = oy[0]; x0 = ox[0]; x1 = ox[0]
        for i in range(a):
            cy += oy[i]; cx += ox[i]
            if oy[i] < y0: y0 = oy[i]
            if oy[i] > y1: y1 = oy[i]
            if ox[i] < x0: x0 = ox[i]
            if ox[i] > x1: x1 = ox[i]
        r = tab[nb-1]
        r[0] = nb; r[1] = sy[s]; r[2] = sx[s]; r[3] = gs; r[4] = h; r[5] = a; r[6] = af; r[7] = ol[a-1]; r[8] = rt[jb+1]; r[9] = rt[ja]
        r[10] = cy/a; r[11] = cx/a; r[12] = y0; r[13] = y1; r[14] = x0; r[15] = x1
        r[16] = nb; r[17] = a; r[18] = af; r[19] = rt[jb+1]; r[20] = y0; r[21] = y1; r[22] = x0; r[23] = x1
    # phase 2: extents
    hold = np.zeros(n, np.int32)
    for i in range(n): hold[i] = owner[sy[i], sx[i]]
    if nb > 0 and ext > 0:
        g2 = gmin if ext == 1 else g0+b*np.log(max(1.0, nb*p0))
        smap = np.zeros((H, Wd), np.int32)
        for i in range(n): smap[sy[i], sx[i]] = i+1
        top = np.empty(nb, np.float32); main = np.arange(nb+1).astype(np.int32)
        for k in range(nb): top[k] = J[int(tab[k, 1]), int(tab[k, 2])]
        order = np.argsort(-top)
        for q in range(nb):
            k = order[q]; bid = k+1
            if main[bid] != bid: continue
            y0 = int(tab[k, 1]); x0 = int(tab[k, 2])
            sid += 1
            m = chain(J, y0, x0, amax_chain, stamp, sid, oy, ox, ov, ol, hv, hi)
            mr = rings(ov, ol, m, ra, rt, rl, rg)
            jo = -1
            for j in range(mr-2, -1, -1):
                if ra[j+1] > amax_body: continue
                if ra[j] < tab[k, 5]: break
                if rg[j] >= g2: jo = j; break
            if jo < 0: continue
            a = _cut(ov, ra[jo+1]); base = ov[a-1]
            if a <= tab[k, 5]: continue
            for i in range(a):
                y = oy[i]; x = ox[i]; si = smap[y, x]
                if si == 0: continue
                o = owner[y, x]
                if o == bid: continue
                if o == 0:                                   # a seed held by no body
                    if hold[si-1] == 0 and ov[i] >= 0.5*(J[y, x]+base): hold[si-1] = bid
                elif main[o] == o and int(tab[o-1, 1]) == y and int(tab[o-1, 2]) == x:   # the seed of another body
                    if ov[i] >= 0.5*(min(J[y, x], top[k])+base): main[o] = bid
            af, ey0, ey1, ex0, ex1 = _fill_area(oy, ox, a, work)
            tab[k, 17] = a; tab[k, 18] = af; tab[k, 19] = base; tab[k, 20] = ey0; tab[k, 21] = ey1; tab[k, 22] = ex0; tab[k, 23] = ex1
        for k in range(nb):
            o = k+1
            while main[o] != o: o = main[o]
            tab[k, 16] = o
        for i in range(n):
            o = owner[sy[i], sx[i]]
            if o > 0: hold[i] = int(tab[o-1, 16])
            elif hold[i] > 0: hold[i] = int(tab[hold[i]-1, 16])
    return tab[:nb], owner, hold


@njit(cache=CACHE)
def seeds(J, y, x, f):
    """seed of a grain: the brightest pixel of J within f pixels of the grain (f = pixel of the grain's octave)."""
    n = len(y); H, Wd = J.shape; sy = np.empty(n, np.int32); sx = np.empty(n, np.int32)
    for i in range(n):
        b = -1e30; by = y[i]; bx = x[i]
        for yy in range(max(y[i]-f[i], 0), min(y[i]+f[i]+1, H)):
            for xx in range(max(x[i]-f[i], 0), min(x[i]+f[i]+1, Wd)):
                if J[yy, xx] > b: b = J[yy, xx]; by = yy; bx = xx
        sy[i] = by; sx[i] = bx
    return sy, sx


G0 = 3.0          # floor of the tail of the sharpness (noise units per pixel)
MB = ('id', 'sy', 'sx', 'G', 'h', 'A', 'Af', 'L', 'tlo', 'thi', 'cy', 'cx', 'y0', 'y1', 'x0', 'x1',
      'main', 'Ae', 'Aef', 'tbase', 'ey0', 'ey1', 'ex0', 'ex1',
      'S', 'mass', 'sat', 'major', 'minor', 'rim', 'hole', 'e', 'pass', 'pit', 'lc')
B = {c: i for i, c in enumerate(MB)}


def tail(G, g0=G0):
    """exponential tail of the sharpness over the chains of one image: N chains above g0, scale b = median excess / ln 2."""
    e = G[G >= g0]-g0
    if len(e) < 30: return max(len(e), 1), 0.5
    return len(e), max(float(np.median(e))/np.log(2), 0.25)


def hollow(J, r):
    """The hollow of an object: E = its extent with holes filled, base b. For x in E, R(x) = the lowest level to which
    one must climb to leave E from x (closing by reconstruction from the outside of E); the hollow is where R > J, its
    bottom c = argmax (R - J), the pass p = R(c) (the lowest point of the rim around c), the pit m = J(c).
    Returns rho = (m - b)/(p - b) (the level of the centre relative to the weakest point of the rim, over the base),
    phi = area of the hollow at half depth {R - J >= (p - m)/2} (component of c) / area of E, p, m, and lc.
    Thin shell of radius R0 and wall w: centre/rim of the projected thickness = sqrt(w/(2 R0 - w)); it is under 1/2 iff
    w < 2 R0/5, and then the hollow covers more than (3/5)^2 = 0.36 of the outline (K5, first form: recognises nothing).
    lc = 1 when the object is lucent-centred (K5, second form): the centroid of E lies in a hole of the half-height set
    {x in E: J >= (b + max J)/2}: at half height the object is a closed rim around its centre."""
    from scipy import ndimage as ndi
    from skimage.morphology import reconstruction
    y0, y1, x0, x1 = int(r[B['ey0']])-1, int(r[B['ey1']])+2, int(r[B['ex0']])-1, int(r[B['ex1']])+2
    y0 = max(y0, 0); x0 = max(x0, 0); j = J[y0:y1, x0:x1].astype(np.float64); b = r[B['tbase']]
    lab, _ = ndi.label(j >= b, structure=np.ones((3, 3)))
    l = lab[int(r[B['sy']])-y0, int(r[B['sx']])-x0]
    if l == 0: return 1.0, 0.0, b, b, 0.0
    E = ndi.binary_fill_holes(lab == l)
    if E.sum() < 9: return 1.0, 0.0, b, b, 0.0
    R = reconstruction(np.where(E, j.max(), j), j, method='erosion', footprint=np.ones((3, 3)))
    d = np.where(E, R-j, 0.0); c = np.unravel_index(np.argmax(d), d.shape); D = d[c]
    if D <= 0: return 1.0, 0.0, b, b, 0.0
    p = R[c]; m = j[c]
    hl, _ = ndi.label(d >= D/2, structure=np.ones((3, 3)))
    half = E & (j >= 0.5*(b+j[E].max())); cy, cx = (int(round(t)) for t in ndi.center_of_mass(E))
    lc = float((ndi.binary_fill_holes(half) & ~half)[cy, cx])
    return float((m-b)/max(p-b, 1e-6)), float((hl == hl[c]).sum()/E.sum()), float(p), float(m), lc


def bodies(J, S, y, x, f, amax_body, lsat, an, ext=1):
    """J: octave-0 anamorphosed image, S: its grey levels, (y, x, f): the grains (pixels of J) and their octave pixel.
    Returns per grain: G* of its chain and the body holding its seed (0: none), the body table (columns MB, pixels of J),
    the owner image and the fit of the null (N, b).
    A body exists when its sharpness is significant: N exp(-(G* - G0)/b) <= 1 (at most one chain of the image as sharp
    is expected under the null fitted on the image's own chains)."""
    from scipy import ndimage as ndi
    sy, sx = seeds(J, y.astype(np.int32), x.astype(np.int32), f.astype(np.int32))
    key = sy.astype(np.int64)*J.shape[1]+sx; uk, inv = np.unique(key, return_inverse=True)
    uy = (uk//J.shape[1]).astype(np.int32); ux = (uk % J.shape[1]).astype(np.int32)
    amax_chain = int(1.5*amax_body)
    G, Hh = first_pass(J, uy, ux, amax_body, amax_chain)
    N, b = tail(G)
    gmin = G0+b*np.log(N)
    tab, owner, hold = select(J, uy, ux, G, gmin, G0, b, N/max(len(G), 1), amax_body, amax_chain, ext)
    out = np.zeros((len(tab), len(MB)))
    out[:, :NB] = tab
    g, sgi, Phi = an
    for r in out:
        y0, y1, x0, x1 = int(r[B['y0']]), int(r[B['y1']])+1, int(r[B['x0']]), int(r[B['x1']])+1
        m = owner[y0:y1, x0:x1] == r[0]; s = S[y0:y1, x0:x1]; j = J[y0:y1, x0:x1]
        base = np.interp(r[B['tlo']], Phi, g)
        r[B['S']] = (r[B['G']]-G0)/b-np.log(N)
        r[B['mass']] = float((s[m]-base).sum()); r[B['sat']] = float((s[m] >= lsat).mean())
        yy, xx = np.nonzero(m); cy, cx = yy.mean(), xx.mean()
        if len(yy) > 2:
            c = np.cov(np.vstack([yy, xx])); ev = np.linalg.eigvalsh(c+np.eye(2)/12)
            r[B['major']] = 4*np.sqrt(ev[1]); r[B['minor']] = 4*np.sqrt(ev[0])
        else: r[B['major']] = r[B['minor']] = 1.0
        r[B['e']] = r[B['h']]/max(r[B['G']], 1e-6)
    for r in out:                                # the hollow of the object (main bodies): see hollow()
        if r[B['main']] == r[0]: r[B['rim']], r[B['hole']], r[B['pass']], r[B['pit']], r[B['lc']] = hollow(J, r)
    return G[inv], hold[inv], uy[inv], ux[inv], out, owner, (N, b, float(gmin))
