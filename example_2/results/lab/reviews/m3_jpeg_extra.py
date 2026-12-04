"""Reviewer M r3, JPEG task 3 extras: (a) 200 strongest V peaks outside boxes per frame, bands 0/1, frames as given
(/tmp/revM3/cand.pkl) on FIDS[::3] for comparison with JPEG-40; (b) visible candidates per band above 6 and 8 nats in
frames with / without an R-only error; (c) for the 13 AT boxes missed only by R: best V own reading and best Lc of a
candidate inside the box (+-2 px), cap vs R. -> /tmp/revM3/jpeg/task3_extra.md"""
import sys, pickle, importlib.util
import numpy as np
ROOT = '/lab'; OUT = '/tmp/revM3/jpeg'
def load(path, name):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sys.modules[name] = m; sp.loader.exec_module(m); return m
AN = load(ROOT + '/reviews/m3_jpeg_stress_an.py', 'm3j_an'); PH = AN.PH
S = pickle.load(open(OUT + '/stress.pkl', 'rb')); VV = {n: AN.variant(n, S) for n in ('lab_cap', 'lab_R')}; EE = {n: AN.errs(V) for n, V in VV.items()}
C = pickle.load(open('/tmp/revM3/cand.pkl', 'rb')); G = {f: dict(T=C[f]) for f in AN.F3}; L = ['# Task 3 extras (reviews/m3_jpeg_extra.py)', '']
for b in (0, 1): AN.describe(L, 'frames AS GIVEN, 200 strongest V peaks outside boxes per frame, band %d (FIDS[::3])' % b, AN.strongest(G, b))
A, B = EE['lab_cap'], EE['lab_R']; fx = set()
for f in AN.F3:
    for p in B[f]['fa']:
        if not len(A[f]['fa']) or np.hypot(A[f]['fa'][:, 0] - p[0], A[f]['fa'][:, 1] - p[1]).min() > 3: fx.add(f)
    if set(B[f]['at_miss']) - set(A[f]['at_miss']): fx.add(f)
L += ['', '| group | thr | V cand cap b0/b1/b2/b3 | V cand R b0..b3 |', '|---|---|---|---|']
for thr in (6.0, 8.0, 10.0):
    for g, fl in (('R-only error', [f for f in AN.F3 if f in fx]), ('others', [f for f in AN.F3 if f not in fx])):
        c = np.mean([[AN.nhi(VV['lab_cap'][f]['T'], 0, b, thr) for b in range(4)] for f in fl], 0); r = np.mean([[AN.nhi(VV['lab_R'][f]['T'], 0, b, thr) for b in range(4)] for f in fl], 0)
        L.append('| %s (%d) | %.0f | %s | %s |' % (g, len(fl), thr, '/'.join('%.1f' % v for v in c), '/'.join('%.1f' % v for v in r)))
L += ['', 'AT boxes missed only by R: frame, box, best V own reading inside (cap -> R), best candidate log-odds Lc inside (cap -> R), final L of the nearest answer inside (cap -> R)']
for f in AN.F3:
    for j in sorted(set(B[f]['at_miss']) - set(A[f]['at_miss'])):
        bx = B[f]['B'][j]; s = []
        for n in ('lab_cap', 'lab_R'):
            r = S[n][f]; cd = r['cand']; m = PH.inbox(cd['y'], cd['x'], bx[None]); T = VV[n][f]['T']; mt = PH.inbox(T[:, 0], T[:, 1], bx[None]) & (T[:, 3] == 0)
            ma = PH.inbox(r['y'], r['x'], bx[None])
            s.append((T[mt, 5].max() if mt.any() else np.nan, cd['L'][m].max() if m.any() else np.nan, r['L'][ma].max() if ma.any() else np.nan))
        L.append('- %s %s: V %.1f -> %.1f; Lc %.1f -> %.1f; answer L %.1f -> %.1f' % (f, bx.astype(int).tolist(), s[0][0], s[1][0], s[0][1], s[1][1], s[0][2], s[1][2]))
open(OUT + '/task3_extra.md', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
