"""P1_h2 part B: do the calcifications of a target keep their column pattern (u = signed column distance to the nipple,
+ towards the chest wall) between CC and MLO? Statistic max_t M(t), M(t) = largest one-to-one matching with
|u_CC + t - u_MLO| <= rho, t in [-25, 25] mm step 0.1; null: u_MLO replaced by uniform values on
[min u_MLO - rho, max u_MLO + rho] (2000 draws); control: the same with v (row relative to the nipple).
Writes /tmp/rp/h2/partB.md, partB.json and pair_<w>.png for the 4 pairs with the most points.
Usage: python reviews/P1_h2_partB.py (from the lab root, after P1_h2_partA.py)."""
import json
import numpy as np
import numba
from scipy.stats import chi2
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from P1_h2_common import *

OUT = '/tmp/rp/h2'; TS = np.round(np.arange(-250, 251)*0.1, 1); NDRAW = 2000; RHOS = (0.5, 1.0)


@numba.njit(cache=True)
def match_count(a, b, rho):
    """a, b sorted: maximum number of one-to-one pairs with |a_i - b_j| <= rho (greedy is optimal in 1-D)."""
    i = 0; j = 0; n = 0
    while i < a.size and j < b.size:
        dd = a[i]-b[j]
        if abs(dd) <= rho + 1e-9:
            n += 1; i += 1; j += 1
        elif dd < 0: i += 1
        else: j += 1
    return n


@numba.njit(cache=True)
def M_curve(a, b, ts, rho):
    out = np.zeros(ts.size, np.int64)
    for k in range(ts.size): out[k] = match_count(a+ts[k], b, rho)
    return out


@numba.njit(cache=True)
def null_max(a, B, ts, rho):
    out = np.zeros(B.shape[0], np.int64)
    for r in range(B.shape[0]):
        b = np.sort(B[r]); m = 0
        for k in range(ts.size):
            c = match_count(a+ts[k], b, rho)
            if c > m: m = c
        out[r] = m
    return out


def greedy_pairs(a, b, rho):
    a = np.sort(a); b = np.sort(b); i = j = 0; out = []
    while i < len(a) and j < len(b):
        if abs(a[i]-b[j]) <= rho+1e-9: out.append((a[i], b[j])); i += 1; j += 1
        elif a[i] < b[j]: i += 1
        else: j += 1
    return out


