# Reviewer M2, Part B (supplement). pair_null_shift.py : from /tmp/M2/pair_null_rows.pkl, per stratum the number of the 37 cyclic
# shifts s (partner j = i+s mod 38) whose stratum mean of N_ij is >= the own mean (own = s = 0).
import os, sys, pickle, numpy as np
os.chdir('/lab'); sys.path.insert(0, 'work/lab')
from evalreg import targets
WOMEN = [f'w{i:02d}' for i in range(1, 39)]; R = pickle.load(open('/tmp/M2/pair_null_rows.pkl', 'rb')); N = R['N']
HASR = {w: any(targets(w, im)[0] > 0 for im in ('CC_recent', 'MLO_recent')) for w in WOMEN}
W0 = [w for w in WOMEN if not HASR[w]]; W1 = [w for w in WOMEN if HASR[w]]
for lab, rnd, ws, c in [('priors all', 'prior', WOMEN, 0), ('priors, no regions', 'prior', W0, 0), ('priors, regions', 'prior', W1, 0),
                        ('recent, no regions', 'recent', W0, 0), ('recent, regions all', 'recent', W1, 0), ('recent, regions inside', 'recent', W1, 1),
                        ('recent, regions outside', 'recent', W1, 2), ('recent all', 'recent', WOMEN, 0)]:
    m = [np.mean([N[(rnd, i, WOMEN[(WOMEN.index(i)+s) % 38])][c] for i in ws]) for s in range(38)]
    print(f'{lab:26s} own {m[0]:.3f}  shifts with mean >= own: {sum(v >= m[0] for v in m[1:])} of 37')
