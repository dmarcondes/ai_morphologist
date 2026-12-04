"""P3r ground control: is any disc of ORIGINAL colour left on the recoloured ground answered by the operator?
Morning frames f0001-f0075 only.  Reuses reviews/P3_ground.py (discs, mask, gains q, operator loading, match).

Sets (thermal untouched in all):
  half+empty    gains q**0.5 on the ground, mask = P3 body mask + up to 6 empty discs (radius r0) of original colour
  ground+empty  gains q, same enlarged mask
  ground+tight  gains q, no empty discs, box discs radius 0.40*max(h,w), unboxed-site discs radius * 0.40/0.55
r0 = median radius of the frame's box discs (0.55*max(h,w)); empty centres: >= r_i + 3*r0 from every mask disc,
>= 1.5*r0 from the border, >= 3*r0 from each other; random greedy choice over the admissible pixels, seed = frame number.

usage (needs /tmp/P3ground/prep.pkl from `python3 reviews/P3_ground.py prep`; recreated here if missing):
    python3 reviews/P3r_ground_control.py prep     # empty places -> /tmp/P3rground/places.pkl
    python3 reviews/P3r_ground_control.py run      # operator, 4 single-threaded processes, cached /tmp/P3rground/<set>/
    python3 reviews/P3r_ground_control.py report   # reviews/P3r_results_ground_control.md
    python3 reviews/P3r_ground_control.py all
Cached outputs are reused; delete /tmp/P3rground to recompute.
"""
import os
for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[_v] = '1'
import sys, time, pickle, importlib.util
import numpy as np
from scipy import ndimage

LAB = '/lab'
sys.path.insert(0, os.path.join(LAB, 'reviews'))
spec = importlib.util.spec_from_file_location('P3_ground', f'{LAB}/reviews/P3_ground.py')
G = importlib.util.module_from_spec(spec); spec.loader.exec_module(G)
from P3_view import match  # noqa: E402

TMP = '/tmp/P3rground'
FRAMES = ['f%04d' % i for i in range(1, 76)]
SETS = ['half+empty', 'ground+empty', 'ground+tight']
H, W, YY, XX = G.H, G.W, G.YY, G.XX
DOME = 'morning:10'
NMAX = 6


def load_P():
    if not os.path.exists(f'{G.TMP}/prep.pkl'):
        G.prep()
    return pickle.load(open(f'{G.TMP}/prep.pkl', 'rb'))['P']


def choose_places(f, P):
    boxes = G.load_frame(f)[2]
    dl = P[f]['discs']; nb = len(boxes)
    r0 = float(np.median([d[2] for d in dl[:nb]]))
    ok = np.ones((H, W), bool)
    b = 1.5 * r0
    ok &= (YY >= b) & (YY <= H - 1 - b) & (XX >= b) & (XX <= W - 1 - b)
    for cy, cx, r in dl:
        ok &= (YY - cy) ** 2 + (XX - cx) ** 2 >= (r + 3 * r0) ** 2
    rng = np.random.default_rng(int(f[1:]))
    pl = []
    cand = np.argwhere(ok)
    while len(pl) < NMAX and len(cand):
        y, x = cand[rng.integers(len(cand))]
        pl.append((float(y), float(x), r0))
        keep = (cand[:, 0] - y) ** 2 + (cand[:, 1] - x) ** 2 >= (3 * r0) ** 2
        cand = cand[keep]
    return dict(r0=r0, places=pl, nb=nb, n_admissible=int(ok.sum()))


def prep():
    P = load_P()
    E = {f: choose_places(f, P) for f in FRAMES}
    os.makedirs(TMP, exist_ok=True)
    pickle.dump(E, open(f'{TMP}/places.pkl', 'wb'))
    return E


