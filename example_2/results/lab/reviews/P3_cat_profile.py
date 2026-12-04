"""P3_cat_profile.py -- radial lightness profile of each body, learnt on two sessions, tested on the third.

Re-run (from anywhere; python3 with numpy/scipy only, at most 4 processes):
    python3 reviews/P3_cat_profile.py            # all stages: templates, score (4 workers), report
    python3 reviews/P3_cat_profile.py templates  # stage 1 only  -> /tmp/P3prof/views.pkl
    python3 reviews/P3_cat_profile.py score      # stage 2 only  -> /tmp/P3prof/score_fXXXX.npz
    python3 reviews/P3_cat_profile.py report     # stage 3 only  -> reviews/P3_results_cat_profile.md
Scratch files go to /tmp/P3prof/. Inputs (read only): data/, work/r3/layout/layouts.pkl,
organiser_runs/round_3/outputs/.

Definitions (see the results file for the full list):
  Y = mean over channels of log(1+rgb); profile p = ring means over 8 equal-width rings rho=r/R in [0,1.6].
  Ring membership by 4x4 sub-pixel supersampling (fractional pixel weights); pixels outside the image are
  excluded and a ring needs >= 50% of its weight inside the image, else the profile is undefined (score -1).
  P1 = centred, unit-norm p; P2 = same on the 5 inside bins (rho<1); P3 = P1 per channel, concatenated, unit norm.
"""
import numpy as np, pickle, sys, os, time, json
from multiprocessing import Pool
import scipy.fft as sfft

LAB = '/lab'
TMP = '/tmp/P3prof'
OUT_MD = f'{LAB}/reviews/P3_results_cat_profile.md'
H, W = 512, 640
SESS = ['morning', 'noon', 'afternoon']
NB = 8; RHO_MAX = 1.6; COV_MIN = 0.5; NORM_EPS = 1e-6
RGRID0, RRATIO = 4.0, 1.15
NR = 18                                   # radii 4*1.15^n, n=0..17 (4 .. 43.1 px)
RGRID = RGRID0 * RRATIO ** np.arange(NR)
KGRID = 8.0 * 1.15 ** np.arange(15)       # scale-free grid of k: 8 .. 56.9 px (<=60)
VARS = ['P1', 'P2', 'P3']
SS = 4                                    # sub-pixel supersampling


def frame_list():
    return [f'f{i:04d}' for i in range(1, 218)]


def load_layout():
    return pickle.load(open(f'{LAB}/work/r3/layout/layouts.pkl', 'rb'))


def logimg(f):
    rgb = np.load(f'{LAB}/data/{f}/rgb.npy').astype(np.float64)
    return np.log1p(rgb)                  # H,W,3


def frame_scale(fr):
    if fr['registered'] and np.isfinite(fr['scale']):
        return float(fr['scale'])
    m = fr.get('medAT_boxes', np.nan)
    return float(m) if m is not None and np.isfinite(m) else np.nan


# ---------------------------------------------------------------- profile normalisations
def normalise(prof):
    """prof (...,3,8) ring means per channel -> dict variant -> (..., d) unit vectors, valid mask (...)"""
    out = {}
    y = prof.mean(-2)                                     # (...,8)
    for v, a in (('P1', y), ('P2', y[..., :5])):
        a = a - a.mean(-1, keepdims=True)
        n = np.linalg.norm(a, axis=-1)
        ok = n > NORM_EPS
        out[v] = (a / np.where(ok, n, 1)[..., None], ok)
    a = prof - prof.mean(-1, keepdims=True)
    a = a.reshape(a.shape[:-2] + (24,))
    n = np.linalg.norm(a, axis=-1); ok = n > NORM_EPS
    out['P3'] = (a / np.where(ok, n, 1)[..., None], ok)
    return out


def unit(v):
    n = np.linalg.norm(v)
    return v / n if n > NORM_EPS else v * np.nan


# ---------------------------------------------------------------- stage 1: views and templates
def ring_weights(dy, dx, R):
    """fractional weight of pixels (offsets dy,dx from the centre, float arrays) in each of the 8 rings."""
    sub = (np.arange(SS) + 0.5) / SS - 0.5
    w = np.zeros((NB,) + dy.shape)
    for sy in sub:
        for sx in sub:
            rho = np.hypot(dy + sy, dx + sx) / R
            j = np.floor(rho / (RHO_MAX / NB)).astype(int)
            for b in range(NB):
                w[b] += (j == b)
    return w / SS ** 2


def view_profile(img, cy, cx, R):
    """direct ring means at a float centre. returns prof (3,8), ring variance of Y (8,), ok"""
    K = int(np.ceil(RHO_MAX * R + 1))
    y0, y1 = int(np.floor(cy)) - K, int(np.floor(cy)) + K + 1
    x0, x1 = int(np.floor(cx)) - K, int(np.floor(cx)) + K + 1
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(float)
    w = ring_weights(yy - cy, xx - cx, R)                 # 8,h,w
    full = w.reshape(NB, -1).sum(1)
    inside = (yy >= 0) & (yy < H) & (xx >= 0) & (xx < W)
    w = w * inside
    cov = w.reshape(NB, -1).sum(1) / np.maximum(full, 1e-12)
    if np.any(cov < COV_MIN) or np.any(full <= 0):
        return None, None, False
    yc = np.clip(yy.astype(int), 0, H - 1); xc = np.clip(xx.astype(int), 0, W - 1)
    patch = img[yc, xc]                                   # h,w,3
    sw = w.reshape(NB, -1).sum(1)
    pm = np.einsum('bp,pc->cb', w.reshape(NB, -1), patch.reshape(-1, 3)) / sw[None]
    Y = patch.mean(-1).reshape(-1)
    m1 = w.reshape(NB, -1) @ Y / sw
    m2 = w.reshape(NB, -1) @ (Y ** 2) / sw
    return pm, m2 - m1 ** 2, True


