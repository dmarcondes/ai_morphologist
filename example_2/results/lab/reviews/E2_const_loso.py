"""E2_const: re-run of the lab's work/r2/pipe/loso.py logic (same calls to m3, run3, hyperlib, layout; read-only
imports, python3 -B) with output to /tmp/revE2/const/loso_rerun.txt, plus one extra row: the same chain applied to ALL
frames (stage-A fit without prior -> prior_from -> fit -> layout_from), to compare with the delivered prior_c8_A /
layout_c10_P that the 'all-frames estimates' column of the report uses.
python3 -B reviews/E2_const_loso.py k=v ...   (the c10 flags: norm_shown=true tie_v=true pred_r=true map_obj=true mines_rate=0.117)"""
import os, sys, json, pickle, numpy as np
for k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[k] = '1'
sys.dont_write_bytecode = True
sys.path.insert(0, 'work/r2/pipe'); import m3, run3, layout, hyperlib
over = {}
for a in sys.argv[1:]:
    k, v = a.split('=', 1); over[k] = json.loads(v)
C = pickle.load(open('work/r2/cache/o3.pkl', 'rb')); P = dict(C['P']); P.update(over); objs = C['objs']; fids = sorted(objs)
def fit(prior, sel): return {f: m3.fit_cand(objs[f], P, prior, None, 1, True) for f in sel}
out = []
def pr(s): print(s, flush=True); out.append(s)
pr('overrides: %s' % over)
resA = fit(None, fids); _, _, labA = run3.evaluate(resA, full=False)
def tri(res, sel):
    t, pred, lab = run3.evaluate({f: res[f] for f in sel}, full=False); return t.split('\n')[0], t.split('\n')[1], lab
rd = lambda v: [tuple(round(float(x), 2) for x in t) for t in v]
for S in ('morning', 'noon', 'afternoon', 'ALL'):
    held = [f for f in fids if run3.session(f) == S] if S != 'ALL' else fids; rest = [f for f in fids if run3.session(f) != S]
    prior = hyperlib.prior_from(resA, labA, rest); resP = fit(prior, fids); lay = hyperlib.layout_from(resP, rest)
    pr('held out: %s (%d frames)  prior a: %s  q: %s' % (S, len(held), rd(prior['a']), rd(prior['q'])))
    pr('   spacing law: miss %s  ans %s' % ({k: round(v, 3) for k, v in lay['miss'].items()}, {k: round(v, 3) for k, v in lay['ans'].items()}))
    a, b, _ = tri(resP, held); pr('   mixture alone:  ' + a.split('  morn')[0])
    lp = dict(layout.LP); lp.update(lay); resL = {}
    for f in held:
        Ln, info = layout.apply(resP[f]['y'], resP[f]['x'], resP[f]['L'], (512, 640), lp, True); resL[f] = dict(resP[f], L=Ln)
    a, b, _ = tri(resL, held); pr('   with the spacing law:  ' + a.split('  morn')[0] + '   ' + b)
open('/tmp/revE2/const/loso_rerun.txt', 'w').write('\n'.join(out) + '\n')
