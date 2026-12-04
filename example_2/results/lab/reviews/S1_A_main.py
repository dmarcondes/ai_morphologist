"""S1-A1..A5: per-frame display stats and per-target thermal signatures on the palette index tau.
usage: python reviews/S1_A_main.py [check]  -> /tmp/S1/A_frames.pkl, /tmp/S1/A_rows.pkl"""
import sys, json, pickle, numpy as np
from scipy import fft as sfft
from multiprocessing import Pool
sys.path.insert(0, '/lab/reviews')
from S1_view import load, match
from S1_A_palette import tau_frame, variant, lab_scalar

D = '/lab'
RADII = np.array([2.5, 3.5, 5, 7, 10, 14, 20, 28])
H, Wd = 512, 640
PH, PW = 768, 896          # FFT size, >= 512+2*112, 640+2*112
BINS = [(0, .5), (.5, .9), (.9, 1.3), (1.3, 2), (2, 3)]
REF = (3, 4)
SS = 4                     # kernel supersampling


def session(fid):
    return 'morning' if fid <= 75 else ('noon' if fid <= 158 else 'afternoon')


def kern(fun, rmax):
    """supersampled kernel on integer grid, value = mean of fun(dy,dx) over sub-pixels; returns FFT at (PH,PW), centred at 0"""
    n = int(np.ceil(rmax)) + 1
    o = (np.arange(SS) + .5) / SS - .5
    y = np.arange(-n, n + 1)[:, None, None, None] + o[None, None, :, None]
    x = np.arange(-n, n + 1)[None, :, None, None] + o[None, None, None, :]
    k = fun(y, x).mean((2, 3))
    K = np.zeros((PH, PW)); idx = np.arange(-n, n + 1)
    K[np.ix_(idx % PH, idx % PW)] = k
    return sfft.rfft2(K), k.sum()


def ann(a, b):
    return lambda y, x: ((np.hypot(y, x) >= a) & (np.hypot(y, x) <= b)).astype(float)


def unit(comp):
    def f(y, x):
        rr = np.hypot(y, x); return np.where(rr > 0, (x if comp == 'x' else y) / np.maximum(rr, 1e-9), 0)
    return f


def disc_unit(comp, R):
    u = unit(comp); return lambda y, x: u(y, x) * (np.hypot(y, x) <= R)


KER = {}
for r in RADII:
    KER[r] = {
        'd1': kern(ann(-1, r), r), 'a1': kern(ann(1.3 * r, 2 * r), 2 * r),
        'ring': kern(ann(.8 * r, 1.25 * r), 1.25 * r), 'dh': kern(ann(-1, .5 * r), .5 * r), 'a2': kern(ann(1.6 * r, 2.3 * r), 2.3 * r),
        'd2': kern(ann(-1, 2 * r), 2 * r), 'a3': kern(ann(2.6 * r, 4 * r), 4 * r),
        'd07': kern(ann(-1, .7 * r), .7 * r), 'd15': kern(ann(-1, 1.5 * r), 1.5 * r),
        'ux': kern(disc_unit('x', 1.5 * r), 1.5 * r), 'uy': kern(disc_unit('y', 1.5 * r), 1.5 * r)}


def conv(F, K):
    return sfft.irfft2(F * K[0], s=(PH, PW))[:H, :Wd]


def fields(z):
    M = np.zeros((PH, PW)); M[:H, :Wd] = 1
    Z = np.zeros((PH, PW)); Z[:H, :Wd] = z
    FM, FZ, FZ2 = sfft.rfft2(M), sfft.rfft2(Z), sfft.rfft2(Z * Z)
    out = {}
    for r in RADII:
        k = KER[r]; mean = {}; cov = {}
        for n in ('d1', 'a1', 'ring', 'dh', 'a2', 'd2', 'a3', 'd07', 'd15'):
            m = conv(FM, k[n]); cov[n] = m / k[n][1]; mean[n] = conv(FZ, k[n]) / np.maximum(m, 1e-6)
        m07 = np.maximum(conv(FM, k['d07']), 1e-6)
        sd = np.sqrt(np.maximum(conv(FZ2, k['d07']) / m07 - mean['d07'] ** 2, 0))
        nd = np.maximum(conv(FM, k['d15']), 1e-6)
        # first harmonic: sum M (z - mean) u / N ; (kernel is applied as correlation -> flip sign: conv uses k(-d))
        dx = -(conv(FZ, k['ux']) - mean['d15'] * conv(FM, k['ux'])) / nd
        dy = -(conv(FZ, k['uy']) - mean['d15'] * conv(FM, k['uy'])) / nd
        out[r] = dict(Kd=mean['d1'] - mean['a1'], Kr=mean['ring'] - .5 * (mean['dh'] + mean['a2']),
                      Kb=mean['d2'] - mean['a3'], sd=sd, dx=dx, dy=dy,
                      valid=cov['a3'] >= .6, valid15=cov['d15'] >= .6)
    return out


