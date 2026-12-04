"""Round-2 test sets: on-the-fly transformed versions of the 217 dev frames.

    make(setname, fid) -> (rgb, lwir, boxes, classes, info)      deterministic, seeded by the frame number
    SETS                -> list of set names
    frames(setname)     -> frame ids the set is defined on (fewmine: frames with >= 4 boxes; skipped frames are
                           reported by make() through info['skipped'] = reason, with rgb = lwir = None)

Palette method (sets therm_*): REUSED from the referee scripts reviews/m_palette_fit.py (fit_curve, flat_sample,
project, curve_at; also used by reviews/m_palette_runs.py / m_palette_eval.py). One curve per session (morning
f0001-75, noon f0076-158, afternoon f0159-217) is fitted to "locally flat" lwir pixels of 30 evenly spaced frames per
session (3x3 summed channel range <= 9, relaxed to <= 30 in sparsely populated parts of the range), initial ordering by
the lab's thermal scalar (R+G+B*clip((G-160)/60,0,1), copied from operators/round1/model.py), 60 bins of the ordering
-> median colour per bin -> [1,2,1] smoothing (ends kept) -> re-ordering by projection, 8 iterations. The curve
is then extended with pure black (0,0,0) at the cold end and pure white (255,255,255) at the hot end, so that it runs
from black through purple, red, yellow to white. t = normalised arc length of the nearest point of the polyline.
Fit: python3 work/r2/tests/testsets.py fit  (writes palette_curves.npz and palette_curves.png in this directory).

Seeds (numpy default_rng):  fewmine 100000+frame number, minefree 200000+frame number, rank jitter 300000+frame number,
palette fit 0 (as the referee).
"""
import os, json
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
DATA = os.path.join(ROOT, 'data')
CURVES = os.path.join(HERE, 'palette_curves.npz')

SETS = ['dev', 'fewmine', 'minefree', 'therm_arclen', 'therm_rank', 'therm_gauss', 'therm_arclen_inv',
        'therm_const', 'therm_sat30', 'therm_q16']
# visible-image stress sets (the transforms of round 1, work/scripts/run_variant.py; added by the lab in round 2)
VIS_SETS = ['vis_green', 'vis_lowc', 'vis_gamma', 'vis_blur', 'vis_jpeg', 'vis_log']
def visible(setname, rgb):
    import io
    from scipy import ndimage as ndi
    x = rgb.astype(np.float64)
    if setname == 'vis_green':     # channels permuted, mean shifted to green, contrast x0.9
        mu = x.reshape(-1, 3).mean(0); d = x - mu
        y = np.stack([0.75 * mu[0] + 0.9 * d[..., 2], 1.05 * mu[1] + 0.9 * d[..., 0], 0.6 * mu[2] + 0.9 * d[..., 1]], -1)
    elif setname == 'vis_lowc': mu = x.reshape(-1, 3).mean(0); y = mu + 0.5 * (x - mu)
    elif setname == 'vis_gamma': y = 255 * (x / 255) ** 0.6
    elif setname == 'vis_blur': y = ndi.gaussian_filter(x, (1, 1, 0))
    elif setname == 'vis_log': y = 255 * np.log1p(x / 16.0) / np.log1p(255 / 16.0)
    elif setname == 'vis_jpeg':
        from PIL import Image
        b = io.BytesIO(); Image.fromarray(rgb).save(b, format='JPEG', quality=40); y = np.asarray(Image.open(io.BytesIO(b.getvalue()))).astype(np.float64)
    else: raise KeyError(setname)
    return np.clip(np.round(y), 0, 255).astype(np.uint8)
SESS = dict(morning=(1, 75), noon=(76, 158), afternoon=(159, 217))
FEATHER = 6          # px of linear ramp at the edge of a pasted rectangle
NTRY = 4000          # random source positions tried per box and enlargement
NCAND = 200          # valid candidates kept; the one with the best-matching border band is used
H, W = 512, 640


def all_fids():
    return sorted(d for d in os.listdir(DATA) if d.startswith('f') and os.path.isdir(os.path.join(DATA, d)))


def session_of(fid):
    i = int(str(fid)[1:])
    return 'morning' if i <= 75 else ('noon' if i <= 158 else 'afternoon')