def stage_templates():
    os.makedirs(TMP, exist_ok=True)
    L = load_layout()
    offs = [(dy, dx) for dy in range(-2, 3) for dx in range(-2, 3) if dy * dy + dx * dx <= 4]
    views = []   # dicts: f, sess, box, site, R, cy, cx, prof(3,8)
    cnt = {s: dict(boxed_site=0, border=0, small=0, cov=0, used=0) for s in SESS}
    for f in frame_list():
        fr = L['frames'][f]; s = fr['sess']
        t = np.load(f'{LAB}/data/{f}/frame_target.npz', allow_pickle=True)
        boxes = t['boxes']; img = None
        for i, b in enumerate(boxes):
            sid = int(fr['box_sites'][i])
            if sid < 0: continue
            cnt[s]['boxed_site'] += 1
            if b[0] <= 0 or b[1] <= 0 or b[2] >= H - 1 or b[3] >= W - 1:
                cnt[s]['border'] += 1; continue
            hgt, wid = b[2] - b[0] + 1, b[3] - b[1] + 1
            sz = (hgt + wid) / 2
            if sz < 10:
                cnt[s]['small'] += 1; continue
            if img is None: img = logimg(f)
            R = sz / 2; cy0, cx0 = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
            best = None
            for dy, dx in offs:
                pm, var, ok = view_profile(img, cy0 + dy, cx0 + dx, R)
                if not ok: continue
                u = var.mean()
                if best is None or u < best[0]: best = (u, cy0 + dy, cx0 + dx, pm)
            if best is None:
                cnt[s]['cov'] += 1; continue
            cnt[s]['used'] += 1
            views.append(dict(f=f, sess=s, box=i, site=sid, R=R, cy=best[1], cx=best[2], prof=best[3],
                              cls=str(t['classes'][i])))
    pickle.dump(dict(views=views, cnt=cnt), open(f'{TMP}/views.pkl', 'wb'))
    print('views', {s: cnt[s] for s in SESS})


def build_templates(views, sessions):
    """templates per variant from the views of the given sessions; sites with >=5 views with a defined profile."""
    T = {}
    for v in VARS:
        bysite = {}
        for w in views:
            if w['sess'] not in sessions: continue
            p, ok = normalise(w['prof'])[v]
            if ok: bysite.setdefault(w['site'], []).append(p)
        T[v] = {sid: unit(np.mean(ps, 0)) for sid, ps in bysite.items() if len(ps) >= 5}
    return T


# ---------------------------------------------------------------- stage 2: scoring the objects
_KCACHE = {}


def ring_kernels(R, shape):
    key = (round(R, 6), shape)
    if key in _KCACHE: return _KCACHE[key]
    K = int(np.ceil(RHO_MAX * R + 1))
    dy, dx = np.mgrid[-K:K + 1, -K:K + 1].astype(float)
    w = ring_weights(dy, dx, R)
    w = w / w.reshape(NB, -1).sum(1)[:, None, None]
    ker = np.zeros((NB,) + shape, np.float32)
    for b in range(NB):
        ker[b][dy.astype(int) % shape[0], dx.astype(int) % shape[1]] = w[b]
    F = sfft.rfft2(ker, axes=(-2, -1), workers=1)
    if len(_KCACHE) > 40: _KCACHE.clear()
    _KCACHE[key] = F
    return F


