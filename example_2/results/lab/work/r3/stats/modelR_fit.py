"""R4, part 1: model R (contaminated rim) estimated on rings DEFINED BY THE BOXES.

Reuses, with attribution, the method of referee M's scripts reviews/m2_ringlr_collect.py (exact weights, per-pixel
psi on a ring), reviews/m2_ringlr_tables.py (ML of (1-eps) U + eps vM(0, kappa) per bin of w, harmonics, background
check) and reviews/m2_ringlr_derive.py (isotonic smoothing of eps, kappa, e; c0, c1 from the interpolated eps, kappa).
Differences from the referee: rings from every box not touching the frame border (no operator answers used), radius
chosen among three grid radii by the box's own mean cos psi; tables at w = 0, 0.5, ..., 12; leave-one-session-out.

Definitions.
  * per order (1: structure tensor of the whitened colours, 2: squared Hessian; sigma_v = 1 px, as model.py):
    theta = principal axis, energy = trace; w = -ln((N-k+1)/N), k = ascending exact rank of the energy in the frame
    (N = 512*640, no cap, max ln N = 12.7).
  * ring of a box: centre = box centre rounded to the pixel, (h, w) = (y1-y0+1, x1-x0+1), r0 = 0.5 sqrt(h w) - 2;
    candidate radii = the grid radius of P['radii'] closest to r0 and its two neighbours on the grid; chosen = the one
    with the largest mean over the ring pixels of cos psi, both orders pooled; ring = pixels with | |y-c| - r | <= 0.75.
    Boxes used: y0 >= 1, x0 >= 1, y1 <= H-2, x1 <= W-2 (not touching the border), and ring entirely inside the frame.
  * psi = 2(theta - phi), phi = polar angle of the pixel about the centre.
  * background: per box ring, 3 rings of the same radius at random centres (seeded) whose distance to every box is
    >= 1.5 x that box's size (referee's rule), ring inside the frame.
  * bins of w: [0,.5) [.5,1) [1,1.5) [1.5,2) [2,3) [3,4) [4,5) [5,6) [6,8) [8,13).
  * per bin: (eps, kappa) by ML (Nelder-Mead on logit eps, log kappa, 4 starts); e = ln(n_bin / N_ring-pixels / P_exp(bin)),
    P_exp(bin) = exp(-a) - exp(-b) (last bin: down to 1/N), i.e. ln[g(w) e^w] averaged over the bin.
  * smoothing: eps, kappa, e made non-decreasing in w by weighted isotonic regression (PAVA, weights = pixel counts) at
    the bin mean of w; linear between bin means, constant outside; c0, c1 = Fourier coefficients of
    h(psi) = ln[1 - eps + eps exp(kappa cos psi)/I0(kappa)] (4096-point rule on [0, 2pi)) on a fine grid of w (step 0.01),
    then tabulated at w = 0, 0.5, ..., 12 (linear interpolation of the fine grid; constant beyond 12).
Usage: python3 work/r3/stats/modelR_fit.py [collect] [fit]   (both by default)
Outputs: work/r3/cache/modelR_pix.npz (pixels), work/r3/cache/modelR.pkl, work/r3/tables/modelR_fit.txt"""
import os
for _k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[_k] = '1'
import sys, pickle, numpy as np, multiprocessing as mp
from scipy import ndimage as ndi
from scipy.optimize import minimize
from scipy.special import i0e
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import lab
ROOT = lab.ROOT; CACHE = os.path.join(ROOT, 'work/r3/cache'); TAB = os.path.join(ROOT, 'work/r3/tables')
EDGES = np.array([0, .5, 1, 1.5, 2, 3, 4, 5, 6, 8, 13.])
LABELS = ['0-0.5', '0.5-1', '1-1.5', '1.5-2', '2-3', '3-4', '4-5', '5-6', '6-8', '8-13']
NPIX = 512 * 640
PEXP = np.exp(-EDGES[:-1]) - np.concatenate([np.exp(-EDGES[1:-1]), [1.0 / NPIX]])
PSI = np.linspace(0, 2 * np.pi, 4096, endpoint=False)
WFINE = np.arange(0, 13.0001, 0.01); WGRID = np.arange(0, 12.0001, 0.5)
SE = ['morning', 'noon', 'afternoon']; HW = 0.75