def load(fid):
    d = os.path.join(DATA, fid)
    t = np.load(os.path.join(d, 'frame_target.npz'), allow_pickle=True)
    return (np.load(os.path.join(d, 'rgb.npy')), np.load(os.path.join(d, 'lwir.npy')),
            np.asarray(t['boxes'], int).reshape(-1, 4), np.array([str(c) for c in t['classes']]),
            json.load(open(os.path.join(d, 'frame.json'))))


def frames(setname):
    f = all_fids()
    if setname == 'fewmine':
        f = [x for x in f if len(load_boxes(x)) >= 4]
    return f


def load_boxes(fid):
    return np.load(os.path.join(DATA, fid, 'frame_target.npz'), allow_pickle=True)['boxes'].reshape(-1, 4)


# ----------------------------------------------------------------------------------------------- covering boxes
def _rect(box, mode):
    """enlarged rectangle [y0,x0,y1,x1] (inclusive, not clipped) around a box. mode 'full': half-size
    max(2.2 h, h + 10); mode 'small': h + 6."""
    y0, x0, y1, x1 = [float(v) for v in box]
    cy, cx = (y0 + y1) / 2, (x0 + x1) / 2; hy, hx = (y1 - y0 + 1) / 2, (x1 - x0 + 1) / 2
    if mode == 'full':
        ey, ex = max(2.2 * hy, hy + 10), max(2.2 * hx, hx + 10)
    else:
        ey, ex = hy + 6, hx + 6
    return np.array([int(np.floor(cy - ey)), int(np.floor(cx - ex)), int(np.ceil(cy + ey)), int(np.ceil(cx + ex))])


def _clip(r):
    return np.array([max(r[0], 0), max(r[1], 0), min(r[2], H - 1), min(r[3], W - 1)])


def _overlap(a, b):
    return not (a[2] < b[0] or b[2] < a[0] or a[3] < b[1] or b[3] < a[1])


def _weight(r):
    """feather weight of the clipped target rectangle r: linear ramp over FEATHER px at the rectangle's edges that
    lie inside the image (no ramp at image borders, where there is nothing to blend with)"""
    h, w = r[2] - r[0] + 1, r[3] - r[1] + 1
    iy = np.arange(h, dtype=np.float32); ix = np.arange(w, dtype=np.float32)
    dy = np.full(h, np.inf, np.float32); dx = np.full(w, np.inf, np.float32)
    if r[0] > 0: dy = np.minimum(dy, iy)
    if r[2] < H - 1: dy = np.minimum(dy, h - 1 - iy)
    if r[1] > 0: dx = np.minimum(dx, ix)
    if r[3] < W - 1: dx = np.minimum(dx, w - 1 - ix)
    wy = np.clip((dy + 0.5) / FEATHER, 0, 1); wx = np.clip((dx + 0.5) / FEATHER, 0, 1)
    return (wy[:, None] * wx[None, :])[..., None]


def _band_cost(rgb, lwir, tr, sr, band):
    """mismatch between target and source in the target's feather band: mean |difference| over the band, per image
    divided by the image's global standard deviation, summed over rgb and lwir"""
    c = 0.0
    for im in (rgb, lwir):
        a = im[tr[0]:tr[2] + 1, tr[1]:tr[3] + 1][band].astype(np.float32)
        b = im[sr[0]:sr[2] + 1, sr[1]:sr[3] + 1][band].astype(np.float32)
        c += np.abs(a - b).mean() / (float(im[::7, ::7].std()) + 1e-6)
    return c


