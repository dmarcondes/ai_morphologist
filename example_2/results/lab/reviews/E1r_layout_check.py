"""E1r_layout_check: reviewer E's check of P's session-layout claims (REVIEW_P_1 l.83, RESPONSE_1 2.2).
Reads P's regenerated outputs in /tmp/revP/map/ (maps.pkl, stats.pkl, frames.csv, false_answers_vs_map.csv; run P1_map_s1_pairs,
s1_build, s1_stats, s1_visibility, s2_geom, s3_value first). Writes tables to stdout and /tmp/revE_r/*.png, /tmp/revE_r/*.txt.
Usage: python3 E1r_layout_check.py   (from reviews/)"""
import numpy as np, pickle, csv, collections, sys, os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from P1_map_lib import load_frames, apply, inv, match, SESS, L

MAP = '/tmp/revP/map'; OUT = '/tmp/revE_r'
F = load_frames()
M = pickle.load(open(f'{MAP}/maps.pkl', 'rb'))
SR = pickle.load(open(f'{MAP}/stats.pkl', 'rb'))['site_rows']
SITE = {(r['sess'], r['site']): r for r in SR}
FR = {r['frame']: r for r in csv.DictReader(open(f'{MAP}/frames.csv'))}
FA = list(csv.DictReader(open(f'{MAP}/false_answers_vs_map.csv')))
W_, H_ = 640, 512


def P_of(k):
    m = M[F[k]['sess']]
    return apply(inv(m['G'][k]), m['sites'])


def boxed_set(k):
    a = M[F[k]['sess']]['assign'][k]
    return set(a[a >= 0].tolist())


def inside(p, margin=0.0):  # same as P1_map_s3_value.inside
    return (p.real >= -0.5 + margin) & (p.real <= W_ - 0.5 - margin) & (p.imag >= -0.5 + margin) & (p.imag <= H_ - 0.5 - margin)


def in_view(p, margin):  # same as P1_map_s1_stats.in_view
    return (p.real >= margin) & (p.real <= W_ - 1 - margin) & (p.imag >= margin) & (p.imag <= H_ - 1 - margin)


def p_rule(k, z):
    """P's rule (P1_map_s3_value): nearest projected site within 0.5 medAT and that site not boxed in frame k."""
    P = P_of(k); d = np.abs(P - z); si = int(np.argmin(d))
    return (d[si] <= 0.5 * F[k]['medAT']) and (si not in boxed_set(k)), si, d[si]


def res_med(k):
    return float(FR[k]['res_med_px']) if FR[k].get('res_med_px') not in (None, '') else np.nan


out = []
pr = lambda s='': (out.append(s), print(s))

# ---------------- (a)
pr('## (a) false answers vs map')
nreg = len(FA); on_unb = [r for r in FA if r['within_0p5AT'] == '1' and r['site_boxed_in_frame'] == '0']
on_box = [r for r in FA if r['within_0p5AT'] == '1' and r['site_boxed_in_frame'] == '1']
pr(f'false answers in registered frames: {nreg}; within 0.5 AT of nearest site: {len(on_unb)+len(on_box)}; of which site unboxed: {len(on_unb)}')
for s in SESS:
    q = [r for r in FA if r['sess'] == s]; u = [r for r in on_unb if r['sess'] == s]
    pr(f'  {s}: {len(q)} false answers in registered frames, {len(u)} on unboxed site')
cnt = collections.Counter((r['sess'], int(r['nearest_site'])) for r in on_unb)
pr('on-unboxed-site answers by (session, site): ' + ', '.join(f'{s} {si}: {n}' for (s, si), n in cnt.most_common()))
pr('| frame | session | site | n boxes of site (session) | site majority | score | dist AT | frame res_med px |')
pr('|---|---|---|---|---|---|---|---|')
for r in on_unb:
    sr = SITE[(r['sess'], int(r['nearest_site']))]
    pr(f"| {r['frame']} | {r['sess']} | {r['nearest_site']} | {sr['n_frames']} | {sr['majority']} | {float(r['score']):.2f} | {float(r['dist_AT']):.2f} | {res_med(r['frame']):.2f} |")


