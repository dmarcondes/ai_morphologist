"""S2_B item 1: per-frame scale truth, discreteness (1-D k-means on log2), runs, geometry. Outputs in /tmp/S2/B/."""
import sys, json, numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
LAB = '/lab'; OUT = '/tmp/S2/B'
sys.path.insert(0, LAB + '/work/r2/layout'); import layout_tools as lt
H, W = 512, 640
def session(n): return 'morning' if n <= 75 else ('noon' if n <= 158 else 'afternoon')
SES = ('morning', 'noon', 'afternoon')

rows = []
for i in range(1, 218):
    f = 'f%04d' % i
    t = np.load('%s/data/%s/frame_target.npz' % (LAB, f), allow_pickle=True)
    b = t['boxes'].astype(float); c = np.array([str(x) for x in t['classes']])
    at = np.array([x.startswith('at') for x in c])
    inner = (b[:, 0] > 0) & (b[:, 1] > 0) & (b[:, 2] < H - 1) & (b[:, 3] < W - 1)
    sel = at & inner
    s = float(np.median(np.sqrt((b[sel, 2] - b[sel, 0] + 1) * (b[sel, 3] - b[sel, 1] + 1)))) if sel.any() else np.nan
    rows.append((f, i, session(i), int(at.sum()), int(sel.sum()), s, float(lt.frame_at_size(f)), bool(lt.registered(f))))
with open(OUT + '/scale_truth.tsv', 'w') as fh:
    fh.write('frame\tsession\tn_AT\tn_AT_inner\ts_AT\tat_size_layout\tregistered\n')
    for r in rows: fh.write('%s\t%s\t%d\t%d\t%.2f\t%.2f\t%d\n' % (r[0], r[2], r[3], r[4], r[5], r[6], r[7]))

idx = np.array([r[1] for r in rows]); ses = np.array([r[2] for r in rows]); sAT = np.array([r[5] for r in rows]); A = np.array([r[6] for r in rows])
y = np.log2(A)

def kmeans1d(x, k):
    # exact optimal 1-D k-means by DP on sorted values
    xs = np.sort(x); n = len(xs); cs = np.concatenate([[0], np.cumsum(xs)]); cs2 = np.concatenate([[0], np.cumsum(xs ** 2)])
    def cost(a, b):  # [a,b)
        m = b - a; s = cs[b] - cs[a]; return cs2[b] - cs2[a] - s * s / m
    D = np.full((k + 1, n + 1), np.inf); B = np.zeros((k + 1, n + 1), int); D[0, 0] = 0
    for j in range(1, k + 1):
        for b in range(j, n + 1):
            a = np.arange(j - 1, b); m = b - a; sm = cs[b] - cs[a]
            v = D[j - 1, a] + cs2[b] - cs2[a] - sm * sm / m
            q = int(np.argmin(v)); D[j, b] = v[q]; B[j, b] = a[q]
    cuts = []; b = n
    for j in range(k, 0, -1): a = B[j, b]; cuts.append((a, b)); b = a
    cuts = cuts[::-1]; cent = np.array([xs[a:b].mean() for a, b in cuts])
    bounds = [(xs[a], xs[b - 1]) for a, b in cuts]
    lab = np.argmin(np.abs(x[:, None] - cent[None]), 1)
    return cent, lab, D[k, n], bounds

def silhouette(x, lab):
    d = np.abs(x[:, None] - x[None]); s = []
    for i in range(len(x)):
        same = lab == lab[i];
        if same.sum() <= 1: s.append(0); continue
        a = d[i, same].sum() / (same.sum() - 1)
        b = min(d[i, lab == l].mean() for l in np.unique(lab) if l != lab[i]); s.append((b - a) / max(a, b))
    return float(np.mean(s))

def gap(x, k, B=50, rng=np.random.default_rng(0)):
    _, _, w, _ = kmeans1d(x, k); ref = []
    for _ in range(B):
        u = rng.uniform(x.min(), x.max(), len(x)); ref.append(np.log(kmeans1d(u, k)[2]))
    ref = np.array(ref); return float(ref.mean() - np.log(w)), float(ref.std() * np.sqrt(1 + 1 / B))

def rsd(v): v = np.asarray(v); return float(1.4826 * np.median(np.abs(v - np.median(v)))) if len(v) > 1 else np.nan

