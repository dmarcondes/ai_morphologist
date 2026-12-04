"""P2 noise review, part C tables from /tmp/p2/noise/C_blocks.csv, C_regions.csv -> C_tables.md (python3 -B)"""
import csv, re, numpy as np
OUT = '/tmp/p2/noise'
B = list(csv.DictReader(open(f'{OUT}/C_blocks.csv'))); R = list(csv.DictReader(open(f'{OUT}/C_regions.csv')))
f = lambda k: np.array([float(d[k]) for d in B])
img = np.array([d['img'] for d in B]); full = f('full') == 1
V = {'sn': f('sn'), 's2n': f('s2n')}; fz = f('fz'); dcw = f('dcw'); dsk = f('dskin'); dtb = f('dtb'); grey = f('grey')
out = []


def tab(v, bins, name):
    out.append(f'| {name} | n blocks (images) | s/s_img median [p10-p90] | median of per-image medians | lab band s2/s2_img median [p10-p90] | '
               f'median of per-image medians | frac r==0 median |')
    out.append('|---|---|---|---|---|---|---|')
    for lo, hi in zip(bins[:-1], bins[1:]):
        s = full & (v >= lo) & (v < hi)
        lab = f'{lo:g}-{hi:g}' if np.isfinite(hi) else f'>{lo:g}'
        if not s.any(): out.append(f'| {lab} | 0 | | | | | |'); continue
        cells = []
        for k in ('sn', 's2n'):
            x = V[k][s]; pim = [np.median(V[k][s & (img == i)]) for i in np.unique(img[s])]
            cells += [f'{np.median(x):.2f} [{np.percentile(x, 10):.2f}-{np.percentile(x, 90):.2f}]', f'{np.median(pim):.2f}']
        out.append(f'| {lab} | {s.sum()} ({len(np.unique(img[s]))}) | ' + ' | '.join(cells) + f' | {np.median(fz[s]):.2f} |')
    out.append('')


tab(dcw, [0, 5, 10, 20, 40, np.inf], 'dist chest-wall border (mm)')
tab(dsk, [0, 3, 6, 15, np.inf], 'dist skin line (mm)')
tab(dtb, [0, 10, np.inf], 'dist top/bottom array border (mm)')
# interior only (skin > 15 mm), by chest-wall distance: separates the two effects
out.append('Blocks more than 15 mm from the skin line only:\n')
sel = dsk >= 15; fullsave = full.copy(); full = full & sel
tab(dcw, [0, 5, 10, 20, 40, np.inf], 'dist chest-wall border (mm), skin>15')
full = fullsave
# grey level (within-image decile of block mean raw grey level)
gq = np.zeros(len(B))
for i in np.unique(img):
    s = img == i; gq[s] = np.searchsorted(np.quantile(grey[s & full], np.linspace(0, 1, 11)[1:-1]), grey[s])
tab(gq, np.arange(11)-0.5, 'within-image decile of block mean raw grey (0=darkest)')
out.append('| image | n full | s_img | s/s_img cw 0-5 | cw 5-10 | cw >40 | skin 3-6 | skin >15 | top/bot 0-10 | lab band s2/s2_img: cw 0-5 | skin 3-6 | skin >15 |')
out.append('|---|---|---|---|---|---|---|---|---|---|---|---|')
s0 = {'_'.join(l.split()[:2]): l.split()[8] for l in open(f'{OUT}/C_log.txt') if re.match(r'^w\d\d ', l)}
md = lambda k, s: f'{np.median(V[k][s]):.2f} ({s.sum()})' if s.sum() else '-'
for i in dict.fromkeys(img):
    s = full & (img == i)
    out.append(f'| {i} | {s.sum()} | {s0[i]} | {md("sn", s & (dcw < 5))} | {md("sn", s & (dcw >= 5) & (dcw < 10))} | {md("sn", s & (dcw >= 40))} | '
               f'{md("sn", s & (dsk >= 3) & (dsk < 6))} | {md("sn", s & (dsk >= 15))} | {md("sn", s & (dtb < 10))} | '
               f'{md("s2n", s & (dcw < 5))} | {md("s2n", s & (dsk >= 3) & (dsk < 6))} | {md("s2n", s & (dsk >= 15))} |')
out.append('')
out.append('| false region image | block centre (y,x) | mask cov | s/s_img (pct in image) | lab band s2/s2_img (pct) | frac r==0 | dist cw mm | dist skin mm |')
out.append('|---|---|---|---|---|---|---|---|')
for d in R:
    s = full & (img == d['img']); cells = []
    for k in ('sn', 's2n'):
        v = float(d[k]); cells.append(f'{v:.2f} ({(V[k][s] < v).mean()*100:.0f})' if np.isfinite(v) else '-')
    out.append(f"| {d['img']} | ({float(d['yc']):.0f},{float(d['xc']):.0f}) | {float(d['cov']):.2f} | {cells[0]} | {cells[1]} | "
               f"{float(d['fz']):.2f} | {float(d['dcw']):.1f} | {float(d['dskin']):.1f} |")
open(f'{OUT}/C_tables.md', 'w').write('\n'.join(out)); print('\n'.join(out))
