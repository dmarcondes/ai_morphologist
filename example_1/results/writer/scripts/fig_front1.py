"""Figure helper FA1: four (five) figures of the front end of the operator on real training images.

    PYTHONDONTWRITEBYTECODE=1 NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 \
    python3 -B writer/scripts/fig_front1.py [operator_dir] [runs_dir] [data_dir] [out_dir]

Defaults: operator_dir = writer/operator, runs_dir = writer/work/runs/final, data_dir = data, out_dir = writer/figs.
The operator's *.py are copied to writer/work/tmp_fa1/op/ and imported from there (no __pycache__ in the operator dir).
Writes out_dir/f_field.png, f_noise.png, f_tophat.png, f_length.png, f_crossing.png and the numbers to
writer/work/fig_front1.txt (the notes are writer/work/fig_front1_notes.md).

What is computed and by which function of the operator. detect.grains does not return its intermediate images, so
front() below runs the same sequence of calls as detect.grains (detect.field, detect.breast_mask, detect._fit,
detect.anamorphosis, scipy grey_opening with detect.disc(W_SE), the distance to the breast edge, the excluded band and its
rim set to BIG, morpho.dynamics(W, H1, H0), morpho.diam_open(W, H1, L), detect.second_fibre), with the same arguments,
octave by octave (detect.down2 between octaves), and keeps the images. The grains so recomputed are checked against the
object table of the run (same W, dyn, T values): the count of matches is printed.
  f_field : detect.field (crop), detect.breast_mask, the distance to the breast edge at octave 0 (as in detect.grains) at
            MARGIN_MM = 2 mm and operator.D_ZONE = 6 mm, temporal.nipple on the grid geo['d'] > 0 (as temporal.frame), region_mask.
  f_noise : detect.anamorphosis at octave 0 (sigma(g) = its interpolated level-conditional scale); block scales by
            m_noise.block_rs / m_noise.block_red (imported, not modified) on H = S - G_sqrt3*S (= G1*c - G2*c, the band
            of detect.anamorphosis) and H_J = J - G_sqrt3*J, 5 mm blocks, blocks >= 2 mm inside the mask, no paint.
  f_tophat: J, W = J - opening(J, disc(5)) with the band (octaves 0 and 1), grains = morpho.dynamics(W, H1, H0) outside
            the band, all four octaves.
  f_length: residues W' - morpho.diam_open(W, H1, L), W' = W 1[W >= H1], L = 8, 15, 30 (octave 0), T30 from the object table.
  f_crossing: detect.second_fibre on the diameter openings: T_L before (W - gamma_L(peak)) and after the correction, and the
            ring of gamma_L (radii 4, 5, 6 px, 24 directions: detect._RING, detect._ANG) with arm 1, arm 2 and the l3 direction
            (selected as in detect.second_fibre).
Display: full images are shown block-averaged (4x4) for the page; windows are shown pixel for pixel (interpolation 'nearest').
Deterministic (no random numbers)."""
import sys, os, json, pickle, glob, shutil, importlib.util
import numpy as np
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__)); WRITER = os.path.dirname(HERE); ROOT = os.path.dirname(WRITER)
NAMES = ('CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior')
TMP = os.path.join(WRITER, 'work', 'tmp_fa1', 'op')
det = morpho = temporal = None
OUT_TXT = os.path.join(WRITER, 'work', 'fig_front1.txt')
LINES = []


def P(*a):
    s = ' '.join(str(x) for x in a); LINES.append(s); print(s, flush=True)


def load_op(opdir):
    global det, morpho, temporal
    os.makedirs(TMP, exist_ok=True)
    for f in glob.glob(os.path.join(opdir, '*.py')):
        shutil.copy(f, os.path.join(TMP, os.path.basename(f)))
    sys.path.insert(0, TMP)
    import detect, morpho as mo, temporal as te
    det, morpho, temporal = detect, mo, te


def load_m_noise():
    spec = importlib.util.spec_from_file_location('m_noise', os.path.join(HERE, 'm_noise.py'))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def load_image(data, w, n):
    a = np.load(os.path.join(data, w, n+'.npy')); px = json.load(open(os.path.join(data, w, n+'.json')))['pixel_size_mm']
    t = np.load(os.path.join(data, w, n+'_target.npz'))
    return a, px, t['mc_mask'], t['region_mask']


def load_run(runs, w):
    z = pickle.load(open(os.path.join(runs, w, 'internals.pkl'), 'rb'))
    C = {c: i for i, c in enumerate(json.load(open(os.path.join(runs, 'columns.json')))['COLS'])}
    return z, C


