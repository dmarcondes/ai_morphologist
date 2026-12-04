"""Steps 2-3: side-by-side sheets and per-calcification 'was it there before' table, from /tmp/rp/h1/reg_cache.json.
python reviews/P1_h1_sheets.py -> /tmp/rp/h1/sheets/<id>.png, particles.csv, summary.md"""
import os
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[v] = '1'
import sys, json, csv
import numpy as np
from scipy import ndimage as ndi
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from P1_h1_common import *   # noqa

HC = 150      # sheet crop half side (300 px)
HW = 330      # contrast-image window half side


def panel(fig, rect, img):
    ax = fig.add_axes(rect); ax.set_axis_off()
    cm = plt.get_cmap('gray').copy(); cm.set_bad('black')
    v = img[np.isfinite(img)]
    lo, hi = np.percentile(v, [1, 99.9]) if v.size else (0, 1)
    ax.imshow(img, cmap=cm, vmin=lo, vmax=hi, interpolation='nearest')
    ax.set_xlim(-0.5, 2*HC-0.5); ax.set_ylim(2*HC-0.5, -0.5)
    return ax


def cont(ax, m, color, lw):
    if m.any() and not m.all(): ax.contour(m.astype(float), [0.5], colors=color, linewidths=lw)


def circles(ax, yx, color='cyan'):
    if len(yx): ax.scatter(yx[:, 1], yx[:, 0], s=40, facecolors='none', edgecolors=color, linewidths=0.6)


