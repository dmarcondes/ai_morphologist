"""Reviewer S, round 3: flowers, bounding variants (S3_flowers2).
Reuses reviews/S3_flowers_run.py (frames, placement/seeds/radii, implant, matching, evaluation, table code) by import.

Conditions (same 73 frames, same positions = seed 1000 n + frame number, same r = max(1, AT/15), n = 10 and 100):
  control 0          original frames, no flowers (must equal first run: 31 AP / 17 AT missed, 47 answers on no box)
  desat40 n          original frames, colour = Y + 0.4 (c - Y), c = (235,200,40), Y = .299R+.587G+.114B (4:2:0-like)
  desat20 n          same at 20 % chroma
  green 0            visible image recoloured towards green grass (lab transform 'vis_green' of work/r2/tests/testsets.py,
                     copied verbatim below: per-frame channel mean mu, channel permutation, mean shifted, contrast x0.9;
                     float, then round+clip to uint8), no flowers  -> control for green n
  green n            recoloured frame, THEN saturated yellow (235,200,40) flowers implanted
Colour jitter U[0.8,1] multiplies the colour exactly as in the first run.

usage: python reviews/S3_flowers2_run.py run [nproc]  |  report  |  clip
"""
import sys, os, json, numpy as np
os.environ.setdefault('OMP_NUM_THREADS', '1'); os.environ.setdefault('OPENBLAS_NUM_THREADS', '1'); os.environ.setdefault('MKL_NUM_THREADS', '1')
sys.dont_write_bytecode = True
D = '/lab'
sys.path.insert(0, D + '/reviews')
import S3_flowers_run as F1
from S3_flowers_run import FIDS, load, place, implant, match, session, scale_class, qtab, lt

OUT = '/tmp/S3/flowers2'; CACHE = OUT + '/cache'
YEL = np.array((235, 200, 40), float)
YL = 0.299 * YEL[0] + 0.587 * YEL[1] + 0.114 * YEL[2]
COLOURS = {'desat40': YL + 0.4 * (YEL - YL), 'desat20': YL + 0.2 * (YEL - YL), 'green': YEL}
NS = [10, 100]
CONDS = [('control', 0)] + [(c, n) for c in ('desat40', 'desat20') for n in NS] + [('green', 0)] + [('green', n) for n in NS]
CTRL = {'control': 'control', 'desat40': 'control', 'desat20': 'control', 'green': 'green'}


def vis_green_float(rgb):
    # verbatim from work/r2/tests/testsets.py visible('vis_green') (before round/clip)
    x = rgb.astype(np.float64)
    mu = x.reshape(-1, 3).mean(0); d = x - mu
    return np.stack([0.75 * mu[0] + 0.9 * d[..., 2], 1.05 * mu[1] + 0.9 * d[..., 0], 0.6 * mu[2] + 0.9 * d[..., 1]], -1)


def vis_green(rgb):
    return np.clip(np.round(vis_green_float(rgb)), 0, 255).astype(np.uint8)


def condition_image(fid, cond, n):
    rgb, lw, boxes, cls, meta = load(fid)
    at = lt.frame_at_size(fid); r = max(1.0, (2 / 30) * at)
    if cond == 'green': rgb = vis_green(rgb)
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
        spec = importlib.util.spec_from_file_location('s3fl2_operator', D + '/operators/final/operator.py')
        _op = importlib.util.module_from_spec(spec); spec.loader.exec_module(_op)
    rgb, lw, boxes, cls, meta, pts, r, at = condition_image(fid, cond, n)
    res = _op.run({'id': 'unit', 'images': {'rgb': rgb, 'lwir': lw}, 'meta': meta})
    np.savez(fn + '.tmp.npz', mines=np.asarray(res['mines'], float).reshape(-1, 3), threshold=float(res['threshold']), pts=pts, r=r, at=at)
    os.replace(fn + '.tmp.npz', fn); return fn


