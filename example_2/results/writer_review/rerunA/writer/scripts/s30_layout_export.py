"""s30_layout_export.py: export the lab's REPAIRED session layout (lab/work/r3/layout/layouts.pkl, read through
lab/work/r3/layout/layout_tools.py, loaded by path, read-only) to CSV, check the lab's layout numbers, measure the
projection-to-box-centre distance, and draw contact sheets of unboxed site views.

Outputs (writer/work/layout_export/): sites.csv, frames.csv, boxes_unassigned.csv, checks.txt,
unboxed_sample_A.png, unboxed_sample_B.png, unboxed_sample_A.csv, unboxed_sample_B.csv.
Run: /usr/bin/python3 writer/scripts/s30_layout_export.py   (one process, < 1 min)
"""
import sys
sys.dont_write_bytecode = True   # never write __pycache__ into lab/
import os
import csv
import json
import importlib.util
import numpy as np

ROOT = '/lab_writer/writer_review/rerunA'
LT_PATH = f'{ROOT}/lab/work/r3/layout/layout_tools.py'
DATA = f'{ROOT}/data'
OUT = f'{ROOT}/writer/work/layout_export'
SESS = ['morning', 'noon', 'afternoon']
SEED = 20261129
BORDER = 20      # px: views closer than this to the frame border are not sampled for the sheets
HALF = 40        # crop half-size (80x80)
MAG = 3

_spec = importlib.util.spec_from_file_location('lt3_writer', LT_PATH)
lt = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(lt)
L = lt.use_layout(lt.PKL)          # the repaired r3 layout (the default; explicit here)
H, W = L['H'], L['W']
os.makedirs(OUT, exist_ok=True)
LOG = []


def pr(s=''):
    print(s); LOG.append(str(s))


def group(cls):
    return cls[:2].upper() if cls[:2] in ('ap', 'at') else 'unknown'


def fmt(v):
    if isinstance(v, (bool, np.bool_)):
        return int(v)
    if isinstance(v, (float, np.floating)):
        return '' if not np.isfinite(v) else round(float(v), 3)
    return v


