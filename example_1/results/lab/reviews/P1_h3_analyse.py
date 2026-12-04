"""P1_h3 analysis: merge /tmp/rp/h3/parts_*.csv -> particles.csv, tables -> tables.md, scatter.png, contact sheets."""
import sys, os, glob, json
import numpy as np
import pandas as pd
from scipy.stats import rankdata
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

LAB = '/lab'; D = f'{LAB}/data'; OUT = '/tmp/rp/h3'
THR = np.log(12)
SIZE = [('w<=7', lambda w: w <= 7), ('w 11-17', lambda w: (w >= 11) & (w <= 17)), ('w>=25', lambda w: w >= 25)]
BANDS = [('[-4,0)', -4, 0), ('[0,2.48)', 0, THR), ('[2.48,6)', THR, 6), ('>=6', 6, np.inf)]


def auc(pos, neg):
    """P(pos > neg) + 0.5 P(tie)."""
    pos, neg = np.asarray(pos, float), np.asarray(neg, float)
    pos, neg = pos[np.isfinite(pos)], neg[np.isfinite(neg)]
    if len(pos) == 0 or len(neg) == 0:
        return np.nan
    r = rankdata(np.concatenate([pos, neg]))
    return (r[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg))


def auc_df(d, col, sign):
    return auc(sign * d.loc[d.painted == 1, col], sign * d.loc[d.painted == 0, col])


def boot_ci(d, col, sign, B=400, seed=0):
    """woman-clustered bootstrap 95% interval."""
    rng = np.random.default_rng(seed)
    ws = d.woman.unique(); groups = {w: g for w, g in d.groupby('woman')}
    out = []
    for _ in range(B):
        s = pd.concat([groups[w] for w in rng.choice(ws, len(ws))])
        out.append(auc_df(s, col, sign))
    out = np.array(out); out = out[np.isfinite(out)]
    return np.percentile(out, [2.5, 97.5]) if len(out) else (np.nan, np.nan)


def q3(x):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    if len(x) == 0:
        return '-'
    a, b, c = np.percentile(x, [25, 50, 75])
    return f'{a:.2f}/{b:.2f}/{c:.2f}'


def fmt(v):
    return '-' if not np.isfinite(v) else f'{v:.3f}'


def tables(df):
    L = []
    L.append(f'Particles: {len(df)} on {df.groupby(["woman","image"]).ngroups} images of {df.woman.nunique()} women; '
             f'painted {int(df.painted.sum())}, unpainted {int((df.painted==0).sum())}; e undefined (NaN) for '
             f'{int(df.e.isna().sum())}; scores below -4: {int((df.score < -4).sum())} (not in any band).\n')
    L.append('Women contributing painted particles (count): ' +
             ', '.join(f'{w} {n}' for w, n in df[df.painted == 1].woman.value_counts().items()) + '\n')
    L.append('### 2. Cells: size class x score band\n')
    L.append('Quartiles as Q1/median/Q3. AUC(e) = P(e_painted < e_unpainted) (0.5 = no separation, >0.5 = painted sharper).\n')
    L.append('| size | score band | n painted | n unpainted | e painted | e unpainted | e/w painted | e/w unpainted | AUC(e) |')
    L.append('|---|---|---|---|---|---|---|---|---|')
    for sn, sf in SIZE:
        for bn, lo, hi in BANDS:
            d = df[sf(df.w) & (df.score >= lo) & (df.score < hi)]
            P, U = d[d.painted == 1], d[d.painted == 0]
            L.append(f'| {sn} | {bn} | {len(P)} | {len(U)} | {q3(P.e)} | {q3(U.e)} | {q3(P.e_over_w)} | '
                     f'{q3(U.e_over_w)} | {fmt(auc_df(d, "e", -1))} |')
    L.append('\n### 3a. AUC per size class (all particles of the size class pooled, INCLUDING score < -4): e (painted lower) vs '
             'score (painted higher) vs h/n (painted higher)\n')
    L.append('Brackets: 95% woman-clustered bootstrap interval (400 resamples of women).\n')
    L.append('| size | n painted | n unpainted | AUC e (lower) | AUC score | AUC h/n | AUC e/w (lower) |')
    L.append('|---|---|---|---|---|---|---|')
    for sn, sf in SIZE + [('all sizes', lambda w: w > 0)]:
        d = df[sf(df.w)]
        cells = []
        for col, sg in [('e', -1), ('score', 1), ('hn', 1), ('e_over_w', -1)]:
            a = auc_df(d, col, sg); lo, hi = boot_ci(d, col, sg)
            cells.append(f'{a:.3f} [{lo:.2f}, {hi:.2f}]')
        L.append(f'| {sn} | {int(d.painted.sum())} | {int((d.painted==0).sum())} | ' + ' | '.join(cells) + ' |')
    L.append('\n### 3b. Does e add to the score? Fraction painted below vs above the band median of e\n')
    L.append('| score band | n | median e | painted fraction, e < median | painted fraction, e >= median | AUC(e) within band |')
    L.append('|---|---|---|---|---|---|')
    for bn, lo, hi in BANDS:
        d = df[(df.score >= lo) & (df.score < hi) & df.e.notna()]
        m = d.e.median(); a, b = d[d.e < m], d[d.e >= m]
        L.append(f'| {bn} | {len(d)} | {m:.2f} | {a.painted.mean():.3f} ({int(a.painted.sum())}/{len(a)}) | '
                 f'{b.painted.mean():.3f} ({int(b.painted.sum())}/{len(b)}) | {fmt(auc_df(d, "e", -1))} |')
    L.append('\nSame, stratified also by size class (supplementary):\n')
    L.append('| size | score band | n | median e | painted frac e<med | painted frac e>=med |')
    L.append('|---|---|---|---|---|---|')
    for sn, sf in SIZE:
        for bn, lo, hi in BANDS:
            d = df[sf(df.w) & (df.score >= lo) & (df.score < hi) & df.e.notna()]
            if len(d) < 4:
                continue
            m = d.e.median(); a, b = d[d.e < m], d[d.e >= m]
            L.append(f'| {sn} | {bn} | {len(d)} | {m:.2f} | {a.painted.mean():.3f} ({int(a.painted.sum())}/{len(a)}) | '
                     f'{b.painted.mean():.3f} ({int(b.painted.sum())}/{len(b)}) |')
    L.append('\n### Supplementary: distribution of w and e by label\n')
    L.append('| w | n painted | n unpainted | e painted | e unpainted | AUC(e) |')
    L.append('|---|---|---|---|---|---|')
    for w in sorted(df.w.unique()):
        d = df[df.w == w]
        L.append(f'| {w} | {int(d.painted.sum())} | {int((d.painted==0).sum())} | {q3(d.e[d.painted==1])} | '
                 f'{q3(d.e[d.painted==0])} | {fmt(auc_df(d, "e", -1))} |')
    return '\n'.join(L)


