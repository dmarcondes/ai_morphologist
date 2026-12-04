"""S2-G analyse: tables for the 'absorptance law' test from /tmp/S2/G/raw.pkl -> /tmp/S2/G/results.md, scatter_*.png,
check_f0107.png"""
import sys, csv, pickle, numpy as np
from scipy.stats import spearmanr
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from PIL import Image, ImageDraw

D = '/lab'; OUT = '/tmp/S2/G'
RB = [3.0, 5.0, 8.0, 12.0]; SES = ['morning', 'noon', 'afternoon']
CLS = ['ap_plastic', 'ap_metal', 'at_plastic', 'at_metal']
CELLS = [(v, t) for v in ('dark', 'bright') for t in ('warm', 'neutral', 'cold')]
res = pickle.load(open(f'{OUT}/raw.pkl', 'rb'))
out = []
P = out.append


def tcls(z):
    return 'warm' if z >= 1.5 else ('cold' if z <= -1.5 else 'neutral')


def vis(d):
    return 'dark' if d < 0 else 'bright'


def cell(d, z):
    return (vis(d), tcls(z))


P('# S2-G: "absorptance law" test (dark & warm = body, dark & cool = clutter)\n')
nb = sum(f['border'] for f in res)
P(f'Shift: S2-C stored frame shift, set to 0 for {nb}/217 frames where it was on the +-8 border; the same shift used for '
  'boxes and background. tau, z1, z2, normalisation as in reviews/S2_C_compute.py (normalisation recomputed per frame, '
  'own random draw). L = CIELAB L* of rgb. dL, dLb = mean L on disc r minus mean L on annulus 1.5r..2.5r; boxes r = '
  'sqrt(h*w)/2. "Near a box" = inside the box dilated by 1.5 x max(h,w) on each side. warm: z >= 1.5, cold: z <= -1.5.\n')

# ---------- 1
P('## 1. Background Spearman(L, tau), per frame (pixels not near boxes, 20,000 per frame)\n')
P('| session | sigma | frames | median | q1 | q3 | share > 0 |'); P('|---|---|---|---|---|---|---|')
for s in SES:
    for sg in (2, 4):
        c = np.array([f['corr'][sg] for f in res if f['ses'] == s]); c = c[np.isfinite(c)]
        q = np.percentile(c, [50, 25, 75])
        P(f'| {s} | {sg} | {len(c)} | {q[0]:+.3f} | {q[1]:+.3f} | {q[2]:+.3f} | {np.mean(c > 0):.0%} |')
P('\nPositive = brighter pixels are warmer (the canopy side of the hypothesis predicts positive).\n')

# ---------- 2
bgc = {}   # (ses, r, statk) -> counts dict cell->n
for f in res:
    for r in RB:
        dLb, z1, z2 = f['bg'][r]
        if len(dLb) == 0: continue
        m = np.abs(dLb) > f['p95'][r]
        for k, z in (('z1', z1), ('z2', z2)):
            d = bgc.setdefault((f['ses'], r, k), {c: 0 for c in CELLS})
            for a, b in zip(dLb[m], z[m]): d[cell(a, b)] += 1


def row_shares(d):
    s = []
    for v in ('dark', 'bright'):
        n = sum(d[(v, t)] for t in ('warm', 'neutral', 'cold'))
        s.append((n, [d[(v, t)] / n if n else np.nan for t in ('warm', 'neutral', 'cold')]))
    return s


def fmt(d):
    (nd, sd), (nbr, sb) = row_shares(d)
    f = lambda x: '-' if not np.isfinite(x) else f'{x:.0%}'
    return f'{nd} | {f(sd[0])} | {f(sd[1])} | {f(sd[2])} | {nbr} | {f(sb[0])} | {f(sb[1])} | {f(sb[2])}'


HDR = '| dark n | dark: warm | neutral | cold | bright n | bright: warm | neutral | cold |'
SEP = '|---|---|---|---|---|---|---|---|'
P('## 2. Background compact visible anomalies (|dLb| > frame P95 for that r; 3000 centres/frame/r), shares within visible sign\n')
P('Thermal class from zb (z1-type). n = anomalies (about 150 per frame and r).\n')
P('| session | r ' + HDR); P('|---|---' + SEP)
for s in SES:
    for r in RB: P(f'| {s} | {r:g} | ' + fmt(bgc[(s, r, 'z1')]) + ' |')
    tot = {c: sum(bgc[(s, r, 'z1')][c] for r in RB) for c in CELLS}
    P(f'| {s} | all | ' + fmt(tot) + ' |')
P('\nSame with z2-type thermal class (disc 2r vs 2.6r..4r):\n')
P('| session | r ' + HDR); P('|---|---' + SEP)
for s in SES:
    for r in RB: P(f'| {s} | {r:g} | ' + fmt(bgc[(s, r, 'z2')]) + ' |')

# ---------- 3
rows = []
for f in res:
    for r in f['rows']:
        r = dict(r); r['anom'] = bool(np.isfinite(f['p95'][r['rb']]) and abs(r['dL']) > f['p95'][r['rb']])
        rows.append(r)
