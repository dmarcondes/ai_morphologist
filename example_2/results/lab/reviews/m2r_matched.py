"""Reviewer M, reply to RESPONSE_2 (point 2.1): the standard error of a difference of MISSES at matched numbers of
answers on no box. Paired block bootstrap (blocks of ten consecutive frames within a session, 2000 draws): in each
draw both runs are thresholded to give the stated total of answers on no box over the resampled frames.
python3 reviews/m2r_matched.py -> /tmp/revM2/matched.txt"""
import sys, numpy as np
sys.path.insert(0, 'reviews'); import m2_lib as ml
R = 'work/r2/runs/'; ths = np.round(np.arange(-3, 8.001, 0.05), 2)
def table(path):
    z = np.load(path); fs = sorted(k for k in z.files if not k.endswith('_thr')); T = np.zeros((len(fs), len(ths), 3), int)
    for i, f in enumerate(fs):
        B, cl = ml.targets(f)
        for j, t in enumerate(ths):
            c = ml.ev.count(z[f], t, B, cl); T[i, j] = (c['ap_miss'], c['at_miss'], c['fa'])
    return fs, T
fs, ref = table(R + 'c10_P_lay/dev.npz'); runs = {'two-illuminant + covariance (c12covP2_P_lay)': table(R + 'c12covP2_P_lay/dev.npz')[1], 'two-illuminant (c11_P_lay)': table(R + 'c11_P_lay/dev.npz')[1], 'covariance (c12cov_P_lay)': table(R + 'c12cov_P_lay/dev.npz')[1]}
ses = np.array([0 if int(f[1:]) <= 75 else (1 if int(f[1:]) <= 158 else 2) for f in fs]); blocks = []
for s in range(3):
    idx = np.nonzero(ses == s)[0]; blocks.append([idx[i:i + 10] for i in range(0, len(idx), 10)])
def at(T, idx, n):          # misses (ap, at) at the loosest threshold with fa <= n on the frames idx
    S = T[idx].sum(0); j = np.argmax(S[:, 2] <= n); return S[j, :2]
rng = np.random.default_rng(20261128); out = []
draws = []
for b in range(2000):
    idx = np.concatenate([np.concatenate([bl[k] for k in rng.integers(0, len(bl), len(bl))]) for bl in blocks]); draws.append(idx)
allf = np.arange(len(fs))
for name, T in runs.items():
    for n in (45, 90, 138, 150):
        d0 = at(T, allf, n) - at(ref, allf, n); D = np.array([at(T, idx, round(n * len(idx) / len(fs))) - at(ref, idx, round(n * len(idx) / len(fs))) for idx in draws]); tot = D.sum(1)
        per = [at(T, np.nonzero(ses == s)[0], round(n * (ses == s).sum() / len(fs))).sum() - at(ref, np.nonzero(ses == s)[0], round(n * (ses == s).sum() / len(fs))).sum() for s in range(3)]
        out.append('%-46s at %3d answers on no box: misses %d/%d against %d/%d ; D(misses) %+d (AP %+d, AT %+d), sd %.1f, 95%% [%+d, %+d], share of draws < 0: %.2f ; by session at its share of the answers (M/N/A) %+d/%+d/%+d'
                   % (name, n, *at(T, allf, n), *at(ref, allf, n), d0.sum(), d0[0], d0[1], tot.std(), *np.percentile(tot, [2.5, 97.5]).astype(int), (tot < 0).mean(), *per))
open('/tmp/revM2/matched.txt', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
