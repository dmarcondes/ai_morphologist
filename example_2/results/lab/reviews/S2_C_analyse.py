"""S2-C analysis: tables 1a-1e, part 2 site series, figures. Reads /tmp/S2/C/raw.pkl.
usage: python3 reviews/S2_C_analyse.py -> /tmp/S2/C/results.md, series.tsv, series_*.png, check_f0030.png"""
import pickle, numpy as np, collections
from scipy.stats import spearmanr
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import sys
D = '/lab'
sys.path.insert(0, f'{D}/work/r2/layout'); import layout_tools as lt
OUT = '/tmp/S2/C'
TH = 2.5
SES = ['morning', 'noon', 'afternoon']
CLS = ['ap_plastic', 'ap_metal', 'at_plastic', 'at_metal']
R = pickle.load(open(f'{OUT}/raw.pkl', 'rb'))
rows, frs = R['rows'], R['frames']
FR = {f['frame']: f for f in frs}
L = []


def P(*a): L.append(' '.join(str(x) for x in a))


def show_sign(z1, z2):
    m = np.where(np.abs(z1) >= np.abs(z2), z1, z2)
    return (np.maximum(np.abs(z1), np.abs(z2)) >= TH), np.sign(m)


for r in rows:
    s, g = show_sign(np.array(r['z1']), np.array(r['z2'])); r['show'] = bool(s); r['hot'] = bool(g > 0)
    s, g = show_sign(np.array(r['z1u']), np.array(r['z2u'])); r['show_u'] = bool(s); r['hot_u'] = bool(g > 0)
    r['mat'] = 'metal' if 'metal' in r['cls'] else 'plastic'


def pct(x): return f'{100 * x:.0f}%' if np.isfinite(x) else '-'


def sizecl(r): return 'r<4' if r < 4 else ('4-6' if r < 6 else ('6-9' if r < 9 else 'r>=9'))


P('# S2-C: sign coherence of thermal contrast (January)\n')
P('All 217 lwir frames are palette ("ironbow") renderings by the 4-level test (0 grey); tau = R+G+B*clip((G-160)/60,0,1).')
P('z = K / (1.4826 MAD of K over 3000 random non-box centres, same r class); MAD is about the median, K is not re-centred.')
P('"showing" = max(|z1|,|z2|) >= 2.5; sign = sign of the larger. r = sqrt(h*w)/2, h = y1-y0.\n')

# ---------- null of the shift procedure
P('## 0. Null of the procedure (frame box radii placed at random non-box centres, shift re-optimised; 5 reps/frame)\n')
P('| session | n | P95 abs z1 unshifted | shifted | P95 abs z2 unshifted | shifted | showing unshifted | showing shifted | hot among showing (shifted) |')
P('|---|---|---|---|---|---|---|---|---|')
for s in SES + ['all']:
    N = np.concatenate([f['null'] for f in frs if s in ('all', f['ses'])])
    N = N[np.isfinite(N[:, 2:]).all(1)]
    su, gu = show_sign(N[:, 2], N[:, 3]); ss, gs = show_sign(N[:, 4], N[:, 5])
    P(f'| {s} | {len(N)} | {np.percentile(abs(N[:, 2]), 95):.2f} | {np.percentile(abs(N[:, 4]), 95):.2f} | '
      f'{np.percentile(abs(N[:, 3]), 95):.2f} | {np.percentile(abs(N[:, 5]), 95):.2f} | {pct(su.mean())} | {pct(ss.mean())} | {pct((gs[ss] > 0).mean())} |')
sh = np.array([(f['sy'], f['sx']) for f in frs])
P(f'\nFrame shifts (dy,dx): median ({np.median(sh[:, 0]):.0f},{np.median(sh[:, 1]):.0f}); '
  f'share at the +-8 border: {pct((np.abs(sh) == 8).any(1).mean())}; by session median: ' +
  ', '.join(f"{s} ({np.median([f['sy'] for f in frs if f['ses'] == s]):.0f},{np.median([f['sx'] for f in frs if f['ses'] == s]):.0f})" for s in SES))

