# bs_analyse.py : tables of reviews/M2/body_stat.md from /tmp/M2/bs_cache.pkl (bs_extract.py) and /tmp/M2/bs_h_*.pkl (bs_heights.py).
# Prints markdown to stdout. Run from the lab root: PYTHONDONTWRITEBYTECODE=1 python reviews/M2/bs_analyse.py > /tmp/M2/tables.md
import sys, glob, pickle, numpy as np
from scipy import stats
sys.path.insert(0, 'operators/final')
import body
B = body.B; G0 = 3.0
Z = pickle.load(open('/tmp/M2/bs_cache.pkl', 'rb')); D = Z['data']; REGW = Z['regw']
H = {}
for f in sorted(glob.glob('/tmp/M2/bs_h_*.pkl')): H.update(pickle.load(open(f, 'rb')))
keys = sorted(D); ON, OFF = 4.0, 8.0


def q5(v):
    v = np.asarray(v, float)
    if len(v) == 0: return 'n=0'
    p = np.percentile(v, [0, 25, 50, 75, 100])
    return 'n=%d | %.3g | %.3g | %.3g | %.3g | %.3g' % (len(v), *p)


def auc(pos, neg):
    """P(pos > neg) + 0.5 P(tie) (Mann-Whitney)."""
    pos = np.asarray(pos, float); neg = np.asarray(neg, float)
    if len(pos) == 0 or len(neg) == 0: return np.nan
    r = stats.rankdata(np.r_[pos, neg])
    return (r[:len(pos)].sum()-len(pos)*(len(pos)+1)/2)/(len(pos)*len(neg))


def msd(v):
    v = np.asarray(v, float); return '%.3f +- %.3f' % (v.mean(), v.std(ddof=1)/np.sqrt(len(v)))


def SG(d, g0=G0, fit=None):
    N, b = fit if fit is not None else d['gfit'][:2]
    return (d['G']-g0)/b-np.log(N)


P = print
P('## Q1. Fit (N, b, gmin) per image, from the cache (geo["gfit"]); 152 images\n')
chk = max(abs(D[q]['refit'][0]-D[q]['gfit'][0])+abs(D[q]['refit'][1]-D[q]['gfit'][1]) for q in keys)
P('Check: body.tail() on the unique cached chain G* reproduces the stored (N, b) on all %d images: max abs diff = %.2g\n' % (len(keys), chk))
N = np.array([D[q]['gfit'][0] for q in keys]); b = np.array([D[q]['gfit'][1] for q in keys]); gm = np.array([D[q]['gfit'][2] for q in keys])
nc = np.array([D[q]['nchain'] for q in keys])
P('| quantity | n | min | Q1 | median | Q3 | max |\n|---|---|---|---|---|---|---|')
for nm, v in (('chains per image (all G*)', nc), ('N (chains with G* >= 3)', N), ('b', b), ('gmin = G0 + b ln N', gm)):
    P('| %s | %s |' % (nm, q5(v)))
fb = [q for q in keys if D[q]['gfit'][0] < 30]; fl = [q for q in keys if abs(D[q]['gfit'][1]-0.25) < 1e-12]
P('\nFallback active (N < 30, b = 0.5): %d images: %s' % (len(fb), ', '.join('%s %s (N=%d)' % (q[0], q[1], D[q]['gfit'][0]) for q in fb) or 'none'))
P('\nFloor active (b = 0.25): %d images: %s' % (len(fl), ', '.join('%s %s' % q for q in fl) or 'none'))
P('\nb of the images at or near the floor (b < 0.30): %s' % ', '.join('%s %s %.3f' % (q[0], q[1], D[q]['gfit'][1]) for q in keys if D[q]['gfit'][1] < 0.30))

design = [q for q in keys if D[q]['design']]; nopaint = [q for q in keys if not D[q]['paint']]
P('\n## Q2. Is the tail exponential?\n')
P('Design material: %d images (76 priors + %d recent images of the %d women without target region). Images without paint: %d (all in design material: %s).\n'
  % (len(design), len(design)-76, 38-len(REGW), len(nopaint), all(D[q]['design'] for q in nopaint)))


