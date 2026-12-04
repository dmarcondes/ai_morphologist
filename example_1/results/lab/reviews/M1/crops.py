# Reviewer M, round 1. crops.py: one figure per FALSE answer region, MISSED target and FOUND target of the organiser's
# run (organiser_runs/round_1), with the prior image of the same view at the nipple-frame location (operators/final/temporal.py,
# imported from the copy in /tmp/reviewM/op; geometry from /tmp/reviewM/cache). Outputs in /tmp/reviewM/crops/.
# Single process. Matching as PROBLEM.md / organiser README: centroid (rounded to the pixel, as reviews/M1/harness.py) inside
# or within 2 mm of the nearest target component; one answer per target (highest score).
import sys, os, json, pickle, csv
import numpy as np
from scipy import ndimage as ndi
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
sys.path.insert(0, '/tmp/reviewM/op')
import temporal

LAB = '/lab'; RUN = f'{LAB}/organiser_runs/round_1/outputs'; CACHE = '/tmp/reviewM/cache'
OUT = '/tmp/reviewM/crops'; os.makedirs(OUT, exist_ok=True)
WOMEN = [f'w{i:02d}' for i in range(1, 39)]
S8 = np.ones((3, 3), bool)


def load(w, im):
    a = np.load(f'{LAB}/data/{w}/{im}.npy')
    px = json.load(open(f'{LAB}/data/{w}/{im}.json'))['pixel_size_mm']
    t = np.load(f'{LAB}/data/{w}/{im}_target.npz'); o = np.load(f'{RUN}/{w}/{im}.npz')
    lab = o['region_labels']; sc = o['region_scores']; rt = float(o['region_threshold'])
    ks = [k for k in range(1, len(sc)+1) if sc[k-1] >= rt]
    cms = ndi.center_of_mass(np.ones(lab.shape, np.uint8), lab, ks) if ks else []
    regs = [dict(k=k, score=float(sc[k-1]), cy=float(c[0]), cx=float(c[1])) for k, c in zip(ks, cms)]
    c = pickle.load(open(f'{CACHE}/{w}_{im}.pkl', 'rb'))
    assert abs(c['px']-px) < 1e-9
    return dict(a=a, px=px, mc_mask=t['mc_mask'], region_mask=t['region_mask'], lab=lab, regs=regs, mc=o['mc'],
                mt=float(o['mc_threshold']), geo=c['geo'])


def comp_dist(P, y, x, px):
    """distance (mm) from pixel (y, x) to the pixel set P (n, 2)."""
    return float(np.hypot(P[:, 0]-y, P[:, 1]-x).min()*px)


def crop(a, cy, cx, half):
    """square crop of a (zero padded) centred on (cy, cx), half-width half pixels; also the validity mask."""
    y0 = int(round(cy))-half; x0 = int(round(cx))-half; n = 2*half+1
    out = np.zeros((n, n), a.dtype); val = np.zeros((n, n), bool)
    ya, yb = max(0, y0), min(a.shape[0], y0+n); xa, xb = max(0, x0), min(a.shape[1], x0+n)
    if ya < yb and xa < xb:
        out[ya-y0:yb-y0, xa-x0:xb-x0] = a[ya:yb, xa:xb]; val[ya-y0:yb-y0, xa-x0:xb-x0] = True
    return out, val, y0, x0


def show(ax, D, cy, cx, half_mm, interp='nearest'):
    a = D['a']; px = D['px']; h = int(round(half_mm/px))
    c, val, y0, x0 = crop(a, cy, cx, h)
    v = c[val].astype(float) if val.any() else np.zeros(1)
    lo, hi = np.percentile(v, [0.5, 99.9]) if v.size else (0, 1)
    if hi <= lo: hi = lo+1
    # extent in mm relative to the centre (pixel centres at (i - (cy - y0)) * px)
    ex = [(-0.5-(cx-x0))*px, (c.shape[1]-0.5-(cx-x0))*px, (c.shape[0]-0.5-(cy-y0))*px, (-0.5-(cy-y0))*px]
    ax.imshow(c, cmap='gray', vmin=lo, vmax=hi, extent=ex, interpolation=interp)
    ax.set_xlim(-half_mm, half_mm); ax.set_ylim(half_mm, -half_mm)
    return y0, x0, h


