"""Reviewer S, round 3: spring-clutter instrument ("flowers").
Implants small bright flower heads (dandelion yellow / clover white, ground diameter 4 cm) into the VISIBLE image only of
every third January frame (f0001, f0004, ..., 73 frames) and runs the delivered operator (operators/final) unchanged.

usage: python reviews/S3_flowers_run.py run [nproc]   -> runs all conditions (cache /tmp/S3/flowers/cache/*.npz)
       python reviews/S3_flowers_run.py report        -> reviews/S3_flowers_frames.tsv + tables printed (markdown)
       python reviews/S3_flowers_run.py figure [fid]  -> reviews/S3_flowers_example.png (n=100 yellow, a noon frame)

Flower: radius r = max(1, (2/30) * AT size) px; opacity = disc indicator (8x8 supersampled coverage) blurred by a Gaussian
sigma 0.7 px, alpha-blended onto rgb; colour * jitter U[0.8, 1.0]. Positions uniform (continuous), centre >= 1.0 AT size
from every box rectangle, >= 3 r from other flowers, >= 2 px inside the frame; rejection sampling with 20000*n attempts
(placing as many as fit). seed = 1000*n + frame number.
Flower answered: an answer point (score >= threshold) within r + 2 px of its centre.
Answers on no box: rows >= threshold not used by the one-to-one box match (S3_view.match); split into on-flower
(within r+2 of a flower centre) and not-on-flower."""
import sys, os, json, numpy as np
os.environ.setdefault('OMP_NUM_THREADS', '1'); os.environ.setdefault('OPENBLAS_NUM_THREADS', '1'); os.environ.setdefault('MKL_NUM_THREADS', '1')
from scipy.ndimage import gaussian_filter
D = '/lab'
OUT = '/tmp/S3/flowers'; CACHE = OUT + '/cache'
sys.path.insert(0, D + '/work/r3/layout'); sys.path.insert(0, D + '/reviews')
import layout_tools as lt
from S3_view import match

FIDS = ['f%04d' % i for i in range(1, 218, 3)]
NS = [10, 30, 100, 300]
COLOURS = {'yellow': (235, 200, 40), 'white': (240, 240, 230)}
CONDS = [('control', 0)] + [(c, n) for c in COLOURS for n in NS]


def session(fid):
    k = int(fid[1:]); return 'morning' if k <= 75 else ('noon' if k <= 158 else 'afternoon')


def scale_class(at):
    return '<13' if at < 13 else ('13-22' if at < 22 else ('22-35' if at <= 35 else '>35'))


def load(fid):
    rgb = np.load(f'{D}/data/{fid}/rgb.npy'); lw = np.load(f'{D}/data/{fid}/lwir.npy')
    t = np.load(f'{D}/data/{fid}/frame_target.npz', allow_pickle=True)
    meta = json.load(open(f'{D}/data/{fid}/frame.json'))
    return rgb, lw, np.asarray(t['boxes']).reshape(-1, 4), [str(c) for c in t['classes']], meta


def box_dist(boxes, y, x):
    if len(boxes) == 0: return np.full(np.shape(y), np.inf)
    y = np.asarray(y, float)[..., None]; x = np.asarray(x, float)[..., None]
    dy = np.maximum(np.maximum(boxes[:, 0] - y, y - boxes[:, 2]), 0); dx = np.maximum(np.maximum(boxes[:, 1] - x, x - boxes[:, 3]), 0)
    return np.sqrt(dy * dy + dx * dx).min(-1)


def place(fid, n, boxes, at, r):
    rng = np.random.default_rng(1000 * n + int(fid[1:]))
    pts = []; tries = 0; maxtries = 20000 * n
    while len(pts) < n and tries < maxtries:
        m = 4096; tries += m
        cy = rng.uniform(2, 509, m); cx = rng.uniform(2, 637, m); jit = rng.uniform(0.8, 1.0, m)
        ok = box_dist(boxes, cy, cx) >= at
        for y, x, j in zip(cy[ok], cx[ok], jit[ok]):
            if len(pts) >= n: break
            if pts:
                P = np.asarray(pts)
                if (((P[:, 0] - y) ** 2 + (P[:, 1] - x) ** 2) < (3 * r) ** 2).any(): continue
            pts.append((y, x, j))
    return np.asarray(pts, float).reshape(-1, 3)


