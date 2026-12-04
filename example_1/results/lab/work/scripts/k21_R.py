# k21_R.py [grtag] [outdir] : K21, the radius R of the local null (groups.RLOC = 20 mm).
#  A. pair correlation g(r) of the tissue objects of the 76 prior images (S >= s0, in the zone, >= 8 px from paint): observed pairs at distance
#     in [r1, r2) over the pairs expected for the same number of points uniform in the zone (cross pairs with 20000 uniform points: exact edges).
#     If the tissue had a range, g would reach 1 at it; M: it decays smoothly to ~30 mm -> R cannot be derived.
#  B. the single-image groups (NFA < 1) of the 76 recent images: k, m = objects with S >= s within R of the group, P_g, P_l; the groups with
#     m = k (nothing else within R: the local null is then the pure geometry (|D(c,r)|/|D(c,R)|)^(k-1)); which are answers of the run outdir.
import sys, json, pickle, math, numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
sys.path.insert(0, 'operators/r2')
import detect, body, particles, groups
import importlib.util as _iu
_sp = _iu.spec_from_file_location('op_r2', 'operators/r2/operator.py'); OP = _iu.module_from_spec(_sp); _sp.loader.exec_module(OP)
sys.path.insert(0, 'work/lab'); import evalreg
tag = sys.argv[1] if len(sys.argv) > 1 else 'b3'; outdir = sys.argv[2] if len(sys.argv) > 2 else 'work/r2/out_K21shape'
IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']; WOMEN = ['w%02d' % i for i in range(1, 39)]; C = detect.C
EDG = (0, 1, 2, 4, 6, 8, 10, 15, 20, 25, 30, 40, 50); rng = np.random.default_rng(0)
DD = {s0: np.zeros(len(EDG)-1) for s0 in (-3.0, 0.0)}; EE = {s0: np.zeros(len(EDG)-1) for s0 in DD}; perim = {s0: [] for s0 in DD}; rowsB = []
for w in WOMEN:
    G = pickle.load(open(f'work/r2/gr_{tag}/{w}.pkl', 'rb')); out = pickle.load(open(f'{outdir}/{w}.pkl', 'rb'))
    for im in IM:
        gr, geo = G[im]; px = json.load(open(f'data/{w}/{im}.json'))['pixel_size_mm']
        o, S, ib = particles.objects(gr, geo); Z = geo['d'] >= OP.D_ZONE; q = geo['q']; off = np.array(geo['off'], float)
        g = (S >= OP.S_GROUP) & (o[:, C['dskin']] >= OP.D_ZONE); P = (o[g][:, :2]-off+0.5)*px; Sg = S[g]
        if 'prior' in im:
            mm = np.load(f'data/{w}/{im}_target.npz')['mc_mask'] > 0
            far = np.ones(len(P), bool)
            if mm.any():
                dp = ndi.distance_transform_edt(~mm); yy = np.clip(np.round(o[g][:, 0]).astype(int), 0, mm.shape[0]-1); xx = np.clip(np.round(o[g][:, 1]).astype(int), 0, mm.shape[1]-1); far = dp[yy, xx] >= 8
            zy, zx = np.nonzero(Z); j = rng.integers(0, len(zy), 20000); U = np.c_[(zy[j]+rng.random(20000))*q, (zx[j]+rng.random(20000))*q]; tu = cKDTree(U)
            for s0 in DD:
                Q = P[far & (Sg >= s0)]; n = len(Q)
                if n < 2: continue
                t = cKDTree(Q); dd = np.array([t.count_neighbors(t, r) for r in EDG[1:]], float)-n; du = np.array([t.count_neighbors(tu, r) for r in EDG[1:]], float)
                DD[s0] += np.diff(np.r_[0, dd]); EE[s0] += np.diff(np.r_[0, du])*(n-1)/20000.0
                perim[s0].append((np.diff(np.r_[0, dd]), np.diff(np.r_[0, du])*(n-1)/20000.0))
        else:
            rg = groups.regions(P, Sg, Z, q, local=True, mu_max=OP.MU_MAX); areas = groups.disc_areas(Z, q, tuple(groups.RADII)+(groups.RLOC,))
            nt, dist = evalreg.targets(w, im); ans = out[im]['regs']
            for r in rg:
                ok = Sg >= r['s']; c = r['cen']; d = np.hypot(*(P-c).T); m = int((ok & (d <= groups.RLOC)).sum()); k = r['k']
                cy, cx = c[0]/px-0.5+off[0], c[1]/px-0.5+off[1]
                iy = int(np.clip(c[0]/q, 0, Z.shape[0]-1)); ix = int(np.clip(c[1]/q, 0, Z.shape[1]-1)); ar = max(areas[r['r']][iy, ix], 1.0); aR = max(areas[groups.RLOC][iy, ix], 1.0)
                isans = any(math.hypot(a[0]-cy, a[1]-cx)*px <= 2.0 for a in ans); intg = any(D[(cy, cx)] <= 2.0 for D in dist)
                rowsB.append((w, im, cy, cx, -r['lp'], k, m, int(ok.sum()), r['r'], r['s'], (ar/aR)**(k-1), isans, intg))