def pool(sel, cls):
    xs = []
    for q in sel:
        d = D[q]; m = d['G'] >= G0
        if cls == 'off': m &= (d['dpaint'] >= OFF) & ~d['inreg']
        if cls == 'on': m &= (d['dpaint'] <= ON) & ~d['inreg']
        xs.append((d['G'][m]-G0)/d['gfit'][1])
    return np.concatenate(xs)


x_off = pool(design, 'off'); x_np = pool(nopaint, 'all'); x_on = pool(design, 'on')
fbset = set(fb); x_off_nofb = pool([q for q in design if q not in fbset], 'off')
P('Survival of x = (G* - G0)/b (b = the image\'s own stored b) over pooled chains with G* >= G0. Counts are numbers of chains with x >= t.\n')
P('| t | exp(-t) | design, off paint: P (count) | design, off paint, fallback images excluded: P (count) | images without paint: P (count) | design, on paint: P (count) |')
P('|---|---|---|---|---|---|')
for t in [np.log(2)]+list(range(1, 11)):
    row = ['%.3g' % t if t < 1 else '%d' % t, '%.3g' % np.exp(-t)]
    for x in (x_off, x_off_nofb, x_np, x_on):
        k = int((x >= t).sum()); row.append('%.3g (%d)' % (k/len(x), k))
    P('| ' + ' | '.join(row) + ' |')
P('| n (G* >= G0) | | %d | %d | %d | %d |' % (len(x_off), len(x_off_nofb), len(x_np), len(x_on)))
P('\n(t = ln 2 = 0.693 is the fitted median: P = 0.5 there by construction, except on fallback/floor images.)\n')
P('Chains per image with S_G = (G* - 3)/b - ln N >= k (first-pass G* of every chain, image\'s own stored (N, b)); mean +- standard error over images. Under an exactly exponential tail the expected count is e^-k per image (all chains of the image; less for a subset).\n')
P('| set | images | S_G >= 0 | S_G >= 1 | S_G >= 2 | S_G >= 4 |\n|---|---|---|---|---|---|')
P('| null expectation | | 1 | 0.368 | 0.135 | 0.018 |')
for nm, sel, cls in (('(i) images without paint, all chains', nopaint, 'all'), ('(ii) design material, off-paint chains', design, 'off'),
                     ('(ii) design material, off-paint chains, images with paint only', [q for q in design if D[q]['paint']], 'off'),
                     ('(ii) design material, off-paint chains, fallback images excluded', [q for q in design if q not in fbset], 'off')):
    row = []
    for k in (0, 1, 2, 4):
        c = []
        for q in sel:
            d = D[q]; m = SG(d) >= k
            if cls == 'off': m &= (d['dpaint'] >= OFF) & ~d['inreg']
            c.append(m.sum())
        row.append(msd(c) + ' (total %d)' % np.sum(c))
    P('| %s | %d | %s |' % (nm, len(sel), ' | '.join(row)))
P('\nFor comparison, accepted bodies (rows of the body table: after select(), a seed inside an accepted body is absorbed and chains are stopped at accepted bodies, so bodies <= chains) with S_G >= k, per image:\n')
P('| set | images | S_G >= 0 | S_G >= 1 | S_G >= 2 | S_G >= 4 |\n|---|---|---|---|---|---|')
for nm, sel, cls in (('(i) images without paint, all bodies', nopaint, 'all'), ('(ii) design material, off-paint bodies', design, 'off')):
    row = []
    for k in (0, 1, 2, 4):
        c = []
        for q in sel:
            d = D[q]; T = d['T']
            if len(T) == 0: c.append(0); continue
            m = T[:, B['S']] >= k
            if cls == 'off': m &= (d['tdpaint'] >= OFF) & ~d['tinreg']
            c.append(m.sum())
        row.append(msd(c) + ' (total %d)' % np.sum(c))
    P('| %s | %d | %s |' % (nm, len(sel), ' | '.join(row)))
