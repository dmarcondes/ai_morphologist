"""Pipeline figures of one frame, every panel computed with the operator's own functions (writer/operator/model.py).
usage: s40_pipeline_figures.py <frame id>   writes writer/figs/pipe_<frame>_{visible,thermal,inference}.pdf (+ .png at 110 dpi)"""
import os, sys
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[v] = '1'
import numpy as np
_ra = lambda a: a[0] if isinstance(a, tuple) else a   # ring_alignment returns (A, share inside) in the writer's operator
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
from matplotlib.collections import PatchCollection
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lib')); from common import *

plt.rcParams.update({'font.size': 8, 'axes.titlesize': 8, 'axes.labelsize': 8, 'xtick.labelsize': 7, 'ytick.labelsize': 7, 'legend.fontsize': 7})
fid = sys.argv[1]; FIGS = os.path.join(ROOT, 'writer/figs')
M = load_model(os.path.join(ROOT, 'writer/operator')); P = M.PARAMS; u = load(fid)
rgb, lwir, boxes, classes = u['rgb'], u['lwir'], u['boxes'], u['classes']; H, W = rgb.shape[:2]
K7 = 7; r7 = float(P['radii'][K7])

# ---------------------------------------------------------------- step 1, as M.statistics does it
radii = P['radii']; cv = M.Conv((H, W), int(2.5 * radii.max()) + 4)
Y = M.whiten(rgb); ch = [Y[..., c] for c in range(3)]; Ts = M.thermal_scalar(lwir); q0, q1 = P['q_tail']
e1, e2 = M.orientation_field(ch, P['sigma_v'], P['w_cap']); l1, l2 = M.line_field(ch, P['sigma_v'], P['w_cap'])
arc = P.get('ring_border', 'arc') == 'arc'; pm = 'constant' if arc else 'reflect'
FV = (cv.fft(e1 + l1, pm), cv.fft(e2 + l2, pm))
A_v = _ra(M.ring_alignment(cv, FV[0], FV[1], r7, P['ring_hw'], arc))
FT = cv.fft(Ts); a0, a1 = P['annulus']
def contrast(r):
    return np.abs(cv.corr(FT, ('d', r), lambda y, x, rr: rr <= r, True) - cv.corr(FT, ('a', r), lambda y, x, rr: (rr > a0 * r) & (rr <= a1 * r), True))
C_t = contrast(r7)
t1, t2 = M.orientation_field([Ts], P['sigma_t'], P['w_cap'])
FA = (cv.fft(t1, pm), cv.fft(t2, pm)); hw0, hw1 = P['ring_hw_t']
A_t = _ra(M.ring_alignment(cv, FA[0], FA[1], r7, max(hw0, hw1 * r7), arc))

fields = M.statistics(rgb, lwir, P)
Vmax = fields['V'].max(0); Thmax0 = fields['Th'].max(0)

# ---------------------------------------------------------------- registration: the body of M.registration, to keep E
def registration_energy(fields, P):
    rg = P['register']; smax = int(rg['smax']); V = fields['V']; F = fields['Th']
    Tv = M.peak_table({'V': V}, P)
    if len(Tv) < 5: return None, 0
    Tv = M.order_table(Tv, ['V'], P); Pv = dict(P, sensors=(('V',),), prior_a=P['prior_a'][:1], prior_q=P['prior_q'][:1], q_by_band=(False,))
    Lc, _ = M.mixture(M.evidences(Tv, ['V'], Pv)[0], Tv[:, 4].astype(int), Pv); ob, dec, _ = M.objects(Tv[:, :3], Lc, P['link'], Tv[:, 3]); sel = ob[:, 2] >= 0
    if sel.sum() < rg['min_answers']: return None, int(sel.sum())
    pts = np.round(ob[sel, :2]).astype(int); bands = Tv[dec, 4].astype(int)[sel]; H, W = F.shape[1:]
    Mb = [np.pad(F[a:b].max(0), smax, mode='constant', constant_values=0) for a, b in P['bands']]; E = np.zeros((2 * smax + 1, 2 * smax + 1))
    for (cy, cx), b in zip(pts, bands):
        cy = min(max(cy, 0), H - 1); cx = min(max(cx, 0), W - 1); E += Mb[b][cy:cy + 2 * smax + 1, cx:cx + 2 * smax + 1]
    S = np.arange(-smax, smax + 1); dy, dx = np.meshgrid(S, S, indexing='ij'); d = np.hypot(dy, dx); E = np.where(d <= smax, E, -np.inf)
    return E, int(sel.sum())
E, n_reg = registration_energy(fields, P)
t = M.registration(fields, P); smax = int(P['register']['smax'])
fields_r = dict(fields); fields_r['Th'] = M._translate(fields['Th'], t, smax)
T0 = M.peak_table(fields_r, P); names = list(fields_r)
out, d = M.infer(T0, names, (H, W), P, return_all=True)
T = d['T']; U = d['U']; Lc = d['Lc']; Ls = d['L_sensor']; rr = d['r']; d0 = d['d0']; P1 = d['p_pattern']

