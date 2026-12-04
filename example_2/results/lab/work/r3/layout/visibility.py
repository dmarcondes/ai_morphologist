"""visibility.py (r3): P(box | mine site in view) on the REPAIRED layout, and the held-out annotator law.  Analysis only.
Copied from work/r2/layout/visibility.py (case definition unchanged); the logistic law follows referee S's
reviews/S2_H_boxlaw.py (features 1, log expected size, AP; ridge 1e-3; fitted on two sessions, scored on the third;
constant = boxed share of the two training sessions).

Writes work/r3/tables/visibility_repaired.tsv (one row per registered frame x site whose predicted centre is at least
0.5 frame AT size inside; probable never-boxed sites included with kind 'probable_unboxed', exp_size NaN) and
work/r3/tables/visibility_repaired.md.  Run: python3 work/r3/layout/visibility.py
"""
import os
import importlib.util
import numpy as np
from scipy.optimize import minimize

LAB = '/lab'
HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('lt3', f'{HERE}/layout_tools.py')
lt = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(lt)
TAB = f'{LAB}/work/r3/tables'
BINS = [0, 6, 9, 12, 16, np.inf]
SESS = ['morning', 'noon', 'afternoon']
EIGHT = {113, 114, 115, 117, 119, 120, 123, 219}


def wilson(k, n, z=1.96):
    if n == 0:
        return np.nan, np.nan
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(c - h, 0.0), min(c + h, 1.0)


def cases(path):
    L = lt.use_layout(path)
    rows = []
    for k in sorted(L['frames']):
        if not lt.registered(k):
            continue
        A = lt.frame_at_size(k)
        for v in lt.sites_in_view(k, margin=0.5 * A):
            rows.append(dict(sess=L['frames'][k]['sess'], frame=k, site=v['site'], label=v['label'], kind=v['kind'],
                             cls=v['cls'], exp_size=v['exp_size'], at_size=A, boxed=int(v['boxed']), n_boxed=v['n_boxed']))
    return rows


def fit(X, y):
    f = lambda w: np.sum(np.logaddexp(0, X @ w) - y * (X @ w)) + 1e-3 * w @ w
    return minimize(f, np.zeros(X.shape[1])).x


def ll(p, y):
    p = np.clip(p, 1e-4, 1 - 1e-4)
    return float(np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)))


def law(R):
    out = {}
    X = lambda S: np.array([np.ones(len(S)), np.log([r['exp_size'] for r in S]),
                            np.array([r['cls'].startswith('ap') for r in S], float)]).T
    for held in SESS:
        tr = [r for r in R if r['sess'] != held]; te = [r for r in R if r['sess'] == held]
        y = np.array([r['boxed'] for r in tr], float); yt = np.array([r['boxed'] for r in te], float)
        w = fit(X(tr), y); p = 1 / (1 + np.exp(-X(te) @ w))
        out[held] = dict(model=ll(p, yt), const=ll(np.full(len(yt), y.mean()), yt), own=ll(np.full(len(yt), yt.mean()), yt),
                         n=len(te), w=w)
    return out


def _cell(q):
    n = len(q); k = sum(r['boxed'] for r in q)
    if n == 0:
        return '-'
    lo, hi = wilson(k, n)
    return f'{k}/{n} ({k / n:.2f}) [{lo:.2f}-{hi:.2f}]'


def table(R, md, title):
    lab = [f'{BINS[i]:g}-{BINS[i + 1]:g}' if np.isfinite(BINS[i + 1]) else f'>={BINS[i]:g}' for i in range(len(BINS) - 1)]
    lab[0] = '<6'
    md += [f'## {title}', '', '| session | class | ' + ' | '.join(f'{b} px' for b in lab) + ' | all |',
           '|---|---|' + '---|' * len(BINS)]
    groups = [('all sessions', 'AT')] + [(s, g) for s in SESS for g in ('AT', 'AP')]
    for s, g in groups:
        sel = [r for r in R if (s == 'all sessions' or r['sess'] == s) and r['cls'][:2].upper() == g]
        cells = [_cell([r for r in sel if BINS[i] <= r['exp_size'] < BINS[i + 1]]) for i in range(len(BINS) - 1)]
        md.append(f'| {s} | {g} | ' + ' | '.join(cells) + f' | {_cell(sel)} |')
    md.append('')


