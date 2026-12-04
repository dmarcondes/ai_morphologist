"""Figures of the back end of the final operator (figure helper FB2): the new-body rule, the two-view pairing, the target
regions not found and the answer regions that found no target.

    python3 -B fig_back2.py [operator_dir] [runs_dir] [data_dir] [out_dir] [--only newbody,views,missed,false]

Defaults: writer/work/tmp_fb2/op (a copy of writer/operator/*.py; any operator directory can be given), writer/work/runs/final,
data, writer/figs. Writes <out_dir>/f_newbody.png, f_views.png, f_missed.png, f_false_1.png, f_false_2.png (200 dpi, 16 cm wide)
and the numbers to writer/work/fig_back2.txt.

What is computed and by which function of the operator:
- The back end of every woman is replayed from the saved tables <runs_dir>/wNN/internals.pkl with the operator's own
  operator.answer(res, px, vr, key, 'recent') (res rebuilt from the saved o, S, ib, regions, geo, pl as run_one.py saved
  them; nothing re-implemented). views.pairs and temporal.Pair.new_bodies are wrapped (called unchanged, their inputs and
  outputs recorded) to know the groups alive at the two-view stage, the pairs and their scores, the bodies tested as new
  (nt) and the bodies found new. The replayed final scores are checked against the region_scores of the saved outputs.
- Which answer region found a target: evaluate.image_errors (writer/scripts/evaluate.py) on the saved outputs.
- The equalised image J (octave 0) is not saved: it is recomputed as detect.grains does it, with the same sub-functions and
  arguments: detect.field, detect.breast_mask(crop, px), detect._fit(.., 2**N_OCT), detect.anamorphosis(c, mm, erode=30).
- The extent of a body = the component holding its seed of {J >= tbase} in its extent box, holes filled: the set that
  body.hollow() takes as the extent E (the same set as the chain of body.select at its outer ring).
- Nipple, nipple frame, carrying of a place between exams: temporal.nipple, temporal.points, temporal._rot / temporal.carry
  with the registration of the LOG; nipple distance and band: views.geometry, views.nipple_distance, views.band.
All other panels show the raw image (grey window = 1st..99th percentile of the breast pixels of the panel)."""
import sys, os, json, pickle, math, importlib.util
import numpy as np
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__)); WR = os.path.dirname(HERE); ROOT = os.path.dirname(WR)
sys.path.insert(0, HERE)
import evaluate as EV                      # noqa: E402

NAMES = ('CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior')
OUT_TXT = os.path.join(WR, 'work', 'fig_back2.txt')
LN7 = math.log(7.0)


# ------------------------------------------------------------------ operator and replay
def load_operator(opdir):
    for m in ('detect', 'morpho', 'body', 'particles', 'groups', 'temporal', 'views'): sys.modules.pop(m, None)
    sys.path[:] = [p for p in sys.path if not os.path.exists(os.path.join(p, 'detect.py'))]
    spec = importlib.util.spec_from_file_location('op_under_test', os.path.join(opdir, 'operator.py'))
    op = importlib.util.module_from_spec(spec); spec.loader.exec_module(op)
    return op


def columns(runs):
    cj = json.load(open(os.path.join(runs, 'columns.json')))
    return {c: i for i, c in enumerate(cj['COLS'])}, {c: i for i, c in enumerate(cj['MB'])}


def replay(op, I, w, data):
    """operator.answer on the saved tables of woman w (recent exam, with the time rules). Returns dict(out, rec) where
    out[n] = the answer regions (dicts of answer(), in the order of the labels of draw()), rec = recorded calls."""
    import views, temporal
    names = [n for n in NAMES if n in I]
    px = {n: float(I['px'][n]) for n in names}; vr = {}; key = {}
    for n in names:
        meta = json.load(open(os.path.join(data, w, n+'.json'))); vr[n] = op._view_round(n, meta); key[vr[n]] = n
    res = {}
    for n in names:
        r = I[n]; geo = r['geo']
        if len(r['o']) == 0:
            res[n] = dict(o=r['o'], S=np.zeros(0), alive=np.zeros(0, bool), regions=[], geo=geo, ib=np.zeros(0, np.int64), pl=None); continue
        pl = dict(r['pl']); pl['geo'] = geo
        res[n] = dict(o=r['o'], S=r['S'], alive=np.ones(len(r['o']), bool), regions=[dict(g) for g in r['regions']], geo=geo,
                      ib=r['ib'], pl=pl)
    rec = dict(pairs=[], new={}, pairobj={})
    orig_pairs = views.pairs; orig_new = temporal.Pair.new_bodies; orig_init = temporal.Pair.__init__

    def pairs(ra, ga, rb, gb, *a, **k):
        o = orig_pairs(ra, ga, rb, gb, *a, **k)
        rec['pairs'].append(dict(ra=[dict(g) for g in ra], ga=ga, rb=[dict(g) for g in rb], gb=gb, out=list(o)))
        return o

    def new_bodies(self, smin):
        o = orig_new(self, smin); rec['new'][id(self)] = (self, o)
        return o

    views.pairs = pairs; temporal.Pair.new_bodies = new_bodies
    for k in ('LOG', 'INFO', 'DISMISSED'): getattr(op, k).clear()
    try:
        out = op.answer(res, px, vr, key, 'recent')
    finally:
        views.pairs = orig_pairs; temporal.Pair.new_bodies = orig_new
    LOG = {k: v for k, v in op.LOG.items()}
    # the Pair object of each recent image (to read its registration and its carried prior places)
    for pobj, o in rec['new'].values():
        for n in names:
            if res[n]['pl'] is pobj.R: rec['pairobj'][n] = (pobj, o)
    # names of the two images of each recorded pairs() call, in the order of answer()
    rn = [n for n in names if vr[n][1] == 'recent']; seq = []
    for i, na in enumerate(rn):
        for nb in rn[i+1:]:
            if vr[na][0] != vr[nb][0]: seq.append((na, nb))
    for c, (na, nb) in zip(rec['pairs'], seq): c['na'] = na; c['nb'] = nb
    return dict(out=out, rec=rec, res=res, px=px, LOG=LOG, names=names)


def rule_of(g, n, rep):
    """'new body', 'pair' (final from a pair) or 'single'."""
    if g.get('k') == 1 and np.isnan(g.get('mu1', 0.0)) and not len(g.get('cal', [1])): return 'new body'
    single = g['score']-math.log10(4.0)
    return 'pair' if g['final'] > single+1e-9 else 'single'


def load_targets(data, w, n):
    z = np.load(os.path.join(data, w, n+'_target.npz'))
    return z['region_mask'], z['mc_mask']