def do_group(args):
    w, view, regs = args
    R = np.load(f'{D}/{w}/{view}_recent.npy').astype(np.float32)
    tr = np.load(f'{D}/{w}/{view}_recent_target.npz'); orr = np.load(f'{O}/{w}/{view}_recent.npz')
    tp = np.load(f'{D}/{w}/{view}_prior_target.npz'); op = np.load(f'{O}/{w}/{view}_prior.npz')
    px = regs[0]['px']; pr = Prior(w, view, px, regs[0]['flip']); P = pr.work_image()
    rl = orr['region_labels']; rs = np.atleast_1d(orr['region_scores']); rthr = float(orr['region_threshold'])
    good_lab = np.nonzero(rs >= rthr)[0]+1
    mcr = orr['mc']; mcr = mcr[mcr[:, 2] >= float(orr['mc_threshold'])] if len(mcr) else np.zeros((0, 3))
    mcp = op['mc']; mcp = mcp[mcp[:, 2] >= float(op['mc_threshold'])] if len(mcp) else np.zeros((0, 3))
    mcp_w = pr.to_work(mcp[:, :2]) if len(mcp) else np.zeros((0, 2))
    e = np.arange(-HC, HC, dtype=np.float32); EY, EX = np.meshgrid(e, e, indexing='ij')
    rows = []; summ = []
    for d in regs:
        cy, cx = int(d['cy']), int(d['cx']); mw = np.array(d['match_w'], float); a = float(d['angle']); M = rot(a)
        # ---------------- sheet
        Yr, Xr = cy+EY, cx+EX
        rc = ndi.map_coordinates(R, [Yr, Xr], order=0, mode='constant', cval=np.nan)
        Yp = mw[0]+M[0, 0]*EY+M[0, 1]*EX; Xp = mw[1]+M[1, 0]*EY+M[1, 1]*EX
        pc = pr.sample(pr.native, Yp, Xp, order=1)
        fig = plt.figure(figsize=(13.9, 14.2), dpi=100)
        s = 6.9/13.9; hgt = 6.9/14.2; g = 0.03/13.9
        rects = [(g, 1-0.25/14.2-hgt, s, hgt), (2*g+s, 1-0.25/14.2-hgt, s, hgt), (g, 1-0.25/14.2-2*hgt-0.02/14.2, s, hgt),
                 (2*g+s, 1-0.25/14.2-2*hgt-0.02/14.2, s, hgt)]
        panel(fig, rects[0], rc); panel(fig, rects[1], pc)
        ax = panel(fig, rects[2], rc)
        sm = lambda arr: ndi.map_coordinates(arr.astype(np.float32), [Yr, Xr], order=0, mode='constant', cval=0) > 0.5
        cont(ax, sm(tr['mc_mask']), 'r', 0.5); cont(ax, sm(tr['region_mask']), 'yellow', 0.8)
        cont(ax, sm(np.isin(rl, good_lab)) if len(good_lab) else np.zeros_like(rc, bool), 'lime', 0.8)
        if len(mcr):
            yx = mcr[:, :2]-[cy-HC, cx-HC]; k = (yx >= -0.5).all(1) & (yx < 2*HC-0.5).all(1); circles(ax, yx[k])
        ax = panel(fig, rects[3], pc)
        cont(ax, pr.sample(tp['mc_mask'], Yp, Xp, order=0, cval=0) > 0.5, 'r', 0.5)
        if len(mcp_w):
            off = (mcp_w-mw) @ M        # = M^T (p - mw), crop offsets
            yx = off+HC; k = (yx >= -0.5).all(1) & (yx < 2*HC-0.5).all(1); circles(ax, yx[k])
        q = d['res']
        fig.text(0.5, 1-0.12/14.2, f"{d['id']}  {d['kind']}  NCC 14/24/36 mm = {q['14']['ncc']:.2f}/{q['24']['ncc']:.2f}/{q['36']['ncc']:.2f}"
                 f"  (2nd {q['14']['ncc2']:.2f}/{q['24']['ncc2']:.2f}/{q['36']['ncc2']:.2f})  chosen {d['chosen']} mm, angle {d['angle']}"
                 f"  {'consistent' if d['consistent'] else 'INCONSISTENT'}   [TL recent, TR prior; bottom: marks]",
                 ha='center', va='center', fontsize=10)
        fig.savefig(f'{OUT}/sheets/{d["id"]}.png', dpi=100); plt.close(fig)
        # ---------------- particles
        Wr = window(R, cy, cx, HW, float(R.min())); Cr, sr = contrast(Wr)
        Wp = window(P, int(mw[0]), int(mw[1]), HW, float(P.min())); Cp, sp = contrast(Wp)
        r03 = int(round(0.3/px)); r10 = int(round(1.0/px)); r2 = int(round(2.0/px)); r5 = 5.0/px
        Cr03 = ndi.maximum_filter(Cr, footprint=disc(r03)); Cp03 = ndi.maximum_filter(Cp, footprint=disc(r03))
        Cp10 = ndi.maximum_filter(Cp, footprint=disc(r10))
        sel = np.hypot(mcr[:, 0]-cy, mcr[:, 1]-cx)*px <= 8.0 if len(mcr) else np.zeros(0, bool)
        Z = mcr[sel]; n = len(Z)
        at = lambda A, yx: A[np.clip(np.round(yx[:, 0]).astype(int), 0, A.shape[0]-1), np.clip(np.round(yx[:, 1]).astype(int), 0, A.shape[1]-1)]
        t = np.zeros(2)
        if n:
            rpos = Z[:, :2]-[cy-HW, cx-HW]
            ppos = (Z[:, :2]-[cy, cx]) @ M.T+HW + (mw-np.round(mw))
            if n >= 2:
                best = -np.inf
                for ty in range(-r2, r2+1):
                    for tx in range(-r2, r2+1):
                        if ty*ty+tx*tx > r2*r2: continue
                        v = at(Cp03, ppos+[ty, tx]).sum()
                        if v > best+1e-9 or (abs(v-best) <= 1e-9 and ty*ty+tx*tx < t @ t): best, t = v, np.array([ty, tx], float)
            C_r = at(Cr03, rpos); C_p = at(Cp10, ppos); C_pr = at(Cp10, ppos+t)
            sh = [np.array([r5, 0]), np.array([-r5, 0]), np.array([0, r5]), np.array([0, -r5])]
            C_c = np.mean([at(Cp10, ppos+v) for v in sh], 0); C_cr = np.mean([at(Cp10, ppos+t+v) for v in sh], 0)
        else:
            C_r = C_p = C_pr = C_c = C_cr = np.zeros(0)
        for i in range(n):
            rows.append([d['id'], d['kind'], int(Z[i, 0]), int(Z[i, 1]), round(float(Z[i, 2]), 3), round(float(C_r[i]), 2),
                         round(float(C_p[i]), 2), round(float(C_pr[i]), 2), round(float(C_c[i]), 2), round(float(C_cr[i]), 2)])
        summ.append(dict(id=d['id'], kind=d['kind'], n=n, consistent=d['consistent'], t_mm=(t*px).tolist(), s_r=float(sr), s_p=float(sp),
                         C_r=C_r.tolist(), C_p=C_p.tolist(), C_pr=C_pr.tolist(), C_c=C_c.tolist(), C_cr=C_cr.tolist()))
        print(d['id'], n, (t*px).round(2), flush=True)
    return rows, summ


