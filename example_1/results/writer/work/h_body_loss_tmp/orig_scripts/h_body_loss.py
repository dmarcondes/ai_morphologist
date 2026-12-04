"""H1, body loss: for five painted calcifications that get no object in the delivered operator, follow the operator's own
front end step by step on the image and print, at the place, the numbers of every step (field and pyramid crop, breast mask,
excluded band, thin top-hat W per octave, grains with W, dynamics, T_L, seeds, the chain of each seed with its rings, G*, the
image's null N, b, gmin and S_G, the bodies and their extents, the object conditions of particles.objects).

    python3 h_body_loss.py <operator_dir> <data_dir> <runs_dir> <out_txt>
    e.g. python3 writer/scripts/h_body_loss.py writer/work/variants/lab data writer/work/runs/lab writer/work/h_body_loss.txt

How. detect.grains is one function; its body is replayed here line by line with the operator's own functions (field,
breast_mask, _fit, anamorphosis, disc, morpho.dynamics, morpho.diam_open, second_fibre, morpho.bodies, body.seeds,
body.first_pass, body.tail, body.select, and the unmodified body.bodies), keeping the intermediate maps. Checks printed:
the replayed grain table equals detect.grains(a, px) (unmodified) and particles.objects of it equals the object table of the
saved run (<runs_dir>/<woman>/internals.pkl). Nothing of the operator is modified; numba's cache is redirected next to the
output. Deterministic (no randomness)."""
import os, sys, json, pickle

OUT = os.path.abspath(sys.argv[4]) if len(sys.argv) > 4 else None
if OUT:
    os.environ['NUMBA_CACHE_DIR'] = os.path.join(os.path.dirname(OUT), 'h_body_loss_tmp', 'numba_cache')
sys.dont_write_bytecode = True
import numpy as np
from scipy import ndimage as ndi

CASES = [('w19', 'CC_recent', 992, 3320), ('w03', 'MLO_prior', 1968, 958), ('w26', 'MLO_prior', 1871, 1766),
         ('w35', 'CC_prior', 2584, 3199), ('w35', 'MLO_prior', 3483, 3043)]
R = 20.0            # px: "an object within about 20 px of the place"
K8 = np.ones((3, 3), bool)


