"""repair.py (r3): repair the r2 session layouts and write work/r3/layout/layouts.pkl.  ANALYSIS INSTRUMENT ONLY.

Input : work/r2/layout/layouts.pkl (read only), work/r2/runs/final_r2/full.pkl (the run's objects: per frame arrays
        y, x, L = log-odds), work/r2/tables/account_final_r2_answers.tsv (answers on no box), data/fNNNN/{rgb,lwir}.npy
        (only to render crops for the visual check of step iii).
Output: work/r3/layout/layouts.pkl, work/r3/layout/out/repair_sites.tsv (per-site test table),
        work/r3/layout/out/repair.txt (printed log), work/r3/layout/out/probable_*.png (crops).

Usage:  python3 work/r3/layout/repair.py            (full repair)
        python3 work/r3/layout/repair.py crops      (only render the crops of step iii)

The test (target-only, stated before it is applied; it is the operational form of referee S's criterion,
REVIEW_S_2.md 3.2a, with the lab's own final_r2 objects in place of the referee's op_score):
 (i)  For each site, its "views" are the registered frames of its session in which its predicted centre lies in the
      frame (r2 'in view', margin 0).  Its LARGEST views are the TOP_VIEWS = 10 views with the largest
      frame_at_size (lowest altitude).  In a view, the place "shows an object" if final_r2 has an object with
      L > L_OBJ = -2 within TOL_OBJ = 0.5 frame AT sizes of the predicted centre.
      A site is REMOVED iff  n_boxed < MIN_BOXED = 5  AND  share of its largest views showing an object < MAX_SHARE=0.1
      (i.e. none of its 10 largest views shows an object).
 (ii) Each box that founded a removed site is re-assigned: nearest remaining site (projected in that frame) within
      DISP_AT = 1.5 frame AT sizes of the box centre AND not already boxed in that frame -> 'displaced' copy of that
      site (box_sites returns the true site id); otherwise 'slip' (box_sites returns -1, box_flag 'slip').
      Site statistics (n_boxed, boxed_frames, cls_counts, cls, rel_size) of receiving sites are recomputed.
 (iii) The two never-boxed morning places answered repeatedly by final_r2 (work/r2/tables/offsite_final_r2.txt;
      clusters of b_no_site answers, single linkage 0.5 AT in map coordinates, as work/r2/pipe/offsite_clusters.py)
      are added as kind 'probable_unboxed' (ids 190, 191; map position = mean of the answers' map coordinates; class
      'unknown'), but only if an object is visibly there in >= 3 of the crops of its 4 lowest-altitude registered
      views (VISUAL below, filled in after looking at out/probable_190.png, out/probable_191.png).
"""
import os
import sys
import copy
import pickle
import collections
import importlib.util
import numpy as np

LAB = '/lab'
HERE = f'{LAB}/work/r3/layout'
OUT = f'{HERE}/out'
R2PKL = f'{LAB}/work/r2/layout/layouts.pkl'

_spec = importlib.util.spec_from_file_location('lt3', f'{HERE}/layout_tools.py')
lt = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(lt)

MIN_BOXED, TOP_VIEWS, L_OBJ, TOL_OBJ, MAX_SHARE, DISP_AT = 5, 10, -2.0, 0.5, 0.1, 1.5
REFEREE = {113, 114, 115, 117, 119, 120, 123, 219}
PLACES = {190: ['f0021', 'f0022', 'f0023', 'f0063', 'f0073'],          # offsite_final_r2.txt line 1
          191: ['f0026', 'f0027', 'f0028', 'f0029', 'f0030', 'f0058']}  # offsite_final_r2.txt line 2
