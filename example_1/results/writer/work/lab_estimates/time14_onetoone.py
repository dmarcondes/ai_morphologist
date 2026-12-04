import sys, io, contextlib, runpy, numpy as np
from collections import Counter
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path(sys.argv[1], run_name='__main__')
A = g['allp']; K = sorted(A)
cr = Counter((w, v, ir) for w, v, ir, ip in K); cp = Counter((w, v, ip) for w, v, ir, ip in K)
one = [k for k in K if cr[k[:3]] == 1 and cp[(k[0], k[1], k[3])] == 1]
mad = lambda x: 1.4826*np.median(np.abs(x-np.median(x)))
d = np.array([A[k][0]-A[k][1] for k in one]); t = np.array([A[k][2] for k in one])
print(f'pairs {len(K)} | inside target regions {sum(A[k][2] for k in K)} | one to one (recent and prior particle each in one pair only) {len(one)}'
      f' (inside target regions {int(t.sum())}) | pairs sharing a recent particle {sum(1 for k in K if cr[k[:3]] > 1)}'
      f' | sharing a prior particle {sum(1 for k in K if cp[(k[0], k[1], k[3])] > 1)} | 1.4826 MAD on the one-to-one pairs {mad(d):.2f}')
