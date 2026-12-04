# reply_t0_exptest.py : is the excess (T - T0) of the tissue grains exponential, per cell, as a function of T0 in {4, ..., 8}?
# Selection of grains = work/scripts/k21_shape.py exactly: the 76 prior images (IM[2:] = CC_prior, MLO_prior of w01..w38) of the final
# cache work/r2/gr_x1, grains of octaves 0-1, tissue = not inside the 8-iteration binary dilation of mc_mask (when the image has paint)
# and column body == 0; T = column T8 / T15 / T30; grains with T >= T0 (k21_shape's own comparison).
# Read-only on the lab. Scratch: /tmp/M2/exptest/. Run from the lab root:  python reviews/M2/reply_t0_exptest.py
import sys, os, json, pickle, time, numpy as np
from multiprocessing import Pool
from scipy import ndimage as ndi, stats
OP = '/tmp/M2/t0/op_base' if os.path.isdir('/tmp/M2/t0/op_base') else 'operators/final'
sys.path.insert(0, OP)
import detect
C = detect.C; TB = detect.TB
TL = ('T8', 'T15', 'T30'); IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']; WOMEN = ['w%02d' % i for i in range(1, 39)]
T0S = (4.0, 4.5, 5.0, 5.5, 6.0, 7.0, 8.0); NMIN = 30; R = 500; MLAB = 10
SCR = '/tmp/M2/exptest'; CELLS = [(k, j) for k in range(2) for j in range(3)]


def load():
    f = f'{SCR}/grains.pkl'
    if os.path.exists(f): return pickle.load(open(f, 'rb'))
    D = {c: [] for c in CELLS}; Nall = {c: [] for c in CELLS}; names = []; bad = 0
    for w in WOMEN:
        G = pickle.load(open(f'work/r2/gr_x1/{w}.pkl', 'rb'))
        for im in IM[2:]:
            gr, geo = G[im]; mm = np.load(f'data/{w}/{im}_target.npz')['mc_mask'] > 0; names.append(f'{w} {im}')
            yy = np.clip(np.round(gr[:, 0]).astype(int), 0, mm.shape[0]-1); xx = np.clip(np.round(gr[:, 1]).astype(int), 0, mm.shape[1]-1)
            tissue = ~(ndi.binary_dilation(mm, iterations=8)[yy, xx] if mm.any() else np.zeros(len(gr), bool)) & (gr[:, C['body']] == 0)
            for k, j in CELLS:
                ok = gr[:, C['oct']] == k; v = gr[ok, C[TL[j]]]; t = tissue[ok] & (v >= 4.0)
                bad += int((gr[ok][t, C['W']] < TB).sum())
                D[(k, j)].append(np.sort(v[t])); Nall[(k, j)].append(np.sort(v[v >= 4.0]))   # all grains of the cell (lab's N), for counts
    out = dict(D=D, Nall=Nall, names=names, bad=bad); pickle.dump(out, open(f, 'wb')); return out


def ksd(z):
    """KS distance of a sample against Exp(1)."""
    z = np.sort(z); n = len(z); F = -np.expm1(-z); i = np.arange(1, n+1)
    return max((i/n-F).max(), (F-(i-1)/n).max())


def stephens(e):
    """Lilliefors test for the exponential with estimated mean: modified statistic (D - 0.2/N)(sqrt N + 0.26 + 0.5/sqrt N) > 1.094 at 0.05
    (Stephens 1974, case 'exponential, scale estimated'); verified by simulation in check_stephens()."""
    n = len(e); d = ksd(e/e.mean()); return (d-0.2/n)*(np.sqrt(n)+0.26+0.5/np.sqrt(n))


def pv(sim, obs, side='up'):
    up = (1+np.sum(sim >= obs))/(len(sim)+1); lo = (1+np.sum(sim <= obs))/(len(sim)+1)
    return up if side == 'up' else min(1.0, 2*min(up, lo))


def null_pool(Ns, rng, per_image=True):
    n = int(Ns.sum()); z = rng.standard_exponential(n)
    if per_image:
        st = np.r_[0, np.cumsum(Ns)[:-1]]; z /= np.repeat(np.add.reduceat(z, st)/Ns, Ns)
    else: z /= z.mean()
    return z