# ------------------------------------------------------------------ fields (after reviews/m2_ringlr_collect.py)
def w_exact(tr):
    a = tr.ravel(); N = a.size; k = np.empty(N, np.float64); k[np.argsort(a, kind='stable')] = np.arange(1, N + 1)
    return (-np.log((N - k + 1) / N)).reshape(tr.shape).astype(np.float32)

def unit_fields(chans, sigma):
    """[(cos 2theta, sin 2theta, energy)] for order 1 (orientation_field) and order 2 (line_field), as model.py"""
    Jxx = Jyy = Jxy = 0; Sxx = Syy = Sxy = 0
    for c in chans:
        gy = ndi.gaussian_filter(c, sigma, order=(1, 0)); gx = ndi.gaussian_filter(c, sigma, order=(0, 1))
        Jxx = Jxx + gx * gx; Jyy = Jyy + gy * gy; Jxy = Jxy + gx * gy
        hxx = ndi.gaussian_filter(c, sigma, order=(0, 2)); hyy = ndi.gaussian_filter(c, sigma, order=(2, 0)); hxy = ndi.gaussian_filter(c, sigma, order=(1, 1))
        Sxx = Sxx + hxx * hxx + hxy * hxy; Syy = Syy + hyy * hyy + hxy * hxy; Sxy = Sxy + hxy * (hxx + hyy)
    out = []
    for a, b, c in ((Jxx, Jyy, Jxy), (Sxx, Syy, Sxy)):
        nrm = np.sqrt((a - b) ** 2 + 4 * c ** 2) + 1e-12
        out.append(((a - b) / nrm, 2 * c / nrm, a + b))
    return out

_OFF = {}
def offsets(r):
    if r not in _OFF:
        R = int(np.ceil(r + HW)) + 1; yy, xx = np.mgrid[-R:R + 1, -R:R + 1]; m = np.abs(np.hypot(yy, xx) - r) <= HW
        _OFF[r] = (yy[m], xx[m], R)
    return _OFF[r]

def ring_pix(F, cy, cx, r):
    dy, dx, _ = offsets(r); y = cy + dy; x = cx + dx; phi = np.arctan2(dy, dx); res = []
    for c2, s2, w in F:
        c = c2[y, x]; s = s2[y, x]
        cp = c * np.cos(2 * phi) + s * np.sin(2 * phi); sp_ = s * np.cos(2 * phi) - c * np.sin(2 * phi)
        res.append((w[y, x], np.mod(np.arctan2(sp_, cp), 2 * np.pi).astype(np.float32)))
    return res

def inside(cy, cx, r, H, W):
    R = offsets(r)[2]; return cy - R >= 0 and cx - R >= 0 and cy + R < H and cx + R < W

def collect_frame(f):
    M = lab.model(); P = M.PARAMS; radii = P['radii']; d = os.path.join(ROOT, 'data', f)
    B, cl = lab.targets()[f]; B = np.asarray(B, float).reshape(-1, 4)
    if len(B) == 0: return f, []
    rgb = np.load(d + '/rgb.npy'); H, W = rgb.shape[:2]
    F = [(c2, s2, w_exact(e)) for c2, s2, e in unit_fields(M.colour_coordinates(rgb, P), P['sigma_v'])]
    rng = np.random.default_rng(20261128 + int(f[1:])); out = []
    bs = np.maximum(B[:, 2] - B[:, 0], B[:, 3] - B[:, 1]) + 1 if len(B) else np.zeros(0)
    for j, (y0, x0, y1, x1) in enumerate(B):
        if y0 < 1 or x0 < 1 or y1 > H - 2 or x1 > W - 2: continue
        cy, cx = int(round((y0 + y1) / 2)), int(round((x0 + x1) / 2)); r0 = 0.5 * np.sqrt((y1 - y0 + 1) * (x1 - x0 + 1)) - 2
        i0 = int(np.argmin(np.abs(radii - r0))); cands = [float(radii[i]) for i in range(max(i0 - 1, 0), min(i0 + 2, len(radii)))]
        best = None
        for r in cands:
            if not inside(cy, cx, r, H, W): continue
            rp = ring_pix(F, cy, cx, r); m = float(np.mean(np.concatenate([np.cos(p) for _, p in rp])))
            if best is None or m > best[0]: best = (m, r, rp)
        if best is None: continue
        _, r, rp = best; out.append(('box', j, str(cl[j]), r, rp))
        got = 0
        for _ in range(3000):
            if got == 3: break
            R = offsets(r)[2]; y = int(rng.integers(R, H - R)); x = int(rng.integers(R, W - R))
            dy = np.maximum(np.maximum(B[:, 0] - y, y - B[:, 2]), 0); dx = np.maximum(np.maximum(B[:, 1] - x, x - B[:, 3]), 0)
            if (np.hypot(dy, dx) < 1.5 * bs).any(): continue
            out.append(('bg', j, '', r, ring_pix(F, y, x, r))); got += 1
    return f, out