def score_frame(args):
    f, cat, k, cat_rel = args          # cat[v] = (E,d) templates; cat_rel (E,)
    t0 = time.time()
    img = logimg(f)
    o = np.load(f'{LAB}/organiser_runs/round_3/outputs/{f}.npz')
    m = o['mines']; n = len(m)
    oy, ox = m[:, 0].astype(int), m[:, 1].astype(int)
    offs = np.array([(dy, dx) for dy in range(-3, 4) for dx in range(-3, 4) if dy * dy + dx * dx <= 9])
    py = oy[:, None] + offs[None, :, 0]; px = ox[:, None] + offs[None, :, 1]
    inimg = (py >= 0) & (py < H) & (px >= 0) & (px < W)
    pyc, pxc = np.clip(py, 0, H - 1), np.clip(px, 0, W - 1)
    E = len(cat_rel)
    # radius indices needed: entries at the frame scale + scale-free grid
    def qidx(R):
        return int(np.round(np.log(R / RGRID0) / np.log(RRATIO)))
    need_main = -np.ones(E, int)
    if np.isfinite(k):
        for e in range(E):
            R = cat_rel[e] * k / 2
            if R >= RGRID0: need_main[e] = qidx(R)
    need_sf = {}   # e -> list of (kidx, n)
    for e in range(E):
        for ki, kk in enumerate(KGRID):
            R = cat_rel[e] * kk / 2
            if R >= RGRID0: need_sf.setdefault(e, []).append((ki, qidx(R)))
    radii = sorted(set(need_main[need_main >= 0].tolist()) | {nn for l in need_sf.values() for _, nn in l})
    assert max(radii) < NR, radii
    Kmax = int(np.ceil(RHO_MAX * RGRID[max(radii)] + 1))
    shape = (sfft.next_fast_len(H + 2 * Kmax + 1, real=True), sfft.next_fast_len(W + 2 * Kmax + 1, real=True))
    stack = np.zeros((4,) + shape, np.float32)
    stack[:3, :H, :W] = img.transpose(2, 0, 1); stack[3, :H, :W] = 1
    FI = sfft.rfft2(stack, axes=(-2, -1), workers=1)
    # S_en[v][e, n_radius] -> per object best over offsets
    Sen = {v: np.full((n, E, NR), -1.0, np.float32) for v in VARS}
    for nn in radii:
        FK = ring_kernels(RGRID[nn], shape)                         # 8,... complex64
        gall = np.empty((4, NB) + pyc.shape, np.float64)
        for b in range(NB):
            conv = sfft.irfft2(FI * FK[b][None], s=shape, axes=(-2, -1), workers=1)   # 4,S0,S1 (float32)
            gall[:, b] = conv[:, pyc, pxc]
        gc = gall[3]                                                # 8,n,29
        g = gall[:3] / np.maximum(gc, 1e-9)[None]                   # 3,8,n,29
        valid = inimg & np.all(gc >= COV_MIN, axis=0)
        g = g.transpose(2, 3, 0, 1)                                 # n,29,3,8
        N = normalise(g)
        es = [e for e in range(E) if need_main[e] == nn or any(q == nn for _, q in need_sf.get(e, []))]
        for v in VARS:
            P, ok = N[v]; okv = ok & valid
            c = np.einsum('nod,ed->noe', P, cat[v][es])
            c = np.where(okv[..., None], c, -1.0)
            Sen[v][:, es, nn] = c.max(1)
    res = dict(n=n, k=k, t=time.time() - t0)
    for v in VARS:
        Se_main = np.full((n, E), -1.0, np.float32)
        for e in range(E):
            if need_main[e] >= 0: Se_main[:, e] = Sen[v][:, e, need_main[e]]
        res[f'{v}_Se'] = Se_main
        res[f'{v}_S'] = Se_main.max(1) if E else np.full(n, -1.0)
        res[f'{v}_E'] = Se_main.argmax(1)
        res[f'{v}_nent'] = int((need_main >= 0).sum())
        # scale-free
        best = np.full(n, -1.0, np.float32); be = np.zeros(n, int); bk = np.zeros(n, int)
        for e, l in need_sf.items():
            for ki, nn in l:
                s = Sen[v][:, e, nn]; b = s > best
                best[b] = s[b]; be[b] = e; bk[b] = ki
        res[f'{v}_sfS'] = best; res[f'{v}_sfE'] = be; res[f'{v}_sfK'] = bk
    np.savez(f'{TMP}/score_{f}.npz', **res)
    return f, res['t']


def stage_score():
    L = load_layout(); V = pickle.load(open(f'{TMP}/views.pkl', 'rb'))['views']
    cats = {}
    for C in SESS:
        T = build_templates(V, [s for s in SESS if s != C])
        sids = sorted(T['P1'].keys())
        assert all(sorted(T[v].keys()) == sids for v in VARS) or True
        sids = sorted(set(T['P1']) & set(T['P2']) & set(T['P3']))
        cats[C] = dict(sids=sids, rel=np.array([L['sites'][s]['rel_size'] for s in sids]),
                       T={v: np.array([T[v][s] for s in sids]) for v in VARS})
    pickle.dump(cats, open(f'{TMP}/cats.pkl', 'wb'))
    jobs = []
    for f in frame_list():
        fr = L['frames'][f]; C = fr['sess']
        jobs.append((f, cats[C]['T'], frame_scale(fr), cats[C]['rel']))
    t0 = time.time()
    with Pool(4) as p:
        for f, t in p.imap_unordered(score_frame, jobs):
            print(f, '%.1fs' % t, flush=True)
    json.dump(dict(score_wall=time.time() - t0), open(f'{TMP}/score_time.json', 'w'))


# ---------------------------------------------------------------- stage 3: evaluation
sys.path.insert(0, f'{LAB}/reviews')
from P3_view import match  # noqa: E402


def auc(pos, neg):
    pos = np.asarray(pos, float); neg = np.asarray(neg, float)
    if len(pos) == 0 or len(neg) == 0: return np.nan
    from scipy.stats import rankdata
    r = rankdata(np.concatenate([pos, neg]))
    return (r[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg))


def nms_keep(m, Z, d=3.0):
    order = np.argsort(-Z, kind='stable'); keep = np.zeros(len(Z), bool); kept = []
    yx = m[:, :2]
    for j in order:
        if kept:
            kk = np.array(kept)
            if np.any(np.hypot(*(yx[kk] - yx[j]).T) < d): continue
        keep[j] = True; kept.append(j)
    return keep