# Visual verdict of step (iii): number of the 4 crops (out/probable_<id>.png) in which an object is visibly at the
# place, and what was seen.  Filled in by looking at the crops with the Read tool (see README).
VISUAL = {
    190: (3, 'f0058, f0059, f0030: a compact warm blob, the brightest of the crop, at the same ground point, '
             '0.4-0.5 AT from the answers\' mean position (map ~(4.87, 7.41) against (5.01, 7.07)); in the visible image '
             'no distinct body there, only frosty straw (a faint pale roundish patch). f0073: the place is at the frame '
             'corner (centre y 511.4, x 1.8), three quarters of the crop are outside the frame, nothing to see. '
             'Thermal-only evidence; the 4th of the >= 0.5 AT-inside views (f0024) shows the same warm blob.'),
    191: (4, 'f0058, f0059, f0030, f0057: a small pale disc with a dark shadow on its right, at the centre of the '
             'crop (within 0.3 AT) in all four, same ground point; no thermal object at the place (the warm blob in '
             'the upper part of these crops is place 190, 1.3 AT away).'),
}
_log = []


def pr(*a):
    s = ' '.join(str(x) for x in a); print(s); _log.append(s)


def inside(y, x, W=640, H=512, m=0.0):
    return (-0.5 + m <= x <= W - 0.5 - m) and (-0.5 + m <= y <= H - 0.5 - m)


# ------------------------------------------------------------------------------------------------ step (i)
def site_test(L, full):
    rows = []
    for q in sorted(L['sites']):
        s = L['sites'][q]
        views = []
        for k in lt.frames_of_session(s['sess'], True):
            (y, x), = lt.project(k, [q])[1]
            if not inside(y, x):
                continue
            A = lt.frame_at_size(k); v = full[k]
            d = np.hypot(v['y'] - y, v['x'] - x) / A
            m = d <= TOL_OBJ
            views.append((A, float(v['L'][m].max()) if m.any() else -99.0, k))
        views.sort(key=lambda t: (-t[0], t[2]))
        top = views[:TOP_VIEWS]
        share_top = float(np.mean([t[1] > L_OBJ for t in top])) if top else np.nan
        share_all = float(np.mean([t[1] > L_OBJ for t in views])) if views else np.nan
        remove = s['n_boxed'] < MIN_BOXED and share_top < MAX_SHARE
        rows.append(dict(site=q, label=s['label'], cls=s['cls'], n_boxed=s['n_boxed'], n_views=len(views),
                         top_at_px=f'{top[-1][0]:.1f}-{top[0][0]:.1f}' if top else '',
                         n_obj_top=int(sum(t[1] > L_OBJ for t in top)), share_top=share_top, share_all=share_all,
                         Lmax_top_med=float(np.median([t[1] for t in top])) if top else np.nan,
                         remove=remove, referee=q in REFEREE))
    return rows


# ------------------------------------------------------------------------------------------------ step (iii) helpers
def place_answers():
    """b_no_site answers of final_r2 in the morning, clustered as offsite_clusters.py; returns {pid: (rows, map xy)}."""
    rows = [l.rstrip('\n').split('\t') for l in open(f'{LAB}/work/r2/tables/account_final_r2_answers.tsv')]
    hd = rows[0]; R = [r for r in rows[1:] if r[hd.index('category')] == 'b_no_site' and r[1] == 'morning']
    P = np.array([lt.to_map(r[0], [[float(r[2]), float(r[3])]])[0] for r in R]); n = len(R); lab = np.arange(n)
    for i in range(n):
        for j in range(i):
            if np.hypot(*(P[i] - P[j])) < 0.5:
                lab[lab == lab[i]] = lab[j]
    out = {}
    for pid, fs in PLACES.items():
        hit = [c for c in np.unique(lab) if sorted(set(R[i][0] for i in np.nonzero(lab == c)[0])) == fs]
        assert len(hit) == 1, (pid, hit)
        idx = np.nonzero(lab == hit[0])[0]
        out[pid] = ([R[i] for i in idx], P[idx])
    return out


def views_of(xy, sess):
    v = []
    for k in lt.frames_of_session(sess, True):
        (y, x), = lt.from_map(k, [xy])
        if inside(y, x):
            v.append((lt.frame_at_size(k), k, y, x))
    v.sort(key=lambda t: (-t[0], t[1]))
    return v