# ---------- 1a
P('\n## 1a. Showing and hot share, session x class (shifted; [unshifted])\n')
P('| session | class | n | showing | hot among showing | showing [unsh] | hot [unsh] | median z1 | median z2 |')
P('|---|---|---|---|---|---|---|---|---|')
for s in SES:
    for c in CLS + ['all']:
        b = [r for r in rows if r['ses'] == s and (c == 'all' or r['cls'] == c)]
        if not b: continue
        sh_ = [r for r in b if r['show']]; shu = [r for r in b if r['show_u']]
        P(f"| {s} | {c} | {len(b)} | {pct(len(sh_) / len(b))} | {pct(np.mean([r['hot'] for r in sh_]) if sh_ else np.nan)} | "
          f"{pct(len(shu) / len(b))} | {pct(np.mean([r['hot_u'] for r in shu]) if shu else np.nan)} | "
          f"{np.median([r['z1'] for r in b]):.2f} | {np.median([r['z2'] for r in b]):.2f} |")
P('\nBy size class (shifted):\n')
P('| session | size | AP n | AP showing | AP hot | AT n | AT showing | AT hot |')
P('|---|---|---|---|---|---|---|---|')
for s in SES:
    for z in ['r<4', '4-6', '6-9', 'r>=9']:
        out = []
        for g in ('ap', 'at'):
            b = [r for r in rows if r['ses'] == s and r['cls'].startswith(g) and sizecl(r['r']) == z]
            sh_ = [r for r in b if r['show']]
            out += [str(len(b)), pct(len(sh_) / len(b)) if b else '-', pct(np.mean([r['hot'] for r in sh_])) if sh_ else '-']
        P(f'| {s} | {z} | ' + ' | '.join(out) + ' |')

# ---------- 1b
P('\n## 1b. Per frame (>= 3 showing boxes): hot share h_f\n')
byf = collections.defaultdict(list)
for r in rows: byf[r['frame']].append(r)
bins = ['0', '(0,.2]', '(.2,.4]', '(.4,.6]', '(.6,.8]', '(.8,1)', '1']


def binof(h):
    if h == 0: return 0
    if h == 1: return 6
    return 1 + min(int(np.ceil(h / .2)) - 1, 4)


P('| session | material | frames | ' + ' | '.join(bins) + ' | unanimous (>=2 showing of material) |')
P('|---|---|---|' + '---|' * 8)
diff = collections.Counter(); both = collections.Counter(); ties = collections.Counter()
for s in SES:
    for m in ('plastic', 'metal'):
        H = []; un = 0; nun = 0
        for fid, b in byf.items():
            if FR[fid]['ses'] != s: continue
            sh_ = [r for r in b if r['show']]
            if len(sh_) < 3: continue
            mm = [r['hot'] for r in sh_ if r['mat'] == m]
            if not mm: continue
            H.append(np.mean(mm))
            if len(mm) >= 2: nun += 1; un += (np.mean(mm) in (0, 1))
        cnt = np.bincount([binof(h) for h in H], minlength=7)
        P(f'| {s} | {m} | {len(H)} | ' + ' | '.join(map(str, cnt)) + f' | {un}/{nun} |')
    for fid, b in byf.items():
        if FR[fid]['ses'] != s: continue
        sh_ = [r for r in b if r['show']]
        if len(sh_) < 3: continue
        p = [r['hot'] for r in sh_ if r['mat'] == 'plastic']; q = [r['hot'] for r in sh_ if r['mat'] == 'metal']
        if p and q:
            hp, hq = np.mean(p), np.mean(q)
            if hp == .5 or hq == .5: ties[s] += 1; continue
            both[s] += 1; diff[s] += ((hp > .5) != (hq > .5))
P('\nFrames (>=3 showing) with both showing plastic and showing metal, majority signs not tied: ' +
  ', '.join(f'{s}: metal majority differs from plastic in {diff[s]}/{both[s]} (ties {ties[s]})' for s in SES))

