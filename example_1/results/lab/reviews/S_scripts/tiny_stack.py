"""Stacked (averaged) test of the tiny painted strokes (d_eq < 0.2 mm) against displaced controls.
Read-only on the lab; writes to /tmp/revS/tiny/. Uses the stroke table /tmp/revS/stats/strokes.csv (paint_pass1.py).
Local standardisation is EXACT: z = (I - median_31x31) / (1.4826 * MAD_31x31), computed only on the patches needed."""
import os, sys
os.environ.setdefault('OMP_NUM_THREADS', '1'); os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
sys.dont_write_bytecode = True
LAB = '/lab'
import json, pickle
import numpy as np, pandas as pd
from scipy import ndimage as ndi
from numpy.lib.stride_tricks import sliding_window_view
from multiprocessing import Pool
sys.path.append(os.path.join(LAB, 'operators', 'final'))
from detect import field, breast_mask

OUT = '/tmp/revS/tiny'
R = 12          # patch half-size
H31 = 15        # half window of the local statistics
S8 = np.ones((3, 3), bool)
ANG = np.arange(8)*np.pi/4


def zpatch(I, cy, cx):
    """exact local-median / local-MAD z on the (2R+1)^2 patch centred at integer (cy, cx); None if off-image."""
    h = R+H31
    if cy-h < 0 or cx-h < 0 or cy+h+1 > I.shape[0] or cx+h+1 > I.shape[1]:
        return None
    crop = I[cy-h:cy+h+1, cx-h:cx+h+1].astype(np.float64)
    win = sliding_window_view(crop, (2*H31+1, 2*H31+1)).reshape(2*R+1, 2*R+1, -1)
    med = np.median(win, axis=-1)
    mad = np.median(np.abs(win-med[..., None]), axis=-1)*1.4826
    mad = np.where(mad > 0, mad, np.nan)
    return (crop[H31:-H31, H31:-H31]-med)/mad


def process(job):
    w, im, rows = job
    dd = os.path.join(LAB, 'data', w)
    px = float(json.load(open(os.path.join(dd, im+'.json')))['pixel_size_mm'])
    a = np.load(os.path.join(dd, im+'.npy'))
    t = np.load(os.path.join(dd, im+'_target.npz'))
    mcm = t['mc_mask'].astype(bool)
    r0, r1, c0, c1 = field(a)
    full = np.zeros(a.shape, bool); full[r0:r1, c0:c1] = breast_mask(a[r0:r1, c0:c1].astype(np.float32))
    dpaint = ndi.distance_transform_edt(~mcm)*px   # mm to nearest painted pixel
    lab, ns = ndi.label(mcm, structure=S8)
    out = []
    for r in rows:
        iy, ix = int(round(r['cy'])), int(round(r['cx']))
        rec = dict(w=w, im=im, k=int(r['k']), px=px)
        if r['d'] >= 0.3:   # polarity check only: z at stroke pixels
            zp = zpatch(a, iy, ix)
            if zp is None: continue
            sub = lab[iy-R:iy+R+1, ix-R:ix+R+1] == r['k']
            rec['z_med_paint'] = float(np.nanmedian(zp[sub])) if sub.any() else np.nan
            rec['z_centre'] = float(zp[R, R])
            out.append(rec); continue
        zp = zpatch(a, iy, ix)
        if zp is None: continue
        rec['patch'] = zp.astype(np.float32)
        ctr = []
        dpx = 3.0/px
        for th in ANG:
            y, x = int(round(iy+dpx*np.sin(th))), int(round(ix+dpx*np.cos(th)))
            if not (0 <= y < a.shape[0] and 0 <= x < a.shape[1]): continue
            if not full[y, x] or dpaint[y, x] < 1.5: continue
            zc = zpatch(a, y, x)
            if zc is not None: ctr.append(zc.astype(np.float32))
        rec['ctrl'] = np.array(ctr).reshape(-1, 2*R+1, 2*R+1)
        out.append(rec)
    return out


# ---------------------------------------------------------------- analysis
yy, xx = np.mgrid[-R:R+1, -R:R+1]
RAD = np.hypot(yy, xx)
D1 = RAD <= 1.0


def stat(p):   # p (..., 25, 25) -> centre, max within r<=1
    return p[..., R, R], np.nanmax(p[..., D1], axis=-1)