def overlay(ax, D, cy, cx, half_mm, tgt_lab=None, centre_mark=False):
    px = D['px']; h = int(round(half_mm/px))+2
    def contour(mask, **kw):
        m, _, y0, x0 = crop(mask.astype(np.uint8), cy, cx, h)
        if m.any() and not m.all():
            yy = (np.arange(m.shape[0])+y0-cy)*px; xx = (np.arange(m.shape[1])+x0-cx)*px
            ax.contour(xx, yy, m, levels=[0.5], **kw)
    contour(D['mc_mask'], colors='magenta', linewidths=0.6)
    if tgt_lab is not None:
        contour(tgt_lab > 0, colors='cyan', linewidths=1.2)
    L, _, _, _ = crop(D['lab'], cy, cx, h)
    for r in D['regs']:
        if (L == r['k']).any():
            contour(D['lab'] == r['k'], colors='white', linewidths=0.8, linestyles='--')
    mc = D['mc']
    if len(mc):
        dy = (mc[:, 0]-cy)*px; dx = (mc[:, 1]-cx)*px; near = (np.abs(dy) <= half_mm+1) & (np.abs(dx) <= half_mm+1)
        for y, x, s in zip(dy[near], dx[near], mc[near, 2]):
            if s >= D['mt']:
                ax.add_patch(Circle((x, y), 0.35, fill=False, ec='lime', lw=0.8))
            else:
                ax.plot([x], [y], '.', color='yellow', ms=1.5)
    if centre_mark:
        ax.plot([0], [0], '+', color='orange', ms=10, mew=0.8)
    ax.set_xlim(-half_mm, half_mm); ax.set_ylim(half_mm, -half_mm)


def prior_point(R, P, cy, cx):
    fr = temporal.frame(R['geo'], R['px'])
    if fr is None or not (P['geo']['d'] > 0).any(): return None
    p = fr(cy, cx)
    nip, side = temporal.nipple(P['geo']['d'] > 0, P['geo']['q'])
    q = (p*np.array([1.0, side])+nip)/P['px']-0.5+np.array(P['geo']['off'], float)
    fp = temporal.frame(P['geo'], P['px']); assert np.allclose(fp(*q), p)   # inversion check
    return q


def figure(it, R, P, tgt_lab):
    cy, cx = it['cy'], it['cx']
    fig, ax = plt.subplots(2, 3, figsize=(18, 12.5), dpi=100)
    show(ax[0, 0], R, cy, cx, 12); ax[0, 0].set_title('(a) recent, 24 mm')
    show(ax[0, 1], R, cy, cx, 12); overlay(ax[0, 1], R, cy, cx, 12, tgt_lab)
    ax[0, 1].set_title('(b) paint magenta, target cyan, answer regions white --, mc>=thr green, mc<thr yellow', fontsize=9)
    show(ax[0, 2], R, cy, cx, 4, 'bicubic'); ax[0, 2].set_title('(c) recent zoom 8 mm (bicubic)')
    show(ax[1, 2], R, cy, cx, 4, 'bicubic'); overlay(ax[1, 2], R, cy, cx, 4, tgt_lab); ax[1, 2].set_title('(f) zoom 8 mm with overlays of (b)')
    q = it['prior_yx']
    if q is None:
        for a_ in ax[1, :2]: a_.text(0.5, 0.5, 'no prior frame', ha='center', transform=a_.transAxes)
    else:
        show(ax[1, 0], P, q[0], q[1], 18); ax[1, 0].set_title(f'(d) prior, 36 mm at nipple-frame point ({q[0]:.0f}, {q[1]:.0f})')
        show(ax[1, 1], P, q[0], q[1], 18); overlay(ax[1, 1], P, q[0], q[1], 18, None, centre_mark=True)
        ax[1, 1].set_title('(e) prior: paint magenta, mc>=thr green, answer regions white --, centre +', fontsize=9)
    for a_ in ax.flat: a_.tick_params(labelsize=7)
    sc = '-' if it['score'] == '' else f"{it['score']:.2f}"
    fig.suptitle(f"{it['kind'].upper()}  {it['w']}  {it['view']}  centroid (y, x) = ({cy:.0f}, {cx:.0f})  final score {sc}  "
                 f"mc>=thr in {'target' if it['kind'] == 'miss' else 'answer'} region: {it['n_mc']}  paint strokes: {it['n_paint']}  "
                 f"pixel {R['px']} mm   {it['note']}", fontsize=12)
    fig.tight_layout(rect=[0, 0, 1, 0.96]); fig.savefig(f"{OUT}/{it['file']}"); plt.close(fig)