def write_csv(path, rows, keys):
    with open(path, 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(keys)
        for r in rows:
            w.writerow([fmt(r[k]) for k in keys])


# ------------------------------------------------------------------ 1. export
site_rows, frame_rows, unassigned = [], [], []
for k in sorted(L['frames']):
    f = L['frames'][k]
    tgt = np.load(f'{DATA}/{k}/frame_target.npz')
    assert np.allclose(tgt['boxes'], f['boxes']) and list(tgt['classes']) == list(f['classes']), k
    assert json.load(open(f'{DATA}/{k}/frame.json'))['time_of_day'] == f['sess'], k
    B = np.asarray(f['boxes'], float); bs = lt.box_sites(k); fl = lt.box_flags(k)
    reg = lt.registered(k)
    for bi in range(len(B)):
        if bs[bi] < 0:
            unassigned.append(dict(frame=k, session=f['sess'], registered=reg, box=bi, cls=f['classes'][bi],
                                   y0=B[bi, 0], x0=B[bi, 1], y1=B[bi, 2], x1=B[bi, 3], size=f['size'][bi],
                                   flag=fl[bi], site_r2=int(lt.box_sites_r2(k)[bi])))
    n_in = 0
    if reg:
        A = lt.frame_at_size(k)
        # all current sites of the session (boxed + probable) plus the removed r2 sites, projected
        sids = lt.session_sites(f['sess'])
        rem = sorted(q for q, v in lt.removed_sites().items() if v['sess'] == f['sess'])
        a, c = f['G']
        for q in sids + rem:
            s = L['sites'][q] if q in L['sites'] else lt.removed_sites()[q]
            p = (complex(*s['map_xy']) - c) / a; y, x = p.imag, p.real
            if not ((x >= -0.5) & (x <= W - 0.5) & (y >= -0.5) & (y <= H - 0.5)):
                continue
            kind = 'removed_r3' if q in rem else s.get('kind', 'boxed')
            hit = np.where(bs == q)[0] if kind != 'removed_r3' else np.zeros(0, int)
            bi = int(hit[0]) if len(hit) else -1
            dmin = min(y + 0.5, H - 0.5 - y, x + 0.5, W - 0.5 - x)
            r = dict(frame=k, session=f['sess'], registered=1, site=q, label=s['label'], kind=kind,
                     site_cls=s['cls'], site_group=group(s['cls']), cls_consistency=s.get('cls_consistency', np.nan),
                     site_n_boxed=s['n_boxed'], y=y, x=x, at_size_px=A, exp_size_px=s['rel_size'] * A,
                     exp_half_px=s['rel_size'] * A / 2, border_dist_px=dmin,
                     halfAT_inside=int(dmin >= 0.5 * A), boxed=int(bi >= 0), box_idx=bi,
                     box_flag=fl[bi] if bi >= 0 else '', box_cls=f['classes'][bi] if bi >= 0 else '',
                     box_cy=(B[bi, 0] + B[bi, 2]) / 2 if bi >= 0 else np.nan,
                     box_cx=(B[bi, 1] + B[bi, 3]) / 2 if bi >= 0 else np.nan,
                     box_size_px=f['size'][bi] if bi >= 0 else np.nan)
            r['dist_px'] = np.hypot(r['y'] - r['box_cy'], r['x'] - r['box_cx']) if bi >= 0 else np.nan
            site_rows.append(r)
            n_in += kind == 'boxed'
        # consistency with the lab's own function
        v = lt.sites_in_view(k)
        mine = sorted(r['site'] for r in site_rows if r['frame'] == k and r['kind'] != 'removed_r3')
        assert mine == sorted(x['site'] for x in v), k
    frame_rows.append(dict(frame=k, session=f['sess'], registered=int(reg), how=f['how'],
                           at_size_px=lt.frame_at_size(k) if reg else np.nan,
                           n_sites_in_view=n_in if reg else '',
                           n_sites_in_view_incl_probable=sum(1 for r in site_rows if r['frame'] == k and
                                                             r['kind'] != 'removed_r3') if reg else '',
                           n_sites_in_view_halfAT=sum(1 for r in site_rows if r['frame'] == k and r['kind'] == 'boxed'
                                                      and r['halfAT_inside']) if reg else '',
                           n_boxes=len(B), n_boxes_on_site=int((bs >= 0).sum()),
                           n_boxes_unassigned=int((bs < 0).sum())))

SK = ['frame', 'session', 'registered', 'site', 'label', 'kind', 'site_cls', 'site_group', 'cls_consistency',
      'site_n_boxed', 'y', 'x', 'at_size_px', 'exp_size_px', 'exp_half_px', 'border_dist_px', 'halfAT_inside',
      'boxed', 'box_idx', 'box_flag', 'box_cls', 'box_cy', 'box_cx', 'box_size_px', 'dist_px']
write_csv(f'{OUT}/sites.csv', site_rows, SK)
write_csv(f'{OUT}/frames.csv', frame_rows, list(frame_rows[0]))
write_csv(f'{OUT}/boxes_unassigned.csv', unassigned, list(unassigned[0]))

# ------------------------------------------------------------------ 2. checks
pr('# s30 checks on the repaired layout (lab/work/r3/layout/layouts.pkl)')
reg = [r for r in frame_rows if r['registered']]
pr(f'registered frames: {len(reg)} of {len(frame_rows)}; by session ' +
   ' / '.join(str(sum(r["session"] == s for r in reg)) for s in SESS))
pr(f'boxes: {sum(r["n_boxes"] for r in frame_rows)}; unassigned: {len(unassigned)} '
   f'({sum(u["flag"] == "slip" for u in unassigned)} slip, {sum(u["flag"] == "unregistered" for u in unassigned)} '
   f'in unregistered frames, {sum(u["flag"] not in ("slip", "unregistered") for u in unassigned)} other)')
for var, name in (('n_sites_in_view', "kind 'boxed', centre in frame"),
                  ('n_sites_in_view_incl_probable', 'boxed + probable, centre in frame'),
                  ('n_sites_in_view_halfAT', "kind 'boxed', centre >= 0.5 AT inside")):
    x = np.array([r[var] for r in reg], float)
    pr(f'sites in view per registered frame [{name}]: mean {x.mean():.3f} sd {x.std():.3f} (ddof1 {x.std(ddof=1):.3f}) '
       f'min {x.min():.0f} median {np.median(x):.0f} max {x.max():.0f}; by session ' +
       ' / '.join(f'{np.mean([r[var] for r in reg if r["session"] == s]):.2f}' for s in SESS))
bx = [r for r in site_rows if r['kind'] == 'boxed']
half = [r for r in bx if r['halfAT_inside']]
pr(f'views of boxed sites, centre in frame: {len(bx)}, without a box {sum(1 - r["boxed"] for r in bx)}')
pr(f'views of boxed sites, centre >= 0.5 frame AT size inside (lab visibility.py definition): {len(half)}, '
   f'without a box {sum(1 - r["boxed"] for r in half)}')
pr(f'probable sites 190/191 views (centre in frame): {sum(r["kind"] == "probable_unboxed" for r in site_rows)}, '
   f'(>= 0.5 AT inside) {sum(r["kind"] == "probable_unboxed" and r["halfAT_inside"] for r in site_rows)}; '
   f'removed-site projections exported (not counted): {sum(r["kind"] == "removed_r3" for r in site_rows)}')
bad = [r for r in bx if r['boxed'] and group(r['box_cls']) != r['site_group']]
pr(f'boxed views whose box class group differs from the site majority group: {len(bad)}')
pr('P(box | site in view) [boxed sites; >=0.5 AT inside | centre in frame]:')
for g in ('AT', 'AP'):
    for s in SESS + ['all']:
        a = [r for r in half if r['site_group'] == g and (s == 'all' or r['session'] == s)]
        b = [r for r in bx if r['site_group'] == g and (s == 'all' or r['session'] == s)]
        pr(f'  {g} {s:9s}: {sum(r["boxed"] for r in a)}/{len(a)} = {np.mean([r["boxed"] for r in a]):.3f} | '
           f'{sum(r["boxed"] for r in b)}/{len(b)} = {np.mean([r["boxed"] for r in b]):.3f}')

# ------------------------------------------------------------------ 3. projection vs box centre
pr('\nDistance projected site -> centre of its box, boxed views (px; and in frame AT sizes):')


def q(x):
    x = np.asarray(x, float)
    return f'n {len(x):4d} median {np.median(x):5.2f} p90 {np.percentile(x, 90):5.2f} max {x.max():6.2f}'


bv = [r for r in bx if r['boxed']]
for s in SESS + ['all']:
    v = [r for r in bv if s == 'all' or r['session'] == s]
    pr(f'  in-sample  {s:9s} px: {q([r["dist_px"] for r in v])} | AT: {q([r["dist_px"] / r["at_size_px"] for r in v])}')
# leave-one-box-out: refit the frame's similarity (least squares, complex) without the box, predict its site
loo = []
for k in sorted(L['frames']):
    f = L['frames'][k]
    if not f['registered']:
        continue
    v = [r for r in bv if r['frame'] == k]
    if len(v) < 3:
        continue
    zf = np.array([r['box_cx'] + 1j * r['box_cy'] for r in v])
    zm = np.array([complex(*L['sites'][r['site']]['map_xy']) for r in v])
    for i, r in enumerate(v):
        m = np.arange(len(v)) != i
        X = np.column_stack([zf[m], np.ones(m.sum())])
        (a, c), *_ = np.linalg.lstsq(X, zm[m], rcond=None)
        p = (zm[i] - c) / a
        loo.append(dict(session=r['session'], d=abs(p - zf[i]), A=r['at_size_px'], disp=r['box_flag'] == 'displaced'))
for s in SESS + ['all']:
    v = [r for r in loo if s == 'all' or r['session'] == s]
    pr(f'  leave-1-out {s:9s} px: {q([r["d"] for r in v])} | AT: {q([r["d"] / r["A"] for r in v])}')
dd = [r for r in bv if r['box_flag'] == 'displaced']
pr('  displaced boxes (border-cut copies re-assigned by the repair), in-sample px: ' +
   ', '.join(f'{r["frame"]} b{r["box_idx"]} {r["dist_px"]:.1f}' for r in dd))
top = sorted(bv, key=lambda r: -r['dist_px'] / r['at_size_px'])[:8]
pr('  largest in-sample distances: ' + '; '.join(f'{r["frame"]} {r["label"]} b{r["box_idx"]} {r["dist_px"]:.1f}px '
                                                f'({r["dist_px"] / r["at_size_px"]:.2f} AT{", " + r["box_flag"] if r["box_flag"] else ""})'
                                                for r in top))

# ------------------------------------------------------------------ 4. contact sheets
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

pool = [r for r in half if not r['boxed'] and r['border_dist_px'] >= BORDER]
rng = np.random.default_rng(SEED)
pr(f'\nunboxed views (>=0.5 AT inside) with centre >= {BORDER} px from the border: {len(pool)} '
   f'(AT {sum(r["site_group"] == "AT" for r in pool)}, AP {sum(r["site_group"] == "AP" for r in pool)})')
sheets = {'A': [], 'B': []}
for g in ('AT', 'AP'):
    for s in SESS:
        v = [r for r in pool if r['site_group'] == g and r['session'] == s]
        idx = rng.permutation(len(v))
        v = [v[i] for i in idx]
        sheets['A'] += [('A', g, s, r) for r in v[0::2]]
        sheets['B'] += [('B', g, s, r) for r in v[1::2]]


def pick(cands):
    """12 AT + 12 AP if possible, round-robin over sessions; fill AT shortfall with AP."""
    out = []
    for g, n in (('AT', 12),):
        by = {s: [c[3] for c in cands if c[1] == g and c[2] == s] for s in SESS}
        while len(out) < n and any(by.values()):
            for s in SESS:
                if by[s] and len(out) < n:
                    out.append(by[s].pop(0))
    nap = 24 - len(out)
    by = {s: [c[3] for c in cands if c[1] == 'AP' and c[2] == s] for s in SESS}
    while nap > 0 and any(by.values()):
        for s in SESS:
            if by[s] and nap > 0:
                out.append(by[s].pop(0)); nap -= 1
    return out


def crop(img, y, x):
    cy, cx = int(round(y)), int(round(x))
    P = np.pad(img, ((HALF, HALF), (HALF, HALF), (0, 0)), constant_values=128)
    c = P[cy:cy + 2 * HALF, cx:cx + 2 * HALF]
    return np.repeat(np.repeat(c, MAG, 0), MAG, 1)


def ticks(c):
    """red ticks at the crop edges on the centre row/column; the centre itself is left untouched"""
    n = c.shape[0]; m = n // 2; t = int(0.12 * n); c = c.copy()
    for sl in (slice(0, t), slice(n - t, n)):
        c[m - 1:m + 1, sl] = (255, 0, 0); c[sl, m - 1:m + 1] = (255, 0, 0)
    return c


TILE = 2 * HALF * MAG; GAP = 8; COLGAP = 36; TITLE = 22
for name in ('A', 'B'):
    sel = pick(sheets[name])
    ncol = 3; nrow = int(np.ceil(len(sel) / ncol))
    Wp = ncol * (2 * TILE + GAP) + (ncol - 1) * COLGAP + 20; Hp = nrow * (TILE + TITLE + 10) + 10
    fig = plt.figure(figsize=(Wp / 100, Hp / 100), dpi=100)   # pixel-exact: figimage, no resampling
    for i, r in enumerate(sel):
        rgb = np.load(f'{DATA}/{r["frame"]}/rgb.npy'); lw = np.load(f'{DATA}/{r["frame"]}/lwir.npy')
        x0 = 10 + (i % ncol) * (2 * TILE + GAP + COLGAP); ytop = 10 + (i // ncol) * (TILE + TITLE + 10)
        for j, img in enumerate((rgb, lw)):
            c = ticks(crop(img, r['y'], r['x']))
            fig.figimage(c, xo=x0 + j * (TILE + GAP), yo=Hp - ytop - TITLE - TILE, origin='upper')
        fig.text(x0 / Wp, 1 - (ytop + TITLE - 6) / Hp,
                 f'{r["frame"]} {r["site"]} {r["site_cls"]} {r["exp_size_px"]:.1f}px (AT {r["at_size_px"]:.0f})'
                 '   [rgb | lwir]', fontsize=10)
    fig.savefig(f'{OUT}/unboxed_sample_{name}.png', dpi=100); plt.close(fig)
    write_csv(f'{OUT}/unboxed_sample_{name}.csv', sel, SK)
    pr(f'sheet {name}: {len(sel)} views, AT {sum(r["site_group"] == "AT" for r in sel)}, AP '
       f'{sum(r["site_group"] == "AP" for r in sel)}; by session ' +
       ' / '.join(str(sum(r["session"] == s for r in sel)) for s in SESS))

open(f'{OUT}/checks.txt', 'w').write('\n'.join(LOG) + '\n')