def confound(df):
    L = ['### Supplementary (clean windows): is e just a proxy for contrast/noise or score?\n',
         'AUC(e) (painted lower) within tertiles of h/n computed per size class:\n',
         '| size | h/n tertile | range | n painted | n unpainted | AUC(e) |', '|---|---|---|---|---|---|']
    for sn, sf in SIZE:
        d = df[sf(df.w)].copy()
        d['t'] = pd.qcut(d.hn, 3, labels=False)
        for t, g in d.groupby('t'):
            L.append(f'| {sn} | {t+1} | {g.hn.min():.1f}-{g.hn.max():.1f} | {int(g.painted.sum())} | '
                     f'{int((g.painted==0).sum())} | {fmt(auc_df(g, "e", -1))} |')
    from scipy.stats import spearmanr
    L.append('\nSpearman correlation of e with score / with h/n, by label (all sizes):\n')
    for lab in (1, 0):
        g = df[df.painted == lab]
        L.append(f'- painted={lab}: rho(e, score) = {spearmanr(g.e, g.score)[0]:.3f}; rho(e, h/n) = '
                 f'{spearmanr(g.e, g.hn)[0]:.3f}; rho(e, w) = {spearmanr(g.e, g.w)[0]:.3f} (n={len(g)})')
    return '\n'.join(L)


def scatter(df):
    rng = np.random.default_rng(0)
    fig, axs = plt.subplots(1, 2, figsize=(13, 5.5), sharey=True)
    for ax, (title, sel) in zip(axs, [('score >= 0', df.score >= 0), ('all particles', df.score > -np.inf)]):
        d = df[sel & df.e.notna() & (df.e > 0)]
        jit = np.exp(rng.uniform(-0.12, 0.12, len(d)))
        U, P = d.painted == 0, d.painted == 1
        ax.scatter(d.w[U] * jit[U], d.e[U], s=3, c='0.6', alpha=0.35, lw=0, label=f'unpainted ({U.sum()})')
        ax.scatter(d.w[P] * jit[P], d.e[P], s=6, c='red', alpha=0.7, lw=0, label=f'painted ({P.sum()})')
        ax.set_xscale('log'); ax.set_yscale('log')
        ax.set_xticks([5, 7, 11, 17, 25, 37, 55]); ax.set_xticklabels([5, 7, 11, 17, 25, 37, 55])
        ax.set_xlabel('object width w (px, log; jittered)'); ax.set_title(title)
        ax.axhspan(3.2, 4.2, color='C0', alpha=0.08)
        ax.legend(loc='upper left', markerscale=3)
    axs[0].set_ylabel('edge width e = h/g (px, log)')
    fig.suptitle('Edge width vs object width; blue band = e of sharp synthetic discs (3.2-4.2 px)')
    fig.tight_layout(); fig.savefig(f'{OUT}/scatter.png', dpi=110); plt.close(fig)


