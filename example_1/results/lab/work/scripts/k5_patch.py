# k5_patch.py grtag w : adds the column 'lc' (lucent-centred, body.hollow) to the cached body tables of work/r2/gr_<grtag>/<w>.pkl, computed
# with the operator's own function on the image J recomputed as in detect.grains (k1_lib.prep). Checks rho against the cached value.
import sys, os, pickle, numpy as np
sys.path.insert(0, 'work/scripts')
from k1_lib import prep, IM
import body
from body import B
tag, w = sys.argv[1:3]; fn = f'work/r2/gr_{tag}/{w}.pkl'; G = pickle.load(open(fn, 'rb')); n = 0; bad = 0
for im in IM:
    gr, geo = G[im]; T = geo['bodies']
    if T.shape[1] >= len(body.MB): continue
    T = np.c_[T, np.zeros((len(T), len(body.MB)-T.shape[1]))]
    if len(T):
        pp = prep(w, im); J, off = pp['J'], pp['off']
        for r in T:
            if r[B['main']] != r[0]: continue
            q = r.copy()
            for c in ('sy', 'ey0', 'ey1'): q[B[c]] -= off[0]
            for c in ('sx', 'ex0', 'ex1'): q[B[c]] -= off[1]
            rho, phi, p, m, lc = body.hollow(J, q); r[B['lc']] = lc; n += lc; bad += abs(rho-r[B['rim']]) > 1e-6
    geo['bodies'] = T
pickle.dump(G, open(fn+'.tmp', 'wb')); os.replace(fn+'.tmp', fn); print(w, 'lucent-centred', int(n), 'rho mismatches', int(bad), flush=True)