w4 = [q for q in nopaint if q[0] in ('w04', 'w06', 'w13', 'w29')]
P('\nThe 16 images of the four women without any paint (w04, w06, w13, w29; the set of the lab\'s statement "0.9 bodies per image away from paint", FINAL_REPORT 2.7): chains with S_G >= 0 per image %s; bodies %s.' % (
    msd([int((SG(D[q]) >= 0).sum()) for q in w4]), msd([len(D[q]['T']) for q in w4])))
c0 = sorted(((int(((SG(D[q]) >= 0)).sum()), q) for q in nopaint), reverse=True)
P('\nImages without paint, chains with S_G >= 0 per image (largest first): ' + ', '.join('%s %s: %d' % (q[0], q[1], n) for n, q in c0))

P('\n## Q3. G0 = 2.5 and 3.5 (same tail rule, N, b refitted on all chains of each image)\n')
P('| G0 | N: median [min, max] | b: median [min, max] | fallback images (N<30) | floor images (b=0.25) |\n|---|---|---|---|---|')
FIT = {}
for g0 in (2.5, 3.0, 3.5):
    for q in keys: FIT[(q, g0)] = body.tail(D[q]['G'], g0)
    Nn = np.array([FIT[(q, g0)][0] for q in keys]); bb = np.array([FIT[(q, g0)][1] for q in keys])
    P('| %.1f | %d [%d, %d] | %.3f [%.3f, %.3f] | %d | %d |' % (g0, np.median(Nn), Nn.min(), Nn.max(), np.median(bb), bb.min(), bb.max(), (Nn < 30).sum(), (np.abs(bb-0.25) < 1e-12).sum()))
P('\nChains of design material whose sign of S_G (S_G >= 0 vs < 0) differs from G0 = 3. "+->-": accepted at G0 = 3, rejected at the new G0.\n')
P('| G0 | class | chains | S_G>=0 at G0=3 | S_G>=0 at new G0 | changed sign | +->- | ->+ |\n|---|---|---|---|---|---|---|---|')
for g0 in (2.5, 3.5):
    for cls in ('off', 'on', 'all design'):
        n = a3 = an = ch = pm = mp = 0
        for q in design:
            d = D[q]; s3 = SG(d) >= 0; sn = SG(d, g0, FIT[(q, g0)]) >= 0
            m = ~d['inreg']
            if cls == 'off': m &= d['dpaint'] >= OFF
            if cls == 'on': m &= d['dpaint'] <= ON
            n += m.sum(); a3 += (s3 & m).sum(); an += (sn & m).sum(); pm += (s3 & ~sn & m).sum(); mp += (~s3 & sn & m).sum()
        P('| %.1f | %s | %d | %d | %d | %d | %d | %d |' % (g0, cls, n, a3, an, pm+mp, pm, mp))
cnt = {}
for g0 in (2.5, 3.5):
    cnt[g0] = [int(((SG(D[q]) >= 0) != (SG(D[q], g0, FIT[(q, g0)]) >= 0)).sum()) for q in keys]
P('\nAll 152 images, all chains: changed sign %d (G0=2.5), %d (G0=3.5); images with at least one change: %d, %d.'
  % (sum(cnt[2.5]), sum(cnt[3.5]), sum(np.array(cnt[2.5]) > 0), sum(np.array(cnt[3.5]) > 0)))

P('\nCalibration (finite samples): an exactly exponential tail still moves S_G through the sampling error of the median. Simulation, '
  '20 replicates (seed 0): for each of the %d design images, M = round(N exp(0.5/b)) excesses above 2.5 drawn i.i.d. Exp(scale b) with the image\'s '
  'stored (N, b); N, b, S_G refitted with body.tail at G0 = 2.5, 3, 3.5 exactly as above.\n' % len(design))
rng = np.random.default_rng(0); sim = {2.5: [], 3.5: []}; acc = []
for rep in range(20):
    ch = {2.5: 0, 3.5: 0}; a = 0
    for q in design:
        Nq, bq = D[q]['gfit'][:2]; g = 2.5+rng.exponential(bq, int(round(Nq*np.exp(0.5/bq))))
        f3 = body.tail(g, 3.0); s3 = (g-3.0)/f3[1]-np.log(f3[0]) >= 0; a += s3.sum()
        for g0 in (2.5, 3.5):
            f = body.tail(g, g0); ch[g0] += int((((g-g0)/f[1]-np.log(f[0]) >= 0) != s3).sum())
    for g0 in (2.5, 3.5): sim[g0].append(ch[g0])
    acc.append(a)
