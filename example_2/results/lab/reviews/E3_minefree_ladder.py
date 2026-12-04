"""Reviewer E3 helper: the ladder of reports/FINAL_REPORT.md section 7 (steps 0-10) on the mine-free and few-mine composites.
Copy of the logic of work/r3/final/ladder_instr.py (configurations cfg_ladder_inf_0..6, g_base, final3, final4, final5;
steps 0-7 on the base statistics, 8-10 on the registered statistics), but on the lab's existing caches
base_minefree / fin2_minefree and base_fewmine / fin2_fewmine (no cache is built or written), nproc 2.
Read-only on the lab; writes /tmp/revE3/minefree/ladder_SET.pkl.
  python3 -B reviews/E3_minefree_ladder.py minefree [fewmine]"""
import os, sys, pickle, importlib.util, numpy as np
sys.dont_write_bytecode = True
ROOT = '/lab'; OUT = '/tmp/revE3/minefree'; os.makedirs(OUT, exist_ok=True)
def load(path, name):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sys.modules[name] = m; sp.loader.exec_module(m); return m
lab = load(ROOT + '/work/r3/lab.py', 'lab'); labels = load(ROOT + '/work/r3/labels.py', 'e3_labels')
STEPS = [('0 round 2', 'ladder_inf_0', 'base'), ('1 R3 unit/priors', 'ladder_inf_1', 'base'), ('2 tail shape', 'ladder_inf_2', 'base'),
         ('3 object posterior', 'ladder_inf_3', 'base'), ('4 R8 visible placement', 'ladder_inf_4', 'base'), ('5 R6 laws, old gate', 'ladder_inf_5', 'base'),
         ('6 test at 5%', 'ladder_inf_6', 'base'), ('7 exponential prior', 'g_base', 'base'), ('8 registration', 'final3', 'fin2'),
         ('9 pattern probability', 'final4', 'fin2'), ('10 R8 removed (= final)', 'final5', 'fin2')]
cfgs = {cn: pickle.load(open(ROOT + '/work/r3/cache/cfg_%s.pkl' % cn, 'rb')) for _, cn, _ in STEPS}
T = lab.targets()
for st in sys.argv[1:]:
    caches = {k: lab.load_cache('%s_%s' % (k, st)) for k in ('base', 'fin2')}; out = {}; prev = None
    print('== set %s (%d frames)' % (st, len(caches['base']['T'])), flush=True)
    for nm, cn, ck in STEPS:
        C = caches[ck]; fids = sorted(C['T']); res = lab.run(C, cfgs[cn], 2, fids=fids)
        _, E = lab.errors_set(res, C); _, Es = lab.errors_set(res, C, 'L_sensor')
        ses = np.array([lab.SE.index(lab.session(f)) for f in fids]); law = sum(bool(res[f]['spacing'].get('applied')) for f in fids)
        bys = lambda X: '  '.join('%s %d/%d/%d' % ((lab.SE[s],) + tuple(X[ses == s].sum(0))) for s in range(3))
        line = '%-26s sensors only %d/%d/%d [%s] | final %d/%d/%d [%s] | law applied in %d frames' % ((nm,) + tuple(Es.sum(0)) + (bys(Es),) + tuple(E.sum(0)) + (bys(E), law))
        ans = {f: np.column_stack([res[f]['y'], res[f]['x'], res[f]['L']])[res[f]['L'] >= 0] for f in fids}
        if st == 'minefree':
            sp = np.zeros((3, 4), int)
            for i, f in enumerate(fids):
                A = ans[f]
                if len(A) == 0: continue
                l = labels.point_labels(f, A[:, 0], A[:, 1], T[f][0], 'r3')[0]; sp[ses[i]] += [(l == 1).sum(), ((l == 2) | (l == 3)).sum(), (l == 0).sum(), (l == -1).sum()]
            line += ' | morning split unboxed mine/covered box/no mine/unregistered %s' % '/'.join(map(str, sp[0]))
            line += ' | morning frames with an answer %d' % sum(len(ans[f]) > 0 for i, f in enumerate(fids) if ses[i] == 0)
            if prev is not None:
                d = E[:, 2] - prev[:, 2]; m = ses == 0; o = np.argsort(-np.abs(d * m))[:4]
                line += ' | morning change vs step before %+d (largest: %s)' % (d[m].sum(), ', '.join('%s %+d' % (fids[i], d[i]) for i in o if d[i] != 0 and m[i]))
        if prev is not None and len(fids) == 217:
            b = lab.boot(prev, E); line += ' | vs step before: no box %+d +- %.1f' % (b['D'][3], b['sd'][3])
        print(line, flush=True); out[nm] = dict(E=E, Es=Es, fids=fids, ans=ans, law=law, sp=sp if st == 'minefree' else None); prev = E
    pickle.dump(out, open(OUT + '/ladder_%s.pkl' % st, 'wb'))
    if st == 'minefree':   # step 0 against the stored round-2 operator run, step 10 against the delivered run
        z = np.load(ROOT + '/work/r2/runs/final_r2/minefree.npz'); z3 = np.load(ROOT + '/work/r2/runs/final_r3/minefree.npz')
        for nm, zz in ((STEPS[0][0], z), (STEPS[-1][0], z3)):
            A = out[nm]['ans']; nd = 0
            for f in A:
                B = np.asarray(zz[f], float).reshape(-1, 3); B = B[B[:, 2] >= 0]
                a = A[f][np.lexsort((A[f][:, 1], A[f][:, 0]))]; b = B[np.lexsort((B[:, 1], B[:, 0]))]
                nd += not (a.shape == b.shape and (a.size == 0 or np.abs(a - b).max() < 1e-4))
            print('answers of step "%s" vs stored harness run: frames with different answers %d of 217' % (nm, nd))
