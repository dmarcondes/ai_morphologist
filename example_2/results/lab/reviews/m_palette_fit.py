"""Reviewer M, palette step 1-2. Checks the lab's fitted palette curves (work/palette_A.npy, palette_B.npy), re-fits one
curve per rendering (M: f0001-f0075, N: f0076-f0158, F: f0159-f0217) from locally flat lwir pixels, defines
t = normalised arc-length of the nearest polyline point, and tabulates the lab scalar along the curve.
Outputs (only under /tmp/revM): curve_M/N/F.npy, palette_fit.txt.   usage: python3 reviews/m_palette_fit.py"""
import os
for k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[k] = '1'
import sys, json, importlib.util, numpy as np
from scipy import ndimage as ndi
spec = importlib.util.spec_from_file_location('fm_pal', 'operators/final/model.py'); fm = importlib.util.module_from_spec(spec)
sys.modules['fm_pal'] = fm; spec.loader.exec_module(fm)
OUT = '/tmp/revM'; os.makedirs(OUT, exist_ok=True)
SESS = dict(M=(1, 75), N=(76, 158), F=(159, 217)); SNAME = dict(M='morning', N='noon', F='afternoon')
LOG = []
def log(*a):
    s = ' '.join(str(x) for x in a); print(s); LOG.append(s)

def project(P, C):
    """nearest point of polyline C to each row of P: (arc length position normalised to [0,1], distance)"""
    P = np.asarray(P, np.float32).reshape(-1, 3); C = np.asarray(C, np.float32)
    seg = C[1:] - C[:-1]; L = np.linalg.norm(seg, axis=1); cum = np.concatenate([[0], np.cumsum(L)])
    best = np.full(len(P), np.inf, np.float32); tb = np.zeros(len(P), np.float32)
    for i in range(len(seg)):
        if L[i] < 1e-9: continue
        a = np.clip(((P - C[i]) @ seg[i]) / L[i] ** 2, 0, 1)
        d = np.sum((P - (C[i] + a[:, None] * seg[i])) ** 2, axis=1)
        m = d < best; best[m] = d[m]; tb[m] = cum[i] + a[m] * L[i]
    return tb / cum[-1], np.sqrt(best)

def t_image(lw, C):
    t, _ = project(lw.reshape(-1, 3), C); return t.reshape(lw.shape[:2])

def curve_at(C, t):
    seg = np.linalg.norm(np.diff(C, axis=0), axis=1); cum = np.concatenate([[0], np.cumsum(seg)]) / seg.sum()
    return np.array([np.interp(t, cum, C[:, k]) for k in range(3)]).T

def session_of(i):
    return 'M' if i <= 75 else ('N' if i <= 158 else 'F')

def sample_frames(a, b, n=30):
    return sorted(set(np.round(np.linspace(a, b, n)).astype(int)))

def lab_s(X):
    X = np.asarray(X, np.float32); return fm.thermal_scalar(X.reshape(1, -1, 3)).ravel()

def flat_sample(ids, rng):
    """flat pixels (3x3 summed channel range <= 9, as the lab), plus, since hot spots are small and never flat,
    pixels of range <= 30 in the parts of the lab scalar's range that have < 200 flat pixels in the frame"""
    S = []; A = []
    for i in ids:
        lw = np.load('data/f%04d/lwir.npy' % i).astype(np.float32)
        r = sum(ndi.maximum_filter(lw[..., c], 3) - ndi.minimum_filter(lw[..., c], 3) for c in range(3))
        s = fm.thermal_scalar(lw); X = lw.reshape(-1, 3); r = r.ravel(); s = s.ravel()
        A.append(X[rng.choice(len(X), 4000, replace=False)])
        e = np.linspace(0, 765, 41); bi = np.clip(np.digitize(s, e) - 1, 0, 39)
        for b in range(40):
            m = np.where((bi == b) & (r <= 9))[0]
            if len(m) < 200: m = np.where((bi == b) & (r <= 30))[0]
            if len(m) > 150: m = rng.choice(m, 150, replace=False)
            S.append(X[m])
    return np.concatenate(S), np.concatenate(A)

def fit_curve(S, K=60, iters=8):
    u = lab_s(S); u = (u - u.min()) / (u.max() - u.min())
    for it in range(iters):
        e = np.linspace(0, 1, K + 1); C = []
        for a, b in zip(e[:-1], e[1:]):
            m = (u >= a) & (u <= b)
            if m.sum() >= 15: C.append(np.median(S[m], 0))
        C = np.array(C)
        Cs = C.copy(); Cs[1:-1] = (C[:-2] + 2 * C[1:-1] + C[2:]) / 4   # light smoothing, ends kept
        C = Cs; u, d = project(S, C)
    return C