def sheet(sel, fn, title):
    n = len(sel); nc = 6; nr = int(np.ceil(n / nc))
    fig, axs = plt.subplots(nr, nc, figsize=(nc * 2.9, nr * 3.05), dpi=100)
    cache = {}
    for ax in np.ravel(axs):
        ax.axis('off')
    for ax, (_, r) in zip(np.ravel(axs), sel.iterrows()):
        key = (r.woman, r.image)
        if key not in cache:
            cache.clear(); cache[key] = np.load(f'{D}/{r.woman}/{r.image}.npy', mmap_mode='r')
        img = cache[key]; H, W = img.shape
        y0, x0 = int(r.y) - 32, int(r.x) - 32
        c = np.zeros((64, 64), np.float32) + np.nan
        a0, a1, b0, b1 = max(y0, 0), min(y0 + 64, H), max(x0, 0), min(x0 + 64, W)
        c[a0 - y0:a1 - y0, b0 - x0:b1 - x0] = img[a0:a1, b0:b1]
        lo, hi = np.nanpercentile(c, [1, 99.5])
        big = np.kron(np.nan_to_num((c - lo) / max(hi - lo, 1), nan=0).clip(0, 1), np.ones((4, 4)))
        ax.imshow(big, cmap='gray', vmin=0, vmax=1, interpolation='nearest')
        ax.set_title(f'{r.woman}/{r.image}\ny{int(r.y)} x{int(r.x)} e={r.e:.2f} w={int(r.w)}\n'
                     f's={r.score:.1f} h/n={r.hn:.0f}', fontsize=7)
    fig.suptitle(title, fontsize=10)
    fig.tight_layout(); fig.savefig(f'{OUT}/{fn}'); plt.close(fig)


def main():
    df = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(f'{OUT}/parts_*.csv'))], ignore_index=True)
    df['ord'] = df.image.map({'CC_recent': 0, 'MLO_recent': 1, 'CC_prior': 2, 'MLO_prior': 3})
    df = df.sort_values(['woman', 'ord', 'score'], ascending=[True, True, False]).drop(columns='ord')
    first = ['woman', 'image', 'y', 'x', 'score', 'w', 'h', 'hn', 'e', 'area', 'elongation', 'painted']
    v = pd.read_csv(f'{OUT}/validity.csv')
    df = df.merge(v, on=['woman', 'image', 'y', 'x'], how='left')
    df['clean'] = ((df.off_image == 0) & (df.air_frac == 0)).astype(int)
    df = df[first + [c for c in df.columns if c not in first]]
    df.to_csv(f'{OUT}/particles.csv', index=False)
    txt = '## A. All particles (definition as specified)\n\n' + tables(df) + '\n\n' + \
          '## B. Clean windows only (measurement crop inside the image, no air/background in the 96 px window)\n\n' + \
          tables(df[df.clean == 1]) + '\n\n' + confound(df[df.clean == 1])
    open(f'{OUT}/tables.md', 'w').write(txt)
    scatter(df)
    a0 = df[(df.painted == 0) & (df.w >= 11) & (df.hn >= 8) & df.e.notna()].nsmallest(24, 'e')
    sheet(a0, 'sharp_unpainted_unfiltered.png', 'Unpainted, w>=11, h/n>=8, smallest e, ALL windows (dominated by border/skin-line steps)')
    a = df[(df.painted == 0) & (df.w >= 11) & (df.hn >= 8) & df.e.notna() & (df.clean == 1)].nsmallest(24, 'e')
    sheet(a, 'sharp_unpainted.png', 'Unpainted, w>=11, h/n>=8, smallest e, clean windows (64x64 px crops x4, centred on particle)')
    b = df[(df.painted == 1) & df.e.notna()].nlargest(24, 'e')
    sheet(b, 'soft_painted.png', 'Painted, largest e (64x64 px crops x4, centred on particle)')
    a.to_csv(f'{OUT}/sharp_unpainted_list.csv', index=False); b.to_csv(f'{OUT}/soft_painted_list.csv', index=False)
    print(open(f'{OUT}/tables.md').read())


if __name__ == '__main__':
    main()
