"""Part 2 evaluation: /tmp/revM2/ringlr/runs/*.pkl -> part2_table.md. Usage: python m2_ringlr_eval.py"""
import os, glob, pickle, importlib.util, numpy as np
LAB = '/lab'; OUT = '/tmp/revM2/ringlr'
sp = importlib.util.spec_from_file_location('ev', LAB + '/work/lib/evalmines.py'); EV = importlib.util.module_from_spec(sp); sp.loader.exec_module(EV)
SN = ['morning', 'noon', 'afternoon']; FA_T = (45, 90, 138, 200)
def session(fi): return 0 if fi <= 75 else (1 if fi <= 158 else 2)

TG = {}
def target(f):
    if f not in TG:
        t = np.load(f'{LAB}/data/{f}/frame_target.npz', allow_pickle=True); TG[f] = (np.asarray(t['boxes'], float).reshape(-1, 4), t['classes'])
    return TG[f]

def served(f, rows):
    """greedy matching is in score order, so thresholding keeps a prefix: one match at -inf gives every threshold"""
    b, cl = target(f); c = EV.count(rows, -np.inf, b, cl); kept = c['kept']; a = c['assign']
    ap = np.array([str(x).startswith('ap') for x in cl], bool)
    kind = np.where(a < 0, 0, np.where(ap[np.maximum(a, 0)], 1, 2))     # 0 false answer, 1 AP hit, 2 AT hit
    return kept[:, 2], kind, int(ap.sum()), int((~ap).sum())

def evaluate(runs, var, which):
    S = []; K = []; nap = nat = 0; per = np.zeros((3, 3), int); tot0 = np.zeros(3, int)
    for f, r in runs.items():
        if var not in r: return None
        rows = r[var][which]; s, k, a, t = served(f, rows); S.append(s); K.append(k); nap += a; nat += t
        m = s >= 0; ss = session(int(f[1:]))
        per[ss] += [a - ((k == 1) & m).sum(), t - ((k == 2) & m).sum(), ((k == 0) & m).sum()]
    S = np.concatenate(S); K = np.concatenate(K); o = np.argsort(-S, kind='stable'); S = S[o]; K = K[o]
    cfa = np.cumsum(K == 0); cap = np.cumsum(K == 1); cat = np.cumsum(K == 2)
    res = dict(t0=per.sum(0), per=per, sweep={})
    for T in FA_T:
        # lowest threshold with exactly T false answers: keep everything scoring above the (T+1)-th false answer
        idx = np.nonzero(cfa <= T)[0]
        if len(idx) == 0 or cfa[idx[-1]] != T: res['sweep'][T] = None; continue
        j = idx[-1]; jf = np.nonzero(K == 0)[0]; hi = np.nonzero(cfa == T)[0][0]   # j = last prefix with T, hi = first
        res['sweep'][T] = (nap - cap[j], nat - cat[j], nap - cap[hi], nat - cat[hi])
    return res

def sweep_at(runs, var, which, targets):
    S = []; K = []; nap = nat = 0
    for f, r in runs.items():
        s, k, a, t = served(f, r[var][which]); S.append(s); K.append(k); nap += a; nat += t
    S = np.concatenate(S); K = np.concatenate(K); o = np.argsort(-S, kind='stable'); K = K[o]
    cfa = np.cumsum(K == 0); cap = np.cumsum(K == 1); cat = np.cumsum(K == 2); out = []
    for T in targets:
        idx = np.nonzero(cfa <= T)[0]
        if len(idx) == 0 or cfa[idx[-1]] != T: out.append(None); continue
        j = idx[-1]; out.append((int(nap - cap[j]), int(nat - cat[j])))
    return out

def fa_at(runs, var, which, thr):
    n = 0
    for f, r in runs.items():
        s, k, _, _ = served(f, r[var][which]); n += int(((k == 0) & (s >= thr)).sum())
    return n

