# crops2.py (Reviewer M, round 2): picture sheets of the 19 region errors of work/r2/errors_F.txt and four extra sheets.
# Run from the lab root:  PYTHONDONTWRITEBYTECODE=1 python reviews/M2/crops2.py
# Mapping recent -> prior of the same view copied from work/scripts/k10_pair.py (tag x1): registration of
# work/r2/k10_reg_x1.pkl when its NFA <= 1, otherwise the nipple frames as they are (temporal.points / to_px).
# Writes only reviews/M2/fig/*.png and reviews/M2/crops_index.md.
import sys, os, re, textwrap, json, math, pickle, numpy as np
from scipy import ndimage as ndi
sys.dont_write_bytecode = True
sys.path.insert(0, 'operators/r2' if os.path.isdir('operators/r2') else 'operators/final')
import temporal
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
from matplotlib import cm, colors

TAG = 'x1'; OUT = 'reviews/M2/fig'; os.makedirs(OUT, exist_ok=True)
REGS = pickle.load(open(f'work/r2/k10_reg_{TAG}.pkl', 'rb'))
_cache = {}


def C(key, f):
    if key not in _cache: _cache[key] = f()
    return _cache[key]


def geo(w, im): return C(('geo', w), lambda: pickle.load(open(f'work/r2/gr_{TAG}/{w}.pkl', 'rb')))[im][1]
def px(w, im): return json.load(open(f'data/{w}/{im}.json'))['pixel_size_mm']
def img(w, im): return C(('img', w, im), lambda: np.load(f'data/{w}/{im}.npy'))
def tgt(w, im): return C(('tg', w, im), lambda: dict(np.load(f'data/{w}/{im}_target.npz')))
def ans(w, im): return C(('ans', w, im), lambda: dict(np.load(f'organiser_runs/round_2/outputs/{w}/{im}.npz')))


def to_px(P, g, p):
    """nipple-frame mm of an image -> pixels of that image (k10_pair.to_px)."""
    nip, side = temporal.nipple(g['d'] > 0, g['q'])
    return (P*np.array([1.0, side])+nip)/p+np.array(g['off'], float)-0.5


def in_breast(g, p, y, x):
    """is pixel (y, x) on the breast grid of the image (geo['d'] > 0)?"""
    yy = int(math.floor((y-g['off'][0]+0.5)*p/g['q'])); xx = int(math.floor((x-g['off'][1]+0.5)*p/g['q']))
    return 0 <= yy < g['d'].shape[0] and 0 <= xx < g['d'].shape[1] and bool(g['d'][yy, xx] > 0)


def map_prior(w, v, y, x):
    """recent (y, x) of view v -> (y, x) in the prior of view v; returns (yx, how, nfa, note)."""
    REG = REGS[(w, v)]; ok = REG is not None and REG['nfa'] <= 1.0; nfa = REG['nfa'] if REG is not None else float('nan')
    gr, gq = geo(w, f'{v}_recent'), geo(w, f'{v}_prior'); pr, pq = px(w, f'{v}_recent'), px(w, f'{v}_prior')
    p = temporal.points(gr, pr, np.array([[y, x]], float))
    if ok: p = temporal._rot(p-REG['t'], -REG['alpha'])
    c = to_px(p, gq, pq)[0]; I = img(w, f'{v}_prior'); note = ''
    if not (0 <= c[0] < I.shape[0] and 0 <= c[1] < I.shape[1]): note = 'mapped place outside the prior image'
    elif not in_breast(gq, pq, c[0], c[1]): note = 'mapped place outside the prior breast mask'
    return (int(round(c[0])), int(round(c[1]))), ('registration' if ok else 'nipple frame'), nfa, note


def window(I, cy, cx, h):
    y0, y1, x0, x1 = max(cy-h, 0), min(cy+h, I.shape[0]), max(cx-h, 0), min(cx+h, I.shape[1])
    return y0, y1, x0, x1


