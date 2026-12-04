"""S2_A_summary.py: summaries 2a-2f of /tmp/S2/A/cases.tsv -> /tmp/S2/A/results.md"""
import csv, sys
import numpy as np

LAB = '/lab'
sys.path.insert(0, f'{LAB}/work/r2/layout')
import layout_tools as lt  # noqa
OUT = '/tmp/S2/A'
SESS = ['morning', 'noon', 'afternoon']
R = list(csv.DictReader(open(f'{OUT}/cases.tsv'), delimiter='\t'))
F = {k: np.array([r[k] for r in R]) for k in R[0]}
num = lambda k: F[k].astype(float)
boxed = num('boxed'); es = num('exp_size'); at = num('at_size'); ops = num('op_score')
dEs = num('dE_sd'); zb = np.abs(num('zth_best')); bd = num('border') / at
sess = F['session']; grp = np.array([c[:2].upper() for c in F['cls']]); fr = F['frame']; site = F['site']
md = []


def cell(m):
    n = int(m.sum())
    if n == 0:
        return '-'
    k = int(boxed[m].sum())
    return f'{k}/{n} ({k / n:.2f})'


def table(title, bins_mask, binlabels, rows_by=(('session', SESS), ('grp', ['AP', 'AT']))):
    md.extend([f'### {title}', '', '| session | class | ' + ' | '.join(binlabels) + ' | all |',
               '|---|---|' + '---|' * (len(binlabels) + 1)])
    for s in SESS:
        for g in ('AP', 'AT'):
            base = (sess == s) & (grp == g)
            md.append(f'| {s} | {g} | ' + ' | '.join(cell(base & b) for b in bins_mask) + f' | {cell(base)} |')
    md.append(f'| all | all | ' + ' | '.join(cell(b) for b in bins_mask) + f' | {cell(np.ones_like(boxed, bool))} |')
    md.append('')


def binm(v, edges):
    return [(v >= edges[i]) & (v < edges[i + 1]) for i in range(len(edges) - 1)]


md += ['# S2/A: which mines in view get a box', '',
       f'Cases: {len(R)} (registered frame x site, predicted centre >= 0.5 AT inside); boxed {int(boxed.sum())} '
       f'({boxed.mean():.2f}). Cell = boxed/n (P). op_score = -99 when no organiser point within max(4, 0.6 exp_size) px: '
       f'{int((ops == -99).sum())} cases.', '']

# 2a per site
md += ['## 2a. Per site', '', '| session | site | class | n_boxed (session) | cases | boxed | P | <9 px | 9-16 px | >=16 px |',
       '|---|---|---|---|---|---|---|---|---|---|']
sbins = binm(es, [0, 9, 16, np.inf])
for s in SESS:
    labs = sorted(set(site[sess == s]), key=lambda l: int(l.split(':')[1]))
    for l in labs:
        m = site == l
        md.append(f'| {s} | {l} | {F["cls"][m][0]} | {F["n_boxed"][m][0]} | {int(m.sum())} | {int(boxed[m].sum())} | '
                  f'{boxed[m].mean():.2f} | ' + ' | '.join(cell(m & b) for b in sbins) + ' |')
# never-boxed-when-large
md.append('')
nb = []
for l in sorted(set(site)):
    m = (site == l) & (es >= 16)
    if m.sum() >= 3 and boxed[m].mean() < 0.5:
        nb.append(f'{l} ({F["cls"][site == l][0]}, {cell(m)})')
md += ['Sites with >= 3 cases at exp_size >= 16 px and P(box) < 0.5 there: ' + (', '.join(nb) if nb else 'none'), '']

# 2b op_score
md += ['## 2b. P(box) by organiser round_2 score at the predicted centre', '']
ob = [-np.inf, -4, -2, 0, 2, 5, np.inf]
table('op_score bins', binm(ops, ob), ['<-4', '-4..-2', '-2..0', '0..2', '2..5', '>=5'])

# 2c
q = np.quantile(dEs, [0.25, 0.5, 0.75])
md += ['## 2c. P(box) by visible and thermal contrast at the predicted centre', '',
       f'dE/sd_bg quartiles over all cases: {q[0]:.2f}, {q[1]:.2f}, {q[2]:.2f}.', '']
table('dE/sd_bg quartile', binm(dEs, [-np.inf, q[0], q[1], q[2], np.inf]),
      [f'Q1 <{q[0]:.2f}', f'Q2', f'Q3', f'Q4 >={q[2]:.2f}'])
table('|zth_best|', binm(zb, [0, 1, 2, 4, np.inf]), ['<1', '1-2', '2-4', '>=4'])
loud = dEs >= q[1]; th = zb >= 2
md += ['### 2-way: visible (dE/sd_bg at median %.2f) x thermal (|zth_best| at 2)' % q[1], '',
       '| session | class | quiet & cold(<2) | quiet & therm>=2 | loud & <2 | loud & >=2 |', '|---|---|---|---|---|---|']
cells4 = [(~loud) & (~th), (~loud) & th, loud & (~th), loud & th]
for s in SESS:
    for g in ('AP', 'AT'):
        base = (sess == s) & (grp == g)
        md.append(f'| {s} | {g} | ' + ' | '.join(cell(base & c) for c in cells4) + ' |')
md.append('| all | all | ' + ' | '.join(cell(c) for c in cells4) + ' |')
md.append('')