def run_all(nproc=6):
    os.makedirs(CACHE, exist_ok=True)
    from multiprocessing import Pool
    jobs = [(f, c, n) for (c, n) in CONDS for f in FIDS]
    with Pool(nproc) as p:
        for k, _ in enumerate(p.imap_unordered(job, jobs, chunksize=1)):
            if k % 50 == 0: print(k, '/', len(jobs), flush=True)
    bad = 0
    for f in FIDS:
        c = np.load(f'{CACHE}/{f}_control_0.npz'); o = np.load(f'{D}/organiser_runs/round_3/outputs/{f}.npz', allow_pickle=True)
        a, b = c['mines'], np.asarray(o['mines'], float).reshape(-1, 3)
        if a.shape != b.shape or not np.allclose(a, b, atol=1e-6, rtol=0) or abs(float(c['threshold']) - float(o['threshold'])) > 1e-9:
            bad += 1; print('MISMATCH', f)
    print('control vs organiser: %d/%d frames identical to 1e-6' % (len(FIDS) - bad, len(FIDS)))


def clipstats():
    npx = nch = lo = hi = 0; per = []
    for f in FIDS:
        y = np.round(vis_green_float(load(f)[0]))
        c = (y < 0) | (y > 255); npx += int(c.any(-1).sum()); nch += int(c.sum()); lo += int((y < 0).sum()); hi += int((y > 255).sum())
        per.append(c.any(-1).mean())
    tot = len(FIDS) * 512 * 640
    s = ('vis_green clipping over %d frames (%d px): pixels with >= 1 channel clipped %d (%.4f %%); channel values clipped %d '
         '(below 0: %d, above 255: %d); worst frame %.3f %% of pixels' % (len(FIDS), tot, npx, 100 * npx / tot, nch, lo, hi, 100 * max(per)))
    print(s); return s


def evaluate(fid, cond, n):
    # F1.evaluate reads F1.CACHE and F1.load; point the cache to ours (boxes/classes are not changed by recolouring)
    F1.CACHE = CACHE
    row, b, a = F1.evaluate(fid, cond, n)
    row['ctrl'] = CTRL[cond]
    return row, b, a


