"""Reviewer M r3, JPEG tasks 3 and 4 (analysis). Reads /tmp/revM3/jpeg/stress.pkl (reviews/m3_jpeg_stress_run.py),
the str_vis_jpeg_{cap,R} caches (read only), /tmp/revM3/cand.pkl and organiser_runs/round_3/outputs.
-> /tmp/revM3/jpeg/task3.md, task4.md"""
import os, sys, pickle, importlib.util
import numpy as np
ROOT = '/lab'; OUT = '/tmp/revM3/jpeg'
def load(path, name):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sys.modules[name] = m; sp.loader.exec_module(m); return m
PH = load(ROOT + '/reviews/m3_jpeg_phase.py', 'm3j_phase'); ev = load(ROOT + '/work/lib/evalmines.py', 'm3j_ev')
FIDS = PH.FIDS; F3 = FIDS[::3]; RADII = PH.RADII
def session(f): n = int(f[1:]); return 'morning' if n <= 75 else ('noon' if n <= 158 else 'afternoon')
def variant(name, S):
    """per frame: answers (y, x, L, r, band), candidate table T"""
    V = {}
    if name.startswith('lab_'):
        C = pickle.load(open(ROOT + '/work/r3/cache/str_vis_jpeg_%s.pkl' % name[4:], 'rb'))
        for f, r in S[name].items():
            V[f] = dict(A=np.column_stack([r['y'], r['x'], r['L'], r['r'], r['band']]), T=C['T'][f], par=r['par'])
    else:
        for f, r in S['final'].items():
            T = r['T']; V[f] = dict(A=np.column_stack([r['out'], r['r'], T[r['decider'], 4]]), T=T, par=r['par'])
    return V
def errs(V):
    out = {}
    for f, d in V.items():
        B, cl = PH.targets(f); c = ev.count(d['A'][:, :3], 0.0, B, cl); kept = d['A'][d['A'][:, 2] >= 0]
        out[f] = dict(c=c, fa=kept[c['assign'] < 0], hit=kept[c['assign'] >= 0], at_miss=[j for j in range(len(B)) if not c['taken'][j] and not cl[j].startswith('ap')], B=B, cl=cl)
    return out
def rdist(r):
    return ' '.join('%.2f:%d' % (x, (np.abs(np.asarray(r) - x) < 1e-3).sum()) for x in RADII if (np.abs(np.asarray(r) - x) < 1e-3).sum())
def cen(y, x):   # share at block-centre phases (y mod 8, x mod 8 in {3, 4})
    y = np.asarray(y).astype(int) % 8; x = np.asarray(x).astype(int) % 8; return float(np.mean(np.isin(y, (3, 4)) & np.isin(x, (3, 4)))) if len(y) else np.nan
def bnd(y, x):   # share with y or x mod 8 in {7, 0}
    y = np.asarray(y).astype(int) % 8; x = np.asarray(x).astype(int) % 8; return float(np.mean(np.isin(y, (7, 0)) | np.isin(x, (7, 0)))) if len(y) else np.nan
def describe(L, lab, P):
    d = PH.chi(P[:, 0], P[:, 1]) if len(P) else PH.chi([], [])
    L.append('- %s: n=%d; radius %s; band %s; chi2(8x8)=%.1f dof 63 p=%.2g max cell ratio %.2f at %s; block-centre share %.3f (uniform 0.0625); boundary-phase share %.3f (uniform 0.4375)'
             % (lab, len(P), rdist(P[:, 3]) if len(P) else '', np.bincount(P[:, 4].astype(int), minlength=4).tolist() if len(P) else '', d['chi2'], d['pval'], d['maxr'], d['cell'], cen(P[:, 0], P[:, 1]) if len(P) else np.nan, bnd(P[:, 0], P[:, 1]) if len(P) else np.nan))
def strongest(V, b, n=200):
    P = []
    for f, d in V.items():
        T = d['T']; B, _ = PH.targets(f); m = (T[:, 3] == 0) & (T[:, 4] == b) & ~PH.inbox(T[:, 0], T[:, 1], B)
        t = T[m]; t = t[np.argsort(-t[:, 5])][:n]; P.append(np.column_stack([t[:, 0], t[:, 1], t[:, 5], t[:, 2], t[:, 4]]))
    return np.concatenate(P)