# ---------- 1c
P('\n## 1c. Background clutter sign balance (3000 random non-box centres; r = median AT radius, and half)\n')
P('| session | r | stat | median P(z>=2.5) | median P(z<=-2.5) | median b_f | IQR b_f |')
P('|---|---|---|---|---|---|---|')
for f in frs:
    f['b'] = {}
    for key in ('rb1', 'rb2'):
        z1, z2 = f['bg'][f[key]]
        sh_, sg = show_sign(z1, z2)
        f['b'][key] = dict(z1=((z1 >= TH).mean(), (z1 <= -TH).mean()), z2=((z2 >= TH).mean(), (z2 <= -TH).mean()),
                           show=(((sg > 0) & sh_).mean(), ((sg < 0) & sh_).mean()))
    # pooled showing rule over both radii for b_f used in (d), add-one smoothed
    nh = sum(f['b'][k]['show'][0] * 3000 for k in ('rb1', 'rb2')); nc = sum(f['b'][k]['show'][1] * 3000 for k in ('rb1', 'rb2'))
    f['bf'] = (nh + 1) / (nh + nc + 2)
for s in SES:
    for key, lab in (('rb1', 'r_AT'), ('rb2', 'r_AT/2')):
        for st in ('z1', 'z2', 'show'):
            a = np.array([f['b'][key][st] for f in frs if f['ses'] == s])
            bf = a[:, 0] / np.maximum(a.sum(1), 1e-9)
            P(f'| {s} | {lab} | {st} | {np.median(a[:, 0]):.3f} | {np.median(a[:, 1]):.3f} | {np.median(bf):.2f} | '
              f'{np.percentile(bf, 25):.2f}-{np.percentile(bf, 75):.2f} |')
P('\nb_f used in (d) = add-one-smoothed hot share of "showing" random centres, both radii pooled.')

# ---------- 1d / 1e
for part, loo in (('1d', False), ('1e', True)):
    P(f'\n## {part}. Worth of a shared sign{" (leave-one-out h_f)" if loo else ""}\n')
    P('| session | frames | med ln(h/b) [q1,q3] | med ln((1-h)/(1-b)) [q1,q3] | showing mines | lose > 1 nat | gain > 1 nat |')
    P('|---|---|---|---|---|---|---|')
    losers = []
    for s in SES:
        A = []; B = []; nl = ng = ns = 0
        for fid, b in byf.items():
            f = FR[fid]
            if f['ses'] != s: continue
            sh_ = [r for r in b if r['show']]
            if not sh_: continue
            bf = f['bf']
            nh = sum(r['hot'] for r in sh_); n = len(sh_)
            h = (nh + 1) / (n + 2)
            A.append(np.log(h / bf)); B.append(np.log((1 - h) / (1 - bf)))
            for r in sh_:
                ns += 1
                if loo:
                    hh = (nh - r['hot'] + 1) / (n - 1 + 2)
                else:
                    hh = h
                g = np.log(hh / bf) if r['hot'] else np.log((1 - hh) / (1 - bf))
                r['gain_' + part] = g
                if g < -1:
                    nl += 1; losers.append((s, r['cls'], f"f{fid:04d}", lt.site_label(r['site']) if r['site'] >= 0 else '-',
                                           round(r['r'], 1), 'hot' if r['hot'] else 'cold', round(g, 2)))
                if g > 1: ng += 1
        A, B = np.array(A), np.array(B)
        P(f'| {s} | {len(A)} | {np.median(A):.2f} [{np.percentile(A, 25):.2f},{np.percentile(A, 75):.2f}] | '
          f'{np.median(B):.2f} [{np.percentile(B, 25):.2f},{np.percentile(B, 75):.2f}] | {ns} | {nl} | {ng} |')
    P(f'\nMines losing > 1 nat ({part}): (session, class, frame, site, r px, sign, ln factor)')
    cc = collections.Counter((l[0], l[1], l[5]) for l in losers)
    P('Counts by session/class/sign: ' + ', '.join(f'{k[0]}/{k[1]}/{k[2]}: {v}' for k, v in sorted(cc.items())))
    for l in losers: P('- ' + ' '.join(map(str, l)))

