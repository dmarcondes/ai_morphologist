# Reviewer M, reply 1. Pair correlation of the particles on the 76 prior images, relative to the GLOBAL density of each image
# (no window R enters): g(r) = #ordered pairs at distance in the ring / (lambda^2 * integral over the ring of |Z ∩ (Z+h)| dh),
# lambda = n/|Z|, Z = the zone of the delivered operator (geo['d'] >= D_ZONE) on its grid of pitch q; the set covariance by FFT.
# g = 1 at the distances where the particles are Poisson of constant density over the breast. Particles = alive, S >= s,
# outside the skin margin, exactly the points handed to groups.regions. Output: reviews/M1/reply_pcf.md
import sys, pickle, numpy as np
from multiprocessing import Pool
from scipy.spatial import cKDTree
sys.path.insert(0, '/tmp/reviewM/op')
import importlib.util
spec = importlib.util.spec_from_file_location('op_m', '/tmp/reviewM/op/operator.py'); op = importlib.util.module_from_spec(spec); spec.loader.exec_module(op)
C = op.C; RINGS = [(0.5, 1), (1, 2), (2, 4), (4, 8), (8, 12), (12, 16), (16, 24), (24, 32), (32, 48)]; THS = (-3.0, 0.0, 3.0)
JOBS = [(f'w{i:02d}', im) for i in range(1, 39) for im in ('CC_prior', 'MLO_prior')]


def one(job):
    w, im = job; c = pickle.load(open(f'/tmp/reviewM/cache/{w}_{im}.pkl', 'rb')); px = c['px']
    op.grains = lambda a, px=0.07, _c=c: (_c['o'], _c['geo'])
    res = op.analyse(None, px); o, S, alive, geo = res['o'], res['S'], res['alive'], res['geo']
    Z = (geo['d'] >= op.D_ZONE).astype(float); q = geo['q']; off = np.array(geo['off'], float)
    F = np.fft.rfft2(Z, s=(2*Z.shape[0], 2*Z.shape[1])); cov = np.fft.irfft2(F*np.conj(F), s=(2*Z.shape[0], 2*Z.shape[1]))
    hy = np.fft.fftfreq(2*Z.shape[0], 1/(2*Z.shape[0]))*q; hx = np.fft.fftfreq(2*Z.shape[1], 1/(2*Z.shape[1]))*q
    H = np.hypot(hy[:, None], hx[None, :]); out = {}
    # radial profile of the set covariance (mm^2), bins of width q, interpolated: the first rings are below the pitch of the grid
    nb = int(50/q)+2; idx = np.minimum((H/q+0.5).astype(int), nb); sm = np.bincount(idx.ravel(), cov.ravel()*q*q, nb+1)[:nb]; ct = np.bincount(idx.ravel(), minlength=nb+1)[:nb]
    rad = sm/np.maximum(ct, 1); rr = np.arange(nb)*q
    def ring(a, b):
        x = np.linspace(a, b, 41); y = np.interp(x, rr, rad)*2*np.pi*x; return float(((y[1:]+y[:-1])/2*np.diff(x)).sum())
    for s in THS:
        g = alive & (S >= s) & (o[:, C['dskin']] >= op.D_ZONE); P = (o[g][:, :2]-off+0.5)*px; n = len(P)
        if n < 20: out[s] = None; continue
        lam = n/(Z.sum()*q*q); tr = cKDTree(P); cum = np.array([tr.count_neighbors(tr, r)-n for r in sorted({x for ab in RINGS for x in ab})], float)
        edge = sorted({x for ab in RINGS for x in ab}); row = []
        for a, b in RINGS:
            pairs = cum[edge.index(b)]-cum[edge.index(a)]; den = lam*lam*ring(a, b)
            row.append((pairs, den))
        out[s] = (n, row)
    return w, im, out


if __name__ == '__main__':
    with Pool(8) as p: R = p.map(one, JOBS, chunksize=1)
    L = ['# Pair correlation of particles on the 76 priors, relative to the global density of the image (Reviewer M, reply 1)', '',
         'g(r) = pairs observed / pairs expected for a Poisson process of constant density on the zone Z of the operator; no local window enters.',
         'Median [quartiles] over images; "pooled" = sum of observed / sum of expected over images. Images with fewer than 20 particles at the threshold are left out.', '']
    for s in THS:
        ok = [r[2][s] for r in R if r[2][s] is not None]
        if len(ok) < 5: L += [f'## particles with S >= {s:g}: only {len(ok)} images with 20 particles or more', '']; continue
        L += [f'## particles with S >= {s:g} ({len(ok)} images; particles per image: median {int(np.median([x[0] for x in ok]))})', '', '| r (mm) | g median [quartiles] | pooled | images with g > 1.2 |', '|---|---|---|---|']
        for j, (a, b) in enumerate(RINGS):
            g = np.array([x[1][j][0]/x[1][j][1] for x in ok if x[1][j][1] > 0]); pool = sum(x[1][j][0] for x in ok)/sum(x[1][j][1] for x in ok)
            L.append(f'| {a:g}–{b:g} | {np.median(g):.2f} [{np.percentile(g, 25):.2f}, {np.percentile(g, 75):.2f}] | {pool:.2f} | {(g > 1.2).sum()} of {len(g)} |')
        L.append('')
    open('/lab/reviews/M1/reply_pcf.md', 'w').write('\n'.join(L)+'\n'); print('\n'.join(L))
