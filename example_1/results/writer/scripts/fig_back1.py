"""FB1: three figures showing on training images what three steps of the back end of the operator compute.

    python3 -B writer/scripts/fig_back1.py [<operator_dir> <runs_dir> <data_dir> <out_dir>]
    defaults: writer/operator  writer/work/runs/final  data  writer/figs
    run with NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1.

The *.py of <operator_dir> are copied to writer/work/tmp_fb1/op/ and imported from there (scripts/replay.py load_operator), so
that nothing is written in the operator directory. Numbers go to writer/work/fig_back1.txt (printed as well).

Quantities are taken from <runs_dir>/wNN/internals.pkl (objects o, scores S, places pl, geo, regions, LOG) where they are saved;
the rest is computed by the operator's own functions with the arguments operator.py / groups.py give them:
  J (octave 0)   detect.field, detect.breast_mask, detect._fit, detect.anamorphosis(c, mm, erode=30): the first lines of
                 detect.grains (J is not returned by grains); used for display only.
  f_groups       groups.disc_areas, groups.best_discs (first greedy step of groups.regions: its argmin is the centre point of the
                 best group); per-cell map: groups.best_discs called with groups.RADII and groups.THS temporarily set to the one
                 cell (r, s), and the number of tests log10(7*11) added back (best_discs counts n(s)*#radii*#thresholds).
  f_registration temporal.thin / register / register_exams (landmarks at the level chosen), temporal.nipple, temporal.carry.
  f_wasthere     temporal.register_exams, temporal.Pair(R, Q, reg).group(c, r, s) with c, r, s as operator.answer computes them;
                 the selection of the members / traces and the matching edges repeat the lines of Pair.group / temporal._distinct
                 (scipy maximum_bipartite_matching on the same edge matrix); its size is checked against nu.
"""
import sys, os, glob, json, pickle, math, shutil
sys.dont_write_bytecode = True
import numpy as np
from scipy import ndimage as ndi
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker
from matplotlib.patches import Circle
from matplotlib.lines import Line2D

HERE = os.path.dirname(os.path.abspath(__file__)); WRITER = os.path.dirname(HERE); ROOT = os.path.dirname(WRITER)
sys.path.insert(0, HERE)
import replay                                                     # load_operator (read only)

TXT = os.path.join(WRITER, 'work', 'fig_back1.txt')
SCRATCH = os.path.join(WRITER, 'work', 'tmp_fb1', 'op')
CM = 1/2.54; DPI = 200
plt.rcParams.update({'font.family': 'sans-serif', 'font.size': 6.5, 'axes.linewidth': 0.5, 'xtick.major.width': 0.5,
                     'ytick.major.width': 0.5, 'xtick.major.size': 2, 'ytick.major.size': 2, 'legend.fontsize': 5.5,
                     'axes.labelsize': 6.5, 'xtick.labelsize': 5.5, 'ytick.labelsize': 5.5})
LN7 = math.log(7.0)
OUT = []


def say(*a):
    s = ' '.join(str(x) for x in a); print(s); OUT.append(s)


def load_op(opdir):
    os.makedirs(SCRATCH, exist_ok=True)
    for f in glob.glob(os.path.join(SCRATCH, '*.py')): os.remove(f)
    for f in glob.glob(os.path.join(opdir, '*.py')): shutil.copy(f, SCRATCH)
    return replay.load_operator(SCRATCH)


def internals(runs, w):
    return pickle.load(open(os.path.join(runs, w, 'internals.pkl'), 'rb'))


def colidx(runs):
    cj = json.load(open(os.path.join(runs, 'columns.json')))
    return {c: i for i, c in enumerate(cj['COLS'])}


def jimage(a, px):
    """J of octave 0 and the breast mask, in the coordinates of the full image (NaN / False outside the crop of grains)."""
    import detect
    r0, r1, c0, c1 = detect.field(a)
    b = a[r0:r1, c0:c1].astype(np.float32)
    m = detect.breast_mask(b, px); ys, xs = np.nonzero(m)
    q = 2**detect.N_OCT
    y0, y1 = detect._fit(ys.min(), ys.max()+1, b.shape[0], q); x0, x1 = detect._fit(xs.min(), xs.max()+1, b.shape[1], q)
    J, S, _ = detect.anamorphosis(b[y0:y1, x0:x1], m[y0:y1, x0:x1], erode=30)
    Jf = np.full(a.shape, np.nan, np.float32); Jf[r0+y0:r0+y1, c0+x0:c0+x1] = J
    Mf = np.zeros(a.shape, bool); Mf[r0:r1, c0:c1] = m
    return Jf, Mf, (r0+y0, c0+x0)


def target(data, w, n):
    t = np.load(os.path.join(data, w, n+'_target.npz'))
    return t['mc_mask'], t['region_mask']