def cell_job(c):
    t0w = time.time(); dat = load(); E = dat['D'][c]; A = dat['Nall'][c]; ci = CELLS.index(c); res = {}; pools = {}
    for ti, t0 in enumerate(T0S):
        rng = np.random.default_rng(1000*ci+ti)
        ex = [v[v >= t0]-t0 for v in E]; Ns = np.array([len(e) for e in ex]); Na = np.array([int((v >= t0).sum()) for v in A])
        sel = Ns >= NMIN; Nsel = Ns[sel]
        r = dict(T0=t0, n_img=int((Ns > 0).sum()), n_all=int(Ns.sum()), m30=int(sel.sum()), n30=int(Nsel.sum()),
                 m30_lab=int((Na >= NMIN).sum()), medN=float(np.median(Nsel)) if sel.any() else np.nan)
        if sel.sum() >= 1:
            xb = np.concatenate([e/e.mean() for e, s in zip(ex, sel) if s]); ep = np.concatenate([e for e, s in zip(ex, sel) if s]); xc = ep/ep.mean()
            n = len(xb); pools[t0] = (xb, Nsel)
            sb = np.zeros((R, 3)); sc = np.zeros((R, 3))
            for k in range(R):
                z = null_pool(Nsel, rng, True); sb[k] = ksd(z), (z >= 5).sum(), (z >= 8).sum()
                z = null_pool(Nsel, rng, False); sc[k] = ksd(z), (z >= 5).sum(), (z >= 8).sum()
            for tag, x, s in (('b', xb, sb), ('c', xc, sc)):
                d = ksd(x); c5 = int((x >= 5).sum()); c8 = int((x >= 8).sum())
                r[tag] = dict(D=d, D0med=float(np.median(s[:, 0])), D0q95=float(np.quantile(s[:, 0], .95)), p=pv(s[:, 0], d),
                              c5=c5, e5=float(s[:, 1].mean()), e5naive=n*np.exp(-5), p5=pv(s[:, 1], c5, 'two'), p5up=pv(s[:, 1], c5),
                              c8=c8, e8=float(s[:, 2].mean()), e8naive=n*np.exp(-8), p8=pv(s[:, 2], c8, 'two'), p8up=pv(s[:, 2], c8))
            st = np.array([stephens(e) for e, s in zip(ex, sel) if s]); rej = int((st > 1.094).sum()); m = int(sel.sum())
            lo, hi = stats.binom.ppf(0.025, m, .05), stats.binom.ppf(0.975, m, .05)
            r['d'] = dict(m=m, rej=rej, share=rej/m, lo=int(lo), hi=int(hi), within=bool(rej <= hi),
                          p_binom=float(stats.binom.sf(rej-1, m, .05)))
        res[t0] = r
    # (e) subsamples of the pooled per-image-normalised x at T0 = 4 and 5; and (2) the T0 = 4 law at the pooled n of each larger T0
    sub = {}; rng = np.random.default_rng(777+ci)
    for t0 in (4.0, 5.0):
        if t0 not in pools: continue
        xb, Nsel = pools[t0]; sub[t0] = {}
        for m in (300, 1000, 3000, 10000):
            if m > len(xb): sub[t0][m] = None; continue
            pp = np.array([stats.kstest(rng.choice(xb, m, replace=False), 'expon').pvalue for _ in range(200)])
            d = np.array([ksd(rng.choice(xb, m, replace=False)) for _ in range(200)])
            d0 = np.array([ksd(rng.choice(null_pool(Nsel, rng), m, replace=False)) for _ in range(200)])
            sub[t0][m] = dict(rej_plain=float((pp < .05).mean()), rej_cal=float((d > np.quantile(d0, .95)).mean()), Dmed=float(np.median(d)))
    pow4 = {}
    if 4.0 in pools:
        xb, Nsel = pools[4.0]
        for t0 in T0S[1:]:
            m = res[t0]['n30']
            if m < 20: pow4[t0] = None; continue
            pp = np.array([stats.kstest(rng.choice(xb, m, replace=False), 'expon').pvalue for _ in range(200)])
            d = np.array([ksd(rng.choice(xb, m, replace=False)) for _ in range(200)])
            d0 = np.array([ksd(rng.choice(null_pool(Nsel, rng), m, replace=False)) for _ in range(200)])
            pow4[t0] = dict(n=m, rej_plain=float((pp < .05).mean()), rej_cal=float((d > np.quantile(d0, .95)).mean()), Dmed=float(np.median(d)))
    print('cell', c, 'done in %.0f s' % (time.time()-t0w), flush=True)
    return c, res, sub, pow4


def check_stephens():
    rng = np.random.default_rng(5); out = {}
    for n in (30, 100, 1000, 5000):
        st = np.array([stephens(rng.standard_exponential(n)) for _ in range(2000)]); out[n] = float((st > 1.094).mean())
    return out


def ksloc(z):
    """x where the KS distance is reached and its sign (+: empirical CDF above 1 - exp(-x), i.e. too much mass below x)."""
    z = np.sort(z); n = len(z); F = -np.expm1(-z); i = np.arange(1, n+1); a = i/n-F; b = F-(i-1)/n
    return (z[a.argmax()], '+') if a.max() >= b.max() else (z[b.argmax()], '-')