def collect():
    with mp.get_context('fork').Pool(3) as p: R = p.map(collect_frame, lab.FIDS, chunksize=4)
    cols = {k: [] for k in ('w', 'psi', 'order', 'frame', 'sess', 'ring', 'bg', 'r', 'ap')}; nr = 0
    for f, out in R:
        fi = int(f[1:]); s = SE.index(lab.session(f))
        for kind, j, c, r, rp in out:
            for o, (w, psi) in enumerate(rp):
                n = len(w); cols['w'].append(w); cols['psi'].append(psi); cols['order'].append(np.full(n, o, np.int8))
                cols['frame'].append(np.full(n, fi, np.int16)); cols['sess'].append(np.full(n, s, np.int8)); cols['ring'].append(np.full(n, nr, np.int32))
                cols['bg'].append(np.full(n, kind == 'bg')); cols['r'].append(np.full(n, r, np.float32)); cols['ap'].append(np.full(n, c.startswith('ap')))
            nr += 1
    np.savez_compressed(os.path.join(CACHE, 'modelR_pix.npz'), **{k: np.concatenate(v) for k, v in cols.items()})

# ------------------------------------------------------------------ estimation (after reviews/m2_ringlr_tables.py, m2_ringlr_derive.py)
def fit_vm(psi):
    c = np.cos(psi)
    def nll(p):
        e = 1 / (1 + np.exp(-p[0])); k = np.exp(p[1])
        return -np.log((1 - e) + e * np.exp(k * (c - 1)) / i0e(k)).sum()
    best = None
    for p0 in ([0., 0.], [1.5, 1.], [-1., 2.], [3., -0.5]):
        r = minimize(nll, p0, method='Nelder-Mead', options=dict(xatol=1e-5, fatol=1e-4, maxiter=4000))
        if best is None or r.fun < best.fun: best = r
    return float(1 / (1 + np.exp(-best.x[0]))), float(min(np.exp(best.x[1]), 200.0))

def hfun(E, K):
    """h(psi) on PSI for arrays E, K (same shape (n,)): (n, 4096)"""
    E = np.asarray(E, float)[:, None]; K = np.asarray(K, float)[:, None]
    return np.log((1 - E) + E * np.exp(K * (np.cos(PSI)[None] - 1)) / i0e(K))

def pava(v, w):
    v = list(map(float, v)); w = list(map(float, w)); g = [[i] for i in range(len(v))]; i = 0
    while i < len(v) - 1:
        if v[i] > v[i + 1] + 1e-12:
            t = w[i] + w[i + 1]; v[i] = (v[i] * w[i] + v[i + 1] * w[i + 1]) / t; w[i] = t; g[i] += g[i + 1]
            del v[i + 1], w[i + 1], g[i + 1]; i = max(i - 1, 0)
        else: i += 1
    out = np.zeros(sum(map(len, g)))
    for val, gg in zip(v, g): out[gg] = val
    return out

def table(w, psi):
    """per bin: n, mean w, mean cos, eps, kappa, e (raw)"""
    b = np.clip(np.digitize(w, EDGES) - 1, 0, len(LABELS) - 1); N = len(w); rows = []
    for k in range(len(LABELS)):
        m = b == k; n = int(m.sum())
        if n < 30: rows.append([n, np.nan, np.nan, np.nan, np.nan, np.nan]); continue
        e, kap = fit_vm(psi[m]); rows.append([n, w[m].mean(), np.cos(psi[m]).mean(), e, kap, np.log(n / N / PEXP[k])])
    return np.array(rows)

