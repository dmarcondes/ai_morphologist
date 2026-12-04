# k13_measure.py run [grtag=b3] : K13 (view transfer), measurement before any rule. For every answered region A of a run (work/r2/out_<run>)
# and the other view B of the same exam: x = nipple distance of A; f = share of B's zone in the band |nipple distance - x| <= TOL_V; whether B
# has an answered region in the band; if not, the most significant disc of B's single-image group test whose centre lies in the band:
# log10 NFA_band = log10 NFA + log10 f (the tests of the band only). Flags of that disc: centre in a target region, members on paint.
# Null, measured: the same quantity for the bands opened in B by the answered regions of the 37 other women (same view, same exam round).
# -> stdout; work/r2/k13_<run>.npy rows (w, exam (0 recent, 1 prior), view of B (0 CC, 1 MLO), y_A, x_A, final score of A, A in a target
#    region, x mm, f, B answered in band, log10 NFA of the best disc in band (9: none), its y, x, k, r, s, in target region, woman has targets)
import sys, math, pickle, numpy as np
sys.path.insert(0, 'work/scripts')
from objlib import *
import groups, views
run = sys.argv[1]; tag = sys.argv[2] if len(sys.argv) > 2 else 'b3'
TOL = views.TOL_V; T = {}; RG = {}; HAS = {}
for w in WOMEN:
    L = load(tag, w, target=False); R = pickle.load(open(f'work/r2/out_{run}/{w}.pkl', 'rb'))
    HAS[w] = any((np.load(f'data/{w}/{im}_target.npz')['region_mask'] > 0).any() for im in IM[:2])
    for im in IM:
        d = L[im]; o, S, geo, px = d['o'], d['S'], d['geo'], d['px']; rm = np.load(f'data/{w}/{im}_target.npz')['region_mask'] > 0
        g = (S >= -3.0) & (o[:, C['dskin']] >= 6.0); Z = geo['d'] >= 6.0; q = geo['q']; off = np.array(geo['off'], float); P = (o[g][:, :2]-off+0.5)*px
        res = groups.best_discs(P, S[g], Z, q, groups.disc_areas(Z, q, tuple(groups.RADII)+(groups.RLOC,)), local=True)
        gv = views.geometry(geo, px, 6.0); dn = np.array([views.nipple_distance(gv, y, x) for y, x in o[g][:, :2]])
        yy = np.clip(np.round(o[g][:, 0]).astype(int), 0, rm.shape[0]-1); xx = np.clip(np.round(o[g][:, 1]).astype(int), 0, rm.shape[1]-1)
        T[(w, im)] = dict(res=res, dn=dn, gv=gv, yx=o[g][:, :2], inreg=rm[yy, xx])
        RG[(w, im)] = [(y, x, sc, views.nipple_distance(gv, y, x), bool(rm[int(np.clip(round(y), 0, rm.shape[0]-1)), int(np.clip(round(x), 0, rm.shape[1]-1))])) for (y, x, sc) in R[im]['regs']]
    print(w, end=' ', flush=True)
print()


def band_best(t, x):
    """(f, log10 NFA of the best disc with centre in the band, index)"""
    f = views.band(t['gv'], x, TOL); a = np.abs(t['dn']-x) <= TOL
    if not a.any() or not (t['res'][a, 0] < 9).any(): return f, 9.0, -1
    i = np.nonzero(a)[0][np.argmin(t['res'][a, 0])]
    return f, float(t['res'][i, 0]), int(i)


rows = []; null = {0: [], 1: []}
for w in WOMEN:
    for e, rnd in enumerate(('recent', 'prior')):
        for vb, (A, Bn) in enumerate((('MLO_'+rnd, 'CC_'+rnd), ('CC_'+rnd, 'MLO_'+rnd))):
            t = T[(w, Bn)]
            for (y, x, sc, xa, tr) in RG[(w, A)]:
                f, lp, i = band_best(t, xa); ansb = any(abs(r[3]-xa) <= TOL for r in RG[(w, Bn)])
                rows.append((int(w[1:]), e, vb, y, x, sc, tr, xa, f, ansb, lp, *(t['yx'][i] if i >= 0 else (0, 0)), *(t['res'][i, [3, 1, 2]] if i >= 0 else (0, 0, 0)), t['inreg'][i] if i >= 0 else 0, HAS[w]))
            for u in WOMEN:                                   # the null: bands of the other women
                if u == w: continue
                for (y, x, sc, xa, tr) in RG[(u, A)]:
                    f, lp, i = band_best(t, xa)
                    # only bands in which B has no answered region (the transfer is asked there only)
                    if any(abs(r[3]-xa) <= TOL for r in RG[(w, Bn)]): continue
                    null[e].append((lp+math.log10(f) if lp < 9 else 9.0, lp, f, HAS[w]))
R = np.array(rows, float); np.save(f'work/r2/k13_{run}.npy', R)
print('answered regions A: %d; B answered in the band: %d; B not answered: %d' % (len(R), (R[:, 9] == 1).sum(), (R[:, 9] == 0).sum()))
print('\nbands with B not answered (the transfer is asked): w exam viewB | A (y,x) final, in target | x mm, f | best disc of B in the band: log10 NFA, log10 NFA_band, (y,x), k r s, in target region')
for r in R[R[:, 9] == 0]:
    print('  w%02d %-6s %-3s | A (%4d,%4d) %5.2f %s | %5.1f %.2f | %s' % (r[0], ('recent', 'prior')[int(r[1])], ('CC', 'MLO')[int(r[2])], r[3], r[4], r[5], 'T' if r[6] else '-', r[7], r[8],
          'none' if r[10] >= 9 else '%5.2f %5.2f (%4d,%4d) k %d r %.1f s %4.1f %s' % (r[10], r[10]+math.log10(r[8]), r[11], r[12], r[13], r[14], r[15], 'T' if r[16] else '-')))
print('\nnull (bands opened by the regions of the other women, B not answered in the band): share of bands with NFA_band <= eps')
for e, nm in ((0, 'recent'), (1, 'prior')):
    N = np.array(null[e]); 
    for sel, sn in ((np.ones(len(N), bool), 'all'), (N[:, 3] == 0, 'women without targets')):
        print('  %s, %s (n %d): ' % (nm, sn, sel.sum())+' | '.join('eps %g: %.3f' % (10**l, (N[sel, 0] <= l).mean()) for l in (0.5, 0, -0.3, -0.5, -1, -2))+' | median f %.2f' % np.median(N[sel, 2]))
