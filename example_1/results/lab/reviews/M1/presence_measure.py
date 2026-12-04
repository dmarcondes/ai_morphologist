# Reviewer M, round 1. presence_measure.py : image-level "presence" of each recent group in the prior image of the same view.
# Per (woman, view) with recent groups (base.json): recent groups + members as in time_prep.py (operator.analyse on the grain cache);
# prior image: thin top-hat W_o of detect.grains recomputed from the raw image (same calls, same order), checked against the cached
# grain table; D_o = disc dilation (radius rho mm) of W_o sampled on a 0.28 mm grid; M(x), F, t*, member ratios, placement null.
# -> /tmp/reviewM/presence/res_<w>_<view>.pkl.  Usage: presence_measure.py [--procs 2] [w_view ...]
import sys, os, json, pickle
import numpy as np
from multiprocessing import Pool
from scipy import ndimage as ndi
OP = '/tmp/reviewM/op'; sys.path.append(OP)          # appended: op/operator.py must not shadow the stdlib module
LAB = '/lab'; CACHE = '/tmp/reviewM/cache'; OUT = '/tmp/reviewM/presence'
H = 0.28           # mm, common grid pitch
TOL = 15.0         # mm, search radius of the shift
RHOS = (1.0, 2.0)  # mm, dilation radii (F, F2)
ZONE = 6.0         # mm inside the breast edge for the null discs
EXCL = 30.0        # mm, null discs whose centre is within EXCL of c are excluded


def load_operator():
    import importlib.util
    spec = importlib.util.spec_from_file_location('op_m', os.path.join(OP, 'operator.py'))
    op = importlib.util.module_from_spec(spec); spec.loader.exec_module(op); return op