def derive(t):
    ok = np.isfinite(t[:, 1]); n, wb = t[ok, 0], t[ok, 1]
    eps_s, kap_s, e_s = pava(t[ok, 3], n), pava(t[ok, 4], n), pava(t[ok, 5], n)
    E = np.interp(WFINE, wb, eps_s); K = np.interp(WFINE, wb, kap_s); Eg = np.interp(WFINE, wb, e_s)
    h = hfun(E, K); c0 = h.mean(1); c1 = 2 * (h * np.cos(PSI)).mean(1)
    return dict(wb=wb, eps_s=eps_s, kap_s=kap_s, e_s=e_s, c1=np.interp(WGRID, WFINE, c1), ec0=np.interp(WGRID, WFINE, c0 + Eg),
                eps_g=np.interp(WGRID, WFINE, E), kap_g=np.interp(WGRID, WFINE, K))

def fit():
    z = np.load(os.path.join(CACHE, 'modelR_pix.npz')); D = {k: z[k] for k in z.files}
    mine = ~D['bg']; L = ['# Model R fitted on rings defined by the boxes (work/r3/stats/modelR_fit.py)', '']
    nbox = len(np.unique(D['ring'][mine])); nbg = len(np.unique(D['ring'][D['bg']]))
    L.append('box rings %d (by session %s), background rings %d; pixels per order: box %d, background %d' % (
        nbox, ' / '.join(str(len(np.unique(D['ring'][mine & (D['sess'] == s)]))) for s in range(3)), nbg,
        int((mine & (D['order'] == 0)).sum()), int((D['bg'] & (D['order'] == 0)).sum())))
    rs, cnt = np.unique(D['r'][mine & (D['order'] == 0)], return_counts=True)
    L.append('box rings by chosen radius: ' + ', '.join('%.2f: %d' % (r, len(np.unique(D['ring'][mine & (D['r'] == r)]))) for r in rs))
    # background check
    L += ['', '## Background rings: psi uniform? w Exp(1)?', '(2n R1^2 is chi2_2 for independent uniform psi; pixels of a ring are not independent, so it is only indicative)',
          '| order | w bin | n | mean cos psi | mean cos 2psi | 2n R1^2 | n/(N P_exp(bin)) |', '|---|---|---|---|---|---|---|']
    for o in (0, 1):
        s = D['bg'] & (D['order'] == o); N = s.sum(); b = np.clip(np.digitize(D['w'][s], EDGES) - 1, 0, len(LABELS) - 1); p = D['psi'][s]
        for k, lab_ in enumerate(LABELS):
            m = b == k; n = int(m.sum()); C = np.cos(p[m]).mean(); S = np.sin(p[m]).mean()
            L.append('| %d | %s | %d | %.4f | %.4f | %.1f | %.3f |' % (o + 1, lab_, n, C, np.cos(2 * p[m]).mean(), 2 * n * (C * C + S * S), n / N / PEXP[k]))
    sets = {'all': np.ones(len(D['w']), bool)}
    for s in range(3): sets['excl_' + SE[s]] = D['sess'] != s
    RAW = {}; DER = {}
    for name, sel in sets.items():
        for o in (0, 1):
            m = mine & sel & (D['order'] == o); RAW[name, o] = table(D['w'][m].astype(float), D['psi'][m].astype(float)); DER[name, o] = derive(RAW[name, o])
    for name in sets:
        L += ['', '## Fit on box rings, %s' % ('all sessions' if name == 'all' else 'without ' + name[5:])]
        for o in (0, 1):
            t = RAW[name, o]; d = DER[name, o]
            L += ['', 'order %d, per bin (raw ML; smoothed = isotonic)' % (o + 1), '| w bin | n | mean w | mean cos psi | eps | kappa | e = ln g e^w | eps smoothed | kappa smoothed | e smoothed |', '|---|---|---|---|---|---|---|---|---|---|']
            ok = np.isfinite(t[:, 1]); j = 0
            for k, lab_ in enumerate(LABELS):
                if not ok[k]: L.append('| %s | %d | - | - | - | - | - | - | - | - |' % (lab_, t[k, 0])); continue
                L.append('| %s | %d | %.2f | %.3f | %.3f | %.2f | %.3f | %.3f | %.2f | %.3f |' % (lab_, t[k, 0], t[k, 1], t[k, 2], t[k, 3], t[k, 4], t[k, 5], d['eps_s'][j], d['kap_s'][j], d['e_s'][j])); j += 1
            L += ['', 'order %d, tabulated' % (o + 1), '| w | ' + ' | '.join('%g' % w for w in WGRID) + ' |', '|---' * (len(WGRID) + 1) + '|']
            for key, lab_ in (('eps_g', 'eps'), ('kap_g', 'kappa'), ('c1', 'c1'), ('ec0', 'e+c0')):
                L.append('| %s | ' % lab_ + ' | '.join('%.3f' % v for v in d[key]) + ' |')
    # agreement of the leave-one-out c1
    L += ['', '## Agreement of the c1 tables (max over w = 0..12 of |difference|)', '| order | pair | max abs diff c1 | max abs diff e+c0 |', '|---|---|---|---|']
    names = list(sets)
    for o in (0, 1):
        for i in range(len(names)):
            for j in range(i + 1, len(names)):
                a, b = DER[names[i], o], DER[names[j], o]
                L.append('| %d | %s vs %s | %.3f | %.3f |' % (o + 1, names[i], names[j], np.abs(a['c1'] - b['c1']).max(), np.abs(a['ec0'] - b['ec0']).max()))
    # held-out log-likelihood of psi on the left-out session's box rings
    L += ['', '## Held-out log-likelihood of psi per ring pixel (nats, relative to uniform = 0) on the left-out session\'s box rings',
          'model R: eps(w), kappa(w) of the leave-one-out fit (smoothed, linear in w); eps=1: von Mises with kappa = w (exact, uncapped).',
          '+- = standard error over rings (ring means as units).', '| left out | order | rings | pixels | model R | eps=1, kappa=w | uniform | R minus eps=1 |', '|---|---|---|---|---|---|---|---|']
    def ll(sel, name, o):
        d = DER[name, o]; w = D['w'][sel].astype(float); p = D['psi'][sel].astype(float)
        E = np.interp(w, d['wb'], d['eps_s']); K = np.interp(w, d['wb'], d['kap_s'])
        lR = np.log((1 - E) + E * np.exp(K * (np.cos(p) - 1)) / i0e(K)); l1 = w * (np.cos(p) - 1) - np.log(i0e(w))
        return lR, l1, D['ring'][sel]
    def ring_se(v, rid):
        u, inv = np.unique(rid, return_inverse=True); m = np.bincount(inv, v) / np.bincount(inv); return m.std(ddof=1) / np.sqrt(len(u))
    HELD = {}
    for s in range(3):
        for o in (0, 1):
            sel = mine & (D['sess'] == s) & (D['order'] == o); lR, l1, rid = ll(sel, 'excl_' + SE[s], o)
            HELD[SE[s], o] = (lR.mean(), l1.mean())
            L.append('| %s | %d | %d | %d | %.4f +- %.4f | %.4f +- %.4f | 0 | %.4f +- %.4f |' % (SE[s], o + 1, len(np.unique(rid)), sel.sum(), lR.mean(), ring_se(lR, rid), l1.mean(), ring_se(l1, rid), (lR - l1).mean(), ring_se(lR - l1, rid)))
    for o in (0, 1):
        sel = D['bg'] & (D['order'] == o); lR, l1, rid = ll(sel, 'all', o)
        L.append('| background rings (all-sessions fit) | %d | %d | %d | %.4f +- %.4f | %.4f +- %.4f | 0 | %.4f +- %.4f |' % (o + 1, len(np.unique(rid)), sel.sum(), lR.mean(), ring_se(lR, rid), l1.mean(), ring_se(l1, rid), (lR - l1).mean(), ring_se(lR - l1, rid)))
    open(os.path.join(TAB, 'modelR_fit.txt'), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
    out = dict(w=WGRID, c1={n: (DER[n, 0]['c1'], DER[n, 1]['c1']) for n in sets}, ec0={n: (DER[n, 0]['ec0'], DER[n, 1]['ec0']) for n in sets},
               eps={n: (DER[n, 0]['eps_g'], DER[n, 1]['eps_g']) for n in sets}, kappa={n: (DER[n, 0]['kap_g'], DER[n, 1]['kap_g']) for n in sets},
               raw={'%s_o%d' % k: v for k, v in RAW.items()}, bins=EDGES, note='orders: index 0 = structure tensor, 1 = squared Hessian; c1, ec0 tabulated at w; interpolate linearly, constant beyond 12')
    pickle.dump(out, open(os.path.join(CACHE, 'modelR.pkl'), 'wb'))

if __name__ == '__main__':
    todo = sys.argv[1:] or ['collect', 'fit']
    if 'collect' in todo: collect()
    if 'fit' in todo: fit()