def mask_discs(f, P, E, kind):
    dl = P[f]['discs']; nb = E[f]['nb']
    if kind.endswith('+empty'):
        return list(dl) + list(E[f]['places'])
    if kind == 'ground+tight':
        out = []
        boxes = G.load_frame(f)[2]
        for i, (cy, cx, r) in enumerate(dl):
            if i < nb:
                bb = boxes[i]; out.append((cy, cx, 0.40 * max(bb[2] - bb[0] + 1, bb[3] - bb[1] + 1)))
            else:
                out.append((cy, cx, r * 0.40 / 0.55))
        return out
    raise ValueError(kind)


def transform(rgb, P, E, f, kind):
    q = P[f]['q'] ** (0.5 if kind.startswith('half') else 1.0)
    rec = np.clip(rgb.astype(float) * q[None, None, :], 0, 255)
    Ms = ndimage.gaussian_filter(G.disc_mask(mask_discs(f, P, E, kind)).astype(float), 1.0)[..., None]
    return np.round(Ms * rgb + (1 - Ms) * rec).clip(0, 255).astype(np.uint8)


def _job(args):
    kind, f = args
    out = f'{TMP}/{kind}/{f}.npz'
    if os.path.exists(out):
        return f, kind, None
    P = load_P(); E = pickle.load(open(f'{TMP}/places.pkl', 'rb'))
    rgb, lw, boxes, cls, meta = G.load_frame(f)
    img = transform(rgb, P, E, f, kind)
    op = G._operator()
    t0 = time.time()
    r = op.run({'id': 'unit', 'images': {'rgb': img, 'lwir': lw.copy()}, 'meta': meta})
    dt = time.time() - t0
    np.savez(out + '.tmp.npz', mines=np.asarray(r['mines'], float).reshape(-1, 3), threshold=float(r['threshold']), time=dt)
    os.replace(out + '.tmp.npz', out)
    return f, kind, dt


def run(sets):
    import multiprocessing as mp
    for s in sets:
        os.makedirs(f'{TMP}/{s}', exist_ok=True)
    jobs = [(s, f) for s in sets for f in FRAMES]
    t0 = time.time()
    with mp.get_context('spawn').Pool(4) as pool:
        for i, (f, k, dt) in enumerate(pool.imap_unordered(_job, jobs)):
            if i % 25 == 0:
                print(i, len(jobs), f, k, dt, '%.0fs' % (time.time() - t0), flush=True)
    print('run done %.0f s' % (time.time() - t0))


# ---------------------------------------------------------------- report
def load_out(kind, f):
    if kind == 'untouched':
        d = np.load(f'{LAB}/organiser_runs/round_3/outputs/{f}.npz')
    elif kind in ('half', 'ground'):
        d = np.load(f'{G.TMP}/{kind}/{f}.npz')
    else:
        d = np.load(f'{TMP}/{kind}/{f}.npz')
    return d['mines'].reshape(-1, 3), float(d['threshold'])


def best_near(m, cy, cx, r):
    if not len(m):
        return np.nan
    ins = (m[:, 0] - cy) ** 2 + (m[:, 1] - cx) ** 2 <= r * r
    return float(m[ins, 2].max()) if ins.any() else np.nan


def q3(a):
    a = np.asarray(a, float); n = len(a); fin = a[np.isfinite(a)]
    if not len(fin):
        return f'n={n}, none'
    p = np.percentile(fin, [25, 50, 75])
    return 'n=%d (%d with object): %.2f / %.2f / %.2f' % (n, len(fin), *p)


def frac(hit):
    return '%d / %d (%.0f%%)' % (sum(hit), len(hit), 100 * np.mean(hit) if hit else np.nan)


