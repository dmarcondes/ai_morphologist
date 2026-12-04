"""Reviewer P round 2: construct thin bright lines / paired walls / continuation on full images and
measure every unit of /tmp/p2/vessel/units.json.  Usage: python reviews/P2_vessel_run.py SHARD NSHARD
Writes /tmp/p2/vessel/rows/<w>_<im>.json and sparse maps /tmp/p2/vessel/maps/<w>_<im>.npz"""
import sys, os, json, time, warnings
warnings.filterwarnings('ignore')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from skimage import morphology as morph
import P2_vessel_lib as V

OUT = '/tmp/p2/vessel'
VAR = os.environ.get('P2V', '')   # sensitivity variants (recent images only)
if VAR == 'B': V.P.update(k_sigma=3.5, bridge_mm=1.0)            # stricter set, shorter bridges
if VAR == 'C': V.P.update(k_sigma=3.5, bridge_mm=0.0, gap_px=7)  # plain robust path opening, gap 0.5 mm, no bridges
UNITS = f'{OUT}/units.json'
if VAR: OUT = f'{OUT}/var_{VAR}'
os.makedirs(f'{OUT}/rows', exist_ok=True); os.makedirs(f'{OUT}/maps', exist_ok=True)
P = V.P


def disc(r):
    return morph.disk(max(1, int(round(r))))