def main():
    rows = []; cnt = dict(targets=0, found=0, miss=0, false=0); odd = []
    for w in WOMEN:
        for view in ('CC', 'MLO'):
            R = load(w, f'{view}_recent'); P = load(w, f'{view}_prior'); px = R['px']
            if len(P['regs']): odd.append(f'{w} {view}: {len(P["regs"])} answer region(s) on the prior')
            tl, nt = ndi.label(R['region_mask']); cnt['targets'] += nt
            pl, _ = ndi.label(R['mc_mask'], structure=S8)
            comps = [np.argwhere(tl == j) for j in range(1, nt+1)]
            for r in R['regs']:
                m = R['lab'] == r['k']
                yi, xi = int(round(r['cy'])), int(round(r['cx']))
                if not m[yi, xi]: odd.append(f"{w} {view}: answer label {r['k']} centroid outside its label")
                if ndi.label(m, structure=S8)[1] > 1: odd.append(f"{w} {view}: answer label {r['k']} not connected")
                d = [comp_dist(C, yi, xi, px) for C in comps]
                r['j'] = int(np.argmin(d)) if d else None; r['d'] = d[r['j']] if d else None
                mc = R['mc']; ins = m[mc[:, 0].astype(int), mc[:, 1].astype(int)] if len(mc) else np.zeros(0, bool)
                r['n_mc'] = int((ins & (mc[:, 2] >= R['mt'])).sum()) if len(mc) else 0
                r['n_paint'] = len(np.setdiff1d(np.unique(pl[m]), [0]))
            cand = {}
            for r in R['regs']:
                if r['j'] is not None and r['d'] <= 2.0: cand.setdefault(r['j'], []).append(r)
            winners = {id(max(l, key=lambda r: r['score'])): j for j, l in cand.items()}
            items = []
            for r in R['regs']:
                if id(r) in winners:
                    kind = 'found'; note = f"target {winners[id(r)]+1}"
                else:
                    kind = 'false'
                    note = ('no target on image' if r['j'] is None else
                            f"nearest target {r['d']:.1f} mm" if r['d'] > 2 else 'duplicate (lower score) on a found target')
                items.append(dict(kind=kind, w=w, view=view, cy=r['cy'], cx=r['cx'], score=r['score'],
                                  dist='' if r['d'] is None else round(r['d'], 2), n_mc=r['n_mc'], n_paint=r['n_paint'],
                                  note=note, tj=r['j'] if kind == 'found' else None))
            for j in range(nt):
                if j in cand: continue
                m = tl == j+1; cy, cx = ndi.center_of_mass(m)
                da = min([np.hypot(r['cy']-cy, r['cx']-cx)*px for r in R['regs']], default=None)
                mc = R['mc']; ins = m[mc[:, 0].astype(int), mc[:, 1].astype(int)] if len(mc) else np.zeros(0, bool)
                items.append(dict(kind='miss', w=w, view=view, cy=cy, cx=cx, score='',
                                  dist=round(comp_dist(comps[j], int(round(cy)), int(round(cx)), px), 2),
                                  n_mc=int((ins & (mc[:, 2] >= R['mt'])).sum()) if len(mc) else 0,
                                  n_paint=len(np.setdiff1d(np.unique(pl[m]), [0])),
                                  note='no answer region on image' if da is None else f'nearest answer centroid {da:.1f} mm', tj=j))
            num = {}
            for it in sorted(items, key=lambda t: -(t['score'] if t['score'] != '' else -1e9)):
                key = (it['kind'], w, view); num[key] = num.get(key, 0)+1
                it['file'] = f"{it['kind']}_{w}_{view}_{num[key]}.png"; cnt[it['kind']] += 1
                it['prior_yx'] = prior_point(R, P, it['cy'], it['cx'])
                tg = (tl == it['tj']+1) if it['tj'] is not None else None
                figure(it, R, P, tg)
                rows.append(it); print(it['file'], it['note'], flush=True)
            del R, P, tl, pl
    with open(f'{OUT}/index.csv', 'w', newline='') as f:
        cw = csv.writer(f)
        cw.writerow(['kind', 'woman', 'view', 'cy', 'cx', 'score', 'dist_mm_nearest_target', 'n_mc_ge_thr_in_label',
                     'n_paint_strokes_in_label', 'file', 'note', 'prior_cy', 'prior_cx'])
        for it in rows:
            q = it['prior_yx']
            cw.writerow([it['kind'], it['w'], it['view'], f"{it['cy']:.1f}", f"{it['cx']:.1f}",
                         '' if it['score'] == '' else f"{it['score']:.3f}", it['dist'], it['n_mc'], it['n_paint'], it['file'],
                         it['note'], '' if q is None else f'{q[0]:.0f}', '' if q is None else f'{q[1]:.0f}'])
    json.dump(dict(counts=cnt, odd=odd), open(f'{OUT}/counts.json', 'w'), indent=1)
    print(cnt); print('\n'.join(odd))


if __name__ == '__main__':
    main()