def ptail(field, valid, v):
    ref = np.abs(field[valid]); return (ref >= abs(v)).mean()


def profile(z, cy, cx, r):
    n = int(np.ceil(4 * r)) + 1
    y0, y1, x0, x1 = int(cy) - n, int(cy) + n + 2, int(cx) - n, int(cx) + n + 2
    yy, xx = np.mgrid[y0:y1, x0:x1]
    rho = np.hypot(yy - cy, xx - cx) / r
    ins = (yy >= 0) & (yy < H) & (xx >= 0) & (xx < Wd)
    ref = (rho >= REF[0]) & (rho < REF[1])
    if (ref & ins).sum() < .6 * ref.sum(): return None
    zz = np.zeros(yy.shape); zz[ins] = z[yy[ins], xx[ins]]
    mref = zz[ref & ins].mean()
    out = []
    for a, b in BINS:
        m = (rho >= a) & (rho < b) & ins
        out.append(zz[m].mean() - mref if m.sum() else np.nan)
    return out


def frame(fid, check=False):
    rgb, lw, boxes, cls, mines, thr = load(f'f{fid:04d}')
    found = match(boxes, mines, thr)[0]
    tau = tau_frame(lw, variant(fid))
    ses = session(fid)
    assert json.load(open(f'{D}/data/f{fid:04d}/frame.json'))['time_of_day'] == ses
    # A1
    h = np.histogram(tau, 64, (0, 1))[0] / tau.size
    ent = -(h[h > 0] * np.log(h[h > 0])).sum() / np.log(64)
    lo, hi = tau.min(), tau.max()
    hf = np.histogram(tau, 64, (lo, hi))[0] / tau.size
    entf = -(hf[hf > 0] * np.log(hf[hf > 0])).sum() / np.log(64)
    fr = dict(fid=fid, ses=ses, sat_lo=(tau < .02).mean(), sat_hi=(tau > .98).mean(), flat=ent, flat_span=entf,
              tmin=lo, tmax=hi, p01=np.percentile(tau, .1), p999=np.percentile(tau, 99.9),
              pile_lo=(tau <= lo + .005).mean(), pile_hi=(tau >= hi - .005).mean(), hist=hf, n=len(boxes))
    med = np.median(tau); mad = 1.4826 * np.median(np.abs(tau - med))
    z = (tau - med) / mad
    F = fields(z)
    rng = np.random.default_rng(fid)
    # target mask (to keep random positions off the targets)
    tm = np.zeros((H, Wd), bool)
    for (y0, x0, y1, x1) in boxes: tm[max(y0 - 4, 0):y1 + 5, max(x0 - 4, 0):x1 + 5] = True
    rows = []; nulls = {}
    for i, ((y0, x0, y1, x1), c, f) in enumerate(zip(boxes, cls, found)):
        cy, cx = (y0 + y1) / 2, (x0 + x1) / 2
        r = .5 * np.sqrt((y1 - y0 + 1) * (x1 - x0 + 1))
        rk = RADII[np.argmin(np.abs(np.log(RADII / r)))]
        Fr = F[rk]
        prof = profile(z, cy, cx, r)
        sr = max(r / 2, 2)
        yy, xx = np.mgrid[0:H, 0:Wd]
        nb = np.hypot(yy - cy, xx - cx) <= sr
        row = dict(frame=fid, box=i, cls=c, ses=ses, r=r, rk=rk, found=bool(f), prof=prof)
        # random positions (same radius) for the null of the max-in-neighbourhood p-value
        vy = np.flatnonzero((Fr['valid'] & ~tm).ravel())
        for key in ('Kd', 'Kr', 'Kb'):
            fld = Fr[key]; v = fld[nb]; v = v[np.argmax(np.abs(v))]
            row['p_' + key] = ptail(fld, Fr['valid'], v); row['s_' + key] = np.sign(v); row['v_' + key] = v
            # null: same max-within-sr procedure at one random off-target location
            j = rng.choice(vy); ry, rx = divmod(j, Wd)
            nbr = np.hypot(yy - ry, xx - rx) <= sr; vr = fld[nbr]; vr = vr[np.argmax(np.abs(vr))]
            row['pn_' + key] = ptail(fld, Fr['valid'], vr); row['sn_' + key] = np.sign(vr)
        iy, ix = int(round(cy)), int(round(cx))
        row['sd_pct'] = (Fr['sd'][Fr['valid']] <= Fr['sd'][iy, ix]).mean()
        # dipole
        vx, vy_ = Fr['dx'][iy, ix], Fr['dy'][iy, ix]
        row['dip_ang'] = np.degrees(np.arctan2(-vy_, vx)) % 360   # 0 = +x (right), 90 = image up
        amp = np.hypot(vx, vy_)
        if rk not in nulls:
            jj = rng.choice(np.flatnonzero(Fr['valid15'].ravel()), 2000, replace=False)
            nulls[rk] = (np.hypot(Fr['dx'].ravel()[jj], Fr['dy'].ravel()[jj]),
                         np.degrees(np.arctan2(-Fr['dy'].ravel()[jj], Fr['dx'].ravel()[jj])) % 360)
        row['dip_pct'] = (nulls[rk][0] <= amp).mean(); row['dip_amp'] = amp
        rows.append(row)
        if check:
            n = int(np.ceil(2 * r))
            print(f'--- f{fid:04d} box {i} {c} r={r:.1f} rk={rk} centre ({cy},{cx}) found={f}')
            P = z[max(iy - n, 0):iy + n + 1, max(ix - n, 0):ix + n + 1]
            st = max(1, int(np.ceil(P.shape[0] / 12)))
            print(np.round(P[::st, ::st], 1))
            # direct recomputation at the centre pixel
            yy2, xx2 = np.mgrid[0:H, 0:Wd]; rho = np.hypot(yy2 - iy, xx2 - ix)
            mm = lambda a, b: z[(rho >= a) & (rho <= b)].mean()
            print(' direct Kd %.3f field %.3f | Kr %.3f field %.3f | Kb %.3f field %.3f' % (
                mm(-1, rk) - mm(1.3 * rk, 2 * rk), Fr['Kd'][iy, ix],
                mm(.8 * rk, 1.25 * rk) - .5 * (mm(-1, .5 * rk) + mm(1.6 * rk, 2.3 * rk)), Fr['Kr'][iy, ix],
                mm(-1, 2 * rk) - mm(2.6 * rk, 4 * rk), Fr['Kb'][iy, ix]))
            d = rho <= 1.5 * rk; zd = z[d] - z[d].mean(); rr = np.maximum(rho[d], 1e-9)
            print(' direct dipole dx %.4f dy %.4f | field %.4f %.4f' % ((zd * (xx2[d] - ix) / rr * (rho[d] > 0)).mean(),
                                                                         (zd * (yy2[d] - iy) / rr * (rho[d] > 0)).mean(), vx, vy_))
            print(' sd direct %.3f field %.3f' % (z[rho <= .7 * rk].std(), Fr['sd'][iy, ix]))
            print(' profile', None if prof is None else np.round(prof, 2), 'p', [round(row['p_' + k], 4) for k in ('Kd', 'Kr', 'Kb')],
                  'sd_pct %.3f dip %.0f deg pct %.2f' % (row['sd_pct'], row['dip_ang'], row['dip_pct']))
    # per-frame dipole null at random positions (top-10% amplitude, same n) computed later from nulls
    fr['dip_null'] = {k: (v[0], v[1]) for k, v in nulls.items()}
    # A0 check on this frame: Spearman tau vs lab scalar
    if fid in (1, 20, 40, 60, 80, 100, 130, 160, 190, 217):
        from scipy.stats import spearmanr
        s = lab_scalar(lw.astype(float)).ravel(); t = tau.ravel()
        j = rng.choice(t.size, 40000, replace=False)
        fr['spear'] = spearmanr(s[j], t[j]).correlation
        # monotonicity in detail: share of pixel pairs (random) ordered differently
        a, b = rng.choice(t.size, (2, 40000))
        dd = (np.sign(s[a] - s[b]) * np.sign(t[a] - t[b]))
        fr['discord'] = (dd < 0).mean()
    return fr, rows


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'check':
        for f in sys.argv[2].split(','): frame(int(f), check=True)
        sys.exit()
    with Pool(10) as p: res = p.map(frame, range(1, 218))
    frames = [a for a, b in res]; rows = [r for a, b in res for r in b]
    pickle.dump((frames, rows), open('/tmp/S1/A_out.pkl', 'wb'))
    print(len(frames), len(rows))