def process(w, im, units):
    t0 = time.time()
    I, px = V.load(w, im)
    TH, Z, B, br = V.thin_bright(I, px)
    del I, Z
    th, coh = V.orientation(TH, px)
    del TH, coh
    L, cone, _ = V.path_length(B, px, th)
    pr, sep, Lp = V.pairs(L, th, px, B=B)
    # continuation: lines >= cont_min plus their own directional bridges, 8-connected after 1-px dilation
    S = L >= P['cont_min_mm']
    Sx = S | V._bridge(np.ascontiguousarray(S), np.ascontiguousarray(th), int(round(P['bridge_mm'] / px)))
    Sx = ndi.binary_dilation(Sx, np.ones((3, 3), bool))
    clab, ncomp = ndi.label(Sx, structure=np.ones((3, 3)))
    sk = morph.skeletonize(Sx)
    clen = np.bincount(clab[sk], minlength=ncomp + 1).astype(float) * px * 1.12
    del sk, Sx
    cobj = ndi.find_objects(clab)
    o = np.load(f'{V.O}/{w}/{im}.npz'); t = np.load(f'{V.D}/{w}/{im}_target.npz')
    mc = o['mc']; thr = float(o['mc_threshold'])
    mc = mc[mc[:, 2] >= thr] if len(mc) else mc
    rl = o['region_labels']; tlab, _ = ndi.label(t['region_mask'])
    long5 = L >= 5.0
    H, W = L.shape
    rows = []
    for u in units:
        M = (rl == u['label']) if u['unit'] == 'op' else (tlab == u['label'])
        ys, xs = np.nonzero(M)
        m2 = int(round(2.0 / px)) + 3; mg = int(round(5.0 / px))
        y0, y1 = max(0, ys.min() - mg), min(H, ys.max() + mg + 1); x0, x1 = max(0, xs.min() - mg), min(W, xs.max() + mg + 1)
        Mw = M[y0:y1, x0:x1]
        Md = ndi.distance_transform_edt(~Mw) * px <= 2.0
        Lw = L[y0:y1, x0:x1]; Lpw = Lp[y0:y1, x0:x1]
        Lmax = float(Lw[Md].max()) if Md.any() else 0.0
        Lpair = float(Lpw[Md].max()) if Md.any() else 0.0
        npaired = int(pr[y0:y1, x0:x1][Md].sum())
        # continuation: longest component meeting the dilated region (through S pixels)
        cl = clab[y0:y1, x0:x1][Md & S[y0:y1, x0:x1]]
        Lcont = 0.0; beyond = 0.0; ncomp_hit = 0
        if cl.size:
            ids = np.unique(cl); ids = ids[ids > 0]; ncomp_hit = len(ids)
            j = int(ids[np.argmax(clen[ids])]); Lcont = float(clen[j])
            sl = cobj[j - 1]
            cy_, cx_ = np.nonzero((clab[sl] == j) & S[sl])
            cy_ = cy_ + sl[0].start; cx_ = cx_ + sl[1].start
            dmax = np.sqrt((cy_ - u['cy']) ** 2 + (cx_ - u['cx']) ** 2).max() * px
            beyond = float(max(0.0, dmax - u['R_mm']))
        # operator answered marks in the region
        if len(mc):
            my = np.round(mc[:, 0]).astype(int); mx = np.round(mc[:, 1]).astype(int)
            ok = (my >= 0) & (my < H) & (mx >= 0) & (mx < W)
            inr = np.zeros(len(mc), bool); inr[ok] = M[my[ok], mx[ok]]
        else:
            inr = np.zeros(0, bool)
        nm = int(inr.sum()); f05 = f15 = float('nan'); Lon = 0.0
        if nm:
            dl = ndi.distance_transform_edt(~long5[y0:y1, x0:x1]) * px
            dd = dl[my[inr] - y0, mx[inr] - x0]
            f05 = float((dd <= 0.5).mean()); f15 = float((dd <= 1.5).mean())
            # longest line passing within 0.5 mm of a mark
            mk = np.zeros_like(Mw); mk[my[inr] - y0, mx[inr] - x0] = True
            mkd = ndi.binary_dilation(mk, disc(0.5 / px))
            Lon = float(Lw[mkd].max()) if mkd.any() else 0.0
        r = dict(u); r.update(Lmax=round(Lmax, 2), Lpair=round(Lpair, 2), npaired_px=npaired, Lcont=round(Lcont, 1),
                              beyond=round(beyond, 1), ncomp=ncomp_hit, nmarks=nm, f05=f05, f15=f15, Lon=round(Lon, 2), px=px)
        rows.append(r)
    # image-level background rates
    nb = br.sum()
    img = dict(w=w, im=im, thin_frac=float(B[br].mean()), L2=float((L[br] >= 2).mean()), L5=float((L[br] >= 5).mean()),
               L12=float((L[br] >= 12).mean()), pair_frac=float(pr[br].mean()), Lp5=float((Lp[br] >= 5).mean()),
               Lmax_img=float(L.max()), secs=round(time.time() - t0, 1))
    idx = np.flatnonzero(B).astype(np.int32)
    np.savez_compressed(f'{OUT}/maps/{w}_{im}.npz', shape=np.array(B.shape), idx=idx, L=L.ravel()[idx].astype(np.float16),
                        Lp=Lp.ravel()[idx].astype(np.float16), pr=pr.ravel()[idx], cone=cone.ravel()[idx],
                        th=th.ravel()[idx].astype(np.float16), clab=clab.ravel()[idx].astype(np.int32), clen=clen.astype(np.float32))
    json.dump(dict(image=img, rows=rows), open(f'{OUT}/rows/{w}_{im}.json', 'w'), default=float)
    print(w, im, len(rows), img['secs'], flush=True)


if __name__ == '__main__':
    shard, nshard = int(sys.argv[1]), int(sys.argv[2])
    units = json.load(open(UNITS))
    imgs = sorted({(u['w'], u['im']) for u in units})
    # all 76 recent images always (background rates), priors only with an answered region
    allrec = [(f'w{i:02d}', im) for i in range(1, 39) for im in ('CC_recent', 'MLO_recent')]
    imgs = sorted(set(imgs) | set(allrec), key=lambda x: (('prior' in x[1]), x))
    only = sys.argv[3] if len(sys.argv) > 3 else None
    for n, (w, im) in enumerate(imgs):
        if n % nshard != shard: continue
        if only and only != 'all' and f'{w}_{im}' not in only.split(','): continue
        if os.path.exists(f'{OUT}/rows/{w}_{im}.json'): continue
        if VAR and 'prior' in im: continue
        process(w, im, [u for u in units if u['w'] == w and u['im'] == im])
