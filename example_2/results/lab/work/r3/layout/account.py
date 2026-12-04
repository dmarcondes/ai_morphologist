"""account.py (r3): account a run's errors against the REPAIRED session layouts.  Analysis tool only.
Copied from work/r2/layout/account.py; same CLI and evaluation, with the r3 layout (work/r3/layout/repair.py).

usage: python3 work/r3/layout/account.py PRED.npz [threshold] OUT_PREFIX [--no-repair]

--no-repair: use the r2 layout (work/r2/layout/layouts.pkl) through the r3 code; reproduces the r2 account.
PRED.npz: one array per frame id (rows y, x, score) and '<fid>_thr' scalars.
Threshold: if given, used for every frame; else the per-frame '<fid>_thr'.
Evaluation: work/lib/evalmines.py count() (box + 2 px, one-to-one, answers by decreasing score).
Writes OUT_PREFIX.md, OUT_PREFIX_objects.tsv (one row per physical site + pseudo-rows), OUT_PREFIX_answers.tsv.

Answer-on-no-box categories (tolerance TOL_AT = 0.5 frame AT size, nearest projected site of the session):
  a_unboxed_ge5   on a boxed-elsewhere site that has no box in this frame, site boxed in >= 5 frames of the session
  a_unboxed_lt5   same, site boxed in < 5 frames
  a_probable      on a probable never-boxed site (kind 'probable_unboxed'; repaired layout only)
  a0_boxed_site   within tolerance of a site that IS boxed in this frame
  b_no_site       no site within tolerance
  c_unregistered  frame not registered to the layout
Misses: per physical site; pseudo-rows (not sites) for boxes in unregistered frames (NO_SITE) and slip boxes (SLIP).
"""
import sys
import os
import collections
import importlib.util
import numpy as np

LAB = '/lab'
HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('lt3', f'{HERE}/layout_tools.py')
lt = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(lt)
_spec = importlib.util.spec_from_file_location('evalmines', f'{LAB}/work/lib/evalmines.py')
evalmines = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(evalmines)

TOL_AT = 0.5
MIN_BOXED = 5
SESS = ['morning', 'noon', 'afternoon']
CATS = ['a_unboxed_ge5', 'a_unboxed_lt5', 'a_probable', 'a0_boxed_site', 'b_no_site', 'c_unregistered']


