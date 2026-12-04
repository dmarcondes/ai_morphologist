"""H4, the noise assumption of the anamorphosis: does the fine-band scale depend on the grey level only?

    python3 writer/scripts/m_noise.py <out_txt> [data_dir] [operator_dir]

Defaults: data_dir = <root>/data, operator_dir = <root>/writer/operator (the delivered operator). Reads the images and mc_mask directly.
For every image (152) and octave 0 and 1, using the operator's own functions (detect.field, breast_mask, _fit, down2,
anamorphosis) exactly as detect.grains calls them:
  S = G1*c, J = Phi(S) (the operator's J), sigma(g) the operator's interpolated level-conditional scale.
  H = S - G_sqrt3*S (= G1*c - G2*c, the operator's band), H_J = J - G_sqrt3*J. Robust scale = 1.4826 MAD.
(i)  robust scale of H_J over the operator's eroded breast; max/min of sigma(g) over the level classes (= max/min of the
     interpolated sigma, which is constant outside the class centres and linear between them).
(ii) square blocks of 5 mm x 5 mm (grid from the corner of the cropped field), all pixels inside the operator's mask at
     distance >= 2 mm to its edge, no painted pixel (mc_mask): robust scale of H and of H_J per block; per image the ratios
     q95/q05 and q75/q25 of the block scales.
(iii) pooled H_J block scales by distance of the block centre to the edge and by the tercile (within image) of the block's
     median grey level (median of S).
(iv) the 10 images with largest q95/q05 of H_J block scales (per octave), and for the worst three the position, level and
     edge distance of the deviant blocks (scale > q95 or < q05 of the image).
Deterministic; 2 worker processes."""
import sys, os, json, glob
import numpy as np
from scipy import ndimage as ndi
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
DATA = os.path.join(ROOT, 'data'); OPDIR = os.path.join(ROOT, 'writer', 'operator')
NAMES = ('CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior')
S3 = np.sqrt(3.0)
det = None


def rs(x):
    x = np.asarray(x, np.float64).ravel()
    return 1.4826*np.median(np.abs(x-np.median(x)))


def block_rs(A, s):
    """A: (nby*s, nbx*s) -> robust scale per s x s block."""
    nby, nbx = A.shape[0]//s, A.shape[1]//s
    B = A[:nby*s, :nbx*s].reshape(nby, s, nbx, s).transpose(0, 2, 1, 3).reshape(nby, nbx, s*s).astype(np.float64)
    med = np.median(B, 2, keepdims=True)
    return 1.4826*np.median(np.abs(B-med), 2)


def block_red(A, s, f):
    nby, nbx = A.shape[0]//s, A.shape[1]//s
    return f(A[:nby*s, :nbx*s].reshape(nby, s, nbx, s).transpose(0, 2, 1, 3).reshape(nby, nbx, s*s), 2)


def init(opdir):
    global det
    sys.path.insert(0, opdir)
    import detect
    det = detect


