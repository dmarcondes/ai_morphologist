"""Reviewer M r3: the fitted number of mines of the object mixture per frame, and the scores in frames where it collapses.
python3 reviews/m3_collapse.py -> /tmp/revM3/collapse.txt, /tmp/revM3/base_full.pkl"""
import sys, pickle, numpy as np
sys.path.insert(0, '/lab/reviews'); import m3_lib as L
preds, infos = L.run_all(full=True); pickle.dump((preds, infos), open(L.OUT + '/base_full.pkl', 'wb'))
out = []; rows = []
for f in L.FIDS:
    i = infos[f]; mu = i['obj'].get('mu', np.nan); Ls = i['L_sensor']; B, cl = L.targets(f)
    rows.append((f, len(B), mu, i['obj'].get('a', np.nan), i['obj'].get('q', np.nan), int((Ls >= 0).sum()), float(np.sort(Ls)[-1]), float(np.sort(Ls)[-3]), i['par']['lam'] / L.M.PARAMS['unit_c'], len(Ls), i['p_pattern'] if i['p_pattern'] is not None else -1))
R = np.array([r[1:] for r in rows], float)
out.append('frame boxes mu_obj a q n_sensor_answers top_L third_L mu_cand n_objects P1')
for r in rows:
    if r[2] < 1.5 or r[5] == 0: out.append('%s %2d %6.3f %.3f %.2f %2d %6.1f %6.1f %5.1f %d %.2f' % r)
out.append('quantiles of mu_obj over frames (0,1,5,10,25,50,75,100%%): %s' % np.round(np.percentile(R[:, 1], [0, 1, 5, 10, 25, 50, 75, 100]), 2))
out.append('histogram of mu_obj: ' + str(np.histogram(R[:, 1], bins=[0, 0.01, 0.5, 1, 2, 3, 5, 8, 12, 20, 100])[0]))
out.append('top L_sensor: histogram edges [-40,-8,-4,-2,-1,0,1,2,4,8,100]: ' + str(np.histogram(R[:, 5], bins=[-40, -8, -4, -2, -1, 0, 1, 2, 4, 8, 1000])[0]))
out.append('corr(mu_obj, boxes) = %.2f ; mean mu_obj %.2f mean boxes %.2f ; mu_cand mean %.2f' % (np.corrcoef(R[:, 1], R[:, 0])[0, 1], R[:, 1].mean(), R[:, 0].mean(), R[:, 7].mean()))
open(L.OUT + '/collapse.txt', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
