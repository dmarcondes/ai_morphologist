"""Reviewer M, round 3: the object mixture with mu integrated out instead of plugged in at its MAP.
  python3 reviews/m3_mu.py run      -> /tmp/revM3/mu/runs.pkl   (dev + composites, delivered / A / B; 2 processes)
  python3 reviews/m3_mu.py tables   -> /tmp/revM3/mu/tables.txt
  python3 reviews/m3_mu.py analytic -> /tmp/revM3/mu/analytic.txt
Variant A: the delivered object_posterior (same list laws, same two EM fits, same a, q, z), final log-odds
  L_j = logit E[rho_j(mu) | data], p(mu | data) ~ exp(-rate mu) mu^(shape-1) prod_k (1 - mu/m + mu/m LR_k), on a grid.
Variant B: the same, and the weights 1 - rho of the second list law use the integrated rho of the first fit."""
import os, sys, pickle
for k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[k] = '1'
import numpy as np
from scipy.special import logsumexp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m3_lib as L3
ROOT = L3.ROOT; OUT = '/tmp/revM3/mu'; os.makedirs(OUT, exist_ok=True)
MA = L3.load(ROOT + '/operators/final/model.py', 'm3mu_model_A')
MB = L3.load(ROOT + '/operators/final/model.py', 'm3mu_model_B')
M0 = L3.M

def em_fit(z, m, P, fixed=None):
    """the delivered fit() of object_posterior (copied); fixed=(a, q): a, q held (analytic table)"""
    sh, rt = P['obj_prior_a']; qa, qb = P['obj_prior_q']; ms, mr = P['mines']
    a = 0.3; q = 0.8; pi = 10.0 / max(m, 1); rho = np.zeros(m)
    if fixed: a, q = fixed
    for it in range(200):
        shown = q * a * np.exp(np.clip((1 - a) * z, -60, 60)); tot = shown + (1 - q)
        new = 1 / (1 + (1 - pi) / pi / np.maximum(tot, 1e-300)); w = new * shown / tot
        if not fixed:
            a = min(max((w.sum() + sh - 1) / max((w * z).sum() + rt, 1e-9), 1e-3), 1.0)
            q = min(max((w.sum() + qa - 1) / (new.sum() + qa + qb - 2), 0.02), 0.999)
        mu = max(new.sum() + ms - 1, 1e-3) / (1 + mr); pi = float(np.clip(mu / max(m, 1), 1e-6, 0.5))
        d = np.abs(new - rho).max(); rho = new
        if d < P['tol'] and it > 5: break
    shown = q * a * np.exp(np.clip((1 - a) * z, -60, 60))
    return np.log(shown + (1 - q)) + np.log(pi / (1 - pi)), dict(a=a, q=q, mu=float(mu), pi=pi, iters=it + 1)

NG = 1201
def mu_grid(mu_map, m, n=None):
    hi = min(max(60.0, 4 * mu_map + 20), 0.5 * m)          # pi <= 0.5 as in the delivered clip
    t = np.linspace(0, 1, n or NG); return hi * t ** 3     # fine near 0

def integrated(lnLR, m, P, mu_map, n=None):
    """logit E[rho_j(mu) | data] and the posterior of mu. The posterior weights in log space; rho_j(mu) and
    1 - rho_j(mu) are each summed directly (both positive, so the logit keeps its relative precision at both ends)."""
    ms, mr = P['mines']; g = mu_grid(mu_map, m, n); pi = g / m; LR = np.exp(np.minimum(lnLR, 700))
    A = np.log1p(pi[:, None] * (LR[None, :] - 1))                       # log(1 - pi + pi LR_k), grid x objects
    lpost = -mr * g + A.sum(1)
    if ms != 1: lpost = lpost + (ms - 1) * np.log(np.maximum(g, 1e-300))
    wq = np.zeros(len(g)); dg = np.diff(g); wq[:-1] += dg / 2; wq[1:] += dg / 2   # trapezoid weights
    with np.errstate(divide='ignore'):
        lw = lpost + np.log(wq)
    w = np.exp(lw - lw.max()); w /= w.sum()
    den = np.exp(A)                                                    # 1 - pi + pi LR
    Er = (w[:, None] * (pi[:, None] * LR[None, :] / den)).sum(0); E1 = (w[:, None] * ((1 - pi)[:, None] / den)).sum(0)
    with np.errstate(divide='ignore'):
        Lo = np.log(Er) - np.log(E1)
    return Lo, dict(mu_mean=float((w * g).sum()), mu_sd=float(np.sqrt(max((w * g * g).sum() - (w * g).sum() ** 2, 0))))

def object_posterior_int(Mx, P=M0.PARAMS, both=False):
    m = len(Mx)
    if m < 5: return np.full(m, -20.0), {}
    z1 = M0.apply_law(M0.fit_law(Mx, P), Mx); L1, p1 = em_fit(z1, m, P)
    if both:
        lnLR1 = L1 - np.log(p1['pi'] / (1 - p1['pi'])); L1, _ = integrated(lnLR1, m, P, p1['mu'])
    z = M0.apply_law(M0.fit_law_w(Mx, 1 - 1 / (1 + np.exp(-np.clip(L1, -50, 50))), P), Mx)
    Lp, par = em_fit(z, m, P); lnLR = Lp - np.log(par['pi'] / (1 - par['pi']))
    Li, ip = integrated(lnLR, m, P, par['mu']); par = dict(par, L_plugin=Lp, L_int=Li, **ip)
    return Li, par