def one(job):
    w, n, data = job
    a = np.load(os.path.join(data, w, n+'.npy')); px = json.load(open(os.path.join(data, w, n+'.json')))['pixel_size_mm']
    mc = np.load(os.path.join(data, w, n+'_target.npz'))['mc_mask']
    r0, r1, c0, c1 = det.field(a)
    a = a[r0:r1, c0:c1].astype(np.float32); mc = mc[r0:r1, c0:c1]
    m = det.breast_mask(a, px); ys, xs = np.nonzero(m)
    q = 2**det.N_OCT
    y0, y1 = det._fit(ys.min(), ys.max()+1, a.shape[0], q); x0, x1 = det._fit(xs.min(), xs.max()+1, a.shape[1], q)
    c = a[y0:y1, x0:x1]; mm = m[y0:y1, x0:x1]; pm = mc[y0:y1, x0:x1]
    # chest side: the side of the field where the mask touches the column border most
    chest_left = m[:, 0].sum() >= m[:, -1].sum()
    out = dict(w=w, n=n, px=px, chest_left=bool(chest_left))
    for k in (0, 1):
        f = 2**k; er = max(4, 30//f)
        J, S, (gg, sgi, Phi) = det.anamorphosis(c, mm, erode=er)
        me = ndi.binary_erosion(mm, iterations=er)
        if me.sum() < 10000: me = mm
        H = S-ndi.gaussian_filter(S, S3); HJ = J-ndi.gaussian_filter(J, S3)
        dsk = ndi.distance_transform_edt(np.pad(mm, 1, mode='edge'))[1:-1, 1:-1]*f*px
        s = int(round(5.0/(px*f)))
        ok = block_red(dsk, s, np.min) >= 2.0
        ok &= ~block_red(pm, s, np.any)
        bH = block_rs(H, s)[ok]; bJ = block_rs(HJ, s)[ok]; lev = block_red(S, s, np.median)[ok]
        iy, ix = np.nonzero(ok); cy = (iy+0.5)*s; cx = (ix+0.5)*s
        dcen = dsk[np.minimum(cy.astype(int), dsk.shape[0]-1), np.minimum(cx.astype(int), dsk.shape[1]-1)]
        # normalised position in the breast's bounding box: u = 0 chest side .. 1 nipple side, v = 0 top .. 1 bottom
        yy, xx = np.nonzero(mm)
        u = (cx-xx.min())/(xx.max()-xx.min()+1); u = u if chest_left else 1-u
        v = (cy-yy.min())/(yy.max()-yy.min()+1)
        rng = (gg >= S[me].min()) & (gg <= S[me].max())
        out[k] = dict(sJ=rs(HJ[me]), sH=rs(H[me]), sigr=float(sgi.max()/sgi.min()),
                      sigr_in=float(sgi[rng].max()/sgi[rng].min()) if rng.any() else np.nan,
                      bH=bH.astype(np.float32), bJ=bJ.astype(np.float32), lev=lev.astype(np.float32), d=dcen.astype(np.float32),
                      u=u.astype(np.float32), v=v.astype(np.float32))
        if k == 0:
            c = det.down2(c); mm = det.down2(mm.astype(np.float32)) > 0.99
            H2, W2 = pm.shape[0]//2*2, pm.shape[1]//2*2
            pm = pm[:H2, :W2].reshape(H2//2, 2, W2//2, 2).any((1, 3))
    return out


def qs(x, p=(5, 25, 50, 75, 95)):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    return ' '.join(f'{v:7.3f}' for v in np.percentile(x, p)) if len(x) else 'n/a'


def ratio(b, hi, lo):
    return np.percentile(b, hi)/np.percentile(b, lo) if len(b) >= 10 else np.nan


def main():
    outp = sys.argv[1]; data = sys.argv[2] if len(sys.argv) > 2 else DATA; opdir = sys.argv[3] if len(sys.argv) > 3 else OPDIR
    jobs = [(os.path.basename(d), n, data) for d in sorted(glob.glob(os.path.join(data, 'w[0-9][0-9]'))) for n in NAMES
            if os.path.exists(os.path.join(d, n+'.npy'))]
    with Pool(2, initializer=init, initargs=(os.path.abspath(opdir),)) as p:
        R = p.map(one, jobs, chunksize=1)
    L = []; P = L.append
    P('H4 noise assumption: fine-band scale after the operator\'s anamorphosis (scripts/m_noise.py)')
    P(f'operator: {os.path.abspath(opdir)}')
    P(f'images: {len(R)} (all); octaves 0 and 1; H = S - G_sqrt3*S, H_J = J - G_sqrt3*J; scale = 1.4826 MAD')
    P('blocks: 5 mm x 5 mm, all pixels >= 2 mm inside the operator mask, no painted pixel; quantiles columns: q05 q25 q50 q75 q95')
    for k in (0, 1):
        P(''); P(f'===== octave {k} =====')
        P('(i) per image (quantiles over images)                        q05     q25     q50     q75     q95')
        P(f'  scale of H_J on eroded breast                         {qs([r[k]["sJ"] for r in R])}')
        P(f'  scale of H on eroded breast (grey units)              {qs([r[k]["sH"] for r in R])}')
        P(f'  max/min sigma(g) over the level classes               {qs([r[k]["sigr"] for r in R])}')
        nb = np.array([len(r[k]['bJ']) for r in R])
        P(f'  blocks per image: {qs(nb)}   (images with < 10 blocks: {(nb < 10).sum()})')
        P('(ii) per image ratios of block scales (quantiles over images)  q05     q25     q50     q75     q95')
        rr = {}
        for nm, key in (('H  (raw)', 'bH'), ('H_J (equalised)', 'bJ')):
            for hi, lo in ((95, 5), (75, 25)):
                v = np.array([ratio(r[k][key], hi, lo) for r in R]); rr[(key, hi)] = v
                P(f'  {nm:16s} q{hi}/q{lo:02d}                        {qs(v)}')
        v = rr[('bJ', 95)]/rr[('bH', 95)]
        P(f'  images where H_J q95/q05 < H q95/q05: {np.sum(v < 1)}/{np.isfinite(v).sum()}')
        # also the block scales of H_J relative to 1, within image
        bJ = np.concatenate([r[k]['bJ'] for r in R]); d = np.concatenate([r[k]['d'] for r in R])
        terc = []
        for r in R:
            lv = r[k]['lev']
            t = np.digitize(lv, np.percentile(lv, [100/3, 200/3])) if len(lv) >= 3 else np.zeros(len(lv), int)
            terc.append(t)
        terc = np.concatenate(terc)
        P(f'  pooled H_J block scales (n={len(bJ)}): {qs(bJ)}')
        P('(iii) pooled H_J block scale                n      q05     q25     q50     q75     q95')
        for lo, hi in ((2, 6), (6, 15), (15, 30), (30, 1e9)):
            s = (d >= lo) & (d < hi)
            P(f'  edge distance {lo:>2}-{"" if hi > 1e8 else hi:<3} mm   {s.sum():7d}  {qs(bJ[s])}')
        for t, nm in enumerate(('low', 'mid', 'high')):
            s = terc == t
            P(f'  level tercile {nm:4s}         {s.sum():7d}  {qs(bJ[s])}')
        bH = np.concatenate([r[k]['bH'] for r in R])
        # rank correlation of block scale with level within images (median over images)
        from scipy.stats import spearmanr
        cl = [spearmanr(r[k]['lev'], r[k]['bJ'])[0] for r in R if len(r[k]['bJ']) >= 10]
        cd = [spearmanr(r[k]['d'], r[k]['bJ'])[0] for r in R if len(r[k]['bJ']) >= 10]
        cu = [spearmanr(r[k]['u'], r[k]['bJ'])[0] for r in R if len(r[k]['bJ']) >= 10]
        P(f'  within-image Spearman of H_J block scale with level: {qs(cl)}')
        P(f'  within-image Spearman with edge distance:          {qs(cd)}')
        P(f'  within-image Spearman with u (0 chest .. 1 nipple):  {qs(cu)}')
        P(f'(iv) 10 images with largest q95/q05 of H_J block scales (octave {k})')
        P('  image             px     nblk  H q95/q05  HJ q95/q05  HJ q75/q25  sigma max/min  sJ(eroded)')
        o = np.argsort(-np.nan_to_num(rr[('bJ', 95)], nan=-1))
        for i in o[:10]:
            r = R[i]
            P(f'  {r["w"]} {r["n"]:11s} {r["px"]:.4f} {len(r[k]["bJ"]):5d}  {rr[("bH", 95)][i]:8.2f}  {rr[("bJ", 95)][i]:9.2f}  '
              f'{rr[("bJ", 75)][i]:9.2f}  {r[k]["sigr"]:12.2f}  {r[k]["sJ"]:9.3f}')
        P('  worst three: deviant blocks (H_J scale > q95 = "hi" or < q05 = "lo" of the image) vs all blocks of the image.')
        P('  u = position 0 chest side .. 1 nipple side; v = 0 top .. 1 bottom (bounding box of the breast); d = edge distance mm;')
        P('  lev = within-image tercile of block median level (0 low, 1 mid, 2 high); scale = median H_J block scale of the set')
        for i in o[:3]:
            r = R[i]; b = r[k]; bj = b['bJ']; q05, q95 = np.percentile(bj, [5, 95])
            lv = b['lev']; t = np.digitize(lv, np.percentile(lv, [100/3, 200/3]))
            P(f'  {r["w"]} {r["n"]} (chest {"left" if r["chest_left"] else "right"}):')
            for nm, s in (('all', np.ones(len(bj), bool)), ('hi', bj > q95), ('lo', bj < q05)):
                P(f'    {nm:3s} n={s.sum():4d} scale {np.median(bj[s]):6.2f}  u med {np.median(b["u"][s]):.2f}  v med {np.median(b["v"][s]):.2f}  '
                  f'd med {np.median(b["d"][s]):5.1f} mm  (d<6: {np.mean(b["d"][s] < 6):.2f})  '
                  f'lev terciles {np.mean(t[s] == 0):.2f}/{np.mean(t[s] == 1):.2f}/{np.mean(t[s] == 2):.2f}  '
                  f'chest-top corner (u<1/3,v<1/2): {np.mean((b["u"][s] < 1/3) & (b["v"][s] < 0.5)):.2f}')
    open(outp, 'w').write('\n'.join(L)+'\n')
    print('\n'.join(L))


if __name__ == '__main__':
    main()