# ---------- Part 2
P('\n## 2. Time series by physical site (sites with >= 15 boxes)\n')
P('Spearman rho of z2 with frame index (t) and with r; z medians in first/middle/last third of the site\'s frames.\n')
P('| site | class | n | z1 thirds | z2 thirds | hot (showing) | showing | rho(z2,t) | rho(z2,r) | rho(r,t) | rho(Lbody,t) | rho(dL,t) | Lbody thirds |')
P('|---|---|---|---|---|---|---|---|---|---|---|---|---|')
sites = collections.defaultdict(list)
for r in rows:
    if r['site'] >= 0: sites[r['site']].append(r)
keep = {k: sorted(v, key=lambda r: r['frame']) for k, v in sites.items() if len(v) >= 15}
ST = {}


def pspear(a, b, c):
    """partial Spearman of a and b given c (Pearson of rank residuals)"""
    from scipy.stats import rankdata
    ra, rb, rc = rankdata(a), rankdata(b), rankdata(c)
    ea = ra - np.polyval(np.polyfit(rc, ra, 1), rc); eb = rb - np.polyval(np.polyfit(rc, rb, 1), rc)
    return np.corrcoef(ea, eb)[0, 1]


with open(f'{OUT}/series.tsv', 'w') as fo:
    fo.write('site\tlabel\tclass\tframe\tr\tz1\tz2\tdL\tLbody\tchroma\tshowing\thot\n')
    for k in sorted(keep):
        v = keep[k]; c = collections.Counter(r['cls'] for r in v).most_common(1)[0][0]
        for r in v:
            fo.write(f"{k}\t{lt.site_label(k)}\t{c}\tf{r['frame']:04d}\t{r['r']:.2f}\t{r['z1']:.3f}\t{r['z2']:.3f}\t{r['dL']:.2f}\t{r['Lbody']:.2f}\t{r['chroma']:.2f}\t{int(r['show'])}\t{int(r['hot'])}\n")
        t = np.array([r['frame'] for r in v]); z1 = np.array([r['z1'] for r in v]); z2 = np.array([r['z2'] for r in v])
        rr = np.array([r['r'] for r in v]); Lb = np.array([r['Lbody'] for r in v]); dL = np.array([r['dL'] for r in v])
        th = np.array_split(np.arange(len(v)), 3)
        sh_ = [r for r in v if r['show']]
        st = dict(cls=c, n=len(v), rzt=spearmanr(z2, t)[0], rzr=spearmanr(z2, rr)[0], rrt=spearmanr(rr, t)[0],
                  rLt=spearmanr(Lb, t)[0], rdt=spearmanr(dL, t)[0], rz1t=spearmanr(z1, t)[0],
                  pz1=pspear(z1, t, rr), pz2=pspear(z2, t, rr), pL=pspear(Lb, t, rr),
                  hot=np.mean([r['hot'] for r in sh_]) if sh_ else np.nan, show=len(sh_) / len(v))
        ST[k] = st
        f3 = lambda a: '/'.join(f'{np.median(a[i]):.1f}' for i in th)
        P(f"| {lt.site_label(k)} | {c} | {len(v)} | {f3(z1)} | {f3(z2)} | {pct(st['hot'])} | {pct(st['show'])} | "
          f"{st['rzt']:.2f} | {st['rzr']:.2f} | {st['rrt']:.2f} | {st['rLt']:.2f} | {st['rdt']:.2f} | {f3(Lb)} |")