# 2d frames
md += ['## 2d. Boxing by frame and by border distance', '']
frames = sorted(set(fr))
md += ['Per frame: in view / boxed (all sites; AT sites with exp_size >= 12 px):', '']
line = []
low = []
for f in frames:
    m = fr == f
    a = m & (grp == 'AT') & (es >= 12)
    line.append(f'{f} {int(boxed[m].sum())}/{int(m.sum())} AT {int(boxed[a].sum())}/{int(a.sum())}')
    if a.sum() > 0 and boxed[a].sum() < 0.5 * a.sum():
        low.append(f'{f} ({sess[m][0]}: AT>=12px boxed {int(boxed[a].sum())}/{int(a.sum())}; all {int(boxed[m].sum())}/{int(m.sum())})')
for i in range(0, len(line), 6):
    md.append('    ' + ' | '.join(line[i:i + 6]))
md += ['', f'Frames where fewer than half of in-view AT sites with exp_size >= 12 px are boxed: {len(low)} of '
       f'{sum(1 for f in frames if ((fr == f) & (grp == "AT") & (es >= 12)).any())} frames with such sites.', '']
md += ['- ' + x for x in low] + ['']
# per-frame dispersion: compare frame-level boxed fraction of AT>=12 against binomial
table('P(box) by distance to nearest border in AT sizes', binm(bd, [0, 1, 2, 4, np.inf]), ['<1', '1-2', '2-4', '>=4'])
m12 = es >= 12
table('same, exp_size >= 12 px only', [b & m12 for b in binm(bd, [0, 1, 2, 4, np.inf])], ['<1', '1-2', '2-4', '>=4'])

# 2e sequences
md += ['## 2e. Along the flight (B boxed, u unboxed, . not in view (>=0.5 AT inside), _ unregistered frame)', '']
unb = {l: int(((site == l) & (boxed == 0)).sum()) for l in set(site)}
top = sorted(unb, key=lambda l: -unb[l])[:12]
L = lt.load()
md.append('```')
for l in top:
    s = l.split(':')[0]
    fs = [f for f in sorted(L['frames']) if L['frames'][f]['sess'] == s]
    d = {f: int(b) for f, b in zip(fr[site == l], boxed[site == l])}
    seq = ''.join('_' if not lt.registered(f) else ('.' if f not in d else ('B' if d[f] else 'u')) for f in fs)
    md.append(f'{l:13s} {F["cls"][site == l][0]:10s} {fs[0]}-{fs[-1]} unboxed {unb[l]:3d} boxed '
              f'{int(boxed[site == l].sum()):3d}  {seq}')
md += ['```', '']


# 2f logistic
def fit(X, y, it=60):
    b = np.zeros(X.shape[1])
    for _ in range(it):
        p = 1 / (1 + np.exp(-X @ b)); Wt = p * (1 - p) + 1e-9
        b = b + np.linalg.solve(X.T @ (X * Wt[:, None]) + 1e-6 * np.eye(X.shape[1]), X.T @ (y - p))
    return b


def ll(p, y):
    p = np.clip(p, 1e-6, 1 - 1e-6); return float((y * np.log(p) + (1 - y) * np.log(1 - p)).mean())


opc = np.maximum(ops, -10.0)  # -99 (no point) and below clipped to -10 for the regression
one = np.ones(len(R))
models = [('log exp_size + dE/sd_bg + |zth_best|', np.column_stack([one, np.log(es), dEs, zb])),
          ('op_score (clipped at -10)', np.column_stack([one, opc])),
          ('log exp_size + op_score', np.column_stack([one, np.log(es), opc]))]
out = ['cases (site in view, >= half an AT size inside): %d; boxed %.2f; by session: ' % (len(R), boxed.mean()) +
       ', '.join('%s n=%d boxed %.2f' % (s, (sess == s).sum(), boxed[sess == s].mean()) for s in sorted(set(sess)))]
for name, X in models:
    out.append('model: ' + name)
    for held in sorted(set(sess)):
        tr = sess != held; te = sess == held
        b = fit(X[tr], boxed[tr]); p = 1 / (1 + np.exp(-X[te] @ b)); p0 = np.full(te.sum(), boxed[tr].mean())
        cal = ' '.join('[%.1f-%.1f): n=%d pred %.2f obs %.2f' % (lo, hi, ((p >= lo) & (p < hi)).sum(),
                       p[(p >= lo) & (p < hi)].mean(), boxed[te][(p >= lo) & (p < hi)].mean())
                       for lo, hi in [(0, 0.3), (0.3, 0.6), (0.6, 0.8), (0.8, 1.0001)] if ((p >= lo) & (p < hi)).sum() > 0)
        out.append('  held out %-9s coef %s | log-lik per case: model %.3f, constant rate %.3f, own-session rate %.3f | %s'
                   % (held, np.round(b, 2).tolist(), ll(p, boxed[te]), ll(p0, boxed[te]),
                      ll(np.full(te.sum(), boxed[te].mean()), boxed[te]), cal))
open(f'{OUT}/visibility_law_S2A.txt', 'w').write('\n'.join(out) + '\n')
md += ['## 2f. Logistic models, fitted on two sessions, tested on the third', '',
       'Same format as work/r2/tables/visibility_law.txt (bins [0,.3),[.3,.6),[.6,.8),[.8,1.0]; coef order = '
       'intercept then the listed variables). Lab reference (size only): held-out model log-lik afternoon -0.421, '
       'morning -0.978, noon -0.503.', '', '```'] + out + ['```', '']
open(f'{OUT}/results.md', 'w').write('\n'.join(md) + '\n')
print('\n'.join(md))