def main():
    os.makedirs(TAB, exist_ok=True)
    rows = cases(lt.PKL)
    with open(f'{TAB}/visibility_repaired.tsv', 'w') as fh:
        keys = ['sess', 'frame', 'site', 'label', 'kind', 'cls', 'exp_size', 'at_size', 'boxed', 'n_boxed']
        fh.write('\t'.join(keys) + '\n')
        for r in rows:
            fh.write('\t'.join(f'{r[x]:.2f}' if isinstance(r[x], float) else str(r[x]) for x in keys) + '\n')
    R = [r for r in rows if r['kind'] == 'boxed']
    P = [r for r in rows if r['kind'] != 'boxed']
    md = ['# P(box | mine site in view), repaired layout (work/r3/layout/layouts.pkl)', '',
          'Case = registered frame x site whose predicted centre is at least 0.5 x frame AT size (layout-predicted) inside '
          'the frame (as work/r2/layout/visibility.py and referee S). Class group = AP/AT of the site majority box class. '
          'Expected size = site median (box size / frame AT size) x frame AT size, box size = sqrt(h*w) px. '
          'Cell = boxed / in view (fraction) [95% Wilson interval]. Boxed sites only; the probable never-boxed sites '
          f'(190, 191; no size, no class) give {len(P)} further cases, none boxed by construction.', '',
          f'Cases (boxed sites): {len(R)}, boxed {sum(r["boxed"] for r in R)}, without a box {sum(1 - r["boxed"] for r in R)} '
          f'(referee S, eight sites removed from the r2 layout: 471 without a box).', '']
    table(R, md, 'Repaired layout, all boxed sites')
    # referee like-for-like: r2 layout minus the eight sites (no re-assignment of the displaced boxes)
    R2 = [r for r in cases(lt.PKL_R2) if r['site'] not in EIGHT]
    lt.use_layout(lt.PKL)
    md += [f'Like-for-like check (r2 layout with the eight sites dropped, displaced boxes not re-assigned; referee S\'s '
           f'construction): cases {len(R2)}, without a box {sum(1 - r["boxed"] for r in R2)}.', '']
    table(R2, md, 'r2 layout minus the eight sites (referee S, REVIEW_S_2.md 3.2c)')
    md += ['Referee S (REVIEW_S_2.md 3.2c): AT all sessions 7/11, 18/21, 109/110, 302/311, 799/803; AP noon 17/73, 73/102, '
           '33/50, 39/50, 32/40; AP afternoon 7/118, 24/46, 31/32, 18/19, 27/27; AP morning 0/62, 1/89, 4/37, 13/18, 11/17.', '']
    md += ['## Annotator law: logistic P(box) in (log expected size, AP), fitted on two sessions, held-out log-likelihood '
           'per case on the third', '',
           '| layout | held out | cases | model | constant (training share) | held-out session\'s own share |', '|---|---|---|---|---|---|']
    for name, S in (('repaired (r3)', R), ('r2 minus the eight (referee construction)', R2),
                    ('r2, all sites (as the lab in round 2)', [r for r in cases(lt.PKL_R2)])):
        o = law(S)
        for h in SESS:
            md.append(f"| {name} | {h} | {o[h]['n']} | {o[h]['model']:.3f} | {o[h]['const']:.3f} | {o[h]['own']:.3f} |")
    lt.use_layout(lt.PKL)
    md += ['', 'Referee S (S2_H_boxlaw.py, "size+AP", eight sites removed): model -0.30 / -0.34 / -0.24 against constant '
           '-0.59 / -0.48 / -0.61 (morning / noon / afternoon); all sites (lab): -0.99 / -0.55 / -0.42 against -0.83 / -0.60 / -0.61.', '']
    o = law(R)
    md += ['Coefficients (intercept, log size, AP) of the repaired-layout fits: ' +
           '; '.join(f"held out {h}: {np.round(o[h]['w'], 2).tolist()}" for h in SESS) + '.']
    open(f'{TAB}/visibility_repaired.md', 'w').write('\n'.join(md) + '\n')
    print('\n'.join(md))


if __name__ == '__main__':
    main()