def wmaps(a, px):
    """the thin top-hats Wt of detect.grains (after its skin-band / border zeroing), per octave, with the geometry."""
    import detect as D
    r0, r1, c0, c1 = D.field(a)
    a = a[r0:r1, c0:c1].astype(np.float32)
    m = D.breast_mask(a); ys, xs = np.nonzero(m)
    w = D.W_SE; q = 2**D.N_OCT
    y0, y1 = D._fit(ys.min(), ys.max()+1, a.shape[0], q); x0, x1 = D._fit(xs.min(), xs.max()+1, a.shape[1], q)
    c = a[y0:y1, x0:x1]; mm = m[y0:y1, x0:x1]
    Ws = []; dsk0 = None; mm0 = mm.copy()
    for k in range(D.N_OCT):
        f = 2**k
        J, S, _ = D.anamorphosis(c, mm, erode=max(4, 30//f))
        Wt = J-ndi.grey_opening(J, footprint=D.disc(w))
        dsk = ndi.distance_transform_edt(np.pad(mm, 1, mode='edge'))[1:-1, 1:-1]*f*px
        if k == 0: dsk0 = dsk.astype(np.float32)
        Wt[dsk < D.MARGIN_MM+w*f*px] = 0
        if y0 == 0: Wt[:w] = 0
        if x0 == 0: Wt[:, :w] = 0
        if y1 == a.shape[0]: Wt[-w:] = 0
        if x1 == a.shape[1]: Wt[:, -w:] = 0
        Ws.append(Wt.astype(np.float32))
        if k < D.N_OCT-1:
            c = D.down2(c); mm = D.down2(mm.astype(np.float32)) > 0.99
    return Ws, (r0+y0, c0+x0), mm0, dsk0


def wcheck(Ws, Y0, X0, o):
    """|Wt - table W| at the grain positions of the table."""
    from detect import C
    err = []
    for k in range(len(Ws)):
        s = o[:, C['oct']] == k; f = 2**k
        py = (o[s, 0]-Y0+0.5)/f-0.5; px_ = (o[s, 1]-X0+0.5)/f-0.5
        iy = np.round(py).astype(int); ix = np.round(px_).astype(int)
        assert np.allclose(py, iy) and np.allclose(px_, ix)
        err.append(np.abs(Ws[k][iy, ix]-o[s, C['W']]))
    e = np.concatenate(err)
    return dict(n=len(e), max=float(e.max()), med=float(np.median(e)), n_gt_1e3=int((e > 1e-3).sum()), wmax=float(o[:, 3].max()))


def dilate_disc(W, r):
    """grey dilation of W (>= 0) by the disc of radius r pixels (exact: union of row segments)."""
    R = int(np.floor(r)); out = np.zeros_like(W)
    for dy in range(-R, R+1):
        h = int(np.floor(np.sqrt(max(r*r-dy*dy, 0.0))+1e-9))
        row = ndi.maximum_filter1d(W, 2*h+1, axis=1, mode='constant', cval=0.0)
        if dy >= 0: out[:W.shape[0]-dy] = np.maximum(out[:W.shape[0]-dy], row[dy:])
        else: out[-dy:] = np.maximum(out[-dy:], row[:dy])
    return out


def grid_maps(Ws, Y0, X0, mm0, dsk0, px, shape):
    """D_o on the H-mm grid of the prior image (node (g, h) = image mm ((g)*H, (h)*H), pixel centre of row r at (r+0.5)*px),
    for each rho; breast mask and distance to edge on the grid."""
    ny = int(np.ceil(shape[0]*px/H))+1; nx = int(np.ceil(shape[1]*px/H))+1
    gy, gx = np.meshgrid(np.arange(ny)*H, np.arange(nx)*H, indexing='ij')
    r = gy/px-0.5; cc = gx/px-0.5                                    # full-image pixel coordinates of the nodes
    iy0 = np.round(r-Y0).astype(int); ix0 = np.round(cc-X0).astype(int)
    ok = (iy0 >= 0) & (iy0 < mm0.shape[0]) & (ix0 >= 0) & (ix0 < mm0.shape[1])
    breast = np.zeros((ny, nx), bool); breast[ok] = mm0[iy0[ok], ix0[ok]]
    dist = np.zeros((ny, nx), np.float32); dist[ok] = dsk0[iy0[ok], ix0[ok]]; dist[~breast] = 0
    Dm = {}
    for rho in RHOS:
        L = []
        for k, W in enumerate(Ws):
            f = 2**k
            Dk = dilate_disc(np.maximum(W, 0), rho/(f*px))
            py = (r-Y0+0.5)/f-0.5; pxx = (cc-X0+0.5)/f-0.5
            g = ndi.map_coordinates(Dk, [py.ravel(), pxx.ravel()], order=1, mode='constant', cval=0.0).reshape(ny, nx)
            g[~breast] = 0; L.append(np.maximum(g, 0).astype(np.float32))
        Dm[rho] = L
    return Dm, breast, dist


def sample(G, Y, X):
    """bilinear value of a grid map at image-mm points (0 outside)."""
    return ndi.map_coordinates(G, [np.asarray(Y)/H, np.asarray(X)/H], order=1, mode='constant', cval=0.0)


def Mmap(Dl, X, q, W, oc):
    """M at points X (n, 2) mm: sum_i min(W_i, D_{o_i}(X + q_i)) / sum W_i; also the per-member D (n, k)."""
    Dv = np.stack([sample(Dl[int(oc[i])], X[:, 0]+q[i, 0], X[:, 1]+q[i, 1]) for i in range(len(W))], 1)
    return np.minimum(Dv, W[None, :]).sum(1)/W.sum(), Dv


TL = np.array([(a*H, b*H) for a in range(-int(TOL/H)-1, int(TOL/H)+2) for b in range(-int(TOL/H)-1, int(TOL/H)+2)
               if np.hypot(a*H, b*H) <= TOL+1e-9])


def best(Dl, cen, q, W, oc):
    X = cen[None, :]+TL; M, Dv = Mmap(Dl, X, q, W, oc)
    mx = M.max(); cand = np.nonzero(M >= mx-1e-9)[0]; i = cand[np.argmin(np.hypot(*TL[cand].T))]
    return float(mx), TL[i], Dv[i]


def lattice(breast_dist, cen, pitch, shape_mm):
    pts = []
    dy = pitch*np.sqrt(3)/2
    for j in range(int(shape_mm[0]/dy)+2):
        for i in range(int(shape_mm[1]/pitch)+2):
            p = np.array([j*dy, i*pitch+(j % 2)*pitch/2])
            gi, gj = int(round(p[0]/H)), int(round(p[1]/H))
            if 0 <= gi < breast_dist.shape[0] and 0 <= gj < breast_dist.shape[1] and breast_dist[gi, gj] >= ZONE and np.hypot(*(p-cen)) > EXCL:
                pts.append(p)
    return np.array(pts).reshape(-1, 2)


def job(wv):
    w, v = wv
    op = load_operator()
    import particles, temporal
    from detect import C
    rc = pickle.load(open(f'{CACHE}/{w}_{v}_recent.pkl', 'rb')); pc = pickle.load(open(f'{CACHE}/{w}_{v}_prior.pkl', 'rb'))
    pxr, pxp = rc['px'], pc['px']
    # recent groups and members (as time_prep.py)
    o = rc['o']; op.grains = lambda a, px=0.07, _c=rc: (_c['o'], _c['geo'])
    an = op.analyse(None, pxr)
    tg = np.load(f'{LAB}/data/{w}/{v}_recent_target.npz')['region_mask'] > 0
    lab, n = ndi.label(tg); dts = [ndi.distance_transform_edt(lab != kk)*pxr for kk in range(1, n+1)]
    # prior image
    a = np.load(f'{LAB}/data/{w}/{v}_prior.npy')
    Ws, (Y0, X0), mm0, dsk0 = wmaps(a, pxp)
    chk = wcheck(Ws, Y0, X0, pc['o'])
    Dm, breast, dist = grid_maps(Ws, Y0, X0, mm0, dsk0, pxp, a.shape); del Ws
    nip_p, side_p = temporal.nipple(pc['geo']['d'] > 0, pc['geo']['q']); offp = np.array(pc['geo']['off'], float)*pxp
    shape_mm = (a.shape[0]*pxp, a.shape[1]*pxp)
    zone_nodes = np.argwhere(dist >= ZONE)*H
    groups = []
    for g in an['regions']:
        mem = np.asarray(g['mem']); yx = o[mem][:, :2]; W = o[mem, C['W']].astype(float); oc = o[mem, C['oct']]; S = an['S'][mem]
        Pf = temporal.points(rc['geo'], pxr, yx)                                  # recent nipple frame (mm)
        Ppr = Pf*np.array([1.0, side_p])+nip_p+offp                                # -> prior image mm (pixel centre (r+0.5)*px)
        cen = Ppr.mean(0); qv = Ppr-cen
        rec = dict(cy=g['cy'], cx=g['cx'], score=g['score'], k=len(mem), yx=yx, W=W, oc=oc, S=S, c=cen, q=qv,
                   dT=min([float(dt[int(round(g['cy'])), int(round(g['cx']))]) for dt in dts], default=np.inf))
        for rho in RHOS:
            Dl = Dm[rho]
            F, t, Dv = best(Dl, cen, qv, W, oc)
            pitch = 30.0; L = lattice(dist, cen, pitch, shape_mm)
            if len(L) < 10: pitch = 20.0; L = lattice(dist, cen, pitch, shape_mm)
            Fn = np.array([best(Dl, p, qv, W, oc)[0] for p in L])
            pval = (1+int((Fn >= F-1e-12).sum()))/(1+len(Fn))
            Mz, _ = Mmap(Dl, zone_nodes, qv, W, oc); iz = int(np.argmax(Mz))
            rec[rho] = dict(F=F, t=t, ratio=np.minimum(1.0, Dv/W), D=Dv, Fnull=Fn, centres=L, pitch=pitch, p=pval,
                            Fzone=float(Mz[iz]), xzone=zone_nodes[iz], dzone=float(np.hypot(*(zone_nodes[iz]-cen))))
        groups.append(rec)
    res = dict(w=w, v=v, pxr=pxr, pxp=pxp, wcheck=chk, groups=groups, side_p=side_p, nip_p=nip_p, offp=offp)
    pickle.dump(res, open(f'{OUT}/res_{w}_{v}.pkl', 'wb'))
    return f"{w} {v} groups {len(groups)} Wcheck n {chk['n']} max|dW| {chk['max']:.2e}"


if __name__ == '__main__':
    procs = int(sys.argv[sys.argv.index('--procs')+1]) if '--procs' in sys.argv else 2
    os.makedirs(OUT, exist_ok=True)
    base = json.load(open('/tmp/reviewM/out/base.json'))['women']
    args = [x for x in sys.argv[1:] if '_' in x]
    todo = [tuple(x.split('_')) for x in args] if args else [(w, v) for w in sorted(base) for v in ('CC', 'MLO') if base[w][v+'_recent']['groups']]
    todo = [t for t in todo if args or not os.path.exists(f'{OUT}/res_{t[0]}_{t[1]}.pkl')]
    if procs == 1:
        for t in todo: print(job(t), flush=True)
    else:
        with Pool(procs) as p:
            for s in p.imap_unordered(job, todo): print(s, flush=True)