def radial(P):
    ri = np.rint(RAD).astype(int)
    return [float(np.nanmean(P[ri == k])) for k in range(9)]


def summarise(S, label):
    """S: list of records. Paired stroke-minus-own-controls differences; SE across strokes and cluster (woman) SE."""
    S = [s for s in S if len(s['ctrl'])]
    n = len(S)
    if n == 0: return None
    P = np.array([s['patch'] for s in S]); C = [s['ctrl'] for s in S]
    sc, sm = stat(P)
    cc = np.array([np.nanmean(stat(c)[0]) for c in C]); cm = np.array([np.nanmean(stat(c)[1]) for c in C])
    allc_m = np.concatenate([stat(c)[1] for c in C]); allc_c = np.concatenate([stat(c)[0] for c in C])
    women = np.array([s['w'] for s in S])

    def se(v): return float(np.nanstd(v, ddof=1)/np.sqrt(np.isfinite(v).sum())) if n > 1 else np.nan

    def cse(v):   # cluster-robust SE of the mean by woman
        u = np.unique(women)
        if len(u) < 2: return np.nan
        m = np.nanmean(v); g = np.array([np.nansum(v[women == x]-m) for x in u])
        return float(np.sqrt(len(u)/(len(u)-1)*np.sum(g**2))/np.isfinite(v).sum())
    res = dict(group=label, n=n, n_women=len(np.unique(women)), n_ctrl=len(allc_m))
    for nm, s_, c_, ac in (('centre', sc, cc, allc_c), ('max1', sm, cm, allc_m)):
        d = s_-c_
        res[nm] = dict(s=float(np.nanmean(s_)), s_se=se(s_), c=float(np.nanmean(ac)), c_se=se(c_),
                       diff=float(np.nanmean(d)), d_se=se(d), d_cse=cse(d))
    p95 = np.nanpercentile(allc_m, 95)
    res['frac_gt_p95'] = float(np.mean(sm > p95)); res['p95'] = float(p95)
    Pm = np.nanmean(P, 0); Cm = np.nanmean(np.concatenate(C), 0)
    res['rad_s'] = radial(Pm); res['rad_c'] = radial(Cm)
    res['Pm'] = Pm; res['Cm'] = Cm
    return res


def fmt_table(rs):
    L = ['| group | n (women) | n ctrl | centre z stroke | centre z ctrl | diff (SE; cl.SE) | diff/SE | max1 z stroke | max1 z ctrl | diff (SE; cl.SE) | diff/SE | frac>p95 ctrl |',
         '|---|---|---|---|---|---|---|---|---|---|---|---|']
    for r in rs:
        if r is None: continue
        a, b = r['centre'], r['max1']
        L.append(f"| {r['group']} | {r['n']} ({r['n_women']}) | {r['n_ctrl']} | {a['s']:.3f} ± {a['s_se']:.3f} | {a['c']:.3f} ± {a['c_se']:.3f} | "
                 f"{a['diff']:.3f} ({a['d_se']:.3f}; {a['d_cse']:.3f}) | {a['diff']/a['d_se']:.1f} | {b['s']:.3f} ± {b['s_se']:.3f} | {b['c']:.3f} ± {b['c_se']:.3f} | "
                 f"{b['diff']:.3f} ({b['d_se']:.3f}; {b['d_cse']:.3f}) | {b['diff']/b['d_se']:.1f} | {r['frac_gt_p95']:.3f} |")
    return '\n'.join(L)


def fmt_radial(rs):
    L = ['| group | ' + ' | '.join(f'r{k}' for k in range(9)) + ' |', '|---|' + '---|'*9]
    for r in rs:
        if r is None: continue
        L.append(f"| {r['group']} strokes | " + ' | '.join(f'{v:.3f}' for v in r['rad_s']) + ' |')
        L.append(f"| {r['group']} controls | " + ' | '.join(f'{v:.3f}' for v in r['rad_c']) + ' |')
    return '\n'.join(L)


