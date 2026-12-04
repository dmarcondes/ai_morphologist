"""S2_B item 2: the lab's stored per-frame scale estimates vs truth; snapping to discrete levels (leave-one-session-out).
Reads (read-only) work/r2/runs/c7_S/fit.pkl (quartile k_hat), c7_Sml/fit.pkl (ML k_hat), work/r2/tables/outline_scale_*.tsv."""
import sys, pickle, numpy as np
LAB = '/lab'; OUT = '/tmp/S2/B'
sys.path.insert(0, LAB + '/reviews'); sys.path.insert(0, LAB + '/work/r2/pipe')
SES = ('morning', 'noon', 'afternoon')
T = np.load(OUT + '/truth.npz', allow_pickle=True); ses = T['ses']; A = T['A']; fids = ['f%04d' % i for i in T['idx']]
from S2_B_truth_lib import kmeans1d  # noqa

def kidx(r): return np.rint(np.log(np.asarray(r, float) / 2.0) / np.log(1.25)).astype(int)
def ktrue_lab(f):  # the lab's own definition (sizelaw_ml.ktrue)
    t = np.load('%s/data/%s/frame_target.npz' % (LAB, f), allow_pickle=True); b = t['boxes'].astype(float); at = np.array([str(x).startswith('at') for x in t['classes']])
    if not at.any(): return None
    return int(kidx(max((np.median(np.sqrt((b[at, 2] - b[at, 0]) * (b[at, 3] - b[at, 1]))) - 4) / 2, 2.0)))

est = {}
for run, name in (('c7_S', 'quartile k_hat (c7_S)'), ('c7_Sml', 'ML k_hat (c7_Sml)')):
    D = pickle.load(open('%s/work/r2/runs/%s/fit.pkl' % (LAB, run), 'rb'))
    kh = np.array([np.nan if D['res'][f]['khat'] is None else D['res'][f]['khat'] for f in fids], float)
    est[name] = (4 * 1.25 ** kh + 4, kh); del D
for tsv in ('c4_P', 'out_VC'):
    d = {l.split('\t')[0]: l.rstrip('\n').split('\t') for l in open('%s/work/r2/tables/outline_scale_%s.tsv' % (LAB, tsv)).readlines()[1:]}
    for col, cn in ((6, 's_hat_ring'), (5, 's_hat_outline')):
        est['%s (%s)' % (cn, tsv)] = (np.array([float(d[f][col]) if f in d and d[f][col] not in ('', 'nan') else np.nan for f in fids]), None)

KT = np.array([np.nan if (k := ktrue_lab(f)) is None else k for f in fids], float)
L = ['# Item 2: the lab\'s per-frame scale estimates\n',
     'Stored per-frame estimates were found, nothing was re-run: `work/r2/runs/c7_S/fit.pkl` (res[f]["khat"], quartile of ring-radius index of answered objects of the first fit c7_P), '
     '`work/r2/runs/c7_Sml/fit.pkl` (ML k_hat of sizelaw_ml.py), and the continuous estimates in `work/r2/tables/outline_scale_{c4_P,out_VC}.tsv` (Q75 diameter + 4 px, ring or outline). '
     'k_hat is converted to an AT box size by inverting the lab\'s k_true: size = 4*1.25^k + 4. Truth = layout `frame_at_size`.\n']
L.append('Check of the lab\'s claim (k_hat - k_true with the lab\'s own k_true):\n')
L.append('| estimator | n | exact | +-1 step |'); L.append('|---|---|---|---|')
for name in list(est)[:2]:
    kh = est[name][1]; m = np.isfinite(kh) & np.isfinite(KT); d = kh[m] - KT[m]
    L.append('| %s | %d | %.3f | %.3f |' % (name, m.sum(), (d == 0).mean(), (np.abs(d) <= 1).mean()))

L.append('\n## (i) error e = ln(estimate / at_size) by session\n')
L.append('| estimator | session | n | median e | IQR e | robust sd e | share |e|<=ln1.125 | share |e|<=ln1.25 |'); L.append('|---|---|---|---|---|---|---|---|---|')
for name, (s, _) in est.items():
    for S in SES + ('all',):
        m = np.isfinite(s) & ((ses == S) if S != 'all' else True)
        e = np.log(s[m] / A[m]); q = np.percentile(e, [25, 75])
        L.append('| %s | %s | %d | %+.3f | %+.3f..%+.3f | %.3f | %.2f | %.2f |' % (name, S, m.sum(), np.median(e), q[0], q[1], 1.4826 * np.median(np.abs(e - np.median(e))), (np.abs(e) <= np.log(1.125)).mean(), (np.abs(e) <= np.log(1.25)).mean()))

L.append('\n## (ii) snapping to discrete levels learned on the two other sessions\n')
L.append('Levels: optimal 1-D k-means of log2(at_size) on the two other sessions; the held-out frame\'s true level is the level nearest its own at_size; snapped = level nearest the estimate (also a bias-corrected variant: the estimate divided by its median ratio estimate/truth on the two other sessions). '
         '"unsnapped" = |ln(est/truth)| <= ln 1.125. Also the (oracle) share of frames whose truth lies within ln 1.125 of its nearest level, which bounds what snapping can mean.\n')
for K in (4, 5, 6, 7):
    L.append('\n### k = %d\n' % K)
    L.append('| estimator | session | n | levels (px) | snapped = true level | snapped, bias-corrected | unsnapped within 1.125 | snapped value within 1.125 of truth | truth within 1.125 of its level |'); L.append('|---|---|---|---|---|---|---|---|---|')
    for name, (s, _) in est.items():
        tot = np.zeros(5); N = 0
        for S in SES:
            tr = ses != S; c, *_ = kmeans1d(np.log2(A[tr]), K)
            m = np.isfinite(s) & (ses == S); mt = np.isfinite(s) & tr
            bias = np.median(np.log2(s[mt] / A[mt]))
            lt_ = np.argmin(np.abs(np.log2(A[m])[:, None] - c), 1); le = np.argmin(np.abs(np.log2(s[m])[:, None] - c), 1)
            le2 = np.argmin(np.abs((np.log2(s[m]) - bias)[:, None] - c), 1)
            un = np.abs(np.log(s[m] / A[m])) <= np.log(1.125); tl = np.abs(np.log2(A[m]) - c[lt_]) <= np.log2(1.125)
            sv = np.abs(c[le] - np.log2(A[m])) <= np.log2(1.125)
            r = np.array([(lt_ == le).mean(), (lt_ == le2).mean(), un.mean(), sv.mean(), tl.mean()]); tot += r * m.sum(); N += m.sum()
            L.append('| %s | %s | %d | %s | %.2f | %.2f | %.2f | %.2f | %.2f |' % (name, S, m.sum(), ' '.join('%.1f' % 2 ** v for v in c), *r))
        L.append('| %s | **all** | %d | | %.2f | %.2f | %.2f | %.2f | %.2f |' % (name, N, *(tot / N)))
open(OUT + '/item2.md', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
