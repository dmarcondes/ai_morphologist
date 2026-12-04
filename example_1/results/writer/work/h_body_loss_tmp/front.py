"""Step-by-step replica of detect.grains using only the unmodified functions of the operator directory (imported by caller)."""
import numpy as np
from scipy import ndimage as ndi


def front(a, px, detect, morpho, body):
    D = detect
    r0, r1, c0, c1 = D.field(a)
    af = a[r0:r1, c0:c1].astype(np.float32)
    m = D.breast_mask(af, px); ys, xs = np.nonzero(m)
    w = D.W_SE; q = 2**D.N_OCT
    y0, y1 = D._fit(ys.min(), ys.max()+1, af.shape[0], q); x0, x1 = D._fit(xs.min(), xs.max()+1, af.shape[1], q)
    c = af[y0:y1, x0:x1]; mm = m[y0:y1, x0:x1]
    rows = []; bmaps = []; pos = []; off = [0]; geo = None
    inter = dict(field=(r0, r1, c0, c1), crop=(y0, y1, x0, x1), fshape=af.shape, mask=m, oct=[])
    for k in range(D.N_OCT):
        f = 2**k
        J, S, (gg, sgi, Phi) = D.anamorphosis(c, mm, erode=max(4, 30//f))
        Wt = J-ndi.grey_opening(J, footprint=D.disc(w))
        W_raw = Wt.copy()
        dsk = ndi.distance_transform_edt(np.pad(mm, 1, mode='edge'))[1:-1, 1:-1]*f*px
        if k == 0:
            J0, S0, an0 = J, S, (gg, sgi, Phi)
            geo = dict(off=(r0+y0, c0+x0), q=D.GRID*px, d=dsk[D.GRID//2::D.GRID, D.GRID//2::D.GRID].astype(np.float32),
                       area=float(m.sum())*px*px)
        band = dsk < D.MARGIN_MM+w*f*px
        if y0 == 0 or D.ABS_GRID: band[:w] = True
        if x0 == 0 or D.ABS_GRID: band[:, :w] = True
        if y1 == af.shape[0] or D.ABS_GRID: band[-w:] = True
        if x1 == af.shape[1] or D.ABS_GRID: band[:, -w:] = True
        Wt[band] = 0
        if D.ATTACH: Wt[band & ndi.binary_dilation(~band, structure=np.ones((3, 3), bool))] = D.BIG
        g_all = morpho.dynamics(Wt, D.H1, D.H0)
        g = g_all[~band[g_all[:, 0].astype(np.int64), g_all[:, 1].astype(np.int64)]]
        g = g[np.argsort(-g[:, 2], kind='stable')]
        py = g[:, 0].astype(np.int64); px_ = g[:, 1].astype(np.int64); n = len(g)
        nb = int((g[:, 2] >= D.TB).sum()); Ts = []; gams = []
        for L in D.LS:
            gam = morpho.diam_open(Wt, D.H1, L) if n else None; t = g[:, 2]-gam[py, px_] if n else np.zeros(0)
            if D.CROSS and nb: t[:nb] = np.maximum(t[:nb]-D.second_fibre(gam, py[:nb], px_[:nb], g[:nb, 2]), 0)
            Ts.append(t); gams.append(gam)
        ar, ex, lk, ho, bmap = morpho.bodies(J, py[:nb], px_[:nb], g[:nb, 2].astype(np.float32), D.RB)
        pad = lambda v, fill: np.concatenate([v, np.full(n-nb, fill)])
        gray = S[py, px_]
        rows.append(np.column_stack([(py+0.5)*f-0.5+y0+r0, (px_+0.5)*f-0.5+x0+c0, np.full(n, k), g[:, 2], g[:, 3], *Ts,
                                     dsk[py, px_], gray, g[:, 2]*np.interp(gray, gg, sgi), pad(ar*f*f, 0), pad(ex*f, 0),
                                     pad(lk, 0), pad(np.where(ho >= 0, ho+off[-1], -1), -1), *[np.full(n, -1.0)]*3,
                                     *[np.zeros(n)]*4]))
        bmaps.append(bmap); pos.append((py, px_)); off.append(off[-1]+n)
        inter['oct'].append(dict(J=J, W_raw=W_raw, Wt=Wt, band=band, dsk=dsk, g_all=g_all, g=g, gams=gams, mm=mm))
        if k < D.N_OCT-1:
            c = D.down2(c); mm = D.down2(mm.astype(np.float32)) > 0.99
    out = np.concatenate(rows)
    hc = D.C['h1']
    for j in range(D.N_OCT):
        py, px_ = pos[j]
        for k in range(j+1, D.N_OCT):
            hid = bmaps[k][py >> (k-j), px_ >> (k-j)]
            out[off[j]:off[j+1], hc+k-j-1] = np.where(hid > 0, hid-1+off[k], -1)
    geo['bodies'] = np.zeros((0, len(body.MB))); geo['gfit'] = (1, 0.5, np.inf)
    oy, ox = r0+y0, c0+x0; s = np.nonzero(out[:, D.C['W']] >= D.TB)[0]
    amax_body = int(np.pi*(D.BODY_MAX_MM/2/px)**2)
    # body.bodies, step by step (same calls as body.bodies)
    yy = np.round(out[s, 0]-oy); xx = np.round(out[s, 1]-ox); ff = 2**out[s, D.C['oct']]
    sy, sx = body.seeds(J0, yy.astype(np.int32), xx.astype(np.int32), ff.astype(np.int32))
    key = sy.astype(np.int64)*J0.shape[1]+sx; uk, inv = np.unique(key, return_inverse=True)
    uy = (uk//J0.shape[1]).astype(np.int32); ux = (uk % J0.shape[1]).astype(np.int32)
    amax_chain = int(1.5*amax_body)
    G, Hh = body.first_pass(J0, uy, ux, amax_body, amax_chain)
    N, b = body.tail(G)
    gmin = body.G0+b*np.log(N)
    tab, owner, hold = body.select(J0, uy, ux, G, gmin, body.G0, b, N/max(len(G), 1), amax_body, amax_chain, D.EXTENT)
    # the official call (unmodified body.bodies), for the table and the check
    Gb, holdb, syb, sxb, tabb, ownb, fit = body.bodies(J0, S0, yy, xx, ff, amax_body, D.L_SAT, an0, D.EXTENT)
    assert np.array_equal(Gb, G[inv]) and np.array_equal(holdb, hold[inv]) and np.array_equal(ownb, owner)
    out[s, D.C['G']] = Gb; out[s, D.C['body']] = holdb; out[s, D.C['sy']] = syb+oy; out[s, D.C['sx']] = sxb+ox
    for cc in ('sy', 'cy', 'y0', 'y1', 'ey0', 'ey1'): tabb[:, body.B[cc]] += oy
    for cc in ('sx', 'cx', 'x0', 'x1', 'ex0', 'ex1'): tabb[:, body.B[cc]] += ox
    geo['bodies'] = tabb; geo['gfit'] = fit
    inter.update(J0=J0, S0=S0, an0=an0, off=(oy, ox), s=s, uy=uy, ux=ux, inv=inv, G=G, Hh=Hh, N=N, b=b, gmin=gmin,
                 owner=owner, hold=hold, amax_body=amax_body, amax_chain=amax_chain)
    return out, geo, inter