def render_crops(pid, xy, sess='morning', n=4, half_at=2.0, cell=300, tag='', margin_at=0.0):
    from PIL import Image, ImageDraw
    vs = [v for v in views_of(xy, sess) if inside(v[2], v[3], m=margin_at * v[0])][:n]
    tiles = []
    for A, k, y, x in vs:
        h = int(max(round(half_at * A), 20))
        rgb = np.load(f'{LAB}/data/{k}/rgb.npy'); ir = np.load(f'{LAB}/data/{k}/lwir.npy')
        row = []
        for im in (rgb, ir):
            pad = np.pad(im, ((h, h), (h, h), (0, 0)))
            yc, xc = int(round(y)) + h, int(round(x)) + h
            c = Image.fromarray(pad[yc - h:yc + h + 1, xc - h:xc + h + 1]).resize((cell, cell), Image.NEAREST)
            d = ImageDraw.Draw(c); s = cell / (2 * h + 1); r = 0.6 * A * s; m = cell / 2; t = 0.25 * r
            for sx in (-1, 1):       # corner ticks at +-0.6 AT, nothing drawn over the place itself
                for sy in (-1, 1):
                    cx, cy = m + sx * r, m + sy * r
                    d.line([(cx, cy), (cx - sx * t, cy)], fill=(255, 0, 255), width=2)
                    d.line([(cx, cy), (cx, cy - sy * t)], fill=(255, 0, 255), width=2)
            d.text((4, 4), f'{k} AT {A:.0f}px', fill=(255, 255, 0))
            row.append(c)
        tiles.append(row)
    img = Image.new('RGB', (2 * cell + 6, len(tiles) * (cell + 6)), (40, 40, 40))
    for i, (a, b) in enumerate(tiles):
        img.paste(a, (0, i * (cell + 6))); img.paste(b, (cell + 6, i * (cell + 6)))
    fn = f'{OUT}/probable_{pid}{tag}.png'; img.save(fn)
    return fn, vs


# ------------------------------------------------------------------------------------------------ site statistics
def recompute_site(L, q):
    s = L['sites'][q]
    boxed_in, cl, rel = [], [], []
    for k in lt.frames_of_session(s['sess'], True):
        f = L['frames'][k]
        for bi in np.where(f['box_sites'] == q)[0]:
            boxed_in.append(k); cl.append(str(f['classes'][bi])); rel.append(f['size'][bi] / f['scale'])
    cc = collections.Counter(cl); maj = str(cc.most_common(1)[0][0]) if cc else s['cls']
    s.update(cls=maj, cls_counts=dict(cc), cls_consistency=cc[maj] / len(cl) if cl else np.nan,
             n_boxed=len(set(boxed_in)), boxed_frames=sorted(set(boxed_in)),
             rel_size=float(np.median(rel)) if rel else np.nan)


def n_views(L, xy, sess):
    n0 = nh = 0
    for k in lt.frames_of_session(sess, True):
        f = L['frames'][k]; (y, x), = lt.from_map(k, [xy])
        if inside(y, x):
            n0 += 1
            if inside(y, x, m=0.5 * f['scale']):
                nh += 1
    return n0, nh