def cover(rgb, lwir, boxes, cover_idx, rng, keep=()):
    """cover boxes[cover_idx] with ground texture of the same frame. Returns (rgb, lwir, log) or (None, None, reason).
    Target rectangle: the box enlarged to half-size max(2.2 h, h + 10) ('full'), or h + 6 ('small') if no source is
    found for 'full' or if the 'full' rectangle would overlap a kept box (fewmine). Source rectangle: same size, inside
    the image, overlapping no box enlarged as in the current mode (all boxes of the frame) and no source rectangle
    already used; NTRY uniform random positions per mode, of which the first NCAND valid
    ones are scored by _band_cost (mismatch in the feather band) and the best is used. Sources are read from the original images; pastes (linear
    feather over FEATHER px) are applied in box order."""
    full = [_clip(_rect(b, 'full')) for b in boxes]
    small = [_clip(_rect(b, 'small')) for b in boxes]
    used = []; plan = []
    for j in cover_idx:
        modes = [] if any(_overlap(full[j], boxes[i]) for i in keep) else [('full', full)]
        modes.append(('small', small))
        found = None
        for mode, excl in modes:
            tr = excl[j]; h, w = tr[2] - tr[0] + 1, tr[3] - tr[1] + 1
            ys = rng.integers(0, H - h + 1, NTRY); xs = rng.integers(0, W - w + 1, NTRY)
            cands = []
            for y, x in zip(ys, xs):
                sr = np.array([y, x, y + h - 1, x + w - 1])
                if any(_overlap(sr, e) for e in excl) or any(_overlap(sr, u) for u in used): continue
                cands.append(sr)
                if len(cands) >= NCAND: break
            if cands:
                band = _weight(tr)[..., 0] < 1           # the feather zone of the target rectangle
                cost = [_band_cost(rgb, lwir, tr, sr, band) for sr in cands]
                found = (mode, tr, cands[int(np.argmin(cost))]); break
        if found is None:
            return None, None, 'no source rectangle for box %d (%dx%d px)' % (j, boxes[j][2] - boxes[j][0] + 1, boxes[j][3] - boxes[j][1] + 1)
        used.append(found[2]); plan.append((j,) + found)
    out = [rgb.astype(np.float32), lwir.astype(np.float32)]
    src = [rgb.astype(np.float32), lwir.astype(np.float32)]
    log = []
    for j, mode, tr, sr in plan:
        wgt = _weight(tr)
        for o, s in zip(out, src):
            o[tr[0]:tr[2] + 1, tr[1]:tr[3] + 1] = wgt * s[sr[0]:sr[2] + 1, sr[1]:sr[3] + 1] + (1 - wgt) * o[tr[0]:tr[2] + 1, tr[1]:tr[3] + 1]
        log.append(dict(box=int(j), mode=mode, target=tr.tolist(), source=sr.tolist()))
    return (np.clip(np.round(out[0]), 0, 255).astype(np.uint8), np.clip(np.round(out[1]), 0, 255).astype(np.uint8), log)


def _fewmine(fid, rgb, lwir, boxes, classes):
    n = int(fid[1:]); k = (n - 1) % 3 + 1; rng = np.random.default_rng(100000 + n)
    # kept boxes: random subset of size k; a subset is rejected (and another one drawn) if the cover rectangle of a
    # covered box (at the smallest enlargement, h+6) overlaps a kept box -- the kept target would be erased
    small = [_clip(_rect(b, 'small')) for b in boxes]
    keep = None
    for _ in range(200):
        cand = np.sort(rng.choice(len(boxes), k, replace=False))
        cov = [j for j in range(len(boxes)) if j not in cand]
        if not any(_overlap(small[j], boxes[i]) for j in cov for i in cand):
            keep = cand; break
    if keep is None:
        return None, None, None, None, dict(k=k, skipped='every kept subset would be overlapped by a cover rectangle')
    cov = [j for j in range(len(boxes)) if j not in keep]
    a, b, log = cover(rgb, lwir, boxes, cov, rng, keep=keep)
    if a is None:
        return None, None, None, None, dict(k=k, skipped=log)
    info = dict(k=k, kept=[int(i) for i in keep], n_kept=len(keep), n_covered=len(cov), cover=log,
                n_small=sum(L['mode'] == 'small' for L in log))
    return a, b, boxes[keep], classes[keep], info


def _minefree(fid, rgb, lwir, boxes, classes):
    n = int(fid[1:]); rng = np.random.default_rng(200000 + n)
    a, b, log = cover(rgb, lwir, boxes, list(range(len(boxes))), rng)
    if a is None:
        return None, None, None, None, dict(skipped=log)
    return a, b, boxes[:0], classes[:0], dict(n_kept=0, n_covered=len(boxes), cover=log,
                                               n_small=sum(L['mode'] == 'small' for L in log))