def implant(rgb, pts, r, colour):
    out = rgb.astype(float); H, W = rgb.shape[:2]; S = 8
    h = int(np.ceil(r + 4 * 0.7)) + 2
    off = (np.arange(S) + 0.5) / S
    for y, x, j in pts:
        y0, x0 = int(np.floor(y)) - h, int(np.floor(x)) - h; L = 2 * h + 1
        yy = y0 + (np.arange(L)[:, None] + off[None, :]).ravel(); xx = x0 + (np.arange(L)[:, None] + off[None, :]).ravel()
        cov = ((yy[:, None] - y) ** 2 + (xx[None, :] - x) ** 2 <= r * r).astype(float).reshape(L, S, L, S).mean((1, 3))
        a = np.clip(gaussian_filter(cov, 0.7, mode='constant'), 0, 1)
        ya, yb, xa, xb = max(y0, 0), min(y0 + L, H), max(x0, 0), min(x0 + L, W)
        a = a[ya - y0:yb - y0, xa - x0:xb - x0, None]
        c = np.asarray(colour, float) * j
        out[ya:yb, xa:xb] = (1 - a) * out[ya:yb, xa:xb] + a * c
    return np.clip(np.round(out), 0, 255).astype(np.uint8)


def condition_image(fid, cond, n):
    rgb, lw, boxes, cls, meta = load(fid)
    at = lt.frame_at_size(fid); r = max(1.0, (2 / 30) * at)
    if n == 0: return rgb, lw, boxes, cls, meta, np.zeros((0, 3)), r, at
    pts = place(fid, n, boxes, at, r)
    return implant(rgb, pts, r, COLOURS[cond]), lw, boxes, cls, meta, pts, r, at


_op = None
def job(args):
    global _op
    fid, cond, n = args
    fn = f'{CACHE}/{fid}_{cond}_{n}.npz'
    if os.path.exists(fn): return fn
    if _op is None:
        import importlib.util
        spec = importlib.util.spec_from_file_location('s3fl_operator', D + '/operators/final/operator.py')
        _op = importlib.util.module_from_spec(spec); spec.loader.exec_module(_op)
    rgb, lw, boxes, cls, meta, pts, r, at = condition_image(fid, cond, n)
    res = _op.run({'id': 'unit', 'images': {'rgb': rgb, 'lwir': lw}, 'meta': meta})
    np.savez(fn + '.tmp.npz', mines=np.asarray(res['mines'], float).reshape(-1, 3), threshold=float(res['threshold']), pts=pts, r=r, at=at)
    os.replace(fn + '.tmp.npz', fn); return fn


def run_all(nproc=4):
    os.makedirs(CACHE, exist_ok=True)
    from multiprocessing import Pool
    jobs = [(f, c, n) for (c, n) in CONDS for f in FIDS]
    with Pool(nproc) as p:
        for k, _ in enumerate(p.imap_unordered(job, jobs, chunksize=1)):
            if k % 50 == 0: print(k, '/', len(jobs), flush=True)
    # sanity: control vs organiser
    bad = 0
    for f in FIDS:
        c = np.load(f'{CACHE}/{f}_control_0.npz'); o = np.load(f'{D}/organiser_runs/round_3/outputs/{f}.npz', allow_pickle=True)
        a, b = c['mines'], np.asarray(o['mines'], float).reshape(-1, 3)
        if a.shape != b.shape or not np.allclose(a, b, atol=1e-6, rtol=0) or abs(float(c['threshold']) - float(o['threshold'])) > 1e-9:
            bad += 1; print('MISMATCH', f, a.shape, b.shape)
    print('control vs organiser: %d/%d frames identical to 1e-6' % (len(FIDS) - bad, len(FIDS)))


def evaluate(fid, cond, n):
    z = np.load(f'{CACHE}/{fid}_{cond}_{n}.npz')
    mines, thr, pts, r, at = z['mines'], float(z['threshold']), z['pts'].reshape(-1, 3), float(z['r']), float(z['at'])
    _, _, boxes, cls, _ = load(fid)
    found, m, used = match(boxes, mines, thr)
    isap = np.array([c.startswith('ap') for c in cls], bool)
    # flowers
    fl_ans = 0; fl_best = []
    if len(pts):
        dA = np.sqrt((m[:, None, 0] - pts[None, :, 0]) ** 2 + (m[:, None, 1] - pts[None, :, 1]) ** 2) if len(m) else np.zeros((0, len(pts)))
        fl_ans = int((dA <= r + 2).any(0).sum())
        dR = np.sqrt((mines[:, None, 0] - pts[None, :, 0]) ** 2 + (mines[:, None, 1] - pts[None, :, 1]) ** 2)
        S = np.where(dR <= r + 2, mines[:, 2:3], -np.inf)
        fl_best = S.max(0) if len(mines) else np.full(len(pts), -np.inf)
        onfl = (dA <= r + 2).any(1) if len(m) else np.zeros(0, bool)
    else:
        onfl = np.zeros(len(m), bool)
    unused = ~used
    # best returned row on small AP boxes
    ap_small = []
    for i, (y0, x0, y1, x1) in enumerate(boxes):
        if isap[i] and max(y1 - y0 + 1, x1 - x0 + 1) / 2 < 6:
            dy = np.maximum(np.maximum(y0 - mines[:, 0], mines[:, 0] - y1), 0); dx = np.maximum(np.maximum(x0 - mines[:, 1], mines[:, 1] - x1), 0)
            s = mines[np.sqrt(dy * dy + dx * dx) <= 2, 2]
            ap_small.append((s.max() if len(s) else -np.inf, bool(found[i])))
    row = dict(fid=fid, session=session(fid), at_size=round(at, 2), scale=scale_class(at), cond=cond, n_req=n, n_placed=len(pts), r=round(r, 3),
               fl_answered=fl_ans, n_AP=int(isap.sum()), AP_missed=int((isap & ~found).sum()), n_AT=int((~isap).sum()),
               AT_missed=int((~isap & ~found).sum()), FA_nonflower=int((unused & ~onfl).sum()), FA_onflower=int((unused & onfl).sum()),
               n_answers=len(m), empty=int(len(m) == 0), n_APsmall=len(ap_small), APsmall_missed=sum(1 for s, f in ap_small if not f))
    return row, np.asarray(fl_best, float), ap_small


