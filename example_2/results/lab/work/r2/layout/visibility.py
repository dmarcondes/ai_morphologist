"""visibility.py: P(box | mine site in view) from the session layouts.  Analysis only.
Writes work/r2/layout/visibility.tsv (one row per registered frame x site at least 0.5 frame-AT-size inside the
frame) and work/r2/layout/visibility.md (by session x AP/AT x expected box size bin).
Run: python3 work/r2/layout/visibility.py"""
import os
import sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout_tools as lt  # noqa: E402

BINS = [0, 6, 9, 12, 16, 22, 30, np.inf]
SESS = ['morning', 'noon', 'afternoon']


def wilson(k, n, z=1.96):
    if n == 0:
        return np.nan, np.nan
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(c - h, 0.0), min(c + h, 1.0)


def main():
    L = lt.load()
    rows = []
    for k in sorted(L['frames']):
        if not lt.registered(k):
            continue
        A = lt.frame_at_size(k)
        for v in lt.sites_in_view(k, margin=0.5 * A):
            rows.append(dict(sess=L['frames'][k]['sess'], frame=k, site=v['site'], label=v['label'], cls=v['cls'],
                             exp_size=v['exp_size'], at_size=A, boxed=int(v['boxed']), n_boxed=v['n_boxed']))
    with open(f'{HERE}/visibility.tsv', 'w') as fh:
        keys = ['sess', 'frame', 'site', 'label', 'cls', 'exp_size', 'at_size', 'boxed', 'n_boxed']
        fh.write('\t'.join(keys) + '\n')
        for r in rows:
            fh.write('\t'.join(f'{r[x]:.2f}' if isinstance(r[x], float) else str(r[x]) for x in keys) + '\n')
    lab = [f'{BINS[i]:g}-{BINS[i + 1]:g}' if np.isfinite(BINS[i + 1]) else f'>={BINS[i]:g}' for i in range(len(BINS) - 1)]
    md = ['# P(box | mine site in view), from the session layouts', '',
          'Source: `visibility.tsv` (built by `visibility.py` from `layouts.pkl`). A case = registered frame x layout site '
          'whose predicted centre is at least 0.5 x frame AT size (layout-predicted) inside the frame. '
          'Class group = AP/AT of the site majority class. Expected size = site median (box size / frame AT size) x frame AT size, '
          'box size = sqrt(h*w) px. Cell = boxed / in view (fraction) [95% Wilson interval].', '']
    for title, keep in (('All sites', lambda r: True), ('Sites boxed in >= 2 frames of the session (as P1_map_s1_visibility)',
                                                        lambda r: r['n_boxed'] >= 2),
                        ('Sites boxed in >= 5 frames of the session', lambda r: r['n_boxed'] >= 5)):
        md += [f'## {title}', '', '| session | class | ' + ' | '.join(f'{b} px' for b in lab) + ' | all |',
               '|---|---|' + '---|' * len(BINS)]
        for s in SESS:
            for g in ('AT', 'AP'):
                sel = [r for r in rows if keep(r) and r['sess'] == s and r['cls'][:2].upper() == g]
                cells = []
                for i in range(len(BINS) - 1):
                    q = [r for r in sel if BINS[i] <= r['exp_size'] < BINS[i + 1]]
                    cells.append(_cell(q))
                md.append(f'| {s} | {g} | ' + ' | '.join(cells) + f' | {_cell(sel)} |')
        md.append('')
    n0 = sum(1 for r in rows if not r['boxed'])
    md += [f'Total cases {len(rows)}, of which without a box {n0}. '
           f'(P counted 842 site-in-frame cases without a box with the centre anywhere in the frame; 815 with the 0.5 AT margin '
           f'computed from the frame\'s box median AT size; here the margin uses the layout-predicted AT size.)']
    open(f'{HERE}/visibility.md', 'w').write('\n'.join(md) + '\n')
    print('\n'.join(md))


def _cell(q):
    n = len(q); k = sum(r['boxed'] for r in q)
    if n == 0:
        return '-'
    lo, hi = wilson(k, n)
    return f'{k}/{n} ({k / n:.2f}) [{lo:.2f}-{hi:.2f}]'


if __name__ == '__main__':
    main()