# ----------------------------------------------------------------------------------------------- palette
def thermal_scalar(lw):
    """copy of operators/round1/model.py thermal_scalar (initial ordering of the palette fit)"""
    lw = lw.astype(np.float32); R, G, B = lw[..., 0], lw[..., 1], lw[..., 2]
    return R + G + B * np.clip((G - 160.0) / 60.0, 0, 1)


def project(P, C):
    """nearest point of polyline C to each row of P -> (arc length normalised to [0,1], distance). (referee's)"""
    P = np.asarray(P, np.float32).reshape(-1, 3); C = np.asarray(C, np.float32)
    seg = C[1:] - C[:-1]; L = np.linalg.norm(seg, axis=1); cum = np.concatenate([[0], np.cumsum(L)])
    best = np.full(len(P), np.inf, np.float32); tb = np.zeros(len(P), np.float32)
    for i in range(len(seg)):
        if L[i] < 1e-9: continue
        a = np.clip(((P - C[i]) @ seg[i]) / L[i] ** 2, 0, 1)
        d = np.sum((P - (C[i] + a[:, None] * seg[i])) ** 2, axis=1)
        m = d < best; best[m] = d[m]; tb[m] = cum[i] + a[m] * L[i]
    return tb / cum[-1], np.sqrt(best)


def curve_at(C, t):
    seg = np.linalg.norm(np.diff(C, axis=0), axis=1); cum = np.concatenate([[0], np.cumsum(seg)]) / seg.sum()
    return np.array([np.interp(t, cum, C[:, k]) for k in range(3)]).T


def _flat_sample(ids, rng):
    from scipy import ndimage as ndi
    S = []
    for i in ids:
        lw = np.load(os.path.join(DATA, 'f%04d' % i, 'lwir.npy')).astype(np.float32)
        r = sum(ndi.maximum_filter(lw[..., c], 3) - ndi.minimum_filter(lw[..., c], 3) for c in range(3))
        s = thermal_scalar(lw); X = lw.reshape(-1, 3); r = r.ravel(); s = s.ravel()
        rng.choice(len(X), 4000, replace=False)   # keep the referee's random stream
        e = np.linspace(0, 765, 41); bi = np.clip(np.digitize(s, e) - 1, 0, 39)
        for b in range(40):
            m = np.where((bi == b) & (r <= 9))[0]
            if len(m) < 200: m = np.where((bi == b) & (r <= 30))[0]
            if len(m) > 150: m = rng.choice(m, 150, replace=False)
            S.append(X[m])
    return np.concatenate(S)


def _fit_curve(S, K=60, iters=8):
    u = thermal_scalar(S.reshape(1, -1, 3)).ravel(); u = (u - u.min()) / (u.max() - u.min())
    for it in range(iters):
        e = np.linspace(0, 1, K + 1); C = []
        for a, b in zip(e[:-1], e[1:]):
            m = (u >= a) & (u <= b)
            if m.sum() >= 15: C.append(np.median(S[m], 0))
        C = np.array(C)
        Cs = C.copy(); Cs[1:-1] = (C[:-2] + 2 * C[1:-1] + C[2:]) / 4
        C = Cs; u, d = project(S, C)
    return C


def fit_palettes():
    rng = np.random.default_rng(0); out = {}
    for s, (a, b) in SESS.items():
        ids = sorted(set(np.round(np.linspace(a, b, 30)).astype(int)))
        C = _fit_curve(_flat_sample(ids, rng))
        out[s + '_fit'] = C
        out[s] = np.vstack([[0, 0, 0], C, [255, 255, 255]]).astype(np.float32)
    np.savez(CURVES, **out)
    return out


_CUR = None
def curves():
    global _CUR
    if _CUR is None:
        z = np.load(CURVES); _CUR = {s: z[s] for s in SESS}
    return _CUR


def t_image(lw, fid):
    return project(lw.reshape(-1, 3), curves()[session_of(fid)])[0].reshape(lw.shape[:2])


def grey(level):
    g = np.clip(np.round(level), 0, 255).astype(np.uint8)
    return np.repeat(g[..., None], 3, 2)


def ranks01(t, fid):
    rng = np.random.default_rng(300000 + int(fid[1:]))
    v = t.ravel().astype(np.float64) + rng.uniform(-1e-7, 1e-7, t.size)
    r = np.empty(t.size); r[np.argsort(v, kind='stable')] = np.arange(t.size)
    return r.reshape(t.shape)          # 0 .. N-1