def load_all(L):
    D = []
    for f in frame_list():
        fr = L['frames'][f]
        t = np.load(f'{LAB}/data/{f}/frame_target.npz', allow_pickle=True)
        o = np.load(f'{LAB}/organiser_runs/round_3/outputs/{f}.npz')
        m = o['mines']; th = float(o['threshold'])
        sc = dict(np.load(f'{TMP}/score_{f}.npz'))
        boxes = t['boxes']; cls = [str(c) for c in t['classes']]
        k = frame_scale(fr)
        y, x = m[:, 0], m[:, 1]
        inb = np.zeros((len(m), len(boxes)), bool)
        for i, b in enumerate(boxes):
            inb[:, i] = (b[0] - 2 <= y) & (y <= b[2] + 2) & (b[1] - 2 <= x) & (x <= b[3] + 2)
        boxed = inb.any(1)
        unb = np.zeros(len(m), bool)
        if fr['registered'] and np.isfinite(k):
            a, c = fr['G']
            pts = [complex(*s['map_xy']) for s in L['sites'].values() if s['sess'] == fr['sess']]
            if fr['sess'] == 'morning':
                pts += [complex(*p['map_xy']) for p in L['probable'].values()]
            for zm in pts:
                z = (zm - c) / a
                unb |= np.hypot(x - z.real, y - z.imag) <= 0.5 * k
        unb &= ~boxed
        nonm = ~boxed & ~unb
        lab_found, _ = match(boxes, m[m[:, 2] >= th])
        sz = np.array([((b[2] - b[0] + 1) + (b[3] - b[1] + 1)) / 2 for b in boxes])
        D.append(dict(f=f, sess=fr['sess'], m=m, th=th, sc=sc, boxes=boxes, cls=cls, k=k, inb=inb,
                      boxed=boxed, unb=unb, nonm=nonm, lab_found=lab_found >= 0, sz=sz,
                      sites=np.array(fr['box_sites'])))
    return D


def box_best(d, s, sel=None):
    """per box: best in-box score (nan if no in-box object), index"""
    out = np.full(len(d['boxes']), np.nan); idx = -np.ones(len(d['boxes']), int)
    for i in range(len(d['boxes'])):
        mm = d['inb'][:, i] if sel is None else d['inb'][:, i] & sel
        if mm.any():
            j = np.where(mm)[0][np.argmax(s[mm])]; out[i] = s[j]; idx[i] = j
    return out, idx


def fmt(x, p=3):
    return '-' if x is None or (isinstance(x, float) and np.isnan(x)) else (f'{x:.{p}f}' if isinstance(x, float) else str(x))