def main():
    base_p, base_i = pickle.load(open('/tmp/revM2/base_full.pkl', 'rb'))
    allruns = {os.path.basename(p)[:-4]: pickle.load(open(p, 'rb')) for p in sorted(glob.glob(f'{OUT}/runs/f*.pkl'))}
    for f, r in allruns.items():
        r['BASE'] = (np.asarray(base_p[f], float), np.column_stack([base_i[f]['ob'][:, 0], base_i[f]['ob'][:, 1], base_i[f]['L_sensor']]))
    L = []
    # REF check
    ref = [f for f in allruns if 'REF' in allruns[f]]; bad = 0
    for f in ref:
        for w in (0, 1):
            a = allruns[f]['REF'][w]; b = allruns[f]['BASE'][w]
            A = a[np.lexsort((a[:, 1], a[:, 0], a[:, 2]))]; B = b[np.lexsort((b[:, 1], b[:, 0], b[:, 2]))]
            bad += int(A.shape != B.shape or np.abs(A - B).max() > 1e-6)
    L.append(f'REF (copy, ref form) against the delivered operator: {len(ref)} frames compared (final and sensor rows, up to order of tied rows), {bad} differ.\n')
    sub = ['f%04d' % i for i in range(1, 218, 3)]
    for var in ('H1E', 'H1'):
        have = [f for f in sub if f in allruns and var in allruns[f]]
        L.append(f'{var}: {len(have)} of {len(sub)} subset frames computed')
    vars_ = [v for v in ('BASE', 'H1E', 'H1') if all(f in allruns and v in allruns[f] for f in sub)]
    runs = {f: allruns[f] for f in sub if f in allruns}
    if len(runs) == len(sub):
        L += ['\n### Subset f0001, f0004, ..., f0217 (73 frames)\n',
              '| variant | output | AP / AT / FA at 0 (sum) | morning | noon | afternoon | (AP, AT) at FA = base FA at 0 | (AP, AT) at FA = base FA at +1.5 |', '|---|---|---|---|---|---|---|---|']
        for which, lab in ((0, 'final'), (1, 'sensors only')):
            T = [fa_at(runs, 'BASE', which, 0.0), fa_at(runs, 'BASE', which, 1.5)]
            for var in vars_:
                r = evaluate(runs, var, which); sw = sweep_at(runs, var, which, T)
                tr = lambda v: '%d / %d / %d' % tuple(v)
                L.append(f'| {var} | {lab} | {tr(r["t0"])} ({sum(r["t0"])}) | ' + ' | '.join(tr(r['per'][s]) for s in range(3)) + ' | ' +
                         ' | '.join(('FA %d: -' % t) if x is None else ('FA %d: %d / %d' % (t, *x)) for t, x in zip(T, sw)) + ' |')
    # extra: frames with every variant (early, morning-only frames)
    full = [f for f in allruns if all(v in allruns[f] for v in ('REF', 'L0', 'H1', 'H1E', 'H12E', 'H1E_x'))]
    if full:
        runs = {f: allruns[f] for f in full}
        L += [f'\n### All variants on the {len(full)} frames computed before the scope cut ({full[0]}-{full[-1]}, morning session only)\n',
              '| variant | final: AP / AT / FA at 0 | sensors only: AP / AT / FA at 0 |', '|---|---|---|']
        for var in ('BASE', 'REF', 'L0', 'H1', 'H1E', 'H12E', 'H1E_x'):
            a = evaluate(runs, var, 0)['t0']; b = evaluate(runs, var, 1)['t0']
            L.append(f'| {var} | {a[0]} / {a[1]} / {a[2]} ({sum(a)}) | {b[0]} / {b[1]} / {b[2]} ({sum(b)}) |')
    txt = '\n'.join(L); open(f'{OUT}/part2_table.md', 'w').write(txt + '\n'); print(txt)

if __name__ == '__main__':
    main()
