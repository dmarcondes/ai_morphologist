"""E3 spacing, task 4: the person of f0043 (report section 8.3: sensor log-odds +12.8, final +9.7, P1 0.955) on the
delivered model and cache fin3; and what the 5% test (work/r3/model.py null_cv, by path) does with it: the same
spacing law applied with P1 = 1 when cv is below the 5% quantile of the null.
  python3 reviews/E3_spacing_person.py -> prints"""
import os, sys, importlib.util
import numpy as np
L_ = importlib.util.spec_from_file_location('e3lib', '/lab/reviews/E3_spacing_lib.py'); E3 = importlib.util.module_from_spec(L_); L_.loader.exec_module(E3)
M = E3.model(); P = M.PARAMS; lp = P['spacing']; SH = (512, 640)
S = E3.load_by_path(os.path.join(E3.ROOT, 'work', 'r3', 'model.py'), 'e3_staging_model')
C = E3.cache('fin3'); f = 'f0043'
y, x, Lo, r, aux = E3.sensor_stage(C['T'][f], C['names'], P)
Lf, d0, P1 = M.spacing(y, x, Lo, r, SH, lp)
j = int(np.argmin((y - 30) ** 2 + (x - 482) ** 2)); B, cl = E3.targets(f)
dy = np.maximum(np.maximum(B[:, 0] - y[j], y[j] - B[:, 2]), 0); dx = np.maximum(np.maximum(B[:, 1] - x[j], x[j] - B[:, 3]), 0)
print('object nearest (30, 482): y %.0f x %.0f r %.1f; distance to the nearest box %.1f px (boxes in frame: %d)' % (y[j], x[j], r[j], np.hypot(dy, dx).min(), len(B)))
print('sensor log-odds %.2f; final %.2f; P1 %.3f; ln(1 - P1) = %.2f (the most the law may take); taken: %.2f' % (Lo[j], Lf[j], P1, np.log(1 - P1), Lf[j] - Lo[j]))
rank = int((Lo > Lo[j]).sum()) + 1; print('rank of its sensor log-odds in the frame: %d of %d objects; final rank %d' % (rank, len(Lo), int((Lf > Lf[j]).sum()) + 1))
g = E3.group_stats(y, x, Lo, r, SH, lp); A = g['A']
print('anchors %d; main group n = %d; cv %.4f; d0 %.1f px; hard core h %.1f px; person is an anchor of the main group: %s' % (g['n_anchors'], g['n'], g['cv'], g['d0'], g['h'], j in set(A.tolist())))
m0, s0 = M.null_lncv(g['n'], g['h'], SH); k = 0 if g['n'] < lp['pattern']['split'] else 1
print('ln cv = %.3f; pattern law N(%.3f, %.3f); null N(%.3f, %.3f) (n = %d); LR before cap = %.1f' % (np.log(g['cv']), lp['pattern']['m'][k], lp['pattern']['s'][k], m0, s0, g['n'],
      (s0 / lp['pattern']['s'][k]) * np.exp(-0.5 * ((np.log(g['cv']) - lp['pattern']['m'][k]) / lp['pattern']['s'][k]) ** 2 + 0.5 * ((np.log(g['cv']) - m0) / s0) ** 2)))
nnA = M._nn(np.column_stack([y[A], x[A]])); dist = np.hypot(y[A] - y[j], x[A] - x[j]); dist = dist[dist > 0]
print('nearest anchor (other) to the person: %.1f px = %.2f d0' % (dist.min(), dist.min() / g['d0']))
ev = M._spacing_evidence(y, x, A, g['d0'], SH, lp, Lo >= 0)
print('raw spacing evidence e of the person (first pass): %.2f (floor of model._spacing_evidence: -30)' % ev[j])
q5 = S.null_cv(g['n'], g['h'], SH, 0.05); print('5%% test: cv %.4f vs 5%% quantile of the null cv %.4f -> %s' % (g['cv'], q5, 'passes (law applied with P1 = 1)' if g['cv'] < q5 else 'fails (law not applied)'))
# the law with P1 = 1 (the test's form), delivered laws
sensor = Lo >= 0; AA = A
for it in range(lp['max_iter']):
    e = M._spacing_evidence(y, x, AA, g['d0'], SH, lp, sensor); Ln = Lo + e; A2 = np.nonzero(Ln >= 0)[0]
    if len(A2) >= 2:
        lab = M._groups(np.column_stack([y[A2], x[A2]]), lp['link'] * g['d0']); A2 = A2[lab == int(np.argmax(np.bincount(lab)))]
    if len(A2) < 2 or set(A2) == set(AA): break
    AA = A2
print('under the test (P1 = 1, delivered laws): person %.2f (= sensor %.2f + %.2f)' % (Ln[j], Lo[j], Ln[j] - Lo[j]))
E_t = E3.count(np.column_stack([y, x, Ln]), 0.0, B, cl); E_b = E3.count(np.column_stack([y, x, Lf]), 0.0, B, cl); E_0 = E3.count(np.column_stack([y, x, Lo]), 0.0, B, cl)
print('f0043 errors (AP/AT/no box): no law %s; delivered (P1) %s; with the test %s' % (E_0, E_b, E_t))
print('answers on no box in f0043 by final log-odds (delivered):')
for i in np.argsort(-Lf):
    if Lf[i] < 0: break
    d = np.hypot(np.maximum(np.maximum(B[:, 0] - y[i], y[i] - B[:, 2]), 0), np.maximum(np.maximum(B[:, 1] - x[i], x[i] - B[:, 3]), 0)).min()
    if d > 2: print('   y %.0f x %.0f sensor %.2f final %.2f (test form %.2f)' % (y[i], x[i], Lo[i], Lf[i], Ln[i]))