def report():
    rows = []; fl = {}; aps = {}
    for c, n in CONDS:
        fl[(c, n)] = []; aps[(c, n)] = []
        for f in FIDS:
            row, b, a = evaluate(f, c, n); rows.append(row)
            fl[(c, n)] += [(row['session'], row['scale'], x) for x in b]; aps[(c, n)] += [(row['session'], row['scale'], s, fo) for s, fo in a]
    keys = list(rows[0].keys())
    with open(D + '/reviews/S3_flowers2_frames.tsv', 'w') as fh:
        fh.write('\t'.join(keys) + '\n')
        for r in rows: fh.write('\t'.join(str(r[k]) for k in keys) + '\n')
    ctl = {(r['cond'], r['fid']): r for r in rows if r['n_req'] == 0}
    out = []; P = out.append
    P('Colours: desat40 = (%.2f, %.2f, %.2f) ~ (%d, %d, %d); desat20 = (%.2f, %.2f, %.2f) ~ (%d, %d, %d); Y = %.3f; green uses (235, 200, 40).\n' % (
        *COLOURS['desat40'], *np.round(COLOURS['desat40']), *COLOURS['desat20'], *np.round(COLOURS['desat20']), YL))
    splits = [('all', lambda r: True)] + [(s, (lambda s: lambda r: r['session'] == s)(s)) for s in ('morning', 'noon', 'afternoon')]
    P('## Controls on the 73 frames\n')
    P('| control | split | frames | AP boxes | AP missed | AT boxes | AT missed | answers on no box | frames with no answer | small AP (half<6) | small AP missed |')
    P('|---|---|---|---|---|---|---|---|---|---|---|')
    for cc in ('control', 'green'):
        for nm, fsel in splits:
            sel = [r for r in rows if r['cond'] == cc and r['n_req'] == 0 and fsel(r)]; g = lambda k: sum(r[k] for r in sel)
            P('| %s | %s | %d | %d | %d | %d | %d | %d | %d | %d | %d |' % (cc, nm, len(sel), g('n_AP'), g('AP_missed'), g('n_AT'), g('AT_missed'), g('FA_nonflower'), g('empty'), g('n_APsmall'), g('APsmall_missed')))
    for nm, fsel in splits:
        P('\n## Split: %s (diff vs own control: original frames for desat*, recoloured frames for green)\n' % nm)
        P('| condition | flowers placed (req) | flowers answered | share | AP missed (ctrl, diff) | AT missed (ctrl, diff) | FA not on flower (ctrl, diff) | small AP missed (ctrl, diff) | frames no answer (ctrl) |')
        P('|---|---|---|---|---|---|---|---|---|')
        for c, n in CONDS:
            if n == 0: continue
            sel = [r for r in rows if r['cond'] == c and r['n_req'] == n and fsel(r)]
            g = lambda k: sum(r[k] for r in sel); gc = lambda k: sum(ctl[(CTRL[c], r['fid'])][k] for r in sel)
            d = lambda k: '%d (%d, %+d)' % (g(k), gc(k), g(k) - gc(k))
            P('| %s %d | %d (%d) | %d | %.3f | %s | %s | %s | %s | %d (%d) |' % (c, n, g('n_placed'), g('n_req'), g('fl_answered'), g('fl_answered') / max(g('n_placed'), 1),
              d('AP_missed'), d('AT_missed'), d('FA_nonflower'), d('APsmall_missed'), g('empty'), gc('empty')))
    P('\n## Best returned row (log-odds) within r+2 px of each flower ("none" = no returned row there)\n')
    P('| condition | split | flowers | q50 | q90 | q99 | share >= 0 | share >= -1 | share >= -2 | share no row |'); P('|---|---|---|---|---|---|---|---|---|---|')
    for c, n in CONDS:
        if n == 0: continue
        for nm in ('all', 'morning', 'noon', 'afternoon'):
            P('| %s %d | %s ' % (c, n, nm) + qtab([x for s, k, x in fl[(c, n)] if nm == 'all' or nm == s]))
    P('\n## Best returned row (log-odds) on boxed AP mines with half-size < 6 px\n')
    P('| condition | split | boxes | q50 | q90 | q99 | share >= 0 | share >= -1 | share >= -2 | share no row |'); P('|---|---|---|---|---|---|---|---|---|---|')
    for c, n in CONDS:
        for nm in ('all', 'morning', 'noon', 'afternoon'):
            P('| %s %d | %s ' % (c, n, nm) + qtab([x for s, k, x, _ in aps[(c, n)] if nm == 'all' or nm == s]))
    P('\n## Share of flowers answered by frame-scale class (n = 10)\n')
    P('| condition | AT <13 | AT 13-22 | AT 22-35 | AT >35 |'); P('|---|---|---|---|---|')
    for c in ('desat40', 'desat20', 'green'):
        cells = []
        for k in ('<13', '13-22', '22-35', '>35'):
            sel = [r for r in rows if r['cond'] == c and r['n_req'] == 10 and r['scale'] == k]
            a, p = sum(r['fl_answered'] for r in sel), sum(r['n_placed'] for r in sel)
            cells.append('%d/%d = %.3f (%d fr)' % (a, p, a / max(p, 1), len(sel)))
        P('| %s 10 | %s |' % (c, ' | '.join(cells)))
    txt = '\n'.join(out); print(txt); open(OUT + '/tables.md', 'w').write(txt)


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'run': run_all(int(a[1]) if len(a) > 1 else 6)
    elif a[0] == 'report': report()
    elif a[0] == 'clip': clipstats()