# ---------------------------------------------------------------- helpers
ap = np.array([c.startswith('ap') for c in classes], bool)
def draw_boxes(ax, color='w', found=None, lw=0.6):
    for j, b in enumerate(boxes):
        c = color if found is None else ('w' if found[j] else 'r')
        ax.add_patch(Rectangle((b[1] - 0.5, b[0] - 0.5), b[3] - b[1] + 1, b[2] - b[0] + 1, fill=False, ec=c, lw=lw, ls='--' if ap[j] else '-'))
def show(ax, im, title, **kw):
    h = ax.imshow(im, interpolation='nearest', **kw); ax.set_title(title); ax.axis('off'); return h
def cbar(fig, ax, h, **kw):
    c = fig.colorbar(h, ax=ax, fraction=0.046, pad=0.02, **kw); c.ax.tick_params(labelsize=6); return c
def save(fig, name):
    fig.tight_layout(pad=0.3, w_pad=1.2, h_pad=0.6)
    p = os.path.join(FIGS, 'pipe_%s_%s' % (fid, name)); fig.savefig(p + '.pdf'); fig.savefig(p + '.png', dpi=110); plt.close(fig); print('wrote', p + '.pdf/.png')
FW = 7.0; FH = 2 * FW / 3 * H / W + 0.55

# ---------------------------------------------------------------- figure: visible
fig, axs = plt.subplots(2, 3, figsize=(FW, FH)); a = axs.ravel()
show(a[0], rgb, '(a) visible image, targets'); draw_boxes(a[0])
show(a[1], np.clip((Y + 3) / 6, 0, 1), '(b) whitened colours [-3, 3]')
h = show(a[2], np.hypot(e1, e2), '(c) edge weight $w$ (nats)', cmap='magma', vmin=0, vmax=P['w_cap']); cbar(fig, a[2], h)
h = show(a[3], np.hypot(l1, l2), '(d) line weight (nats)', cmap='magma', vmin=0, vmax=P['w_cap']); cbar(fig, a[3], h)
m = float(np.percentile(np.abs(A_v), 99.9))
h = show(a[4], A_v, '(e) ring alignment $A(x, %.2f)$' % r7, cmap='RdBu_r', vmin=-m, vmax=m); cbar(fig, a[4], h)
h = show(a[5], Vmax, '(f) $V(x)$, max over $r$', cmap='viridis', vmin=0, vmax=float(np.percentile(Vmax, 99.95))); cbar(fig, a[5], h); draw_boxes(a[5])
save(fig, 'visible')

# ---------------------------------------------------------------- figure: thermal
fig, axs = plt.subplots(2, 3, figsize=(FW, FH)); a = axs.ravel()
show(a[0], lwir, '(a) thermal image, targets'); draw_boxes(a[0])
h = show(a[1], Ts, '(b) thermal scalar', cmap='gray'); cbar(fig, a[1], h)
h = show(a[2], C_t, '(c) disc contrast, $r=%.2f$' % r7, cmap='magma', vmin=0, vmax=float(np.percentile(C_t, 99.9))); cbar(fig, a[2], h)
m = float(np.percentile(np.abs(A_t), 99.9))
h = show(a[3], A_t, '(d) thermal ring alignment', cmap='RdBu_r', vmin=-m, vmax=m); cbar(fig, a[3], h)
h = show(a[4], Thmax0, '(e) $Th(x)$, unregistered', cmap='viridis', vmin=0, vmax=float(np.percentile(Thmax0, 99.95))); cbar(fig, a[4], h); draw_boxes(a[4])
ax = a[5]
if E is not None:
    Em = np.ma.masked_invalid(np.where(np.isfinite(E), E, np.nan))
    h = ax.imshow(Em, interpolation='nearest', cmap='viridis', extent=(-smax - 0.5, smax + 0.5, smax + 0.5, -smax - 0.5)); cbar(fig, ax, h)
    ax.plot(0, 0, 'o', ms=3, mfc='w', mec='k', mew=0.5); ax.plot(t[1], t[0], 'x', ms=6, color='r', mew=1.2)
    ax.set_title('(f) registration energy, $t=(%d,%d)$' % t); ax.set_aspect('equal'); ax.axis('off')
else:
    ax.text(0.5, 0.5, 'no registration\n(%d visible objects)' % n_reg, ha='center', va='center', transform=ax.transAxes); ax.set_title('(f) registration, $t=(0,0)$'); ax.axis('off')
save(fig, 'thermal')

# ---------------------------------------------------------------- figure: inference
near = np.array([box_dist(boxes, y, x).min() <= 2.0 for y, x in T[:, :2]]) if len(boxes) else np.zeros(len(T), bool)
fig, axs = plt.subplots(2, 3, figsize=(FW, FH)); a = axs.ravel()
ax = a[0]; show(ax, rgb, '(a) candidates (V cyan, Th orange)')
for k, col in ((0, 'c'), (1, 'orange')):
    s = T[:, 3] == k; hi = s & (Lc >= -2)
    ax.scatter(T[s & ~hi, 1], T[s & ~hi, 0], s=2, c=col, lw=0, alpha=0.8)
    ax.scatter(T[hi, 1], T[hi, 0], s=7, c=col, lw=0.25, edgecolors='k')
