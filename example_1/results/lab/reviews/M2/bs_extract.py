# bs_extract.py : from the lab's cache of the final front end (work/r2/gr_x1/<w>.pkl) -> /tmp/M2/bs_cache.pkl
# Per image: the chains (unique seeds of the grains with W >= TB, as in body.bodies), their G* (grain column 'G'),
# Euclidean distance of the seed to mc_mask, region flag; the body table with the same flags; the stored gfit.
# Run from the lab root: PYTHONDONTWRITEBYTECODE=1 python reviews/M2/bs_extract.py
import sys, os, json, pickle, numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, 'operators/final')
import detect, body
C = detect.C; B = body.B
IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']; WOMEN = ['w%02d' % i for i in range(1, 39)]
REGW = set()
for w in WOMEN:
    for im in IM[:2]:
        if np.load(f'data/{w}/{im}_target.npz')['region_mask'].any(): REGW.add(w)
out = {}
for w in WOMEN:
    P = pickle.load(open(f'work/r2/gr_x1/{w}.pkl', 'rb'))
    for im in IM:
        gr, geo = P[im]; px = json.load(open(f'data/{w}/{im}.json'))['pixel_size_mm']
        tg = np.load(f'data/{w}/{im}_target.npz'); mc = tg['mc_mask'] > 0; rg = tg['region_mask'] > 0
        dist = ndi.distance_transform_edt(~mc) if mc.any() else np.full(mc.shape, np.inf)
        s = gr[:, C['W']] >= detect.TB
        sy = gr[s, C['sy']].astype(np.int64); sx = gr[s, C['sx']].astype(np.int64); g = gr[s, C['G']]
        key = sy*100000+sx; uk, idx = np.unique(key, return_index=True)
        cy, cx, cg = sy[idx], sx[idx], g[idx]
        N, b = body.tail(cg) if len(cg) else (1, 0.5)
        T = geo['bodies']; ty = T[:, B['sy']].astype(np.int64); tx = T[:, B['sx']].astype(np.int64)
        out[(w, im)] = dict(px=px, off=tuple(int(v) for v in geo['off']), paint=bool(mc.any()), region=bool(rg.any()), design=(im.endswith('prior') or w not in REGW),
                            gfit=tuple(float(v) for v in geo['gfit']), refit=(N, b), nchain=len(cg),
                            G=cg.astype(np.float64), cy=cy, cx=cx, dpaint=dist[cy, cx], inreg=rg[cy, cx],
                            T=T.copy(), tdpaint=dist[ty, tx], tinreg=rg[ty, tx])
    print(w, flush=True)
os.makedirs('/tmp/M2', exist_ok=True)
pickle.dump(dict(data=out, regw=sorted(REGW)), open('/tmp/M2/bs_cache.pkl', 'wb'))
