"""Figure helper FA2: four figures showing, on real training images, what steps of the front end of the operator compute.

    python3 -B writer/scripts/fig_front2.py [operator_dir] [runs_dir] [data_dir] [out_dir] [figs]
    defaults: writer/operator  writer/work/runs/final  data  writer/figs   figs = tail,body,objects,nopaint (comma list)

Writes <out_dir>/f_tail.png, f_body.png, f_objects.png, f_bodies_nopaint.png (200 dpi, 16 cm wide) and every number in
writer/work/fig_front2.txt (one section per figure; sections of figures not re-run are kept from writer/work/tmp_fa2/).

How. The operator's .py files are copied from <operator_dir> to writer/work/tmp_fa2/op/ and imported from there (numba's
cache then lives there, nothing is written in <operator_dir>). The front end is recomputed on the images needed with the
operator's own detect.grains(a, px) (unmodified), with body.bodies wrapped only to keep its first argument J (the octave-0
anamorphosed image of the pyramid crop; origin geo['off']); windows of J are cached in writer/work/tmp_fa2/front/. For every
recomputed image the script checks that particles.objects(grains, geo) equals the object table saved in <runs_dir>
(<runs_dir>/wNN/internals.pkl) and prints the check. The object tables, scores and body tables drawn are those of <runs_dir>
(column names from <runs_dir>/columns.json).

  f_tail      grains of the 76 prior images (detect.grains), octaves 0-1, lengths 8/15/30; scale b per image and cell by
              particles.tail_fit on all grains of the cell (as particles.score does); x = (T_L - T0)/b of the grains with
              T_L >= T0 that lie > 6 px from mc_mask, pooled; empirical survival vs exp(particles.ln_tail(x, cell)) and exp(-x).
              Last panel: recent images, fine objects (ib < 0) of <runs_dir> away from paint and outside target regions as in
              writer/scripts/m_tissue.py (its function `at` and its constant D_AWAY = 8 px are imported), mean count per image with
              S >= s against 6 exp(-s).
  f_body      the chain of a seed as body.first_pass builds it: body.chain, body.rings, body.sharpest called with the same
              arguments (amax_body = int(pi (BODY_MAX_MM/2/px)^2), amax_chain = int(1.5 amax_body)) on a window of J (the
              chain is checked not to reach the window border, so it equals the chain on the whole J). Body = the first
              body._cut(ov, (ra[j]+ra[j+1])//2) pixels of the chain (as body.select does); extent = the first Ae pixels of the
              unstopped chain (Ae from the body table; body.select phase 2 takes the extent as such a prefix). The no-body case:
              the seed of largest G* among the grains with W >= TB in the painted set (seed and G* from the grain table).
  f_objects   object tables of <runs_dir> on two target regions; extents of bodies as above.
  f_bodies_nopaint  every object with a body (ib >= 0) in the 16 images of w04, w06, w13, w29.
Deterministic (no randomness). At most 2 processes."""
import os, sys, json, pickle, math, glob, shutil, hashlib
for _v in ('NUMBA_NUM_THREADS', 'OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[_v] = '1'
sys.dont_write_bytecode = True
import numpy as np
from scipy import ndimage as ndi
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from matplotlib.lines import Line2D

HERE = os.path.dirname(os.path.abspath(__file__)); WRITER = os.path.dirname(HERE); ROOT = os.path.dirname(WRITER)
TMP = os.path.join(WRITER, 'work', 'tmp_fa2'); TXT = os.path.join(WRITER, 'work', 'fig_front2.txt')
NAMES = ('CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior')
L7 = math.log(7.0); XMAX = 20.0; DPI = 200; WCM = 16.0 / 2.54; MARGIN = 400
plt.rcParams.update({'font.family': 'sans-serif', 'font.size': 6.5, 'axes.linewidth': 0.5, 'xtick.major.width': 0.5,
                     'ytick.major.width': 0.5, 'xtick.major.size': 2, 'ytick.major.size': 2, 'lines.linewidth': 0.9,
                     'legend.fontsize': 5.5, 'legend.frameon': False, 'axes.labelsize': 6.5})
sys.path.insert(0, HERE)
from m_tissue import at as mt_at, D_AWAY as MT_D_AWAY          # "away from paint" as m_tissue.py defines it
from evaluate import image_errors


# ----------------------------------------------------------------------------------------------------------- operator
def setup_op(opdir):
    dst = os.path.join(TMP, 'op'); os.makedirs(dst, exist_ok=True)
    for f in sorted(glob.glob(os.path.join(opdir, '*.py'))):
        g = os.path.join(dst, os.path.basename(f))
        if not os.path.exists(g) or open(f, 'rb').read() != open(g, 'rb').read(): shutil.copyfile(f, g)
    if dst not in sys.path: sys.path.insert(0, dst)
    h = hashlib.md5(b''.join(open(f, 'rb').read() for f in sorted(glob.glob(os.path.join(dst, '*.py'))))).hexdigest()[:10]
    return dst, h


def _front_job(args):
    """detect.grains on one image; keep windows of J (octave 0) for the requested boxes (full-array coordinates)."""
    w, n, boxes, data, cachef, opd = args
    if opd not in sys.path: sys.path.insert(0, opd)
    import detect, body
    a = np.load(os.path.join(data, w, n+'.npy')); px = json.load(open(os.path.join(data, w, n+'.json')))['pixel_size_mm']
    cap = {}; orig = body.bodies

    def wrapped(*aa, **kw):
        r = orig(*aa, **kw); cap['J'] = aa[0]
        return r
    body.bodies = wrapped
    try:
        gr, geo = detect.grains(a, px)
    finally:
        body.bodies = orig
    wins = {}
    if 'J' in cap:
        J = cap['J']; oy, ox = geo['off']
        for b in boxes:
            y0, y1, x0, x1 = b
            jy0, jy1 = max(y0-oy, 0), min(y1-oy, J.shape[0]); jx0, jx1 = max(x0-ox, 0), min(x1-ox, J.shape[1])
            wins[b] = (np.ascontiguousarray(J[jy0:jy1, jx0:jx1]), (jy0+oy, jx0+ox), (jy0 == 0, jy1 == J.shape[0], jx0 == 0, jx1 == J.shape[1]))
    os.makedirs(os.path.dirname(cachef), exist_ok=True)
    pickle.dump(dict(gr=gr, geo=geo, px=px, wins=wins), open(cachef+'.tmp', 'wb')); os.replace(cachef+'.tmp', cachef)
    return w, n


def fronts(ctx, req):
    """req: list of (w, n, boxes). Returns {(w, n): dict(gr, geo, px, wins)} (computed with at most 2 processes, cached)."""
    todo = []; out = {}
    for w, n, boxes in req:
        f = os.path.join(TMP, 'front', ctx['oph'], f'{w}_{n}.pkl'); boxes = [tuple(int(v) for v in b) for b in boxes]
        if os.path.exists(f):
            d = pickle.load(open(f, 'rb'))
            if all(b in d['wins'] for b in boxes):
                out[(w, n)] = d; continue
            boxes = sorted(set(boxes) | set(d['wins']))
        todo.append((w, n, boxes, ctx['data'], f, ctx['opd']))
    if todo:
        print(f'front end on {len(todo)} images ...', flush=True)
        if len(todo) == 1:
            _front_job(todo[0])
        else:
            import multiprocessing as mp
            with mp.get_context('fork').Pool(2) as pool:
                for w, n in pool.imap_unordered(_front_job, todo): print('  done', w, n, flush=True)
        for t in todo: out[(t[0], t[1])] = pickle.load(open(t[4], 'rb'))
    return out


def check_objects(ctx, fr, w, n, P):
    """particles.objects(grains, geo) against the object table of the runs directory."""
    import particles
    o, S, ib = particles.objects(fr['gr'], fr['geo'])
    r = load_int(ctx, w)[n]
    ok = len(o) == len(r['o']) and (len(o) == 0 or (np.abs(o[:, :2]-r['o'][:, :2]).max() < 1e-6 and np.allclose(S, r['S'], atol=1e-9)
                                                      and (ib == r['ib']).all()))
    P(f'  check {w} {n}: objects of the recomputed grains == runs table: {ok} ({len(o)} vs {len(r["o"])} objects)')
    return ok


_INT = {}


def load_int(ctx, w):
    if w not in _INT: _INT[w] = pickle.load(open(os.path.join(ctx['runs'], w, 'internals.pkl'), 'rb'))
    return _INT[w]


def target(ctx, w, n):
    z = np.load(os.path.join(ctx['data'], w, n+'_target.npz')); return z['mc_mask'], z['region_mask']


def pxof(ctx, w, n): return json.load(open(os.path.join(ctx['data'], w, n+'.json')))['pixel_size_mm']


def women(ctx): return sorted(os.path.basename(d) for d in glob.glob(os.path.join(ctx['data'], 'w*')))


# ----------------------------------------------------------------------------------------------------------- drawing
def outline(ax, mask, y0, x0, up=8, **kw):
    """outline along the pixel edges of a boolean mask whose pixel [0, 0] is at full coordinates (y0, x0) (imshow extent in
    full coordinates): contour at 1/2 of the mask upsampled (nearest) by `up`, so the line lies within 1/(2 up) px of the edges."""
    mask = np.asarray(mask, bool)
    if not mask.any(): return
    ys, xs = np.nonzero(mask); a0, a1, b0, b1 = ys.min()-1, ys.max()+2, xs.min()-1, xs.max()+2
    m = np.pad(mask, 1)[a0+1:a1+1, b0+1:b1+1]
    u = np.kron(m.astype(np.float32), np.ones((up, up), np.float32))
    X = x0+b0-0.5+(np.arange(u.shape[1])+0.5)/up; Y = y0+a0-0.5+(np.arange(u.shape[0])+0.5)/up
    xl = ax.get_xlim(); yl = ax.get_ylim()
    ax.contour(X, Y, u, levels=[0.5], **kw)
    ax.set_xlim(xl); ax.set_ylim(yl)


def scalebar(ax, px, mm, x0, y1, frac=0.06, color='white', lw=1.5, fs=6, label=True):
    """bar of mm millimetres at the lower left of an image axis whose data coordinates are pixels."""
    xl = ax.get_xlim(); yl = ax.get_ylim(); W = abs(xl[1]-xl[0]); H = abs(yl[1]-yl[0])
    xa = min(xl)+frac*W; ya = max(yl)-frac*H
    ax.plot([xa, xa+mm/px], [ya, ya], color=color, lw=lw, solid_capstyle='butt')
    if label: ax.text(xa+mm/px/2, ya-0.03*H, f'{mm:g} mm', color=color, ha='center', va='bottom', fontsize=fs)


def show(ax, J, org, lo, hi):
    y0, x0 = org; h, w = J.shape
    ax.imshow(J, cmap='gray', vmin=lo, vmax=hi, interpolation='nearest', extent=(x0-0.5, x0+w-0.5, y0+h-0.5, y0-0.5))
    ax.set_xticks([]); ax.set_yticks([])


def letter(ax, s, color='black', inside=False):
    if inside: ax.text(0.03, 0.97, s, transform=ax.transAxes, ha='left', va='top', fontsize=7.5, fontweight='bold', color=color)
    else: ax.text(-0.02, 1.02, s, transform=ax.transAxes, ha='right', va='bottom', fontsize=7.5, fontweight='bold')


# ----------------------------------------------------------------------------------------------------------- chains
def chain_of(Jw, y, x, px):
    """the chain of a seed and its rings, as body.first_pass computes them (same sub-functions, same arguments)."""
    import body, detect
    amax_body = int(np.pi*(detect.BODY_MAX_MM/2/px)**2); amax_chain = int(1.5*amax_body)
    H, Wd = Jw.shape
    stamp = np.zeros((H, Wd), np.int32)
    oy = np.empty(amax_chain, np.int32); ox = np.empty(amax_chain, np.int32); ov = np.empty(amax_chain, np.float32); ol = np.empty(amax_chain, np.int32)
    hv = np.empty(8*amax_chain+64, np.float32); hi = np.empty(8*amax_chain+64, np.int64)
    ra = np.empty(600, np.int64); rt = np.empty(600, np.float32); rl = np.empty(600, np.int64); rg = np.empty(600, np.float32)
    m = body.chain(Jw, int(y), int(x), amax_chain, stamp, 1, oy, ox, ov, ol, hv, hi)
    mr = body.rings(ov, ol, m, ra, rt, rl, rg)
    j, ja, jb, g, h = body.sharpest(ra, rt, rg, mr, amax_body)
    eb = (oy[:m] <= 0) | (oy[:m] >= H-1) | (ox[:m] <= 0) | (ox[:m] >= Wd-1)
    border = bool(eb.any()); nexact = int(np.argmax(eb)) if border else m    # prefixes of up to nexact pixels equal those of the chain on the whole J
    return dict(oy=oy[:m].copy(), ox=ox[:m].copy(), ov=ov[:m].copy(), ol=ol[:m].copy(), m=m, ra=ra[:mr].copy(), rt=rt[:mr].copy(),
                rl=rl[:mr].copy(), rg=rg[:max(mr-1, 0)].copy(), j=j, ja=ja, jb=jb, G=g, h=h, amax_body=amax_body,
                amax_chain=amax_chain, border=border, nexact=nexact)


def prefix_mask(ch, a, shape):
    m = np.zeros(shape, bool); m[ch['oy'][:a], ch['ox'][:a]] = True; return m


def cut(ch, a):
    import body
    return int(body._cut(ch['ov'], int(a)))


# ======================================================================================================== figure 1
def fig_tail(opdir, runs, data, outdir, P=print):
    ctx = context(opdir, runs, data)
    import detect, particles
    C = detect.C; TL = particles.TL; T0 = particles.T0
    pri = [(w, n) for w in women(ctx) for n in ('CC_prior', 'MLO_prior') if os.path.exists(os.path.join(data, w, n+'.npy'))]
    fr = fronts(ctx, [(w, n, []) for w, n in pri])
    P(f'f_tail: {len(pri)} prior images; grains away from paint = > 6 px from mc_mask (distance transform at the rounded grain place)')
    X = {(k, j): [] for k in (0, 1) for j in range(3)}; XB = {c: [] for c in X}; nchk = 0
    for w, n in pri:
        f = fr[(w, n)]; gr = f['gr']; paint, _ = target(ctx, w, n)
        nchk += check_objects(ctx, f, w, n, lambda s: None)
        dist = ndi.distance_transform_edt(~paint) if paint.any() else np.full(paint.shape, np.inf)
        yy = np.clip(np.rint(gr[:, 0]).astype(int), 0, paint.shape[0]-1); xx = np.clip(np.rint(gr[:, 1]).astype(int), 0, paint.shape[1]-1)
        away = dist[yy, xx] > 6.0; free = gr[:, C['body']] == 0
        for k in (0, 1):
            ok = gr[:, C['oct']] == k
            for j, L in enumerate(TL):
                v = gr[ok, C[L]]; N, b = particles.tail_fit(v, (k, j))
                s = (v >= T0) & away[ok]
                X[(k, j)].append((v[s]-T0)/b); XB[(k, j)].append((v[s & free[ok]]-T0)/b)
    P(f'  objects of recomputed grains == runs table in {nchk} of {len(pri)} prior images')
    X = {c: np.sort(np.concatenate(v)) for c, v in X.items()}; XB = {c: np.sort(np.concatenate(v)) for c, v in XB.items()}
    xg = np.linspace(0, 25, 25001)
    P('  per cell: n grains (T_L >= T0, away); at the model tail levels q = 1/7, 1/50, 1/400: x_q (ln_tail(x_q) = ln q), '
      'empirical share >= x_q, ratio empirical/model, ratio empirical/exp(-x_q), n grains beyond')
    P('  [first line: all grains away from paint; second line (nb): away and not held by a body, the set G_SHAPE was fitted on]')
    LV = (7, 50, 400); summ = {}
    for c in X:
        lt = particles.ln_tail(xg, c)
        for tag, Z in (('all', X[c]), ('nb ', XB[c])):
            nt = len(Z); parts = []
            for q in LV:
                xq = float(xg[np.argmax(lt <= -math.log(q))]); nb_ = int(nt-np.searchsorted(Z, xq, 'left')); e = nb_/nt
                parts.append(f'q=1/{q}: x={xq:5.2f} emp={e:.5f} emp/model={e*q:5.2f} emp/exp={e/math.exp(-xq):6.2f} n={nb_:5d}')
                if tag == 'all': summ[(c, q)] = (xq, e*q, nb_)
            P(f'  oct {c[0]} L={TL[c[1]][1:]:>2s} {tag} n={nt:6d}  ' + ' | '.join(parts))
    # last panel: fine objects of recent images away from paint (m_tissue.py), outside target regions
    sg = np.round(np.arange(-3, 8.0001, 0.05), 3); cnt = []; ws = []
    for w in women(ctx):
        I = load_int(ctx, w)
        for n in ('CC_recent', 'MLO_recent'):
            if n not in I: continue
            r = I[n]; o, S, ib = r['o'], r['S'], r['ib']; paint, reg = target(ctx, w, n)
            dist = ndi.distance_transform_edt(~paint) if paint.any() else np.full(paint.shape, np.inf)
            d, yy, xx = mt_at(dist, o[:, 0], o[:, 1]) if len(o) else (np.zeros(0), np.zeros(0, int), np.zeros(0, int))
            sel = (ib < 0) & (d > MT_D_AWAY) & ~reg[yy, xx]
            cnt.append([(S[sel] >= s).sum() for s in sg]); ws.append(w)
    cnt = np.array(cnt, float); mean = cnt.mean(0); se = cnt.std(0, ddof=1)/math.sqrt(len(cnt))
    P(f'  last panel: {len(cnt)} recent images; fine objects (ib<0) > {MT_D_AWAY:g} px from paint (m_tissue.py) and outside region_mask')
    for s in (-3, -1.5, 0, 1, L7, 3, 4, 5, 6, 8):
        i = int(np.argmin(np.abs(sg-s)))
        P(f'    s={sg[i]:5.2f}: mean count per image {mean[i]:7.3f} +- {se[i]:.3f} (s.e.), bound 6exp(-s) = {6*math.exp(-sg[i]):7.3f}, ratio {mean[i]/(6*math.exp(-sg[i])):.3f}')
    above = sg[mean > 6*np.exp(-sg)]
    P(f'    s values on the grid (step 0.05) where the mean exceeds the bound: ' + (f'{above.min():.2f}..{above.max():.2f} ({len(above)} values)' if len(above) else 'none'))
    # ---- figure
    fig = plt.figure(figsize=(WCM, 3.6))
    gs = fig.add_gridspec(2, 3, height_ratios=[2.1, 1], width_ratios=[1, 1, 1.05], hspace=0.08, wspace=0.42,
                          left=0.075, right=0.985, top=0.95, bottom=0.11)
    cols = ('tab:blue', 'tab:orange', 'tab:green')
    for k in (0, 1):
        a1 = fig.add_subplot(gs[0, k]); a2 = fig.add_subplot(gs[1, k], sharex=a1)
        xmax = 0
        for j in range(3):
            Z = X[(k, j)]; nt = len(Z)
            sv = 1.0-np.arange(nt)/nt                              # share >= Z[i]
            a1.step(Z, sv, where='post', color=cols[j], lw=0.9)
            xm = Z[-1]; xmax = max(xmax, xm)
            xx = np.linspace(0, xm, 600)
            a1.plot(xx, np.exp(particles.ln_tail(xx, (k, j))), color=cols[j], ls='--', lw=0.8)
            nb_ = nt-np.searchsorted(Z, xx, 'left'); ok = nb_ >= 10
            a2.plot(xx[ok], (nb_[ok]/nt)/np.exp(particles.ln_tail(xx[ok], (k, j))), color=cols[j], lw=0.8)
            Zb = XB[(k, j)]; nbb = len(Zb)-np.searchsorted(Zb, xx, 'left'); okb = nbb >= 10
            a2.plot(xx[okb], (nbb[okb]/len(Zb))/np.exp(particles.ln_tail(xx[okb], (k, j))), color=cols[j], lw=0.9, ls=(0, (1, 1)))
            P(f'  plot oct {k} L={TL[j][1:]}: largest x {xm:.2f}; grains with x > {XMAX:g} (beyond the plotted range): {int((Z > XMAX).sum())}')
            for q, mk in zip(LV, ('o', 's', '^')):
                xq, rr, nn = summ[((k, j), q)]
                if nn >= 1: a2.plot([xq], [rr], marker=mk, ms=2.5, color=cols[j], ls='none')
        xx = np.linspace(0, xmax, 300)
        a1.plot(xx, np.exp(-xx), color='black', ls=':', lw=0.9)
        a1.set_yscale('log'); a1.set_ylim(max(0.3/max(len(X[(k, j)]) for j in range(3)), 1e-6), 1.5); a1.set_xlim(0, XMAX)
        plt.setp(a1.get_xticklabels(), visible=False)
        a1.set_ylabel('share of grains with excess $\\geq x$' if k == 0 else '')
        a1.text(0.5, 0.97, f'octave {k}', transform=a1.transAxes, ha='center', va='top', fontsize=6.5)
        a2.axhline(1, color='0.4', lw=0.5); a2.set_yscale('log'); a2.set_ylim(0.5, 300)
        a2.set_xlabel('normalised excess $x = (T_L - T_0)/b$'); a2.set_ylabel('empirical / model' if k == 0 else '')
        letter(a1, '(a)' if k == 0 else '(b)')
        if k == 0:
            h = [Line2D([], [], color=cols[j], lw=0.9, label=f'L = {TL[j][1:]} px') for j in range(3)]
            h += [Line2D([], [], color='0.3', lw=0.9, label='empirical (pooled priors)'),
                  Line2D([], [], color='0.3', ls='--', lw=0.8, label='operator tail $G$'),
                  Line2D([], [], color='black', ls=':', lw=0.9, label='$e^{-x}$')]
            a1.legend(handles=h, loc='lower left', handlelength=1.8, fontsize=5, labelspacing=0.2, borderaxespad=0.2)
        else:
            h = [Line2D([], [], color='0.3', lw=0.8, label='ratio: away from paint'),
                 Line2D([], [], color='0.3', lw=0.9, ls=(0, (1, 1)), label='ratio: away, not in a body')]
            h += [Line2D([], [], color='0.3', marker=mk, ms=2.5, ls='none', label=f'model level 1/{q}') for q, mk in zip(LV, ('o', 's', '^'))]
            a2.legend(handles=h, loc='upper left', handlelength=2.0, fontsize=4.8, labelspacing=0.15, borderaxespad=0.2)
    a3 = fig.add_subplot(gs[:, 2])
    a3.fill_between(sg, np.maximum(mean-se, 1e-4), mean+se, color='tab:purple', alpha=0.25, lw=0)
    a3.plot(sg, mean, color='tab:purple', lw=1.0, label='measured, mean per image')
    a3.plot(sg, 6*np.exp(-sg), color='black', ls='--', lw=0.9, label='bound $6\\,e^{-s}$')
    a3.axvline(L7, color='0.5', lw=0.5, ls=':'); a3.text(L7+0.1, 30, 'ln 7', fontsize=5.5, color='0.4')
    a3.set_yscale('log'); a3.set_xlim(-3, 8); a3.set_ylim(5e-3, 200)
    a3.set_xlabel('score threshold $s$'); a3.set_ylabel('fine objects with $S \\geq s$ per image')
    a3.legend(loc='upper right'); letter(a3, '(c)')
    f = os.path.join(outdir, 'f_tail.png'); fig.savefig(f, dpi=DPI); plt.close(fig); P(f'  wrote {f}')


# ======================================================================================================== figure 2
def pick_body_case(ctx, P):
    """painted calcification inside a target region, equivalent diameter 0.5-1 mm, holding the seed of a main body."""
    cands = []
    for w in women(ctx):
        I = load_int(ctx, w); B = ctx['B']
        for n in ('CC_recent', 'MLO_recent'):
            if n not in I: continue
            paint, reg = target(ctx, w, n)
            if not reg.any() or not paint.any(): continue
            px = I['px'][n]; r = I[n]; T = r['geo']['bodies']; lm, km = ndi.label(paint, structure=np.ones((3, 3)))
            area = np.bincount(lm.ravel()); inr = np.bincount(lm.ravel(), weights=reg.ravel())
            for i in np.nonzero(r['ib'] >= 0)[0]:
                t = T[r['ib'][i]]; c = lm[int(t[B['sy']]), int(t[B['sx']])]
                if c == 0: continue
                d = 2*math.sqrt(area[c]/math.pi)*px
                if not (0.5 <= d <= 1.0) or inr[c] < 0.5*area[c]: continue
                nseed = sum(lm[int(T[q, B['sy']]), int(T[q, B['sx']])] == c for q in r['ib'][r['ib'] >= 0])
                cands.append(dict(w=w, n=n, c=int(c), Ap=int(area[c]), d=d, i=int(i), Af=t[B['Af']], Aef=t[B['Aef']], SG=t[B['S']], S=r['S'][i], nseed=int(nseed),
                                  sy=int(t[B['sy']]), sx=int(t[B['sx']]), px=px, ib=int(r['ib'][i])))
    good = [c for c in cands if 0.7 <= c['Aef']/c['Ap'] <= 1.4 and c['nseed'] == 1]
    med = np.median([c['SG'] for c in good])
    ch = sorted(good, key=lambda c: (abs(c['SG']-med), c['w'], c['n']))[0]
    P(f'  candidates (painted, eq. diameter 0.5-1 mm, >= half in a target region, holding a main body seed): {len(cands)}; '
      f'with one main body in the component and filled extent area / painted area in [0.7, 1.4]: {len(good)}; median S_G of these {med:.2f}; chosen: the one with S_G closest to it')
    return ch


def fig_body(opdir, runs, data, outdir, P=print):
    ctx = context(opdir, runs, data)
    import detect, particles, body
    B = ctx['B']; C = detect.C
    P('f_body:')
    c1 = pick_body_case(ctx, P)
    w2, n2, py2, px2_ = 'w35', 'MLO_prior', 3483, 3043          # h_body_loss.md case (lab operator); rechecked below
    paint2, _ = target(ctx, w2, n2); lm2, _ = ndi.label(paint2, structure=np.ones((3, 3))); comp2 = lm2 == lm2[py2, px2_]
    box1 = (c1['sy']-MARGIN, c1['sy']+MARGIN+1, c1['sx']-MARGIN, c1['sx']+MARGIN+1)
    box2 = (py2-MARGIN, py2+MARGIN+1, px2_-MARGIN, px2_+MARGIN+1)
    fr = fronts(ctx, [(c1['w'], c1['n'], [box1]), (w2, n2, [box2])])
    rows = []
    # case 1
    f1 = fr[(c1['w'], c1['n'])]; check_objects(ctx, f1, c1['w'], c1['n'], P)
    Jw, org, _ = f1['wins'][box1]; px = f1['px']; T = load_int(ctx, c1['w'])[c1['n']]['geo']['bodies']; t = T[c1['ib']]
    N, b, gmin = f1['geo']['gfit']
    ch = chain_of(Jw, c1['sy']-org[0], c1['sx']-org[1], px)
    a_body = cut(ch, (ch['ra'][ch['j']]+ch['ra'][ch['j']+1])//2); Ae = int(t[B['Ae']])
    P(f'  (a-c) {c1["w"]} {c1["n"]} painted component {c1["c"]}: {c1["Ap"]} px = {c1["Ap"]*px*px:.3f} mm2, eq. diameter {c1["d"]:.2f} mm; '
      f'main body row {c1["ib"]}, seed (y, x) = ({c1["sy"]}, {c1["sx"]})')
    P(f'      object S = {c1["S"]:.3f}; body table: G* = {t[B["G"]]:.3f}, S_G = {t[B["S"]]:.3f}, h = {t[B["h"]]:.2f}, A = {int(t[B["A"]])} px, '
      f'Af = {int(t[B["Af"]])} px = {t[B["Af"]]*px*px:.3f} mm2, extent Ae = {Ae} px (filled {int(t[B["Aef"]])} px = {t[B["Aef"]]*px*px:.3f} mm2)')
    P(f'      image null (geo gfit): N = {N}, b = {b:.4f}, threshold gmin = G0 + b ln N = {gmin:.3f} (G0 = {body.G0})')
    P(f'      recomputed chain: {ch["m"]} px (cap {ch["amax_chain"]}, body cap {ch["amax_body"]}), {len(ch["ra"])} ring borders, touches window border: {ch["border"]}; '
      f'G* = {ch["G"]:.3f} at ring {ch["j"]} (areas {ch["ra"][ch["j"]]}-{ch["ra"][ch["j"]+1]} px, levels {ch["rt"][ch["j"]]:.2f}-{ch["rt"][ch["j"]+1]:.2f}), '
      f'h = {ch["h"]:.2f}; body set = first {a_body} px (table A = {int(t[B["A"]])}); _cut(ov, Ae) = {cut(ch, Ae)} (Ae = {Ae}); '
      f'S_G recomputed = {(ch["G"]-body.G0)/b-math.log(N):.3f}')
    rows.append(dict(J=Jw, org=org, ch=ch, a_body=a_body, Ae=Ae, gmin=gmin, G0=body.G0, px=px, seed=(c1['sy'], c1['sx']),
                     paint=target(ctx, c1['w'], c1['n'])[0], tag=f'{c1["w"]} {c1["n"]}'))
    # case 2
    f2 = fr[(w2, n2)]; check_objects(ctx, f2, w2, n2, P); gr = f2['gr']
    yy = np.clip(np.rint(gr[:, 0]).astype(int), 0, comp2.shape[0]-1); xx = np.clip(np.rint(gr[:, 1]).astype(int), 0, comp2.shape[1]-1)
    s = np.nonzero(comp2[yy, xx] & (gr[:, C['W']] >= detect.TB))[0]
    N2, b2, gmin2 = f2['geo']['gfit']
    P(f'  (d-f) {w2} {n2}, painted component at ({py2}, {px2_}): {int(comp2.sum())} px = {comp2.sum()*f2["px"]**2:.3f} mm2; '
      f'grains with W >= TB in it: {len(s)} (oct {gr[s, C["oct"]].astype(int).tolist()}, W {np.round(gr[s, C["W"]], 2).tolist()}), '
      f'G* of their seeds {np.round(gr[s, C["G"]], 3).tolist()}, held by a body: {int((gr[s, C["body"]] > 0).sum())}')
    i = s[np.argmax(gr[s, C['G']])]; sy2, sx2 = int(gr[i, C['sy']]), int(gr[i, C['sx']])
    Jw2, org2, _ = f2['wins'][box2]
    ch2 = chain_of(Jw2, sy2-org2[0], sx2-org2[1], f2['px'])
    r2 = load_int(ctx, w2)[n2]; dd = np.hypot(r2['o'][:, 0]-py2, r2['o'][:, 1]-px2_) if len(r2['o']) else np.zeros(0)
    a2 = cut(ch2, (ch2['ra'][ch2['j']]+ch2['ra'][ch2['j']+1])//2)
    P(f'      best seed ({sy2}, {sx2}); image null: N = {N2}, b = {b2:.4f}, gmin = {gmin2:.3f}; recomputed chain {ch2["m"]} px, touches window border: {ch2["border"]}; '
      f'G* = {ch2["G"]:.3f} (grain table {gr[i, C["G"]]:.3f}) at ring {ch2["j"]} (areas {ch2["ra"][ch2["j"]]}-{ch2["ra"][ch2["j"]+1]} px), h = {ch2["h"]:.2f}, '
      f'S_G = {(ch2["G"]-body.G0)/b2-math.log(N2):.3f}; set at the sharpest ring {a2} px = {a2*f2["px"]**2:.3f} mm2, '
      f'share of the painted set in it {prefix_mask(ch2, a2, Jw2.shape)[comp2[org2[0]:org2[0]+Jw2.shape[0], org2[1]:org2[1]+Jw2.shape[1]]].mean():.2f}; '
      f'objects of the runs table within 20 px of the place: {int((dd <= 20).sum())}')
    rows.append(dict(J=Jw2, org=org2, ch=ch2, a_body=a2, Ae=None, gmin=gmin2, G0=body.G0, px=f2['px'], seed=(sy2, sx2), paint=paint2,
                     tag=f'{w2} {n2}'))
    # ---- figure
    fig, axs = plt.subplots(2, 3, figsize=(WCM, 4.3), gridspec_kw=dict(width_ratios=[1, 1, 1.45], wspace=0.12, hspace=0.16,
                                                                        left=0.02, right=0.925, top=0.965, bottom=0.21))
    half = int(round(2.0/rows[0]['px'])); cm = plt.get_cmap('autumn')
    for k, R in enumerate(rows):
        ch = R['ch']; J = R['J']; org = R['org']; sy, sx = R['seed']; px = R['px']
        y0, x0 = sy-half, sx-half; sl = (slice(y0-org[0], y0-org[0]+2*half+1), slice(x0-org[1], x0-org[1]+2*half+1))
        Jv = J[sl]; lo, hi = np.percentile(Jv, [0.5, 99.5])
        pm = R['paint'][y0:y0+2*half+1, x0:x0+2*half+1]
        a, bb = axs[k, 0], axs[k, 1]
        show(a, Jv, (y0, x0), lo, hi); outline(a, pm, y0, x0, colors='#00ff00', linewidths=0.6)
        a.plot([sx], [sy], marker='+', color='red', ms=5, mew=0.8); scalebar(a, px, 1.0, 0, 0)
        show(bb, Jv, (y0, x0), lo, hi)
        nin = int((ch['ra'] <= ch['amax_body']).sum())
        ua = sorted({cut(ch, ch['ra'][j]) for j in range(1, nin)} - {1})     # distinct whole components (level sets) at the ring borders
        step = max(1, int(math.ceil(len(ua)/9))); aa_ = ua[step-1::step]
        for q, aa in enumerate(aa_):
            outline(bb, prefix_mask(ch, aa, J.shape)[sl], y0, x0, colors=[cm(q/max(len(aa_)-1, 1))], linewidths=0.5)
        outline(bb, prefix_mask(ch, R['a_body'], J.shape)[sl], y0, x0, colors='#00e5ff', linewidths=1.7)
        if R['Ae']: outline(bb, prefix_mask(ch, R['Ae'], J.shape)[sl], y0, x0, colors='#3050ff', linewidths=1.7, linestyles=[(0, (3, 1.6))])
        P(f'      panel {"be"[k]}: {len(ua)} distinct level sets (whole components, body._cut) at the {nin} ring borders inside the body cap; drawn every {step}: '
          f'areas {aa_} px (levels {[round(float(ch["ov"][q-1]), 1) for q in aa_]}); display window of J: {lo:.1f}..{hi:.1f} (0.5 and 99.5 percentiles of the 4 mm window)')
        c = axs[k, 2]
        c.plot(ch['ov'], np.arange(1, ch['m']+1), color='0.2', lw=0.9)
        c.set_yscale('log'); c.set_ylabel('area $A$ of the set (px)'); c.invert_xaxis()
        c.axvline(ch['ov'][R['a_body']-1], color='#00b8d4', lw=1.1)
        if R['Ae']: c.axvline(ch['ov'][R['Ae']-1], color='#3050ff', lw=1.1, ls=(0, (3, 1.6)))
        c2 = c.twinx()
        nr = len(ch['rg']); inside = ch['ra'][1:nr+1] <= ch['amax_body']; tm = 0.5*(ch['rt'][:nr]+ch['rt'][1:nr+1])
        c2.plot(tm[inside], ch['rg'][inside], color='tab:red', lw=0.8, marker='.', ms=2)
        if (~inside).any(): c2.plot(tm[~inside], ch['rg'][~inside], color='tab:red', lw=0.5, alpha=0.4)
        c2.plot([tm[ch['j']]], [ch['G']], marker='*', color='tab:red', ms=7, mec='black', mew=0.4, ls='none')
        c2.axhline(R['gmin'], color='tab:red', ls='--', lw=0.8); c2.axhline(R['G0'], color='tab:red', ls=':', lw=0.7)
        c2.set_ylabel('sharpness $G$ of the ring', color='tab:red'); c2.tick_params(axis='y', colors='tab:red')
        c2.set_ylim(0, max(ch['G'], R['gmin'])*1.2)
        c.set_xlabel('level $t$ of $J$ (noise units)' if k == 1 else '')
        letter(a, '(a)' if k == 0 else '(d)', color='white', inside=True); letter(bb, '(b)' if k == 0 else '(e)', color='white', inside=True)
        letter(c, '(c)' if k == 0 else '(f)')
        c.text(0.03, 0.97, R['tag'], transform=c.transAxes, ha='left', va='top', fontsize=5.5)
    h = [Line2D([], [], color='#00ff00', lw=0.8, label='paint (mc_mask)'), Line2D([], [], color='red', marker='+', ls='none', ms=5, label='seed'),
         Line2D([], [], color=cm(0.5), lw=0.8, label='level sets of the chain'),
         Line2D([], [], color='#00e5ff', lw=1.7, label='set at the sharpest ring (body if $G^* \\geq$ threshold)'),
         Line2D([], [], color='#3050ff', lw=1.7, ls=(0, (3, 1.6)), label='extent of the body'),
         Line2D([], [], color='0.2', lw=0.9, label='area $A$ against level $t$'),
         Line2D([], [], color='tab:red', lw=0.8, marker='.', ms=2, label='sharpness $G$ of each ring'),
         Line2D([], [], color='tab:red', marker='*', ms=6, mec='black', mew=0.4, ls='none', label='$G^*$ (max. inside the body cap)'),
         Line2D([], [], color='tab:red', ls='--', lw=0.8, label='threshold $G_0 + b \\ln N$ ($S_G = 0$)'),
         Line2D([], [], color='tab:red', ls=':', lw=0.7, label='$G_0 = 3$')]
    fig.legend(handles=h, loc='lower center', ncol=3, fontsize=5.6, handlelength=2.4, columnspacing=1.0, bbox_to_anchor=(0.5, 0.0))
    f = os.path.join(outdir, 'f_body.png'); fig.savefig(f, dpi=DPI); plt.close(fig); P(f'  wrote {f}')


# ======================================================================================================== figure 3
def fig_objects(opdir, runs, data, outdir, P=print):
    ctx = context(opdir, runs, data)
    B = ctx['B']; P('f_objects:')
    # target regions found / missed by the run (evaluate.image_errors), strokes per region
    found = []; missed = []; dens = {}
    for w in women(ctx):
        for n in ('CC_recent', 'MLO_recent'):
            paint, reg = target(ctx, w, n)
            if not reg.any(): continue
            z = np.load(os.path.join(runs, w, n+'.npz')); px = pxof(ctx, w, n)
            nt, miss, fa, ans = image_errors(z['region_labels'], z['region_scores'], float(z['region_threshold']), reg, px)
            hit = {a['hit'] for a in ans if a['hit']}
            tl, _ = ndi.label(reg, structure=np.ones((3, 3))); lm, _ = ndi.label(paint, structure=np.ones((3, 3)))
            for t in range(1, nt+1):
                ns = len(set(np.unique(lm[tl == t])) - {0})
                ys, xs = np.nonzero(tl == t); dens[(w, n, t)] = ns/((np.ptp(ys)+1)*(np.ptp(xs)+1)*px*px)
                (found if t in hit else missed).append((ns, w, n, t))
    found.sort(key=lambda r: (-r[0], r[1], r[2])); missed.sort()
    P(f'  target regions found by the run: {len(found)}, missed: {len(missed)} {[(m[1], m[2], m[0]) for m in missed]} (strokes = painted 8-components meeting the region)')
    big = [r for r in found if r[0] >= 20]
    dense = max(big, key=lambda r: (dens[r[1:]], r[1], r[2]))
    P(f'  dense cluster: among the found regions with >= 20 strokes ({[(r[1], r[2], r[3], r[0], round(float(dens[r[1:]])*100, 2)) for r in big]}: '
      f'woman, image, target, strokes, strokes per cm2 of the bbox), the one with most strokes per bbox area')
    sel = [m for m in missed if (m[1], m[2]) == ('w11', 'MLO_recent')] or [m for m in missed if (m[1], m[2]) == ('w03', 'MLO_recent')]
    few = sel[0] if sel else (0, 'w11', 'MLO_recent', 1)
    if not sel: P('  NOTE: neither w11 MLO_recent nor w03 MLO_recent is missed in this run; w11 MLO_recent shown')
    cases = []
    for ns, w, n, t in (dense, few):
        paint, reg = target(ctx, w, n); px = pxof(ctx, w, n); tl, _ = ndi.label(reg, structure=np.ones((3, 3)))
        ys, xs = np.nonzero(tl == t); m2 = int(round(2.0/px))
        win = (ys.min()-m2, ys.max()+m2+1, xs.min()-m2, xs.max()+m2+1)
        win = (max(win[0], 0), min(win[1], reg.shape[0]), max(win[2], 0), min(win[3], reg.shape[1]))
        cases.append(dict(w=w, n=n, t=t, win=win, px=px, box=(win[0]-MARGIN, win[1]+MARGIN, win[2]-MARGIN, win[3]+MARGIN),
                          found=(ns, w, n, t) in found))
    fr = fronts(ctx, [(c['w'], c['n'], [c['box']]) for c in cases])
    from scipy.spatial import cKDTree
    fig, axs = plt.subplots(1, 2, figsize=(WCM, WCM*0.47), gridspec_kw=dict(wspace=0.04, left=0.01, right=0.99, top=0.97, bottom=0.10))
    CL = [('S $\\geq$ ln 7', '#ff2020'), ('0 $\\leq$ S < ln 7', '#ffe000'), ('$-3 \\leq$ S < 0', '#00e5ff')]
    for k, c in enumerate(cases):
        w, n, px = c['w'], c['n'], c['px']; f = fr[(w, n)]; check_objects(ctx, f, w, n, P)
        paint, reg = target(ctx, w, n); I = load_int(ctx, w)[n]; o, S, ib, T = I['o'], I['S'], I['ib'], I['geo']['bodies']
        Jw, org, _ = f['wins'][c['box']]; y0, y1, x0, x1 = c['win']
        sl = (slice(y0-org[0], y1-org[0]), slice(x0-org[1], x1-org[1])); Jv = Jw[sl]
        lo, hi = np.percentile(Jv, [0.5, 99.8])
        a = axs[k]; show(a, Jv, (y0, x0), lo, hi)
        pw = paint[y0:y1, x0:x1]; rw = reg[y0:y1, x0:x1]
        outline(a, pw, y0, x0, colors='#00ff00', linewidths=0.4)
        outline(a, rw, y0, x0, colors='white', linewidths=0.5, linestyles=[(0, (3, 2))])
        inw = (o[:, 0] >= y0-0.5) & (o[:, 0] < y1-0.5) & (o[:, 1] >= x0-0.5) & (o[:, 1] < x1-0.5)
        dist = ndi.distance_transform_edt(~paint) if paint.any() else np.full(paint.shape, np.inf)
        dobj = mt_at(dist, o[:, 0], o[:, 1])[0]
        cls = np.where(S >= L7, 0, np.where(S >= 0, 1, np.where(S >= -3, 2, 3)))
        nbody = 0; nbchk = 0
        for i in np.nonzero(inw & (cls < 3))[0]:
            col = CL[cls[i]][1]
            if ib[i] >= 0:
                t = T[ib[i]]; ch = chain_of(Jw, int(t[B['sy']])-org[0], int(t[B['sx']])-org[1], px); Ae = int(t[B['Ae']])
                nbchk += (cut(ch, Ae) == Ae) and Ae <= ch['nexact']; nbody += 1
                outline(a, prefix_mask(ch, Ae, Jw.shape)[sl], y0, x0, colors=col, linewidths=1.0)
                a.plot([o[i, 1]], [o[i, 0]], marker='s', mfc='none', mec=col, ms=5.5, mew=0.7, ls='none')
            else:
                a.plot([o[i, 1]], [o[i, 0]], marker='o', mfc='none', mec=col, ms=4.2, mew=0.8, ls='none')
        scalebar(a, px, 2.0, 0, 0)
        letter(a, '(a)' if k == 0 else '(b)', color='white', inside=True)
        a.text(0.97, 0.97, f'{w} {n}', transform=a.transAxes, ha='right', va='top', color='white', fontsize=6)
        # counts
        lm, ns = ndi.label(pw, structure=np.ones((3, 3)))
        lmr, _ = ndi.label(paint, structure=np.ones((3, 3))); tl, _ = ndi.label(reg, structure=np.ones((3, 3)))
        ids = set(np.unique(lmr[y0:y1, x0:x1])) - {0}; idr = set(np.unique(lmr[tl == c['t']])) - {0}
        def with_obj(mask_obj):
            if not mask_obj.any(): return 0, 0
            tree = cKDTree(o[mask_obj, :2]); hw = hr = 0
            for s in ids:
                pts = np.column_stack(np.nonzero(lmr == s))
                hitp = any(len(l) for l in tree.query_ball_point(pts, 6.0))
                hw += hitp; hr += hitp and (s in idr)
            return hw, hr
        P(f'  ({"ab"[k]}) {w} {n} target {c["t"]} ({"found" if c["found"] else "missed"} by the run), window rows {y0}..{y1-1}, cols {x0}..{x1-1} '
          f'({(y1-y0)*px:.1f} x {(x1-x0)*px:.1f} mm; region bbox + 2 mm), px = {px}')
        P(f'      strokes (painted 8-components) meeting the window: {len(ids)}, meeting the target region: {len(idr)}')
        for nm, mo in (('any object', inw | True), ('object S >= -3', S >= -3), ('object S >= ln 7', S >= L7)):
            hw, hr = with_obj(mo)
            P(f'      strokes with an {nm} at <= 6 px: {hw} of {len(ids)} (window), {hr} of {len(idr)} (region)')
        for q, (nm, _) in enumerate(CL):
            m = inw & (cls == q)
            P(f'      objects {nm.replace("$", "").replace(chr(92)+"leq", "<=").replace(chr(92)+"geq", ">=")}: {int(m.sum())} in the window, at paint (<= 6 px) {int((m & (dobj <= 6)).sum())}, '
              f'away {int((m & (dobj > 6)).sum())}; of them with a body {int((m & (ib >= 0)).sum())}')
        P(f'      objects with S < -3 in the window (not drawn): {int((inw & (cls == 3)).sum())}; bodies drawn {nbody}, extent prefix check ok {nbchk}')
    h = [Line2D([], [], color=col, marker='o', mfc='none', ms=4, ls='none', label=nm) for nm, col in CL]
    h += [Line2D([], [], color='0.3', marker='o', mfc='none', ms=4, ls='none', label='fine object'),
          Line2D([], [], color='0.3', marker='s', mfc='none', ms=5, ls='none', label='body (square + extent)')]
    h += [Line2D([], [], color='#00ff00', lw=0.8, label='paint (mc_mask)'), Line2D([], [], color='0.4', lw=0.8, ls=(0, (3, 2)), label='target region')]
    fig.legend(handles=h, loc='lower center', ncol=7, fontsize=5.8, handletextpad=0.3, columnspacing=0.9)
    f = os.path.join(outdir, 'f_objects.png'); fig.savefig(f, dpi=DPI); plt.close(fig); P(f'  wrote {f}')


# ======================================================================================================== figure 4
def fig_bodies_nopaint(opdir, runs, data, outdir, P=print):
    ctx = context(opdir, runs, data)
    B = ctx['B']; P('f_bodies_nopaint:')
    W4 = ('w04', 'w06', 'w13', 'w29'); items = []
    for w in W4:
        I = load_int(ctx, w)
        for n in NAMES:
            paint, reg = target(ctx, w, n)
            P(f'  {w} {n}: mc_mask painted pixels {int(paint.sum())}, region_mask pixels {int(reg.sum())}')
            if n not in I: continue
            r = I[n]; T = r['geo']['bodies']; px = I['px'][n]
            for i in np.nonzero(r['ib'] >= 0)[0]:
                t = T[r['ib'][i]]; sg = T[T[:, B['main']] == t[B['id']], B['S']].max()
                cy = int(round((t[B['ey0']]+t[B['ey1']])/2)); cx = int(round((t[B['ex0']]+t[B['ex1']])/2))
                items.append(dict(w=w, n=n, i=int(i), S=float(r['S'][i]), SG=float(sg), A=float(t[B['Aef']]*px*px), Ab=float(t[B['Af']]*px*px), G=float(t[B['G']]),
                                  sy=int(t[B['sy']]), sx=int(t[B['sx']]), cy=cy, cx=cx, Ae=int(t[B['Ae']]), px=px, lc=float(t[B['lc']])))
    items.sort(key=lambda d: (-d['S'], d['w'], d['n']))
    P(f'  objects with a body (ib >= 0): {len(items)} in the 16 images; shown: {min(len(items), 48)}')
    show_ = items[:48]
    req = {}
    for d in show_: req.setdefault((d['w'], d['n']), []).append((d['cy']-MARGIN, d['cy']+MARGIN+1, d['cx']-MARGIN, d['cx']+MARGIN+1))
    fr = fronts(ctx, [(w, n, b) for (w, n), b in req.items()])
    for (w, n) in req: check_objects(ctx, fr[(w, n)], w, n, P)
    nc = 8; nr = max(1, math.ceil(len(show_)/nc)); tw = WCM/nc
    fig = plt.figure(figsize=(WCM, nr*tw*1.22+0.05))
    for q, d in enumerate(show_):
        f = fr[(d['w'], d['n'])]; box = (d['cy']-MARGIN, d['cy']+MARGIN+1, d['cx']-MARGIN, d['cx']+MARGIN+1)
        Jw, org, _ = f['wins'][box]; px = d['px']; half = int(round(1.5/px))
        y0, x0 = d['cy']-half, d['cx']-half; sl = (slice(y0-org[0], y0-org[0]+2*half+1), slice(x0-org[1], x0-org[1]+2*half+1))
        Jv = Jw[sl]; med = np.median(Jv); rs = 1.4826*np.median(np.abs(Jv-med))
        ch = chain_of(Jw, d['sy']-org[0], d['sx']-org[1], px); d['chk'] = (cut(ch, d['Ae']) == d['Ae']) and d['Ae'] <= ch['nexact']; d['Gr'] = ch['G']
        row, col = divmod(q, nc)
        ax = fig.add_axes([col/nc+0.004, 1-(row+1)/nr+0.18/nr*1.0+0.004, 1/nc-0.008, 0.82/nr-0.008])
        show(ax, Jv, (y0, x0), med-6*rs, med+6*rs)
        outline(ax, prefix_mask(ch, d['Ae'], Jw.shape)[sl], y0, x0, colors='#ffd000', linewidths=0.5)
        ax.text(0.04, 0.96, str(q+1), transform=ax.transAxes, ha='left', va='top', color='white', fontsize=5)
        ax.text(0.5, -0.03, f'S {d["S"]:.1f}  $S_G$ {d["SG"]:.1f}\n{d["A"]:.2f} mm$^2$', transform=ax.transAxes, ha='center', va='top',
                fontsize=5, linespacing=1.1)
        if q == 0: scalebar(ax, px, 1.0, 0, 0, fs=5, lw=1.2)
        for s in ax.spines.values(): s.set_linewidth(0.3)
    P('  tile: rank, woman, image, seed (y, x), tile centre (y, x) = centre of the extent bbox, S (object), S_G (sharpest of its bodies), '
      'extent filled area mm2, body filled area mm2, lc, check (extent = a whole-component prefix of the recomputed chain, exact inside the window), G* of the body table and of the unstopped chain, display window median +- 6 x 1.4826 MAD of the tile')
    for q, d in enumerate(show_):
        P(f'    {q+1:2d} {d["w"]} {d["n"]:10s} seed ({d["sy"]}, {d["sx"]}) centre ({d["cy"]}, {d["cx"]}) S {d["S"]:6.2f} S_G {d["SG"]:6.2f} '
          f'Aext {d["A"]:.3f} Abody {d["Ab"]:.3f} lc {d["lc"]:.0f} chk {d["chk"]} G* {d["G"]:.3f}/{d["Gr"]:.3f}')
    cnt = {}
    for d in items: cnt[(d['w'], d['n'])] = cnt.get((d['w'], d['n']), 0)+1
    P('  bodies per image: ' + ', '.join(f'{w} {n}: {cnt.get((w, n), 0)}' for w in W4 for n in NAMES))
    P(f'  S >= ln 7: {sum(d["S"] >= L7 for d in items)}; S_G >= ln 7: {sum(d["SG"] >= L7 for d in items)}')
    f = os.path.join(outdir, 'f_bodies_nopaint.png'); fig.savefig(f, dpi=DPI); plt.close(fig); P(f'  wrote {f}')


# ----------------------------------------------------------------------------------------------------------- main
_CTX = {}


def context(opdir, runs, data):
    key = (opdir, runs, data)
    if key not in _CTX:
        opd, h = setup_op(os.path.abspath(opdir))
        cols = json.load(open(os.path.join(runs, 'columns.json')))
        _CTX[key] = dict(opd=opd, oph=h, runs=os.path.abspath(runs), data=os.path.abspath(data),
                         C={c: i for i, c in enumerate(cols['COLS'])}, B={c: i for i, c in enumerate(cols['MB'])})
    return _CTX[key]


def main():
    a = sys.argv[1:]
    opdir = a[0] if len(a) > 0 else os.path.join(WRITER, 'operator')
    runs = a[1] if len(a) > 1 else os.path.join(WRITER, 'work', 'runs', 'final')
    data = a[2] if len(a) > 2 else os.path.join(ROOT, 'data')
    out = a[3] if len(a) > 3 else os.path.join(WRITER, 'figs')
    figs = a[4].split(',') if len(a) > 4 else ['tail', 'body', 'objects', 'nopaint']
    os.makedirs(out, exist_ok=True); os.makedirs(TMP, exist_ok=True)
    F = dict(tail=fig_tail, body=fig_body, objects=fig_objects, nopaint=fig_bodies_nopaint)
    for k in figs:
        L = []

        def P(s, L=L): L.append(s); print(s, flush=True)
        P(f'[{k}] operator {os.path.abspath(opdir)}  runs {os.path.abspath(runs)}  data {os.path.abspath(data)}')
        F[k](opdir, runs, data, out, P)
        open(os.path.join(TMP, f'sec_{k}.txt'), 'w').write('\n'.join(L)+'\n')
    with open(TXT, 'w') as f:
        f.write('fig_front2.py: numbers of the figures f_tail, f_body, f_objects, f_bodies_nopaint\n\n')
        for k in ('tail', 'body', 'objects', 'nopaint'):
            s = os.path.join(TMP, f'sec_{k}.txt')
            if os.path.exists(s): f.write(open(s).read()+'\n')


if __name__ == '__main__':
    main()