if __name__ == '__main__':
    rng = np.random.default_rng(0)
    np.set_printoptions(linewidth=220, suppress=True)
    log('== lab curves (work/palette_A.npy: f0001-f0158, work/palette_B.npy: f0159-f0217)')
    labC = dict(A=np.load('work/palette_A.npy'), B=np.load('work/palette_B.npy'))
    for n, C in labC.items():
        log(n, 'knots', len(C), ':', np.round(C).astype(int).tolist())
        dB = np.diff(C[:, 2]); dR = np.diff(C[:, 0])
        log('  sign changes of dR along the curve: %d, of dB: %d' % ((np.diff(np.sign(dR[dR != 0])) != 0).sum(), (np.diff(np.sign(dB[dB != 0])) != 0).sum()))
    samples = {}
    for k, (a, b) in SESS.items():
        samples[k] = flat_sample(sample_frames(a, b), rng)
    log('\n== per-session check: median B of flat pixels with G<=25 at given R (rendering differences)')
    for k in SESS:
        S = samples[k][0]; row = []
        for R in [140, 160, 180, 200, 220, 240]:
            m = (S[:, 1] <= 25) & (np.abs(S[:, 0] - R) < 4)
            row.append('R%d:B=%s' % (R, ('%.0f' % np.median(S[m, 2])) if m.sum() > 30 else 'n/a'))
        log(' ', SNAME[k], ' '.join(row), ' G floor (1%% of all pixels) %.0f' % np.percentile(samples[k][1][:, 1], 1))
    curves = {}
    log('\n== re-fitted curves (one per rendering), knots every 4th:')
    for k in SESS:
        C = fit_curve(samples[k][0]); curves[k] = C; np.save('%s/curve_%s.npy' % (OUT, k), C)
        log(k, SNAME[k], 'knots', len(C), 'length %.0f' % np.linalg.norm(np.diff(C, axis=0), axis=1).sum(), ':', np.round(C[::4]).astype(int).tolist(), 'last', np.round(C[-1]).astype(int).tolist())
    log('\n== distance (RGB units) of pixels to the curve: quantiles 50/90/99 %')
    log('   sample: 30 frames per rendering; "all" = 4000 random pixels/frame, "flat" = fitting sample')
    for k in SESS:
        Sf, Sa = samples[k]
        lab = labC['A' if k in 'MN' else 'B']
        for nm, C in [('own curve ' + k, curves[k]), ('lab curve ' + ('A' if k in 'MN' else 'B'), lab)]:
            qa = np.percentile(project(Sa, C)[1], [50, 90, 99]); qf = np.percentile(project(Sf, C)[1], [50, 90, 99])
            log('  %-9s %-12s all: %5.1f %5.1f %5.1f | flat: %5.1f %5.1f %5.1f' % (SNAME[k], nm, *qa, *qf))
    log('\n== lab scalar s along the own curve, t = 0..1 step 0.05; slope ds/dt per interval / mean slope')
    tg = np.linspace(0, 1, 21)
    for k in SESS:
        Ct = curve_at(curves[k], tg); s = lab_s(Ct); sl = np.diff(s) / 0.05; ms = (s[-1] - s[0]) / 1.0; ns = sl / ms
        log(k, SNAME[k], 'RGB at t:', np.round(Ct).astype(int).tolist())
        log('  s(t):', ' '.join('%.0f' % x for x in s))
        log('  norm slope:', ' '.join('%.2f' % x for x in ns))
        dec = np.where(sl < 0)[0]
        log('  decreasing intervals:', ', '.join('[%.2f,%.2f] (%.2f)' % (tg[i], tg[i + 1], ns[i]) for i in dec) if len(dec) else 'none')
        pos = ns[ns > 0]
        log('  slope max/min (over intervals with positive slope): %.2f / %.3f = %.1f; min over all intervals %.3f' % (pos.max(), pos.min(), pos.max() / pos.min(), ns.min()))
        log('  mean normalised slope t in [0,0.5]: %.2f, [0.5,1]: %.2f; [0,0.25] %.2f, [0.25,0.5] %.2f, [0.5,0.75] %.2f, [0.75,1] %.2f' % (ns[:10].mean(), ns[10:].mean(), ns[:5].mean(), ns[5:10].mean(), ns[10:15].mean(), ns[15:].mean()))
        # finer check of monotonicity on 1000 points
        tf = np.linspace(0, 1, 1001); sf = lab_s(curve_at(curves[k], tf)); df = np.diff(sf)
        log('  fine grid (1000 steps): %d decreasing steps, total decrease %.1f, t of decreases: %s' % ((df < 0).sum(), -df[df < 0].sum(), np.round(tf[:-1][df < 0][[0, -1]], 3).tolist() if (df < 0).any() else '-'))
    log('\n== deciles of t over pixels (4000 random pixels from each of the 30 sampled frames per session)')
    for k in SESS:
        t = project(samples[k][1], curves[k])[0]
        log('  %-9s t deciles 10..90: %s ; fraction t<0.25 %.2f, 0.25-0.5 %.2f, 0.5-0.75 %.2f, >0.75 %.2f' % (SNAME[k], ' '.join('%.2f' % x for x in np.percentile(t, np.arange(10, 100, 10))),
            (t < .25).mean(), ((t >= .25) & (t < .5)).mean(), ((t >= .5) & (t < .75)).mean(), (t >= .75).mean()))
    open(OUT + '/palette_fit.txt', 'w').write('\n'.join(LOG) + '\n')