def image(data, w, n):
    return np.load(os.path.join(data, w, n+'.npy'))


class Log:
    def __init__(self, path): self.f = open(path, 'w')

    def __call__(self, *a):
        s = ' '.join(str(x) for x in a); print(s); self.f.write(s+'\n'); self.f.flush()




# ------------------------------------------------------------------ images and drawing helpers
import matplotlib                          # noqa: E402
matplotlib.use('Agg')
import matplotlib.pyplot as plt            # noqa: E402
from matplotlib.patches import Circle, Rectangle   # noqa: E402

plt.rcParams.update({'font.family': 'sans-serif', 'font.size': 7, 'axes.linewidth': 0.5})
CM = 1/2.54
DPI = 200
COL_REGION = '#00e000'      # target region contour
COL_PAINT = '#ff40ff'       # paint (mc_mask) contour
COL_CLS = ('#ff2020', '#ffd000', '#00c8ff')   # object classes S >= ln 7, 0 <= S < ln 7, -3 <= S < 0


def equalised(op, a, px):
    """J of octave 0 on the full array (NaN outside the crop), as detect.grains computes it (same sub-functions, same
    arguments: field, breast_mask(crop, px), _fit(.., 2**N_OCT), anamorphosis(c, mm, erode=30))."""
    D = sys.modules['detect']
    r0, r1, c0, c1 = D.field(a); b = a[r0:r1, c0:c1].astype(np.float32)
    m = D.breast_mask(b, px); ys, xs = np.nonzero(m); q = 2**D.N_OCT
    y0, y1 = D._fit(ys.min(), ys.max()+1, b.shape[0], q); x0, x1 = D._fit(xs.min(), xs.max()+1, b.shape[1], q)
    J, S, an = D.anamorphosis(b[y0:y1, x0:x1], m[y0:y1, x0:x1], erode=max(4, 30//1))
    out = np.full(a.shape, np.nan, np.float32); out[r0+y0:r0+y1, c0+x0:c0+x1] = J
    return out, (r0+y0, c0+x0)


def extent_mask(J, r, B):
    """the extent of a main body (the body itself when phase 2 found no larger extent): the first Ae pixels that
    body.chain() takes from the body's seed on J (same function, same J; the order of entry does not depend on amax),
    holes filled as body._fill_area does. J: full-array J of equalised() (finite on the crop)."""
    BD = sys.modules['body']
    ys, xs = np.nonzero(np.isfinite(J)); y0, y1, x0, x1 = ys.min(), ys.max()+1, xs.min(), xs.max()+1
    Jc = np.ascontiguousarray(J[y0:y1, x0:x1], np.float32); n = int(r[B['Ae']]); am = n+1
    stamp = np.zeros(Jc.shape, np.int32); oy = np.empty(am, np.int32); ox = np.empty(am, np.int32)
    ov = np.empty(am, np.float32); ol = np.empty(am, np.int32); hv = np.empty(8*am+64, np.float32); hi = np.empty(8*am+64, np.int64)
    m = BD.chain(Jc, int(r[B['sy']])-y0, int(r[B['sx']])-x0, am, stamp, 1, oy, ox, ov, ol, hv, hi)
    E = np.zeros(J.shape, bool); E[oy[:n]+y0, ox[:n]+x0] = True
    return ndi.binary_fill_holes(E)


def breast_lims(ax, geo, shape, m=40):
    """axis limits = bounding box of the breast (geo['d'] > 0 on the operator's grid) plus m px."""
    ys, xs = np.nonzero(geo['d'] > 0); g = sys.modules['detect'].GRID; oy, ox = geo['off']
    ax.set_xlim(max(ox+xs.min()*g-m, 0)-0.5, min(ox+(xs.max()+1)*g+m, shape[1])-0.5)
    ax.set_ylim(min(oy+(ys.max()+1)*g+m, shape[0])-0.5, max(oy+ys.min()*g-m, 0)-0.5)


def air(a):
    hist = np.bincount(a[::8, ::8].ravel().astype(np.int64), minlength=4096)
    return int(np.argmax(hist[:1000]))


def window(p, bg=None):
    """robust grey window: 1st and 99th percentiles of the breast pixels of the patch (above air + 40), or of all."""
    v = p[np.isfinite(p)]
    if bg is not None and (v > bg+40).sum() > 50: v = v[v > bg+40]
    if v.size == 0: return 0, 1
    lo, hi = np.percentile(v, [1, 99])
    return float(lo), float(max(hi, lo+1e-6))


def patch(img, cy, cx, hh, hw=None):
    """window of half sizes (hh, hw) px about (cy, cx), clipped to the image: (array, y0, x0)."""
    hw = hh if hw is None else hw
    y0 = int(max(round(cy-hh), 0)); y1 = int(min(round(cy+hh)+1, img.shape[0]))
    x0 = int(max(round(cx-hw), 0)); x1 = int(min(round(cx+hw)+1, img.shape[1]))
    return img[y0:y1, x0:x1], y0, x0


def show(ax, p, y0, x0, lo, hi, step=1):
    ax.imshow(p[::step, ::step], cmap='gray', vmin=lo, vmax=hi, interpolation='nearest',
              extent=(x0-0.5, x0+p.shape[1]-0.5, y0+p.shape[0]-0.5, y0-0.5))
    ax.set_xticks([]); ax.set_yticks([])
    ax.set_xlim(x0-0.5, x0+p.shape[1]-0.5); ax.set_ylim(y0+p.shape[0]-0.5, y0-0.5)


def contour(ax, mask, y0, x0, color, lw, step=1, ls='-'):
    m = mask[::step, ::step]
    if not m.any() or m.all(): return
    yy = y0+np.arange(m.shape[0])*step; xx = x0+np.arange(m.shape[1])*step
    ax.contour(xx, yy, m.astype(float), levels=[0.5], colors=[color], linewidths=lw, linestyles=ls)


def scalebar(ax, px, mm, where='lr', color='white', fs=6):
    x0, x1 = ax.get_xlim(); y1, y0 = ax.get_ylim(); L = mm/px; W = x1-x0; H = y1-y0
    xs = x1-0.06*W-L if where == 'lr' else x0+0.06*W
    ys = y1-0.07*H
    ax.plot([xs, xs+L], [ys, ys], color=color, lw=2.0, solid_capstyle='butt')
    ax.plot([xs, xs+L], [ys, ys], color='black', lw=0.4, solid_capstyle='butt')
    ax.text(xs+L/2, ys-0.025*H, f'{mm:g} mm', color=color, ha='center', va='bottom', fontsize=fs,
            bbox=dict(boxstyle='square,pad=0.1', fc='black', ec='none', alpha=0.45))


def letter(ax, s, color='white'):
    ax.text(0.02, 0.98, s, transform=ax.transAxes, ha='left', va='top', fontsize=8, fontweight='bold', color=color,
            bbox=dict(boxstyle='square,pad=0.15', fc='black', ec='none', alpha=0.5))


def cls(S):
    return np.where(S >= LN7, 0, np.where(S >= 0, 1, 2))


def objects_in(ax, o, S, y0, y1, x0, x1, ms=14, lw=0.8):
    """objects with S >= -3 in the window, open circles coloured by score class; returns counts per class."""
    k = (S >= -3) & (o[:, 0] >= y0) & (o[:, 0] < y1) & (o[:, 1] >= x0) & (o[:, 1] < x1)
    c = cls(S[k]); n = [int((c == j).sum()) for j in range(3)]
    for j in (2, 1, 0):
        s = c == j
        ax.scatter(o[k][s, 1], o[k][s, 0], s=ms, facecolors='none', edgecolors=COL_CLS[j], linewidths=lw)
    return n


def to_prior_px(Pr, pobj_reg, geoq, pxq, registered):
    """a place of the recent image (nipple frame, mm) -> pixel of the prior image: under the registration (as
    temporal.Pair does: rot(P - t, -alpha)) or, where the exams do not register, the same nipple-frame coordinates (as the
    frame rules compare them); then temporal.points inverted on the prior image."""
    T = sys.modules['temporal']
    P = np.asarray(Pr, float).reshape(-1, 2)
    if registered: P = T._rot(P-pobj_reg['t'], -pobj_reg['alpha'])
    nip, side = T.nipple(geoq['d'] > 0, geoq['q'])
    return (P*np.array([1.0, side])+nip)/pxq-0.5+np.array(geoq['off'], float)


def recent_frame(geo, px, YX):
    return sys.modules['temporal'].points(geo, px, YX)


def internals(runs, w):
    return pickle.load(open(os.path.join(runs, w, 'internals.pkl'), 'rb'))


def errors(runs, data, w, n, px):
    z = np.load(os.path.join(runs, w, n+'.npz')); tm, mc = load_targets(data, w, n)
    nt, miss, fa, ans = EV.image_errors(z['region_labels'], z['region_scores'], float(z['region_threshold']), tm, px)
    return z, tm, mc, nt, ans


# ------------------------------------------------------------------ figure 1: the new-body rule
def fig_newbody(opdir, runs, data, outd, L, op=None):
    op = op or load_operator(opdir); T = sys.modules['temporal']; C, B = columns(runs)
    L('== f_newbody.png: answer regions of the new-body rule (run %s)' % runs)
    L('Q_NEW = %.6f, E_NEW = %g, EPS_NEW = %g, A_NEW = %g mm2, RES = %g mm, T_MAX = %g mm, FAC = %g' %
      (T.Q_NEW, op.E_NEW, T.EPS_NEW, T.A_NEW, T.RES, T.T_MAX, T.FAC))
    cases = []
    for w in sorted(d for d in os.listdir(runs) if d.startswith('w')):
        I = internals(runs, w)
        if not any(v['new'] for v in I['LOG'].values()): continue
        rep = replay(op, I, w, data)
        for n in ('CC_recent', 'MLO_recent'):
            if n not in rep['LOG'] or not rep['LOG'][n]['new']: continue
            pobj, (idx, nt) = rep['rec']['pairobj'][n]; px = rep['px'][n]
            z, tm, mc, ntg, ans = errors(runs, data, w, n, px)
            pl = I[n]['pl']
            for (cy, cx, A, sc, near) in rep['LOG'][n]['new']:
                i = [j for j in idx if abs(pl['c'][j, 0]-cy) < 1e-6 and abs(pl['c'][j, 1]-cx) < 1e-6][0]
                answered = sc >= op.REGION_THRESHOLD and not near
                k = [kk for kk, g in enumerate(rep['out'][n]) if g.get('k') == 1 and abs(g['cy']-cy) < 1e-6 and abs(g['cx']-cx) < 1e-6]
                hit = None
                if k: hit = [a['hit'] for a in ans if a['k'] == k[0]+1][0]
                L(f'new body {w} {n}: place (y, x) = ({cy:.1f}, {cx:.1f}) px, area {A:.2f} mm2, S = {pl["S"][i]:.2f}, '
                  f'NFA_reg = {rep["LOG"][n]["reg"][0]:.3g}, nt = {nt}, score = -log10(nt Q_NEW / (E_NEW/2)) = {sc:.3f}, '
                  f'within 15 mm of an answer group: {near}, answer region: {answered}, found a target: '
                  f'{"n/a" if hit is None else ("yes (target %d)" % hit if hit else "no")}')
                cases.append(dict(w=w, n=n, i=i, cy=cy, cx=cx, A=A, sc=sc, nt=nt, hit=hit, I=I, rep=rep, pobj=pobj, px=px, tm=tm))
    L(f'new-body answer regions: {sum(1 for c in cases if c["hit"] is not None)}, of which found a target: '
      f'{sum(1 for c in cases if c["hit"])}')
    good = [c for c in cases if c['hit']]
    if not good: L('no new-body region found a target: figure not drawn'); return
    c = sorted(good, key=lambda c: (c['w'] != 'w18', c['n'] != 'CC_recent'))[0]
    w, n, i, px, I = c['w'], c['n'], c['i'], c['px'], c['I']; pobj = c['pobj']; reg = pobj.reg
    nq = n.replace('recent', 'prior'); pxq = float(I['px'][nq]); geo = I[n]['geo']; geoq = I[nq]['geo']
    pl = I[n]['pl']; plq = I[nq]['pl']; Sq = I[nq]['S']
    L(f'figure case: {w} {n}, object {i}')
    a = image(data, w, n); aq = image(data, w, nq)
    J, _ = equalised(op, a, px); Jq, _ = equalised(op, aq, pxq)
    # extent of the body: the first Ae pixels of its chain (body.chain from its seed, as body.select builds it), holes filled
    r = geo['bodies'][I[n]['ib'][i]]; Ef = extent_mask(J, r, B)
    E = Ef
    L(f'extent drawn: {int(E.sum())} px = {E.sum()*px*px:.2f} mm2 (table Aef = {r[B["Aef"]]:.0f} px = {r[B["Aef"]]*px*px:.2f} mm2); '
      f'body (core) area Af = {r[B["Af"]]*px*px:.2f} mm2; S_G of the body = {r[B["S"]]:.2f}; object S = {pl["S"][i]:.2f}; lucent-centred {bool(pl["lc"][i])}')
    # prior side: the place carried back, the traces, the reach
    cq = to_prior_px(pl['P'][i], reg, geoq, pxq, True)[0]
    tq = Sq >= T.S_TRACE
    D = np.hypot(*(pobj.Pq[tq]-pl['P'][i]).T); M = D-np.maximum(pl['rad'][i], plq['rad'][tq])
    L(f'place carried to the prior image: (y, x) = ({cq[0]:.1f}, {cq[1]:.1f}) px; registration alpha = {np.rad2deg(reg["alpha"]):.1f} deg, '
      f't = ({reg["t"][0]:.2f}, {reg["t"][1]:.2f}) mm, m = {reg["m"]}')
    L(f'prior traces (S >= -3): {int(tq.sum())}; nearest place {D.min():.2f} mm; smallest (distance - larger radius) = {M.min():.2f} mm '
      f'(a trace occupies the place when <= RES = {T.RES} mm); body radius {pl["rad"][i]:.2f} mm')
    lf = np.log(FAC_ := T.FAC); bq = np.nonzero(tq & (plq['A'] > 0))[0]
    like = [jj for jj in bq if abs(np.log(plq['A'][jj]/pl['A'][i])) <= lf and np.hypot(*(pobj.Pq[jj]-pl['P'][i])) <= T.T_MAX]
    L(f'prior bodies of like size (factor {FAC_:g}) within T_MAX: {len(like)} (each at the place of another recent body of like size, so not counted)'
      if like else f'prior bodies of like size (factor {FAC_:g}) within T_MAX: 0')
    # drawing
    hh = 5.0/px; hq = 5.0/pxq
    fig = plt.figure(figsize=(16*CM, 6.2*CM), dpi=DPI)
    gs = fig.add_gridspec(1, 3, width_ratios=[1, 1, 0.82], left=0.005, right=0.995, top=0.99, bottom=0.01, wspace=0.03)
    ax = fig.add_subplot(gs[0]); p, y0, x0 = patch(J, c['cy'], c['cx'], hh); lo, hi = window(p)
    show(ax, p, y0, x0, lo, hi); contour(ax, Ef[y0:y0+p.shape[0], x0:x0+p.shape[1]], y0, x0, '#ff3030', 0.9)
    contour(ax, c['tm'][y0:y0+p.shape[0], x0:x0+p.shape[1]], y0, x0, COL_REGION, 0.8, ls='--')
    ax.plot(c['cx'], c['cy'], '+', color='#ff3030', ms=6, mew=0.8)
    scalebar(ax, px, 2); letter(ax, '(a)')
    ax = fig.add_subplot(gs[1]); p, y0, x0 = patch(Jq, cq[0], cq[1], hq); lo, hi = window(p)
    show(ax, p, y0, x0, lo, hi)
    oq = plq['c']; k = tq & (oq[:, 0] >= y0) & (oq[:, 0] < y0+p.shape[0]) & (oq[:, 1] >= x0) & (oq[:, 1] < x0+p.shape[1])
    cc = cls(Sq[k])
    for jj in (2, 1, 0):
        s = cc == jj
        ax.scatter(oq[k][s, 1], oq[k][s, 0], s=16, facecolors='none', edgecolors=COL_CLS[jj], linewidths=0.9)
    ax.add_patch(Circle((cq[1], cq[0]), (T.RES+pl['rad'][i])/pxq, fill=False, ec='#ff3030', lw=0.8, ls='--'))
    ax.plot(cq[1], cq[0], '+', color='#ff3030', ms=6, mew=0.8)
    L(f'prior objects with S >= -3 in panel (b): {int(k.sum())} (classes >= ln7 / 0..ln7 / -3..0: {[int((cc == jj).sum()) for jj in range(3)]})')
    scalebar(ax, pxq, 2); letter(ax, '(b)')
    ax = fig.add_subplot(gs[2]); st = 4; bg = air(a)
    show(ax, a, 0, 0, *window(a[::st, ::st].astype(float), bg), step=st)
    contour(ax, c['tm'], 0, 0, COL_REGION, 0.7, step=st)
    ax.add_patch(Rectangle((c['cx']-hh, c['cy']-hh), 2*hh, 2*hh, fill=False, ec='#ff3030', lw=0.8))
    ax.add_patch(Circle((c['cx'], c['cy']), 10/px, fill=False, ec='#ff3030', lw=0.8))
    breast_lims(ax, geo, a.shape)
    scalebar(ax, px, 20); letter(ax, '(c)')
    f = os.path.join(outd, 'f_newbody.png'); fig.savefig(f, dpi=DPI); plt.close(fig); L('wrote', f)
    L(f'quote: body (filled extent) area = {c["A"]:.2f} mm2, S = {pl["S"][i]:.2f}, NFA_reg = {c["rep"]["LOG"][n]["reg"][0]:.3g}, '
      f'nt = {c["nt"]}, score = -log10({c["nt"]} x {T.Q_NEW:.5f} / 0.25) = {c["sc"]:.3f}')


_REP = {}


def replay_all(op, runs, data):
    """the replay of every woman of the runs directory (cached)."""
    if runs not in _REP:
        R = {}
        for w in sorted(d for d in os.listdir(runs) if d.startswith('w') and os.path.isdir(os.path.join(runs, d))):
            I = internals(runs, w); R[w] = (I, replay(op, I, w, data))
            for n in ('CC_recent', 'MLO_recent'):
                if n not in I: continue
                sc = np.load(os.path.join(runs, w, n+'.npz'))['region_scores']; fin = np.array([g['final'] for g in R[w][1]['out'].get(n, [])])
                assert len(sc) == len(fin) and np.allclose(sc, fin), f'replay differs from the saved output: {w} {n}'
        _REP[runs] = R
    return _REP[runs]


def nip_px(g):
    """nipple of views.geometry (mm, grid frame) -> pixel (y, x) of the image (inverse of views.nipple_distance)."""
    return g['nip']/g['px']+g['off']-0.5


def band_overlay(ax, geo, g, d0, tol, color):
    """cells of the breast grid (geo['d'] > 0) whose nipple distance (as views.geometry measures it on the cell centres)
    is within tol of d0: shaded, and their outline (the two arcs clipped to the breast)."""
    q = geo['q']; G = sys.modules['detect'].GRID; oy, ox = geo['off']; M = geo['d'] > 0
    yy, xx = np.indices(M.shape); dn = np.hypot((yy+0.5)*q-g['nip'][0], (xx+0.5)*q-g['nip'][1])
    Bm = M & (np.abs(dn-d0) <= tol)
    rgba = np.zeros(M.shape+(4,)); rgba[Bm] = matplotlib.colors.to_rgba(color, 0.28)
    ext = (ox-0.5, ox+M.shape[1]*G-0.5, oy+M.shape[0]*G-0.5, oy-0.5)
    ax.imshow(rgba, extent=ext, interpolation='nearest')
    xc = ox+(np.arange(M.shape[1])+0.5)*G-0.5; yc = oy+(np.arange(M.shape[0])+0.5)*G-0.5
    ax.contour(xc, yc, Bm.astype(float), levels=[0.5], colors=[color], linewidths=0.6)
    return Bm


# ------------------------------------------------------------------ figure 2: two views
def fig_views(opdir, runs, data, outd, L, op=None):
    op = op or load_operator(opdir); V = sys.modules['views']
    L('== f_views.png: the two-view pairing (run %s); TOL_V = %g mm, E_PAIR = %g, E_SINGLE = %g' % (runs, V.TOL_V, op.E_PAIR, op.E_SINGLE))
    R = replay_all(op, runs, data); cands = []
    for w, (I, rep) in R.items():
        for c in rep['rec']['pairs']:
            na, nb = c['na'], c['nb']; used_a = set(); used_b = set()
            for ia, ib, sc in sorted(c['out'], key=lambda t: -t[2]):
                if ia in used_a or ib in used_b: continue
                used_a.add(ia); used_b.add(ib); fp = sc-math.log10(1/op.E_PAIR)
                A, Bg = c['ra'][ia], c['rb'][ib]
                hits = []
                for n, g in ((na, A), (nb, Bg)):
                    z, tm, mc, nt, ans = errors(runs, data, w, n, rep['px'][n])
                    k = [kk for kk, gg in enumerate(rep['out'][n]) if abs(gg['cy']-g['cy']) < 1e-6 and abs(gg['cx']-g['cx']) < 1e-6]
                    hits.append([a['hit'] for a in ans if k and a['k'] == k[0]+1][0] if k else None)
                passes = [fp >= 0 and A['final'] < 0, fp >= 0 and Bg['final'] < 0]
                cands.append(dict(w=w, c=c, ia=ia, ib=ib, sc=sc, fp=fp, hits=hits, passes=passes))
                L(f'pair {w} {na}#{ia} - {nb}#{ib}: single finals {A["final"]:.2f} / {Bg["final"]:.2f}, pair final {fp:.2f}, '
                  f'pair makes it pass: {passes}, targets found: {hits}')
    best = [x for x in cands if all(x['passes']) and all(x['hits'])] or [x for x in cands if any(p and h for p, h in zip(x['passes'], x['hits']))] \
        or [x for x in cands if any(x['hits'])]
    x = best[0]; w = x['w']; c = x['c']; I, rep = R[w]; na, nb = c['na'], c['nb']; ga, gb = c['ga'], c['gb']
    A, Bg = c['ra'][x['ia']], c['rb'][x['ib']]
    dA = V.nipple_distance(ga, A['cy'], A['cx']); dB = V.nipple_distance(gb, Bg['cy'], Bg['cx'])
    fa = V.band(gb, dA); fb = V.band(ga, dB); f = max(fa, fb); ab = max(A['score'], 0)+max(Bg['score'], 0)
    L(f'figure case: {w}: {na} group {x["ia"]} and {nb} group {x["ib"]} (criterion: the pair score makes both regions pass and both found a target: {all(x["passes"]) and all(x["hits"])})')
    L(f'nipple distances: {na} {dA:.2f} mm, {nb} {dB:.2f} mm, |difference| = {abs(dA-dB):.2f} mm (TOL_V = {V.TOL_V:g})')
    L(f'band fractions: of the zone of {nb} within TOL_V of {dA:.1f} mm: {fa:.4f}; of the zone of {na} within TOL_V of {dB:.1f} mm: {fb:.4f}; f = {f:.4f}')
    L(f'single-image scores (-log10 NFA): a = {A["score"]:.3f} (k {A["k"]}), b = {Bg["score"]:.3f} (k {Bg["k"]}); single finals a - log10 4 = '
      f'{A["final"]:.3f}, {Bg["final"]:.3f}')
    L(f'pair score a + b - log10 f - log10(1 + (a+b) ln 10) = {x["sc"]:.3f}; minus log10(1/E_PAIR) = {x["fp"]:.3f}')
    for n in (na, nb):
        L(f'final scores of the answer regions of {w} {n}: {[round(g["final"], 3) for g in rep["out"][n]]}')
    for n, regs in ((na, c['ra']), (nb, c['rb'])):
        L(f'groups alive at the two-view stage, {n}: ' + '; '.join(f'#{j} (y, x) = ({g["cy"]:.0f}, {g["cx"]:.0f}) score {g["score"]:.2f} k {g["k"]} single final {g["final"]:.2f}' for j, g in enumerate(regs)))
    for o2 in c['out']: L(f'  pair tested: {na}#{o2[0]} - {nb}#{o2[1]} score {o2[2]:.3f}')
    G = sys.modules['detect'].GRID; ext = []
    for n in (na, nb):
        ys, xs = np.nonzero(I[n]['geo']['d'] > 0); ext.append(((ys.max()-ys.min()+1)*G+80, (xs.max()-xs.min()+1)*G+80))
    hmax = max(e[0] for e in ext); wr = [e[1]/hmax for e in ext]; Hf = min(16.0*0.99/sum(wr), 14.0); Wf = Hf*sum(wr)/0.99
    fig = plt.figure(figsize=(Wf*CM, Hf*CM), dpi=DPI)
    gs = fig.add_gridspec(1, 2, width_ratios=wr, left=0.003, right=0.997, top=0.997, bottom=0.003, wspace=0.01)
    for col, (n, g, regs, sel, other, dother) in enumerate(((na, ga, c['ra'], x['ia'], gb, dB), (nb, gb, c['rb'], x['ib'], ga, dA))):
        ax = fig.add_subplot(gs[col]); a = image(data, w, n); geo = I[n]['geo']; px = rep['px'][n]; st = 3
        show(ax, a, 0, 0, *window(a[::st, ::st].astype(float), air(a)), step=st)
        band_overlay(ax, geo, g, dother, V.TOL_V, '#00c8ff')
        tm, mc = load_targets(data, w, n); contour(ax, tm, 0, 0, COL_REGION, 0.7, step=2)
        npx = nip_px(g); ax.plot(npx[1], npx[0], 'o', ms=5, mfc='none', mec='#ffd000', mew=1.0)
        ax.text(npx[1]+45, npx[0]+45, 'nipple', color='#ffd000', ha='left', va='top', fontsize=6.5)
        for j, gg in enumerate(regs):
            rr = max(gg.get('rd', gg['r']), op.RHO_MIN)/px; hl = j == sel
            ax.add_patch(Circle((gg['cx'], gg['cy']), rr, fill=False, ec='#ff3030' if hl else '#ffd000', lw=1.3 if hl else 0.8))
            ax.text(gg['cx']+rr+25, gg['cy'], f'{gg["score"]:.2f}', color='#ff3030' if hl else '#ffd000', fontsize=6.5, va='center',
                    bbox=dict(boxstyle='square,pad=0.1', fc='black', ec='none', alpha=0.5))
        breast_lims(ax, geo, a.shape, m=80); scalebar(ax, px, 20, where='lr'); letter(ax, '(a)' if col == 0 else '(b)')
    fo = os.path.join(outd, 'f_views.png'); fig.savefig(fo, dpi=DPI); plt.close(fig); L('wrote', fo)


# ------------------------------------------------------------------ fates of single-image groups
def fates(I, rep, n, op):
    """per single-image group of image n: its fate in the replay of answer()."""
    T = sys.modules['temporal']; out = []
    alive = None
    for c in rep['rec']['pairs']:
        if c['na'] == n: alive = c['ra']
        if c['nb'] == n: alive = c['rb']
    dis = I['DISMISSED'].get(n, []); lg = rep['LOG'].get(n, {}).get('groups', [])
    for g in I[n]['regions']:
        f = None
        for (rule, cy, cx, sc) in dis:
            if abs(cy-g['cy']) < 1e-6 and abs(cx-g['cx']) < 1e-6: f = f'dismissed by the frame rule "{rule}" (exams not registered)'
        for (cy, cx, sc, un, t) in lg:
            if abs(cy-g['cy']) < 1e-6 and abs(cx-g['cx']) < 1e-6:
                if un: f = (f'dismissed as unchanged under the registration (k {t["k"]}, n_old {t["n_old"]}, nu {t["nu"]}, P_A {t["pa"]:.3g}, '
                            f'P_B {t["pb"]:.3g}, P_e {t["pe"]:.3g} <= {T.ALPHA_E}, n_new {t["n_new"]}, n_gone {t["n_gone"]}, pi {t["pi"]:.3f}, P_c {t["pc"]:.3f} > 0.5)')
        if f is None:
            ans = [gg for gg in rep['out'].get(n, []) if abs(gg['cy']-g['cy']) < 1e-6 and abs(gg['cx']-g['cx']) < 1e-6]
            al = [gg for gg in (alive or []) if abs(gg['cy']-g['cy']) < 1e-6 and abs(gg['cx']-g['cx']) < 1e-6]
            if ans: f = f'answered, final {ans[0]["final"]:.2f}'
            elif al:
                fin = [gg for gg in (alive or []) if abs(gg['cy']-g['cy']) < 1e-6][0]['final']
                f = f'kept by the time rules, final {fin:.2f} < 0 (single {g["score"]-math.log10(4):.2f}; not raised by a pair)'
            else: f = 'not in the answer (no record)'
        out.append(f)
    return out


def region_stats(tm1, mc, o, S, y0, y1, x0, x1, mcrows, px2):
    """strokes (8-connected components of the paint touching the region; rows of the target's mc inside it), objects per
    class inside the region and in the window."""
    lab, nl = ndi.label(mc, structure=np.ones((3, 3)))
    strokes = len(np.unique(lab[tm1 & (lab > 0)]))
    rows = int(sum(tm1[int(round(r[0])), int(round(r[1]))] for r in mcrows if 0 <= round(r[0]) < tm1.shape[0] and 0 <= round(r[1]) < tm1.shape[1]))
    k = S >= -3; yi = np.clip(np.round(o[:, 0]).astype(int), 0, tm1.shape[0]-1); xi = np.clip(np.round(o[:, 1]).astype(int), 0, tm1.shape[1]-1)
    inr = k & tm1[yi, xi]; inw = k & (o[:, 0] >= y0) & (o[:, 0] < y1) & (o[:, 1] >= x0) & (o[:, 1] < x1)
    cr = cls(S[inr]); cw = cls(S[inw])
    dist = ndi.distance_transform_edt(~tm1[y0:y1, x0:x1])            # px to the region, within the window
    w2 = inw & False
    if inw.any():
        w2[inw] = dist[yi[inw]-y0, xi[inw]-x0]*px2 <= 2.0
    c2 = cls(S[w2])
    return strokes, rows, [int((cr == j).sum()) for j in range(3)], [int((cw == j).sum()) for j in range(3)], [int((c2 == j).sum()) for j in range(3)]


def groups_drawn(ax, regs, px, y0, y1, x0, x1, rho_min, color='white'):
    for g in regs:
        if y0 <= g['cy'] < y1 and x0 <= g['cx'] < x1:
            ax.add_patch(Circle((g['cx'], g['cy']), max(g.get('rd', g['r']), rho_min)/px, fill=False, ec=color, lw=0.8, ls='--'))


# ------------------------------------------------------------------ figure 3: targets not found
def fig_missed(opdir, runs, data, outd, L, op=None):
    from skimage import measure
    op = op or load_operator(opdir); R = replay_all(op, runs, data); T = sys.modules['temporal']
    L('== f_missed.png: target regions not found (run %s)' % runs)
    L('object classes: red S >= ln 7, yellow 0 <= S < ln 7, cyan -3 <= S < 0; green = target region, magenta = paint, white dashed = single-image groups')
    miss = []
    for w, (I, rep) in R.items():
        for n in ('CC_recent', 'MLO_recent'):
            if n not in I: continue
            px = rep['px'][n]; z, tm, mc, nt, ans = errors(runs, data, w, n, px)
            found = {a['hit'] for a in ans if a['hit']}
            if nt == 0: continue
            tl, _ = ndi.label(tm, structure=np.ones((3, 3)))
            for t in range(1, nt+1):
                if t not in found: miss.append((w, n, t, tl == t, mc))
    L(f'target regions not found: {len(miss)}: ' + ', '.join(f'{w} {n.split("_")[0]} (target {t})' for w, n, t, _, _ in miss))
    nr = len(miss)
    fig = plt.figure(figsize=(16*CM, (4.9*nr+0.6)*CM), dpi=DPI)
    gs = fig.add_gridspec(nr, 3, width_ratios=[0.34, 1, 1], left=0.005, right=0.995, top=0.995, bottom=0.6/(4.9*nr+0.6), wspace=0.03, hspace=0.04)
    for row, (w, n, t, tm1, mc) in enumerate(miss):
        I, rep = R[w]; px = rep['px'][n]; a = image(data, w, n); o = I[n]['o']; S = I[n]['S']; geo = I[n]['geo']
        ys, xs = np.nonzero(tm1); m3 = 3.0/px
        y0, y1 = int(max(ys.min()-m3, 0)), int(min(ys.max()+1+m3, a.shape[0])); x0, x1 = int(max(xs.min()-m3, 0)), int(min(xs.max()+1+m3, a.shape[1]))
        mcrows = np.load(os.path.join(data, w, n+'_target.npz'))['mc']
        strokes, rows, nreg, nwin, n2 = region_stats(tm1, mc, o, S, y0, y1, x0, x1, mcrows, px)
        cy, cx = ys.mean(), xs.mean(); fts = fates(I, rep, n, op)
        D = []
        for g in I[n]['regions']:
            D.append(float(np.hypot(ys-g['cy'], xs-g['cx']).min()*px) if not tm1[int(round(g['cy'])), int(round(g['cx']))] else 0.0)
        near = [(j, g, d, fts[j]) for j, (g, d) in enumerate(zip(I[n]['regions'], D)) if d <= 15.0]
        timerel = [x for x in near if 'dismissed' in x[3]]
        L(f'-- {w} {n} target {t}: window y {y0}..{y1}, x {x0}..{x1} px ({(y1-y0)*px:.1f} x {(x1-x0)*px:.1f} mm), region area {tm1.sum()*px*px:.1f} mm2, '
          f'equivalent diameter {2*np.sqrt(tm1.sum()/np.pi)*px:.1f} mm')
        L(f'   strokes: {strokes} paint components touching the region ({rows} rows of the target mc inside it); objects S >= -3 inside the region '
          f'(>= ln7 / 0..ln7 / -3..0): {nreg}; inside or within 2 mm: {n2}; in the window: {nwin}')
        L(f'   single-image groups within 15 mm of the region: {len(near)}' + ''.join(
            f'\n     group #{j}: (y, x) = ({g["cy"]:.0f}, {g["cx"]:.0f}), distance to the region {d:.1f} mm, score {g["score"]:.2f}, k {g["k"]}, s {g["s"]:g}, r {g["r"]:g} mm: {f}'
            for j, g, d, f in near))
        reg = rep['LOG'].get(n, {}).get('reg')
        L(f'   registration of {n} with its prior: ' + ('none' if reg is None else f'NFA_reg {reg[0]:.3g}, m {reg[1]}'))
        tx = fig.add_subplot(gs[row, 0]); tx.axis('off')
        tx.text(0.02, 0.5, f'{w}\n{n.split("_")[0]}\n\n{strokes} strokes\n\nobjects in\nregion:\n{nreg[0]} / {nreg[1]} / {nreg[2]}', fontsize=6.5, va='center', ha='left', transform=tx.transAxes)
        ax = fig.add_subplot(gs[row, 1]); p = a[y0:y1, x0:x1].astype(float)
        show(ax, p, y0, x0, *window(p, air(a)))
        contour(ax, mc[y0:y1, x0:x1], y0, x0, COL_PAINT, 0.35); contour(ax, tm1[y0:y1, x0:x1], y0, x0, COL_REGION, 0.9)
        objects_in(ax, o, S, y0, y1, x0, x1, ms=12, lw=0.7); groups_drawn(ax, I[n]['regions'], px, y0, y1, x0, x1, op.RHO_MIN)
        scalebar(ax, px, 5 if (x1-x0)*px > 15 else 2); letter(ax, '(a)')
        ax = fig.add_subplot(gs[row, 2])
        if timerel:
            nq = n.replace('recent', 'prior'); aq = image(data, w, nq); pxq = float(I['px'][nq]); geoq = I[nq]['geo']
            regd = reg is not None and reg[0] <= T.EPS_GROUP
            regdict = dict(alpha=reg[2], t=np.array(reg[3])) if regd else None
            Pc = recent_frame(geo, px, [[cy, cx]]); cq = to_prior_px(Pc, regdict, geoq, pxq, regd)[0]
            hy, hx = (y1-y0)/2*px/pxq, (x1-x0)/2*px/pxq
            pq, qy0, qx0 = patch(aq, cq[0], cq[1], hy, hx); show(ax, pq.astype(float), qy0, qx0, *window(pq.astype(float), air(aq)))
            _, mcq = load_targets(data, w, nq); contour(ax, mcq[qy0:qy0+pq.shape[0], qx0:qx0+pq.shape[1]], qy0, qx0, COL_PAINT, 0.35)
            for cnt in measure.find_contours(tm1[y0:y1, x0:x1].astype(float), 0.5):
                Q = to_prior_px(recent_frame(geo, px, cnt+[y0, x0]), regdict, geoq, pxq, regd); ax.plot(Q[:, 1], Q[:, 0], color=COL_REGION, lw=0.9, ls='--')
            nq_ = objects_in(ax, I[nq]['o'], I[nq]['S'], qy0, qy0+pq.shape[0], qx0, qx0+pq.shape[1], ms=12, lw=0.7)
            groups_drawn(ax, I[nq]['regions'], pxq, qy0, qy0+pq.shape[0], qx0, qx0+pq.shape[1], op.RHO_MIN)
            ax.set_xlim(qx0-0.5, qx0+pq.shape[1]-0.5); ax.set_ylim(qy0+pq.shape[0]-0.5, qy0-0.5)
            L(f'   panel (b): prior image {nq}, window centred on ({cq[0]:.0f}, {cq[1]:.0f}) px, carried ' + ('under the registration' if regd else 'in the nipple frame (exams not registered)')
              + f'; prior objects S >= -3 in the window (>= ln7 / 0..ln7 / -3..0): {nq_}; prior paint components in the window: '
              f'{ndi.label(mcq[qy0:qy0+pq.shape[0], qx0:qx0+pq.shape[1]], structure=np.ones((3, 3)))[1]}')
            scalebar(ax, pxq, 5 if (x1-x0)*px > 15 else 2); letter(ax, '(b) prior')
        else:
            dens = ndi.gaussian_filter((mc & tm1).astype(float), 1.0/px) if (mc & tm1).any() else ndi.gaussian_filter(tm1.astype(float), 1.0/px)
            sub = dens[y0:y1, x0:x1]; zy, zx = np.unravel_index(np.argmax(sub), sub.shape); zy += y0; zx += x0
            hy, hx = (y1-y0)/6, (x1-x0)/6
            pz, zy0, zx0 = patch(a, zy, zx, hy, hx); pz = pz.astype(float)
            show(ax, pz, zy0, zx0, *window(pz, air(a)))
            contour(ax, mc[zy0:zy0+pz.shape[0], zx0:zx0+pz.shape[1]], zy0, zx0, COL_PAINT, 0.5)
            contour(ax, tm1[zy0:zy0+pz.shape[0], zx0:zx0+pz.shape[1]], zy0, zx0, COL_REGION, 0.9)
            nz = objects_in(ax, o, S, zy0, zy0+pz.shape[0], zx0, zx0+pz.shape[1], ms=30, lw=0.9)
            L(f'   panel (b): zoom x3 on ({zy}, {zx}) px (maximum of the paint density in the region, Gaussian 1 mm), objects S >= -3 in it: {nz}')
            scalebar(ax, px, 1 if (x1-x0)*px/3 < 8 else 2); letter(ax, '(b) x3')
    lg = fig.add_axes([0, 0, 1, 0.5/(4.9*nr+0.6)]); lg.axis('off')
    items = [(COL_CLS[0], 'S ≥ ln 7'), (COL_CLS[1], '0 ≤ S < ln 7'), (COL_CLS[2], '−3 ≤ S < 0')]
    for j, (cc, s) in enumerate(items):
        lg.scatter([0.04+0.16*j], [0.5], s=18, facecolors='none', edgecolors=cc, linewidths=0.9); lg.text(0.055+0.16*j, 0.5, s, va='center', fontsize=6.5)
    lg.plot([0.53, 0.56], [0.5, 0.5], color=COL_REGION, lw=1); lg.text(0.565, 0.5, 'target region', va='center', fontsize=6.5)
    lg.plot([0.70, 0.73], [0.5, 0.5], color=COL_PAINT, lw=0.8); lg.text(0.735, 0.5, 'paint', va='center', fontsize=6.5)
    lg.plot([0.81, 0.84], [0.5, 0.5], color='0.45', lw=0.8, ls='--'); lg.text(0.845, 0.5, 'group (white)', va='center', fontsize=6.5)
    lg.set_xlim(0, 1); lg.set_ylim(0, 1)
    fo = os.path.join(outd, 'f_missed.png'); fig.savefig(fo, dpi=DPI); plt.close(fig); L('wrote', fo)
    mf = os.path.join(WR, 'work', 'm_errors.txt')
    L('writer/work/m_errors.txt ' + ('exists: compare by hand (see notes)' if os.path.exists(mf) else 'does not exist at the time of this run'))


# ------------------------------------------------------------------ figure 4: answer regions that found no target
def fig_false(opdir, runs, data, outd, L, op=None):
    op = op or load_operator(opdir); R = replay_all(op, runs, data)
    L('== f_false.png: answer regions that found no target (run %s); tile 15 mm about the centroid of the drawn region' % runs)
    L('colours: cyan + = members of the answered group (new body: its place), magenta = paint, green = target region')
    F = []
    for w, (I, rep) in R.items():
        for n in ('CC_recent', 'MLO_recent'):
            if n not in I: continue
            px = rep['px'][n]; z, tm, mc, nt, ans = errors(runs, data, w, n, px)
            for a in ans:
                if a['hit']: continue
                g = rep['out'][n][a['k']-1]; F.append((w, n, a, g, tm, mc))
    L(f'answer regions that found no target: {len(F)}')
    for part, chunk in enumerate((F[:8], F[8:]) if len(F) > 8 else (F,)):
        if not chunk: continue
        nc = 4; nr = int(math.ceil(len(chunk)/nc)); th = 4.0
        Ht = nr*(th+0.85); fig = plt.figure(figsize=(16*CM, Ht*CM), dpi=DPI)
        gs = fig.add_gridspec(nr, nc, left=0.005, right=0.995, top=1-0.1/Ht, bottom=0.85/Ht, wspace=0.03, hspace=0.85/th)
        for j, (w, n, a, g, tm, mc) in enumerate(chunk):
            I, rep = R[w]; px = rep['px'][n]; im = image(data, w, n); o = I[n]['o']
            rule = rule_of(g, n, rep); h = 7.5/px
            p, y0, x0 = patch(im, a['cy'], a['cx'], h); p = p.astype(float); y1 = y0+p.shape[0]; x1 = x0+p.shape[1]
            ax = fig.add_subplot(gs[j//nc, j % nc]); show(ax, p, y0, x0, *window(p, air(im)))
            contour(ax, mc[y0:y1, x0:x1], y0, x0, COL_PAINT, 0.45); contour(ax, tm[y0:y1, x0:x1], y0, x0, COL_REGION, 0.9)
            M = I[n]['pl']['c'][g['mem']] if rule == 'new body' else o[g['mem']][:, :2]
            ax.scatter(M[:, 1], M[:, 0], s=10, marker='+', c='#00e5ff', linewidths=0.7)
            ax.set_xlim(a['cx']-h-0.5, a['cx']+h+0.5); ax.set_ylim(a['cy']+h+0.5, a['cy']-h-0.5)
            scalebar(ax, px, 5, fs=5.5)
            ax.text(0.5, -0.02, f'{w} {n.split("_")[0]}  final {g["final"]:.2f}\n{rule}, k = {g["k"]}', transform=ax.transAxes, ha='center', va='top', fontsize=6.5)
            npaint = ndi.label(mc[y0:y1, x0:x1], structure=np.ones((3, 3)))[1]
            L(f'false {w} {n} region {a["k"]}: centroid ({a["cy"]:.0f}, {a["cx"]:.0f}) px, final {g["final"]:.3f}, score {g["score"]:.3f}, rule {rule}, k {g["k"]}, '
              f'members drawn {len(M)}, paint components in the tile {npaint}, target pixels in the tile {int(tm[y0:y1, x0:x1].sum())}'
              + (f', distance to the nearest target {a["dist_mm"]:.1f} mm' if 'dist_mm' in a else ', no target in the image'))
        fo = os.path.join(outd, f'f_false_{part+1}.png' if len(F) > 8 else 'f_false.png'); fig.savefig(fo, dpi=DPI); plt.close(fig); L('wrote', fo)


# ------------------------------------------------------------------ main
if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    opdir = a[0] if len(a) > 0 else os.path.join(WR, 'work', 'tmp_fb2', 'op')
    runs = a[1] if len(a) > 1 else os.path.join(WR, 'work', 'runs', 'final')
    data = a[2] if len(a) > 2 else os.path.join(ROOT, 'data')
    outd = a[3] if len(a) > 3 else os.path.join(WR, 'figs')
    only = sys.argv[sys.argv.index('--only')+1].split(',') if '--only' in sys.argv else ['newbody', 'views', 'missed', 'false']
    txt = sys.argv[sys.argv.index('--txt')+1] if '--txt' in sys.argv else OUT_TXT
    os.makedirs(outd, exist_ok=True); L = Log(txt); op = load_operator(os.path.abspath(opdir))
    L(f'fig_back2.py: operator {opdir}, runs {runs}, data {data}, figures {outd}')
    for name in only:
        globals()['fig_'+name](opdir, runs, data, outd, L, op=op)