def qtab(v):
    v = np.asarray(v, float)
    if len(v) == 0: return '| - | - | - | - | - | - | - | - |'
    q = np.quantile(np.where(np.isfinite(v), v, -1e9), [.5, .9, .99], method='inverted_cdf')
    f = lambda x: ('none' if x <= -1e8 else '%.2f' % x)
    return '| %d | %s | %s | %s | %.3f | %.3f | %.3f | %.3f |' % (len(v), f(q[0]), f(q[1]), f(q[2]), (v >= 0).mean(), (v >= -1).mean(), (v >= -2).mean(), (~np.isfinite(v)).mean())


def report():
    rows = []; fl = {}; aps = {}
    for c, n in CONDS:
        fl[(c, n)] = []; aps[(c, n)] = []
        for f in FIDS:
            row, b, a = evaluate(f, c, n); rows.append(row)
            fl[(c, n)] += [(row['session'], row['scale'], x) for x in b]; aps[(c, n)] += [(row['session'], row['scale'], s, fo) for s, fo in a]
    keys = list(rows[0].keys())
    with open(D + '/reviews/S3_flowers_frames.tsv', 'w') as fh:
        fh.write('\t'.join(keys) + '\n')
        for r in rows: fh.write('\t'.join(str(r[k]) for k in keys) + '\n')
    ctrl = {r['fid']: r for r in rows if r['cond'] == 'control'}
    out = []
    P = out.append
    def summ(sel):
        g = lambda k: sum(r[k] for r in sel)
        gc = lambda k: sum(ctrl[r['fid']][k] for r in sel)
        return g, gc
    splits = [('all', lambda r: True)] + [(s, (lambda s: lambda r: r['session'] == s)(s)) for s in ('morning', 'noon', 'afternoon')] + \
             [('AT ' + k, (lambda k: lambda r: r['scale'] == k)(k)) for k in ('<13', '13-22', '22-35', '>35')]
    P('## Control (n = 0) on the 73 frames\n')
    P('| split | frames | AP boxes | AP missed | AT boxes | AT missed | answers on no box | frames with no answer | small AP (half<6) | small AP missed |')
    P('|---|---|---|---|---|---|---|---|---|---|')
    for nm, fsel in splits:
        sel = [r for r in rows if r['cond'] == 'control' and fsel(r)]; g, _ = summ(sel)
        P('| %s | %d | %d | %d | %d | %d | %d | %d | %d | %d |' % (nm, len(sel), g('n_AP'), g('AP_missed'), g('n_AT'), g('AT_missed'), g('FA_nonflower'), g('empty'), g('n_APsmall'), g('APsmall_missed')))
    for nm, fsel in splits:
        P('\n## Split: %s\n' % nm)
        P('| condition | flowers placed (req) | flowers answered | share | AP missed (ctrl, diff) | AT missed (ctrl, diff) | FA not on flower (ctrl, diff) | small AP missed (ctrl, diff) | frames no answer (ctrl) |')
        P('|---|---|---|---|---|---|---|---|---|')
        for c, n in CONDS[1:]:
            sel = [r for r in rows if r['cond'] == c and r['n_req'] == n and fsel(r)]
            if not sel: continue
            g, gc = summ(sel)
            d = lambda k: '%d (%d, %+d)' % (g(k), gc(k), g(k) - gc(k))
            P('| %s %d | %d (%d) | %d | %.3f | %s | %s | %s | %s | %d (%d) |' % (c, n, g('n_placed'), g('n_req'), g('fl_answered'), g('fl_answered') / max(g('n_placed'), 1),
              d('AP_missed'), d('AT_missed'), d('FA_nonflower'), d('APsmall_missed'), g('empty'), gc('empty')))
    P('\n## Best returned row (log-odds) within r+2 px of each flower (all frames; "none" = no returned row there)\n')
    P('| condition | flowers | q50 | q90 | q99 | share >= 0 | share >= -1 | share >= -2 | share no row |'); P('|---|---|---|---|---|---|---|---|---|')
    for c, n in CONDS[1:]:
        P('| %s %d ' % (c, n) + qtab([x for _, _, x in fl[(c, n)]]))
    P('\n### by session / scale class (yellow 100 and white 100)\n')
    P('| condition | split | flowers | q50 | q90 | q99 | share >= 0 | share >= -1 | share >= -2 | share no row |'); P('|---|---|---|---|---|---|---|---|---|---|')
    for c in COLOURS:
        for nm in ('morning', 'noon', 'afternoon', '<13', '13-22', '22-35', '>35'):
            P('| %s 100 | %s ' % (c, nm) + qtab([x for s, k, x in fl[(c, 100)] if nm in (s, k)]))
    P('\n## Best returned row (log-odds) on boxed AP mines with half-size < 6 px\n')
    P('| condition | split | boxes | q50 | q90 | q99 | share >= 0 | share >= -1 | share >= -2 | share no row |'); P('|---|---|---|---|---|---|---|---|---|---|')
    for c, n in CONDS:
        for nm in (['all', 'morning', 'noon', 'afternoon', '<13', '13-22', '22-35', '>35'] if c == 'control' else ['all']):
            P('| %s %d | %s ' % (c, n, nm) + qtab([x for s, k, x, _ in aps[(c, n)] if nm == 'all' or nm in (s, k)]))
    txt = '\n'.join(out); print(txt)
    open(OUT + '/tables.md', 'w').write(txt)