def montage(rs, path):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    rs = [r for r in rs if r is not None]
    vmax = max(max(np.nanmax(np.abs(r['Pm'])), np.nanmax(np.abs(r['Cm']))) for r in rs)
    vmin = -vmax*0.5
    ncol = 4; nrow = int(np.ceil(len(rs)/2))
    side = (2*R+1)*12/100
    fig, ax = plt.subplots(nrow, ncol, figsize=(ncol*side, nrow*(side+0.45)))
    ax = np.atleast_2d(ax)
    for i, r in enumerate(rs):
        for j, (img, nm) in enumerate(((r['Pm'], 'strokes'), (r['Cm'], 'controls'))):
            A = ax[i//2, (i % 2)*2+j]
            A.imshow(np.kron(img, np.ones((12, 12))), cmap='gray', vmin=vmin, vmax=vmax, interpolation='nearest')
            A.set_title(f"{r['group']}\n{nm} (n={r['n'] if j == 0 else r['n_ctrl']})", fontsize=7); A.axis('off')
    for i in range(len(rs)*2, nrow*ncol): ax.flat[i].axis('off')
    fig.suptitle(f'Mean stacked z patches (±{R} px, x12); common grey scale [{vmin:.2f}, {vmax:.2f}]', fontsize=9)
    fig.tight_layout(); fig.savefig(path, dpi=100); plt.close(fig)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    cache = os.path.join(OUT, 'patches.pkl')
    df = pd.read_csv('/tmp/revS/stats/strokes.csv')
    if not os.path.exists(cache):
        sel = df[(df.d < 0.3) | (df.d >= 1.0)]
        jobs = [(w, im, g.to_dict('records')) for (w, im), g in sel.groupby(['w', 'im'])]
        recs = []
        with Pool(4) as p:
            for o in p.imap_unordered(process, jobs):
                recs += o; print(len(recs), flush=True)
        pickle.dump(recs, open(cache, 'wb'))
    recs = pickle.load(open(cache, 'rb'))
    key = df.set_index(['w', 'im', 'k'])
    for r in recs:
        row = key.loc[(r['w'], r['im'], r['k'])]
        r.update(d=row['d'], area=row['area'], inside=bool(row['inside']), nn=row['nn_big_edge_px'])
    big = [r for r in recs if r['d'] >= 1.0]
    pol = (np.nanmedian([r['z_med_paint'] for r in big]), np.mean([r['z_med_paint'] > 0 for r in big]), len(big))
    tiny = [r for r in recs if r['d'] < 0.2]
    mid = [r for r in recs if 0.2 <= r['d'] < 0.3]
    top = {'w25', 'w15', 'w21'}
    groups = [('pooled tiny', tiny),
              ('(a) w25+w15+w21', [r for r in tiny if r['w'] in top]),
              ('(b) other women', [r for r in tiny if r['w'] not in top]),
              ('(c) recent, inside region', [r for r in tiny if r['im'].endswith('recent') and r['inside']]),
              ('(c) recent, outside region', [r for r in tiny if r['im'].endswith('recent') and not r['inside']]),
              ('(c) prior (no regions)', [r for r in tiny if r['im'].endswith('prior')]),
              ('(d) isolated >10 px', [r for r in tiny if r['nn'] > 10]),
              ('(d) near <=10 px', [r for r in tiny if r['nn'] <= 10]),
              ('(e) 1-2 px', [r for r in tiny if r['area'] <= 2]),
              ('(e) >=3 px', [r for r in tiny if r['area'] >= 3]),
              ('sanity 0.2-0.3 mm', mid)]
    rs = [summarise(g, nm) for nm, g in groups]
    pickle.dump([{k: v for k, v in r.items()} for r in rs if r is not None], open(os.path.join(OUT, 'summary.pkl'), 'wb'))
    montage(rs, os.path.join(OUT, 'stack.png'))
    ntiny_all = int((df.d < 0.2).sum()); nlost = ntiny_all-len(tiny); nnoctrl = sum(len(r['ctrl']) == 0 for r in tiny)
    with open(os.path.join(OUT, 'tables.md'), 'w') as f:
        f.write(f'polarity (strokes d>=1 mm): median over strokes of median z on painted pixels = {pol[0]:.3f}, '
                f'fraction positive = {pol[1]:.3f}, n = {pol[2]}\n\n')
        f.write(f'tiny strokes in table: {ntiny_all}; off-image patches dropped: {nlost}; strokes without any valid control: {nnoctrl}\n\n')
        f.write(fmt_table(rs) + '\n\n' + fmt_radial(rs) + '\n')
    print(open(os.path.join(OUT, 'tables.md')).read())
