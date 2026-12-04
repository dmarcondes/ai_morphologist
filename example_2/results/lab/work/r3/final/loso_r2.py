"""(copy of work/r2/pipe/loso.py that also saves the held-out answers of the round-2 operator -> work/r3/runs/loso_r2/full.pkl, and writes work/r3/tables/loso_r2_CACHE.txt)
Leave one session out: every parameter the model takes from the dev targets (prior of a_k, q_k; spacing law m,
sigma, eta) is estimated on two sessions and the third is answered with it. Compared with the all-frames estimate.
  python3 work/r2/pipe/loso.py CACHE [k=v ...]  ->  work/r2/tables/loso_CACHE.txt"""
import sys, json, pickle, numpy as np
sys.path.insert(0, 'work/r2/pipe'); import m3, run3, layout, hyperlib
cache = sys.argv[1]; over = {}
for a in sys.argv[2:]:
    k, v = a.split('=', 1); over[k] = json.loads(v)
C = pickle.load(open('work/r2/cache/%s.pkl' % cache, 'rb')); P = dict(C['P']); P.update(over); objs = C['objs']; fids = sorted(objs)
def fit(prior, sel): return {f: m3.fit_cand(objs[f], P, prior, None, 1, True) for f in sel}
out = []
def pr(s): print(s); out.append(s)
resA = fit(None, fids); _, _, labA = run3.evaluate(resA, full=False)
def tri(res, sel):
    t, pred, lab = run3.evaluate({f: res[f] for f in sel}, full=False); return t.split('\n')[0], t.split('\n')[1], lab
tot = {}; SAVE = {}
for S in ('morning', 'noon', 'afternoon'):
    held = [f for f in fids if run3.session(f) == S]; rest = [f for f in fids if run3.session(f) != S]
    prior = hyperlib.prior_from(resA, labA, rest); resP = fit(prior, fids); lay = hyperlib.layout_from(resP, rest)
    pr('held out: %s (%d frames)  prior a: %s  q: %s' % (S, len(held), [tuple(np.round(v, 2)) for v in prior['a']], [tuple(np.round(v, 2)) for v in prior['q']]))
    pr('   spacing law: miss %s  ans %s' % ({k: round(v, 3) for k, v in lay['miss'].items()}, {k: round(v, 3) for k, v in lay['ans'].items()}))
    a, b, _ = tri(resP, held); pr('   mixture alone:  ' + a.split('  morn')[0])
    lp = dict(layout.LP); lp.update(lay); resL = {}
    for f in held:
        Ln, info = layout.apply(resP[f]['y'], resP[f]['x'], resP[f]['L'], (512, 640), lp, True); resL[f] = dict(resP[f], L=Ln)
    SAVE.update({f: dict(y=np.asarray(resL[f]['y']), x=np.asarray(resL[f]['x']), L=np.asarray(resL[f]['L'])) for f in held}); a, b, _ = tri(resL, held); pr('   with the spacing law:  ' + a.split('  morn')[0] + '   ' + b)
open('work/r3/tables/loso_r2_%s.txt' % cache, 'w').write('\n'.join(out) + '\n')
import os; os.makedirs('work/r3/runs/loso_r2', exist_ok=True); pickle.dump(SAVE, open('work/r3/runs/loso_r2/full.pkl', 'wb'))
