"""S2_B item 3: height cues that need no mines (texture scale of visible luminance and thermal scalar; spacing of organiser answers)."""
import sys, os, numpy as np
from multiprocessing import Pool
from scipy import ndimage as ndi
from scipy.stats import spearmanr
LAB = '/lab'; OUT = '/tmp/S2/B'
sys.path.insert(0, LAB + '/reviews'); from S2_B_truth_lib import kmeans1d
SES = ('morning', 'noon', 'afternoon')
H, W = 512, 640
fy = np.fft.fftfreq(H)[:, None]; fx = np.fft.fftfreq(W)[None, :]; FR = np.sqrt(fy ** 2 + fx ** 2)
WIN = np.outer(np.hanning(H), np.hanning(W))
yy, xx = np.mgrid[-H // 2:H // 2, -W // 2:W // 2]; RR = np.sqrt(yy ** 2 + xx ** 2)

def thermal_scalar(a):
    a = a.astype(float)
    if np.abs(a[..., 0] - a[..., 1]).mean() < 2 and np.abs(a[..., 1] - a[..., 2]).mean() < 2: return a.mean(2), 1
    R, G, B = a[..., 0], a[..., 1], a[..., 2]; return R + G + B * np.clip((G - 160) / 60, 0, 1), 0

def feats(img):
    x = img - img.mean()
    P = np.abs(np.fft.fft2(x * WIN)) ** 2
    band = (FR >= 0.02) & (FR <= 0.25)
    cen = float((FR[band] * P[band]).sum() / P[band].sum())
    edges = np.exp(np.linspace(np.log(0.02), np.log(0.25), 16)); fb = []; pb = []
    for a, b in zip(edges[:-1], edges[1:]):
        m = (FR >= a) & (FR < b)
        if m.any(): fb.append(np.sqrt(a * b)); pb.append(P[m].mean())
    slope = float(np.polyfit(np.log(fb), np.log(pb), 1)[0])
    # autocorrelation (zero-padded, unwindowed), radially averaged
    F = np.fft.fft2(x, (2 * H, 2 * W)); ac = np.real(np.fft.ifft2(np.abs(F) ** 2)); ac = np.fft.fftshift(ac)[H // 2:H // 2 + H, W // 2:W // 2 + W]
    ac = ac / ac[H // 2, W // 2]
    rb = np.rint(RR).astype(int); prof = np.bincount(rb.ravel(), ac.ravel()) / np.bincount(rb.ravel())
    j = np.argmax(prof < 0.5); hw = float(j - 1 + (prof[j - 1] - 0.5) / (prof[j - 1] - prof[j])) if j > 0 else np.nan
    g = ndi.gaussian_filter(img, 1.0); mx = (g == ndi.maximum_filter(g, 3)) & (g > ndi.minimum_filter(g, 3))
    mx[:2] = mx[-2:] = False; mx[:, :2] = mx[:, -2:] = False
    dens = float(mx.sum() / ((H - 4) * (W - 4)) * 1000)
    return cen, slope, hw, dens

def job(i):
    f = 'f%04d' % i
    rgb = np.load('%s/data/%s/rgb.npy' % (LAB, f)).astype(float); lw = np.load('%s/data/%s/lwir.npy' % (LAB, f))
    Y = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]
    T, grey = thermal_scalar(lw)
    o = np.load('%s/organiser_runs/round_2/outputs/%s.npz' % (LAB, f)); m = o['mines']; p = m[m[:, 2] >= 0][:, :2] if len(m) else np.zeros((0, 2))
    if len(p) >= 2:
        d = np.sqrt(((p[:, None] - p[None]) ** 2).sum(-1)); np.fill_diagonal(d, np.inf); d0 = float(np.median(d.min(1)))
    else: d0 = np.nan
    return (i,) + feats(Y) + feats(T) + (grey, d0, len(p))

NAMES = ['vis_psd_centroid', 'vis_psd_slope', 'vis_acf_halfwidth', 'vis_maxima_density', 'th_psd_centroid', 'th_psd_slope', 'th_acf_halfwidth', 'th_maxima_density']

def pav(x, y):  # increasing isotonic fit; returns predictor
    o = np.argsort(x); xs = x[o]; ys = y[o].astype(float); w = np.ones(len(ys)); v = list(ys); ww = list(w); blocks = [[k] for k in range(len(ys))]
    i = 0
    while i < len(v) - 1:
        if v[i] > v[i + 1]:
            nv = (v[i] * ww[i] + v[i + 1] * ww[i + 1]) / (ww[i] + ww[i + 1]); v[i] = nv; ww[i] += ww[i + 1]; blocks[i] += blocks[i + 1]
            del v[i + 1], ww[i + 1], blocks[i + 1]; i = max(i - 1, 0)
        else: i += 1
    fit = np.empty(len(ys))
    for b, val in zip(blocks, v): fit[b] = val
    return lambda q: np.interp(q, xs, fit)

def loso(feat, ly, ses, K):
    """isotonic map feature -> log2 at_size on two sessions, snapped to K levels from those sessions; returns per-session (n, level acc, within 1.125 unsnapped, chance=majority level)"""
    out = {}
    for S in SES:
        tr = (ses != S) & np.isfinite(feat); te = (ses == S) & np.isfinite(feat)
        rho = spearmanr(feat[tr], ly[tr])[0]; sg = 1 if rho >= 0 else -1
        f = pav(sg * feat[tr], ly[tr]); pr = f(sg * feat[te])
        c, *_ = kmeans1d(ly[tr], K)
        lt_ = np.argmin(np.abs(ly[te][:, None] - c), 1); lp = np.argmin(np.abs(pr[:, None] - c), 1)
        maj = np.bincount(np.argmin(np.abs(ly[tr][:, None] - c), 1), minlength=K).argmax()
        out[S] = (te.sum(), (lt_ == lp).mean(), (np.abs(pr - ly[te]) <= np.log2(1.125)).mean(), (lt_ == maj).mean())
    return out

if __name__ == '__main__':
    cache = OUT + '/texture_feats.npy'
    if not os.path.exists(cache):
        with Pool(4) as p: R = np.array(p.map(job, range(1, 218), chunksize=4))
        np.save(cache, R)
    R = np.load(cache)
    Tz = np.load(OUT + '/truth.npz', allow_pickle=True); ses = Tz['ses']; A = Tz['A']; ly = np.log2(A)
    F = {n: R[:, 1 + k] for k, n in enumerate(NAMES)}; grey = R[:, 9]; d0 = R[:, 10]; nans = R[:, 11]
    F['d0_answers'] = d0
    with open(OUT + '/texture_feats.tsv', 'w') as fh:
        fh.write('frame\tsession\tat_size\t' + '\t'.join(F) + '\tlwir_grey\tn_answered\n')
        for j in range(len(A)): fh.write('f%04d\t%s\t%.2f\t' % (j + 1, ses[j], A[j]) + '\t'.join('%.5g' % F[n][j] for n in F) + '\t%d\t%d\n' % (grey[j], nans[j]))
    L = ['# Item 3: height cues that need no mines\n',
         'Features per frame (n = 217): visible luminance Y = 0.299R+0.587G+0.114B; thermal scalar = channel mean if the lwir is grey (%d frames), else R+G+B*clip((G-160)/60,0,1) (%d frames). '
         'PSD: Hann-windowed periodogram; centroid = power-weighted mean radial frequency over 0.02-0.25 cyc/px; slope = LS slope of log mean power vs log f in 15 log bins over the same band. '
         'ACF half-width = radial lag where the (zero-padded, radially averaged) autocorrelation falls to 0.5 (px). Maxima density = strict 3x3 local maxima of the sigma=1 px Gaussian-smoothed image per 1000 px. '
         'd0 = median nearest-neighbour distance among organiser round-2 answers with score >= 0 (frames with >= 2 answers).\n' % (grey.sum(), (1 - grey).sum())]
    L.append('## Spearman correlation with log at_size\n')
    L.append('| feature | morning (n) | noon (n) | afternoon (n) | pooled (n) |'); L.append('|---|---|---|---|---|')
    for n, v in F.items():
        cells = []
        for S in SES + ('all',):
            m = np.isfinite(v) & ((ses == S) if S != 'all' else True); cells.append('%+.2f (%d)' % (spearmanr(v[m], ly[m])[0], m.sum()))
        L.append('| %s | %s |' % (n, ' | '.join(cells)))
    for K in (4, 5, 6):
        L.append('\n## Leave-one-session-out: isotonic map (fitted on the two other sessions) then snapped to K = %d levels of the two other sessions\n' % K)
        L.append('Cells: level accuracy / share of unsnapped predictions within x1.125 of truth; "majority" = always predict the most frequent training level.\n')
        L.append('| feature | morning | noon | afternoon | all |'); L.append('|---|---|---|---|---|')
        maj = None
        for n, v in F.items():
            o = loso(v, ly, ses, K); N = sum(o[S][0] for S in SES)
            L.append('| %s | %s | %.2f / %.2f (n=%d) |' % (n, ' | '.join('%.2f / %.2f (n=%d)' % (o[S][1], o[S][2], o[S][0]) for S in SES),
                     sum(o[S][1] * o[S][0] for S in SES) / N, sum(o[S][2] * o[S][0] for S in SES) / N, N))
            maj = o
        L.append('| majority level | %s | |' % ' | '.join('%.2f' % maj[S][3] for S in SES))
    L.append('\n## In-session, in-sample (optimistic upper bound): isotonic map fitted and evaluated on the same session, K = 5 levels of that session\n')
    L.append('Cells: level accuracy / within x1.125.\n'); L.append('| feature | morning | noon | afternoon |'); L.append('|---|---|---|---|')
    for n, v in F.items():
        cells = []
        for S in SES:
            m = (ses == S) & np.isfinite(v); sg = 1 if spearmanr(v[m], ly[m])[0] >= 0 else -1; pr = pav(sg * v[m], ly[m])(sg * v[m])
            c, *_ = kmeans1d(ly[m], 5); lt_ = np.argmin(np.abs(ly[m][:, None] - c), 1); lp = np.argmin(np.abs(pr[:, None] - c), 1)
            cells.append('%.2f / %.2f (n=%d)' % ((lt_ == lp).mean(), (np.abs(pr - ly[m]) <= np.log2(1.125)).mean(), m.sum()))
        L.append('| %s | %s |' % (n, ' | '.join(cells)))
    # session offsets of the visible features
    L.append('\nMedian feature value per session at the 10 m level (at_size 23-31 px), showing session offsets:\n')
    L.append('| feature | ' + ' | '.join('%s (n=%d)' % (S, ((ses == S) & (A > 23) & (A < 31)).sum()) for S in SES) + ' |'); L.append('|---|---|---|---|')
    for n, v in F.items():
        L.append('| %s | %s |' % (n, ' | '.join('%.4g' % np.nanmedian(v[(ses == S) & (A > 23) & (A < 31)]) for S in SES)))
    # d0 / at_size
    L.append('\n## (c) d0 from the organiser answers\n')
    L.append('| session | n | median d0/at_size | IQR | Spearman(d0, at_size) | median n answered |'); L.append('|---|---|---|---|---|---|')
    for S in SES + ('all',):
        m = np.isfinite(d0) & ((ses == S) if S != 'all' else True); r = d0[m] / A[m]; q = np.percentile(r, [25, 75])
        L.append('| %s | %d | %.2f | %.2f-%.2f | %+.2f | %d |' % (S, m.sum(), np.median(r), q[0], q[1], spearmanr(d0[m], A[m])[0], np.median(nans[m])))
    L.append('\nd0 alone as a scale estimate: at_size_hat = d0 / (median d0/at_size of the two other sessions), LOSO; and within session (ratio from the same session, in-sample):\n')
    L.append('| session | n | LOSO within x1.125 | LOSO within x1.25 | LOSO level acc K=5 | in-session within x1.125 | in-session level acc K=5 |'); L.append('|---|---|---|---|---|---|---|')
    tot = []
    for S in SES:
        tr = (ses != S) & np.isfinite(d0); te = (ses == S) & np.isfinite(d0)
        k_ = np.median(d0[tr] / A[tr]); e = np.log2(d0[te] / k_) - ly[te]
        ki = np.median(d0[te] / A[te]); ei = np.log2(d0[te] / ki) - ly[te]
        c, *_ = kmeans1d(ly[tr], 5); lt_ = np.argmin(np.abs(ly[te][:, None] - c), 1)
        lp = np.argmin(np.abs((ly[te] + e)[:, None] - c), 1); lpi = np.argmin(np.abs((ly[te] + ei)[:, None] - c), 1)
        row = (te.sum(), (np.abs(e) <= np.log2(1.125)).mean(), (np.abs(e) <= np.log2(1.25)).mean(), (lt_ == lp).mean(), (np.abs(ei) <= np.log2(1.125)).mean(), (lt_ == lpi).mean())
        tot.append(row); L.append('| %s | %d | %.2f | %.2f | %.2f | %.2f | %.2f |' % ((S,) + row))
    t = np.array(tot); N = t[:, 0].sum(); L.append('| all | %d | %s |' % (N, ' | '.join('%.2f' % ((t[:, j] * t[:, 0]).sum() / N) for j in range(1, 6))))
    open(OUT + '/item3.md', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