def stats(Cr, Cp, Cc):
    Cr, Cp, Cc = map(np.asarray, (Cr, Cp, Cc))
    if not len(Cr): return 0, 0, np.nan, np.nan
    pres = int(((Cp >= 0.5*Cr) & (Cp >= 4)).sum()); new = int(((Cp < 0.25*Cr) | (Cp < 3)).sum())
    return pres, new, float(np.median(Cp/Cr)), float(np.median(Cc/Cr))


if __name__ == '__main__':
    regs = json.load(open(f'{OUT}/reg_cache.json'))
    groups = {}
    for d in regs: groups.setdefault((d['woman'], d['view']), []).append(d)
    with Pool(3) as pool: res = pool.map(do_group, [(w, v, rs) for (w, v), rs in groups.items()], chunksize=1)
    order = {d['id']: i for i, d in enumerate(regs)}
    rows = sorted(sum([r[0] for r in res], []), key=lambda r: order[r[0]])
    summ = sorted(sum([r[1] for r in res], []), key=lambda r: order[r['id']])
    with open(f'{OUT}/particles.csv', 'w', newline='') as f:
        wr = csv.writer(f); wr.writerow(['id', 'kind', 'y', 'x', 'score', 'C_r', 'C_p', 'C_p_refined', 'C_ctrl', 'C_ctrl_refined']); wr.writerows(rows)
    json.dump(summ, open(f'{OUT}/particles_cache.json', 'w'))
    f2 = lambda v: 'nan' if not np.isfinite(v) else f'{v:.2f}'
    L = ['# Per-ROI "was it there before" summary (P1_h1)', '',
         'present = C_p >= 0.5 C_r and C_p >= 4; new = C_p < 0.25 C_r or C_p < 3. "ref" = with the common residual shift '
         '(only when n >= 2; else identical). Ratios are medians over the calcifications of the ROI.', '',
         '| id | kind | reg | n | present | new | med Cp/Cr | med Cctrl/Cr | resid shift (dy,dx mm) | present ref | new ref | med Cp/Cr ref | med Cctrl/Cr ref |',
         '|---|---|---|---|---|---|---|---|---|---|---|---|---|']
    for s in summ:
        a = stats(s['C_r'], s['C_p'], s['C_c']); b = stats(s['C_r'], s['C_pr'], s['C_cr'])
        L.append(f"| {s['id']} | {s['kind']} | {'consistent' if s['consistent'] else 'FLAGGED'} | {s['n']} | {a[0]} | {a[1]} | {f2(a[2])} | {f2(a[3])} | "
                 f"({s['t_mm'][0]:.2f},{s['t_mm'][1]:.2f}) | {b[0]} | {b[1]} | {f2(b[2])} | {f2(b[3])} |")
    L += ['', '## Totals by kind (medians pooled over calcifications)', '',
          '| kind | subset | ROIs | ROIs with n>0 | n | present | new | med Cp/Cr | med Cctrl/Cr | present ref | new ref | med Cp/Cr ref | med Cctrl/Cr ref |',
          '|---|---|---|---|---|---|---|---|---|---|---|---|---|']
    for kind in ('target', 'false'):
        for sub, f in (('all', lambda s: True), ('consistent reg only', lambda s: s['consistent'])):
            S = [s for s in summ if s['kind'] == kind and f(s)]
            cat = lambda k: sum([s[k] for s in S], [])
            a = stats(cat('C_r'), cat('C_p'), cat('C_c')); b = stats(cat('C_r'), cat('C_pr'), cat('C_cr'))
            L.append(f"| {kind} | {sub} | {len(S)} | {sum(s['n'] > 0 for s in S)} | {sum(s['n'] for s in S)} | {a[0]} | {a[1]} | {f2(a[2])} | {f2(a[3])} | "
                     f"{b[0]} | {b[1]} | {f2(b[2])} | {f2(b[3])} |")
    open(f'{OUT}/summary.md', 'w').write('\n'.join(L)+'\n')