P('| G0 | simulated sign changes, all design images: mean (min-max over 20 reps) | simulated S_G>=0 at G0=3: mean | observed (all design chains) |\n|---|---|---|---|')
for g0, obs in ((2.5, None), (3.5, None)):
    o = sum(int(((SG(D[q]) >= 0) != (SG(D[q], g0, FIT[(q, g0)]) >= 0))[~D[q]['inreg']].sum()) for q in design)
    P('| %.1f | %.1f (%d-%d) | %.1f | %d |' % (g0, np.mean(sim[g0]), min(sim[g0]), max(sim[g0]), np.mean(acc), o))

P('\n## Q4. Edge width e = h/G* of the bodies\n')
CL = [(0, 8), (8, 16), (16, 24), (24, np.inf)]


def btab(sel, cls):
    rows = []
    for q in sel:
        d = D[q]; T = d['T']
        if len(T) == 0: continue
        if cls == 'on': m = (d['tdpaint'] <= ON) & ~d['tinreg']
        elif cls == 'off': m = (d['tdpaint'] >= OFF) & ~d['tinreg']
        elif cls == 'reg': m = d['tinreg'].copy()
        m &= T[:, B['S']] >= 0
        t = T[m]
        rows.append(np.c_[t[:, B['e']], t[:, B['h']], t[:, B['G']], t[:, B['A']], t[:, B['A']]*d['px']**2, 2*np.sqrt(t[:, B['A']]/np.pi), t[:, B['S']],
                          t[:, B['main']] == t[:, B['id']]])
    return np.concatenate(rows) if rows else np.zeros((0, 8))


allS = np.concatenate([D[q]['T'][:, B['S']] for q in keys if len(D[q]['T'])])
P('Body table rows (all 152 images): %d; with S_G < 0: %d (min S_G %.3g). Check e == h/G*: max abs diff %.2g.\n' % (
    len(allS), (allS < 0).sum(), allS.min(),
    max(np.abs(D[q]['T'][:, B['e']]-D[q]['T'][:, B['h']]/D[q]['T'][:, B['G']]).max() for q in keys if len(D[q]['T']))))
on = btab(design, 'on'); off = btab(design, 'off'); reg = btab([q for q in keys if q[1].endswith('recent')], 'reg')
P('Accepted bodies of design material: on paint %d, off paint %d (bodies 4-8 px from paint excluded); target-region bodies on recent images: %d.\n' % (len(on), len(off), len(reg)))
P('| variable | set | n | min | Q1 | median | Q3 | max |\n|---|---|---|---|---|---|---|---|')
names = ['e (noise units/(noise units/px) = px)', 'h (noise units)', 'G* (noise units/px)', 'area A (px)', 'area (mm2)', 'd = 2 sqrt(A/pi) (px)', 'S_G']
for i, nm in enumerate(names):
    for lab, t in (('on paint', on), ('off paint', off), ('target regions (recent, reported only)', reg)):
        P('| %s | %s | %s |' % (nm, lab, q5(t[:, i])))
P('\nAUC for on paint (positive) vs off paint: P(score_on > score_off) + ties/2, score = -e (small e = calcium), G*, h, S_G.\n')
P('| d class (px) | n on | n off | AUC(-e) | AUC(G*) | AUC(h) | AUC(S_G) |\n|---|---|---|---|---|---|---|')
for lab, lo, hi in [('all', 0, np.inf)]+[('%g-%g' % (lo, hi) if hi < np.inf else '>= %g' % lo, lo, hi) for lo, hi in CL]:
    a = on[(on[:, 5] >= lo) & (on[:, 5] < hi)]; o = off[(off[:, 5] >= lo) & (off[:, 5] < hi)]
    P('| %s | %d | %d | %.3f | %.3f | %.3f | %.3f |' % (lab, len(a), len(o), auc(-a[:, 0], -o[:, 0]), auc(a[:, 2], o[:, 2]), auc(a[:, 1], o[:, 1]), auc(a[:, 6], o[:, 6])))