L = []
L.append('# Item 1: is the frame scale discrete?\n')
L.append('Truth per frame: `lt.frame_at_size` (layout-predicted AT box size, px), n = %d frames (registered %d); s_AT (median sqrt((h+1)(w+1)) of inner AT boxes) exists in %d frames. corr(log s_AT, log at_size) = %.3f; median s_AT/at_size = %.3f.\n'
         % (len(A), sum(r[7] for r in rows), np.isfinite(sAT).sum(), np.corrcoef(np.log(sAT[np.isfinite(sAT)]), np.log(A[np.isfinite(sAT)]))[0, 1], np.nanmedian(sAT / A)))
L.append('at_size per session (px): ' + '; '.join('%s n=%d min %.1f median %.1f max %.1f' % (s, (ses == s).sum(), A[ses == s].min(), np.median(A[ses == s]), A[ses == s].max()) for s in SES) + '\n')

# k-means k=1..8 pooled
L.append('## 1-D k-means on log2(at_size), pooled (n = %d)\n' % len(y))
L.append('| k | centres (px) | adjacent ratios | W_k | gap (sd) | silhouette | robust sd of log2 within groups | group n |')
L.append('|---|---|---|---|---|---|---|---|')
res = {}
for k in range(1, 9):
    c, lab, w, bnd = kmeans1d(y, k); g, gs = gap(y, k)
    sil = silhouette(y, lab) if k > 1 else np.nan
    res[k] = (c, lab, w, g, gs, sil, bnd)
    L.append('| %d | %s | %s | %.3f | %.3f (%.3f) | %.3f | %s | %s |' % (k, ' '.join('%.1f' % 2 ** v for v in c), ' '.join('%.2f' % 2 ** (c[j + 1] - c[j]) for j in range(k - 1)),
             w, g, gs, sil, ' '.join('%.3f' % rsd(y[lab == j]) for j in range(k)), ' '.join(str((lab == j).sum()) for j in range(k))))
gk = [k for k in range(1, 8) if res[k][3] >= res[k + 1][3] - res[k + 1][4]]
L.append('\nGap-statistic choice (smallest k with gap_k >= gap_{k+1} - s_{k+1}): k = %s. Best silhouette: k = %d.\n' % (gk[0] if gk else 'none', max(range(2, 9), key=lambda k: res[k][5])))

# largest gaps in sorted log2 values
ys = np.sort(y); dg = np.diff(ys); o = np.argsort(dg)[::-1][:8]
L.append('Largest gaps between sorted values (log2 units; between px values): ' + '; '.join('%.3f (%.1f|%.1f)' % (dg[j], 2 ** ys[j], 2 ** ys[j + 1]) for j in sorted(o)) + '. Median gap between neighbours %.4f.\n' % np.median(dg))

# per session k-means
for s in SES:
    ys_ = y[ses == s]
    L.append('### %s (n = %d)\n' % (s, len(ys_)))
    L.append('| k | centres (px) | ratios | gap (sd) | silhouette | robust sd log2 | n |'); L.append('|---|---|---|---|---|---|---|')
    gg = {}
    for k in range(1, 8):
        c, lab, w, bnd = kmeans1d(ys_, k); g, gs = gap(ys_, k, B=30); sil = silhouette(ys_, lab) if k > 1 else np.nan; gg[k] = (g, gs)
        L.append('| %d | %s | %s | %.3f (%.3f) | %.3f | %s | %s |' % (k, ' '.join('%.1f' % 2 ** v for v in c), ' '.join('%.2f' % 2 ** (c[j + 1] - c[j]) for j in range(k - 1)), g, gs, sil,
                 ' '.join('%.3f' % rsd(ys_[lab == j]) for j in range(k)), ' '.join(str((lab == j).sum()) for j in range(k))))
    gk = [k for k in range(1, 7) if gg[k][0] >= gg[k + 1][0] - gg[k + 1][1]]
    L.append('\ngap choice: k = %s\n' % (gk[0] if gk else 'none'))

# geometry
f_px = 640 / (2 * np.tan(np.radians(22.5)))
L.append('## Geometry (HFOV 45 deg over 640 px: focal %.1f px; px per metre = %.1f/H)\n' % (f_px, f_px))
L.append('| H (m) | body 0.23 m | 0.30 m | 0.33 m | 0.30 m + 4 px box |'); L.append('|---|---|---|---|---|')
for Hh in (5, 10, 15, 20):
    L.append('| %d | %.1f | %.1f | %.1f | %.1f |' % (Hh, 0.23 * f_px / Hh, 0.30 * f_px / Hh, 0.33 * f_px / Hh, 0.30 * f_px / Hh + 4))