def main(argv):
    os.makedirs(OUT, exist_ok=True)
    L0 = lt.use_layout(R2PKL)
    if argv and argv[0] == 'crops':
        for pid, (R, P) in place_answers().items():
            fn, vs = render_crops(pid, P.mean(0))
            print(pid, fn, [(k, round(A, 1)) for A, k, _, _ in vs])
            # diagnostics only (not the test): zoomed crops, and the 4 largest views with the place >= 0.5 AT inside
            fn, vs = render_crops(pid, P.mean(0), half_at=1.2, cell=360, tag='_zoom')
            print(pid, fn, [(k, round(A, 1)) for A, k, _, _ in vs])
            fn, vs = render_crops(pid, P.mean(0), half_at=1.2, cell=360, tag='_zoom_inside', margin_at=0.5)
            print(pid, fn, [(k, round(A, 1)) for A, k, _, _ in vs])
        return
    L = copy.deepcopy(L0)
    full = pickle.load(open(f'{LAB}/work/r2/runs/final_r2/full.pkl', 'rb'))
    for s in L['sites'].values():
        s['kind'] = 'boxed'
    before = {s: len(lt.session_sites(s)) for s in L['sessions']}
    # ---- (i)
    pr(f'# repair.py: rule (i) remove iff n_boxed < {MIN_BOXED} and share of the {TOP_VIEWS} largest views with a '
       f'final_r2 object of L > {L_OBJ} within {TOL_OBJ} AT < {MAX_SHARE}')
    rows = site_test(L, full)
    keys = ['site', 'label', 'cls', 'n_boxed', 'n_views', 'top_at_px', 'n_obj_top', 'share_top', 'share_all',
            'Lmax_top_med', 'remove', 'referee']
    with open(f'{OUT}/repair_sites.tsv', 'w') as fh:
        fh.write('\t'.join(keys) + '\n')
        for r in rows:
            fh.write('\t'.join(f'{r[x]:.2f}' if isinstance(r[x], float) else str(int(r[x]) if isinstance(r[x], bool) else r[x])
                               for x in keys) + '\n')
    pr('\n| site | class | n_boxed | views | AT px of 10 largest | objects in 10 largest | share all views | '
       'median Lmax (10 largest) | removed | referee ghost |')
    pr('|---|---|---|---|---|---|---|---|---|---|')
    for r in rows:
        pr(f"| {r['label']} ({r['site']}) | {r['cls']} | {r['n_boxed']} | {r['n_views']} | {r['top_at_px']} | "
           f"{r['n_obj_top']}/{min(TOP_VIEWS, r['n_views'])} | {r['share_all']:.2f} | {r['Lmax_top_med']:.1f} | "
           f"{'REMOVE' if r['remove'] else ''} | {'yes' if r['referee'] else ''} |")
    rem = {r['site'] for r in rows if r['remove']}
    lt5 = [r for r in rows if r['n_boxed'] < MIN_BOXED and not r['remove']]
    pr(f'\nremoved: {sorted(rem)} = {[L["sites"][q]["label"] for q in sorted(rem)]}')
    pr(f'referee\'s eight: {sorted(REFEREE)}; identical: {rem == REFEREE}; only in rule: {sorted(rem - REFEREE)}; '
       f'only referee: {sorted(REFEREE - rem)}')
    pr('kept although boxed in < 5 frames (share of 10 largest views with an object): ' +
       ', '.join(f"{r['label']} {r['n_obj_top']}/10" for r in lt5))
    # ---- (ii)
    keep = [q for q in L['sites'] if q not in rem]
    repairs = []
    for k, f in L['frames'].items():
        f['box_sites_r2'] = f['box_sites'].copy()
        f['box_flag'] = np.array(['' if f['registered'] else 'unregistered'] * len(f['box_sites']), dtype='<U12')
    for q in sorted(rem):
        for k in L['sites'][q]['boxed_frames']:
            f = L['frames'][k]; A = f['scale']
            sids, P = lt.project(k, [z for z in keep if L['sites'][z]['sess'] == f['sess']])
            boxed_here = set(f['box_sites_r2'][f['box_sites_r2'] >= 0].tolist())
            for bi in np.where(f['box_sites_r2'] == q)[0]:
                b = f['boxes'][bi]; c = np.array([(b[0] + b[2]) / 2, (b[1] + b[3]) / 2])
                d = np.hypot(*(P - c).T) / A; j = int(np.argmin(d)); near = int(sids[j])
                border = float(min(b[0], b[1], L['H'] - b[2], L['W'] - b[3]))
                disp = d[j] <= DISP_AT and near not in boxed_here
                f['box_sites'][bi] = near if disp else -1
                f['box_flag'][bi] = 'displaced' if disp else 'slip'
                repairs.append(dict(frame=k, box=int(bi), cls=str(f['classes'][bi]), size=float(f['size'][bi]),
                                    border_px=border, removed_site=q, removed_label=L['sites'][q]['label'],
                                    nearest=near, nearest_label=L['sites'][near]['label'],
                                    nearest_cls=L['sites'][near]['cls'], dist_at=float(d[j]),
                                    nearest_already_boxed=near in boxed_here,
                                    flag='displaced' if disp else 'slip', true_site=near if disp else -1))
    pr('\n(ii) boxes that founded removed sites:')
    pr('| frame | box | class | size px | dist to border px | founded | nearest remaining site | dist (AT) | '
       'nearest already boxed in frame | verdict |')
    pr('|---|---|---|---|---|---|---|---|---|---|')
    for r in repairs:
        pr(f"| {r['frame']} | {r['box']} | {r['cls']} | {r['size']:.1f} | {r['border_px']:.0f} | {r['removed_label']} | "
           f"{r['nearest_label']} ({r['nearest_cls']}) | {r['dist_at']:.2f} | {'yes' if r['nearest_already_boxed'] else ''} | "
           f"{r['flag']}{' -> ' + r['nearest_label'] if r['flag'] == 'displaced' else ''} |")
    removed = {}
    for q in sorted(rem):
        removed[q] = dict(L['sites'][q]); removed[q]['test'] = [r for r in rows if r['site'] == q][0]
        del L['sites'][q]
    lt._L = L  # the module now works on the repaired dict
    for q in sorted({r['true_site'] for r in repairs if r['true_site'] >= 0}):
        old = (L0['sites'][q]['n_boxed'], L0['sites'][q]['rel_size']); recompute_site(L, q)
        pr(f"  {L['sites'][q]['label']}: n_boxed {old[0]} -> {L['sites'][q]['n_boxed']}, rel_size {old[1]:.3f} -> "
           f"{L['sites'][q]['rel_size']:.3f}, cls {L['sites'][q]['cls']} {L['sites'][q]['cls_counts']}")
    # ---- (iii)
    pr('\n(iii) probable never-boxed morning places')
    probable = {}
    for pid, (R, P) in place_answers().items():
        xy = P.mean(0); spread = float(np.max(np.hypot(*(P - xy).T)))
        fn, vs = render_crops(pid, xy)
        nvis, seen = VISUAL[pid]
        pr(f"  {pid}: answers {len(R)} in {' '.join(r[0] for r in R)}; map xy ({xy[0]:.2f}, {xy[1]:.2f}), max spread "
           f"{spread:.2f} AT; crops {os.path.basename(fn)} from {', '.join(f'{k} (AT {A:.0f} px)' for A, k, _, _ in vs)}")
        pr(f"       visual: object in {nvis} of 4 crops; {seen}")
        if nvis is None:
            sys.exit('VISUAL verdict not filled in: look at the crops, then edit VISUAL in repair.py')
        add = nvis >= 3
        sess_sites = [q for q in L['sites'] if L['sites'][q]['sess'] == 'morning']
        dn = min(np.hypot(xy[0] - L['sites'][q]['map_xy'][0], xy[1] - L['sites'][q]['map_xy'][1]) for q in sess_sites)
        probable[pid] = dict(map_xy=(float(xy[0]), float(xy[1])), answers=[(r[0], float(r[2]), float(r[3]),
                             float(r[4])) for r in R], crops=fn, crop_frames=[k for _, k, _, _ in vs],
                             visual_n=nvis, visual_note=seen, added=add, dist_nearest_site_at=float(dn))
        pr(f"       nearest boxed site {dn:.2f} AT; {'ADDED' if add else 'NOT added'}")
        if add:
            n0, nh = n_views(L, xy, 'morning')
            L['sites'][pid] = dict(sess='morning', index=pid - 100, label=f'morning:{pid - 100}', kind='probable_unboxed',
                                   map_xy=(float(xy[0]), float(xy[1])), cls='unknown', cls_counts={},
                                   cls_consistency=np.nan, n_boxed=0, boxed_frames=[], rel_size=np.nan,
                                   n_view=n0, n_view_halfAT=nh)
    # ---- spacing, note
    nn = {}
    for s in L['sessions']:
        out = {}
        for name, ks in (('boxed', ('boxed',)), ('all', ('boxed', 'probable_unboxed'))):
            z = np.array([complex(*L['sites'][q]['map_xy']) for q in lt.session_sites(s, ks)])
            D = np.abs(z[:, None] - z[None]); np.fill_diagonal(D, np.inf); out[name] = float(np.median(D.min(1)))
        nn[s] = out
    L['nn_spacing'] = nn
    L['removed'] = removed; L['box_repairs'] = repairs; L['probable'] = probable
    L['rule'] = dict(MIN_BOXED=MIN_BOXED, TOP_VIEWS=TOP_VIEWS, L_OBJ=L_OBJ, TOL_OBJ=TOL_OBJ, MAX_SHARE=MAX_SHARE,
                     DISP_AT=DISP_AT, objects='work/r2/runs/final_r2/full.pkl')
    cnt = {s: collections.Counter((L['sites'][q]['cls'][:2].upper() if L['sites'][q]['kind'] == 'boxed' else 'probable')
                                  for q in lt.session_sites(s)) for s in L['sessions']}
    L['note'] = (L0['note'] + ' || r3 repair (work/r3/layout/repair.py): removed ' +
                 ', '.join(removed[q]['label'] for q in sorted(removed)) +
                 f' (boxed < {MIN_BOXED} frames and no final_r2 object L>{L_OBJ} within {TOL_OBJ} AT in any of the '
                 f'{TOP_VIEWS} largest views); their {len(repairs)} boxes: '
                 f"{sum(r['flag'] == 'displaced' for r in repairs)} displaced copies re-assigned to the true site, "
                 f"{sum(r['flag'] == 'slip' for r in repairs)} slips (box_sites -1, box_flag 'slip'); added probable "
                 f"never-boxed morning sites {[p for p in probable if probable[p]['added']]} (kind 'probable_unboxed', "
                 'class unknown). Field inventory: 12 AT + 9 AP per session. Morning has '
                 f"{cnt['morning']['AT']} AT + {cnt['morning']['AP']} AP real boxed sites (+ {cnt['morning']['probable']} "
                 f"probable); noon {cnt['noon']['AT']} AT + {cnt['noon']['AP']} AP; afternoon {cnt['afternoon']['AT']} AT + "
                 f"{cnt['afternoon']['AP']} AP (classes = majority box label; referee S counts the afternoon as 12 "
                 f"AT-sized + 9 AP, the afternoon layout is complete at 21). Unaccounted for: {9 - cnt['morning']['AP'] - cnt['morning']['probable']} "
                 f"morning mine(s) and {21 - cnt['noon']['AT'] - cnt['noon']['AP']} noon mine(s) of the inventory.")
    pickle.dump(L, open(f'{HERE}/layouts.pkl', 'wb'))
    after = {s: len(lt.session_sites(s)) for s in L['sessions']}
    pr('\nsites per session before (r2): ' + str(before) + '; after (r3, all kinds): ' + str(after) +
       '; boxed: ' + str({s: len(lt.session_sites(s, ('boxed',))) for s in L['sessions']}))
    pr('class counts of the repaired sites: ' + str({s: dict(c) for s, c in cnt.items()}))
    pr('nn spacing (AT): ' + str(nn))
    pr('note: ' + L['note'])
    open(f'{OUT}/repair.txt', 'w').write('\n'.join(_log) + '\n')


if __name__ == '__main__':
    main(sys.argv[1:])
