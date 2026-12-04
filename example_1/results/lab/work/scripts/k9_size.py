# k9_size.py [grtag=b2] : K9, which measure of size is stable between two exams? The body pairs matched by k9_measure.py (image pairs registered
# beyond every other woman): ln(recent/prior) of the filled area of the main body (sharpest ring), of the filled extent, of the mass (integrated
# grey excess over the base of the edge), of the height h. Spread = 1.4826 MAD and the quantiles of |ln ratio|. -> stdout
import sys, math, pickle, numpy as np
sys.path.insert(0, 'work/scripts')
from objlib import *
tag = sys.argv[1] if len(sys.argv) > 1 else 'b2'; THR = math.log(7)
K = pickle.load(open(f'work/r2/k9_pairs_{tag}.pkl', 'rb')); rows = []
for (w, v), k in K.items():
    if k['m'] <= max(k['chance']): continue
    L = load(tag, w, target=False); R = L[v+'_recent']; Q = L[v+'_prior']
    ir = np.nonzero(R['S'] >= THR)[0]; iq = np.nonzero(Q['S'] >= THR)[0]
    for i, j, d in k['pairs']:
        a, b = ir[i], iq[j]
        if R['ib'][a] < 0 or Q['ib'][b] < 0: continue
        ta = R['T'][R['ib'][a]]; tb = Q['T'][Q['ib'][b]]; pa = R['px']**2; pb = Q['px']**2
        rows.append([int(w[1:]), v == 'MLO', ta[B['Af']]*pa, tb[B['Af']]*pb, ta[B['Aef']]*pa, tb[B['Aef']]*pb, ta[B['mass']]*pa, tb[B['mass']]*pb, ta[B['h']], tb[B['h']],
                     R['o'][a, 0], R['o'][a, 1], Q['o'][b, 0], Q['o'][b, 1], R['nb'][a], Q['nb'][b]])
X = np.array(rows); np.save(f'work/r2/k9_size_{tag}.npy', X)
print('matched body pairs: %d in %d image pairs' % (len(X), len({(r[0], r[1]) for r in rows})))
for nm, c in (('filled area of the main body', 2), ('filled extent', 4), ('mass', 6), ('edge height h', 8)):
    for lo, hi in ((0, 99), (0, 1), (1, 99)):
        s = (X[:, 5] >= lo) & (X[:, 5] < hi); lr = np.log(np.maximum(X[s, c], 1e-9)/np.maximum(X[s, c+1], 1e-9))
        print('  %-30s prior extent %g-%g mm2: n %3d median %+.3f spread %.3f |ln| q50 %.2f q75 %.2f q90 %.2f' % (nm, lo, hi, s.sum(), np.median(lr), 1.4826*np.median(np.abs(lr-np.median(lr))), *np.quantile(np.abs(lr), [.5, .75, .9])))
print('pairs with |ln ratio of extent| > 0.7:')
for r in X[np.abs(np.log(X[:, 4]/X[:, 5])) > 0.7]:
    print('  w%02d %s recent (%4.0f,%4.0f) body %.2f extent %.2f nb %d | prior (%4.0f,%4.0f) body %.2f extent %.2f nb %d' % (r[0], 'MLO' if r[1] else 'CC', r[10], r[11], r[2], r[4], r[14], r[12], r[13], r[3], r[5], r[15]))