ax = a[1]
ax.scatter(U[~near, 0], U[~near, 1], s=2, c='0.6', lw=0, label='background')
ax.scatter(U[near, 0], U[near, 1], s=5, c='r', lw=0, label='at a box')
ax.set_xlabel('visible $U_V$ (nats)', labelpad=1); ax.set_ylabel('thermal $U_{Th}$ (nats)', labelpad=0); ax.set_title('(b) evidences per sensor')
ax.legend(loc='upper right', frameon=False, handletextpad=0.1, markerscale=2); ax.set_box_aspect(H / W)
ax = a[2]; bins = np.linspace(np.floor(Lc.min()) - 0.5, np.ceil(Lc.max()) + 0.5, 50)
ax.hist(Lc[~near], bins=bins, color='0.6', label='background'); ax.hist(Lc[near], bins=bins, color='r', alpha=0.7, label='at a box')
ax.set_yscale('log'); ax.set_xlabel('candidate log-odds $L_c$', labelpad=1); ax.set_title('(c) candidate log-odds'); ax.legend(frameon=False, loc='upper left'); ax.set_box_aspect(H / W)
ax = a[3]; show(ax, rgb, '(d) objects, sensor posterior'); s = Ls >= -3
pc = PatchCollection([Circle((x, y), r) for y, x, r in zip(out[s, 0], out[s, 1], rr[s])], cmap='plasma', facecolor='none', lw=1.0)
pc.set_array(1 / (1 + np.exp(-Ls[s]))); pc.set_clim(0, 1); ax.add_collection(pc); cbar(fig, ax, pc)
ax = a[4]; show(ax, rgb, '(e) spacing, $d_0$=%s, $P_1$=%s' % ('%.1f' % d0 if d0 is not None else '-', '%.2f' % P1 if P1 is not None else '-'))
fin = out[:, 2]; anc = Ls >= 0; adm = (Ls < 0) & (fin >= 0); rem = (Ls >= 0) & (fin < 0)
ax.plot(out[anc & ~rem, 1], out[anc & ~rem, 0], 'o', ms=3, mfc='lime', mec='k', mew=0.4, ls='none')
ax.plot(out[adm, 1], out[adm, 0], '^', ms=4, mfc='yellow', mec='k', mew=0.4, ls='none')
ax.plot(out[rem, 1], out[rem, 0], 'x', ms=5, color='r', mew=1.2, ls='none')
ans = out[fin >= 0]; found, used, tgt = match(boxes, ans)
ax = a[5]; show(ax, rgb, '(f) answer: %d points' % len(ans)); draw_boxes(ax, found=found, lw=0.8)
ax.plot(ans[used, 1], ans[used, 0], '+', ms=6, color='lime', mew=1.2, ls='none'); ax.plot(ans[~used, 1], ans[~used, 0], 'x', ms=5, color='yellow', mew=1.2, ls='none')
save(fig, 'inference')

e = errors(boxes, classes, out, 0.0)
print('%s (%s): t=%s  candidates=%d  objects=%d  anchors(L_sensor>=0)=%d  admitted=%d  removed=%d  d0=%s  P1=%s  answers=%d  errors(AP missed, AT missed, false)=%s  boxes=%d  registration objects=%d'
      % (fid, u['meta'].get('time_of_day'), t, len(T), len(out), int(anc.sum()), int(adm.sum()), int(rem.sum()), d0, P1, len(ans), e, len(boxes), n_reg))
print('  candidates with Lc >= -2: %d (at a box: %d); candidates at a box: %d; background candidates with Lc >= 0: %d' % ((Lc >= -2).sum(), (near & (Lc >= -2)).sum(), near.sum(), (~near & (Lc >= 0)).sum()))
for i in np.nonzero(fin >= 0)[0]:
    j = list(np.nonzero(fin >= 0)[0]).index(i)
    print('  answer y=%3d x=%3d r=%5.2f L_sensor=%+6.2f final=%+6.2f %s %s' % (out[i, 0], out[i, 1], rr[i], Ls[i], fin[i], 'found %s' % classes[tgt[j]] if used[j] else 'FALSE', 'admitted' if adm[i] else ''))
for j in np.nonzero(~found)[0]:
    b = boxes[j]; dd = np.hypot(out[:, 0] - (b[0] + b[2]) / 2, out[:, 1] - (b[1] + b[3]) / 2); k = int(np.argmin(dd))
    print('  missed %s box %s size %dx%d: nearest object %.1f px, L_sensor=%+.2f final=%+.2f' % (classes[j], b.astype(int), b[2] - b[0] + 1, b[3] - b[1] + 1, dd[k], Ls[k], fin[k]))
