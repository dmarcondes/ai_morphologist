"""mines_in_view.py (r3): number of layout sites in view per registered frame, r2 vs repaired layout; Gamma by moments.
Analysis only (the layout is built from the targets).  Output: work/r3/tables/mines_in_view_repaired.txt
Run:  python3 work/r3/layout/mines_in_view.py

"In view" = predicted centre anywhere in the frame (r2 definition, margin 0, pixel edges), registered frames only.
Counted per frame:  r2 = all 66 sites of the r2 layout (the eight removed sites included);
  boxed = sites of kind 'boxed' of the repaired layout (the "boxed-elsewhere" sites: boxed in at least one frame);
  boxed+probable = boxed sites + the probable never-boxed morning sites 190, 191.
  boxes = boxes (targets) of the frame (all; and without the 3 slip boxes).
sd is the population sd (ddof=0, as referee S's S2r_checks.py); the sample sd (ddof=1) is given too.
Gamma(shape, rate) by moments: shape = (mean/sd)^2, rate = mean/sd^2 (ddof=0 sd). Leave-one-session-out: estimated
on the frames of the two other sessions, with the held-out session's own mean and sd beside it.
Same for the margin-0.5-AT definition (centre >= 0.5 frame AT size inside) for comparison with the referee's 11.0.
"""
import os
import importlib.util
import numpy as np

LAB = '/lab'
HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('lt3', f'{HERE}/layout_tools.py')
lt = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(lt)
SESS = ['morning', 'noon', 'afternoon']
OUT = f'{LAB}/work/r3/tables/mines_in_view_repaired.txt'


def counts(margin_at):
    rows = []
    for path, name in ((lt.PKL_R2, 'r2'), (lt.PKL, 'r3')):
        L = lt.use_layout(path)
        for k in sorted(L['frames']):
            if not lt.registered(k):
                continue
            m = margin_at * lt.frame_at_size(k)
            v = lt.sites_in_view(k, m)
            fl = lt.box_flags(k)
            if name == 'r2':
                rows.append(dict(frame=k, sess=L['frames'][k]['sess'], r2=len(v)))
            else:
                r = [x for x in rows if x['frame'] == k][0]
                r['boxed'] = sum(x['kind'] == 'boxed' for x in v)
                r['boxed+probable'] = len(v)
                r['boxes'] = len(fl)
                r['boxes_no_slip'] = int((fl != 'slip').sum())
    return rows


def desc(x):
    x = np.asarray(x, float)
    q = np.percentile(x, [5, 25, 50, 75, 95])
    return (f'n {len(x):3d}  mean {x.mean():6.2f}  sd {x.std():5.2f} (ddof1 {x.std(ddof=1):5.2f})  min {x.min():3.0f}  '
            f'q05 {q[0]:5.1f}  q25 {q[1]:5.1f}  med {q[2]:5.1f}  q75 {q[3]:5.1f}  q95 {q[4]:5.1f}  max {x.max():3.0f}')


def gamma(x):
    x = np.asarray(x, float); m, s = x.mean(), x.std()
    return (m / s) ** 2, m / s ** 2


def main():
    out = []
    pr = lambda s='': (print(s), out.append(s))
    pr(__doc__.split('\n')[0]); pr()
    lt.use_layout(lt.PKL)
    pr('Layout: ' + lt.load()['note'].split('||')[1].strip()[:400] + ' ...'); pr()
    for margin_at, title in ((0.0, 'centre anywhere in the frame (r2 definition)'),
                             (0.5, 'centre >= 0.5 frame AT size inside (referee S 3.2a margin)')):
        rows = counts(margin_at)
        pr('=' * 100); pr(f'Sites in view per registered frame, {title}'); pr('=' * 100)
        for var in ('r2', 'boxed', 'boxed+probable', 'boxes', 'boxes_no_slip'):
            if margin_at > 0 and var.startswith('boxes'):
                continue
            pr(f'\n[{var}]')
            pr(f'  all        {desc([r[var] for r in rows])}')
            for s in SESS:
                pr(f'  {s:10s} {desc([r[var] for r in rows if r["sess"] == s])}')
            a, b = gamma([r[var] for r in rows])
            pr(f'  Gamma by moments, all sessions: shape {a:.3f} rate {b:.4f} (mean {a / b:.2f}, sd {np.sqrt(a) / b:.2f})')
            for s in SESS:
                tr = [r[var] for r in rows if r['sess'] != s]; te = np.array([r[var] for r in rows if r['sess'] == s], float)
                a, b = gamma(tr)
                pr(f'  LOSO, held out {s:9s}: estimated on the other two sessions (n {len(tr)}): shape {a:.3f} rate {b:.4f} '
                   f'(mean {a / b:.2f}, sd {np.sqrt(a) / b:.2f}) | held-out session mean {te.mean():.2f} sd {te.std():.2f}')
        if margin_at == 0:
            r2 = np.array([r['r2'] for r in rows], float); bx = np.array([r['boxed'] for r in rows], float)
            pr('\nCheck against referee S (REVIEW_S_2_reply1.md 2, S2r_checks.py item 1; centre anywhere, ddof=0):')
            pr(f'  with the eight sites (r2):   {r2.mean():.2f} sd {r2.std():.2f}   referee 13.49 sd 5.81')
            pr(f'  without them (r3 boxed):     {bx.mean():.2f} sd {bx.std():.2f}   referee 11.54 sd 4.65')
            pr('  by session (r3 boxed):       ' + ' / '.join(f'{np.mean([r["boxed"] for r in rows if r["sess"] == s]):.1f}'
                                                        for s in SESS) + '   referee 11.8 / 11.3 / 11.5')
        else:
            bx = np.array([r['boxed'] for r in rows], float); r2 = np.array([r['r2'] for r in rows], float)
            pr(f'\nCheck against referee S (REVIEW_S_2.md 3.2a table, margin 0.5 AT): r2 {r2.mean():.2f} (referee 12.9), '
               f'r3 boxed {bx.mean():.2f} (referee 11.0); by session r3 boxed ' +
               ' / '.join(f'{np.mean([r["boxed"] for r in rows if r["sess"] == s]):.1f}' for s in SESS) +
               ' (referee 11.3 / 10.8 / 10.9); r2 morning ' +
               f'{np.mean([r["r2"] for r in rows if r["sess"] == "morning"]):.1f} (referee 15.9)')
        pr()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, 'w').write('\n'.join(out) + '\n')


if __name__ == '__main__':
    main()