def main(argv):
    repair = '--no-repair' not in argv
    argv = [a for a in argv if a != '--no-repair']
    if len(argv) == 3:
        pred, thr, prefix = argv[0], float(argv[1]), argv[2]
    elif len(argv) == 2:
        pred, thr, prefix = argv[0], None, argv[1]
    else:
        sys.exit(__doc__)
    L = lt.use_layout(lt.PKL if repair else lt.PKL_R2)
    lay = 'work/r3/layout/layouts.pkl (repaired)' if repair else 'work/r2/layout/layouts.pkl (repair switched off)'
    P = np.load(pred)
    fids = sorted(L['frames'])
    tot = {s: np.zeros(3, int) for s in SESS + ['all']}
    ans_rows, box_rows = [], []
    for k in fids:
        f = L['frames'][k]; s = f['sess']
        mines = P[k] if k in P.files else np.zeros((0, 3))
        th = thr if thr is not None else float(P[f'{k}_thr'])
        r = evalmines.count(mines, th, f['boxes'], f['classes'])
        e = np.array([r['ap_miss'], r['at_miss'], r['fa']])
        tot[s] += e; tot['all'] += e
        bs = lt.box_sites(k); fl = lt.box_flags(k); bs2 = lt.box_sites_r2(k)
        for bi in range(len(f['boxes'])):
            box_rows.append(dict(frame=k, sess=s, box=bi, cls=f['classes'][bi], site=int(bs[bi]), flag=str(fl[bi]),
                                 site_r2=int(bs2[bi]), half=f['size'][bi] / 2, size=f['size'][bi],
                                 missed=not r['taken'][bi]))
        kept = r['kept']; na = np.where(r['assign'] < 0)[0]
        if len(na) == 0:
            continue
        c = lt.classify_points(k, kept[na, :2], TOL_AT)
        for q, j in enumerate(na):
            site = int(c['site'][q])
            if not f['registered']:
                cat = 'c_unregistered'
            elif site < 0:
                cat = 'b_no_site'
            elif lt.site_kind(site) == 'probable_unboxed':
                cat = 'a_probable'
            elif c['boxed'][q]:
                cat = 'a0_boxed_site'
            else:
                cat = 'a_unboxed_ge5' if lt.site_info(site)['n_boxed'] >= MIN_BOXED else 'a_unboxed_lt5'
            near = int(c['nearest'][q])
            ans_rows.append(dict(frame=k, sess=s, y=kept[j, 0], x=kept[j, 1], score=kept[j, 2], category=cat,
                                 site=site, site_label=lt.site_label(site), nearest_site=near,
                                 nearest_label=lt.site_label(near), dist_at=c['dist_at'][q],
                                 site_class=lt.site_info(near)['cls'] if near >= 0 else '',
                                 site_n_boxed=lt.site_info(near)['n_boxed'] if near >= 0 else -1,
                                 frame_at=lt.frame_at_size(k), site_kind=lt.site_kind(near) if near >= 0 else ''))
    # ---------------- answers tsv
    with open(prefix + '_answers.tsv', 'w') as fh:
        keys = list(ans_rows[0].keys()) if ans_rows else ['frame']
        fh.write('\t'.join(keys) + '\n')
        for a in ans_rows:
            fh.write('\t'.join(_fmt(a[x]) for x in keys) + '\n')
    # ---------------- objects
    by_site = collections.defaultdict(list)
    for b in box_rows:
        by_site[b['site']].append(b)
    n_miss_all = sum(b['missed'] for b in box_rows)
    obj = []
    for q in sorted(L['sites']):
        info = lt.site_info(q); v = by_site.get(q, [])
        hm = [b['half'] for b in v if b['missed']]; hf = [b['half'] for b in v if not b['missed']]
        obj.append(dict(sess=info['sess'], site=q, label=info['label'], kind=lt.site_kind(q), cls=info['cls'],
                        n_boxes=len(v), n_missed=len(hm), n_displaced=sum(b['flag'] == 'displaced' for b in v),
                        n_displaced_missed=sum(b['flag'] == 'displaced' and b['missed'] for b in v),
                        half_missed_med=np.median(hm) if hm else np.nan,
                        half_found_med=np.median(hf) if hf else np.nan, n_view=info['n_view'],
                        missed_frames=' '.join(b['frame'] for b in v if b['missed'])))
    obj.sort(key=lambda o: (-o['n_missed'], o['site']))
    cum = 0
    for o in obj:
        cum += o['n_missed']; o['cum_share'] = cum / max(n_miss_all, 1)
    un = by_site.get(-1, [])
    pseudo = []  # (session, label, rows)
    for s in SESS:
        for fl, nm in (('unregistered', 'NO_SITE'), ('slip', 'SLIP'), ('', 'UNMATCHED')):
            v = [b for b in un if b['sess'] == s and b['flag'] == fl]
            if v:
                pseudo.append((s, nm, v))
    with open(prefix + '_objects.tsv', 'w') as fh:
        keys = ['sess', 'site', 'label', 'kind', 'cls', 'n_boxes', 'n_missed', 'cum_share', 'half_missed_med',
                'half_found_med', 'n_view', 'n_displaced', 'n_displaced_missed', 'missed_frames']
        fh.write('\t'.join(keys) + '\n')
        for o in obj:
            fh.write('\t'.join(_fmt(o[x]) for x in keys) + '\n')
        for s, nm, v in pseudo:  # pseudo-rows: NOT sites
            hm = [b['half'] for b in v if b['missed']]; hf = [b['half'] for b in v if not b['missed']]
            fh.write('\t'.join([s, '-1', f'{s}:{nm}', 'pseudo', '-', str(len(v)), str(len(hm)), '',
                                _fmt(np.median(hm) if hm else np.nan), _fmt(np.median(hf) if hf else np.nan), '',
                                '', '', ' '.join(sorted(set(b['frame'] for b in v if b['missed'])))]) + '\n')
    # ---------------- markdown
    md = [f'# Error account vs session layouts: `{pred}`', '',
          f'Threshold: {"per-frame <fid>_thr" if thr is None else thr}. Evaluation: work/lib/evalmines.py count(). '
          f'Layout: {lay} (built from the boxes; analysis only). Tolerance for "on a site": '
          f'{TOL_AT} x frame AT size (layout-predicted).', '',
          '## 1. Error counts', '', '| | AP missed | AT missed | answers on no box | total |', '|---|---|---|---|---|']
    for s in SESS + ['all']:
        md.append(f'| {s} | {tot[s][0]} | {tot[s][1]} | {tot[s][2]} | {tot[s].sum()} |')
    md += ['', '## 2. Answers on no box, by layout category', '',
           '| category | ' + ' | '.join(SESS) + ' | all |', '|---|---|---|---|---|']
    lab = {'a_unboxed_ge5': f'(a) on a boxed-elsewhere site unboxed in this frame, site boxed in >= {MIN_BOXED} frames',
           'a_unboxed_lt5': f'(a) on a boxed-elsewhere site unboxed in this frame, site boxed in < {MIN_BOXED} frames',
           'a_probable': '(ap) on a probable never-boxed site',
           'a0_boxed_site': '(a0) near a site that is boxed in this frame (off-box / duplicate)',
           'b_no_site': '(b) on no site of the layout', 'c_unregistered': '(c) frame not registered'}
    for cat in CATS:
        n = [sum(1 for a in ans_rows if a['category'] == cat and a['sess'] == s) for s in SESS]
        md.append(f'| {lab[cat]} | ' + ' | '.join(map(str, n)) + f' | {sum(n)} |')
    nreg = sum(1 for a in ans_rows if a['category'] != 'c_unregistered')
    na_ = sum(1 for a in ans_rows if a['category'] in ('a_unboxed_ge5', 'a_unboxed_lt5'))
    nap = sum(1 for a in ans_rows if a['category'] == 'a_probable')
    md += ['', f'In registered frames: {nreg} answers on no box; {na_} of them on a boxed-elsewhere site unboxed in that '
               f'frame, {nap} on a probable never-boxed site; '
               f'{na_ + nap + sum(1 for a in ans_rows if a["category"] == "a0_boxed_site")} within {TOL_AT} AT of some site.', '',
           '### (a), (ap) answers on unboxed sites, by site', '', '| site | kind | class | boxed in frames | answers | frames |',
           '|---|---|---|---|---|---|']
    g = collections.defaultdict(list)
    for a in ans_rows:
        if a['category'].startswith('a_'):
            g[a['site']].append(a)
    for q, v in sorted(g.items(), key=lambda t: (-len(t[1]), t[0])):
        i = lt.site_info(q)
        md.append(f"| {i['label']} ({q}) | {lt.site_kind(q)} | {i['cls']} | {i['n_boxed']} | {len(v)} | "
                  f"{' '.join(a['frame'] for a in v)} |")
    md += ['', '### (b) answers on no site (listed individually)', '',
           '| frame | y | x | score | nearest site | dist to nearest site (AT) | frame AT px |', '|---|---|---|---|---|---|---|']
    for a in ans_rows:
        if a['category'] == 'b_no_site':
            md.append(f"| {a['frame']} | {a['y']:.0f} | {a['x']:.0f} | {a['score']:.2f} | {a['nearest_label']} | "
                      f"{a['dist_at']:.2f} | {a['frame_at']:.1f} |")
    other = [a for a in ans_rows if a['category'] in ('a0_boxed_site', 'c_unregistered')]
    if other:
        md += ['', '### (a0) and (c) answers', '', '| frame | category | y | x | score | nearest site | dist (AT) |', '|---|---|---|---|---|---|---|']
        for a in other:
            md.append(f"| {a['frame']} | {a['category']} | {a['y']:.0f} | {a['x']:.0f} | {a['score']:.2f} | "
                      f"{a['nearest_label']} | {_fmt(a['dist_at'])} |")
    # misses per object
    n_un = sum(b['missed'] for b in un)
    md += ['', '## 3. Misses per physical object', '',
           f'{n_miss_all} missed boxes in total; {n_miss_all - n_un} on a layout site, {n_un} on boxes without a site '
           f'({", ".join(f"{s}:{nm} {sum(b["missed"] for b in v)}" for s, nm, v in pseudo)}). Pseudo-rows are not sites '
           'and are not counted among them. Cumulative share is of all missed boxes. Full table: `'
           + os.path.basename(prefix) + '_objects.tsv`.', '',
           '| session | site | class | boxes | missed | of which displaced boxes | cum. share | med half-size missed px | med half-size found px |',
           '|---|---|---|---|---|---|---|---|---|']
    for o in obj:
        if o['n_missed'] == 0:
            continue
        md.append(f"| {o['sess']} | {o['label']} ({o['site']}) | {o['cls']} | {o['n_boxes']} | {o['n_missed']} | "
                  f"{o['n_displaced_missed']} | {o['cum_share']:.2f} | {_fmt(o['half_missed_med'])} | {_fmt(o['half_found_med'])} |")
    for s, nm, v in pseudo:
        md.append(f"| {s} | {nm} (pseudo-row) | - | {len(v)} | {sum(b['missed'] for b in v)} | | | | |")
    nz = sum(1 for o in obj if o['n_missed'] > 0)
    md += ['', f'Sites with at least one miss: {nz} of {len(obj)}. Sites never missed: {len(obj) - nz}.']
    # concentration
    top = [o for o in obj if o['n_missed'] > 0][:20]
    hist = collections.Counter(o['n_missed'] for o in top)
    md += ['', '### Concentration of the misses on sites (pseudo-rows excluded)', '',
           f'The 20 sites with most misses carry {sum(o["n_missed"] for o in top)} of the {n_miss_all} misses '
           f'({sum(o["n_missed"] for o in top) / max(n_miss_all, 1):.2f}); top 3: '
           f'{sum(o["n_missed"] for o in top[:3])}, top 5: {sum(o["n_missed"] for o in top[:5])}, '
           f'top 10: {sum(o["n_missed"] for o in top[:10])}.', '',
           'Among these 20 sites, number of sites by number of misses: ' +
           ', '.join(f'{c} site{"s" if c > 1 else ""} with {m}' for m, c in sorted(hist.items(), reverse=True)) + '.', '',
           'Top 20: ' + ', '.join(f"{o['label']} {o['n_missed']}" for o in top) + '.']
    # slips
    slips = [b for b in box_rows if b['flag'] == 'slip']
    if slips or repair:
        md += ['', '## 3b. Slips in the targets', '',
               'Boxes that founded a removed site and have no remaining site within the displacement tolerance '
               '(work/r3/layout/repair.py, step ii): boxes with no mine in them. A miss on them is a miss of nothing.', '',
               '| frame | box | session | class | size px | founded (r2) | missed |', '|---|---|---|---|---|---|---|']
        for b in slips:
            md.append(f"| {b['frame']} | {b['box']} | {b['sess']} | {b['cls']} | {b['size']:.1f} | "
                      f"{lt.removed_sites().get(b['site_r2'], {}).get('label', b['site_r2'])} | {'yes' if b['missed'] else 'no'} |")
        md += ['', f'Misses on slip boxes: {sum(b["missed"] for b in slips)} of {len(slips)} slip boxes '
                   f'(AP {sum(b["missed"] and b["cls"].startswith("ap") for b in slips)}, '
                   f'AT {sum(b["missed"] and b["cls"].startswith("at") for b in slips)}).']
        disp = [b for b in box_rows if b['flag'] == 'displaced']
        md += ['', f'Displaced copies (boxes re-assigned to their true site): {len(disp)}; missed: '
                   f'{sum(b["missed"] for b in disp)} (' + ', '.join(f"{b['frame']} box {b['box']} -> {lt.site_label(b['site'])}"
                                                                    for b in disp if b['missed']) + ').']
    # distinct objects per class x session
    md += ['', '## 4. Distinct physical objects behind each miss cell', '',
           '| session | class | missed boxes | of which on a site | distinct sites | top site (misses) | top-3 share | boxes without site |',
           '|---|---|---|---|---|---|---|---|']
    for grp_name, grp in (('AP', lambda c: c.startswith('ap')), ('AT', lambda c: c.startswith('at'))):
        for s in SESS + ['all']:
            v = [b for b in box_rows if b['missed'] and grp(b['cls']) and (s == 'all' or b['sess'] == s)]
            vs = [b for b in v if b['site'] >= 0]
            cnt = collections.Counter(b['site'] for b in vs)
            tp = cnt.most_common(3)
            md.append(f"| {s} | {grp_name} | {len(v)} | {len(vs)} | {len(cnt)} | "
                      f"{lt.site_label(tp[0][0]) + ' (' + str(tp[0][1]) + ')' if tp else '-'} | "
                      f"{sum(n for _, n in tp) / max(len(v), 1):.2f} | {len(v) - len(vs)} |")
    md += ['', 'By box class (fine):', '', '| session | box class | missed | distinct sites |', '|---|---|---|---|']
    for s in SESS:
        for cl in ['ap_metal', 'ap_plastic', 'at_metal', 'at_plastic']:
            v = [b for b in box_rows if b['missed'] and b['cls'] == cl and b['sess'] == s]
            md.append(f"| {s} | {cl} | {len(v)} | {len(set(b['site'] for b in v if b['site'] >= 0))} |")
    open(prefix + '.md', 'w').write('\n'.join(md) + '\n')
    print('\n'.join(md[:22]))


def _fmt(v):
    if isinstance(v, (float, np.floating)):
        return '' if not np.isfinite(v) else f'{v:.3f}'
    if isinstance(v, (bool, np.bool_)):
        return str(int(v))
    return str(v)


if __name__ == '__main__':
    main(sys.argv[1:])