P('\nMedian over sites of Spearman rho, by session x class (n sites):\n')
P('| session | class | sites | rho(z1,t) | rho(z2,t) | rho(z2,r) | rho(r,t) | rho(Lbody,t) | rho(dL,t) | partial rho(z1,t given r) | partial rho(z2,t given r) | partial rho(Lbody,t given r) |')
P('|---|---|---|---|---|---|---|---|---|---|---|---|')
for si, s in enumerate(SES):
    for c in CLS:
        ks = [k for k in ST if k // 100 == si + 1 and ST[k]['cls'] == c]
        if not ks: continue
        g = lambda key: np.median([ST[k][key] for k in ks])
        P(f"| {s} | {c} | {len(ks)} | {g('rz1t'):.2f} | {g('rzt'):.2f} | {g('rzr'):.2f} | {g('rrt'):.2f} | {g('rLt'):.2f} | {g('rdt'):.2f} | {g('pz1'):.2f} | {g('pz2'):.2f} | {g('pL'):.2f} |")
        if s == 'morning':
            for k in ks: P(f"|  | {lt.site_label(k)} | 1 | {ST[k]['rz1t']:.2f} | {ST[k]['rzt']:.2f} | {ST[k]['rzr']:.2f} | {ST[k]['rrt']:.2f} | {ST[k]['rLt']:.2f} | {ST[k]['rdt']:.2f} | {ST[k]['pz1']:.2f} | {ST[k]['pz2']:.2f} | {ST[k]['pL']:.2f} |")

# figures
for si, s in enumerate(SES):
    ks = [k for k in sorted(keep) if k // 100 == si + 1]
    if not ks: continue
    nc = 6; nr = int(np.ceil(len(ks) / nc))
    for kind in ('thermal', 'visible'):
        fig, ax = plt.subplots(nr, nc, figsize=(3 * nc, 2.2 * nr), squeeze=False)
        for a, k in zip(ax.ravel(), ks):
            v = keep[k]; t = [r['frame'] for r in v]
            if kind == 'thermal':
                a.plot(t, [r['z1'] for r in v], '.-', ms=3, lw=.6, label='z1')
                a.plot(t, [r['z2'] for r in v], '.-', ms=3, lw=.6, label='z2')
                a.axhline(0, c='k', lw=.6); a.axhline(TH, c='grey', lw=.4, ls=':'); a.axhline(-TH, c='grey', lw=.4, ls=':')
            else:
                a.plot(t, [r['dL'] for r in v], '.-', ms=3, lw=.6, label='dL')
                a2 = a.twinx(); a2.plot(t, [r['Lbody'] for r in v], '.-', ms=3, lw=.6, c='C3', label='L body')
                a2.tick_params(labelsize=6)
                a.axhline(0, c='k', lw=.6)
            a.set_title(f"{lt.site_label(k)} {ST[k]['cls']} n={ST[k]['n']}", fontsize=7); a.tick_params(labelsize=6)
        for a in ax.ravel()[len(ks):]: a.axis('off')
        ax[0, 0].legend(fontsize=6)
        fig.suptitle(f'{s}: {"z1 (blue), z2 (orange)" if kind == "thermal" else "dL (blue, left), body L (red, right)"} vs frame index')
        fig.tight_layout(); fig.savefig(f'{OUT}/series_{s}_{kind}.png', dpi=90); plt.close(fig)

# check figure
fid = 30
lw = np.load(f'{D}/data/f{fid:04d}/lwir.npy')
fig, a = plt.subplots(figsize=(12.8, 10.24), dpi=100)
a.imshow(lw, extent=(-.5, 639.5, 511.5, -.5)); f = FR[fid]
for r in byf[fid]:
    y, x = r['cy'] + f['sy'], r['cx'] + f['sx']
    a.add_patch(plt.Circle((x, y), r['r'], fill=False, ec='cyan', lw=.8))
    a.add_patch(plt.Circle((x, y), 2 * r['r'], fill=False, ec='cyan', lw=.4, ls=':'))
    a.text(x + 2 * r['r'], y, f"{r['cls'][:4]} {r['z1']:.1f}/{r['z2']:.1f}", color='w', fontsize=8,
           bbox=dict(fc='k', alpha=.5, lw=0))
a.set_title(f"f{fid:04d} lwir, boxes at shifted centres (dy,dx)=({f['sy']},{f['sx']}), labels z1/z2"); a.axis('off')
fig.tight_layout(); fig.savefig(f'{OUT}/check_f0030.png'); plt.close(fig)

open(f'{OUT}/results.md', 'w').write('\n'.join(L) + '\n')
print('\n'.join(L))