def show(a, w, im, cy, cx, mm, kind, title='', box_mm=None, pct=None):
    """kind: 'ctx' (context with box), 'plain', 'over'."""
    I = img(w, im); p = px(w, im); h = int(round(mm/2/p))
    y0, y1, x0, x1 = window(I, cy, cx, h)
    a.set_xticks([]); a.set_yticks([])
    if y1 <= y0 or x1 <= x0:
        a.set_facecolor('k'); a.set_title((title+'\n' if title else '')+'place outside the image', fontsize=8); return
    c = I[y0:y1, x0:x1].astype(float)
    lo, hi = np.percentile(c, pct or ((1, 99.7) if kind == 'ctx' else (0.5, 99.95)))
    a.imshow(c, cmap='gray', vmin=lo, vmax=max(hi, lo+1), extent=(x0-0.5, x1-0.5, y1-0.5, y0-0.5), origin='upper',
             interpolation='nearest' if kind != 'ctx' else 'antialiased')
    a.set_facecolor('k'); a.set_xlim(cx-h-0.5, cx+h-0.5); a.set_ylim(cy+h-0.5, cy-h-0.5)
    if kind == 'ctx':
        hb = int(round(box_mm/2/p)); a.add_patch(Rectangle((cx-hb-0.5, cy-hb-0.5), 2*hb, 2*hb, fill=False, ec='orange', lw=1.0))
        a.plot([cx], [cy], '+', color='orange', ms=6, mew=0.6)
    if kind == 'over':
        T = tgt(w, im); A = ans(w, im); X, Y = np.arange(x0, x1), np.arange(y0, y1)
        if T['mc_mask'][y0:y1, x0:x1].any(): a.contour(X, Y, T['mc_mask'][y0:y1, x0:x1].astype(float), [0.5], colors='c', linewidths=0.6)
        if T['region_mask'][y0:y1, x0:x1].any(): a.contour(X, Y, T['region_mask'][y0:y1, x0:x1].astype(float), [0.5], colors='m', linewidths=1.0)
        L = A['region_labels'][y0:y1, x0:x1]; sc = np.asarray(A['region_scores']).ravel()
        for k in np.unique(L[L > 0]):
            if k-1 < len(sc) and sc[k-1] >= float(A['region_threshold']):
                a.contour(X, Y, (L == k).astype(float), [0.5], colors='yellow', linewidths=1.0)
                yy, xx = np.nonzero(L == k); a.text(x0+xx.max()+2, y0+yy.min(), f'R{k} {sc[k-1]:.2f}', color='yellow', fontsize=6, clip_on=True)
        mc = np.asarray(A['mc']).reshape(-1, 3); thr = float(A['mc_threshold'])
        s = (mc[:, 2] >= thr) & (mc[:, 0] >= y0-5) & (mc[:, 0] < y1+5) & (mc[:, 1] >= x0-5) & (mc[:, 1] < x1+5)
        r = 0.4/p
        for (yy, xx, ss) in mc[s]:
            a.add_patch(Circle((xx, yy), r, fill=False, ec=CMAP(NORM(ss)), lw=0.9))
    if title: a.set_title(title, fontsize=8)


CMAP = colors.LinearSegmentedColormap.from_list('lr', ['lime', 'orange', 'red'])   # low -> high score; avoids yellow/cyan/magenta
NORM = colors.Normalize(vmin=math.log(7), vmax=8.0)


def row3(ax, w, im, y, x, lab):
    show(ax[0], w, im, y, x, 45, 'ctx', f'{lab}: {w} {im} ({y},{x}) context 45 mm', box_mm=14)
    show(ax[1], w, im, y, x, 14, 'plain', f'{im} ({y},{x}) zoom 14 mm, plain')
    show(ax[2], w, im, y, x, 14, 'over', f'{im} zoom 14 mm, overlays')


# ---------------------------------------------------------------- errors
ERR = []
for ln in open('work/r2/errors_F.txt'):
    m = re.match(r'(MISS|FALSE)\s+(w\d+)\s+(CC|MLO)_recent\s+(?:target at\s+)?\((\d+),(\d+)\)', ln.strip())
    if m: ERR.append((m[1], m[2], m[3], int(m[4]), int(m[5]), ln.strip()))
assert len(ERR) == 19, len(ERR)


def centroid(w, im):
    M = tgt(w, im)['region_mask'] > 0; c = ndi.center_of_mass(M); return int(round(c[0])), int(round(c[1]))


PART = {('w12', 'CC', 1332, 2607): ('MLO', (2566, 2646)), ('w12', 'MLO', 2566, 2646): ('CC', (1332, 2607)),
        ('w23', 'CC', 1987, 1229): ('MLO', (2616, 951)), ('w23', 'MLO', 2616, 951): ('CC', (1987, 1229)),
        ('w34', 'CC', 2069, 1566): ('MLO', (2180, 1460)),
        ('w01', 'MLO', 1447, 2738): ('CC', 'centroid'), ('w03', 'MLO', 1826, 1086): ('CC', (1209, 287)),
        ('w08', 'CC', 2801, 1233): ('MLO', (2623, 1320)), ('w09', 'CC', 888, 233): ('MLO', (2023, 428)),
        ('w11', 'MLO', 2024, 972): ('CC', 'centroid')}

INDEX = ['# Reviewer M, round 2: picture sheets of the 19 region errors (reviews/M2/crops2.py)', '',
         'Organiser run `organiser_runs/round_2/outputs`; errors `work/r2/errors_F.txt`; mapping recent -> prior as in `work/scripts/k10_pair.py` '
         '(tag x1: registration `work/r2/k10_reg_x1.pkl` when NFA <= 1, otherwise nipple frames). Columns: 45 mm context (orange box = zoom) | '
         '14 mm zoom plain | same zoom with overlays (circles r = 0.4 mm: organiser mc answers, score >= mc_threshold, colour lime (ln 7) -> orange -> red (score >= 8); '
         'yellow outline: answered regions (score >= region_threshold, label Rk score); cyan: paint (mc_mask); magenta: target region). '
         'Row 3 (partner view) uses the same column order (context | plain | overlay).', '']
