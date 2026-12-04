# k9_log.py tag : the time tests of the run work/r2/out_<tag> (operator.LOG): per recent image the registration, per significant group that
# reached the registered rule the test of "was there" (k, n_old, P_e) and of "changed" (n_new, n_gone, pi, P_c), the decision, and whether the
# group lies in a target region (centroid within 2 mm); the new bodies (K10).
import sys, pickle, numpy as np
from scipy import ndimage as ndi
tag = sys.argv[1]; n_un = [0, 0]; n_all = [0, 0]
for i in range(1, 39):
    w = 'w%02d' % i; R = pickle.load(open(f'work/r2/out_{tag}/{w}.pkl', 'rb'))
    for im in ('CC_recent', 'MLO_recent'):
        L = R['log'].get(im)
        if L is None: continue
        reg = L['reg']; tg = np.load(f'data/{w}/{im}_target.npz')['region_mask'] > 0
        near = ndi.binary_dilation(tg, iterations=29) if tg.any() else tg
        if L['groups'] or L['new']: print('%s %-10s registration %s' % (w, im, 'none' if reg is None else 'NFA %.1e m %d alpha %.0f deg shift (%.1f, %.1f)' % (reg[0], reg[1], np.degrees(reg[2]), *reg[3])))
        for (cy, cx, sc, un, t) in L['groups']:
            it = bool(near[int(round(cy)), int(round(cx))]); n_all[it] += 1; n_un[it] += un
            print('    group (%4d,%4d) score %5.2f %-6s | k %2d old %2d P_e %.1e | new %2d gone %2d pi %.2f P_c %.2f -> %s' % (cy, cx, sc, 'TARGET' if it else '', t['k'], t['n_old'], t['pe'], t['n_new'], t['n_gone'], t['pi'], t['pc'], 'UNCHANGED: no answer' if un else 'kept'))
        for (cy, cx, A, sc, nr) in L['new']:
            it = bool(near[int(round(cy)), int(round(cx))])
            print('    NEW BODY (%4d,%4d) %.2f mm2 score %.2f %s%s' % (cy, cx, A, sc, 'TARGET' if it else '', ' (within 15 mm of an answered group: no region)' if nr else ''))
print('groups that reached the registered rule: outside target regions %d, dismissed %d; in target regions %d, dismissed %d' % (n_all[0], n_un[0], n_all[1], n_un[1]))