def thermal(setname, lw, fid):
    if setname == 'therm_const':
        return np.full_like(lw, 128), {}
    t = t_image(lw, fid); N = t.size
    if setname == 'therm_arclen':
        return grey(255 * t), {}
    if setname == 'therm_arclen_inv':
        return grey(255 * (1 - t)), {}
    if setname == 'therm_rank':
        return grey(255 * ranks01(t, fid) / (N - 1)), {}
    if setname == 'therm_gauss':
        from scipy.stats import norm
        z = np.clip(norm.ppf((ranks01(t, fid) + 0.5) / N), -3.5, 3.5)
        return grey(255 * (z + 3.5) / 7.0), {}
    C = curves()[session_of(fid)]
    if setname == 'therm_sat30':
        r = ranks01(t, fid); m = r >= N - int(round(0.3 * N))
        out = lw.copy(); out[m] = np.round(C[-1]).astype(np.uint8)
        return out, dict(n_sat=int(m.sum()), t_cut=float(t[m].min()))
    if setname == 'therm_q16':
        lev = np.minimum(np.floor(t * 16), 15)
        cols = np.clip(np.round(curve_at(C, (np.arange(16) + 0.5) / 16)), 0, 255).astype(np.uint8)
        return cols[lev.astype(int)], {}
    raise KeyError(setname)


# ----------------------------------------------------------------------------------------------- entry point
def make(setname, fid):
    rgb, lw, boxes, classes, meta = load(fid)
    info = dict(set=setname, fid=fid, session=session_of(fid), meta=meta)
    if setname == 'dev':
        return rgb, lw, boxes, classes, info
    if setname == 'fewmine':
        if len(boxes) < 4:
            info['skipped'] = 'fewer than 4 boxes'; return None, None, None, None, info
        a, b, bx, cl, i2 = _fewmine(fid, rgb, lw, boxes, classes); info.update(i2)
        return a, b, bx, cl, info
    if setname == 'minefree':
        a, b, bx, cl, i2 = _minefree(fid, rgb, lw, boxes, classes); info.update(i2)
        return a, b, bx, cl, info
    if setname.startswith('therm_'):
        lw2, i2 = thermal(setname, lw, fid); info.update(i2)
        return rgb, lw2, boxes, classes, info
    if setname.startswith('vis_'):
        return visible(setname, rgb), lw, boxes, classes, info
    raise KeyError(setname)


def plot_curves(path=os.path.join(HERE, 'palette_curves.png')):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    z = np.load(CURVES); fig, ax = plt.subplots(2, 3, figsize=(15, 7), gridspec_kw=dict(height_ratios=[3, 1]))
    tg = np.linspace(0, 1, 400)
    for k, s in enumerate(SESS):
        C = z[s]; Ct = curve_at(C, tg)
        for c, col in enumerate('rgb'):
            ax[0, k].plot(tg, Ct[:, c], col, label='RGB'[c])
        tk = project(z[s + '_fit'], C)[0]
        for c, col in enumerate('rgb'):
            ax[0, k].plot(tk, z[s + '_fit'][:, c], col + '.', ms=4)
        ax[0, k].set_title('%s: fitted knots (dots) + black/white ends, %d knots' % (s, len(C))); ax[0, k].set_xlabel('t (arc length)')
        ax[0, k].legend(); ax[1, k].imshow(np.clip(Ct[None].repeat(30, 0) / 255, 0, 1), aspect='auto', extent=[0, 1, 0, 1])
        ax[1, k].set_yticks([]); ax[1, k].set_xlabel('palette colour at t')
    fig.tight_layout(); fig.savefig(path, dpi=80); plt.close(fig)


if __name__ == '__main__':
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == 'fit':
        for k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ.setdefault(k, '1')
        out = fit_palettes()
        for s in SESS:
            C = out[s + '_fit']
            print(s, len(C), 'first', np.round(C[0]).astype(int), 'last', np.round(C[-1]).astype(int),
                  'length %.0f' % np.linalg.norm(np.diff(out[s], axis=0), axis=1).sum())
        plot_curves()
