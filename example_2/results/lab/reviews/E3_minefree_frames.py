"""Reviewer E3 helper: morning frames of the mine-free composites. Per frame: sites of the repaired layout in view that
have no box in the dev frame (still present in the composite), the round-3 object mixture's fitted mu and object count
(delivered model.infer, return_all, on fin2_minefree), answers by layout label (round 2 stored run / round 3), and the
answers on no box of the same dev frame (stored harness dev runs final_r2 / final_r3). Needs /tmp/revE3/minefree/repro.pkl.
  python3 -B reviews/E3_minefree_frames.py"""
import os, sys, pickle, importlib.util, numpy as np
sys.dont_write_bytecode = True
ROOT = '/lab'; OUT = '/tmp/revE3/minefree'
def load(path, name):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sys.modules[name] = m; sp.loader.exec_module(m); return m
ev = load(ROOT + '/work/lib/evalmines.py', 'e3_evalmines'); labels = load(ROOT + '/work/r3/labels.py', 'e3_labels')
M = load(ROOT + '/operators/final/model.py', 'e3_final_model'); lt = labels.layout('r3')
FIDS = ['f%04d' % i for i in range(1, 218)]; MF = FIDS[:75]
def session(f): n = int(f[1:]); return 'morning' if n <= 75 else ('noon' if n <= 158 else 'afternoon')
tg = {f: np.load(ROOT + '/data/%s/frame_target.npz' % f, allow_pickle=True) for f in FIDS}
C = pickle.load(open(ROOT + '/work/r3/cache/fin2_minefree.pkl', 'rb')); R = pickle.load(open(OUT + '/repro.pkl', 'rb'))['runs']
R2 = R['round 2 (stored harness run final_r2)']; R3 = R['round 3 (delivered model.infer on fin2_minefree)']
d2 = np.load(ROOT + '/work/r2/runs/final_r2/dev.npz'); d3 = np.load(ROOT + '/work/r2/runs/final_r3/dev.npz')
def devfa(z, f): return ev.count(np.asarray(z[f], float).reshape(-1, 3), float(z[f + '_thr']), tg[f]['boxes'].astype(float), [str(c) for c in tg[f]['classes']])['fa']
def lab3(f, A):
    if len(A) == 0: return np.zeros(4, int)
    l = labels.point_labels(f, A[:, 0], A[:, 1], tg[f]['boxes'].astype(float), 'r3')[0]
    return np.array([(l == 1).sum(), ((l == 2) | (l == 3)).sum(), (l == 0).sum(), (l == -1).sum()])
rows = []
for f in FIDS:
    out, info = M.infer(C['T'][f], C['names'], (512, 640), M.PARAMS, True); par = info['obj'] or {}
    reg = lt.registered(f); siv = lt.sites_in_view(f) if reg else []; unb = sum(not s['boxed'] for s in siv)
    rows.append(dict(f=f, s=session(f), reg=reg, unboxed=unb, nbox=len(tg[f]['boxes']), mu=par.get('mu', np.nan), nobj=len(out),
                     l2=lab3(f, R2[f]), l3=lab3(f, R3[f]), dev2=devfa(d2, f), dev3=devfa(d3, f)))
print('morning frames with any answer in round 2 or 3 (columns: registered, layout sites in view without a box, boxes in the dev frame, '
      'round-3 fitted mu on the composite, round-2 answers unboxed mine/covered/no mine/unreg, round-3 same, dev-frame answers on no box r2 -> r3)')
for r in rows:
    if r['s'] == 'morning' and (r['l2'].sum() or r['l3'].sum()):
        print('  %s reg %d | unboxed sites in view %2d | boxes %2d | mu %5.1f | r2 %-10s | r3 %-10s | dev no box %d -> %d' % (
            r['f'], r['reg'], r['unboxed'], r['nbox'], r['mu'], '/'.join(map(str, r['l2'])), '/'.join(map(str, r['l3'])), r['dev2'], r['dev3']))
for s in ('morning', 'noon', 'afternoon'):
    S = [r for r in rows if r['s'] == s and r['reg']]
    print('%s (registered frames %d): median unboxed sites in view %.0f (mean %.1f); median boxes %.0f; round-3 mu on composites: median %.2f, share > 1: %.2f, > 5: %.2f' % (
        s, len(S), np.median([r['unboxed'] for r in S]), np.mean([r['unboxed'] for r in S]), np.median([r['nbox'] for r in S]),
        np.nanmedian([r['mu'] for r in S]), np.mean([r['mu'] > 1 for r in S]), np.mean([r['mu'] > 5 for r in S])))
for nm, k in (('round 2', 'l2'), ('round 3', 'l3')):
    S = [r for r in rows if r['s'] == 'morning']; withm = [r for r in S if r[k][0] > 0]
    print('%s morning: answers on no mine %d, of them in frames that also carry an answer on an unboxed mine %d (%d frames); answers on no mine in frames without one %d' % (
        nm, sum(r[k][2] for r in S), sum(r[k][2] for r in withm), len(withm), sum(r[k][2] for r in S if r[k][0] == 0)))
S = [r for r in rows if r['s'] == 'morning']
hi = [r for r in S if r['mu'] > 5]; lo = [r for r in S if not r['mu'] > 5]
for nm, G in (('mu > 5', hi), ('mu <= 5', lo)):
    print('round 3 morning frames with %s: %d frames; round-3 answers %d (unboxed mine %d, no mine %d, unreg %d); round-2 answers in the same frames %d (unboxed mine %d, no mine %d, unreg %d)' % (
        nm, len(G), sum(r['l3'].sum() for r in G), sum(r['l3'][0] for r in G), sum(r['l3'][2] for r in G), sum(r['l3'][3] for r in G),
        sum(r['l2'].sum() for r in G), sum(r['l2'][0] for r in G), sum(r['l2'][2] for r in G), sum(r['l2'][3] for r in G)))
print('dev frames, morning answers on no box: round 2 %d, round 3 %d' % (sum(r['dev2'] for r in S), sum(r['dev3'] for r in S)))