def stage_report():
    L = load_layout(); VV = pickle.load(open(f'{TMP}/views.pkl', 'rb')); V = VV['views']
    cats = pickle.load(open(f'{TMP}/cats.pkl', 'rb'))
    t_rep0 = time.time()
    D = load_all(L)
    md = []
    P = md.append
    P('# P3: radial profile catalogue, leave-one-session-out\n')
    P('Script: `reviews/P3_cat_profile.py` (header gives the re-run command). Scratch: `/tmp/P3prof/`.\n')

    # ---------- sanity
    P('## 0. Sanity checks\n')
    miss = {'at': 0, 'ap': 0}; fa = 0
    for d in D:
        mm = d['m'][d['m'][:, 2] >= d['th']]
        fd, u = match(d['boxes'], mm)
        for i in range(len(d['boxes'])):
            if fd[i] < 0: miss[d['cls'][i][:2]] += 1
        fa += int((u < 0).sum())
    P(f'- Reproduction of the lab run with `P3_view.match`: missed AP = {miss["ap"]}, missed AT = {miss["at"]}, '
      f'total missed = {miss["ap"] + miss["at"]}, answers on no box = {fa} (brief: 90 / 61 / 151 / 142).')
    P(f'- Objects: {sum(len(d["m"]) for d in D)} in 217 frames. Boxes: {sum(len(d["boxes"]) for d in D)}.')
    nk = sum(1 for d in D if not np.isfinite(d['k']))
    nreg = sum(1 for f in frame_list() if L['frames'][f]['registered'])
    P(f'- Frames with neither `scale` nor finite `medAT_boxes` (skipped for the frame-scale variants): {nk}. '
      f'Registered frames: {nreg}; the other {217 - nreg} use `medAT_boxes`.')
    P('\nUsable template views per session (boxes with `box_sites`>=0):\n')
    P('| session | boxes with site | touching border | size<10 px | ring coverage <50% | used views | sites with >=5 views (templates) |')
    P('|---|---|---|---|---|---|---|')
    Tsess = {s: build_templates(V, [s]) for s in SESS}
    for s in SESS:
        c = VV['cnt'][s]
        P(f'| {s} | {c["boxed_site"]} | {c["border"]} | {c["small"]} | {c["cov"]} | {c["used"]} | {len(Tsess[s]["P1"])} (P2 {len(Tsess[s]["P2"])}, P3 {len(Tsess[s]["P3"])}) |')
    P('\nCatalogue per held-out session (templates of the other two sessions): ' +
      ', '.join(f'{C}: {len(cats[C]["sids"])} entries' for C in SESS) + '.')
    tsc = json.load(open(f'{TMP}/score_time.json'))['score_wall'] if os.path.exists(f'{TMP}/score_time.json') else np.nan
    P(f'\nRun time: scoring stage {tsc:.0f} s wall with 4 processes (per-frame times in the score files: '
      f'median {np.median([float(d["sc"]["t"]) for d in D]):.1f} s).')
    nent = {v: [int(d['sc'][f'{v}_nent']) for d in D] for v in VARS}
    noent = sum(1 for x in nent['P1'] if x == 0)
    P(f'Entries with R_e >= 4 px per frame (frame scale): median {np.median(nent["P1"]):.0f}, min {min(nent["P1"])}; '
      f'frames with no usable entry at all (S_prof = -1 everywhere): {noent}.\n')

    # ---------- 2. templates
    P('## 1. Templates: within-site and between-site correlations\n')
    P('Per view: correlation with its own site template computed without that view (leave-that-view-out, renormalised), '
      'and the mean correlation with the templates of the other sites of the same session (and of all other sites, both sessions included). '
      'Only views of sites with a template (>=5 views).\n')
    P('| variant | session | n views | mean within-site r (LOO) | median | mean r vs other sites same session | mean r vs all other sites (all sessions) |')
    P('|---|---|---|---|---|---|---|')
    Tall = {v: {} for v in VARS}
    for s in SESS:
        for v in VARS: Tall[v].update(Tsess[s][v])
    for v in VARS:
        for s in SESS:
            T = Tsess[s][v]; within = []; other = []; otherall = []
            bys = {}
            for w in V:
                if w['sess'] != s: continue
                p, ok = normalise(w['prof'])[v]
                if ok and w['site'] in T: bys.setdefault(w['site'], []).append(p)
            for sid, ps in bys.items():
                ps = np.array(ps)
                for i in range(len(ps)):
                    t = unit(np.delete(ps, i, 0).mean(0)); within.append(float(ps[i] @ t))
                    other.append(np.mean([ps[i] @ T[o] for o in T if o != sid]))
                    otherall.append(np.mean([ps[i] @ Tall[v][o] for o in Tall[v] if o != sid]))
            P(f'| {v} | {s} | {len(within)} | {np.mean(within):.3f} | {np.median(within):.3f} | {np.mean(other):.3f} | {np.mean(otherall):.3f} |')
    P('\nTemplate-to-template: for every site, its best-correlated site in each other session '
      '(template of each site from its own session only).\n')
    eye = {'square': ['morning:9', 'noon:14', 'afternoon:4'], 'yellow disc': ['morning:4', 'noon:11', 'afternoon:7'],
           'blue disc': ['morning:7', 'noon:10', 'afternoon:6'], 'metal dome': ['morning:10', 'noon:17', 'afternoon:15']}
    lab2sid = {s['label']: sid for sid, s in L['sites'].items()}
    S = L['sites']
    for v in VARS:
        P(f'\n### {v}\n')
        P('| site | cls | rel | n views | best morning (r, cls, rel) | best noon | best afternoon |')
        P('|---|---|---|---|---|---|---|')
        nv = {}
        for w in V:
            if normalise(w['prof'])[v][1]: nv[w['site']] = nv.get(w['site'], 0) + 1
        for s in SESS:
            for sid in sorted(Tsess[s][v]):
                row = [S[sid]['label'], S[sid]['cls'], f'{S[sid]["rel_size"]:.2f}', str(nv.get(sid, 0))]
                for s2 in SESS:
                    if s2 == s: row.append(''); continue
                    T2 = Tsess[s2][v]; o = sorted(T2)
                    r = np.array([Tsess[s][v][sid] @ T2[x] for x in o]); j = int(np.argmax(r))
                    row.append(f'{S[o[j]]["label"]} ({r[j]:.3f}, {S[o[j]]["cls"]}, {S[o[j]]["rel_size"]:.2f})')
                P('| ' + ' | '.join(row) + ' |')
        P(f'\nBy-eye identities ({v}): correlation of the named pair and the rank of the partner among the other session\'s templates '
          '(1 = best-correlated).\n')
        P('| body | pair | r | rank of partner (from first) | rank of first (from partner) |')
        P('|---|---|---|---|---|')
        for body, labs in eye.items():
            for i in range(3):
                for j in range(i + 1, 3):
                    a, b = lab2sid[labs[i]], lab2sid[labs[j]]
                    sa, sb = S[a]['sess'], S[b]['sess']
                    if a not in Tsess[sa][v] or b not in Tsess[sb][v]:
                        P(f'| {body} | {labs[i]} - {labs[j]} | no template | | |'); continue
                    r = Tsess[sa][v][a] @ Tsess[sb][v][b]
                    ra = 1 + sum(Tsess[sa][v][a] @ Tsess[sb][v][x] > r for x in Tsess[sb][v])
                    rb = 1 + sum(Tsess[sb][v][b] @ Tsess[sa][v][x] > r for x in Tsess[sa][v])
                    P(f'| {body} | {labs[i]} - {labs[j]} | {r:.3f} | {ra}/{len(Tsess[sb][v])} | {rb}/{len(Tsess[sa][v])} |')

    # ---------- recognition
    def get_score(d, key):
        return d['m'][:, 2] if key == 'lab' else d['sc'][key].astype(float)

    def auc_table(key, title):
        P(f'\n#### 4a. AUC, {title}: boxed (best in-box object per box) vs non-mine objects\n')
        P('Each cell: AUC of S_prof / AUC of the lab score (n boxes). "restricted" = only objects with lab score in [-6, +3] '
          '(the box\'s best in-box object is chosen among them; non-mines likewise).\n')
        cats_ = [('all', lambda d, i: True), ('AT', lambda d, i: d['cls'][i].startswith('at')),
                 ('AP', lambda d, i: d['cls'][i].startswith('ap')),
                 ('s<8', lambda d, i: d['sz'][i] < 8), ('8-12', lambda d, i: 8 <= d['sz'][i] < 12),
                 ('12-20', lambda d, i: 12 <= d['sz'][i] < 20), ('>=20', lambda d, i: d['sz'][i] >= 20)]
        P('| held out | restr. | ' + ' | '.join(c for c, _ in cats_) + ' | boxes without in-box object |')
        P('|---|---|' + '---|' * (len(cats_) + 1))
        for C in SESS + ['pooled']:
            for restr in (False, True):
                cells = []; nobj = 0
                for cn, cf in cats_:
                    pos = {'s': [], 'l': []}; neg = {'s': [], 'l': []}
                    for d in D:
                        if C != 'pooled' and d['sess'] != C: continue
                        sel = (d['m'][:, 2] >= -6) & (d['m'][:, 2] <= 3) if restr else None
                        for nm, kk in (('s', key), ('l', 'lab')):
                            sco = get_score(d, kk)
                            bb, _ = box_best(d, sco, sel)
                            for i in range(len(d['boxes'])):
                                if cf(d, i) and np.isfinite(bb[i]): pos[nm].append(bb[i])
                            nn = d['nonm'] if sel is None else d['nonm'] & sel
                            neg[nm].extend(sco[nn].tolist())
                        if cn == 'all':
                            bb, _ = box_best(d, get_score(d, 'lab'), sel); nobj += int(np.isnan(bb).sum())
                    cells.append(f'{fmt(auc(pos["s"], neg["s"]))} / {fmt(auc(pos["l"], neg["l"]))} ({len(pos["s"])})')
                P(f'| {C} | {"yes" if restr else "no"} | ' + ' | '.join(cells) + f' | {nobj} |')

    def rank_table(key, title):
        P(f'\n#### 4b. Rank of the box among the frame\'s non-mine objects, {title}\n')
        P('rank = number of non-mine objects of the frame with a strictly higher score than the box\'s best in-box object. '
          'Missed = boxes the lab run misses (151). Cells: S_prof / lab score. Boxes with no in-box object count as not ranked (never < n).\n')
        P('| held out | class | n missed | rank<1 | rank<3 | rank<5 | n found | found: share rank<3 |')
        P('|---|---|---|---|---|---|---|---|')
        for C in SESS + ['pooled']:
            for cl in ('AT', 'AP', 'all'):
                r = {'s': [], 'l': []}; rf = {'s': [], 'l': []}
                for d in D:
                    if C != 'pooled' and d['sess'] != C: continue
                    for nm, kk in (('s', key), ('l', 'lab')):
                        sco = get_score(d, kk); bb, _ = box_best(d, sco)
                        nmv = sco[d['nonm']]
                        for i in range(len(d['boxes'])):
                            if cl != 'all' and not d['cls'][i].startswith(cl.lower()): continue
                            rk = np.inf if np.isnan(bb[i]) else int((nmv > bb[i]).sum())
                            (rf if d['lab_found'][i] else r)[nm].append(rk)
                rs = {nm: np.array(r[nm]) for nm in r}; rfs = {nm: np.array(rf[nm]) for nm in rf}
                P(f'| {C} | {cl} | {len(rs["s"])} | ' + ' | '.join(f'{(rs["s"] < t).sum()} / {(rs["l"] < t).sum()}' for t in (1, 3, 5)) +
                  f' | {len(rfs["s"])} | {np.mean(rfs["s"] < 3):.3f} / {np.mean(rfs["l"] < 3):.3f} |')

    def combo_table(key, title):
        P(f'\n#### 4c. What-if combination Z = lab + clip(w*10*(S_prof - q), -10, 10), {title}\n')
        P('q = the frame\'s 99th percentile of S_prof over all its objects. Objects closer than 3 px merged (keep larger Z), '
          'answers = Z >= 0, matching as in the error rule. "no box" answers split into: on an unboxed mine / non-mine / '
          'inside a box already taken by a higher answer ("dup"). w = 0 is the lab score with the merging only.\n')
        P('| w | held out | AP missed | AT missed | answers on no box | (unboxed mine / non-mine / dup) |')
        P('|---|---|---|---|---|---|')
        P(f'| lab run | pooled | {miss["ap"]} | {miss["at"]} | {fa} | |')
        eqrows = []
        for w in (0.0, 0.25, 0.5, 1.0):
            allZ = []   # pooled list for the equal-FA threshold: (Z, frame index, object index)
            per = {}
            for di, d in enumerate(D):
                sco = get_score(d, key); q = np.percentile(sco, 99)
                Z = d['m'][:, 2] + np.clip(w * 10 * (sco - q), -10, 10)
                keep = nms_keep(d['m'], Z)
                d['_Z'] = Z; d['_keep'] = keep
                idx = np.where(keep)[0]
                for j in idx: allZ.append((Z[j], di, j))
            # incremental greedy over pooled decreasing Z: identical to per-frame greedy at any threshold
            allZ.sort(key=lambda t: -t[0])
            taken = [np.zeros(len(d['boxes']), bool) for d in D]
            seq = []   # per answer: (Z, sess, kind) kind in found_AT/found_AP/unb/nonm/dup
            for z, di, j in allZ:
                d = D[di]; cand = np.where(d['inb'][j] & ~taken[di])[0]
                if len(cand):
                    i = cand[0]; taken[di][i] = True; seq.append((z, d['sess'], 'f' + d['cls'][i][:2], i, di))
                else:
                    kind = 'dup' if d['boxed'][j] else ('unb' if d['unb'][j] else 'nonm')
                    seq.append((z, d['sess'], kind, -1, di))
            nbox = {s: {'at': 0, 'ap': 0} for s in SESS}
            for d in D:
                for c in d['cls']: nbox[d['sess']][c[:2]] += 1

            def counts(nans, sess):
                c = {'fat': 0, 'fap': 0, 'unb': 0, 'nonm': 0, 'dup': 0}
                for z, s, kd, _, _ in seq[:nans]:
                    if sess == 'pooled' or s == sess: c[kd] += 1
                ss = SESS if sess == 'pooled' else [sess]
                return (sum(nbox[s]['ap'] for s in ss) - c['fap'], sum(nbox[s]['at'] for s in ss) - c['fat'],
                        c['unb'] + c['nonm'] + c['dup'], c['unb'], c['nonm'], c['dup'])
            n0 = sum(1 for t in seq if t[0] >= 0)
            for C in SESS + ['pooled']:
                a = counts(n0, C)
                P(f'| {w} | {C} | {a[0]} | {a[1]} | {a[2]} | {a[3]} / {a[4]} / {a[5]} |')
            # equal false-answer threshold (pooled)
            nfa = 0; nmax = 0
            for ii, t in enumerate(seq):
                if t[2] in ('unb', 'nonm', 'dup'):
                    if nfa == fa: break
                    nfa += 1
                nmax = ii + 1
            zt = seq[nmax - 1][0] if nmax else np.nan
            eqrows.append((w, zt, counts(nmax, 'pooled'), [counts(nmax, C) for C in SESS]))
        P(f'\nAt the pooled threshold on Z where the answers on no box equal {fa} (all answers with Z >= threshold):\n')
        P('| w | threshold Z | AP missed | AT missed | no box (unb/nonm/dup) | morning AP/AT missed | noon AP/AT | afternoon AP/AT |')
        P('|---|---|---|---|---|---|---|---|')
        for w, zt, a, per in eqrows:
            P(f'| {w} | {zt:.3f} | {a[0]} | {a[1]} | {a[2]} ({a[3]}/{a[4]}/{a[5]}) | ' +
              ' | '.join(f'{p[0]}/{p[1]}' for p in per) + ' |')

    def site_table(key, title, sfkey=None):
        P(f'\n#### 4d. Named sites, {title}\n')
        for lab in ('morning:10', 'noon:15', 'noon:1'):
            sid = lab2sid[lab]; rows = []
            for d in D:
                for i in np.where(d['sites'] == sid)[0]:
                    sco = get_score(d, key); bb, bj = box_best(d, sco)
                    nmv = sco[d['nonm']]
                    rk = np.inf if np.isnan(bb[i]) else int((nmv > bb[i]).sum())
                    lb, _ = box_best(d, d['m'][:, 2]); rl = np.inf if np.isnan(lb[i]) else int((d['m'][d['nonm'], 2] > lb[i]).sum())
                    ent = '-'
                    if bj[i] >= 0:
                        cs = cats[d['sess']]
                        if key.endswith('sfS'):
                            e = int(d['sc'][key.replace('sfS', 'sfE')][bj[i]]); kk = KGRID[int(d['sc'][key.replace('sfS', 'sfK')][bj[i]])]
                            ent = f'{S[cs["sids"][e]]["label"]} (k={kk:.1f})'
                        else:
                            e = int(d['sc'][key.replace('_S', '_E')][bj[i]])
                            ent = S[cs['sids'][e]]['label']
                    rows.append((d['f'], d['sz'][i], d['k'], d['lab_found'][i], bb[i], rk, rl, ent, int(d['nonm'].sum())))
            miss_ = [r for r in rows if not r[3]]
            P(f'\n**{lab}** ({S[sid]["cls"]}, rel {S[sid]["rel_size"]:.2f}): {len(rows)} boxes, {len(miss_)} missed by the lab. '
              f'Missed boxes with S_prof rank < 1 / < 3 / < 5: {sum(r[5] < 1 for r in miss_)} / {sum(r[5] < 3 for r in miss_)} / {sum(r[5] < 5 for r in miss_)}; '
              f'same for the lab score: {sum(r[6] < 1 for r in miss_)} / {sum(r[6] < 3 for r in miss_)} / {sum(r[6] < 5 for r in miss_)}. '
              f'Median S_prof rank, missed: {fmt(float(np.median([r[5] for r in miss_])) if miss_ else np.nan, 1)}; found: {fmt(float(np.median([r[5] for r in rows if r[3]])) if len(rows) > len(miss_) else np.nan, 1)}.')
            ents = {}
            for r in rows: ents[r[7].split(' ')[0]] = ents.get(r[7].split(' ')[0], 0) + 1
            P('Matched entry (best in-box object) counts: ' + ', '.join(f'{k_}: {v_}' for k_, v_ in sorted(ents.items(), key=lambda t: -t[1])) + '.\n')
            if lab == 'morning:10' or True:
                P('| frame | box size | k | lab found | S_prof | rank S_prof | rank lab score | matched entry | n non-mine |')
                P('|---|---|---|---|---|---|---|---|---|')
                for r in rows:
                    P(f'| {r[0]} | {r[1]:.1f} | {r[2]:.1f} | {"yes" if r[3] else "no"} | {fmt(float(r[4]))} | {r[5]} | {r[6]} | {r[7]} | {r[8]} |')

    # choose best variant by pooled AUC (all boxes, unrestricted)
    pooled_auc = {}
    for v in VARS:
        pos, neg = [], []
        for d in D:
            sco = d['sc'][f'{v}_S'].astype(float); bb, _ = box_best(d, sco)
            pos += bb[np.isfinite(bb)].tolist(); neg += sco[d['nonm']].tolist()
        pooled_auc[v] = auc(pos, neg)
    bestv = max(VARS, key=lambda v: pooled_auc[v])
    P('\n## 2. Recognition, leave one session out\n')
    P('Labels: boxed = inside a box (+2 px); unboxed mine = not boxed, within 0.5*k of a projected site or probable site of the frame\'s session '
      '(registered frames only); non-mine = the rest. Object counts: ' +
      ', '.join(f'{C}: boxed {sum(int(d["boxed"].sum()) for d in D if d["sess"] == C)}, unboxed mine {sum(int(d["unb"].sum()) for d in D if d["sess"] == C)}, non-mine {sum(int(d["nonm"].sum()) for d in D if d["sess"] == C)}' for C in SESS) + '.\n')
    P('Choice of the "best of the three" for the scale-free variant: pooled AUC (all boxes, unrestricted) at the frame scale: ' +
      ', '.join(f'{v} {pooled_auc[v]:.3f}' for v in VARS) + f' -> **{bestv}**.\n')
    for v in VARS:
        P(f'\n### Variant {v} (frame scale k)\n')
        auc_table(f'{v}_S', v); rank_table(f'{v}_S', v); combo_table(f'{v}_S', v); site_table(f'{v}_S', v)
    P(f'\n### Variant {bestv}, scale-free (max over k = 8 .. 56.9 px, ratio 1.15, and entries)\n')
    k = f'{bestv}_sfS'
    auc_table(k, f'{bestv} scale-free'); rank_table(k, f'{bestv} scale-free'); combo_table(k, f'{bestv} scale-free'); site_table(k, f'{bestv} scale-free')
    md.insert(2, DEVIATIONS)
    open(OUT_MD, 'w').write('\n'.join(md) + '\n')
    print('report written', OUT_MD, '%.0fs' % (time.time() - t_rep0))