KSEL = 5
c = res[KSEL][0]
L.append('\nImplied height of the k=%d pooled centres, H = D*f/(s - m) for body D and box margin m:\n' % KSEL)
L.append('| centre (px) | D=0.23,m=0 | D=0.30,m=0 | D=0.33,m=0 | D=0.23,m=4 | D=0.30,m=4 | D=0.33,m=4 |'); L.append('|---|---|---|---|---|---|---|')
for v in c:
    s_ = 2 ** v
    L.append('| %.1f | ' % s_ + ' | '.join('%.1f' % (D * f_px / (s_ - m)) for m in (0, 4) for D in (0.23, 0.30, 0.33)) + ' |')

# runs along the frame index, using k-level labels (k = KSEL pooled)
for KK in (4, 5, 6):
    lab = res[KK][1]
    runs = []; cur = 1; ch = 0; npair = 0
    for j in range(1, len(lab)):
        if ses[j] != ses[j - 1]: runs.append(cur); cur = 1; continue
        npair += 1
        if lab[j] == lab[j - 1]: cur += 1
        else: runs.append(cur); cur = 1; ch += 1
    runs.append(cur); runs = np.array(runs)
    L.append('\nRuns along frame index at k=%d levels (within sessions): %d runs, lengths median %d, mean %.1f, max %d; distribution %s; level changes between consecutive frames: %d of %d pairs (%.2f).' % (
        KK, len(runs), np.median(runs), runs.mean(), runs.max(), dict(zip(*np.unique(runs, return_counts=True))), ch, npair, ch / npair))
# relative step between consecutive frames
dl = np.abs(np.diff(y))[ses[1:] == ses[:-1]]
L.append('\n|log2 ratio| of at_size between consecutive frames (n = %d pairs): median %.3f, share < 0.05: %.2f, share > 0.3: %.2f.\n' % (len(dl), np.median(dl), (dl < 0.05).mean(), (dl > 0.3).mean()))
L.append('Level sequence (k=5 labels, 0=smallest) by session:\n')
for s in SES:
    L.append('- %s: `%s`' % (s, ''.join(str(v) for v in res[5][1][ses == s])))
open(OUT + '/item1.md', 'w').write('\n'.join(L) + '\n')
np.savez(OUT + '/truth.npz', idx=idx, ses=ses, sAT=sAT, A=A, **{'cent%d' % k: res[k][0] for k in res}, **{'lab%d' % k: res[k][1] for k in res})

# plots
fig, ax = plt.subplots(4, 1, figsize=(9, 9), sharex=True)
bins = np.arange(2.4, 6.0, 0.025)
for a, s in zip(ax, SES + ('all',)):
    m = (ses == s) if s != 'all' else np.ones(len(y), bool)
    a.hist(y[m], bins=bins); a.set_ylabel('%s (n=%d)' % (s, m.sum()))
    for v in res[5][0]: a.axvline(v, color='r', lw=0.6)
    for Hh in (5, 10, 15, 20): a.axvline(np.log2(0.30 * f_px / Hh + 4), color='g', ls='--', lw=0.8)
ax[-1].set_xlabel('log2(layout AT box size, px); red: k=5 centres; green dashed: 0.30 m + 4 px at 5/10/15/20 m')
plt.tight_layout(); plt.savefig(OUT + '/scale_hist.png', dpi=110); plt.close()
fig, a = plt.subplots(figsize=(11, 4.5))
for s, col in zip(SES, 'brg'):
    m = ses == s; a.semilogy(idx[m], A[m], '.', color=col, label=s)
    mm = m & np.isfinite(sAT); a.semilogy(idx[mm], sAT[mm], 'x', color=col, ms=3, alpha=0.5)
for v in res[5][0]: a.axhline(2 ** v, color='k', lw=0.4)
a.set_xlabel('frame index'); a.set_ylabel('AT size px (dot layout, x boxes)'); a.legend()
plt.tight_layout(); plt.savefig(OUT + '/scale_seq.png', dpi=110); plt.close()
print(open(OUT + '/item1.md').read())