# ---------------- (b), (c) + task 2
def site_obs(s, si):
    o = []
    for k, a in M[s]['assign'].items():
        for bi in np.where(a == si)[0]:
            o.append((k, int(bi)))
    return sorted(o)


def site_report(s, si, frames_filter=None):
    sr = SITE[(s, si)]
    obs = site_obs(s, si)
    regs = sorted(k for k in M[s]['G'])
    iv = [k for k in regs if in_view(P_of(k)[si], 0.5 * F[k]['medAT'])]
    ivc = [k for k in regs if inside(P_of(k)[si])]
    pr(f'\n## {s} site {si}: classes {sr["classes"]}; rel size mean {sr["rel_size_mean"]:.2f}; boxed in {len(obs)} frames; '
       f'in view (>=0.5 AT inside border) in {len(iv)} registered frames ({sr["in_view"]} in sites.csv), centre inside in {len(ivc)}; '
       f'in view and unboxed {sr["in_view_unboxed"]}')
    pr('boxed views:')
    pr('| frame | box idx | class | box size px | frame medAT px | resid box->site px | frame res_med px | operator found it |')
    pr('|---|---|---|---|---|---|---|---|')
    for k, bi in obs:
        f = F[k]; p = P_of(k)[si]
        o = f['mines']; _, found, _ = match(f['boxes'], o, f['thr'])
        pr(f"| {k} | {bi} | {f['cls'][bi]} | {f['s'][bi]:.1f} | {f['medAT']:.1f} | {abs(p - f['z'][bi]):.2f} | {res_med(k):.2f} | {'yes' if found[bi] >= 0 else 'no'} |")
    fa = [r for r in FA if r['sess'] == s and int(r['nearest_site']) == si]
    pr('false answers whose nearest site is this one:')
    pr('| frame | answer (y,x) | score | dist px | dist AT | within 0.5 AT | site boxed in frame | frame medAT px | frame res_med px | res_med AT |')
    pr('|---|---|---|---|---|---|---|---|---|---|')
    for r in fa:
        k = r['frame']; f = F[k]; z = float(r['x']) + 1j * float(r['y']); d = abs(P_of(k)[si] - z)
        pr(f"| {k} | ({float(r['y']):.0f},{float(r['x']):.0f}) | {float(r['score']):.2f} | {d:.2f} | {d/f['medAT']:.3f} | {r['within_0p5AT']} | "
           f"{r['site_boxed_in_frame']} | {f['medAT']:.1f} | {res_med(k):.2f} | {res_med(k)/f['medAT']:.3f} |")
    if frames_filter:
        pr(f'frames {frames_filter[0]}..{frames_filter[-1]}: per-frame status of site {si}')
        pr('| frame | registered | predicted (y,x) | in view | boxed | nearest operator answer: dist px (AT), score, on a box? | frame medAT | res_med px |')
        pr('|---|---|---|---|---|---|---|---|')
        for k in frames_filter:
            f = F[k]
            if k not in M[s]['G']:
                pr(f'| {k} | no | | | | | {f["medAT"]:.1f} | |'); continue
            p = P_of(k)[si]
            pts, found, used = match(f['boxes'], f['mines'], f['thr'])
            if len(pts):
                d = np.abs(pts[:, 1] + 1j * pts[:, 0] - p); j = int(np.argmin(d))
                na = f'{d[j]:.1f} ({d[j]/f["medAT"]:.2f}), {pts[j,2]:.2f}, {"box" if used[j] else "no box"}'
            else:
                na = 'none'
            pr(f"| {k} | yes | ({p.imag:.0f},{p.real:.0f}) | {int(in_view(p, 0.5*f['medAT']))} | {int(si in boxed_set(k))} | {na} | {f['medAT']:.1f} | {res_med(k):.2f} |")
    return obs, fa