def extra_job(c):
    """(c') one pooled scale per cell from ALL images (no N >= 30 requirement), bootstrap R; and the place of D in (b)."""
    dat = load(); E = dat['D'][c]; ci = CELLS.index(c); out = {}
    for ti, t0 in enumerate(T0S):
        rng = np.random.default_rng(50000+1000*ci+ti); ex = [v[v >= t0]-t0 for v in E]; ep = np.concatenate(ex); n = len(ep); r = dict(n=n)
        if n >= 20:
            x = ep/ep.mean(); s = np.array([(lambda z: (ksd(z), (z >= 5).sum(), (z >= 8).sum()))(null_pool(np.array([n]), rng, False)) for _ in range(R)])
            d = ksd(x); r.update(D=d, D0med=float(np.median(s[:, 0])), p=pv(s[:, 0], d), c5=int((x >= 5).sum()), e5=float(s[:, 1].mean()),
                                 p5=pv(s[:, 1], (x >= 5).sum(), 'two'), c8=int((x >= 8).sum()), e8=float(s[:, 2].mean()), p8=pv(s[:, 2], (x >= 8).sum(), 'two'))
        sel = [e for e in ex if len(e) >= NMIN]
        if sel: r['locb'] = ksloc(np.concatenate([e/e.mean() for e in sel]))
        out[t0] = r
    return c, out


if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'extra':
    with Pool(3) as P: out = dict(P.map(extra_job, CELLS))
    pickle.dump(out, open(f'{SCR}/extra.pkl', 'wb')); nm = lambda c: '(%d, %s)' % (c[0], TL[c[1]]); L = []
    L.append("### (c') KS against Exp(1), one pooled scale per cell, ALL images (no N >= 30 requirement): n / D / bootstrap p [median null D] ; x>=5 obs/exp ; x>=8 obs/exp (two-sided p)\n")
    L.append('| cell | ' + ' | '.join('T0 = %g' % t for t in T0S) + ' |'); L.append('|---' * (len(T0S)+1) + '|')
    f = lambda p: '<0.004' if p < .0045 else '%.2f' % p
    for c in CELLS:
        L.append('| %s | ' % nm(c) + ' | '.join(('n %d: %.4f / %s [%.4f] ; %d/%.1f (%s) ; %d/%.2f (%s)' % (r['n'], r['D'], '<0.002' if r['p'] < .0025 else '%.3f' % r['p'], r['D0med'], r['c5'], r['e5'], f(r['p5']), r['c8'], r['e8'], f(r['p8']))) if 'D' in r else 'n %d' % r['n'] for r in (out[c][t] for t in T0S)) + ' |')
    L.append('\n### place of the KS maximum in (b): x and sign (+ = empirical CDF above 1 - exp(-x): too much mass below x, i.e. too little above)\n')
    L.append('| cell | ' + ' | '.join('T0 = %g' % t for t in T0S) + ' |'); L.append('|---' * (len(T0S)+1) + '|')
    for c in CELLS:
        L.append('| %s | ' % nm(c) + ' | '.join('x = %.2f %s' % out[c][t]['locb'] if 'locb' in out[c][t] else '-' for t in T0S) + ' |')
    open(f'{SCR}/tables_extra.md', 'w').write('\n'.join(L) + '\n'); print('extra tables ->', f'{SCR}/tables_extra.md'); sys.exit(0)