# ------------------------------------------------------------------------------------------------ the front end, as detect.grains
def front(a, px, octs=None, light=False):
    """Same calls, same arguments as detect.grains up to the length contrasts; keeps the images of every octave.
    light=True: octave 0 field, mask and distance only (no top-hat)."""
    r0, r1, c0, c1 = det.field(a)
    af = a[r0:r1, c0:c1].astype(np.float32)
    m = det.breast_mask(af, px); ys, xs = np.nonzero(m)
    w = det.W_SE; q = 2**det.N_OCT
    y0, y1 = det._fit(ys.min(), ys.max()+1, af.shape[0], q); x0, x1 = det._fit(xs.min(), xs.max()+1, af.shape[1], q)
    c = af[y0:y1, x0:x1]; mm = m[y0:y1, x0:x1]
    R = dict(field=(r0, r1, c0, c1), m=m, off=(r0+y0, c0+x0), px=px, oct={})
    octs = range(det.N_OCT) if octs is None else octs
    for k in range(det.N_OCT):
        f = 2**k; D = dict(c=c, mm=mm)
        dsk = ndi.distance_transform_edt(np.pad(mm, 1, mode='edge'))[1:-1, 1:-1]*f*px
        D['dsk'] = dsk
        if k == 0:
            R['geo_d'] = dsk[det.GRID//2::det.GRID, det.GRID//2::det.GRID].astype(np.float32); R['q'] = det.GRID*px
        if light:
            R['oct'][0] = D; return R
        if k in octs:
            J, S, (gg, sgi, Phi) = det.anamorphosis(c, mm, erode=max(4, 30//f))
            Wt = J-ndi.grey_opening(J, footprint=det.disc(w))
            band = dsk < det.MARGIN_MM+w*f*px
            band[:w] = True; band[:, :w] = True; band[-w:] = True; band[:, -w:] = True
            Wt[band] = 0
            if det.ATTACH: Wt[band & ndi.binary_dilation(~band, structure=np.ones((3, 3), bool))] = det.BIG
            g = morpho.dynamics(Wt, det.H1, det.H0)
            g = g[~band[g[:, 0].astype(np.int64), g[:, 1].astype(np.int64)]]
            g = g[np.argsort(-g[:, 2], kind='stable')]
            py = g[:, 0].astype(np.int64); px_ = g[:, 1].astype(np.int64); n = len(g)
            nb = int((g[:, 2] >= det.TB).sum())
            Tb, Ta, gams, l3s = [], [], [], []
            for L in det.LS:
                gam = morpho.diam_open(Wt, det.H1, L)
                t = g[:, 2]-gam[py, px_]; Tb.append(t.copy())
                l3 = np.zeros(n, np.float32)
                if det.CROSS and nb:
                    l3[:nb] = det.second_fibre(gam, py[:nb], px_[:nb], g[:nb, 2])
                    t[:nb] = np.maximum(t[:nb]-l3[:nb], 0)
                Ta.append(t); gams.append(gam); l3s.append(l3)
            D.update(J=J, S=S, gg=gg, sgi=sgi, W=Wt, band=band, g=g, Tb=np.array(Tb).T, Ta=np.array(Ta).T, gam=gams, l3=np.array(l3s).T,
                     yx=np.c_[(py+0.5)*f-0.5+R['off'][0], (px_+0.5)*f-0.5+R['off'][1]])
        R['oct'][k] = D
        if k < det.N_OCT-1:
            c = det.down2(c); mm = det.down2(mm.astype(np.float32)) > 0.99
        if octs is not None and k >= max(octs): break
    return R


def match_objects(R, o, C, k):
    """index of the object row of each grain of octave k (same oct, W, dyn), -1 when the grain is no object's representative."""
    D = R['oct'][k]; g = D['g']; idx = np.full(len(g), -1)
    ok = np.nonzero(o[:, C['oct']] == k)[0]
    for j in ok:
        h = np.nonzero((np.abs(g[:, 2]-o[j, C['W']]) < 1e-4) & (np.abs(g[:, 3]-o[j, C['dyn']]) < 1e-4))[0]
        if len(h) == 1: idx[h[0]] = j
    return idx


def nipple_px(R):
    nip, side = temporal.nipple(R['geo_d'] > 0, R['q'])
    return nip/R['px']-0.5+np.array(R['off'], float), side


# ------------------------------------------------------------------------------------------------ drawing helpers
CM = 1/2.54
OCT_COL = ['#00e5ff', '#ffd400', '#7fff00', '#ff00ff']     # grains of octave 0, 1, 2, 3
PAINT_COL = '#ff2020'
DARK = 0.2      # panels with grains: J shown with the window lo..hi + DARK (hi - lo) (darker) so that the circles read


def setup_mpl():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.family': 'sans-serif', 'font.sans-serif': ['DejaVu Sans'], 'font.size': 7, 'axes.linewidth': 0.5,
                         'xtick.major.width': 0.5, 'ytick.major.width': 0.5, 'xtick.major.size': 2, 'ytick.major.size': 2})
    return plt


def outline(lw=1.5):
    import matplotlib.patheffects as pe
    return [pe.withStroke(linewidth=lw, foreground='black')]


def letter(ax, s, color='white'):
    ax.text(0.02, 0.98, s, transform=ax.transAxes, ha='left', va='top', color=color, fontsize=8, fontweight='bold',
            path_effects=outline(2) if color == 'white' else None)


def scalebar(ax, mm, px_mm, color='white', loc='lr'):
    """bar of mm millimetres in data coordinates (pixels of size px_mm) at the lower right (lr) or lower left (ll)."""
    x0, x1 = ax.get_xlim(); y0, y1 = ax.get_ylim(); W = abs(x1-x0); H = abs(y1-y0)
    L = mm/px_mm; yb = max(y0, y1)-0.06*H
    xb = (max(x0, x1)-0.05*W-L) if loc == 'lr' else (min(x0, x1)+0.05*W)
    ax.plot([xb, xb+L], [yb, yb], color=color, lw=2, solid_capstyle='butt', path_effects=outline(3.5))
    ax.text(xb+L/2, yb-0.025*H, f'{mm:g} mm', color=color, ha='center', va='bottom', fontsize=6.5, path_effects=outline(2))


def show_oct(ax, arr, k, off, win, **kw):
    """image of octave k shown in the pixel coordinates of the full array, cropped to win = (y0, y1, x0, x1) (full array)."""
    f = 2**k; Y0, Y1, X0, X1 = win
    i0 = max(int(np.floor((Y0-off[0])/f))-1, 0); i1 = min(int(np.ceil((Y1-off[0])/f))+1, arr.shape[0])
    j0 = max(int(np.floor((X0-off[1])/f))-1, 0); j1 = min(int(np.ceil((X1-off[1])/f))+1, arr.shape[1])
    im = ax.imshow(arr[i0:i1, j0:j1], extent=(off[1]+j0*f-0.5, off[1]+j1*f-0.5, off[0]+i1*f-0.5, off[0]+i0*f-0.5),
                   interpolation='nearest', **kw)
    ax.set_xlim(X0-0.5, X1-0.5); ax.set_ylim(Y1-0.5, Y0-0.5); ax.set_xticks([]); ax.set_yticks([])
    return im


def paint_contour(ax, mc, win, lw=0.5, color=PAINT_COL):
    Y0, Y1, X0, X1 = win
    sub = mc[Y0:Y1, X0:X1]
    if sub.any():
        ax.contour(np.arange(X0, X1), np.arange(Y0, Y1), sub.astype(float), [0.5], colors=color, linewidths=lw)


def grains_in(R, win, octs=range(4)):
    Y0, Y1, X0, X1 = win; out = []
    for k in octs:
        D = R['oct'][k]; yx = D['yx']
        s = np.nonzero((yx[:, 0] >= Y0) & (yx[:, 0] < Y1) & (yx[:, 1] >= X0) & (yx[:, 1] < X1))[0]
        out.append(s)
    return out


def draw_grains(ax, R, win, octs=range(4), lw=0.6):
    from matplotlib.patches import Circle
    sel = grains_in(R, win, octs)
    for k, s in zip(octs, sel):
        yx = R['oct'][k]['yx']; r = 2**k*det.W_SE/2
        for i in s:
            thick = R['oct'][k]['g'][i, 2] >= det.TB
            ax.add_patch(Circle((yx[i, 1], yx[i, 0]), r, fill=False, ec=OCT_COL[k], lw=lw*1.6 if thick else lw*0.6))
    return sel


def win_around(cy, cx, half):
    return (int(cy-half), int(cy+half), int(cx-half), int(cx+half))


def jwin(J, D, off, win):
    """display window for J (octave 0) in a window: 0.5 and 99.5 percentiles of J there."""
    Y0, Y1, X0, X1 = win; sub = J[Y0-off[0]:Y1-off[0], X0-off[1]:X1-off[1]]
    return float(np.percentile(sub, 0.5)), float(np.percentile(sub, 99.5))


# ------------------------------------------------------------------------------------------------ figure 1: field and breast
def fig_field(plt, data, figs, imgs, Rs, runs):
    from skimage.measure import find_contours
    P('== f_field.png ==')
    fig, axs = plt.subplots(1, 2, figsize=(16*CM, 9.95*CM), gridspec_kw=dict(wspace=0.04, left=0.01, right=0.99, top=0.995, bottom=0.005))
    D0 = 4                                                     # display: 4x4 block means
    for ax, (w, n), let in zip(axs, imgs, ('(a)', '(b)')):
        a, px, mc, rm = load_image(data, w, n); R = Rs[(w, n)]
        H, Wd = a.shape[0]//D0*D0, a.shape[1]//D0*D0
        disp = a[:H, :Wd].reshape(H//D0, D0, Wd//D0, D0).mean((1, 3))
        r0, r1, c0, c1 = R['field']; m = R['m']
        full_m = np.zeros(a.shape, bool); full_m[r0:r1, c0:c1] = m
        v = a[full_m]; lo, hi = np.percentile(v, [1, 99.5])
        ax.imshow(disp, cmap='gray', vmin=lo, vmax=hi, interpolation='nearest', extent=(-0.5, Wd-0.5, H-0.5, -0.5))
        ax.plot([c0-0.5, c1-0.5, c1-0.5, c0-0.5, c0-0.5], [r0-0.5, r0-0.5, r1-0.5, r1-0.5, r0-0.5], color='#ffd400', lw=0.9, ls=(0, (4, 2)))
        for cc in find_contours(m[::2, ::2].astype(float), 0.5):
            ax.plot(cc[:, 1]*2+c0, cc[:, 0]*2+r0, color='#00e5ff', lw=0.8)
        dsk = R['oct'][0]['dsk']; off = R['off']
        for lev, col, ls in ((det.MARGIN_MM, '#ff7f0e', '-'), (6.0, '#ff00ff', (0, (3, 1.5)))):
            for cc in find_contours(dsk[::2, ::2], lev):
                if len(cc) > 20: ax.plot(cc[:, 1]*2+off[1], cc[:, 0]*2+off[0], color=col, lw=0.8, ls=ls)
        for cc in find_contours(rm[::2, ::2].astype(float), 0.5):
            ax.plot(cc[:, 1]*2, cc[:, 0]*2, color=PAINT_COL, lw=1.0)
        (ny, nx), side = nipple_px(R)
        ax.plot(nx, ny, marker='+', color='#00ff00', ms=11, mew=1.6, path_effects=outline(3))
        ax.set_xlim(-0.5, Wd-0.5); ax.set_ylim(H-0.5, -0.5); ax.set_xticks([]); ax.set_yticks([])
        letter(ax, let); scalebar(ax, 20, px, loc='lr' if side == 1 else 'll')
        z, C = load_run(runs, w); gd = z[n]['geo']['d']
        nr = ndi.label(rm)[1]
        P(f'{let} {w} {n} px {px} mm, array {a.shape}, field rows {r0}:{r1} cols {c0}:{c1} ({r1-r0}x{c1-c0} px), '
          f'breast area {m.sum()*px*px/100:.1f} cm2, display window {lo:.0f}..{hi:.0f} (grey 1st-99.5th pct of the breast)')
        P(f'    pyramid crop offset {off}; nipple (temporal.nipple on geo d>0) at y={ny:.0f}, x={nx:.0f} px, chest side '
          f'{"left" if side == 1 else "right"}; geo d grid equal to the run\'s: {gd.shape == R["geo_d"].shape and np.allclose(gd, R["geo_d"])}')
        P(f'    target regions: {nr}; band edge at octave 0 = MARGIN_MM + W_SE*px = {det.MARGIN_MM+det.W_SE*px:.3f} mm (line drawn at '
          f'{det.MARGIN_MM} mm); group zone line at D_ZONE = 6 mm')
    from matplotlib.lines import Line2D
    hs = [Line2D([], [], color='#ffd400', ls=(0, (4, 2)), lw=0.9), Line2D([], [], color='#00e5ff', lw=0.8),
          Line2D([], [], color='#ff7f0e', lw=0.8), Line2D([], [], color='#ff00ff', lw=0.8, ls=(0, (3, 1.5))),
          Line2D([], [], color=PAINT_COL, lw=1.0), Line2D([], [], color='#00ff00', marker='+', ls='', ms=7, mew=1.4)]
    lab = ['field (crop)', 'breast mask', '2 mm from edge', '6 mm from edge', 'target region', 'nipple']
    leg = axs[1].legend(hs, lab, loc='center right', fontsize=6, frameon=True, facecolor='black', edgecolor='none', framealpha=0.6,
                        labelcolor='white', borderpad=0.4, handlelength=2.2)
    fig.savefig(os.path.join(figs, 'f_field.png'), dpi=200); plt.close(fig)


# ------------------------------------------------------------------------------------------------ figure 2: anamorphosis
NOISE_IMGS = (('w25', 'CC_recent'), ('w11', 'MLO_recent'), ('w14', 'CC_recent'), ('w21', 'MLO_recent'), ('w10', 'CC_prior'),
              ('w03', 'MLO_prior'))


def sigma_curve(c, mm):
    """detect.anamorphosis at octave 0 (erode 30): the interpolated sigma(g) and the range of its class centres."""
    J, S, (gg, sgi, Phi) = det.anamorphosis(c, mm, erode=30)
    ch = np.nonzero(np.diff(sgi) != 0)[0]
    lo, hi = (int(ch[0]), int(ch[-1])+1) if len(ch) else (0, len(gg)-1)
    return J, S, gg, sgi, lo, hi


def fig_noise(plt, data, figs, Rs, main):
    from matplotlib.colors import LogNorm
    from matplotlib.lines import Line2D
    mn = load_m_noise()
    P('== f_noise.png ==')
    FW, FH = 16*CM, 13.2*CM
    fig = plt.figure(figsize=(FW, FH))
    # top row: (a) curve, (b) I, (c) J ; bottom row: (d) maps before / after, colour bar, legend of (a)
    top_h = 5.0/13.2; top_y = 1-top_h-0.01
    sq = top_h*FH/FW
    ax = fig.add_axes([0.07, top_y+0.075, 0.97-2*sq-0.07-0.06, top_h-0.075])
    cols = ['#1f77b4', '#d62728', '#2ca02c', '#9467bd', '#ff7f0e', '#17becf']
    hs = []; labs = []
    for (w, n), col in zip(NOISE_IMGS, cols):
        if (w, n) in Rs and 'J' in Rs[(w, n)]['oct'][0]:
            D = Rs[(w, n)]['oct'][0]; gg, sgi = D['gg'], D['sgi']
            ch = np.nonzero(np.diff(sgi) != 0)[0]; lo, hi = int(ch[0]), int(ch[-1])+1
        else:
            a, px, mc, rm = load_image(data, w, n); R = front(a, px, light=True); D = R['oct'][0]
            _, _, gg, sgi, lo, hi = sigma_curve(D['c'], D['mm'])
        px = json.load(open(os.path.join(data, w, n+'.json')))['pixel_size_mm']
        hs += ax.plot(gg[lo:hi+1], sgi[lo:hi+1], color=col, lw=0.8)
        labs.append(f'{w} {n.replace("_", " ")}, {px:.3g} mm')
        P(f'(a) {w} {n} px {px}: class centres g = {gg[lo]:.0f}..{gg[hi]:.0f}; sigma(g) {sgi[lo:hi+1].min():.2f}..{sgi[lo:hi+1].max():.2f} '
          f'grey levels (max/min {sgi[lo:hi+1].max()/sgi[lo:hi+1].min():.2f}); sigma at the lowest centre {sgi[lo]:.2f}, at the highest {sgi[hi]:.2f}')
    ax.set_xlabel('grey level g of S = G$_1$*I', labelpad=1); ax.set_ylabel(r'$\sigma(g)$ (grey levels)', labelpad=1)
    ax.set_ylim(bottom=0); ax.set_xlim(0, 4095)
    ax.text(0.03, 0.97, '(a)', transform=ax.transAxes, ha='left', va='top', fontsize=8, fontweight='bold')
    # (b), (c): raw and equalised patch
    w, n = main; R = Rs[main]; D = R['oct'][0]; px = R['px']; off = R['off']
    a, _, mc, rm = load_image(data, w, n)
    c, J, S, mm, dsk = D['c'], D['J'], D['S'], D['mm'], D['dsk']
    lev = ndi.gaussian_filter(c, 8.0)
    sg_lev = np.interp(lev, D['gg'], D['sgi'])
    half = int(round(10/px)); step = int(round(2.5/px)); best = None
    for y in range(half, c.shape[0]-half, step):
        for x in range(half, c.shape[1]-half, step):
            if dsk[y-half:y+half, x-half:x+half].min() < 6: continue
            s_ = sg_lev[y-half:y+half, x-half:x+half]; q = np.percentile(s_, 95)/np.percentile(s_, 5)
            if best is None or q > best[0]: best = (q, y, x)
    q, y, x = best
    sl = (slice(y-half, y+half), slice(x-half, x+half))
    win = (y-half+off[0], y+half+off[0], x-half+off[1], x+half+off[1])
    s_ = sg_lev[sl]
    P(f'(b,c) {w} {n}: patch {2*half}x{2*half} px = {2*half*px:.1f} mm, full-array rows {win[0]}:{win[1]} cols {win[2]}:{win[3]}; chosen as the patch '
      f'(grid 2.5 mm, >= 6 mm inside the mask) with the largest q95/q05 of sigma(G8*I) over its pixels: {q:.2f} '
      f'(sigma(G8*I) q05 {np.percentile(s_, 5):.1f}, q95 {np.percentile(s_, 95):.1f} grey levels)')
    for k, (arr, let, nm) in enumerate(((c, '(b)', 'I'), (J, '(c)', 'J'))):
        ax = fig.add_axes([0.985-(2-k)*sq-(1-k)*0.008, top_y, sq, top_h]); sub = arr[sl]
        med = float(np.median(sub)); r = float(mn.rs(sub))
        ax.imshow(sub, cmap='gray', vmin=med-4*r, vmax=med+4*r, interpolation='nearest')
        ax.set_xticks([]); ax.set_yticks([]); letter(ax, let); scalebar(ax, 5, px)
        ax.text(0.97, 0.97, nm, transform=ax.transAxes, ha='right', va='top', color='white', fontsize=8, path_effects=outline(2))
        P(f'    {let} {nm}: median {med:.2f}, robust scale (1.4826 MAD of the patch values) {r:.3f}, window median +- 4 scales')
    # fine band, block scales (m_noise functions)
    H = S-ndi.gaussian_filter(S, np.sqrt(3.0)); HJ = J-ndi.gaussian_filter(J, np.sqrt(3.0))
    s = int(round(5.0/px))
    pm = mc[off[0]:off[0]+c.shape[0], off[1]:off[1]+c.shape[1]]
    ok = mn.block_red(dsk, s, np.min) >= 2.0
    ok &= ~mn.block_red(pm, s, np.any)
    bH = mn.block_rs(H, s); bJ = mn.block_rs(HJ, s)
    rH = np.where(ok, bH/np.median(bH[ok]), np.nan); rJ = np.where(ok, bJ/np.median(bJ[ok]), np.nan)
    norm = LogNorm(0.5, 2.0); cmap = plt.get_cmap('viridis').copy(); cmap.set_bad('#d9d9d9')
    ym, xm = np.nonzero(mm[::4, ::4]); Y0, Y1, X0, X1 = ym.min()*4-s/2, ym.max()*4+s/2, xm.min()*4-s/2, xm.max()*4+s/2
    bot_h = 1-top_h-0.10; aspect = (X1-X0)/(Y1-Y0); bw = bot_h*FH*aspect/FW
    for k, (r, lab) in enumerate(((rH, 'before:\nH = G$_1$*I $-$ G$_2$*I'), (rJ, 'after:\nH$_J$ = J $-$ G$_{\\sqrt{3}}$*J'))):
        ax = fig.add_axes([0.01+k*(bw+0.01), 0.01, bw, bot_h])
        im = ax.imshow(r, cmap=cmap, norm=norm, interpolation='nearest', extent=(-0.5, r.shape[1]*s-0.5, r.shape[0]*s-0.5, -0.5))
        ax.contour(np.arange(0, c.shape[1], 4), np.arange(0, c.shape[0], 4), mm[::4, ::4].astype(float), [0.5], colors='k', linewidths=0.5)
        ax.set_xlim(X0, X1); ax.set_ylim(Y1, Y0); ax.set_xticks([]); ax.set_yticks([])
        chest_left = mm[:, 0].sum() >= mm[:, -1].sum()
        ax.text(0.97 if chest_left else 0.03, 0.97, lab, transform=ax.transAxes, ha='right' if chest_left else 'left', va='top', fontsize=6.5)
        if k == 0: letter(ax, '(d)', color='black')
        scalebar(ax, 20, px, color='white', loc='lr' if chest_left else 'll')
    cx0 = 0.01+2*(bw+0.01)+0.005
    cax = fig.add_axes([cx0, 0.04, 0.015, bot_h-0.06]); cb = fig.colorbar(im, cax=cax)
    cb.set_ticks([0.5, 0.7, 1, 1.4, 2]); cb.set_ticklabels(['0.5', '0.7', '1', '1.4', '2']); cb.minorticks_off()
    cb.set_label('block scale / median block scale', labelpad=2)
    lax = fig.add_axes([cx0+0.11, 0.05, 0.99-cx0-0.11, bot_h-0.08]); lax.axis('off')
    lax.legend(hs, labs, loc='center left', fontsize=6.5, frameon=False, handlelength=1.8, title='(a): image, pixel size', title_fontsize=6.5,
               alignment='left')
    vH = bH[ok]; vJ = bJ[ok]
    P(f'(d) {w} {n}: {ok.sum()} blocks of {s}x{s} px (5 mm), >= 2 mm inside the mask, no paint (grey: other blocks); block scale = 1.4826 MAD '
      f'(m_noise.block_rs); shown divided by the median block scale of the image (median H {np.median(vH):.3f} grey levels, '
      f'median H_J {np.median(vJ):.3f} noise units); colour scale log 0.5..2 for both')
    P(f'    q95/q05 of block scales: H {np.percentile(vH, 95)/np.percentile(vH, 5):.2f}, H_J {np.percentile(vJ, 95)/np.percentile(vJ, 5):.2f}; '
      f'max/min: H {vH.max()/vH.min():.2f}, H_J {vJ.max()/vJ.min():.2f}; '
      f'robust scale of H_J over the eroded breast (30 px) {mn.rs(HJ[ndi.binary_erosion(mm, iterations=30)]):.3f}')
    fig.savefig(os.path.join(figs, 'f_noise.png'), dpi=200); plt.close(fig)


# ------------------------------------------------------------------------------------------------ figure 3: top-hat and grains
def grain_legend(fig, octs, bbox, loc='upper left'):
    from matplotlib.lines import Line2D
    hs = [Line2D([], [], color=OCT_COL[k], marker='o', mfc='none', ls='', ms=3.5+1.6*k, mew=1.0) for k in octs] + \
         [Line2D([], [], color=PAINT_COL, lw=0.8)]
    fig.legend(hs, [f'octave {k}' for k in octs]+['paint'], loc=loc, bbox_to_anchor=bbox, fontsize=6.5, frameon=False,
               handletextpad=0.3, borderaxespad=0, title='grains', title_fontsize=6.5, alignment='left')


def fig_tophat(plt, data, figs, R, wn, centre, runs):
    w, n = wn; px = R['px']; off = R['off']; D0 = R['oct'][0]
    a, _, mc, rm = load_image(data, w, n)
    half = int(round(6/px)); win = win_around(*centre, half)
    P('== f_tophat.png ==')
    FW = 16*CM; side = 0.425; gap = 0.006; FH = FW*(2*side+gap)+0.02*FW
    fig = plt.figure(figsize=(FW, FH)); hy = side*FW/FH; gy = gap*FW/FH
    axs = [fig.add_axes([0.005+(i % 2)*(side+gap), 1-0.005-(i//2+1)*hy-(i//2)*gy, side, hy]) for i in range(4)]
    lo, hi = jwin(D0['J'], D0, off, win)
    show_oct(axs[0], D0['J'], 0, off, win, cmap='gray', vmin=lo, vmax=hi)
    im = show_oct(axs[1], D0['W'], 0, off, win, cmap='gray', vmin=0, vmax=10)
    show_oct(axs[2], R['oct'][1]['W'], 1, off, win, cmap='gray', vmin=0, vmax=10)
    show_oct(axs[3], D0['J'], 0, off, win, cmap='gray', vmin=lo, vmax=hi+DARK*(hi-lo))
    sel = draw_grains(axs[3], R, win)
    paint_contour(axs[3], mc, win, lw=0.8)
    for ax, let in zip(axs, ('(a)', '(b)', '(c)', '(d)')):
        letter(ax, let); scalebar(ax, 2, px)
    axs[2].text(0.97, 0.97, 'octave 1', transform=axs[2].transAxes, ha='right', va='top', color='white', fontsize=7, path_effects=outline(2))
    axs[1].text(0.97, 0.97, 'octave 0', transform=axs[1].transAxes, ha='right', va='top', color='white', fontsize=7, path_effects=outline(2))
    p1 = axs[1].get_position()
    cax = fig.add_axes([p1.x1+0.012, p1.y0+0.01, 0.022, p1.height-0.02])
    cb = fig.colorbar(im, cax=cax); cb.set_label('W (noise units), (b) and (c)', labelpad=2)
    p3 = axs[3].get_position()
    grain_legend(fig, range(4), (p3.x1+0.008, p3.y1-0.01))
    fig.text(p3.x1+0.008, p3.y1-0.25, 'thick: W $\\geq$ 4\nthin: W < 4', fontsize=6.5, va='top')
    z, C = load_run(runs, w); o = z[n]['o']
    lab, nl = ndi.label(mc[win[0]:win[1], win[2]:win[3]], np.ones((3, 3)))
    ar = np.bincount(lab.ravel())[1:]
    P(f'{w} {n} px {px}: window {2*half}x{2*half} px = {2*half*px:.1f} mm, full-array rows {win[0]}:{win[1]} cols {win[2]}:{win[3]}, '
      f'centre {centre}; inside target region: {bool(rm[centre])}')
    P(f'    painted strokes (8-connected components of mc_mask) in the window: {nl}, areas {ar.min()}..{ar.max()} px (median {np.median(ar):.0f})')
    P(f'    H1 = {det.H1}, H0 = {det.H0}, W_SE = {det.W_SE} px, TB = {det.TB}; J display window {lo:.1f}..{hi:.1f}; W colour scale 0..10')
    mcd = ndi.binary_dilation(mc, iterations=2)
    for k, s in enumerate(sel):
        g = R['oct'][k]['g'][s]; idx = match_objects(R, o, C, k)[s]; yx = R['oct'][k]['yx'][s]
        onp = mcd[np.round(yx[:, 0]).astype(int), np.round(yx[:, 1]).astype(int)] if len(s) else np.zeros(0, bool)
        P(f'    octave {k}: grains in window {len(s)} (W >= TB: {(g[:, 2] >= det.TB).sum()}; on paint (peak within 2 px of mc_mask): {onp.sum()}, '
          f'of which W >= TB: {(onp & (g[:, 2] >= det.TB)).sum()}; object representatives in the run table: {(idx >= 0).sum()})')
    fig.savefig(os.path.join(figs, 'f_tophat.png'), dpi=200); plt.close(fig)


# ------------------------------------------------------------------------------------------------ figure 4: length contrasts
def place_labels(ax, pts, texts, colors, others, fs=6.0, scale=1.0, boxes=None):
    """greedy placement of short labels next to points (data = pixels); avoids earlier labels and the other points."""
    cw, ch = 0.58*fs/72*2.54*scale, 1.0*fs/72*2.54*scale        # character width and height in data units (scale = px per cm)
    offs = [(3, -2), (3, 2), (-3, -2), (-3, 2), (0, -4), (0, 4), (5, 0), (-5, 0), (6, -6), (-6, -6), (6, 6), (-6, 6)]
    boxes = [] if boxes is None else [b for b in boxes]
    nb0 = len(boxes)
    for (y, x), t, col in zip(pts, texts, colors):
        wl = cw*len(t); best = None
        for dx, dy in offs:
            xl = x+dx if dx > 0 else (x+dx-wl if dx < 0 else x-wl/2); yl = y+dy-ch if dy < 0 else (y+dy if dy > 0 else y-ch/2)
            b = (xl, xl+wl, yl, yl+ch); cost = 0.0
            for ib, bb in enumerate(boxes):
                cost += (10 if ib < nb0 else 1)*max(0, min(b[1], bb[1])-max(b[0], bb[0]))*max(0, min(b[3], bb[3])-max(b[2], bb[2]))
            cost += 3*np.sum((others[:, 1] >= b[0]-1) & (others[:, 1] <= b[1]+1) & (others[:, 0] >= b[2]-1) & (others[:, 0] <= b[3]+1))
            if best is None or cost < best[0]: best = (cost, b)
        b = best[1]; boxes.append(b)
        ax.text(b[0], b[3], t, color=col, fontsize=fs, ha='left', va='bottom', path_effects=outline(1.6), clip_on=True)


def fig_length(plt, data, figs, R, wn, centre, runs, wmin_label=6.0):
    w, n = wn; px = R['px']; off = R['off']; D0 = R['oct'][0]
    a, _, mc, rm = load_image(data, w, n)
    half = int(round(6/px)); win = win_around(*centre, half)
    P('== f_length.png ==')
    FW = 16*CM; sp = 0.281; gap = 0.006
    FH = FW*(3*sp+2*gap+0.01)
    fig = plt.figure(figsize=(FW, FH)); hy = sp*FW/FH; gy = gap*FW/FH
    def box(r, c, nr=1, nc=1):
        return [0.004+c*(sp+gap), 1-0.004-(r+nr)*hy-(r+nr-1)*gy+(nr-1)*0, nc*sp+(nc-1)*gap, nr*hy+(nr-1)*gy]
    axa = fig.add_axes(box(0, 0)); axb = fig.add_axes(box(0, 1)); axc = fig.add_axes(box(0, 2))
    axd = fig.add_axes(box(1, 0)); axe = fig.add_axes(box(2, 0)); axf = fig.add_axes(box(1, 1, 2, 2))
    axs = [axa, axb, axc, axd, axe, axf]
    lo, hi = jwin(D0['J'], D0, off, win)
    show_oct(axa, D0['J'], 0, off, win, cmap='gray', vmin=lo, vmax=hi)
    Wt = D0['W']; Wp = Wt*(Wt >= det.H1)
    im = show_oct(axb, Wt, 0, off, win, cmap='gray', vmin=0, vmax=10)
    axb.text(0.97, 0.97, 'W', transform=axb.transAxes, ha='right', va='top', color='white', fontsize=7, path_effects=outline(2))
    res = []
    for j, (L, ax) in enumerate(zip(det.LS, (axc, axd, axe))):
        r = Wp-D0['gam'][j]; res.append(r)
        show_oct(ax, r, 0, off, win, cmap='gray', vmin=0, vmax=10)
        ax.text(0.97, 0.97, f"W' $-\\gamma_{{{L:g}}}$(W')", transform=ax.transAxes, ha='right', va='top', color='white', fontsize=7, path_effects=outline(2))
    show_oct(axf, D0['J'], 0, off, win, cmap='gray', vmin=lo, vmax=hi+DARK*(hi-lo))
    sel = draw_grains(axf, R, win, octs=(0, 1), lw=0.6)
    paint_contour(axf, mc, win, lw=0.9)
    z, C = load_run(runs, w); o = z[n]['o']
    P(f'{w} {n} px {px}: window {2*half}x{2*half} px = {2*half*px:.1f} mm, full-array rows {win[0]}:{win[1]} cols {win[2]}:{win[3]}, centre {centre}')
    P(f'    residues W\' - gamma_L(W\'), W\' = W 1[W >= H1 = {det.H1}], gamma_L = morpho.diam_open(W, H1, L) (octave 0); colour scale 0..10')
    P(f'    labels in (f): T30 of the grain (after the crossing correction); white = from the object table of the run, yellow = recomputed '
      f'(same functions; equal to the table where both exist) for octave-0 grains with W >= {wmin_label} that are no object representative')
    pts, texts, cols = [], [], []
    mcd = ndi.binary_dilation(mc, iterations=2)
    for k, s in zip((0, 1), sel):
        Dk = R['oct'][k]; idx = match_objects(R, o, C, k); g = Dk['g']
        for i in s:
            yx = Dk['yx'][i]; onp = bool(mcd[int(round(yx[0])), int(round(yx[1]))])
            if idx[i] >= 0:
                t30 = o[idx[i], C['T30']]; col = 'white'; src = 'table'
            elif k == 0 and g[i, 2] >= wmin_label:
                t30 = Dk['Ta'][i, 2]; col = '#ffd400'; src = 'recomputed'
            else:
                continue
            edge = min(yx[0]-win[0], win[1]-1-yx[0], yx[1]-win[2], win[3]-1-yx[1]) < 5
            if edge: src += ', not labelled (within 5 px of the window border)'
            else: pts.append(yx); texts.append(f'{t30:.1f}'); cols.append(col)
            P(f'    oct {k} grain at y={yx[0]:.1f} x={yx[1]:.1f}: W {g[i, 2]:.2f} T8 {Dk["Ta"][i, 0]:.2f} T15 {Dk["Ta"][i, 1]:.2f} T30 {Dk["Ta"][i, 2]:.2f} '
              f'(before crossing correction {Dk["Tb"][i, 2]:.2f}); label {src}; on paint (within 2 px): {onp}')
    allp = np.concatenate([R['oct'][k]['yx'][s] for k, s in zip((0, 1), sel)])
    order = np.argsort([0 if c == 'white' else 1 for c in cols], kind='stable')
    place_labels(axf, [pts[i] for i in order], [texts[i] for i in order], [cols[i] for i in order], allp, fs=6.5,
                 scale=(2*half)/(2*sp*FW/CM*1.0+gap*FW/CM), boxes=[(win[2], win[2]+0.12*2*half, win[0], win[0]+0.08*2*half),
                                                                  (win[3]-0.25*2*half, win[3], win[1]-0.12*2*half, win[1])])
    for ax, let in zip(axs, ('(a)', '(b)', '(c)', '(d)', '(e)', '(f)')):
        letter(ax, let); scalebar(ax, 2, px)
    pc = axc.get_position()
    cax = fig.add_axes([pc.x1+0.012, pc.y0+0.01, 0.018, pc.height-0.02])
    cb = fig.colorbar(im, cax=cax); cb.set_label('noise units, (b)-(e)', labelpad=2)
    pf = axf.get_position()
    grain_legend(fig, (0, 1), (pf.x1+0.008, pf.y1-0.01))
    fig.text(pf.x1+0.008, pf.y1-0.165, 'thick: W $\\geq$ 4\nthin: W < 4\n\nlabels: T$_{30}$\nwhite: object\n  table\nyellow: other\n  grains of\n  octave 0,\n  W $\\geq$ 6', fontsize=6.5, va='top')
    Y0, Y1, X0, X1 = win; sl = (slice(Y0-off[0], Y1-off[0]), slice(X0-off[1], X1-off[1]))
    for j, L in enumerate(det.LS):
        r = res[j][sl]; P(f'    L = {L:g}: share of the window pixels with W\' >= {det.H1} where the residue is < 1: '
                          f'{np.mean(r[Wp[sl] >= det.H1] < 1):.3f}; max residue {r.max():.2f}')
    fig.savefig(os.path.join(figs, 'f_length.png'), dpi=200); plt.close(fig)


# ------------------------------------------------------------------------------------------------ figure 5: crossing correction
def ring_arms(gam, y, x, W):
    """the ring of gamma_L around a grain and the arms, with the expressions of detect.second_fibre (which returns l3 only)."""
    H, Wd = gam.shape; g = np.zeros(24, np.float32)
    for r in range(len(det._RING)):
        v = gam[np.clip(y+det._DY[r], 0, H-1), np.clip(x+det._DX[r], 0, Wd-1)]
        g = np.maximum(g, np.where(v >= det.BIG/2, 0, v))
    g = np.minimum(g, W)
    a1 = int(g.argmax()); a2 = int(np.where(det._SEP[a1] >= 60, g, -1).argmax())
    cand = np.where((det._SEP[a1] >= 30) & (det._SEP[a2] >= 30), g, 0); a3 = int(cand.argmax())
    return g, a1, a2, a3, float(cand.max())


def find_crossing(R, k=0):
    """grains (W >= TB, octave k) ranked by the largest drop of T_L made by the crossing correction."""
    D = R['oct'][k]; nb = int((D['g'][:, 2] >= det.TB).sum())
    drop = (D['Tb']-D['Ta'])[:nb]
    return np.argsort(-drop.max(1), kind='stable'), drop


def fig_crossing(plt, data, figs, R, wn, gi, k, runs):
    from matplotlib.patches import Circle
    w, n = wn; px = R['px']; off = R['off']; Dk = R['oct'][k]; D0 = R['oct'][0]; f = 2**k
    a, _, mc, rm = load_image(data, w, n)
    yx = Dk['yx'][gi]; g = Dk['g'][gi]; py, pxx = int(g[0]), int(g[1])
    half = int(round(2.5/px)); win = win_around(int(round(yx[0])), int(round(yx[1])), half)
    P('== f_crossing.png ==')
    jL = int(np.argmax(Dk['Tb'][gi]-Dk['Ta'][gi]))
    FW = 16*CM; sp = 0.188; gap = 0.006; FH = FW*(sp+0.012)
    fig = plt.figure(figsize=(FW, FH)); hy = sp*FW/FH
    axs = [fig.add_axes([0.004+i*(sp+gap), 0.006*FW/FH, sp, hy]) for i in range(4)]
    vmax = max(10.0, float(np.ceil(g[2])))
    lo, hi = jwin(D0['J'], D0, off, win)
    show_oct(axs[0], D0['J'], 0, off, win, cmap='gray', vmin=lo, vmax=hi)
    show_oct(axs[1], Dk['W'], k, off, win, cmap='gray', vmin=0, vmax=vmax)
    show_oct(axs[2], Dk['gam'][jL], k, off, win, cmap='gray', vmin=0, vmax=vmax)
    for ax in axs[:3]:
        paint_contour(ax, mc, win, lw=0.5)
        ax.add_patch(Circle((yx[1], yx[0]), 2**k*det.W_SE/2+1.5, fill=False, ec=OCT_COL[k], lw=0.8))
    P(f'{w} {n} px {px}: grain of octave {k} at full-array y={yx[0]:.1f} x={yx[1]:.1f} (octave-{k} pixel {py},{pxx}), W {g[2]:.2f}, dyn {g[3]:.2f}; '
      f'window {2*half} px = {2*half*px:.1f} mm, full-array rows {win[0]}:{win[1]} cols {win[2]}:{win[3]}; on paint (mc_mask within 2 px): '
      f'{bool(ndi.binary_dilation(mc, iterations=2)[int(round(yx[0])), int(round(yx[1]))])}; inside a target region: {bool(rm[int(round(yx[0])), int(round(yx[1]))])}')
    z, C = load_run(runs, w); o = z[n]['o']; idx = match_objects(R, o, C, k)[gi]
    P(f'    object row in the run table: {idx}' + (f', T8/T15/T30 there {o[idx, C["T8"]]:.2f}/{o[idx, C["T15"]]:.2f}/{o[idx, C["T30"]]:.2f}, S {z[n]["S"][idx]:.2f}' if idx >= 0 else ' (none)'))
    txt = ['L    T before  after   l3']
    for j, L in enumerate(det.LS):
        gr, a1, a2, a3, l3 = ring_arms(Dk['gam'][j], py, pxx, g[2])
        chk = abs(l3-Dk['l3'][gi, j]) < 1e-5
        ang = np.rad2deg(det._ANG)
        P(f'    L = {L:g}: T before {Dk["Tb"][gi, j]:.2f}, after {Dk["Ta"][gi, j]:.2f}; gamma_L at peak {Dk["gam"][j][py, pxx]:.2f}; '
          f'ring: arm 1 {ang[a1]:.0f} deg ({gr[a1]:.2f}), arm 2 {ang[a2]:.0f} deg ({gr[a2]:.2f}), l3 {ang[a3]:.0f} deg ({l3:.2f}) '
          f'[angles: image x axis = 0, y down = 90]; l3 equal to detect.second_fibre: {chk}')
        txt.append(f'{L:<4g} {Dk["Tb"][gi, j]:6.1f}  {Dk["Ta"][gi, j]:6.1f}  {l3:5.1f}')
        if j == jL: arms = (a1, a2, a3, gr)
    a1, a2, a3, gr = arms
    zh = int(round(ZOOM_MM/2/px)); zwin = win_around(int(round(yx[0])), int(round(yx[1])), zh)
    ax = axs[3]; show_oct(ax, Dk['W'], k, off, zwin, cmap='gray', vmin=0, vmax=vmax)
    cy, cx = yx
    for r in range(len(det._RING)):
        ax.scatter(cx+det._DX[r]*f, cy+det._DY[r]*f, s=1+30*(gr/max(g[2], 1e-6))**2, c='#ffd400', lw=0, zorder=3)
    for a_, col, nm in ((a1, '#00e5ff', 'arm 1'), (a2, '#00ff00', 'arm 2'), (a3, '#ff3030', 'l$_3$')):
        dy, dx = np.sin(det._ANG[a_]), np.cos(det._ANG[a_]); R6 = det._RING[-1]*f*1.6
        ax.plot([cx+dx*det._RING[0]*f, cx+dx*R6], [cy+dy*det._RING[0]*f, cy+dy*R6], color=col, lw=1.1, zorder=4)
        ax.text(cx+dx*R6*1.3, cy+dy*R6*1.3, nm, color=col, fontsize=6.5, ha='center', va='center', path_effects=outline(1.6), zorder=5)
    axs[2].text(0.97, 0.97, f'$\\gamma_{{{det.LS[jL]:g}}}$', transform=axs[2].transAxes, ha='right', va='top', color='white', fontsize=8, path_effects=outline(2))
    axs[1].text(0.97, 0.97, 'W', transform=axs[1].transAxes, ha='right', va='top', color='white', fontsize=8, path_effects=outline(2))
    tx = 0.004+4*(sp+gap)+0.004
    fig.text(tx, 0.5, '\n'.join(txt), ha='left', va='center', fontsize=6.0, family='monospace')
    for ax, let, sb in zip(axs, ('(a)', '(b)', '(c)', '(d)'), (1, 1, 1, 0.5)):
        letter(ax, let); scalebar(ax, sb, px, loc='ll' if let == '(d)' else 'lr')
    P(f'    panels: (a) J octave 0; (b) W octave {k}; (c) gamma_L octave {k}, L = {det.LS[jL]:g} (the length with the largest drop); '
      f'(d) W, zoom {2*zh} px = {ZOOM_MM} mm, with the ring (radii {det._RING} px of octave {k}, 24 directions; yellow dots, area ~ (gamma_L/W)^2) and the '
      f'directions of arm 1 (cyan), arm 2 (green), l3 (red) at L = {det.LS[jL]:g}; grey scale of (b)-(d) 0..{vmax:.0f}; '
      f'circle in (a)-(c): the grain ({OCT_COL[k]})')
    fig.savefig(os.path.join(figs, 'f_crossing.png'), dpi=200); plt.close(fig)


# ------------------------------------------------------------------------------------------------ main
FIELD_IMGS = (('w25', 'CC_recent'), ('w11', 'MLO_recent'))
MAIN = ('w25', 'CC_recent')
TOPHAT_CENTRE = (1945, 890)       # painted cluster of the upper target region of w25 CC_recent (see notes)
LENGTH_CENTRE = (2100, 1185)      # vessel next to two painted calcifications (search: see notes)


def main():
    a = sys.argv[1:]
    opdir = os.path.abspath(a[0]) if len(a) > 0 else os.path.join(WRITER, 'operator')
    runs = os.path.abspath(a[1]) if len(a) > 1 else os.path.join(WRITER, 'work', 'runs', 'final')
    data = os.path.abspath(a[2]) if len(a) > 2 else os.path.join(ROOT, 'data')
    figs = os.path.abspath(a[3]) if len(a) > 3 else os.path.join(WRITER, 'figs')
    which = a[4].split(',') if len(a) > 4 else ['field', 'noise', 'tophat', 'length', 'crossing']
    os.makedirs(figs, exist_ok=True)
    load_op(opdir); plt = setup_mpl()
    P(f'fig_front1.py: operator {opdir}, runs {runs}, data {data}, figures {figs}')
    Rs = {}
    am, pxm, _, _ = load_image(data, *MAIN)
    Rs[MAIN] = front(am, pxm); R = Rs[MAIN]
    z, C = load_run(runs, MAIN[0]); o = z[MAIN[1]]['o']
    for k in range(det.N_OCT):
        idx = match_objects(R, o, C, k); m = idx >= 0
        dT = np.abs(R['oct'][k]['Ta'][m]-o[idx[m]][:, [C['T8'], C['T15'], C['T30']]]).max() if m.any() else 0
        P(f'check {MAIN}: octave {k}: {len(R["oct"][k]["g"])} grains recomputed, {(o[:, C["oct"]] == k).sum()} objects of this octave in the '
          f'table, {m.sum()} matched to a grain (same W, dyn), max |T difference| {dT:.2g}')
    for wn in FIELD_IMGS:
        if wn not in Rs:
            aa, pp, _, _ = load_image(data, *wn); Rs[wn] = front(aa, pp, light=True)
    if 'field' in which: fig_field(plt, data, figs, FIELD_IMGS, Rs, runs)
    if 'noise' in which: fig_noise(plt, data, figs, Rs, MAIN)
    if 'tophat' in which: fig_tophat(plt, data, figs, R, MAIN, TOPHAT_CENTRE, runs)
    if 'length' in which: fig_length(plt, data, figs, R, MAIN, LENGTH_CENTRE, runs)
    if 'crossing' in which:
        P('== crossing search ==')
        best = None
        for k in (0, 1):
            order, drop = find_crossing(R, k); D = R['oct'][k]
            P(f'octave {k}: grains W >= TB {len(drop)}; drop of T30 by the correction: median {np.median(drop[:, 2]):.2f}, '
              f'q99 {np.percentile(drop[:, 2], 99):.2f}, max {drop[:, 2].max():.2f}; grains with a drop >= 4 in some L: {(drop.max(1) >= 4).sum()}')
            for i in order[:5]:
                P(f'    candidate oct {k} y={D["yx"][i, 0]:.0f} x={D["yx"][i, 1]:.0f} W {D["g"][i, 2]:.1f} T before {np.round(D["Tb"][i], 1)} after {np.round(D["Ta"][i], 1)}')
        for k in (0, 1):
            order, drop = find_crossing(R, k); D = R['oct'][k]
            big = np.nonzero(drop.max(1) >= 3)[0]; sep = []; good = []
            for i in big:
                jL = int(np.argmax(drop[i])); gr, a1, a2, a3, l3 = ring_arms(D['gam'][jL], int(D['g'][i, 0]), int(D['g'][i, 1]), D['g'][i, 2])
                sp_ = int(min(det._SEP[a3, a1], det._SEP[a3, a2])); sep.append(sp_)
                if sp_ >= 60: good.append(i)
            sep = np.array(sep)
            P(f'octave {k}: grains (W >= TB) whose largest drop over L is >= 3: {len(big)}; at that L, the l3 direction is >= 60 deg from both '
              f'arms (a third arm: a crossing or branching) for {(sep >= 60).sum()}, 30-45 deg from an arm (the same structure read again '
              f'beside arm 1 or 2) for {((sep >= 30) & (sep <= 45)).sum()}')
            good = sorted(good, key=lambda i: -drop[i].max())
            for i in good[:5]:
                P(f'    third-arm candidate oct {k} y={D["yx"][i, 0]:.0f} x={D["yx"][i, 1]:.0f} W {D["g"][i, 2]:.1f} T before {np.round(D["Tb"][i], 2)} '
                  f'after {np.round(D["Ta"][i], 2)}')
        k, gi = CROSS_PICK(R)
        fig_crossing(plt, data, figs, R, MAIN, gi, k, runs)
    open(OUT_TXT, 'w').write('\n'.join(LINES)+'\n')


def CROSS_PICK(R):
    """the grain shown in f_crossing: the grain of octave CROSS_AT[0] nearest to CROSS_AT[1:] (chosen by eye among the
    candidates of the search, see notes)."""
    k = CROSS_AT[0]; D = R['oct'][k]; d = np.hypot(*(D['yx']-np.array(CROSS_AT[1:])).T); i = int(np.argmin(d))
    return k, i


CROSS_AT = (0, 2211, 1464)
ZOOM_MM = 2.0


if __name__ == '__main__':
    main()