def show(ax, img, y0, y1, x0, x1, lo=None, hi=None, bin_=1, pct=(1, 99.5)):
    X0, X1, Y0, Y1 = x0, x1, y0, y1
    y0, x0 = max(y0, 0), max(x0, 0); y1, x1 = min(y1, img.shape[0]), min(x1, img.shape[1])
    p = img[y0:y1, x0:x1].astype(np.float32)
    if bin_ > 1:
        H, W = p.shape[0]//bin_*bin_, p.shape[1]//bin_*bin_
        p = np.nanmean(p[:H, :W].reshape(H//bin_, bin_, W//bin_, bin_), (1, 3)); y1, x1 = y0+H, x0+W
    v = p[np.isfinite(p)]
    if lo is None: lo, hi = np.percentile(v, pct)
    ax.imshow(p, cmap='gray', interpolation='nearest', vmin=lo, vmax=hi, extent=(x0-0.5, x1-0.5, y1-0.5, y0-0.5))
    ax.set_xlim(X0-0.5, X1-0.5); ax.set_ylim(Y1-0.5, Y0-0.5); ax.set_xticks([]); ax.set_yticks([]); ax.set_facecolor('k')
    return lo, hi


def scalebar(ax, px, mm, loc='ll', color='w', fs=5.5):
    x0, x1 = ax.get_xlim(); y1, y0 = ax.get_ylim(); W = x1-x0; H = y1-y0; L = mm/px
    xa = x0+0.05*W if loc[1] == 'l' else x1-0.05*W-L; ya = y1-0.06*H if loc[0] == 'l' else y0+0.06*H
    ax.plot([xa, xa+L], [ya, ya], color=color, lw=1.5, solid_capstyle='butt')
    ax.text(xa+L/2, ya-0.015*H, f'{mm:g} mm', color=color, ha='center', va='bottom', fontsize=fs)


def contour(ax, mask, y0, y1, x0, x1, color, lw=0.4, ls='-'):
    sub = mask[y0:y1, x0:x1]
    if sub.any() and not sub.all():
        ax.contour(np.arange(x0, x1), np.arange(y0, y1), sub.astype(float), [0.5], colors=[color], linewidths=lw, linestyles=ls)


def letter(ax, s, color='k', inside=False):
    if inside:
        ax.text(0.03, 0.97, s, transform=ax.transAxes, color=color, fontsize=7.5, fontweight='bold', va='top', ha='left')
    else:
        ax.text(-0.02, 1.01, s, transform=ax.transAxes, color='k', fontsize=7.5, fontweight='bold', va='bottom', ha='right')


def to_px(P, geo, px):
    """nipple-frame points (mm) of an image -> pixel (y, x) of the full image (inverse of temporal.points)."""
    import temporal
    nip, side = temporal.nipple(geo['d'] > 0, geo['q'])
    return (np.asarray(P, float).reshape(-1, 2)*np.array([1.0, side])+nip)/px-0.5+np.array(geo['off'], float)


# ------------------------------------------------------------------------------------------------------------------------
def fig_groups(op, runs, data, out, w='w25', n='CC_recent'):
    import groups, detect
    C = colidx(runs); z = internals(runs, w); r = z[n]; px = float(z['px'][n])
    o, S, geo = r['o'], r['S'], r['geo']; regs = r['regions']
    a = np.load(os.path.join(data, w, n+'.npy')); mc, rm = target(data, w, n)
    J, M, off_j = jimage(a, px)
    say(f'== f_groups: {w} {n}, px {px} mm; J offset {off_j} == geo off {tuple(geo["off"])}: {tuple(off_j) == tuple(geo["off"])}')
    # the points of the group tests, as operator.analyse selects them
    Z = geo['d'] >= op.D_ZONE; q = geo['q']; off = np.array(geo['off'], float)
    g = (S >= op.S_GROUP) & (o[:, C['dskin']] >= op.D_ZONE); gi = np.nonzero(g)[0]
    P = (o[g][:, :2]-off+0.5)*px; SP = S[g]
    areas = groups.disc_areas(Z, q, tuple(groups.RADII)+(groups.RLOC,))
    res = groups.best_discs(P, SP, Z, q, areas, local=True)
    j = int(np.argmin(res[:, 0])); lp, rr, ss, kk, mu = res[j]
    g0 = regs[0]
    say(f'objects {len(o)}, with S >= -3: {int((S >= -3).sum())}, points of the tests (S >= -3, dskin >= 6 mm): {len(P)}; zone |Z| = {Z.sum()*q*q:.0f} mm2')
    say(f'score classes of the points: S >= ln7: {int((SP >= LN7).sum())}, 0 <= S < ln7: {int(((SP >= 0) & (SP < LN7)).sum())}, -3 <= S < 0: {int((SP < 0).sum())}')
    for i, t in enumerate(regs):
        tin = bool(rm[int(round(t['cy'])), int(round(t['cx']))])
        say(f'group {i+1}: centroid px ({t["cy"]:.0f}, {t["cx"]:.0f}), -log10 NFA = {t["score"]:.2f}, r = {t["r"]} mm, s = {t["s"]}, k = {t["k"]}, '
            f'mu = {t["mu"]:.3f}, members (cal, mu1<=1) = {len(t["cal"])}, mu1 = {t["mu1"]:.3f}, reach rd = {t["rd"]:.2f} mm, centroid in target region: {tin}')
    say(f'first greedy step (groups.best_discs on all points): centre point px ({o[gi[j],0]:.0f}, {o[gi[j],1]:.0f}), log10 NFA = {lp:.3f} '
        f'(saved group 1: {-g0["score"]:.3f}), r = {rr}, s = {ss}, k = {int(kk)}, mu = {mu:.3f}')
    # per-cell map at the centre point: best_discs restricted to one (r, s)
    R0, T0 = groups.RADII, groups.THS; ntest = math.log10(len(R0)*len(T0))
    L = np.full((len(R0), len(T0)), np.nan); K = np.zeros((len(R0), len(T0)), int); MU = np.full((len(R0), len(T0)), np.nan)
    Lg = np.full((len(R0), len(T0)), np.nan)
    from scipy.spatial import cKDTree
    tr = cKDTree(P)
    try:
        for a_, rad in enumerate(R0):
            for b_, s in enumerate(T0):
                K[a_, b_] = int((SP[tr.query_ball_point(P[j], rad)] >= s).sum()) if SP[j] >= s else 0
                groups.RADII, groups.THS = (rad,), (s,)
                rr_ = groups.best_discs(P, SP, Z, q, areas, local=True)[j]
                rg_ = groups.best_discs(P, SP, Z, q, areas, local=False)[j]
                if np.isfinite(rr_[1]):
                    L[a_, b_] = rr_[0]+ntest; MU[a_, b_] = rr_[4]; Lg[a_, b_] = rg_[0]+ntest
    finally:
        groups.RADII, groups.THS = R0, T0
    ia, ib = R0.index(rr), T0.index(ss)
    say(f'per-cell map at the centre point: min log10 NFA = {np.nanmin(L):.3f} at r = {R0[np.unravel_index(np.nanargmin(L), L.shape)[0]]}, '
        f's = {T0[np.unravel_index(np.nanargmin(L), L.shape)[1]]}; chosen cell value {L[ia, ib]:.3f} (best_discs {lp:.3f})')
    say('-log10 NFA per (radius rows, threshold columns), both nulls (max of P_g, P_l); "  ." = k < 3 or centre below s')
    say('      s:' + ''.join(f'{s:7.1f}' for s in T0))
    for a_, rad in enumerate(R0): say(f'r={rad:4.1f}  ' + ''.join(f'{-v:7.2f}' if np.isfinite(v) else '      .' for v in L[a_]))
    say('k (points of score >= s in D(c, r), centre included; 0 = centre below s)')
    for a_, rad in enumerate(R0): say(f'r={rad:4.1f}  ' + ''.join(f'{v:7d}' for v in K[a_]))
    say('-log10 NFA with the global null only (P_g): the local null raises the NFA where it is the max')
    for a_, rad in enumerate(R0): say(f'r={rad:4.1f}  ' + ''.join(f'{-v:7.2f}' if np.isfinite(v) else '      .' for v in Lg[a_]))
    say(f'mu (larger of the expected counts under the two nulls) at the chosen cell: {MU[ia, ib]:.3f}')

    # ---- figure
    fig = plt.figure(figsize=(16*CM, 13.2*CM))
    ys, xs = np.nonzero(M); by0, by1 = max(ys.min()-40, 0), min(ys.max()+40, a.shape[0]); bx0, bx1 = max(xs.min()-40, 0), min(xs.max()+40, a.shape[1])
    hgt = 0.90; wa = hgt*13.2/16*(bx1-bx0)/(by1-by0)
    ax = fig.add_axes([0.01, 0.06, wa, hgt])
    Jm = np.where(M, J, np.nan)
    show(ax, Jm, by0, by1, bx0, bx1, bin_=4, pct=(0.5, 99.8))
    ax.set_facecolor('k')
    gy = off[0]+np.arange(Z.shape[0])*detect.GRID+detect.GRID/2-0.5; gx = off[1]+np.arange(Z.shape[1])*detect.GRID+detect.GRID/2-0.5
    ax.contour(gx, gy, Z.astype(float), [0.5], colors=['#00e5ff'], linewidths=0.6, linestyles='--')
    contour(ax, rm, by0, by1, bx0, bx1, '#ffd400', lw=0.7)
    sel = S >= -3
    cls = [(S >= LN7, '#ff2020', 'S ≥ ln 7'), ((S >= 0) & (S < LN7), '#ff9f1a', '0 ≤ S < ln 7'), ((S >= -3) & (S < 0), '#4da6ff', '−3 ≤ S < 0')]
    for m_, col, lab in cls[::-1]:
        ax.plot(o[sel & m_, 1], o[sel & m_, 0], 'o', ms=1.8, mew=0, color=col, label=lab)
    for i, t in enumerate(regs):
        ax.add_patch(Circle((t['cx'], t['cy']), t['r']/px, fill=False, ec='#7CFC00', lw=0.8))
        ax.text(t['cx']+t['r']/px+25, t['cy'], f'{t["score"]:.1f}', color='#7CFC00', fontsize=6, va='center', ha='left', fontweight='bold')
    scalebar(ax, px, 20, loc='lr')
    letter(ax, '(a)', 'w', inside=True)
    hs = [Line2D([], [], ls='', marker='o', ms=2.5, mew=0, color=c, label=l) for _, c, l in cls]
    hs += [Line2D([], [], color='#00e5ff', ls='--', lw=0.7, label='zone (≥ 6 mm)'), Line2D([], [], color='#ffd400', lw=0.7, label='target region'),
           Line2D([], [], color='#7CFC00', lw=0.8, label='group disc, −log$_{10}$NFA')]
    ax.legend(handles=hs, loc='upper right', frameon=True, facecolor='k', edgecolor='none', labelcolor='w', fontsize=5, borderpad=0.3,
              handlelength=1.4, framealpha=0.6)
    # (b) zoom on the best group: J, members, tested disc D(c, r) about the centre point, centroid, paint
    cy, cx = o[gi[j], 0], o[gi[j], 1]; hw = 12.5/px
    zy0, zy1, zx0, zx1 = int(cy-hw), int(cy+hw), int(cx-hw), int(cx+hw)
    xb = wa+0.06; sb = 0.47; axb = fig.add_axes([xb, 0.96-sb, sb*13.2/16, sb])
    show(axb, J, zy0, zy1, zx0, zx1, pct=(0.5, 99.7))
    contour(axb, mc, zy0, zy1, zx0, zx1, '#ff40ff', lw=0.35)
    contour(axb, rm, zy0, zy1, zx0, zx1, '#ffd400', lw=0.6)
    inz = sel & (np.abs(o[:, 0]-cy) < hw) & (np.abs(o[:, 1]-cx) < hw)
    mem = gi[(np.hypot(*(P-P[j]).T) <= rr) & (SP >= ss)]
    oth = inz & ~np.isin(np.arange(len(o)), mem)
    axb.plot(o[oth, 1], o[oth, 0], 'o', ms=3, mfc='none', mec='#4da6ff', mew=0.5)
    axb.plot(o[mem, 1], o[mem, 0], 'o', ms=3.5, mfc='none', mec='#ff2020', mew=0.7)
    axb.add_patch(Circle((cx, cy), rr/px, fill=False, ec='#7CFC00', lw=0.8))
    axb.plot([cx], [cy], 'x', color='#7CFC00', ms=4, mew=0.8)
    axb.plot([g0['cx']], [g0['cy']], '+', color='#ffd400', ms=5, mew=0.8)
    scalebar(axb, px, 5)
    letter(axb, '(b)', 'w', inside=True)
    say(f'(b) window px rows {zy0}-{zy1}, cols {zx0}-{zx1} (25 mm); members in D(c, r) with S >= s: {len(mem)} (k = {int(kk)}); '
        f'other objects S >= -3 in window: {int(oth.sum())}; paint pixels in window: {int(mc[zy0:zy1, zx0:zx1].sum())}')
    # (c) map
    axc = fig.add_axes([xb+0.035, 0.07, 0.36, 0.32])
    V = -L
    im = axc.imshow(V, cmap='viridis', origin='lower', aspect='auto', interpolation='nearest', vmin=np.nanmin(V) if np.nanmin(V) > -2 else -2,
                    vmax=np.nanmax(V))
    for a_ in range(len(R0)):
        for b_ in range(len(T0)):
            if K[a_, b_] > 0:
                c_ = 'k' if (not np.isfinite(V[a_, b_]) or V[a_, b_] > np.nanmax(V)*0.6) else 'w'
                axc.text(b_, a_, str(K[a_, b_]), ha='center', va='center', fontsize=4.5, color=c_)
    axc.add_patch(plt.Rectangle((ib-0.5, ia-0.5), 1, 1, fill=False, ec='#ff2020', lw=1.0))
    axc.set_xticks(range(len(T0))); axc.set_xticklabels([f'{s:g}' for s in T0])
    axc.set_yticks(range(len(R0))); axc.set_yticklabels([f'{r_:g}' for r_ in R0])
    axc.set_xlabel('threshold s'); axc.set_ylabel('radius r (mm)')
    cb = fig.colorbar(im, ax=axc, fraction=0.05, pad=0.02); cb.set_label('−log$_{10}$ NFA', fontsize=6); cb.ax.tick_params(labelsize=5)
    axc.set_facecolor('#dddddd')
    if (K == 0).any():
        cols_ = np.nonzero((K == 0).all(0))[0]
        if len(cols_): axc.text((cols_[0]+len(T0)-1)/2, (len(R0)-1)/2, 'centre point\nbelow s', ha='center', va='center', fontsize=5.5, color='#555555')
    letter(axc, '(c)')
    fig.savefig(os.path.join(out, 'f_groups.png'), dpi=DPI); plt.close(fig)
    return dict(j=j)


# ------------------------------------------------------------------------------------------------------------------------
def landmarks(temporal, R, Q, area):
    reg = temporal.register_exams(R['P'], R['S'], Q['P'], Q['S'], area)
    a = R['S'] >= reg['level']; b = Q['S'] >= reg['level']
    Lr = temporal.thin(R['P'][a], R['S'][a]); Lq = temporal.thin(Q['P'][b], Q['S'][b])
    return reg, Lr, Lq


def outline(temporal, geo, P=None):
    """breast boundary cells in the nipple frame of the image (temporal.breast_points)."""
    M = geo['d'] > 0; G, _ = temporal.breast_points(geo)
    return G[(M & ~ndi.binary_erosion(M))[M]]


def fig_registration(op, runs, data, out, pick=None):
    import temporal
    women = sorted(os.path.basename(d) for d in glob.glob(os.path.join(runs, 'w*')))
    rows = []
    for w in women:
        z = internals(runs, w)
        for n, Lg in sorted(z['LOG'].items()):
            if Lg['reg'] is None: rows.append((w, n, np.nan, 0, 0.0, 0.0)); continue
            nfa, m, al, t = Lg['reg']; rows.append((w, n, nfa, m, np.rad2deg(al), float(np.hypot(*t))))
    nf = np.array([r_[2] for r_ in rows])
    say(f'== f_registration: own pairs in LOG: {len(rows)} (no registration: {int(np.isnan(nf).sum())}); NFA_reg <= 1: {int((nf <= 1).sum())}, '
        f'<= 0.01: {int((nf <= 0.01).sum())}, <= 1e-3: {int((nf <= 1e-3).sum())}; median log10 NFA_reg = {np.nanmedian(np.log10(nf)):.2f}')
    cand = [r_ for r_ in rows if r_[2] <= 1e-3]
    say('pairs with NFA_reg <= 1e-3 (displacement at 60 mm from the nipple = 60 |alpha| + |t|):')
    for r_ in cand: say(f'  {r_[0]} {r_[1]}: NFA {r_[2]:.2e}, m {r_[3]}, rotation {r_[4]:.0f} deg, |t| {r_[5]:.1f} mm, displacement {60*np.deg2rad(abs(r_[4]))+r_[5]:.1f} mm')
    if pick is None:
        best = max(cand, key=lambda r_: 60*np.deg2rad(abs(r_[4]))+r_[5]); w, n = best[0], best[1]
    else: w, n = pick
    nq_ = n.replace('recent', 'prior')
    z = internals(runs, w); R = dict(z[n]['pl']); Q = dict(z[nq_]['pl']); R['geo'] = z[n]['geo']; Q['geo'] = z[nq_]['geo']
    pr, pq = float(z['px'][n]), float(z['px'][nq_])
    area = temporal.breast_area(Q['geo'])
    reg, Lr, Lq = landmarks(temporal, R, Q, area)
    rr = temporal.register(Lr, Lq, area)
    p = min(1.0, len(Lq)*np.pi*temporal.RES**2/max(area, 1.0))
    Cq = temporal.carry(Lq, reg)
    D = np.hypot(Lr[:, None, 0]-Cq[None, :, 0], Lr[:, None, 1]-Cq[None, :, 1]); jn = D.argmin(1); ok = D.min(1) <= temporal.RES
    say(f'chosen: {w} {n} / {nq_} (largest displacement at 60 mm among NFA_reg <= 1e-3); px {pr}, {pq} mm')
    say(f'register_exams: level {reg["level"]:.3f}, m = {reg["m"]}, n_r = {len(Lr)}, n_q = {len(Lq)}, prior breast area {area:.0f} mm2, '
        f'p = {p:.4f}, NFA_reg = {reg["nfa"]:.3e} (LOG {z["LOG"][n]["reg"][0]:.3e}; register x 3 levels: {3*rr["nfa"]:.3e}), '
        f'rotation {np.rad2deg(reg["alpha"]):.0f} deg, shift t = ({reg["t"][0]:.2f}, {reg["t"][1]:.2f}) mm, |t| = {np.hypot(*reg["t"]):.2f} mm')
    say(f'matched landmarks after carry (within RES = {temporal.RES} mm): {int(ok.sum())}; residuals (mm): {np.round(D.min(1)[ok], 2).tolist()}')
    nipR = to_px(np.zeros((1, 2)), R['geo'], pr)[0]; nipQ = to_px(np.zeros((1, 2)), Q['geo'], pq)[0]
    say(f'nipple (operator, temporal.nipple) px: recent ({nipR[0]:.0f}, {nipR[1]:.0f}), prior ({nipQ[0]:.0f}, {nipQ[1]:.0f})')
    Bd = Lr - Cq[jn]
    # ---- figure
    fig = plt.figure(figsize=(16*CM, 13.0*CM))
    imgs = []
    for k_, (nm, pp, geo, Lm, nip) in enumerate(((n, pr, R['geo'], Lr, nipR), (nq_, pq, Q['geo'], Lq, nipQ))):
        a = np.load(os.path.join(data, w, nm+'.npy'))
        import detect
        r0, r1, c0, c1 = detect.field(a); m = np.zeros(a.shape, bool); m[r0:r1, c0:c1] = detect.breast_mask(a[r0:r1, c0:c1].astype(np.float32), pp)
        imgs.append((a, m))
    ext = []
    for a, m in imgs:
        ys, xs = np.nonzero(m); ext.append((ys.min(), ys.max(), xs.min(), xs.max()))
    H = max(e[1]-e[0] for e in ext)+80; Wd = max(e[3]-e[2] for e in ext)+80
    hgt = 0.58; wa = hgt*13.0/16*Wd/H
    for k_, ((a, m), (nm, pp, geo, Lm, nip)) in enumerate(zip(imgs, ((n, pr, R['geo'], Lr, nipR), (nq_, pq, Q['geo'], Lq, nipQ)))):
        ax = fig.add_axes([0.01+k_*(wa+0.01), 0.40, wa, hgt])
        e = ext[k_]; cy = (e[0]+e[1])//2; cx = (e[2]+e[3])//2
        y0, x0 = max(int(cy-H/2), 0), max(int(cx-Wd/2), 0)
        v = a[m].astype(float); lo, hi = np.percentile(v, (0.5, 99.8))
        show(ax, np.where(m, a, lo).astype(float), y0, y0+H, x0, x0+Wd, lo=lo, hi=hi, bin_=4)
        Lp = to_px(Lm, geo, pp)
        ax.plot(Lp[:, 1], Lp[:, 0], 'o' if k_ == 0 else 's', ms=4, mfc='none', mec='#ff2020' if k_ == 0 else '#20a8ff', mew=0.9)
        ax.plot([nip[1]], [nip[0]], '*', ms=7, color='#ffd400', mec='k', mew=0.3)
        scalebar(ax, pp, 20, loc='lr' if np.load(os.path.join(data, w, nm+'.npy'))[:, :50].mean() > a[:, -50:].mean() else 'll')
        letter(ax, '(a)' if k_ == 0 else '(b)', 'w', inside=True)
        ax.text(0.5, 0.005, ('recent ' if k_ == 0 else 'prior ')+nm.split('_')[0], transform=ax.transAxes, color='w', ha='center', va='bottom', fontsize=5.5)
    # (c), (d) nipple frame of the recent image
    oR = outline(temporal, R['geo']); oQ = outline(temporal, Q['geo'])
    xc = 0.01+2*(wa+0.01)+0.075; wc = (0.99-xc-0.02)/2
    allp = np.r_[oR, oQ, temporal.carry(oQ, reg)]; sideR = temporal.nipple(R['geo']['d'] > 0, R['geo']['q'])[1]
    for k_ in range(2):
        ax = fig.add_axes([xc+k_*(wc+0.02), 0.43, wc, 0.54])
        Pq_ = Lq if k_ == 0 else Cq; oq = oQ if k_ == 0 else temporal.carry(oQ, reg)
        ax.plot(oR[:, 1], oR[:, 0], 'o', color='#ff9090', ms=0.6, mew=0)
        ax.plot(oq[:, 1], oq[:, 0], 'o', color='#70c8e8', ms=0.6, mew=0)
        if k_ == 1:
            for i in range(len(Lr)):
                ax.add_patch(Circle((Lr[i, 1], Lr[i, 0]), temporal.RES, fc='#b8f0b8' if ok[i] else 'none', ec='#2ca02c' if ok[i] else '#999999', lw=0.6, zorder=1))
                if ok[i]: ax.plot([Lr[i, 1], Cq[jn[i], 1]], [Lr[i, 0], Cq[jn[i], 0]], '-', color='#2ca02c', lw=0.8)
        ax.plot(Lr[:, 1], Lr[:, 0], 'o', ms=1.6, color='#d00000', mew=0, label=f'recent ({len(Lr)})', zorder=3)
        ax.plot(Pq_[:, 1], Pq_[:, 0], 's', ms=1.6, color='#0070c0', mew=0, label=f'prior ({len(Lq)})', zorder=3)
        ax.plot([0], [0], '*', ms=6, color='#ffd400', mec='k', mew=0.3)
        ax.set_aspect('equal', adjustable='box')
        xl = (allp[:, 1].min()-3, allp[:, 1].max()+3); ax.set_xlim(xl if sideR > 0 else xl[::-1]); ax.set_ylim(allp[:, 0].max()+3, allp[:, 0].min()-3)
        ax.set_xlabel('x, nipple frame (mm)')
        if k_ == 0: ax.set_ylabel('y, nipple frame (mm)', labelpad=1)
        else: ax.set_yticklabels([])
        letter(ax, '(c)' if k_ == 0 else '(d)')
        if k_ == 0: ax.legend(loc='lower left', frameon=False, handletextpad=0.2, borderaxespad=0.2, markerscale=2)
        else:
            ax.text(0.03, 0.03, f'm = {reg["m"]}\nα = {np.rad2deg(reg["alpha"]):.0f}°, |t| = {np.hypot(*reg["t"]):.1f} mm\nNFA$_{{reg}}$ = {reg["nfa"]:.1e}',
                    transform=ax.transAxes, fontsize=5.5, va='bottom')
    # (e) histogram
    ax = fig.add_axes([0.08, 0.07, 0.88, 0.24])
    lv = np.log10(nf[np.isfinite(nf)])
    bins = np.arange(np.floor(lv.min()), np.ceil(lv.max())+0.5, 0.5)
    ax.hist(lv, bins=bins, color='#777777', ec='w', lw=0.3, label=f'own pairs (n = {len(lv)})')
    mt = os.path.join(WRITER, 'work', 'm_time.txt')
    ax.axvline(0, color='#d00000', lw=0.8, ls='--'); ax.axvline(-2, color='#0070c0', lw=0.8, ls='--')
    ax.text(0.05, ax.get_ylim()[1]*0.95, 'EPS_GROUP = 1', color='#d00000', fontsize=5.5, va='top')
    ax.text(-1.95, ax.get_ylim()[1]*0.95, 'EPS_NEW = 0.01', color='#0070c0', fontsize=5.5, va='top')
    ax.axvline(np.log10(reg['nfa']), color='k', lw=0.6, ymax=0.3); ax.text(np.log10(reg['nfa']), ax.get_ylim()[1]*0.33, f'{w} {n.split("_")[0]}', fontsize=5, ha='center')
    ax.set_xlabel('log$_{10}$ NFA$_{reg}$'); ax.set_ylabel('pairs (view, woman)')
    ax.legend(loc='upper left', frameon=False)
    letter(ax, '(e)')
    say(f'histogram (e): log10 NFA_reg from {lv.min():.2f} to {lv.max():.2f}; foreign pairs overlaid: no (m_time.txt present: {os.path.exists(mt)})')
    fig.savefig(os.path.join(out, 'f_registration.png'), dpi=DPI); plt.close(fig)
    return w, n


# ------------------------------------------------------------------------------------------------------------------------
def wasthere_case(temporal, runs, w, n, yx):
    z = internals(runs, w); nq_ = n.replace('recent', 'prior')
    R = dict(z[n]['pl']); Q = dict(z[nq_]['pl']); R['geo'] = z[n]['geo']; Q['geo'] = z[nq_]['geo']
    pr, pq = float(z['px'][n]), float(z['px'][nq_])
    reg = temporal.register_exams(R['P'], R['S'], Q['P'], Q['S'], temporal.breast_area(Q['geo']))
    pair = temporal.Pair(R, Q, reg)
    regs = z[n]['regions']; i = int(np.argmin([np.hypot(g['cy']-yx[0], g['cx']-yx[1]) for g in regs])); g = regs[i]
    Pm = R['P'][g['mem']]; c = temporal.points(R['geo'], pr, [[g['cy'], g['cx']]])[0]
    r = max(g['r'], float(np.hypot(*(Pm-c).T).max())); s = g['s']
    un, t = pair.unchanged(c, r, s)
    logg = [e for e in z['LOG'][n]['groups'] if abs(e[0]-g['cy']) < 1e-6 and abs(e[1]-g['cx']) < 1e-6]
    # the members and traces as Pair.group selects them; the edges of temporal._distinct
    dR = np.hypot(R['P'][:, 0]-c[0], R['P'][:, 1]-c[1]) <= r; sR = (R['S'] >= s) & pair.inR; mem = np.nonzero(dR & sR)[0]
    tq = np.nonzero(Q['S'] >= temporal.S_TRACE)[0]; Pt = pair.Pq[tq]; rt = Q['rad'][tq]
    Pmm = R['P'][mem]; rm = R['rad'][mem]
    Dm = np.hypot(Pmm[:, None, 0]-Pt[None, :, 0], Pmm[:, None, 1]-Pt[None, :, 1])
    E = Dm-np.maximum(rm[:, None], rt[None, :]) <= temporal.RES
    mt = maximum_bipartite_matching(csr_matrix(E), perm_type='column') if E.any() else -np.ones(len(mem), int)
    edges = [(a_, int(b_)) for a_, b_ in enumerate(mt) if b_ >= 0]
    cq = temporal._rot(c.reshape(1, 2)-reg['t'], -reg['alpha'])[0]        # the centre carried back to the prior frame
    return dict(z=z, w=w, n=n, nq=nq_, R=R, Q=Q, pr=pr, pq=pq, reg=reg, g=g, gi=i, c=c, r=r, s=s, un=un, t=t, log=logg, mem=mem,
                tq=tq, Pt=Pt, rt=rt, E=E, edges=edges, cq=cq, cpx=to_px(c, R['geo'], pr)[0], cqpx=to_px(cq, Q['geo'], pq)[0])


def fig_wasthere(op, runs, data, out, cases=(('w09', 'CC_recent', (900, 194)), ('w25', 'CC_recent', (2100, 1234)),
                                              ('w38', 'CC_recent', (1855, 2885)))):
    import temporal
    say('== f_wasthere ==')
    FH = 15.2; fig = plt.figure(figsize=(16*CM, FH*CM))
    ww = 0.25; hh = ww*16/FH; pitch = hh+0.048
    for row, (w, n, yx) in enumerate(cases):
        d = wasthere_case(temporal, runs, w, n, yx); t = d['t']; g = d['g']
        lg = d['log'][0] if d['log'] else None
        same = lg is not None and lg[3] == d['un'] and all(np.isclose(lg[4][k], t[k]) for k in t)
        say(f'-- {w} {n}: group {d["gi"]+1} centroid px ({g["cy"]:.0f}, {g["cx"]:.0f}), -log10 NFA {g["score"]:.2f}, r {g["r"]} mm, s {g["s"]}, k_group {g["k"]}; '
            f'registration NFA {d["reg"]["nfa"]:.2e}, alpha {np.rad2deg(d["reg"]["alpha"]):.0f} deg, |t| {np.hypot(*d["reg"]["t"]):.1f} mm')
        say(f'   Pair.group(c, r = {d["r"]:.2f} mm, s = {d["s"]}): k {t["k"]}, nu {t["nu"]}, P_A {t["pa"]:.3g}, P_B {t["pb"]:.3g}, P_e {t["pe"]:.3g}, '
            f'P_c {t["pc"]:.3g}, pi {t["pi"]:.3f}, n_old {t["n_old"]}, n_new {t["n_new"]}, n_gone {t["n_gone"]}; '
            f'dismissed (P_e <= {temporal.ALPHA_E} and P_c > 0.5): {d["un"]}; same as saved LOG: {same}')
        say(f'   matching edges drawn: {len(d["edges"])} (= nu: {len(d["edges"]) == t["nu"]}); member radii r_i (mm): {np.round(d["R"]["rad"][d["mem"]], 2).tolist()}')
        R, Q, pr, pq = d['R'], d['Q'], d['pr'], d['pq']
        mc, rm = target(data, w, n); mcq, rmq = target(data, w, d['nq'])
        a = np.load(os.path.join(data, w, n+'.npy')); aq = np.load(os.path.join(data, w, d['nq']+'.npy'))
        J, _, _ = jimage(a, pr); Jq, _, _ = jimage(aq, pq)
        cpos = R['c'][d['mem']]; ext = np.hypot(*(cpos-d['cpx']).T).max()*pr+temporal.RES+R['rad'][d['mem']].max()
        hw_mm = float(np.clip(ext+1.5, 6.0, 10.0)); hw = hw_mm/pr; hwq = hw_mm/pq
        cy, cx = d['cpx']; y0, y1, x0, x1 = int(cy-hw), int(cy+hw), int(cx-hw), int(cx+hw)
        qy, qx = d['cqpx']; qy0, qy1, qx0, qx1 = int(qy-hwq), int(qy+hwq), int(qx-hwq), int(qx+hwq)
        say(f'   recent window px rows {y0}-{y1}, cols {x0}-{x1}; prior window rows {qy0}-{qy1}, cols {qx0}-{qx1} ({2*hw_mm:.0f} mm); '
            f'centre carried back to prior px ({qy:.0f}, {qx:.0f}); paint px in windows: recent {int(mc[y0:y1, x0:x1].sum())}, prior {int(mcq[qy0:qy1, qx0:qx1].sum())}; '
            f'target region in recent window: {bool(rm[y0:y1, x0:x1].any())}')
        sideR = temporal.nipple(R['geo']['d'] > 0, R['geo']['q'])[1]; sideQ = temporal.nipple(Q['geo']['d'] > 0, Q['geo']['q'])[1]
        yb = 0.975-hh-row*pitch
        # (a)
        ax = fig.add_axes([0.035, yb, ww, hh])
        show(ax, J, y0, y1, x0, x1, pct=(0.5, 99.7))
        contour(ax, mc, y0, y1, x0, x1, '#ff40ff', lw=0.35); contour(ax, rm, y0, y1, x0, x1, '#ffd400', lw=0.6)
        for i, k_ in enumerate(d['mem']):
            ax.add_patch(Circle((R['c'][k_, 1], R['c'][k_, 0]), (temporal.RES+R['rad'][k_])/pr, fill=False, ec='#ff5050', lw=0.5, ls=(0, (2, 1.5))))
        ax.plot(cpos[:, 1], cpos[:, 0], 'o', ms=2.5, mfc='none', mec='#ff2020', mew=0.7)
        ax.plot([cx], [cy], '+', color='#7CFC00', ms=5, mew=0.7)
        scalebar(ax, pr, 2)
        if row == 0: letter(ax, '(a)')
        ax.text(0.03, 0.97, f'{w} recent {n.split("_")[0]}', transform=ax.transAxes, color='w', fontsize=5.5, va='top')
        # (b)
        axb = fig.add_axes([0.035+ww+0.012, yb, ww, hh])
        show(axb, Jq, qy0, qy1, qx0, qx1, pct=(0.5, 99.7))
        if sideQ != sideR: axb.invert_xaxis()
        contour(axb, mcq, qy0, qy1, qx0, qx1, '#ff40ff', lw=0.35)
        tqp = Q['c'][d['tq']]; inw = (np.abs(tqp[:, 0]-qy) < hwq) & (np.abs(tqp[:, 1]-qx) < hwq)
        matched_t = np.zeros(len(d['tq']), bool); matched_t[[e[1] for e in d['edges']]] = True
        for j in np.nonzero(inw)[0]:
            col = '#00e5ff' if matched_t[j] else '#ffa500'
            if d['rt'][j] > 0: axb.add_patch(Circle((tqp[j, 1], tqp[j, 0]), d['rt'][j]/pq, fill=False, ec=col, lw=0.6))
            axb.plot([tqp[j, 1]], [tqp[j, 0]], 's', ms=2.5, mfc='none', mec=col, mew=0.7)
        axb.add_patch(Circle((qx, qy), d['r']/pq, fill=False, ec='#7CFC00', lw=0.5, ls=(0, (3, 2))))
        axb.plot([qx], [qy], '+', color='#7CFC00', ms=5, mew=0.7)
        scalebar(axb, pq, 2)
        if row == 0: letter(axb, '(b)')
        axb.text(0.03, 0.97, f'prior {n.split("_")[0]}', transform=axb.transAxes, color='w', fontsize=5.5, va='top')
        say(f'   prior traces (S >= -3) in the prior window: {int(inw.sum())}, with a body: {int((inw & (d["rt"] > 0)).sum())}, matched (edges): {int((inw & matched_t).sum())}')
        # (c) schematic, nipple frame of the recent image
        xc3 = 0.035+2*(ww+0.012)+0.05; axc = fig.add_axes([xc3, yb, ww, hh])
        Pm = R['P'][d['mem']]; rmm = R['rad'][d['mem']]; Pt, rt = d['Pt'], d['rt']; c = d['c']
        near = np.hypot(*(Pt-c).T) <= hw_mm*1.5
        for i in range(len(Pm)):
            axc.add_patch(Circle((Pm[i, 1], Pm[i, 0]), temporal.RES+rmm[i], fill=False, ec='#d00000', lw=0.5))
        for j in np.nonzero(near & (rt > 0))[0]:
            axc.add_patch(Circle((Pt[j, 1], Pt[j, 0]), temporal.RES+rt[j], fill=False, ec='#0070c0', lw=0.5, ls=(0, (2, 1.5))))
        for a_, b_ in d['edges']:
            axc.plot([Pm[a_, 1], Pt[b_, 1]], [Pm[a_, 0], Pt[b_, 0]], '-', color='k', lw=0.9)
        axc.plot(Pt[near, 1], Pt[near, 0], 's', ms=3, mfc='w', mec='#0070c0', mew=0.8)
        axc.plot(Pm[:, 1], Pm[:, 0], 'o', ms=3, color='#d00000', mew=0)
        axc.add_patch(Circle((c[1], c[0]), d['r'], fill=False, ec='#2ca02c', lw=0.5, ls=(0, (3, 2))))
        axc.set_aspect('equal')
        axc.set_xlim((c[1]-hw_mm, c[1]+hw_mm) if sideR > 0 else (c[1]+hw_mm, c[1]-hw_mm)); axc.set_ylim(c[0]+hw_mm, c[0]-hw_mm)
        axc.xaxis.set_major_locator(matplotlib.ticker.MultipleLocator(4)); axc.yaxis.set_major_locator(matplotlib.ticker.MultipleLocator(4))
        axc.set_xlabel('x, nipple frame (mm)', labelpad=1); axc.set_ylabel('y, nipple frame (mm)', labelpad=1)
        dec = 'dismissed' if d['un'] else 'kept'
        axc.text(1.03, 0.5, f'k = {t["k"]}, ν = {t["nu"]}\nP$_A$ = {t["pa"]:.1e}\nP$_B$ = {t["pb"]:.2g}\nP$_e$ = {t["pe"]:.1e}\n'
                 f'n$_{{old}}$ = {t["n_old"]}, n$_{{new}}$ = {t["n_new"]}\nn$_{{gone}}$ = {t["n_gone"]}, P$_c$ = {t["pc"]:.2g}\n{dec}',
                 transform=axc.transAxes, fontsize=5.5, va='center', ha='left')
        if row == 0: letter(axc, '(c)')
    fig.savefig(os.path.join(out, 'f_wasthere.png'), dpi=DPI); plt.close(fig)


def main():
    a = sys.argv[1:]
    opdir = os.path.abspath(a[0]) if len(a) > 0 else os.path.join(WRITER, 'operator')
    runs = os.path.abspath(a[1]) if len(a) > 1 else os.path.join(WRITER, 'work', 'runs', 'final')
    data = os.path.abspath(a[2]) if len(a) > 2 else os.path.join(ROOT, 'data')
    out = os.path.abspath(a[3]) if len(a) > 3 else os.path.join(WRITER, 'figs')
    only = a[4:] or ['groups', 'registration', 'wasthere']
    os.makedirs(out, exist_ok=True)
    op = load_op(opdir)
    say(f'operator {opdir} (copied to {SCRATCH}); runs {runs}; data {data}; figures {out}')
    if 'groups' in only: fig_groups(op, runs, data, out)
    if 'registration' in only: fig_registration(op, runs, data, out)
    if 'wasthere' in only: fig_wasthere(op, runs, data, out)
    open(TXT, 'w').write('\n'.join(OUT)+'\n')


if __name__ == '__main__':
    main()