P('\nOn-paint bodies by size class: median e (and quartiles), and the same for off paint.\n')
P('| d class (px) | n on | e on: Q1 / median / Q3 | n off | e off: Q1 / median / Q3 |\n|---|---|---|---|---|')
for lo, hi in CL:
    a = on[(on[:, 5] >= lo) & (on[:, 5] < hi), 0]; o = off[(off[:, 5] >= lo) & (off[:, 5] < hi), 0]
    f = lambda v: '%.3g / %.3g / %.3g' % tuple(np.percentile(v, [25, 50, 75])) if len(v) else '-'
    P('| %s | %d | %s | %d | %s |' % ('%g-%g' % (lo, hi) if hi < np.inf else '>= %g' % lo, len(a), f(a), len(o), f(o)))
P('\nSpearman correlations (rho, p, n):\n')
for lab, t in (('on paint', on), ('off paint', off), ('target regions', reg)):
    r1 = stats.spearmanr(t[:, 0], t[:, 5]); r2 = stats.spearmanr(t[:, 2], t[:, 1])
    P('- %s: rho(e, d) = %.3f (p = %.2g), rho(G*, h) = %.3f (p = %.2g), n = %d' % (lab, r1[0], r1[1], r2[0], r2[1], len(t)))
P('\nMain bodies only (body id == main, i.e. not absorbed into an object of another body): on %d, off %d; AUC(-e) %.3f, AUC(G*) %.3f.'
  % (on[:, 7].sum(), off[:, 7].sum(), auc(-on[on[:, 7] == 1, 0], -off[off[:, 7] == 1, 0]), auc(on[on[:, 7] == 1, 2], off[off[:, 7] == 1, 2])))

P('\n### All chains with G* >= G0 (edge height h recomputed on the subset, bs_heights.py)\n')
if H:
    sub = sorted(H); dmax = max(H[q]['maxdiff'] for q in sub)
    P('Subset: %d images (%d without paint + %d painted priors: %s). Recomputed G* vs cache: max abs diff %.2g.\n' % (
        len(sub), sum(not D[q]['paint'] for q in sub), sum(H[q]['sel'] for q in sub), ', '.join('%s %s' % q for q in sub if H[q]['sel']), dmax))
    def chains(sel, cls):
        r = []
        for q in sel:
            d = D[q]; h = H[q]['h']; m = (d['G'] >= G0) & ~d['inreg']
            m &= (d['dpaint'] <= ON) if cls == 'on' else (d['dpaint'] >= OFF)
            r.append(np.c_[h[m]/d['G'][m], d['G'][m], h[m], SG(d)[m]])
        return np.concatenate(r)
    pp = [q for q in sub if H[q]['sel']]
    P('| comparison | n on | n off | AUC(-e) | AUC(G*) | AUC(h) |\n|---|---|---|---|---|---|')
    for lab, so, sf in (('on (20 priors) vs off (all 50 subset images)', pp, sub), ('on vs off, both from the 20 painted priors', pp, pp)):
        a = chains(so, 'on'); o = chains(sf, 'off')
        P('| %s | %d | %d | %.3f | %.3f | %.3f |' % (lab, len(a), len(o), auc(-a[:, 0], -o[:, 0]), auc(a[:, 1], o[:, 1]), auc(a[:, 2], o[:, 2])))
    a = chains(pp, 'on'); o = chains(sub, 'off')
    P('\n| variable | set | n | min | Q1 | median | Q3 | max |\n|---|---|---|---|---|---|---|---|')
    for i, nm in enumerate(['e (px)', 'G*', 'h']):
        P('| %s | chains on paint | %s |' % (nm, q5(a[:, i]))); P('| %s | chains off paint | %s |' % (nm, q5(o[:, i])))
    for lab, t in (('chains on paint', a), ('chains off paint', o)):
        P('- %s: rho(G*, h) = %.3f, n = %d' % (lab, stats.spearmanr(t[:, 1], t[:, 2])[0], len(t)))
else:
    P('not computed')