def best_shift(curve):
    """centre of the longest run of shifts reaching the maximum."""
    mx = curve.max(); ok = curve == mx; best = (0, 0); i = 0
    while i < len(ok):
        if ok[i]:
            j = i
            while j+1 < len(ok) and ok[j+1]: j += 1
            if j-i > best[1]-best[0] or not ok[best[0]]: best = (i, j)
            i = j+1
        else: i += 1
    return float(TS[(best[0]+best[1])//2])


def test(a, b, rho, rng):
    a = np.sort(np.asarray(a, float)); b = np.sort(np.asarray(b, float))
    cur = M_curve(a, b, TS, rho); obs = int(cur.max())
    lo, hi = b.min()-rho, b.max()+rho
    B = rng.uniform(lo, hi, size=(NDRAW, len(b)))
    nm = null_max(a, B, TS, rho)
    k = int((nm >= obs).sum())
    return dict(M=obs, p=k/NDRAW, p1=(k+1)/(NDRAW+1), t=best_shift(cur), null_med=float(np.median(nm)))


def point_sets(w, a, b):
    """per source: (CC points (y, x), MLO points (y, x))."""
    out = {}
    for src in ['op', 'paint']:
        P = []
        for im, k in [('CC_recent', a), ('MLO_recent', b)]:
            g = geo(w, im); t, lab, n = target(w, im)
            pts = op_in(operator(w, im), lab, k) if src == 'op' else paint_in(t, lab, k, g['px'])
            P.append(pts[:, :2])
        out[src] = P
    return out


def figure(w, a, b, sets, res):
    f = plt.figure(figsize=(14, 10.5), dpi=100)
    gs = f.add_gridspec(3, 2, height_ratios=[7, 1.0, 1.6], hspace=0.3, wspace=0.08)
    t_op = res[('op', 1.0)]['t'] if ('op', 1.0) in res else 0.0
    t_pa = res[('paint', 1.0)]['t'] if ('paint', 1.0) in res else 0.0
    U = {}
    for col, (im, k) in enumerate([('CC_recent', a), ('MLO_recent', b)]):
        g = geo(w, im); t, lab, n = target(w, im); ys, xs = np.nonzero(lab == k); m = 40
        y0, y1 = max(ys.min()-m, 0), ys.max()+m+1; x0, x1 = max(xs.min()-m, 0), xs.max()+m+1
        img = np.load(f'{D}/{w}/{im}.npy', mmap_mode='r')[y0:y1, x0:x1].astype(float)
        ax = f.add_subplot(gs[0, col])
        ax.imshow(img, cmap='gray', vmin=np.percentile(img, 1), vmax=np.percentile(img, 99.8), interpolation='nearest',
                  extent=(x0-0.5, x1-0.5, y1-0.5, y0-0.5))
        ax.contour(np.arange(x0, x1), np.arange(y0, y1), (lab[y0:y1, x0:x1] == k), [0.5], colors='y', linewidths=0.6)
        for src, colr, ms in [('op', 'c', 9), ('paint', 'r', 5)]:
            P = sets[src][col]
            if len(P): ax.plot(P[:, 1], P[:, 0], 'o', mfc='none', mec=colr, ms=ms, mew=0.8,
                               label='operator mc >= thr' if src == 'op' else 'paint >= 0.2 mm')
        ax.set_title(f'{w} {im} region {k}  (chest {"left" if g["side"] == 1 else "right"})', fontsize=9)
        ax.legend(fontsize=7, loc='upper right'); ax.tick_params(labelsize=7)
        # strip under the crop: u along the crop's column axis (operator points; CC shifted by best t)
        axs = f.add_subplot(gs[1, col]); xl = ax.get_xlim()
        u_axis = coords(g, 0, np.array(xl))['u']
        for src, colr, row, sh in [('op', 'c', 1, t_op), ('paint', 'r', 0, t_pa)]:
            P = sets[src][col]
            if len(P):
                u = coords(g, P[:, 0], P[:, 1])['u'] + (sh if col == 0 else 0.0)
                U[(src, col)] = u
                axs.plot(u, np.full(len(u), row), '|', color=colr, ms=14, mew=1.2)
        axs.set_xlim(*(u_axis + ((t_op if col == 0 else 0.0)))); axs.set_ylim(-0.7, 1.7); axs.set_yticks([0, 1]); axs.set_yticklabels(['paint', 'op'], fontsize=7)
        axs.set_xlabel('u (mm, + towards chest wall), aligned with the crop columns' + (f'; CC: u + t, op t={t_op:+.1f} (axis follows op t), paint t={t_pa:+.1f}' if col == 0 else ''), fontsize=7)
        axs.tick_params(labelsize=7)
    # combined strip
    ax = f.add_subplot(gs[2, :]); allu = []
    for src, colr, base, lab_ in [('op', 'c', 2, 'op'), ('paint', 'r', 0, 'paint')]:
        uc, um = U.get((src, 0), np.zeros(0)), U.get((src, 1), np.zeros(0))
        ax.plot(uc, np.full(len(uc), base+1), '|', color=colr, ms=12, mew=1.2)
        ax.plot(um, np.full(len(um), base), '|', color=colr, ms=12, mew=1.2)
        for x, y in greedy_pairs(uc, um, 1.0): ax.plot([x, y], [base+1, base], color=colr, lw=0.8, alpha=0.8)
        allu += list(uc)+list(um)
    ax.set_yticks([0, 1, 2, 3]); ax.set_yticklabels(['paint MLO', 'paint CC+t', 'op MLO', 'op CC+t'], fontsize=7)
    if allu: ax.set_xlim(min(allu)-2, max(allu)+2)
    ax.set_xlabel('u (mm), CC shifted by the best t (rho = 1 mm); links: the one-to-one matching at the best t (|u_CC+t - u_MLO| <= 1 mm)', fontsize=8)
    ax.tick_params(labelsize=7)
    f.savefig(f'{OUT}/pair_{w}.png', dpi=100, bbox_inches='tight'); plt.close(f)


if __name__ == '__main__':
    pairs = json.load(open(f'{OUT}/pairs.json')); rng = np.random.default_rng(20261121); rows = []
    allsets = {}
    for pr in pairs:
        w, a, b = pr['w'], pr['cc'], pr['mlo']; sets = point_sets(w, a, b); allsets[(w, a, b)] = sets
        gc, gm = geo(w, 'CC_recent'), geo(w, 'MLO_recent')
        for src in ['op', 'paint']:
            PC, PM = sets[src]; r = dict(w=w, pair=f'{a}-{b}', src=src, nC=len(PC), nM=len(PM))
            if len(PC) >= 3 and len(PM) >= 3:
                cC = coords(gc, PC[:, 0], PC[:, 1]); cM = coords(gm, PM[:, 0], PM[:, 1])
                for rho in RHOS:
                    for ax in 'uv':
                        r[f'{ax}{rho}'] = test(cC[ax], cM[ax], rho, rng)
                    r[f'vc{rho}'] = test(cC['v']-np.median(cC['v']), cM['v']-np.median(cM['v']), rho, rng)
            rows.append(r); print(w, a, b, src, len(PC), len(PM), {k: (v['M'], v['p'], v['t']) for k, v in r.items() if isinstance(v, dict)}, flush=True)
    json.dump(rows, open(f'{OUT}/partB.json', 'w'), indent=1)
    L = ['# Part B: do the calcifications of a target keep their column pattern between CC and MLO?', '',
         'u = signed column distance to the nipple (mm, + towards the chest wall), v = row - nipple row (mm). '
         'Statistic: max over t in [-25, 25] mm (step 0.1) of M(t) = maximal one-to-one matching with |x_CC + t - x_MLO| <= rho '
         '(1-D greedy on sorted values, optimal). Null: x_MLO replaced by n_MLO iid uniform values on [min x_MLO - rho, max x_MLO + rho], '
         f'{NDRAW} draws; p = fraction of draws with max_t M >= observed. Control: x = v. Best t = centre of the longest run of shifts '
         'reaching the maximum. Sources: op = operator mc with score >= mc_threshold inside the target region; paint = paint strokes '
         'with equivalent diameter >= 0.2 mm inside the region. Pairs with < 3 points in either view are not tested.', '']
    L += ['Literal control v has a structural defect: the rows of a target differ between CC and MLO by more than the 25 mm shift '
          'window in many pairs, so M_v = 0 and p_v = 1 by construction. A second control vc uses v minus its median in each view '
          '(offset removed, same window and null): this is the fair control.', '']
    AX = [('u', 'u'), ('v', 'v'), ('vc', 'vc')]
    for src in ['op', 'paint']:
        R = [r for r in rows if r['src'] == src]
        L += [f'## Source: {src}', '',
              '| woman | pair | n_CC | n_MLO | rho | ' + ' | '.join(f'M_{x} | null med | p_{x} | best t_{x}' for x, _ in AX) + ' |',
              '|' + '---|'*(5+4*len(AX))]
        for r in R:
            if 'u0.5' not in r:
                L.append(f"| {r['w']} | {r['pair']} | {r['nC']} | {r['nM']} | - | not tested (< 3 points) |" + ' |'*(4*len(AX)-1)); continue
            for rho in RHOS:
                L.append(f"| {r['w']} | {r['pair']} | {r['nC']} | {r['nM']} | {rho} | " + ' | '.join(
                    f"{r[f'{x}{rho}']['M']} | {r[f'{x}{rho}']['null_med']:.0f} | {r[f'{x}{rho}']['p']:.3f} | {r[f'{x}{rho}']['t']:+.1f}" for x, _ in AX) + ' |')
        L += ['']
        T = [r for r in R if 'u0.5' in r]
        for rho in RHOS:
            P = {x: np.array([r[f'{x}{rho}']['p'] for r in T]) for x, _ in AX}
            P1 = {x: np.array([r[f'{x}{rho}']['p1'] for r in T]) for x, _ in AX}; df = 2*len(T)
            L.append(f'- {src}, rho = {rho}: {len(T)} pairs tested. ' + '; '.join(
                f'{x}: p <= 0.05 in {int((P[x] <= 0.05).sum())}, p <= 0.10 in {int((P[x] <= 0.10).sum())}, median p = {np.median(P[x]):.3f}, '
                f'Fisher chi2 = {-2*np.log(P1[x]).sum():.1f} (df {df}), P = {chi2.sf(-2*np.log(P1[x]).sum(), df):.3g}' for x, _ in AX) +
                f'; p_u < p_vc in {int((P["u"] < P["vc"]).sum())}, p_u > p_vc in {int((P["u"] > P["vc"]).sum())}.')
            for x, _ in AX: L.append(f'  - sorted p_{x}: {", ".join(f"{z:.3f}" for z in np.sort(P[x]))}')
        L += ['']
    # figures: 4 pairs with the most operator points
    tot = sorted([(r['nC']+r['nM'], r['w'], r['pair']) for r in rows if r['src'] == 'op'], reverse=True)
    seen = []; figs = []
    for ntot, w, pair in tot:
        if w in seen: continue
        seen.append(w); figs.append((w, pair)); a, b = map(int, pair.split('-'))
        res = {}
        for r in rows:
            if r['w'] == w and r['pair'] == pair and 'u1.0' in r: res[(r['src'], 1.0)] = r['u1.0']
        figure(w, a, b, allsets[(w, a, b)], res)
        if len(seen) == 4: break
    L += ['Figures (4 pairs with the most operator points, one per woman; cyan = operator mc >= thr, red = paint >= 0.2 mm): ' +
          ', '.join(f'/tmp/rp/h2/pair_{w}.png (pair {p})' for w, p in figs)]
    open(f'{OUT}/partB.md', 'w').write('\n'.join(L)+'\n')
    print('\n'.join(L))
