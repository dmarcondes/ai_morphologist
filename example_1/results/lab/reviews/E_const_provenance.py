# E_const_provenance.py (evidence referee): are work/gr7_SA_Ksig.pkl and gr7_SA_KsigD.pkl the particles/scores of the final
# operator?  Recompute particles(o, same='res', cross='sig') (and evidence()) from the cached grains work/gr7/<w>_<im>.npz
# with an identical copy of operators/final, compare S and alive. Reads only; prints to stdout.
import sys, pickle, numpy as np
LAB = '/lab'
sys.path.insert(0, '/tmp/reviewE/constants/run/operators/final')   # byte-identical copy of operators/final (numba cache goes to /tmp)
from particles import particles, evidence
SAK = pickle.load(open(f'{LAB}/work/gr7_SA_Ksig.pkl', 'rb')); SAD = pickle.load(open(f'{LAB}/work/gr7_SA_KsigD.pkl', 'rb'))
keys = [('w01', 'CC_recent'), ('w09', 'MLO_recent'), ('w15', 'CC_prior'), ('w25', 'CC_recent'), ('w30', 'MLO_prior'), ('w38', 'CC_recent')]
for w, im in keys:
    o = np.load(f'{LAB}/work/gr7/{w}_{im}.npz')['o']
    S, al, _ = particles(o, same='res', cross='sig'); E = evidence(o, S)
    Sk, ak = SAK[(w, im)]; Sd, ad = SAD[(w, im)]
    coarse = o[:, 2] >= 2
    def cmp(a, b): return np.nanmax(np.abs(np.where(np.isfinite(a) & np.isfinite(b), a-b, 0))) if len(a) else 0
    print(f'{w} {im}: grains {len(o)} | Ksig: S raw maxdiff {cmp(S, Sk):.2g}, alive equal {np.array_equal(al, ak)} | '
          f'KsigD: S evidence maxdiff {cmp(E, Sd):.2g}, alive equal {np.array_equal(al, ad)} | Ksig - KsigD on coarse: '
          f'{np.unique(np.round((Sk-Sd)[coarse & np.isfinite(Sk)], 6))} fine: {np.unique(np.round((Sk-Sd)[~coarse & np.isfinite(Sk)], 6))}')