MA.object_posterior = lambda Mx, P=M0.PARAMS: object_posterior_int(Mx, P, False)
MB.object_posterior = lambda Mx, P=M0.PARAMS: object_posterior_int(Mx, P, True)
MODELS = dict(D=M0, A=MA, B=MB)

# ------------------------------------------------------------------ runs
_G = {}
def _job(args):
    key, s, f = args; C = _G[s]; T = C[f] if s == 'dev' else C['T'][f]
    out, info = MODELS[key].infer(T.copy(), ['V', 'Th'], (512, 640), M0.PARAMS, True)
    return (key, s, f), dict(out=out, Lo=info['L_sensor'], pos=info['pos'], obj=info['obj'])
def run():
    import multiprocessing as mp
    _G['dev'] = L3.cache(); _G['few'] = pickle.load(open(ROOT + '/work/r3/cache/fin2_fewmine.pkl', 'rb')); _G['free'] = pickle.load(open(ROOT + '/work/r3/cache/fin2_minefree.pkl', 'rb'))
    jobs = [(k, s, f) for k in 'DAB' for s in ('dev', 'few', 'free') for f in (L3.FIDS if s == 'dev' else sorted(_G[s]['T']))]
    with mp.get_context('fork').Pool(2) as p: R = dict(p.map(_job, jobs, chunksize=8))
    pickle.dump(dict(R=R, few_boxes=_G['few']['boxes'], free_boxes=_G['free']['boxes']), open(OUT + '/runs.pkl', 'wb')); print('done', len(R))

# ------------------------------------------------------------------ tables
def tables():
    D = pickle.load(open(OUT + '/runs.pkl', 'rb')); R = D['R']; out = []
    def pr(s=''): print(s); out.append(s)
    ev = L3.ev
    def cnt(key, s, f):
        o = R[(key, s, f)]['out']
        if s == 'dev': B, cl = L3.targets(f)
        else: B, cl = D[s + '_boxes'][f]
        c = ev.count(o, 0.0, B, cl); return np.array([c['ap_miss'], c['at_miss'], c['fa']]), c
    def ans(key, s, f):
        o = R[(key, s, f)]['out']; a = o[o[:, 2] >= 0]; return a[np.lexsort((a[:, 1], a[:, 0]))]
    def nchg(s, fids, key):
        return sum(1 for f in fids if not (len(ans('D', s, f)) == len(ans(key, s, f)) and np.allclose(ans('D', s, f)[:, :2], ans(key, s, f)[:, :2])))
    def bootd(s, fids, key, draws=2000):
        d = np.array([(cnt(key, s, f)[0] - cnt('D', s, f)[0]).sum() for f in fids]); blocks = []
        for se in L3.SE:
            idx = [i for i, f in enumerate(fids) if L3.session(f) == se]; blocks += [idx[i:i + 10] for i in range(0, len(idx), 10)]
        bs = np.array([d[b].sum() for b in blocks]); rng = np.random.default_rng(0)
        return int(d.sum()), float(np.std([bs[rng.integers(0, len(bs), len(bs))].sum() for _ in range(draws)]))
    # ---- check of the variant where mu_MAP is large
    pr('== check: frames with mu_MAP > 5 (dev): |L_integrated - L_plugin| over objects with L_plugin > -3 (variant A, same z)')
    dl = []; nf = 0
    for f in L3.FIDS:
        ob = R[('A', 'dev', f)]['obj']
        if ob and ob['mu'] > 5:
            nf += 1; Li = ob['L_int']; Lp = ob['L_plugin']; s_ = Lp > -3; dl.append(np.abs(Li - Lp)[s_])
    dl = np.concatenate(dl) if dl else np.zeros(0)
    pr('  frames %d, objects %d: median |dL| %.3f, max %.3f' % (nf, len(dl), np.median(dl), dl.max()))
    for s, nm in (('dev', 'dev (217)'), ('few', 'few-mine (194)'), ('free', 'mine-free (217)')):
        fids = L3.FIDS if s == 'dev' else sorted(D[s + '_boxes'])
        pr('== %s' % nm)
        for key in 'DAB':
            tot = sum(cnt(key, s, f)[0] for f in fids); by = {se: sum((cnt(key, s, f)[0] for f in fids if L3.session(f) == se), np.zeros(3, int)) for se in L3.SE}
            na = np.array([len(ans(key, s, f)) for f in fids]); line = '  %s  %d / %d / %d (sum %d) | %s | frames without an answer %d | answers %d in %d frames' % (
                key, *tot, tot.sum(), '  '.join('%s %d/%d/%d' % (se[:4], *by[se]) for se in L3.SE), (na == 0).sum(), na.sum(), (na > 0).sum())
            if s == 'few':
                rec = {}
                for f in fids:
                    c = cnt(key, s, f)[1]; k = len(D['few_boxes'][f][0]); rec.setdefault(k, [0, 0]); rec[k][0] += int(c['taken'].sum()); rec[k][1] += k
                line += ' | recall ' + ', '.join('%d: %.3f' % (k, v[0] / v[1]) for k, v in sorted(rec.items()))
            if s == 'free':
                line += ' | answers by session ' + ' '.join('%s %d (%d frames)' % (se[:4], sum(len(ans(key, s, f)) for f in fids if L3.session(f) == se), sum(len(ans(key, s, f)) > 0 for f in fids if L3.session(f) == se)) for se in L3.SE)
            if key != 'D':
                d, sd = bootd(s, fids, key); dv = tot - sum(cnt('D', s, f)[0] for f in fids)
                line += ' | diff vs delivered %+d/%+d/%+d, sum %+d +- %.1f (block bootstrap) | frames whose answers change %d' % (*dv, d, sd, nchg(s, fids, key))
            pr(line)
    # ---- the three empty dev frames
    pr('== dev frames without a delivered answer: top five objects (object log-odds before the spacing law | final), in box?')
    for f in ('f0164', 'f0191', 'f0195'):
        B, cl = L3.targets(f)
        for key in 'DAB':
            r = R[(key, 'dev', f)]; o = r['out']; Lo = r['Lo']; k = np.argsort(-Lo)[:5]
            inb = [bool(((o[i, 0] >= B[:, 0] - 2) & (o[i, 0] <= B[:, 2] + 2) & (o[i, 1] >= B[:, 1] - 2) & (o[i, 1] <= B[:, 3] + 2)).any()) for i in k]
            pr('  %s %s mu_MAP %.2f%s : %s' % (f, key, r['obj'].get('mu', np.nan), (' E[mu] %.2f' % r['obj']['mu_mean']) if 'mu_mean' in r['obj'] else '',
                                              ', '.join('%.2f|%.2f%s' % (Lo[i], o[i, 2], ' BOX' if b else '') for i, b in zip(k, inb))))
    # ---- top object log-odds in frames with an empty delivered answer
    pr('== top object log-odds (before the spacing law) in frames whose delivered answer is empty, all three sets')
    for s in ('dev', 'few', 'free'):
        fids = L3.FIDS if s == 'dev' else sorted(D[s + '_boxes'])
        emp = [f for f in fids if len(ans('D', s, f)) == 0]
        for key in 'DAB':
            t = np.array([R[(key, s, f)]['Lo'].max() for f in emp])
            pr('  %-5s %s (%d frames): quantiles 0/10/25/50/75/90/100%% %s | > -3: %d, > -1: %d, >= 0: %d' % (s, key, len(emp), np.round(np.percentile(t, [0, 10, 25, 50, 75, 90, 100]), 2).tolist(), (t > -3).sum(), (t > -1).sum(), (t >= 0).sum()))
    open(OUT + '/tables.txt', 'w').write('\n'.join(out) + '\n')

