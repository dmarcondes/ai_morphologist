"""Tiles of the errors of the delivered operator on the sealed test (the case images given in writer/test/cases).

    python3 -B fig_test.py [--sheets]

Reads work/test_errors.pkl (test_errors.py: the target regions not found and the answer regions that found none, as the
organiser's matching gives them on the scored outputs) and the tables of test_recent.py (objects and single-image groups
of the operator on the recent exam). Writes figs/f_test_missed.png, figs/f_test_false_a.png (women without targets),
figs/f_test_false_b.png (women with targets), and the list of tiles to work/fig_test.txt. With --sheets it also writes
reading sheets to work/test_tiles/ (each error twice: the raw image at 24 mm, and the tile with the overlays).

Overlays: green = target region, magenta = paint of the radiologists (mc_mask), white = answer regions of the scored
output; open circles = objects of the operator with S >= -3 (red S >= ln 7, yellow 0 <= S < ln 7, blue S < 0);
cyan + = members of the answered group (a new body: its place). Grey window = 1st..99th percentile of the breast pixels
of the tile. The helpers are those of fig_back2.py."""
import sys, os, pickle, math
import numpy as np
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__)); WR = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import fig_back2 as FB                     # noqa: E402
plt = FB.plt; CM = FB.CM

REC = os.path.join(WR, 'work', 'test', 'recent'); CASES = os.path.join(WR, 'test', 'cases'); TEST = os.path.join(WR, 'test')
DPI = 300
_cache = {}


def load(w, n):
    if (w, n) not in _cache:
        if len(_cache) > 6: _cache.clear()
        im = np.load(os.path.join(CASES, w, n+'.npy')); tz = np.load(os.path.join(CASES, w, n+'_target.npz'))
        I = pickle.load(open(os.path.join(REC, w, 'internals.pkl'), 'rb'))
        z = np.load(os.path.join(TEST, 'writer', 'outputs', w, n+'.npz'))
        ans = (z['region_labels'] > 0) & np.isin(z['region_labels'], 1+np.nonzero(z['region_scores'] > float(z['region_threshold']))[0])
        _cache[(w, n)] = dict(im=im, tm=tz['region_mask'] > 0, mc=tz['mc_mask'] > 0, o=I[n]['o'], S=I[n]['S'], ans=ans, bg=FB.air(im))
    return _cache[(w, n)]


def tile(ax, d, cy, cx, h, px, overlays=True, members=None, objects=True, bar=5):
    p, y0, x0 = FB.patch(d['im'], cy, cx, h); p = p.astype(float); y1 = y0+p.shape[0]; x1 = x0+p.shape[1]
    FB.show(ax, p, y0, x0, *FB.window(p, d['bg']))
    if overlays:
        FB.contour(ax, d['mc'][y0:y1, x0:x1], y0, x0, FB.COL_PAINT, 0.4)
        FB.contour(ax, d['tm'][y0:y1, x0:x1], y0, x0, FB.COL_REGION, 0.8)
        FB.contour(ax, d['ans'][y0:y1, x0:x1], y0, x0, 'white', 0.5, ls='--')
        if objects: FB.objects_in(ax, d['o'], d['S'], y0, y1, x0, x1, ms=9, lw=0.5)
        if members is not None and len(members): ax.scatter(members[:, 1], members[:, 0], s=7, marker='+', c='#00e5ff', linewidths=0.5)
    ax.set_xlim(cx-h-0.5, cx+h+0.5); ax.set_ylim(cy+h+0.5, cy-h-0.5)
    FB.scalebar(ax, px, bar, fs=4.5)


def half_of_target(d, q):
    tl, _ = ndi.label(d['tm'], np.ones((3, 3))); ys, xs = np.nonzero(tl == q['j'])
    ext = max(ys.max()-ys.min(), xs.max()-xs.min())*q['px']/2
    return max(9.0, ext+2.5)/q['px'], (ys.max()+ys.min())/2, (xs.max()+xs.min())/2


def members_of(a, d):
    if a['g'] is None: return np.array([[a['cy'], a['cx']]])
    return d['o'][a['g']['mem']][:, :2]