rows = [r for r in rows if np.isfinite(r['dL'])]


def cnt(rs, k):
    d = {c: 0 for c in CELLS}
    for r in rs:
        if np.isfinite(r[k]): d[cell(r['dL'], r[k])] += 1
    return d


P('\n## 3. Mines (boxes): same 2x3 table\n')
for k in ('z1', 'z2'):
    for restr in (True, False):
        P(f'\n### thermal class from {k}, {"restricted to |dL| > frame/r-class P95 (like-for-like)" if restr else "unrestricted"}\n')
        P('| session | class ' + HDR); P('|---|---' + SEP)
        for s in SES:
            for c in CLS + ['all']:
                rs = [r for r in rows if r['ses'] == s and (c == 'all' or r['cls'] == c) and (r['anom'] or not restr)]
                P(f'| {s} | {c} | ' + fmt(cnt(rs, k)) + ' |')
P('\nShare of boxes passing the P95 |dL| cut, by session: ' + ', '.join(
    f"{s} {np.mean([r['anom'] for r in rows if r['ses'] == s]):.0%} (n={sum(r['ses'] == s for r in rows)})" for s in SES))

P('\n### by physical mine (site), unrestricted, z1 (counts dark-warm/dark-neutral/dark-cold | bright-warm/neutral/cold); '
  'median dL, z1, z2\n')
P('| site | class | n | restricted n | dark W/N/C | bright W/N/C | med dL | med z1 | med z2 |'); P('|---|---|---|---|---|---|---|---|---|')
sites = {}
for r in rows:
    if r['site'] >= 0: sites.setdefault(r['site_label'], []).append(r)
SIT = {}
for lab in sorted(sites, key=lambda l: (SES.index(l.split(':')[0]), int(l.split(':')[1]))):
    rs = sites[lab]; d = cnt(rs, 'z1')
    cl = max(set(r['cls'] for r in rs), key=lambda c: sum(r['cls'] == c for r in rs))
    md = [np.nanmedian([r[k] for r in rs]) for k in ('dL', 'z1', 'z2')]
    SIT[lab] = (cl, len(rs), *md)
    P(f"| {lab} | {cl} | {len(rs)} | {sum(r['anom'] for r in rs)} | {d[('dark','warm')]}/{d[('dark','neutral')]}/{d[('dark','cold')]} | "
      f"{d[('bright','warm')]}/{d[('bright','neutral')]}/{d[('bright','cold')]} | {md[0]:+.1f} | {md[1]:+.2f} | {md[2]:+.2f} |")
P(f"\nBoxes with no site: {sum(r['site'] < 0 for r in rows)}\n")
P('### Spearman across physical mines of a session (one point per site, medians over its boxes; sites with >= 3 boxes)\n')
P('| session | sites | rho(dL,z1) | p | rho(dL,z2) | p | sites dark&warm (z1>=1.5) | dark&cold | bright&warm | bright&cold |')
P('|---|---|---|---|---|---|---|---|---|---|')
for s in SES:
    it = [(l, v) for l, v in SIT.items() if l.startswith(s + ':') and v[1] >= 3]
    dl = np.array([v[2] for _, v in it]); z1 = np.array([v[3] for _, v in it]); z2 = np.array([v[4] for _, v in it])
    a = spearmanr(dl, z1); b = spearmanr(dl, z2)
    P(f'| {s} | {len(it)} | {a[0]:+.2f} | {a[1]:.2f} | {b[0]:+.2f} | {b[1]:.2f} | {np.sum((dl<0)&(z1>=1.5))} | '
      f'{np.sum((dl<0)&(z1<=-1.5))} | {np.sum((dl>=0)&(z1>=1.5))} | {np.sum((dl>=0)&(z1<=-1.5))} |')
    fig, ax = plt.subplots(1, 2, figsize=(13, 6))
    for k, (zz, nm) in enumerate(((z1, 'z1'), (z2, 'z2'))):
        for (l, v), x, y in zip(it, dl, zz):
            col = {'ap_plastic': 'tab:green', 'ap_metal': 'tab:orange', 'at_plastic': 'tab:blue', 'at_metal': 'tab:red'}[v[0]]
            ax[k].scatter(x, y, c=col, s=20 + v[1])
            ax[k].annotate(f"{l.split(':')[1]} {v[0]}", (x, y), fontsize=7)
        ax[k].axhline(0, c='k', lw=.5); ax[k].axvline(0, c='k', lw=.5)
        ax[k].set_xlabel('median dL (L* disc r - annulus 1.5r..2.5r)'); ax[k].set_ylabel(f'median {nm}')
        r_ = spearmanr(dl, zz)[0]
        ax[k].set_title(f'{s}: {nm} vs dL, {len(it)} sites, Spearman {r_:+.2f} (law predicts negative)')
    fig.tight_layout(); fig.savefig(f'{OUT}/scatter_{s}.png', dpi=110); plt.close(fig)

# ---------- 4
miss = []
for e in csv.DictReader(open('/tmp/S2/E/errors.tsv'), delimiter='\t'):
    if e['kind'].startswith('miss'): miss.append((e['frame'], float(e['y']), float(e['x']), e['kind']))