if __name__ == '__main__':
    os.makedirs(SCR, exist_ok=True); dat = load()
    print('images', len(dat['names']), '| tissue grains with T >= 4 and W < TB:', dat['bad'])
    chk = check_stephens(); print('Stephens 0.05 rule, simulated level under H0 (2000 reps):', chk)
    with Pool(3) as P: out = P.map(cell_job, CELLS)
    res = {c: r for c, r, _, _ in out}; sub = {c: s for c, _, s, _ in out}; pw = {c: p for c, _, _, p in out}
    pickle.dump(dict(res=res, sub=sub, pow4=pw, stephens=chk), open(f'{SCR}/results.pkl', 'wb'))
    # tables
    L = []; nm = lambda c: '(%d, %s)' % (c[0], TL[c[1]])
    L.append('### (a) counts: images with >= 1 tissue grain above T0 / pooled n (all images) / images with N >= 30 / pooled n of those / median N of those / images with N_all >= 30 (lab\'s count, all grains of the cell)\n')
    L.append('| cell | ' + ' | '.join('T0 = %g' % t for t in T0S) + ' |'); L.append('|---' * (len(T0S)+1) + '|')
    for c in CELLS:
        L.append('| %s | ' % nm(c) + ' | '.join('%d / %d / %d / %d / %s / %d' % (r['n_img'], r['n_all'], r['m30'], r['n30'], '%.0f' % r['medN'] if r['m30'] else '-', r['m30_lab']) for r in (res[c][t] for t in T0S)) + ' |')
    for tag, title in (('b', 'per-image scale b_i = mean excess'), ('c', 'one pooled scale per cell')):
        L.append('\n### (%s) KS against Exp(1), %s: D / bootstrap p (R = %d) [median null D]\n' % (tag, title, R))
        L.append('| cell | ' + ' | '.join('T0 = %g' % t for t in T0S) + ' |'); L.append('|---' * (len(T0S)+1) + '|')
        for c in CELLS:
            row = []
            for t in T0S:
                r = res[c][t]
                if tag not in r: row.append('no image N>=30 (n_all %d)' % r['n_all']); continue
                q = r[tag]; row.append('%.4f / %s [%.4f]%s' % (q['D'], ('<0.002' if q['p'] < .0025 else '%.3f' % q['p']), q['D0med'], ' (m %d)' % r['m30'] if r['m30'] < MLAB else ''))
            L.append('| %s | ' % nm(c) + ' | '.join(row) + ' |')
        L.append('\n#### (%s) tail counts: x >= 5 observed / expected (bootstrap mean) / two-sided p ; x >= 8 likewise\n' % tag)
        L.append('| cell | ' + ' | '.join('T0 = %g' % t for t in T0S) + ' |'); L.append('|---' * (len(T0S)+1) + '|')
        for c in CELLS:
            row = []
            for t in T0S:
                r = res[c][t]
                if tag not in r: row.append('-'); continue
                q = r[tag]; f = lambda p: '<0.004' if p < .0045 else '%.2f' % p
                row.append('%d/%.1f/%s ; %d/%.2f/%s' % (q['c5'], q['e5'], f(q['p5']), q['c8'], q['e8'], f(q['p8'])))
            L.append('| %s | ' % nm(c) + ' | '.join(row) + ' |')
    L.append('\n### (d) per-image Lilliefors (Stephens 0.05 rule): rejected / images (share) [95%% binomial interval of the count under H0] ; * = above the interval\n')
    L.append('| cell | ' + ' | '.join('T0 = %g' % t for t in T0S) + ' |'); L.append('|---' * (len(T0S)+1) + '|')
    for c in CELLS:
        row = []
        for t in T0S:
            r = res[c][t]
            if 'd' not in r: row.append('no image N>=30'); continue
            q = r['d']; row.append('%d/%d (%.2f) [%d-%d]%s, medN %.0f' % (q['rej'], q['m'], q['share'], q['lo'], q['hi'], '' if q['within'] else ' *', r['medN']))
        L.append('| %s | ' % nm(c) + ' | '.join(row) + ' |')
    L.append('\n### (e) share of 200 random subsamples of the pooled x (b) rejected at 0.05: plain Exp(1) KS / calibrated KS (null by subsampling a simulated pooled null) [median D]\n')
    L.append('| cell | T0 | m = 300 | 1000 | 3000 | 10000 |'); L.append('|---|---|---|---|---|---|')
    for c in CELLS:
        for t in (4.0, 5.0):
            if t not in sub[c]: continue
            L.append('| %s | %g | ' % (nm(c), t) + ' | '.join('n > pooled n (%d)' % res[c][t]['n30'] if sub[c][t][m] is None else '%.2f / %.2f [%.4f]' % (sub[c][t][m]['rej_plain'], sub[c][t][m]['rej_cal'], sub[c][t][m]['Dmed']) for m in (300, 1000, 3000, 10000)) + ' |')
    L.append('\n### (2) the T0 = 4 law at the sample size of a larger T0: share of 200 subsamples of the pooled T0 = 4 x, of size n30(T0), rejected at 0.05 (plain / calibrated) [median D]\n')
    L.append('| cell | ' + ' | '.join('T0 = %g' % t for t in T0S[1:]) + ' |'); L.append('|---' * len(T0S) + '|')
    for c in CELLS:
        L.append('| %s | ' % nm(c) + ' | '.join('-' if pw[c].get(t) is None else 'n %d: %.2f / %.2f [%.4f]' % (pw[c][t]['n'], pw[c][t]['rej_plain'], pw[c][t]['rej_cal'], pw[c][t]['Dmed']) for t in T0S[1:]) + ' |')
    open(f'{SCR}/tables.md', 'w').write('\n'.join(L) + '\n')
    # short stdout summary: smallest T0 not rejected in any cell
    for crit in ('b', 'c', 'd'):
        ans = None
        for t in T0S:
            okc = []
            for c in CELLS:
                r = res[c][t]
                if crit not in r: okc.append(None); continue
                okc.append(r['d']['within'] if crit == 'd' else r[crit]['p'] >= .05)
            if all(o is True for o in okc): ans = t; break
        print('criterion', crit, ': smallest T0 with no cell rejected (all six testable):', ans)
    print('tables ->', f'{SCR}/tables.md')
