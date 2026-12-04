"""S1-D: cost of residual visible/thermal misregistration for the final operator.
Per frame (one pass of statistics), variants:
  base     : lab detect mechanics, t=0 (must reproduce 149/128/45)
  oracle   : Th translated by t* (box-based, +-12, lab thermal statistic)
  shift10  : lab register, max_shift=10
  twopass  : t_hat from visible-only first pass objects (lo>=0, >=3), +-12
  wideTh   : no shift, thermal evidence window h_Th = max(h,6)
usage: python3 reviews/S1_D_run.py [nproc] -> /tmp/S1/D_raw.pkl"""
import os
for k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[k] = '1'
import sys, pickle, importlib.util, numpy as np
from scipy import ndimage as ndi
from multiprocessing import Pool
ROOT = '/lab'
spec = importlib.util.spec_from_file_location('final_model', ROOT + '/operators/final/model.py')
M = importlib.util.module_from_spec(spec); sys.modules['final_model'] = M; spec.loader.exec_module(M)
P0 = M.PARAMS; RADII = P0['radii']; BANDS = P0['bands']; SMAX = 12


def translate(Th, t, ms=SMAX):
    """lab register mechanics: out(x) = Th(x + t), edge padding"""
    if tuple(t) == (0, 0): return Th
    H, W = Th.shape[1:]; src = np.pad(Th, ((0, 0), (ms, ms), (ms, ms)), mode='edge')
    return src[:, ms + t[0]:ms + t[0] + H, ms + t[1]:ms + t[1] + W].copy()