def front(a, px, D, morpho, body):
    """detect.grains replayed (same statements), keeping the intermediate maps."""
    r0, r1, c0, c1 = D.field(a)
    af = a[r0:r1, c0:c1].astype(np.float32)
    m = D.breast_mask(af, px); ys, xs = np.nonzero(m)
    w = D.W_SE; q = 2**D.N_OCT
    y0, y1 = D._fit(ys.min(), ys.max()+1, af.shape[0], q); x0, x1 = D._fit(xs.min(), xs.max()+1, af.shape[1], q)
    c = af[y0:y1, x0:x1]; mm = m[y0:y1, x0:x1]
    rows = []; bmaps = []; pos = []; off = [0]; geo = None
    I = dict(field=(r0, r1, c0, c1), crop=(y0, y1, x0, x1), fshape=af.shape, mask=m, oct=[])
    for k in range(D.N_OCT):
        f = 2**k
        J, S, (gg, sgi, Phi) = D.anamorphosis(c, mm, erode=max(4, 30//f))
        Wt = J-ndi.grey_opening(J, footprint=D.disc(w)); W_raw = Wt.copy()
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
        if D.ATTACH: Wt[band & ndi.binary_dilation(~band, structure=K8)] = D.BIG
        g = morpho.dynamics(Wt, D.H1, D.H0)
        g = g[~band[g[:, 0].astype(np.int64), g[:, 1].astype(np.int64)]]
        g = g[np.argsort(-g[:, 2], kind='stable')]
        py = g[:, 0].astype(np.int64); px_ = g[:, 1].astype(np.int64); n = len(g)
        nb = int((g[:, 2] >= D.TB).sum()); Ts = []
        for L in D.LS:
            gam = morpho.diam_open(Wt, D.H1, L) if n else None; t = g[:, 2]-gam[py, px_] if n else np.zeros(0)
            if D.CROSS and nb: t[:nb] = np.maximum(t[:nb]-D.second_fibre(gam, py[:nb], px_[:nb], g[:nb, 2]), 0)
            Ts.append(t)
        ar, ex, lk, ho, bmap = morpho.bodies(J, py[:nb], px_[:nb], g[:nb, 2].astype(np.float32), D.RB)
        pad = lambda v, fill: np.concatenate([v, np.full(n-nb, fill)])
        gray = S[py, px_]
        rows.append(np.column_stack([(py+0.5)*f-0.5+y0+r0, (px_+0.5)*f-0.5+x0+c0, np.full(n, k), g[:, 2], g[:, 3], *Ts,
                                     dsk[py, px_], gray, g[:, 2]*np.interp(gray, gg, sgi), pad(ar*f*f, 0), pad(ex*f, 0),
                                     pad(lk, 0), pad(np.where(ho >= 0, ho+off[-1], -1), -1), *[np.full(n, -1.0)]*3,
                                     *[np.zeros(n)]*4]))
        bmaps.append(bmap); pos.append((py, px_)); off.append(off[-1]+n)
        I['oct'].append(dict(W_raw=W_raw, Wt=Wt, band=band, dsk=dsk, mm=mm))
        if k < D.N_OCT-1:
            c = D.down2(c); mm = D.down2(mm.astype(np.float32)) > 0.99
    out = np.concatenate(rows)
    hc = D.C['h1']
    for j in range(D.N_OCT):
        py, px_ = pos[j]
        for k in range(j+1, D.N_OCT):
            hid = bmaps[k][py >> (k-j), px_ >> (k-j)]
            out[off[j]:off[j+1], hc+k-j-1] = np.where(hid > 0, hid-1+off[k], -1)
    oy, ox = r0+y0, c0+x0; s = np.nonzero(out[:, D.C['W']] >= D.TB)[0]
    amax_body = int(np.pi*(D.BODY_MAX_MM/2/px)**2); amax_chain = int(1.5*amax_body)
    yy = np.round(out[s, 0]-oy); xx = np.round(out[s, 1]-ox); ff = 2**out[s, D.C['oct']]
    # body.bodies step by step (same calls) ...
    sy, sx = body.seeds(J0, yy.astype(np.int32), xx.astype(np.int32), ff.astype(np.int32))
    key = sy.astype(np.int64)*J0.shape[1]+sx; uk, inv = np.unique(key, return_inverse=True)
    uy = (uk//J0.shape[1]).astype(np.int32); ux = (uk % J0.shape[1]).astype(np.int32)
    G, Hh = body.first_pass(J0, uy, ux, amax_body, amax_chain)
    N, b = body.tail(G); gmin = body.G0+b*np.log(N)
    tab, owner, hold = body.select(J0, uy, ux, G, gmin, body.G0, b, N/max(len(G), 1), amax_body, amax_chain, D.EXTENT)
    # ... and the unmodified body.bodies, which must agree
    Gb, holdb, syb, sxb, tabb, ownb, fit = body.bodies(J0, S0, yy, xx, ff, amax_body, D.L_SAT, an0, D.EXTENT)
    assert np.array_equal(Gb, G[inv]) and np.array_equal(holdb, hold[inv]) and np.array_equal(ownb, owner)
    out[s, D.C['G']] = Gb; out[s, D.C['body']] = holdb; out[s, D.C['sy']] = syb+oy; out[s, D.C['sx']] = sxb+ox
    for cc in ('sy', 'cy', 'y0', 'y1', 'ey0', 'ey1'): tabb[:, body.B[cc]] += oy
    for cc in ('sx', 'cx', 'x0', 'x1', 'ex0', 'ex1'): tabb[:, body.B[cc]] += ox
    geo['bodies'] = tabb; geo['gfit'] = fit
    I.update(J0=J0, S0=S0, an0=an0, off=(oy, ox), owner=owner, amax_body=amax_body, amax_chain=amax_chain)
    return out, geo, I


def seed_chain(body, J, sy, sx, amax_body, amax_chain):
    """the chain of one seed as body.first_pass computes it (body.chain, body.rings, body.sharpest)."""
    H, Wd = J.shape; stamp = np.zeros((H, Wd), np.int32)
    oy = np.empty(amax_chain, np.int32); ox = np.empty(amax_chain, np.int32); ov = np.empty(amax_chain, np.float32)
    ol = np.empty(amax_chain, np.int32); hv = np.empty(8*amax_chain+64, np.float32); hi = np.empty(8*amax_chain+64, np.int64)
    m = body.chain(J, sy, sx, amax_chain, stamp, 1, oy, ox, ov, ol, hv, hi)
    ra = np.empty(600, np.int64); rt = np.empty(600, np.float32); rl = np.empty(600, np.int64); rg = np.empty(600, np.float32)
    mr = body.rings(ov, ol, m, ra, rt, rl, rg)
    j, ja, jb, gs, h = body.sharpest(ra, rt, rg, mr, amax_body)
    return dict(m=m, oy=oy[:m], ox=ox[:m], ov=ov[:m], ra=ra[:mr], rt=rt[:mr], rl=rl[:mr], rg=rg[:mr-1], j=j, ja=ja, jb=jb, G=gs, h=h)


def main():
    opdir, ddir, rdir = (os.path.abspath(p) for p in sys.argv[1:4])
    sys.path.insert(0, opdir)
    import detect, morpho, body, particles
    C = detect.C; B = body.B
    lines = []
    P = lambda *s: (lines.append(' '.join(str(x) for x in s)), print(*s))
    P('# h_body_loss: five painted calcifications without an object; operator', opdir)
    for w, n, Y, X in CASES:
        a = np.load(os.path.join(ddir, w, n+'.npy')); px = json.load(open(os.path.join(ddir, w, n+'.json')))['pixel_size_mm']
        tg = np.load(os.path.join(ddir, w, n+'_target.npz'))
        out, geo, I = front(a, px, detect, morpho, body)
        ref, georef = detect.grains(a, px=px)                                   # unmodified
        o, S, ib = particles.objects(out, geo)
        z = pickle.load(open(os.path.join(rdir, w, 'internals.pkl'), 'rb'))[n]
        P(f'\n## {w} {n} place (y,x)=({Y},{X}) px={px}')
        P('check: replayed grain table == detect.grains:', ref.shape == out.shape and np.allclose(ref, out),
          '| objects == saved run:', o.shape == z['o'].shape and np.allclose(o, z['o']) and np.allclose(S, z['S']))
        r0, r1, c0, c1 = I['field']; y0, y1, x0, x1 = I['crop']; oy, ox = I['off']; Hc, Wc = y1-y0, x1-x0
        P(f'field rows {r0}..{r1-1} cols {c0}..{c1-1} (array {a.shape}); pyramid crop rows {oy}..{oy+Hc-1} cols {ox}..{ox+Wc-1}')
        P(f'distance (px) to field border: top {Y-r0:.0f} bottom {r1-1-Y:.0f} left {X-c0:.0f} right {c1-1-X:.0f};'
          f' to crop border: top {Y-oy:.0f} bottom {oy+Hc-1-Y:.0f} left {X-ox:.0f} right {ox+Wc-1-X:.0f}')
        yi, xi = int(round(Y)), int(round(X)); yc, xc = yi-oy, xi-ox
        inside = 0 <= yc < Hc and 0 <= xc < Wc
        P(f'breast mask at place: {bool(I["mask"][yi-r0, xi-c0])}; distance to breast edge (oct 0 map): '
          f'{I["oct"][0]["dsk"][min(max(yc,0),Hc-1), min(max(xc,0),Wc-1)]:.2f} mm')
        lab, _ = ndi.label(tg['mc_mask'], structure=K8); l = lab[yi, xi]; Pm = lab == l
        py_, px_ = np.nonzero(Pm)
        P(f'painted component: {len(py_)} px = {len(py_)*px*px:.3f} mm2, rows {py_.min()}..{py_.max()} cols {px_.min()}..{px_.max()}')
        Pc = Pm[oy:oy+Hc, ox:ox+Wc]
        P(f'  pixels of it inside the pyramid crop: {int(Pc.sum())}; inside the crop and outside the oct-0 band: '
          f'{int((Pc & ~I["oct"][0]["band"]).sum())}')
        # per octave: the band and the thin top-hat on the painted component
        for k, ok in enumerate(I['oct']):
            f = 2**k; H, Wd = ok['Wt'].shape
            Pk = np.zeros((H, Wd), bool); qy, qx = (py_-oy)//f, (px_-ox)//f; v = (qy >= 0) & (qy < H) & (qx >= 0) & (qx < Wd)
            Pk[qy[v], qx[v]] = True
            if not Pk.any(): P(f'  oct {k}: painted component outside the crop'); continue
            wr = ok['W_raw'][Pk].max(); wt = ok['Wt'][Pk & ~ok['band']].max() if (Pk & ~ok['band']).any() else np.nan
            P(f'  oct {k}: painted pixels in band {ok["band"][Pk].mean():.2f}; W before band max {wr:.2f}; W outside band max {wt:.2f}')
        # grains near
        S_all, fits = particles.score(out)
        N, b, gmin = geo['gfit']
        P(f'sharpness null of the image: N={N} chains with G*>=G0={body.G0}, b={b:.3f}, gmin=G0+b lnN={gmin:.3f}; '
          f'area cap amax_body={I["amax_body"]} px={I["amax_body"]*px*px:.2f} mm2, chain cap {I["amax_chain"]} px')
        dd = np.hypot(out[:, 0]-Y, out[:, 1]-X); near = np.nonzero(dd <= R)[0]
        P(f'grains within {R:.0f} px: {len(near)}  (columns: dist oct W dyn T8 T15 T30 dskin_mm S_thin G* S_G body seed in_paint)')
        for i in near[np.argsort(dd[near])]:
            r = out[i]; SG = (r[C['G']]-body.G0)/b-np.log(N) if r[C['W']] >= detect.TB else np.nan
            inp = bool(Pm[int(round(r[0])), int(round(r[1]))])
            P(f'  {dd[i]:5.1f} oct{int(r[2])} W {r[3]:6.2f} dyn {r[4]:6.2f} T {r[5]:5.2f} {r[6]:5.2f} {r[7]:5.2f} dskin {r[8]:6.2f} '
              f'S {S_all[i]:6.2f} G* {r[C["G"]]:5.2f} S_G {SG:6.2f} body {int(r[C["body"]])} seed ({r[C["sy"]]:.0f},{r[C["sx"]]:.0f}) {inp}')
        # chains of the seeds of the grains W >= TB near the place
        cand = near[out[near, C['W']] >= detect.TB]
        seeds = sorted({(int(out[i, C['sy']]), int(out[i, C['sx']])) for i in cand})
        Pl = Pm[oy:oy+Hc, ox:ox+Wc]; Pd = ndi.binary_dilation(Pl, structure=K8, iterations=2)
        for (sy, sx) in seeds:
            ch = seed_chain(body, I['J0'], sy-oy, sx-ox, I['amax_body'], I['amax_chain'])
            inP = Pl[ch['oy'], ch['ox']]; inD = Pd[ch['oy'], ch['ox']]; ra = ch['ra']; j = ch['j']
            first_out = int(np.argmin(inD)) if not inD.all() else ch['m']
            tend = float(ch['ov'][-1])
            comp, _ = ndi.label(I['J0'] >= tend, structure=K8); ca = int((comp == comp[sy-oy, sx-ox]).sum())
            P(f'  seed ({sy},{sx}) J={I["J0"][sy-oy, sx-ox]:.2f} in paint {bool(Pl[sy-oy, sx-ox])}: chain {ch["m"]} px '
              f'(cap reached {ch["m"] >= I["amax_chain"]}); G*={ch["G"]:.3f} at ring {j} (area {ra[j]}-{ra[j+1]} px = '
              f'{ra[j]*px*px:.2f}-{ra[j+1]*px*px:.2f} mm2), edge rings {ch["ja"]}-{ch["jb"]}, h={ch["h"]:.2f}, e=h/G*={ch["h"]/max(ch["G"],1e-6):.2f} px; '
              f'S_G=(G*-G0)/b-lnN={(ch["G"]-body.G0)/b-np.log(N):.2f}; paint covered at G* ring {inP[:ra[j+1]].sum()/Pl.sum():.2f}')
            P(f'     chain leaves the painted set (+2 px) after {first_out} px, at level {ch["ov"][max(first_out-1,0)]:.2f}, paint covered '
              f'{inP[:first_out].sum()/Pl.sum():.2f}; level at the end of the chain {tend:.2f}, paint covered then {inP.sum()/Pl.sum():.2f}; '
              f'component of {{J >= {tend:.2f}}} holding the seed: {ca} px')
            P('     rings (A, t, G): ' + ' '.join(f'({ra[q]},{ch["rt"][q]:.1f},{ch["rg"][q]:.2f})' for q in range(len(ch['rg'])) if ra[q] <= 2.5*Pl.sum()))
        # the edge of the painted set in J
        J = I['J0']; gy, gx = np.gradient(J.astype(np.float64)); gm = np.hypot(gy, gx)
        bd = Pl & ~ndi.binary_erosion(Pl); ring = ndi.binary_dilation(Pl, iterations=6) & ~ndi.binary_dilation(Pl, iterations=3)
        if Pl.any() and bd.any():
            P(f'J on the painted set: median {np.median(J[Pl]):.2f} max {J[Pl].max():.2f}; ring 3-6 px outside median {np.median(J[ring]):.2f}; '
              f'|grad J| on its inner boundary median {np.median(gm[bd]):.2f} max {gm[bd].max():.2f}; grey median in {np.median(I["S0"][Pl]):.0f} out {np.median(I["S0"][ring]):.0f}')
        T = geo['bodies']
        if len(T):
            e = T[:, B['h']]/np.maximum(T[:, B['G']], 1e-6)
            P(f'accepted bodies of the image: {len(T)}; median G* {np.median(T[:, B["G"]]):.2f}, h {np.median(T[:, B["h"]]):.2f}, e {np.median(e):.2f} px')
            for t in T:
                if t[B['ey0']]-R <= Y <= t[B['ey1']]+R and t[B['ex0']]-R <= X <= t[B['ex1']]+R:
                    P('  body near: ' + ', '.join(f'{c}={t[B[c]]:.2f}' for c in ('id', 'sy', 'sx', 'G', 'S', 'A', 'main', 'Ae', 'ey0', 'ey1', 'ex0', 'ex1')))
            if inside: P(f'  owner (body id) at the place: {int(I["owner"][yc, xc])}')
        # object conditions (particles.objects, line "m = cand & (bid == 0) & (S >= SMIN) & resolved")
        So = np.where(out[:, C['oct']] <= 1, S_all, -np.inf)
        P('particles.objects conditions for the grains within 20 px with W >= TB: oct<=1 (else S=-inf), body==0, S>=SMIN, dyn>=W/2')
        for i in cand:
            r = out[i]
            P(f'  grain oct{int(r[2])} W {r[3]:.2f}: oct<=1 {r[2] <= 1}, body==0 {r[C["body"]] == 0}, S={So[i]:.2f}>=SMIN={particles.SMIN} {So[i] >= particles.SMIN}, '
              f'dyn {r[4]:.2f}>=W/2 {r[4] >= r[3]/2} -> row {bool(r[2] <= 1 and r[C["body"]] == 0 and So[i] >= particles.SMIN and r[4] >= r[3]/2)}')
        do = np.hypot(o[:, 0]-Y, o[:, 1]-X); k = int(np.argmin(do))
        lk = lab[int(round(o[k, 0])), int(round(o[k, 1]))]
        P(f'objects within {R:.0f} px: {int((do <= R).sum())}; nearest object at {do[k]:.1f} px ({o[k,0]:.0f},{o[k,1]:.0f}) oct{int(o[k,2])} S {S[k]:.2f} '
          f'ib {ib[k]}; it lies in painted component {lk} (target component {l}); distance of target component to it '
          f'{np.hypot(py_-o[k,0], px_-o[k,1]).min():.1f} px')
    if OUT:
        open(OUT, 'w').write('\n'.join(lines)+'\n')


if __name__ == '__main__':
    main()
