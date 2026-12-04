# k1_objects.py [grtag=b1] [key=value ...] : K1/K2/K3 on the objects of particles.objects (grain tables work/r2/gr_<grtag>): per painted stroke the
# objects on it (seed within 2 px of the stroke), answers (S >= ln 7), bodies; found fraction and "one answer each" by diameter; the strokes
# >= 1.5 mm unanswered by the delivered operator (work/final_out); answers away from paint per image (unpainted women, priors, all).
# key=value sets a constant of particles (e.g. COARSE='delta'). -> stdout, work/r2/k1_objects_<grtag>.npy (per-stroke table)
import sys, json, pickle, math, numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, 'work/scripts')
from k1_lib import *
import particles
from body import B
tag = 'b1'; thr = math.log(7)
for v in sys.argv[1:]:
    if '=' in v:
        k, x = v.split('='); x = eval(x)
        if k == 'thr': thr = x
        else: setattr(particles, k, x)
    else: tag = v
UNP = ['w04', 'w06', 'w13', 'w29']; rows = []; away = []
for w in WOMEN:
    G = pickle.load(open(f'work/r2/gr_{tag}/{w}.pkl', 'rb')); F = pickle.load(open(f'work/final_out/{w}.pkl', 'rb'))
    for im in IM:
        gr, geo = G[im]; o, S, ib = particles.objects(gr, geo); T = geo['bodies']
        sl, dia, inreg, cen = strokes(w, im); n = len(dia)
        yy = np.clip(np.round(o[:, 0]).astype(int), 0, sl.shape[0]-1); xx = np.clip(np.round(o[:, 1]).astype(int), 0, sl.shape[1]-1)
        mc0 = np.asarray(F[im]['mc']).reshape(-1, 3); mc0 = mc0[mc0[:, 2] >= F[im]['mc_threshold']]
        y0 = np.clip(np.round(mc0[:, 0]).astype(int), 0, sl.shape[0]-1); x0 = np.clip(np.round(mc0[:, 1]).astype(int), 0, sl.shape[1]-1)
        if n:
            d, idx = ndi.distance_transform_edt(sl == 0, return_indices=True)
            near = np.where(d <= 2, sl[idx[0], idx[1]], 0); near4 = np.where(d <= 4, sl[idx[0], idx[1]], 0)
            st = near[yy, xx]; st4 = near4[yy, xx]; s0 = near4[y0, x0]
        else: st = st4 = np.zeros(len(o), int); s0 = np.zeros(len(mc0), int)
        ans = S >= thr
        for s in range(n):
            m = st == s+1; m4 = st4 == s+1
            bod = ib[m & (ib >= 0)]
            rows.append([int(w[1:]), IM.index(im), s+1, dia[s], inreg[s], cen[s][0], cen[s][1], m.sum(), (m & ans).sum(), len(bod),
                         S[m].max() if m.any() else -9, T[bod, B['Af']].sum() if len(bod) else 0, T[bod, B['G']].max() if len(bod) else 0,
                         (m4 & ans).sum(), (s0 == s+1).sum()])
        a = ans & (st4 == 0)
        away.append([int(w[1:]), IM.index(im), (a & (ib >= 0)).sum(), (a & (ib < 0)).sum(), (s0 == 0).sum(), ans.sum(), len(T), geo['gfit'][0], geo['gfit'][1], geo['gfit'][2]])
R = np.array(rows, float); A = np.array(away, float); np.save(f'work/r2/k1_objects_{tag}.npy', R)
des = ~((R[:, 4] > 0) & (R[:, 1] < 2))
print('threshold %.2f, COARSE %s, grains %s' % (thr, particles.COARSE, tag))
for nm, sel in [('design strokes (priors; recent outside target regions)', des), ('all strokes', np.ones(len(R), bool))]:
    print(nm, int(sel.sum()))
    print('  diameter mm |    n | found (answer within 4 px) | delivered op found | answer within 2 px | exactly one answer | several | has a body')
    for lo, hi in [(0, 0.2), (0.2, 0.3), (0.3, 0.5), (0.5, 0.7), (0.7, 1.0), (1.0, 1.5), (1.5, 2.5), (2.5, 99)]:
        s = sel & (R[:, 3] >= lo) & (R[:, 3] < hi); r = R[s]
        if len(r): print('  %.1f-%.1f | %4d | %.2f | %.2f | %.2f | %.2f | %.2f | %.2f' % (lo, hi, len(r), (r[:, 13] > 0).mean(), (r[:, 14] > 0).mean(), (r[:, 8] > 0).mean(), (r[:, 8] == 1).mean(), (r[:, 8] > 1).mean(), (r[:, 9] > 0).mean()))
big = R[R[:, 3] >= 1.5]; un = big[big[:, 14] == 0]
print('strokes >= 1.5 mm: %d; unanswered by the delivered operator: %d; of these now answered: %d, by exactly one answer (2 px): %d, has a body: %d' % (len(big), len(un), (un[:, 13] > 0).sum(), (un[:, 8] == 1).sum(), (un[:, 9] > 0).sum()))
print('strokes >= 1.5 mm, all: one answer %d, several %d, none within 2 px %d (none within 4 px %d)' % ((big[:, 8] == 1).sum(), (big[:, 8] > 1).sum(), (big[:, 8] == 0).sum(), (big[:, 13] == 0).sum()))
for r in big[big[:, 13] == 0]: print('   unanswered: w%02d %s stroke at (%.0f,%.0f) %.1f mm inreg %d objects %d best S %.1f' % (r[0], IM[int(r[1])], r[5], r[6], r[3], r[4], r[7], r[10]))
for r in big[big[:, 8] > 1]: print('   several: w%02d %s stroke at (%.0f,%.0f) %.1f mm answers %d bodies %d' % (r[0], IM[int(r[1])], r[5], r[6], r[3], r[8], r[9]))
unp = np.isin(A[:, 0], [int(w[1:]) for w in UNP]); pri = A[:, 1] >= 2
print('answers away from paint (> 4 px) per image: bodies | fine objects | delivered operator')
for nm, s in [('unpainted women (16 images)', unp), ('priors (76)', pri), ('recent (76)', ~pri), ('all (152)', np.ones(len(A), bool))]:
    print('  %s: mean %.1f | %.1f | %.1f   median %.0f | %.0f | %.0f' % (nm, A[s, 2].mean(), A[s, 3].mean(), A[s, 4].mean(), np.median(A[s, 2]), np.median(A[s, 3]), np.median(A[s, 4])))
print('bodies per image: median %.0f q90 %.0f max %.0f | N chains above G0: median %.0f | b: q10 %.2f median %.2f q90 %.2f | gmin: q10 %.1f median %.1f q90 %.1f' % (
    np.median(A[:, 6]), np.quantile(A[:, 6], .9), A[:, 6].max(), np.median(A[:, 7]), *np.quantile(A[:, 8], [.1, .5, .9]), *np.quantile(A[:, 9], [.1, .5, .9])))