def nhi(T, k, b, thr=4.0): return int(((T[:, 3] == k) & (T[:, 4] == b) & (T[:, 5 + k] >= thr)).sum())
def parstr(p):
    out = {}
    for k in ('a', 'q'):
        if isinstance(p, dict) and k in p: out[k] = np.round(np.asarray(p[k], float).ravel(), 3).tolist()
    return out
if __name__ == '__main__':
    S = pickle.load(open(OUT + '/stress.pkl', 'rb')); L = ['# Task 3: R4 stress row, vis_jpeg (JPEG-40), FIDS[::3] (73 frames)', '',
        'scripts: reviews/m3_jpeg_stress_run.py (compute), reviews/m3_jpeg_stress_an.py (this table). lab_cap = lab.run(str_vis_jpeg_cap, cfg_g_base); lab_R = lab.run(str_vis_jpeg_R, cfg_g_mR); final = operators/final model.detect(jpeg40, lwir, PARAMS, True).',
        'cache check (staging candidates recomputed vs str_ cache): %s' % S['chk'], '']
    VV = {n: variant(n, S) for n in ('lab_cap', 'lab_R', 'final')}; EE = {n: errs(V) for n, V in VV.items()}
    for n in VV:
        E = EE[n]; tri = np.sum([[e['c']['ap_miss'], e['c']['at_miss'], e['c']['fa']] for e in E.values()], 0)
        L += ['## %s: %d / %d / %d' % (n, *tri), '']
        FA = np.concatenate([e['fa'] for e in E.values()]); HIT = np.concatenate([e['hit'] for e in E.values()])
        describe(L, 'answers on no box', FA); describe(L, 'matched answers', HIT)
        L.append('- answers on no box by session: %s' % {s: int(sum(len(E[f]['fa']) for f in E if session(f) == s)) for s in ('morning', 'noon', 'afternoon')})
        for b in (0, 1): describe(L, '200 strongest visible peaks outside boxes per frame, band %d' % b, strongest(VV[n], b))
        L.append('')
    # extra errors of R vs cap
    A, B = EE['lab_cap'], EE['lab_R']; xf = []; lost = []; xm = []
    for f in F3:
        for p in B[f]['fa']:
            if not len(A[f]['fa']) or np.hypot(A[f]['fa'][:, 0] - p[0], A[f]['fa'][:, 1] - p[1]).min() > 3: xf.append((f, *p))
        for p in A[f]['fa']:
            if not len(B[f]['fa']) or np.hypot(B[f]['fa'][:, 0] - p[0], B[f]['fa'][:, 1] - p[1]).min() > 3: lost.append((f, *p))
        for j in set(B[f]['at_miss']) - set(A[f]['at_miss']): xm.append((f, j, B[f]['B'][j], B[f]['cl'][j]))
    L += ['## lab_R minus lab_cap', '', '- answers on no box in R with no cap answer on no box within 3 px: %d; cap ones with no R one within 3 px: %d; AT missed in R not in cap: %d; AT missed in cap not in R: %d'
          % (len(xf), len(lost), len(xm), sum(len(set(A[f]['at_miss']) - set(B[f]['at_miss'])) for f in F3))]
    XF = np.array([x[1:] for x in xf]) if xf else np.zeros((0, 5)); describe(L, 'R-only answers on no box', XF)
    L.append('- R-only answers on no box by session: %s; frames: %s' % ({s: sum(session(x[0]) == s for x in xf) for s in ('morning', 'noon', 'afternoon')}, sorted(set(x[0] for x in xf))))
    L.append('- R-only answers (frame, y, x, L, r, band, y%8, x%8): ' + '; '.join('%s %d %d %.1f %.2f %d %d %d' % (x[0], x[1], x[2], x[3], x[4], x[5], int(x[1]) % 8, int(x[2]) % 8) for x in xf))
    L.append('- AT missed only in R (frame, box, class, box height x width): ' + '; '.join('%s %s %s %dx%d' % (f, b.astype(int).tolist(), c, b[2] - b[0], b[3] - b[1]) for f, j, b, c in xm))
    L.append('- AT missed only in R by session: %s' % {s: sum(session(x[0]) == s for x in xm) for s in ('morning', 'noon', 'afternoon')})
    # per-frame features
    fx = set(x[0] for x in xf) | set(x[0] for x in xm); L += ['', '### per-frame features (frames with an R-only error vs the other sampled frames; means)', '',
        '| group | n frames | V cand >=4 nats b0/b1/b2/b3 (cap tables) | same (R tables) | Th cand >=4 b0..b3 (R) | n V peaks (R/cap) |', '|---|---|---|---|---|---|']
    for g, fl in (('with R-only error', [f for f in F3 if f in fx]), ('others', [f for f in F3 if f not in fx])):
        c = np.mean([[nhi(VV['lab_cap'][f]['T'], 0, b) for b in range(4)] for f in fl], 0); r = np.mean([[nhi(VV['lab_R'][f]['T'], 0, b) for b in range(4)] for f in fl], 0)
        t = np.mean([[nhi(VV['lab_R'][f]['T'], 1, b) for b in range(4)] for f in fl], 0)
        L.append('| %s | %d | %s | %s | %s | %.0f/%.0f |' % (g, len(fl), '/'.join('%.1f' % v for v in c), '/'.join('%.1f' % v for v in r), '/'.join('%.1f' % v for v in t),
                 np.mean([(VV['lab_R'][f]['T'][:, 3] == 0).sum() for f in fl]), np.mean([(VV['lab_cap'][f]['T'][:, 3] == 0).sum() for f in fl])))
    L += ['', 'fitted par of frames with an R-only error (cap -> R): ']
    for f in sorted(fx): L.append('- %s %s: cap %s | R %s | R-only FA %d, AT lost %d' % (f, session(f), parstr(VV['lab_cap'][f]['par']), parstr(VV['lab_R'][f]['par']), sum(x[0] == f for x in xf), sum(x[0] == f for x in xm)))
    L += ['', 'par of all sampled frames, mean (cap / R): ']
    for k in ('a', 'q'):
        try:
            pc = np.mean([np.asarray(VV['lab_cap'][f]['par'][k], float).ravel() for f in F3], 0); pr = np.mean([np.asarray(VV['lab_R'][f]['par'][k], float).ravel() for f in F3], 0)
            pcx = np.mean([np.asarray(VV['lab_cap'][f]['par'][k], float).ravel() for f in fx], 0); prx = np.mean([np.asarray(VV['lab_R'][f]['par'][k], float).ravel() for f in fx], 0)
            L.append('- %s: all cap %s R %s; error frames cap %s R %s' % (k, np.round(pc, 3).tolist(), np.round(pr, 3).tolist(), np.round(pcx, 3).tolist(), np.round(prx, 3).tolist()))
        except Exception as e: L.append('- %s: %r' % (k, e))
    open(OUT + '/task3.md', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
    # task 4: delivered operator, frames as given, organiser outputs
    L = ['# Task 4: delivered operator, frames as given (organiser_runs/round_3/outputs; radius from m3_lib run_all on /tmp/revM3/cand.pkl)', '', 'script: reviews/m3_jpeg_stress_an.py', '']
    LIB = load(ROOT + '/reviews/m3_lib.py', 'm3j_lib'); preds, infos = LIB.run_all(full=True); FA = []; HIT = []; nd = 0
    for f in FIDS:
        o = np.load(ROOT + '/organiser_runs/round_3/outputs/%s.npz' % f)['mines']; p = preds[f]; inf = infos[f]
        if len(p) != len(o) or (len(p) and np.abs(p - o).max() > 1e-3): nd += 1
        A4 = np.column_stack([p, inf['r'], inf['T'][inf['decider'], 4]]) if len(p) else np.zeros((0, 5))
        Bx, cl = PH.targets(f); c = ev.count(o, 0.0, Bx, cl); kept = A4[A4[:, 2] >= 0]
        FA.append(kept[c['assign'] < 0]); HIT.append(kept[c['assign'] >= 0])
    FA = np.concatenate(FA); HIT = np.concatenate(HIT); L.append('- frames where the cache inference differs from the organiser output: %d' % nd)
    describe(L, 'answers on no box', FA); describe(L, 'matched answers', HIT)
    for nm, P in (('answers on no box', FA), ('matched', HIT)): L += ['8x8 counts, %s:' % nm, PH.grid(PH.chi(P[:, 0], P[:, 1])['H']), '']
    open(OUT + '/task4.md', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
