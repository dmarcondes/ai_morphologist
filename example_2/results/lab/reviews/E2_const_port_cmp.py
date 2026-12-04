"""E2_const: compare the final operator's candidate tables / evidences (port.pkl from E2_const_port.py) with the cache
o3 and runs c8_A / c10_P, matching candidates by (y, x, r, statistic, band) instead of row order.
python3 -B reviews/E2_const_port_cmp.py -> /tmp/revE2/const/port_cmp.txt"""
import pickle, numpy as np
R = pickle.load(open('/tmp/revE2/const/port.pkl', 'rb'))
C = pickle.load(open('work/r2/cache/o3.pkl', 'rb'))['objs']
A = pickle.load(open('work/r2/runs/c8_A/fit.pkl', 'rb'))['res']; B = pickle.load(open('work/r2/runs/c10_P/fit.pkl', 'rb'))['res']
out = []; s = dict(rows_same_set=0, order_same=0, n=0); dT = dU = dUB = dL = 0.0; side = 0; nc = 0; dob = []; nobdiff = 0; sideob = 0
for f, r in R.items():
    pk = C[f]['pk']; T = r['T'].astype(float); s['n'] += 1
    kf = np.lexsort(T[:, :5].T[::-1]); ko = np.lexsort(pk[:, :5].T[::-1])
    same = np.allclose(T[kf, :5], pk[ko, :5]); s['rows_same_set'] += same
    s['order_same'] += np.allclose(T[:, :5], pk[:, :5])
    if not same: continue
    dT = max(dT, float(np.abs(T[kf] - pk[ko]).max()))
    dU = max(dU, float(np.abs(r['U'][kf] - A[f]['cand']['U'][ko]).max())); dUB = max(dUB, float(np.abs(r['U'][kf] - B[f]['cand']['U'][ko]).max()))
    d = np.abs(r['Lc'][kf] - B[f]['cand']['L'][ko]); dL = max(dL, float(d.max())); nc += len(d)
    side += int(((r['Lc'][kf] >= 0) != (B[f]['cand']['L'][ko] >= 0)).sum())
    # sensor-only objects: match by position
    ob = r['ob']; ok = 0
    for y, x, L in zip(B[f]['y'], B[f]['x'], B[f]['L']):
        if L < -5: continue
        j = np.argmin(np.hypot(ob[:, 0] - y, ob[:, 1] - x))
        if np.hypot(ob[j, 0] - y, ob[j, 1] - x) > 0.5: nobdiff += 1; continue
        dob.append(abs(r['Ls'][j] - L)); sideob += (r['Ls'][j] >= 0) != (L >= 0)
out.append('frames %d: same candidate set as cache o3 in %d, same row order in %d' % (s['n'], s['rows_same_set'], s['order_same']))
out.append('after matching rows: max |T diff| %.3g (T stored float32); max |U_final - U_c8_A| %.3g; max |U_final - U_c10_P| %.3g' % (dT, dU, dUB))
out.append('candidate log-odds final (rounded PARAMS) vs c10_P (full-precision priors): max |dLc| %.3g over %d candidates; on different sides of 0: %d' % (dL, nc, side))
dob = np.array(dob); out.append('sensor-only objects with L >= -5 in c10_P: %d matched within 0.5 px (max |dL| %.3g, 99th pct %.3g, on different sides of 0: %d), %d without counterpart' % (len(dob), dob.max(), np.percentile(dob, 99), sideob, nobdiff))
open('/tmp/revE2/const/port_cmp.txt', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