print('A. pair correlation g(r) of tissue objects, 76 prior images pooled (observed pairs / pairs expected for uniform points in the zone)')
print('   r (mm)      | ' + ' | '.join('%5.0f-%-3.0f' % (EDG[i], EDG[i+1]) for i in range(len(EDG)-1)))
for s0 in DD:
    g = DD[s0]/np.maximum(EE[s0], 1e-9); B = []
    for _ in range(500):
        j = rng.integers(0, len(perim[s0]), len(perim[s0])); B.append(sum(perim[s0][i][0] for i in j)/np.maximum(sum(perim[s0][i][1] for i in j), 1e-9))
    lo, hi = np.percentile(B, [5, 95], axis=0)
    print('   S >= %4.1f     | ' % s0 + ' | '.join('%9.2f' % v for v in g)); print('     90 %% (images) | ' + ' | '.join('%4.2f-%4.2f' % (a, b) for a, b in zip(lo, hi)))
    print('     pairs       | ' + ' | '.join('%9d' % v for v in DD[s0]))
print('B. single-image groups (NFA < 1) of the 76 recent images: %d; with m = k (no other object of score >= s within R = %g mm): %d' % (len(rowsB), groups.RLOC, sum(1 for r in rowsB if r[6] <= r[5])))
print('   among the answers of %s: %d groups, m = k in %d; in target regions %d, m = k in %d' % (outdir, sum(r[11] for r in rowsB), sum(1 for r in rowsB if r[11] and r[6] <= r[5]), sum(r[12] for r in rowsB), sum(1 for r in rowsB if r[12] and r[6] <= r[5])))
print('   list of the groups with m = k: woman image (y, x) | single-image score | k | m | n(s) in image | r mm | s | geometric P_l = (|D_r|/|D_R|)^(k-1) | answer | in target')
for r in rowsB:
    if r[6] <= r[5]: print('   %s %-10s (%4d,%4d) | %5.2f | %d | %d | %3d | %.1f | %4.1f | %.1e | %s | %s' % (r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7], r[8], r[9], r[10], 'answer' if r[11] else '-', 'target' if r[12] else '-'))
print('   m - k among the other groups (answers): ' + ' '.join(str(r[6]-r[5]) for r in rowsB if r[6] > r[5] and r[11]))
print('C. (K4) the single-image groups by their number of objects k: groups | answers of the run | of these in a target region | not')
for lo, hi in ((3, 3), (4, 4), (5, 9), (10, 999)):
    rr = [r for r in rowsB if lo <= r[5] <= hi]
    print('   k %s: %d | %d | %d | %d' % (str(lo) if lo == hi else ('%d-%d' % (lo, hi) if hi < 999 else '>= %d' % lo), len(rr), sum(r[11] for r in rr), sum(1 for r in rr if r[11] and r[12]), sum(1 for r in rr if r[11] and not r[12])))