obs16, fa16 = site_report('morning', 16)
obs5, fa5 = site_report('morning', 5, [f'f{i:04d}' for i in range(64, 73)])


# ---------------- task 3: sheets
def crop(img, cy, cx, W):
    h = W // 2
    y0, x0 = int(round(cy)) - h, int(round(cx)) - h
    pad = np.zeros((W, W, 3), np.uint8)
    ys, xs = max(y0, 0), max(x0, 0); ye, xe = min(y0 + W, H_), min(x0 + W, W_)
    pad[ys - y0:ye - y0, xs - x0:xe - x0] = img[ys:ye, xs:xe]
    return pad, y0, x0


def sheet(items, fn, title):
    n = len(items); per = 2; nr = (n + per - 1) // per
    fig, axs = plt.subplots(nr, 2 * per, figsize=(4.4 * per, 2.45 * nr))
    axs = np.atleast_2d(axs)
    for a in axs.flat:
        a.axis('off')
    for q, it in enumerate(items):
        row = axs[q // per, 2 * (q % per):2 * (q % per) + 2]
        k = it['frame']; f = F[k]
        W = int(max(48, round(4 * f['medAT'])))
        fac = max(1, int(round(180 / W)))
        rgb = np.load(f'{L}/data/{k}/rgb.npy'); lw = np.load(f'{L}/data/{k}/lwir.npy')
        for a, im, nm in zip(row, (rgb, lw), ('RGB', 'LWIR')):
            c, y0, x0 = crop(im, it['cy'], it['cx'], W)
            a.imshow(np.repeat(np.repeat(c, fac, 0), fac, 1), interpolation='nearest')
            tr = lambda y, x: ((y - y0 + 0.5) * fac - 0.5, (x - x0 + 0.5) * fac - 0.5)
            for bi, (b, cl) in enumerate(zip(f['boxes'], f['cls'])):  # all boxes in window
                yy, xx = tr(b[0] - 0.5, b[1] - 0.5)
                col = 'cyan' if cl.startswith('at') else 'yellow'
                a.add_patch(plt.Rectangle((xx, yy), (b[3] - b[1] + 1) * fac, (b[2] - b[0] + 1) * fac, fill=False, ec=col,
                                          lw=1.6 if bi == it.get('box', -1) else 0.7))
            py, px = tr(it['py'], it['px'])
            a.plot(px, py, '+', color='lime', ms=9, mew=1.2)  # predicted site position
            if it['kind'] == 'answer':
                ay, ax_ = tr(it['cy'], it['cx'])
                a.plot(ax_, ay, 'x', color='magenta', ms=9, mew=1.5)
            a.axis('on'); a.set_xlim(-0.5, W * fac - 0.5); a.set_ylim(W * fac - 0.5, -0.5); a.set_xticks([]); a.set_yticks([])
            a.set_title(f"{k} {it['label']}\nmedAT {f['medAT']:.1f}px win {W}px x{fac} {nm}", fontsize=7)
    fig.suptitle(title, fontsize=8)
    plt.tight_layout(rect=(0, 0, 1, 0.985)); plt.savefig(fn, dpi=110); plt.close()


def items_for(s, si, obs, fa_list):
    it = []
    for k, bi in obs:
        p = P_of(k)[si]; z = F[k]['z'][bi]
        it.append(dict(frame=k, kind='box', box=bi, cy=z.imag, cx=z.real, py=p.imag, px=p.real,
                       label=f"boxed {F[k]['cls'][bi]}"))
    its = []
    for r in fa_list:
        k = r['frame']; p = P_of(k)[si]
        its.append(dict(frame=k, kind='answer', cy=float(r['y']), cx=float(r['x']), py=p.imag, px=p.real,
                        label=f"answer score {float(r['score']):.1f}"))
    return it, its


b16, a16 = items_for('morning', 16, obs16, [r for r in fa16 if r['within_0p5AT'] == '1' and r['site_boxed_in_frame'] == '0'])
sheet(b16 + a16, f'{OUT}/site16.png', 'morning site 16: boxed views, then false answers on it (magenta x = answer, lime + = predicted site; cyan AT, yellow AP boxes)')
b5, a5 = items_for('morning', 5, obs5, [r for r in fa5 if r['within_0p5AT'] == '1' and r['site_boxed_in_frame'] == '0' and 'f0066' <= r['frame'] <= 'f0070'])
if len(b5) > 6:
    b5s = sorted(b5, key=lambda x: F[x['frame']]['medAT'])
    sel = np.unique(np.round(np.linspace(0, len(b5s) - 1, 6)).astype(int))
    b5 = [b5s[i] for i in sel]
sheet(b5 + a5, f'{OUT}/site5.png', 'morning site 5: boxed views (6 across heights), then unboxed answered views f0066-f0070')

# ---------------- task 4: chance
pr('\n## chance check: random points under P\'s rule')
rng = np.random.default_rng(12345)


def box_dist(f, y, x):
    b = f['boxes'].astype(float)
    if len(b) == 0:
        return np.full(len(y), np.inf)
    dy = np.maximum(np.maximum(b[None, :, 0] - y[:, None], 0), y[:, None] - b[None, :, 2])
    dx = np.maximum(np.maximum(b[None, :, 1] - x[:, None], 0), x[:, None] - b[None, :, 3])
    return np.hypot(dy, dx).min(1)


def rule_vec(k, y, x):
    P = P_of(k); z = x + 1j * y
    d = np.abs(z[:, None] - P[None]); si = d.argmin(1); dm = d.min(1)
    bx = boxed_set(k)
    return (dm <= 0.5 * F[k]['medAT']) & np.array([s not in bx for s in si])


nfa = collections.Counter(r['frame'] for r in FA)
res = {}
for excl in (20, 2):
    tab = collections.defaultdict(lambda: [0, 0.0, 0, 0])  # frames, expected, n fa, observed
    rows = []
    for k in sorted(nfa):
        f = F[k]; ys, xs = [], []
        while len(ys) < 200:
            y = rng.uniform(-0.5, H_ - 0.5, 2000); x = rng.uniform(-0.5, W_ - 0.5, 2000)
            ok = box_dist(f, y, x) >= excl
            ys += list(y[ok]); xs += list(x[ok])
        y = np.array(ys[:200]); x = np.array(xs[:200])
        fr = rule_vec(k, y, x).mean()
        obs = sum(1 for r in on_unb if r['frame'] == k)
        rows.append((k, f['sess'], nfa[k], obs, fr))
        t = tab[f['sess']]; t[0] += 1; t[1] += fr * nfa[k]; t[2] += nfa[k]; t[3] += obs
    res[excl] = (tab, rows)
    pr(f'\nexclusion: random points at least {excl} px from any box rectangle; 200 per frame')
    pr('| session | frames | false answers | observed on unboxed site | mean fraction of random points satisfying rule | expected by chance |')
    pr('|---|---|---|---|---|---|')
    for s in SESS + ['all']:
        q = [r for r in rows if s == 'all' or r[1] == s]
        if not q:
            continue
        pr(f'| {s} | {len(q)} | {sum(r[2] for r in q)} | {sum(r[3] for r in q)} | {np.mean([r[4] for r in q]):.3f} '
           f'(answer-weighted {sum(r[2]*r[4] for r in q)/sum(r[2] for r in q):.3f}) | {sum(r[2]*r[4] for r in q):.1f} |')
# second null: the operator's own sub-threshold candidates that are on no box (outside box +2 px, as in match())
pr('\nsecond null: operator candidates below threshold (score < 0) and on no box (outside box + 2 px), registered frames only')
pr('| session | score band | candidates | fraction satisfying P rule | expected among this session\'s false answers |')
pr('|---|---|---|---|---|')
for s in SESS + ['all']:
    for lo, hi in ((-2.0, 0.0), (-5.0, -2.0), (-np.inf, 0.0)):
        num = den = 0
        for k in sorted(M['morning']['G']) + sorted(M['noon']['G']) + sorted(M['afternoon']['G']):
            f = F[k]
            if s != 'all' and f['sess'] != s:
                continue
            o = f['mines']; o = o[(o[:, 2] < f['thr']) & (o[:, 2] >= lo) & (o[:, 2] < hi)]
            if not len(o):
                continue
            off = box_dist(f, o[:, 0], o[:, 1]) > 2.0
            o = o[off]
            if not len(o):
                continue
            num += rule_vec(k, o[:, 0], o[:, 1]).sum(); den += len(o)
        nf = sum(1 for r in FA if s == 'all' or r['sess'] == s)
        pr(f'| {s} | [{lo}, {hi}) | {den} | {num/max(den,1):.3f} | {nf*num/max(den,1):.1f} of {nf} |')
pr('\nper frame (exclusion 20 px): frame, session, n false, n on unboxed site, chance fraction')
pr('| frame | session | false answers | on unboxed site | chance fraction (20 px) | chance fraction (2 px) |')
pr('|---|---|---|---|---|---|')
for r20, r2 in zip(res[20][1], res[2][1]):
    pr(f'| {r20[0]} | {r20[1]} | {r20[2]} | {r20[3]} | {r20[4]:.3f} | {r2[4]:.3f} |')

# ---------------- addition: sites in view per registered frame
pr('\n## sites in view per registered frame')
for s in SESS:
    ns = len(M[s]['sites']); n2 = sum(1 for r in SR if r['sess'] == s and r['n_frames'] >= 2)
    n3 = sum(1 for r in SR if r['sess'] == s and r['n_frames'] >= 3)
    pr(f'{s}: layout has {ns} sites in total ({n2} boxed in >=2 frames, {n3} in >=3, {ns-n2} singletons); registered frames {len(M[s]["G"])}/{len(M[s]["K"])}')
allc = []
pr('| session | frames | definition | median | p99 | max | frames >16 | frames >21 | top frames (count) |')
pr('|---|---|---|---|---|---|---|---|---|')
for s in SESS:
    for nm, fn in (('centre inside frame', lambda P, f: inside(P)), ('>=0.5 AT inside border', lambda P, f: in_view(P, 0.5 * f['medAT']))):
        c = {k: int(fn(P_of(k), F[k]).sum()) for k in sorted(M[s]['G'])}
        v = np.array(list(c.values()))
        top = sorted(c.items(), key=lambda kv: -kv[1])[:5]
        pr(f'| {s} | {len(v)} | {nm} | {np.median(v):.0f} | {np.percentile(v, 99):.1f} | {v.max()} | {(v > 16).sum()} | {(v > 21).sum()} | '
           + ', '.join(f'{k} ({n})' for k, n in top) + ' |')
        if nm.startswith('centre'):
            allc += list(v)
v = np.array(allc)
pr(f'all sessions, centre inside: median {np.median(v):.0f}, p99 {np.percentile(v,99):.1f}, max {v.max()}, >16: {(v>16).sum()}, >21: {(v>21).sum()} of {len(v)} frames')
pr('same, counting only sites boxed in >=2 frames:')
for s in SESS:
    keep = np.array([SITE[(s, i)]['n_frames'] >= 2 for i in range(len(M[s]['sites']))])
    v = np.array([int((inside(P_of(k)) & keep).sum()) for k in sorted(M[s]['G'])])
    pr(f'  {s}: median {np.median(v):.0f}, p99 {np.percentile(v,99):.1f}, max {v.max()}, >16: {(v>16).sum()}, >21: {(v>21).sum()}')
open(f'{OUT}/E1r_layout_check.txt', 'w').write('\n'.join(out))