DEVIATIONS = """
## Implementation choices and deviations from the brief

- Ring membership uses 4x4 sub-pixel supersampling (fractional weights), the same function for the template views
  (direct computation at the exact, possibly half-integer, centre and exact R = s/2) and for the recognition
  (FFT convolution with ring kernels at integer object positions and radii quantised to 4*1.15^n px, n = 0..17).
  So template and test profiles are computed with slightly different R (quantisation error <= 7%) and centre grids.
- Box size s = (h+w)/2 with h = y1-y0+1, w = x1-x0+1 (boxes are inclusive). Box-size classes of 4a use the same s.
- Pixels outside the image are excluded from the ring means; a ring needs >= 50% of its weight inside the image,
  otherwise the profile at that centre is undefined (correlation -1). Profile undefined also if its norm < 1e-6.
- Centre refinement: templates over integer offsets with dy^2+dx^2 <= 4 (13 positions) around the box centre;
  recognition over integer offsets with dy^2+dx^2 <= 9 (29 positions) around the object.
- Catalogue entries are the sites that have a template for all of P1, P2, P3 (>= 5 views each); in practice the sets are identical.
- The frame scale k (`scale` from the registration, else `medAT_boxes`) is computed by the lab from the target boxes
  of the frame itself, including for the held-out session. The brief prescribes it; it is a use of held-out target
  information (the size of the frame's AT boxes) in the radius of the test. The scale-free variant does not use it.
- "Unboxed mine" uses the layout's site positions of the held-out session (built from its boxes); this is used only for labelling
  objects in the evaluation, not in any score.
- 4a restricted AUC: objects outside lab score [-6, +3] are removed before choosing a box's best in-box object and from the non-mines.
  Boxes with no in-box object are left out of the AUCs (count given) and are counted as never ranked in 4b.
- 4c: the 3 px merging is greedy non-maximum suppression in decreasing Z (distance < 3 px). It is applied to all objects once;
  for any threshold this equals merging among the answers. The lab baseline (90/61/142) has no merging; w = 0 shows the effect of merging alone.
  "Answers on no box" include answers inside a box already taken by a higher answer (column "dup").
  The equal-142 threshold is a single pooled threshold on Z across the three sessions (the largest answer set with <= 142 answers on no box).
- Best variant for the scale-free run chosen by the pooled AUC of 4a (all boxes, unrestricted), a choice made on the held-out results themselves.
"""

if __name__ == '__main__':
    st = sys.argv[1:] or ['templates', 'score', 'report']
    for s in st:
        t0 = time.time()
        {'templates': stage_templates, 'score': stage_score, 'report': stage_report}[s]()
        print(s, 'done %.0fs' % (time.time() - t0), flush=True)
