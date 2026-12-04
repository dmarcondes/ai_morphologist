"""Reviewer E3 helper: the round-3 object mixture (delivered model.infer, return_all) on the same morning frame, dev
(cache fin2) vs mine-free composite (cache fin2_minefree): fitted mu, a, q, number of objects, answers. Morning frames
with fitted mu > 5 on the composite, and the other morning frames in aggregate.
  python3 -B reviews/E3_minefree_mix.py"""
import sys, pickle, importlib.util, numpy as np
sys.dont_write_bytecode = True
ROOT = '/lab'
def load(path, name):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sys.modules[name] = m; sp.loader.exec_module(m); return m
M = load(ROOT + '/operators/final/model.py', 'e3_final_model')
Cd = pickle.load(open(ROOT + '/work/r3/cache/fin2.pkl', 'rb')); Cm = pickle.load(open(ROOT + '/work/r3/cache/fin2_minefree.pkl', 'rb'))
MF = ['f%04d' % i for i in range(1, 76)]; rows = {}
for f in MF:
    r = []
    for C in (Cd, Cm):
        out, info = M.infer(C['T'][f], C['names'], (512, 640), M.PARAMS, True); p = info.get('obj') or {}
        r.append((p.get('mu', 0.0), p.get('a', np.nan), p.get('q', np.nan), len(out), int((out[:, 2] >= 0).sum()) if len(out) else 0))
    rows[f] = r
hi = [f for f in MF if rows[f][1][0] > 5]
print('morning frames with fitted mu > 5 on the composite: %d' % len(hi))
for f in hi:
    (md, ad, qd, nd, kd), (mm, am, qm, nm, km) = rows[f]
    print('  %s dev: mu %5.1f a %.3f q %.2f objects %4d answers %2d | composite: mu %5.1f a %.3f q %.2f objects %4d answers %2d' % (f, md, ad, qd, nd, kd, mm, am, qm, nm, km))
for nm, G in (('mu > 5 frames', hi), ('other morning frames', [f for f in MF if f not in hi])):
    print('%s (%d): median a dev %.3f -> composite %.3f; median mu dev %.1f -> composite %.1f; answers (all, at 0) dev %d -> composite %d' % (
        nm, len(G), np.nanmedian([rows[f][0][1] for f in G]), np.nanmedian([rows[f][1][1] for f in G]), np.median([rows[f][0][0] for f in G]),
        np.median([rows[f][1][0] for f in G]), sum(rows[f][0][4] for f in G), sum(rows[f][1][4] for f in G)))
print('objects per morning frame, median: dev %d -> composite %d (all 75 frames)' % (np.median([rows[f][0][3] for f in MF]), np.median([rows[f][1][3] for f in MF])))
# where are the round-3 morning answers on no mine: distance to the nearest covered box (edge distance, px) and in frame AT sizes
labels = load(ROOT + '/work/r3/labels.py', 'e3_labels'); lt = labels.layout('r3')
R = pickle.load(open('/tmp/revE3/minefree/repro.pkl', 'rb'))['runs']
for nm in ('round 2 (stored harness run final_r2)', 'round 3 (delivered model.infer on fin2_minefree)'):
    D = []
    for f in MF:
        A = R[nm][f]
        if len(A) == 0: continue
        B = np.load(ROOT + '/data/%s/frame_target.npz' % f, allow_pickle=True)['boxes'].astype(float); l = labels.point_labels(f, A[:, 0], A[:, 1], B, 'r3')[0]
        for (y, x, s), li in zip(A, l):
            if li != 0: continue
            dy = np.maximum(np.maximum(B[:, 0] - y, y - B[:, 2]), 0); dx = np.maximum(np.maximum(B[:, 1] - x, x - B[:, 3]), 0)
            D.append((np.hypot(dy, dx).min(), np.hypot(dy, dx).min() / lt.frame_at_size(f)))
    D = np.array(D)
    print('%s morning answers on no mine (%d): distance to the nearest covered box edge, px: quantiles 10/25/50/75%% %s; within 6 px: %d; within 1 AT size: %d' % (
        nm.split(' (')[0], len(D), np.round(np.percentile(D[:, 0], [10, 25, 50, 75]), 1).tolist(), (D[:, 0] <= 6).sum(), (D[:, 1] <= 1).sum()))
