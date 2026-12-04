# P2_mass_stats.py : stability tables for the fixed-window measures (from /tmp/p2/mass/pairs.npz) vs the lab's four sizes,
# and the named-place ln ratios / z / rank. -> /tmp/p2/mass/tables.md, /tmp/p2/mass/best.json
import json, math, numpy as np
OUT = '/tmp/p2/mass/'
LAB = '/lab/'
X = np.load(LAB+'work/r2/k9_size_b2.npy'); Z = np.load(OUT+'pairs.npz')
SPL = (('all', np.ones(len(X), bool)), ('<1', X[:, 5] < 1), ('>=1', X[:, 5] >= 1))

def st(a, b, sel):
    ok = sel & (a > 0) & (b > 0); lr = np.log(a[ok]/b[ok])
    if ok.sum() < 3: return dict(n=int(ok.sum()))
    m = np.median(lr)
    return dict(n=int(ok.sum()), med=m, spr=1.4826*np.median(np.abs(lr-m)), q=np.quantile(np.abs(lr), [.5, .75, .9]))

def fmt(name, a, b):
    s = []
    for nm, sel in SPL:
        d = st(a, b, sel)
        if 'med' not in d: s.append('n %d' % d['n']); continue
        s.append('%2d %+.2f **%.3f** %.2f/%.2f/**%.2f**' % (d['n'], d['med'], d['spr'], *d['q']))
    return '| %s | %s |' % (name, ' | '.join(s))

lines = ['| quantity | all: n med **spread** q50/q75/**q90** | prior extent <1 mm² | prior extent ≥1 mm² |', '|---|---|---|---|']
for nm, c in (('LAB body area', 2), ('LAB extent', 4), ('LAB mass', 6), ('LAB edge height', 8)):
    lines.append(fmt(nm, X[:, c], X[:, c+1]))
rank = []
QN = {'med': 'Q1 median-annulus', 'plane': 'Q1 plane', 'thr': 'Q3 thresholded', 'thrG': 'Q3 thresholded on G'}
for var in ('L', 'raw'):
    lines.append('| **%s** | | | |' % ('(a) L = ln(raw+1)' if var == 'L' else '(b) raw'))
    for q in ('med', 'plane', 'thr', 'thrG'):
        for R in ('0.5', '1.0', '1.5', '2.0', '3.0', '4.0', 'star'):
            a, b = Z[f'{var}|{q}|{R}|recent'], Z[f'{var}|{q}|{R}|prior']
            lab = '%s R=%s%s' % (QN[q], 'R*' if R == 'star' else R, '' if R != 'star' else ' (Q2)' if q in ('med', 'plane') else '')
            lines.append('| %s %s |' % (var, lab) + fmt('', a, b)[3:])
            d = st(a, b, np.ones(len(X), bool))
            if 'med' in d: rank.append((d['spr'], d['q'][2], var, q, R, d['n']))
    a, b = Z[f'{var}|tophat|star|recent'], Z[f'{var}|tophat|star|prior']
    lines.append('| %s Q4 top-hat R* |' % var + fmt('', a, b)[3:])
    d = st(a, b, np.ones(len(X), bool)); rank.append((d['spr'], d['q'][2], var, 'tophat', 'star', d['n']))
open(OUT+'tables.md', 'w').write('\n'.join(lines)+'\n')
print('\n'.join(lines))
print('\nranked by q90 (all 70) [spread, q90, var, q, R, n]:')
for r in sorted(rank, key=lambda r: r[1])[:15]: print('  %.3f %.2f %s %s %s %d' % r)
print('ranked by spread:')
for r in sorted(rank, key=lambda r: r[0])[:15]: print('  %.3f %.2f %s %s %s %d' % r)

# ---- fixed-radius top-hat (P2_mass_th.py) ----
T = dict(np.load(OUT+'th_pairs.npz')); Z = dict(Z); Z.update(T)
L2 = ['| quantity | all | <1 mm² | ≥1 mm² |', '|---|---|---|---|']
for var in ('raw', 'L'):
    for R in ('0.5', '1.0', '1.5', '2.0', '3.0', '4.0'):
        k = f'{var}|tophat|{R}'
        if k+'|recent' in Z: L2.append('| %s Q4 top-hat fixed R=%s |' % (var, R) + fmt('', Z[k+'|recent'], Z[k+'|prior'])[3:])
open(OUT+'tables_th.md', 'w').write('\n'.join(L2)+'\n'); print('\n'.join(L2))

# ---- named places ----
N = json.load(open(OUT+'th_named.json'))
def ref(var, q, R):
    a, b = Z[f'{var}|{q}|{R}|recent'], Z[f'{var}|{q}|{R}|prior']; ok = (a > 0) & (b > 0); lr = np.log(a[ok]/b[ok])
    m = np.median(lr); return lr, m, 1.4826*np.median(np.abs(lr-m))
L3 = []
for var in ('raw', 'L'):
    L3 += ['', '### working image %s' % var, '', '| # | place | R mm | quantity | recent | prior | ln(rec/prior) | spread(70) | z | z-centred | #pairs with larger ln | n ref |', '|---|---|---|---|---|---|---|---|---|---|---|---|']
    for j, d in enumerate(N):
        A, B = d[f'{var}_recent'], d[f'{var}_prior']
        for R in ('2.0', '3.0', '4.0'):
            for q, nm in (('med', 'M median-annulus'), ('plane', 'M plane'), ('thr', 'Q3 thr'), ('thrG', 'Q3 thr on G'), ('tophat', 'top-hat'), ('ncomp', '#components ≥0.02mm²')):
                a = A['tophat'][R] if q == 'tophat' else A['res'][R][q]; b = B['tophat'][R] if q == 'tophat' else B['res'][R][q]
                if q == 'ncomp':
                    L3.append('| %d | %s | %s | %s | %d | %d | | | | | | |' % (j+1, d['note'][:22], R, nm, a, b)); continue
                if a > 0 and b > 0:
                    lr0, m, s = ref(var, q, R); l = math.log(a/b)
                    L3.append('| %d | %s | %s | %s | %.4g | %.4g | %+.2f | %.3f | %+.1f | %+.1f | %d/%d | %d |' % (j+1, d['note'][:22], R, nm, a, b, l, s, l/s, (l-m)/s, (lr0 > l).sum(), len(lr0), len(lr0)))
                else:
                    L3.append('| %d | %s | %s | %s | %.4g | %.4g | n/a (≤0) | | | | | |' % (j+1, d['note'][:22], R, nm, a, b))
        L3.append('| %d | centres | | recent %s→(%.0f,%.0f) prior %s→(%.0f,%.0f); thresholded px within 3 mm rec/prior %d/%d | | | | | | | | |' % (j+1, d['given_recent'], *A['ctr'], d['given_prior'], *B['ctr'], A['nthr3mm'], B['nthr3mm']))
open(OUT+'tables_named.md', 'w').write('\n'.join(L3)+'\n')
