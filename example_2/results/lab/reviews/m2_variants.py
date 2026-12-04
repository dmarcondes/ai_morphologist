"""Reviewer M round 2: variants of steps 4-8 of the final operator, from the cached candidate tables (m2_lib).
python3 reviews/m2_variants.py NAME ...   -> /tmp/revM2/variants.txt (appended)
 base     : the delivered operator
 type     : level-2 calibration and u_min by TYPE of candidate (own peak of the sensor / reading at a peak of the other)
 lamc     : prior of lambda as a compound count: lambda = (R + c(shape-1)) / (1 + rate_mines), c = 3.4
 prior34  : lamc + the priors of a and q given the weight of c = 3.4 candidates per mine (composite likelihood down-weighted)
 lambox   : prior of the number of mines from the boxes (Gamma(4.82, 0.594)) instead of the sites in view
 nolay    : sensors only
"""
import sys, re, pickle, numpy as np, multiprocessing as mp
sys.path.insert(0, 'reviews'); import m2_lib as ml
SRC = open(ml.ROOT + '/operators/final/model.py').read()
def patched(name, subs):
    s = SRC
    for a, b in subs:
        assert a in s, a; s = s.replace(a, b)
    import types; m = types.ModuleType('m2_patched_' + name); exec(compile(s, 'patched_' + name, 'exec'), m.__dict__); return m
TYPE_EVID = '''
def evidences(T, K, groups, names, P=PARAMS):
    n = len(T); nb = len(P['bands']); U = np.zeros((n, len(groups))); global UMC; UMC = np.zeros((n, len(groups)))
    for b in range(nb):
        inb = T[:, 4] == b; nin = int(inb.sum())
        if nin < 5: continue
        idx = np.nonzero(inb)[0]
        for gi in range(len(groups)):
            sel = inb & (T[:, 3] == gi)
            s = apply_law(fit_law(T[sel, 5 + gi], P) if sel.sum() >= 5 else None, T[inb, 5 + gi])
            for own in (True, False):
                sub = (T[idx, 3] == gi) if own else (T[idx, 3] != gi); ns = int(sub.sum())
                if ns == 0: continue
                sv = s[sub]; oo = np.argsort(-sv); v = np.zeros(ns); v[oo] = -np.log(np.arange(1, ns + 1) / ns)
                hi = sv >= P['s_ref']; c = max(hi.sum(), 1e-9) / ns / np.exp(-P['s_ref'])
                v[hi] = sv[hi] - np.log(max(c, 1e-6)); v[sv <= 0] = 0.0; v = np.maximum(v, 0)
                U[idx[sub], gi] = v; UMC[idx[sub], gi] = -np.log(max((v > 0).mean(), 1e-6))
    return U
'''
def make(name):
    if name == 'base' or name == 'nolay': return ml.M
    if name == 'type':
        s = SRC; i = s.index('def evidences('); j = s.index('# ---------------------------------------------------------------- step 4')
        s = s[:i] + TYPE_EVID + s[j:]
        s = s.replace("E = np.maximum(U - um[band], 0.0)", "E = np.maximum(U - UMC, 0.0)").replace("np.exp(np.clip((1 - a) * E + um[band], -60, 60))", "np.exp(np.clip((1 - a) * E + UMC, -60, 60))")
        import types; m = types.ModuleType('m2_patched_type'); exec(compile(s, 'patched_type', 'exec'), m.__dict__); return m
    lam_old = "lam = max(R + P['mines_shape'] - 1, 1e-3) / (1 + P['mines_rate'])"
    lam_new = "lam = max(R + 3.4 * (P['mines_shape'] - 1), 1e-3) / (1 + 0.399)"
    if name == 'lamc': return patched(name, [(lam_old, lam_new)])
    if name == 'prior34':
        return patched(name, [(lam_old, lam_new),
            ("sh, rt = P['prior_a'][k]; qa, qb = P['prior_q'][k]\n            a[k]", "sh, rt = P['prior_a'][k]; qa, qb = P['prior_q'][k]; sh = 1 + 3.4 * (sh - 1); rt = 3.4 * rt; qa = 1 + 3.4 * (qa - 1); qb = 1 + 3.4 * (qb - 1)\n            a[k]")])
    if name == 'lambox': return patched(name, [("mines_shape=5.39, mines_rate=0.399 / 3.4", "mines_shape=4.82, mines_rate=0.594 / 3.4")])
    raise ValueError(name)
_M = {}
def job(args):
    name, f = args
    if name not in _M: _M[name] = make(name)
    m = _M[name]; out, info = ml.detect_from_T(ml.cache()[f]['pk'].copy(), m.PARAMS, m, full=True)
    if name == 'nolay': out = np.column_stack([out[:, :2], info['L_sensor']])
    return f, out, info['L_sensor'], info['par']
if __name__ == '__main__':
    ml.cache(); fs = sorted(ml.cache())
    for name in sys.argv[1:]:
        with mp.get_context('fork').Pool(4) as p: res = p.map(job, [(name, f) for f in fs], chunksize=4)
        preds = {f: o for f, o, _, _ in res}; sens = {f: np.column_stack([o[:, :2], s]) for f, o, s, _ in res}
        pickle.dump(res, open('/tmp/revM2/var_%s.pkl' % name, 'wb'))
        line = '%-8s final %s | sensors only %s | at +0.5: %s' % (name, ml.fmt(*ml.score(preds)), ml.fmt(*ml.score(sens)), ml.fmt(*ml.score(preds, 0.5)))
        # at fixed numbers of false answers
        def at_fa(P_, n):
            sc = np.sort(np.concatenate([p[:, 2] for p in P_.values()]))[::-1]; lo, hi = -8.0, 12.0
            for _ in range(40):
                mid = (lo + hi) / 2; t, _b = ml.score(P_, mid)
                if t[2] > n: lo = mid
                else: hi = mid
            t, _b = ml.score(P_, hi); return '%d/%d@%d' % (t[0], t[1], t[2])
        line += ' | curve ' + ' '.join(at_fa(preds, n) for n in (45, 90, 138))
        print(line, flush=True); open('/tmp/revM2/variants.txt', 'a').write(line + '\n')