class WideLaw(M.BandLaw):
    """BandLaw with evidence window max(h, hmin) (used for the thermal statistic only)"""
    hmin = 6
    def evidence(self, pts, band):
        y = pts[:, 0].astype(int); x = pts[:, 1].astype(int); u = np.zeros(len(pts)); P = self.P
        for j, (a, b) in enumerate(P['bands']):
            m = band == j
            if not m.any(): continue
            h = max(1, int(round(P['radii'][(a + b) // 2] / 3))); h = max(h, self.hmin)
            z = ndi.maximum_filter(self.M[j], 2 * h + 1)[y[m], x[m]]
            v, fit = self.law[j]; n = len(v); rank = n - np.searchsorted(v[::-1], z, side='left'); lnN = np.log(np.clip(rank, 1, n))
            if fit is not None:
                top = z > fit[0]; lnN[top] = np.log(P['k0']) - (z[top] - fit[0]) / fit[1]
            u[m] = np.maximum(np.log(n) - lnN, 0)
        return u


def detect_from(V, Th, rgb_shape, P=P0, use_thermal=True, use_context=True, ThLaw=M.BandLaw, LV=None, LT=None):
    """copy of model.detect after statistics+register (identical code path); LV/LT: precomputed laws (cache)"""
    laws = {'V': LV if LV is not None else M.BandLaw(V, P)}
    if use_thermal: laws['Th'] = LT if LT is not None else ThLaw(Th, P)
    c = np.concatenate([p for L in laws.values() for p in L.pk])
    c = c[np.lexsort((c[:, 1], c[:, 0]))]
    band = np.digitize(c[:, 2], [P['radii'][a] for a, _ in P['bands']]) - 1
    U = np.column_stack([L.evidence(c, band) for L in laws.values()])
    lo, a, pi = M.mixture(U, band, P); ob = M.objects(c, lo, P)
    if use_context:
        uS, ok = M.context_evidence(c, ob, rgb_shape, P)
        if ok:
            rho = 1 / (1 + np.exp(-np.clip(lo, -50, 50))); pn = P['prior_n']
            aS = min((rho.sum() + pn) / ((rho * uS).sum() + pn / P['a0']), 1.0)
            lo = lo + np.log(aS) + (1 - aS) * uS; U = np.column_stack([U, uS]); a = np.append(a, aS)
            ob = M.objects(c, lo, P)
    return ob, dict(cand=c, band=band, U=U, lo=lo, laws=laws)


def band_of(r):
    return int(np.clip(np.digitize([r], [RADII[a] for a, _ in BANDS])[0] - 1, 0, len(BANDS) - 1))


def best_shift(Th, pts, rsets, smax=SMAX):
    """argmax_t sum_k max_{r in rsets[k]} Th(pts_k + t, r); points outside the frame contribute 0.
    ties -> smallest |t|. returns t, score map"""
    H, W = Th.shape[1:]; S = np.arange(-smax, smax + 1); E = np.zeros((len(S), len(S)))
    for (cy, cx), rs in zip(pts, rsets):
        Mx = Th[rs].max(0); Mp = np.pad(Mx, smax, mode='constant', constant_values=0)
        E += Mp[cy:cy + 2 * smax + 1, cx:cx + 2 * smax + 1]   # E[a,b] = Mx[cy+S[a], cx+S[b]]
    d = np.hypot(*np.meshgrid(S, S, indexing='ij'))
    o = np.lexsort((d.ravel(), -E.ravel()))[0]; a, b = np.unravel_index(o, E.shape)
    return (int(S[a]), int(S[b])), E


def box_geom(boxes):
    cy = np.round((boxes[:, 0] + boxes[:, 2]) / 2).astype(int); cx = np.round((boxes[:, 1] + boxes[:, 3]) / 2).astype(int)
    hs = 0.5 * np.sqrt((boxes[:, 2] - boxes[:, 0] + 1) * (boxes[:, 3] - boxes[:, 1] + 1))
    rsets = []
    for h in hs:
        rs = np.nonzero((RADII >= h / 1.6) & (RADII <= h * 1.6))[0]
        if len(rs) == 0: rs = np.array([np.argmin(np.abs(np.log(RADII / h)))])
        rsets.append(rs)
    return cy, cx, hs, rsets


def evid_at(law, pts, bands):
    pts = np.asarray(pts, float).reshape(-1, 2)
    pts[:, 0] = np.clip(pts[:, 0], 0, 511); pts[:, 1] = np.clip(pts[:, 1], 0, 639)
    return law.evidence(pts, np.asarray(bands))


def work(fid):
    d = f'{ROOT}/data/f{fid:04d}/'
    rgb = np.load(d + 'rgb.npy'); lw = np.load(d + 'lwir.npy'); t = np.load(d + 'frame_target.npz')
    boxes = t['boxes'].astype(float).reshape(-1, 4); cls = np.array([str(c) for c in t['classes']])
    V, Th = M.statistics(rgb, lw, P0); sh = rgb.shape[:2]; out = dict(fid=fid, boxes=boxes, cls=cls)
    cy, cx, hs, rsets = box_geom(boxes); bb = np.array([band_of(h) for h in hs], int)
    # oracle t*
    if len(boxes) >= 3: ts, E = best_shift(Th, list(zip(cy, cx)), rsets)
    else: ts = (0, 0)
    out['tstar'] = ts
    # baseline (and keep candidate info for D1)
    LV = M.BandLaw(V, P0); ob, info = detect_from(V, Th, sh, LV=LV)
    out['base'] = ob[:, :3]; out['base_cand'] = info['cand'][:, :3]; out['base_U'] = info['U']; out['base_lo'] = info['lo']
    out['base_band'] = info['band']
    # leave-one-out u_Th at the box centre, box band, lab window (shifted Th ~ unshifted law read at c + t)
    lawT = info['laws']['Th']
    out['uth0'] = evid_at(lawT, np.column_stack([cy, cx]), bb) if len(boxes) else np.zeros(0)
    uloo = np.zeros(len(boxes)); tloo = []
    for k in range(len(boxes)):
        oth = [j for j in range(len(boxes)) if j != k]
        tk = best_shift(Th, [(cy[j], cx[j]) for j in oth], [rsets[j] for j in oth])[0] if len(oth) >= 3 else (0, 0)
        tloo.append(tk); uloo[k] = evid_at(lawT, [[cy[k] + tk[0], cx[k] + tk[1]]], [bb[k]])[0]
    out['uth_loo'] = uloo; out['tloo'] = tloo
    out['uth_star'] = evid_at(lawT, np.column_stack([cy + ts[0], cx + ts[1]]), bb) if len(boxes) else np.zeros(0)
    # oracle run
    out['oracle'] = detect_from(V, translate(Th, ts), sh, LV=LV, LT=(info['laws']['Th'] if tuple(ts) == (0, 0) else None))[0][:, :3]
    # lab register shift10
    P10 = dict(P0); P10['max_shift'] = 10; Th10, t10 = M.register(V, Th, P10)
    out['t10'] = tuple(int(v) for v in t10); out['shift10'] = detect_from(V, Th10, sh, P10, LV=LV, LT=(info['laws']['Th'] if out['t10'] == (0, 0) else None))[0][:, :3]
    # two-pass
    ob1 = detect_from(V, Th, sh, use_thermal=False, LV=LV)[0]; conf = ob1[ob1[:, 2] >= 0]
    out['n_vis_conf'] = len(conf)
    if len(conf) >= 3:
        rs = [np.arange(*BANDS[band_of(r)]) for r in conf[:, 3]]
        th_ = best_shift(Th, [(int(round(y)), int(round(x))) for y, x in conf[:, :2]], rs)[0]
    else: th_ = (0, 0)
    out['that'] = th_; out['twopass'] = detect_from(V, translate(Th, th_), sh, LV=LV, LT=(info['laws']['Th'] if tuple(th_) == (0, 0) else None))[0][:, :3]
    out['vis_only'] = ob1[:, :3]
    # wide thermal window
    LW = WideLaw.__new__(WideLaw); LW.__dict__.update(info['laws']['Th'].__dict__)
    out['wideTh'] = detect_from(V, Th, sh, LV=LV, LT=LW)[0][:, :3]
    return out


if __name__ == '__main__':
    nproc = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    ids = [int(a) for a in sys.argv[2].split(',')] if len(sys.argv) > 2 else list(range(1, 218))
    os.makedirs('/tmp/S1/D_frames', exist_ok=True)
    todo = [i for i in ids if not os.path.exists('/tmp/S1/D_frames/%04d.pkl' % i)]
    with Pool(nproc, maxtasksperchild=20) as p:
        for r in p.imap_unordered(work, todo, chunksize=1):
            pickle.dump(r, open('/tmp/S1/D_frames/%04d.pkl' % r['fid'], 'wb'))
    res = [pickle.load(open('/tmp/S1/D_frames/%04d.pkl' % i, 'rb')) for i in ids]
    pickle.dump(res, open('/tmp/S1/D_raw.pkl' if len(ids) == 217 else '/tmp/S1/D_raw_test.pkl', 'wb'))
    print('done', len(res))