def grid(items, nc, th, cap, draw, path):
    nr = int(math.ceil(len(items)/nc)); W = 16.0; Ht = nr*(th+cap)
    fig = plt.figure(figsize=(W*CM, Ht*CM), dpi=DPI)
    gs = fig.add_gridspec(nr, nc, left=0.004, right=0.996, top=1-0.1/Ht, bottom=cap/Ht, wspace=0.03, hspace=cap/th)
    for j, it in enumerate(items):
        ax = fig.add_subplot(gs[j//nc, j % nc]); txt = draw(ax, it)
        ax.text(0.5, -0.03, txt, transform=ax.transAxes, ha='center', va='top', fontsize=5.2, linespacing=1.05)
    fig.savefig(path, dpi=DPI); plt.close(fig)


def main():
    E = pickle.load(open(os.path.join(WR, 'work', 'test_errors.pkl'), 'rb')); miss = E['miss']; false = E['false']
    L = open(os.path.join(WR, 'work', 'fig_test.txt'), 'w')
    figs = os.path.join(WR, 'figs')
    false = sorted(false, key=lambda a: (a['w'], a['n'], -a['score']))
    no = [a for a in false if not np.isfinite(a['d_target'])]; yes = [a for a in false if np.isfinite(a['d_target'])]
    for k, a in enumerate(no): a['tag'] = f'a{k+1}'
    for k, a in enumerate(yes): a['tag'] = f'b{k+1}'
    for k, q in enumerate(miss): q['tag'] = f'm{k+1}'

    def draw_miss(ax, q):
        d = load(q['w'], q['n']); h, cy, cx = half_of_target(d, q); tile(ax, d, cy, cx, h, q['px'])
        FB.letter(ax, q['tag'])
        L.write(f"{q['tag']} {q['w']} {q['n']} target {q['j']}: tile {2*h*q['px']:.1f} mm, strokes {q['strokes']}, objects in zone {q[('k', -3.0)]}, with S >= 0 {q[('k', 0.0)]}\n")
        return f"{q['w']} {q['n'].split('_')[0]}\n{q['strokes']} strokes, {q[('k', -3.0)]} objects"

    def draw_false(ax, a):
        d = load(a['w'], a['n']); h = 7.5/a['px']; tile(ax, d, a['cy'], a['cx'], h, a['px'], objects=False, members=members_of(a, d))
        FB.letter(ax, a['tag'])
        L.write(f"{a['tag']} {a['w']} {a['n']} final {a['score']:.2f} rule {a['rule']} k {a['g']['k'] if a['g'] is not None else 1} centroid ({a['cy']:.0f}, {a['cx']:.0f})\n")
        return f"{a['w']} {a['n'].split('_')[0]} {a['score']:.2f}\n{a['rule']}" + (f", k = {a['k']}" if a['g'] is not None else '')

    grid(miss, 5, 3.1, 0.62, draw_miss, os.path.join(figs, 'f_test_missed.png'))
    grid(no, 6, 2.58, 0.62, draw_false, os.path.join(figs, 'f_test_false_a.png'))
    grid(yes, 6, 2.58, 0.62, draw_false, os.path.join(figs, 'f_test_false_b.png'))
    L.write(f'missed {len(miss)}, false in women without targets {len(no)}, with targets {len(yes)}\n'); L.close()

    if '--sheets' in sys.argv:
        out = os.path.join(WR, 'work', 'test_tiles'); os.makedirs(out, exist_ok=True)

        def sheet(items, kind, name):
            for s in range(0, len(items), 6):
                ch = items[s:s+6]; nr = int(math.ceil(len(ch)/2))
                fig = plt.figure(figsize=(26*CM, nr*6.9*CM), dpi=170)
                gs = fig.add_gridspec(nr, 4, left=0.003, right=0.997, top=0.997, bottom=0.05/nr+0.01, wspace=0.02, hspace=0.09)
                for j, it in enumerate(ch):
                    d = load(it['w'], it['n']); px = it['px']
                    a1 = fig.add_subplot(gs[j//2, 2*(j % 2)]); a2 = fig.add_subplot(gs[j//2, 2*(j % 2)+1])
                    if kind == 'miss':
                        h, cy, cx = half_of_target(d, it)
                        tile(a1, d, cy, cx, h, px, overlays=False); tile(a2, d, cy, cx, h, px)
                        t = f"{it['tag']} {it['w']} {it['n'][:3]} strokes {it['strokes']} obj {it[('k', -3.0)]}"
                    else:
                        tile(a1, d, it['cy'], it['cx'], 12/px, px, overlays=False)
                        tile(a2, d, it['cy'], it['cx'], 7.5/px, px, members=members_of(it, d))
                        t = f"{it['tag']} {it['w']} {it['n'][:3]} {it['score']:.2f} {it['rule']} k={it['g']['k'] if it['g'] is not None else 1}"
                    FB.letter(a1, t)
                fig.savefig(os.path.join(out, f'{name}_{s//6+1}.png'), dpi=170); plt.close(fig)
        sheet(miss, 'miss', 'missed'); sheet(no, 'false', 'false_a'); sheet(yes, 'false', 'false_b')


if __name__ == '__main__':
    main()
