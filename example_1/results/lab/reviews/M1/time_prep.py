# Reviewer M, round 1. time_prep.py : per woman and image, from the grain cache (/tmp/reviewM/cache) and the delivered operator copy
# (/tmp/reviewM/op): particle scores S (particles + evidence), the fits of particles.score, the particles used by the time rules
# (alive & S >= -3) in the nipple frame, the breast grid, and the groups of operator.analyse WITH their member indices.
# Target information: per recent particle whether it lies inside region_mask; per recent group the distance (mm) of its centroid
# to the nearest target region (evalreg convention: target group = within 2 mm).
# -> /tmp/reviewM/time/prep_<w>.pkl.  Usage: time_prep.py [--procs 2]
import sys, os, json, pickle
import numpy as np
from multiprocessing import Pool
from scipy import ndimage as ndi
OP = '/tmp/reviewM/op'; sys.path.insert(0, OP)
LAB = '/lab'; CACHE = '/tmp/reviewM/cache'; OUT = '/tmp/reviewM/time'
IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']; WOMEN = [f'w{i:02d}' for i in range(1, 39)]


def one(w):
    import importlib.util
    spec = importlib.util.spec_from_file_location('op_m', os.path.join(OP, 'operator.py'))
    op = importlib.util.module_from_spec(spec); spec.loader.exec_module(op)
    import particles, temporal
    from detect import C
    res = {}
    for im in IM:
        c = pickle.load(open(f'{CACHE}/{w}_{im}.pkl', 'rb')); o, geo, px = c['o'], c['geo'], c['px']
        meta = json.load(open(f'{LAB}/data/{w}/{im}.json'))
        S, alive, fits = particles.particles(o); S = particles.evidence(o, S)
        sel = alive & (S >= -3); idx = np.nonzero(sel)[0]
        X = temporal.points(geo, px, o[sel][:, :2])
        G, cell = temporal.breast_points(geo)
        op.grains = lambda a, px=0.07, _c=c: (_c['o'], _c['geo'])
        an = op.analyse(None, px)
        regs = [dict(cy=g['cy'], cx=g['cx'], score=g['score'], k=g['k'], s=g['s'], r=g['r'], mem=np.asarray(g['mem'])) for g in an['regions']]
        assert np.allclose(an['S'], S) and np.array_equal(an['alive'], alive)
        zone = alive & (o[:, C['dskin']] >= 6)
        d = dict(px=px, rows=meta['rows'], cols=meta['cols'], meta=meta, fits={f'{k}_{L}': (int(N), float(b)) for (k, L), (N, b) in fits.items()},
                 area=float(geo['area']), n3=int((zone & (S >= -3)).sum()), n0=int((zone & (S >= 0)).sum()), n12=int((zone & (S >= np.log(12))).sum()),
                 idx=idx, X=X, S=S[sel], dskin=o[sel][:, C['dskin']], yx=o[sel][:, :2], G=G, cell=cell, regs=regs)
        if im.endswith('recent'):
            tg = np.load(f'{LAB}/data/{w}/{im}_target.npz')['region_mask'] > 0
            yy = np.clip(np.round(d['yx'][:, 0]).astype(int), 0, tg.shape[0]-1); xx = np.clip(np.round(d['yx'][:, 1]).astype(int), 0, tg.shape[1]-1)
            d['inT'] = tg[yy, xx]
            lab, n = ndi.label(tg); dts = [ndi.distance_transform_edt(lab != k)*px for k in range(1, n+1)]
            for g in regs:
                g['dT'] = min([float(dt[int(round(g['cy'])), int(round(g['cx']))]) for dt in dts], default=np.inf)
            d['ntarget'] = n
        res[im] = d
    pickle.dump(res, open(f'{OUT}/prep_{w}.pkl', 'wb'))
    return w


if __name__ == '__main__':
    procs = int(sys.argv[sys.argv.index('--procs')+1]) if '--procs' in sys.argv else 2
    os.makedirs(OUT, exist_ok=True)
    todo = [w for w in WOMEN if not os.path.exists(f'{OUT}/prep_{w}.pkl')]
    with Pool(procs) as p:
        for w in p.imap_unordered(one, todo): print(w, flush=True)