for (kind, w, v, y, x, ln) in ERR:
    key = (w, v, y, x); part = PART.get(key); nr = 3 if part else 2
    fig, ax = plt.subplots(nr, 3, figsize=(17, 6.1*nr), dpi=100, layout='constrained')
    R, Q = f'{v}_recent', f'{v}_prior'
    head = '\n'.join(textwrap.wrap(ln, 190))
    show(ax[0, 0], w, R, y, x, 45, 'ctx', f'{kind} {w} {R} ({y},{x}) context 45 mm', box_mm=14)
    show(ax[0, 1], w, R, y, x, 14, 'plain', f'{R} zoom 14 mm, plain')
    show(ax[0, 2], w, R, y, x, 14, 'over', f'{R} zoom 14 mm, overlays')
    (qy, qx), how, nfa, note = map_prior(w, v, y, x)
    t2 = f'{Q} mapped ({qy},{qx}) via {how}, registration NFA {nfa:.2g}' + (f'\n{note}' if note else '')
    show(ax[1, 0], w, Q, qy, qx, 45, 'ctx', t2, box_mm=14)
    show(ax[1, 1], w, Q, qy, qx, 14, 'plain', f'{Q} zoom 14 mm, plain ({how}, NFA {nfa:.2g})')
    show(ax[1, 2], w, Q, qy, qx, 14, 'over', f'{Q} zoom 14 mm, overlays')
    pinfo = ''
    if part:
        pv, pc = part; pim = f'{pv}_recent'
        if pc == 'centroid': pc = centroid(w, pim); src = 'centroid of the target region'
        else: src = 'given'
        row3(ax[2], w, pim, pc[0], pc[1], f'partner ({src})'); pinfo = f'; row 3: partner {pim} ({pc[0]},{pc[1]}) [{src}]'
    fig.suptitle(head, fontsize=8.5)
    fn = f'{OUT}/err_{w}_{v}_{y}_{x}.png'; plt.savefig(fn); plt.close(fig); print(fn, flush=True)
    INDEX.append(f'- `{fn}`: {kind} {w} {R} ({y},{x}); row 2: {Q} at ({qy},{qx}), mapping {how}, NFA {nfa:.2g}'
                 + (f'; **{note}**' if note else '') + pinfo)

# ---------------------------------------------------------------- extra sheets: recent plain | prior plain | recent overlay | prior overlay
INDEX += ['', 'Extra sheets: per row recent plain | prior plain | recent overlay | prior overlay.', '']


def extra(name, rows, mm, desc):
    fig, ax = plt.subplots(len(rows), 4, figsize=(17, 5.0*len(rows)), dpi=100, squeeze=False, layout='constrained')
    info = []
    for r, (v, (y, x), qyx) in enumerate(rows):
        R, Q = f'{v}_recent', f'{v}_prior'; w = name.split('_')[1]
        (my, mx), how, nfa, note = map_prior(w, v, y, x)
        if qyx is None: qy, qx = my, mx; lab = f'mapped via {how}, NFA {nfa:.2g}'+(f'; {note}' if note else '')
        else: qy, qx = qyx; lab = f'given coordinates (k10 mapping would give ({my},{mx}) via {how}, NFA {nfa:.2g})'
        show(ax[r, 0], w, R, y, x, mm, 'plain', f'{w} {R} ({y},{x}) {mm:g} mm plain')
        show(ax[r, 1], w, Q, qy, qx, mm, 'plain', f'{Q} ({qy},{qx}) {mm:g} mm plain\n{lab}')
        show(ax[r, 2], w, R, y, x, mm, 'over', f'{R} overlays')
        show(ax[r, 3], w, Q, qy, qx, mm, 'over', f'{Q} overlays')
        info.append(f'{R} ({y},{x}) | {Q} ({qy},{qx}) [{lab}]')
    fig.suptitle(desc, fontsize=9); fn = f'{OUT}/{name}.png'; plt.savefig(fn); plt.close(fig); print(fn, flush=True)
    INDEX.append(f'- `{fn}`: {desc}; ' + '; '.join(info))


extra('extra_w09_growth', [('CC', (865, 176), (1056, 268))], 6, 'w09 CC: recent (865,176) vs prior (1056,268), 6 mm')
extra('extra_w34_lesionCC', [('CC', (1767, 1648), (1676, 1699))], 14, 'w34 CC: recent (1767,1648) vs prior (1676,1699), 14 mm')
extra('extra_w08_CC', [('CC', (2806, 1210), None)], 14, 'w08 CC: recent (2806,1210) vs mapped prior place, 14 mm')
extra('extra_w18', [('CC', (1437, 2045), None), ('MLO', (1980, 2207), None)], 14, 'w18: recent CC (1437,2045) and recent MLO (1980,2207) vs mapped prior places, 14 mm')
open('reviews/M2/crops_index.md', 'w').write('\n'.join(INDEX)+'\n'); print('index written')
