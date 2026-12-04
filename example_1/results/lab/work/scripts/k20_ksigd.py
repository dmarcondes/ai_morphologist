# k20_ksigd.py : K20 / correction 5 of the rebuttal. Round-1 run final_out_KsigD (single-view rule, answers at score >= log10 2) against the
# cached groups work/grp7_KsigD.pkl (listed from score 0): work/final_eval_KsigD.txt reported "14 images with a different number of regions".
# Here: the same comparison at EQUAL thresholds (cached groups with score >= the run's region threshold + log10 2 offset as the run applied it).
import pickle, math, numpy as np
g = pickle.load(open('work/grp7_KsigD.pkl', 'rb')); W = ['w%02d' % i for i in range(1, 39)]; IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']
for name, thr in (('cache from score 0 (as compared in round 1)', 0.0), ('cache at score >= log10 2 (the threshold of the run)', math.log10(2))):
    diff = 0; unmatched = 0; dmax = 0.0; nrun = 0; ncache = 0; ds = 0.0
    for w in W:
        o = pickle.load(open(f'work/final_out_KsigD/{w}.pkl', 'rb'))
        for im in IM:
            R = [r for r in o[im]['regs'] if r[2] >= o[im]['region_threshold']]; C = [c for c in g[(w, im)] if c[2] >= thr]
            nrun += len(R); ncache += len(C); diff += len(R) != len(C)
            for r in R:
                d = [math.hypot(r[0]-c[0], r[1]-c[1]) for c in C]
                if not d or min(d) > 2: unmatched += 1
                else:
                    j = int(np.argmin(d)); dmax = max(dmax, d[j]); ds = max(ds, abs((C[j][2]-math.log10(2))-r[2]))
    print(f'{name}: regions of the run {nrun}, of the cache {ncache}; images with a different number {diff}; regions of the run without a cached group within 2 px {unmatched}; largest centroid difference {dmax:.2f} px; largest |cache score - log10 2 - run score| {ds:.3f}')