# ------------------------------------------------------------------ analytic table
def analytic():
    P = dict(M0.PARAMS, mines=(1.0, 0.0867)); m = 700; a, q = 0.07, 0.93; out = []
    def pr(s=''): print(s); out.append(s)
    def post(zs, ns):
        bg = -np.log((np.arange(ns + 1, m + 1) - 0.5) / m); z = np.concatenate([np.full(ns, zs), bg])
        Lp, par = em_fit(z, m, P, fixed=(a, q)); lnLR = Lp - np.log(par['pi'] / (1 - par['pi']))
        Li, ip = integrated(lnLR, m, P, par['mu']); return lnLR[0], Lp[0], Li[0], par['mu'], ip['mu_mean']
    pr('m=700, rate 0.0867, a=0.07, q=0.93; background z_k = -ln((k-0.5)/m); n strong objects with equal z')
    for ns in (1, 3, 10):
        pr('== %d strong object(s)' % ns)
        pr('   z   lnLR   plug-in L (P)    integrated L (P)    mu_MAP   E[mu]')
        for zs in range(6, 13):
            l, lp, li, mu, mm = post(float(zs), ns)
            pr('  %2d  %6.2f  %7.2f (%.3f)  %7.2f (%.3f)  %6.2f  %6.2f' % (zs, l, lp, 1 / (1 + np.exp(-lp)), li, 1 / (1 + np.exp(-li)), mu, mm))
        def cross(i):
            lo, hi = 2.0, 30.0
            for _ in range(40):
                mid = 0.5 * (lo + hi)
                if post(mid, ns)[i] >= 0: hi = mid
                else: lo = mid
            return 0.5 * (lo + hi)
        cp = cross(1); ci = cross(2)
        pr('  crossing of 1/2: plug-in z = %.2f, integrated z = %.2f, difference %.2f (ln2/(1-a) = %.2f)' % (cp, ci, cp - ci, np.log(2) / (1 - a)))
    open(OUT + '/analytic.txt', 'w').write('\n'.join(out) + '\n')

if __name__ == '__main__':
    {'run': run, 'tables': tables, 'analytic': analytic}[sys.argv[1]]()