bykey = {}
for r in rows: bykey.setdefault(r['frame'], []).append(r)
for r in rows: r['miss'] = False
unmatched = 0
for fr, y, x, k in miss:
    c = bykey.get(fr, [])
    if not c: unmatched += 1; continue
    j = int(np.argmin([np.hypot(r['cy'] - y, r['cx'] - x) for r in c]))
    if np.hypot(c[j]['cy'] - y, c[j]['cx'] - x) < 1.0: c[j]['miss'] = True
    else: unmatched += 1


def probs(d):
    n = sum(d.values()); return {c: (d[c] + .5) / (n + 3) for c in CELLS}, n


P(f'\n## 4. Worth in nats: ln[P(cell | mine) / P(cell | background anomaly)]\n')
P('Mine side = restricted (like-for-like) boxes. Background P is r-matched: mixture over r in {3,5,8,12} of the session\'s '
  'background anomaly distributions, weighted by the mine boxes\' r-class counts. Add-0.5 smoothing. "transfer" = P(cell|mine) '
  f'from the two other sessions (pooled restricted boxes). {len(miss)} misses in errors.tsv, {unmatched} not matched to a box.\n')
for k in ('z1', 'z2'):
    P(f'\n### thermal class from {k}\n')
    P('| session | cell | mines n | P mine | bg n | P bg | ln ratio | ln ratio (transfer) | all boxes n (unrestricted) | misses (all) |')
    P('|---|---|---|---|---|---|---|---|---|---|')
    summ = []
    for s in SES:
        mr = [r for r in rows if r['ses'] == s and r['anom'] and np.isfinite(r[k])]
        wr = {rb: sum(r['rb'] == rb for r in mr) for rb in RB}; wt = sum(wr.values())
        pb = {c: 0. for c in CELLS}; nbg = {c: 0 for c in CELLS}
        for rb in RB:
            pr, _ = probs(bgc[(s, rb, k)])
            for c in CELLS: pb[c] += wr[rb] / wt * pr[c]; nbg[c] += bgc[(s, rb, k)][c]
        pm, nm = probs(cnt(mr, k))
        ot = [r for r in rows if r['ses'] != s and r['anom'] and np.isfinite(r[k])]
        pt, _ = probs(cnt(ot, k))
        cm = cnt(mr, k)
        allr = [r for r in rows if r['ses'] == s and np.isfinite(r[k])]
        ca = cnt(allr, k); cmi = cnt([r for r in allr if r['miss']], k)
        W = {c: np.log(pm[c] / pb[c]) for c in CELLS}; WT = {c: np.log(pt[c] / pb[c]) for c in CELLS}
        for c in CELLS:
            P(f'| {s} | {c[0]}/{c[1]} | {cm[c]} | {pm[c]:.3f} | {nbg[c]} | {pb[c]:.3f} | {W[c]:+.2f} | {WT[c]:+.2f} | {ca[c]} | {cmi[c]} |')
        for nmW, WW in (('own', W), ('transfer', WT)):
            for setn, rs in (('restricted', mr), ('all boxes', allr)):
                cs = [cell(r['dL'], r[k]) for r in rs]
                hi = [c for c in cs if WW[c] > 1]; lo = [c for c in cs if WW[c] < -1]
                mh = sum(1 for r, c in zip(rs, cs) if r['miss'] and WW[c] > 1)
                ml = sum(1 for r, c in zip(rs, cs) if r['miss'] and WW[c] < -1)
                summ.append(f'| {s} | {nmW} | {setn} | {len(rs)} | {len(hi)} | {len(lo)} | {sum(r["miss"] for r in rs)} | {mh} | {ml} |')
    P(f'\nBoxes in cells worth > +1 nat / < -1 nat ({k}):\n')
    P('| session | worth from | box set | n boxes | in > +1 nat | in < -1 nat | misses in set | misses > +1 | misses < -1 |')
    P('|---|---|---|---|---|---|---|---|---|')
    out.extend(summ)

open(f'{OUT}/results.md', 'w').write('\n'.join(out) + '\n')

# ---------- 5
fr = next(f for f in res if f['frame'] == 'f0107')
lw = np.load(f'{D}/data/f0107/lwir.npy')
im = Image.fromarray(lw).resize((1280, 1024), Image.NEAREST); dr = ImageDraw.Draw(im)
bx = np.load(f'{D}/data/f0107/frame_target.npz', allow_pickle=True)['boxes']
for r, b in zip(fr['rows'], bx):
    y0, x0, y1, x1 = [int(v) for v in b]
    dr.rectangle([2 * x0, 2 * y0, 2 * x1 + 1, 2 * y1 + 1], outline=(0, 255, 0))
    dr.text((2 * x0, 2 * y1 + 4), f"{r['dL']:+.1f} / {r['z1']:+.1f} {r['cls']}", fill=(0, 255, 0))
dr.text((5, 5), f"f0107 noon lwir x2, labels dL / z1 (shift {fr['sy']},{fr['sx']} applied to z, not to drawing)", fill=(255, 255, 255))
im.save(f'{OUT}/check_f0107.png')
print('ok')
