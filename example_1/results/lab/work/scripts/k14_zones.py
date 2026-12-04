# k14_zones.py [grtag] : K14, named zones, measurement on design material (the 76 priors and the recent images of the 19 women without
# target regions; objects >= 8 px from paint, in the zone of the group tests). Density of tissue objects (per cm2, S >= -3 and S >= 0)
#  A. by distance to the nipple (retroareolar zone), CC and MLO;  B. by distance to the chest-wall side of the field (depth from the
#  nipple as a fraction of the deepest point), and in MLO for the upper deep corner (above the nipple, deepest third: where the pectoral
#  muscle lies);  with the ratio to the density of the whole zone and its spread over images (bootstrap over images, 90 %).
import sys, json, pickle, numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, 'operators/r2')
import detect, particles, temporal
tag = sys.argv[1] if len(sys.argv) > 1 else 'x1'; run = sys.argv[2] if len(sys.argv) > 2 else 'work/r2/out_X1d'; GR = []; C = detect.C; D_ZONE = 6.0; S_GROUP = -3.0
NOREG = 'w04 w05 w06 w10 w12 w13 w16 w20 w22 w24 w26 w29 w30 w32 w33 w35 w36 w37 w38'.split()
NB = (0, 10, 20, 30, 50, 80, 300); FB = (0, 0.33, 0.66, 0.85, 1.01)
rows = {('nip', v, b): [] for v in ('CC', 'MLO') for b in range(len(NB)-1)}
rows.update({('deep', v, b): [] for v in ('CC', 'MLO') for b in range(len(FB)-1)}); rows.update({('pect', 'MLO', b): [] for b in range(2)})
for i in range(1, 39):
    w = 'w%02d' % i; G = pickle.load(open(f'work/r2/gr_{tag}/{w}.pkl', 'rb'))
    for im in ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']:
        if 'recent' in im and w not in NOREG: continue
        gr, geo = G[im]; px = json.load(open(f'data/{w}/{im}.json'))['pixel_size_mm']; v = im.split('_')[0]
        o, S, ib = particles.objects(gr, geo); q = geo['q']; off = np.array(geo['off'], float); Z = geo['d'] >= D_ZONE
        g = (S >= S_GROUP) & (o[:, C['dskin']] >= D_ZONE)
        mm = np.load(f'data/{w}/{im}_target.npz')['mc_mask'] > 0
        if mm.any():
            dp = ndi.distance_transform_edt(~mm); g &= dp[np.clip(np.round(o[:, 0]).astype(int), 0, mm.shape[0]-1), np.clip(np.round(o[:, 1]).astype(int), 0, mm.shape[1]-1)] >= 8
        nip, side = temporal.nipple(geo['d'] > 0, q)
        P = ((o[g][:, :2]-off+0.5)*px-nip)*np.array([1.0, side]); Sg = S[g]
        zy, zx = np.nonzero(Z); U = (np.c_[(zy+0.5)*q, (zx+0.5)*q]-nip)*np.array([1.0, side]); cell = q*q/100.0     # cm2
        my, mx = np.nonzero(geo['d'] > 0); deep = np.abs((mx+0.5)*q-nip[1]).max()
        def add(key, selP, selU): rows[key].append(((selP & (Sg >= -3)).sum(), (selP & (Sg >= 0)).sum(), selU.sum()*cell, len(Sg), (Sg >= 0).sum(), len(U)*cell))
        dP = np.hypot(*P.T); dU = np.hypot(*U.T)
        for t in pickle.load(open(f'{run}/{w}.pkl', 'rb'))['groups'].get(im, []):     # C: the single-image groups (NFA < 1) of the run, off paint
            onp = mm.any() and dp[int(round(t[0])), int(round(t[1]))]*px <= max(t[6], 2.0)
            c = ((np.array([t[0], t[1]])-off+0.5)*px-nip)*np.array([1.0, side]); GR.append((v, float(np.hypot(*c)), bool(onp), abs(c[1])/deep, c[0] < 0))
        for b in range(len(NB)-1): add(('nip', v, b), (dP >= NB[b]) & (dP < NB[b+1]), (dU >= NB[b]) & (dU < NB[b+1]))
        fP = np.abs(P[:, 1])/deep; fU = np.abs(U[:, 1])/deep
        for b in range(len(FB)-1): add(('deep', v, b), (fP >= FB[b]) & (fP < FB[b+1]), (fU >= FB[b]) & (fU < FB[b+1]))
        if v == 'MLO':
            add(('pect', 'MLO', 0), (P[:, 0] < 0) & (fP >= 0.66), (U[:, 0] < 0) & (fU >= 0.66)); add(('pect', 'MLO', 1), ~((P[:, 0] < 0) & (fP >= 0.66)), ~((U[:, 0] < 0) & (fU >= 0.66)))
rng = np.random.default_rng(0)
def line(key, name):
    a = np.array(rows[key], float); n = len(a)
    def ratio(a, c): return (a[:, c].sum()/max(a[:, 2].sum(), 1e-9))/(a[:, 3+c].sum()/a[:, 5].sum())
    r = [ratio(a, c) for c in (0, 1)]; bs = np.array([[ratio(a[rng.integers(0, n, n)], c) for c in (0, 1)] for _ in range(400)])
    print('  %-34s area %6.0f cm2 | S >= -3: %5.2f per cm2, ratio to the whole zone %.2f (%.2f-%.2f) | S >= 0: %5.3f per cm2, ratio %.2f (%.2f-%.2f)' % (name, a[:, 2].sum(), a[:, 0].sum()/a[:, 2].sum(), r[0], *np.quantile(bs[:, 0], [.05, .95]), a[:, 1].sum()/a[:, 2].sum(), r[1], *np.quantile(bs[:, 1], [.05, .95])))
for v in ('CC', 'MLO'):
    print(v, '(%d images): A. by distance to the nipple (mm)' % len(rows[('nip', v, 0)]))
    for b in range(len(NB)-1): line(('nip', v, b), '%d-%d mm from the nipple' % (NB[b], NB[b+1]))
    print(v, ': B. by depth (fraction of the way from the nipple to the deepest point of the breast)')
    for b in range(len(FB)-1): line(('deep', v, b), 'depth %.2f-%.2f' % (FB[b], FB[b+1]))
print('MLO: upper deep corner (above the nipple, depth >= 0.66: the place of the pectoral muscle) against the rest')
line(('pect', 'MLO', 0), 'upper deep corner'); line(('pect', 'MLO', 1), 'rest')
print('C. single-image groups (NFA < 1) of the run on the same images, by distance to the nipple: off paint | holding paint | share of the zone area | share of the objects S >= -3')
for v in ('CC', 'MLO'):
    A = np.array([[np.array(rows[('nip', v, b)], float)[:, c].sum() for c in (2, 0)] for b in range(len(NB)-1)]); A = A/A.sum(0)
    for b in range(len(NB)-1):
        n0 = sum(1 for g in GR if g[0] == v and not g[2] and NB[b] <= g[1] < NB[b+1]); n1 = sum(1 for g in GR if g[0] == v and g[2] and NB[b] <= g[1] < NB[b+1])
        print('  %s %3d-%3d mm: %2d off paint | %2d on paint | area %.3f | objects %.3f' % (v, NB[b], NB[b+1], n0, n1, A[b, 0], A[b, 1]))
n0 = sum(1 for g in GR if g[0] == 'MLO' and not g[2]); n1 = sum(1 for g in GR if g[0] == 'MLO' and not g[2] and g[3] >= 0.66 and g[4])
print('  MLO upper deep corner: %d of the %d off-paint groups' % (n1, n0))
