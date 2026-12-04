"""Numbers quoted in the report about the mixture's fixed-point condition and the range of the spacing evidence.
python3 work/r2/pipe/facts_c1c5.py RUN -> work/r2/tables/facts_c1c5_RUN.txt"""
import sys, pickle, numpy as np
sys.path.insert(0, 'work/r2/pipe'); import layout
run = sys.argv[1]; D = pickle.load(open('work/r2/runs/%s/fit.pkl' % run, 'rb')); res = D['res']; out = []
def pr(s): print(s); out.append(s)
me = []; Wm = []; N = []
for f, r in res.items():
    U = r['cand']['U']; Lc = r['cand']['L']; rho = 1 / (1 + np.exp(-np.clip(Lc, -50, 50))); um = r['par']['um']
    # band of every candidate is not stored in cand; recover the excess through the per-band minimum of positive evidences
    for g in range(U.shape[1]):
        pos = U[:, g] > 0; N.append(pos.sum()); Wm.append((rho * pos).sum())
    me.append([np.mean([1.0])])
pr('candidates with positive evidence per frame and sensor: min %d median %d ; sum of posteriors over them: median %.1f max %.1f' % (min(N), np.median(N), np.median(Wm), max(Wm)))
H = pickle.load(open('work/r2/cache/layout_%s.pkl' % run, 'rb')); lp = dict(layout.LP); lp.update(H); ev_a = []; ev_m = []; adm = []; rem = []; app = 0
for f, r in res.items():
    Ln, info = layout.apply(r['y'], r['x'], r['L'], (512, 640), lp, True)
    if not info['applied']: continue
    app += 1; s = r['L'] >= 0; d = Ln - r['L']; ev_a += list(d[s]); ev_m += list(d[~s & (r['L'] > -6)])
    adm += list(r['L'][~s & (Ln >= 0)]); rem += list(r['L'][s & (Ln < 0)])
ev_a = np.array(ev_a); ev_m = np.array(ev_m); adm = np.array(adm); rem = np.array(rem)
pr('spacing law applied in %d frames' % app)
pr('spacing evidence of objects the sensors answer (n=%d): min %.2f, quantiles 5/25/50/75/95 %s, max %.2f' % (len(ev_a), ev_a.min(), np.round(np.percentile(ev_a, [5, 25, 50, 75, 95]), 2).tolist(), ev_a.max()))
pr('spacing evidence of objects they do not answer, sensor log-odds > -6 (n=%d): min %.2f, quantiles 5/25/50/75/95 %s, max %.2f' % (len(ev_m), ev_m.min(), np.round(np.percentile(ev_m, [5, 25, 50, 75, 95]), 2).tolist(), ev_m.max()))
pr('objects admitted by the pattern: %d, sensor log-odds min %.2f median %.2f ; answers removed by the pattern: %d, sensor log-odds median %.2f max %.2f' % (len(adm), adm.min(), np.median(adm), len(rem), np.median(rem), rem.max()))
open('work/r2/tables/facts_c1c5_%s.txt' % run, 'w').write('\n'.join(out) + '\n')