def report():
    T0 = time.time()
    P = load_P(); E = pickle.load(open(f'{TMP}/places.pkl', 'rb')); L = G.load_layout()
    lab = {k: v['label'] for k, v in L['sites'].items()}
    TG = {}
    for f in FRAMES:
        t = np.load(f'{LAB}/data/{f}/frame_target.npz', allow_pickle=True)
        TG[f] = (np.asarray(t['boxes']).reshape(-1, 4), [str(c) for c in t['classes']])
    KINDS = ['untouched', 'half', 'half+empty', 'ground', 'ground+empty', 'ground+tight']
    S = {}
    for k in KINDS:
        d = dict(empty_hit=[], empty_best=[], dome_hit=[], dome_best=[], at_hit=[], at_best=[], ub_hit=[], ub_best=[],
                 ap_miss=0, at_miss=0, nobox=0, nb_empty=0, nb_ub=0, nb_else=0, n_ans=0)
        for f in FRAMES:
            m, th = load_out(k, f)
            a = m[m[:, 2] >= th] if len(m) else m
            d['n_ans'] += len(a)
            boxes, cls = TG[f]
            found, used = match(boxes, a)
            bs = L['frames'][f]['box_sites']
            for i, b in enumerate(boxes):
                ap = cls[i].startswith('ap')
                if found[i] < 0:
                    d['ap_miss' if ap else 'at_miss'] += 1
                if lab.get(int(bs[i])) == DOME:
                    d['dome_hit'].append(found[i] >= 0); d['dome_best'].append(G.best_in_box(m, b))
                elif not ap:
                    d['at_hit'].append(found[i] >= 0); d['at_best'].append(G.best_in_box(m, b))
            for cy, cx, r in E[f]['places']:
                d['empty_hit'].append(bool(np.isfinite(best_near(a, cy, cx, r))))
                d['empty_best'].append(best_near(m, cy, cx, r))
            ub = P[f]['discs'][E[f]['nb']:]
            for cy, cx, r in ub:
                d['ub_hit'].append(bool(np.isfinite(best_near(a, cy, cx, r))))
                d['ub_best'].append(best_near(m, cy, cx, r))
            for j in np.where(used < 0)[0]:
                y, x = a[j, :2]; d['nobox'] += 1
                if any((y - cy) ** 2 + (x - cx) ** 2 <= r * r for cy, cx, r in E[f]['places']):
                    d['nb_empty'] += 1
                elif any((y - cy) ** 2 + (x - cx) ** 2 <= r * r for cy, cx, r in ub):
                    d['nb_ub'] += 1
                else:
                    d['nb_else'] += 1
        S[k] = d
    npl = [len(E[f]['places']) for f in FRAMES]
    r0s = [E[f]['r0'] for f in FRAMES]
    Ln = ['# P3r ground control: empty discs of original colour on the recoloured ground (morning f0001-f0075)', '',
          'Script: `reviews/P3r_ground_control.py` (prep / run / report); reuses `reviews/P3_ground.py` (discs, mask M, gains q,'
          ' operator loaded by path) and `reviews/P3_view.py: match`. New outputs cached in `/tmp/P3rground/<set>/`;'
          ' "half" and "ground" columns are the earlier cached runs in `/tmp/P3ground/` (no empty discs; shown for reference);'
          ' "untouched" = organiser outputs `organiser_runs/round_3/outputs/`.', '',
          '## What was measured', '',
          '- r0 = median of the frame\'s box-disc radii 0.55*max(h,w). Empty places: up to 6 per frame, centres at distance'
          ' >= r_i + 3*r0 from every mask disc (boxes and unboxed sites, radius r_i), >= 1.5*r0 from the border, >= 3*r0 from each other;'
          ' chosen by random greedy draw among admissible pixels, seed = frame number. In "+empty" sets a disc of radius r0'
          ' at each place keeps its original colour (same soft edge: mask blurred with sigma 1 px); the rest of the ground is'
          ' recoloured with q**0.5 (half) or q (ground). The same places are scored in every set, including those in which they were recoloured.',
          f'- Empty places: {sum(npl)} in {len(FRAMES)} frames (per frame: ' + ', '.join(f'{n}: {npl.count(n)}' for n in range(NMAX + 1) if npl.count(n)) +
          f' frames); r0 median {np.median(r0s):.1f} px (range {min(r0s):.1f}-{max(r0s):.1f}).',
          '- "answered" = an answer (score >= threshold) within r0 of the centre (empty places) / within the disc radius'
          ' (unboxed-site discs) / matched to the box by `match` (box + 2 px, greedy by score) for boxes.',
          '- "best score" = highest score of ANY returned object (also below threshold) within the same region'
          ' (boxes: box + 2 px). Places with no object are counted in n but excluded from the quartiles (Q1 / median / Q3).',
          '- "other AT" = all morning AT boxes except morning:10 (including boxes with no site, -1). Unboxed-site discs ='
          ' the discs P3_ground.py adds for layout sites in view without a box (registered frames only), radius 0.6*rel_size*scale.', '',
          '## 1. Share answered', '',
          '| set | empty discs | morning:10 boxes | other morning AT boxes | unboxed-site discs |', '|---|---|---|---|---|']
    for k in KINDS:
        d = S[k]
        Ln.append(f'| {k} | {frac(d["empty_hit"])} | {frac(d["dome_hit"])} | {frac(d["at_hit"])} | {frac(d["ub_hit"])} |')
    Ln += ['', '## 2. Best score of any returned object (log-odds), Q1 / median / Q3', '',
           '| set | empty discs | morning:10 boxes | other morning AT boxes | unboxed-site discs |', '|---|---|---|---|---|']
    for k in KINDS:
        d = S[k]
        Ln.append(f'| {k} | {q3(d["empty_best"])} | {q3(d["dome_best"])} | {q3(d["at_best"])} | {q3(d["ub_best"])} |')
    Ln += ['', '## 3. Morning errors (AP missed / AT missed / answers on no box), and where the no-box answers lie', '',
           '| set | AP missed / AT missed / no box | no box: in empty disc / in unboxed-site disc / elsewhere | answers |', '|---|---|---|---|']
    for k in KINDS:
        d = S[k]
        Ln.append(f'| {k} | {d["ap_miss"]} / {d["at_miss"]} / {d["nobox"]} | {d["nb_empty"]} / {d["nb_ub"]} / {d["nb_else"]} | {d["n_ans"]} |')
    Ln += ['', 'For "untouched", "half", "ground" and "ground+tight" the empty discs are not discs of original colour in the image'
           ' (they are recoloured like the rest of the ground, or untouched like everything); the column counts answers at the same places.', '',
           '## Deviations / notes', '',
           '- Empty discs are added to the mask only; the gains q are the P3 ones (computed from the original mask M), not recomputed.',
           '- "ground+tight": box discs 0.40*max(h,w) around the box centre; unboxed-site discs x 0.40/0.55. For non-round or'
           ' off-centre bodies the kept disc may still include some ground or miss part of the body.',
           '- Frames with fewer than 6 admissible places would get fewer (see counts above); no morning frame has 0 box discs.',
           '- In "ground+tight" the edge of the kept disc lies inside the body, so a colour step remains there (body part recoloured'
           ' outside the disc); the set removes the ring of original ground, not every colour discontinuity.',
           '- Box counts for morning:10 reproduce the earlier P3 numbers: untouched %d/50, half %d/50, ground %d/50.'
           % tuple(sum(S[k]['dome_hit']) for k in ('untouched', 'half', 'ground')),
           '- Answers on no box inside both an empty disc and an unboxed-site disc are counted as empty-disc (empty places are >= 3*r0'
           ' clear of every disc, so this cannot happen).',
           f'- report stage {time.time() - T0:.0f} s.']
    tt = []
    for k in SETS:
        tt.append(f'{k} {sum(float(np.load(f"{TMP}/{k}/{f}.npz")["time"]) for f in FRAMES):.0f} s')
    Ln.append('- operator time summed over frames: ' + ', '.join(tt) + ' (4 processes in parallel).')
    open(f'{LAB}/reviews/P3r_results_ground_control.md', 'w').write('\n'.join(Ln) + '\n')
    print('\n'.join(Ln))


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if cmd in ('prep', 'all'):
        prep()
    if cmd in ('run', 'all'):
        run(sys.argv[2:] if cmd == 'run' and len(sys.argv) > 2 else SETS)
    if cmd in ('report', 'all'):
        report()