def figure(fid=None):
    from PIL import Image, ImageDraw
    if fid is None:
        cand = [f for f in FIDS if session(f) == 'noon']
        fid = sorted(cand, key=lambda f: abs(lt.frame_at_size(f) - 26))[0]
    rgb, lw, boxes, cls, meta, pts, r, at = condition_image(fid, 'yellow', 100)
    z = np.load(f'{CACHE}/{fid}_yellow_100.npz'); found, m, used = match(boxes, z['mines'], float(z['threshold']))
    sc = 2; im = Image.fromarray(rgb).resize((640 * sc, 512 * sc), Image.NEAREST); d = ImageDraw.Draw(im)
    for (y0, x0, y1, x1), f in zip(boxes, found):
        d.rectangle([x0 * sc - 2, y0 * sc - 2, (x1 + 1) * sc + 1, (y1 + 1) * sc + 1], outline=(0, 255, 255) if f else (255, 128, 0))
    for (y, x, s), u in zip(m, used):
        onf = len(pts) and (np.hypot(pts[:, 0] - y, pts[:, 1] - x) <= r + 2).any()
        col = (0, 255, 0) if u else ((255, 0, 255) if onf else (255, 0, 0))
        cx, cy = (x + .5) * sc, (y + .5) * sc
        d.line([cx - 7, cy, cx + 7, cy], fill=col, width=2); d.line([cx, cy - 7, cx, cy + 7], fill=col, width=2)
    d.text((5, 5), '%s noon AT %.1f px r %.2f px, 100 yellow flowers; cross green=box found, magenta=flower answered, red=other; box cyan found / orange missed' % (fid, at, r), fill=(255, 255, 255))
    im.save(D + '/reviews/S3_flowers_example.png')
    # zoom crops for eye check
    crops = []
    for y, x, _ in pts[:8]:
        y0, x0 = int(y) - 12, int(x) - 12
        p = np.zeros((25, 25, 3), np.uint8); ya, yb, xa, xb = max(y0, 0), min(y0 + 25, 512), max(x0, 0), min(x0 + 25, 640)
        p[ya - y0:yb - y0, xa - x0:xb - x0] = rgb[ya:yb, xa:xb]; crops.append(np.kron(p, np.ones((8, 8, 1), np.uint8)))
    Image.fromarray(np.concatenate(crops, 1)).save(OUT + '/crops_%s.png' % fid)
    print(fid, 'at', at, 'r', r, 'placed', len(pts), 'answers', len(m))


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'run': run_all(int(a[1]) if len(a) > 1 else 4)
    elif a[0] == 'report': report()
    elif a[0] == 'figure': figure(a[1] if len(a) > 1 else None)
