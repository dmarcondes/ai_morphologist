"""P3 ground-recolouring instrument: the ground takes the colour of the olive bodies, every body keeps its colour,
thermal image untouched. Runs the lab's final operator on four sets (baseline, all, half, ground).

usage (from anywhere; re-runnable, cached outputs are reused):
    python3 reviews/P3_ground.py prep          # masks, ground/olive colours, gains -> /tmp/P3ground/prep.pkl
    python3 reviews/P3_ground.py run [sets]    # operator on each set, 4 single-threaded processes,
                                               # outputs cached in /tmp/P3ground/<set>/fXXXX.npz
    python3 reviews/P3_ground.py report        # reviews/P3_results_ground.md + reviews/P3_ground_examples.png
    python3 reviews/P3_ground.py all           # the three in order
"""
import os
for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[_v] = '1'
import sys, json, time, pickle, importlib.util
import numpy as np
from scipy import ndimage

LAB = '/lab'
TMP = '/tmp/P3ground'
FRAMES = ['f%04d' % i for i in range(1, 218)]
SETS = ['baseline', 'all', 'half', 'ground']
OLIVE = ['noon:13', 'noon:7', 'noon:12', 'noon:3', 'afternoon:5', 'afternoon:14', 'afternoon:12', 'afternoon:2',
         'morning:8', 'morning:11', 'morning:18']
SESS = ['morning', 'noon', 'afternoon']
H, W = 512, 640
sys.path.insert(0, os.path.join(LAB, 'reviews'))
from P3_view import match  # noqa: E402


def sess_of(f):
    i = int(f[1:])
    return 'morning' if i <= 75 else ('noon' if i <= 158 else 'afternoon')


def load_layout():
    return pickle.load(open(f'{LAB}/work/r3/layout/layouts.pkl', 'rb'))


def load_frame(f):
    rgb = np.load(f'{LAB}/data/{f}/rgb.npy'); lw = np.load(f'{LAB}/data/{f}/lwir.npy')
    t = np.load(f'{LAB}/data/{f}/frame_target.npz', allow_pickle=True)
    meta = json.load(open(f'{LAB}/data/{f}/frame.json'))
    return rgb, lw, np.asarray(t['boxes']).reshape(-1, 4), [str(c) for c in t['classes']], meta


def discs(f, L, boxes):
    """list of (cy, cx, r) for the body mask."""
    out = []
    for b in boxes:
        h, w = b[2] - b[0] + 1, b[3] - b[1] + 1
        out.append(((b[0] + b[2]) / 2, (b[1] + b[3]) / 2, 0.55 * max(h, w)))
    fr = L['frames'][f]
    if fr['registered']:
        a, c = fr['G']; sc = float(fr['scale']); s = fr['sess']
        cand = {}
        for sid, v in L['sites'].items():
            if v['sess'] == s:
                rs = v['rel_size']
                cand[sid] = (v['map_xy'], 0.35 if (not np.isfinite(rs) or v.get('kind') == 'probable_unboxed') else rs)
        for sid, v in L['probable'].items():
            sl = L['sites'].get(sid, {}).get('sess', 'morning' if sid // 100 == 1 else None)
            if sl == s:
                cand[sid] = (v['map_xy'], 0.35)
        for sid, (mxy, rs) in cand.items():
            z = (complex(*mxy) - c) / a
            x, y = z.real, z.imag
            if not (0 <= x <= W - 1 and 0 <= y <= H - 1):
                continue
            if any(b[0] <= y <= b[2] and b[1] <= x <= b[3] for b in boxes):
                continue
            out.append((y, x, 0.6 * rs * sc))
    return out


YY, XX = np.mgrid[0:H, 0:W]


def disc_mask(dl):
    m = np.zeros((H, W), bool)
    for cy, cx, r in dl:
        m |= (YY - cy) ** 2 + (XX - cx) ** 2 <= r * r
    return m


def prep():
    L = load_layout()
    lab2sid = {v['label']: k for k, v in L['sites'].items()}
    olive_sids = {lab2sid[o] for o in OLIVE}
    P = {}
    for f in FRAMES:
        rgb, lw, boxes, cls, meta = load_frame(f)
        dl = discs(f, L, boxes)
        M = disc_mask(dl)
        g = np.median(rgb[~M].reshape(-1, 3).astype(float), axis=0)
        bs = L['frames'][f]['box_sites']
        om = np.zeros((H, W), bool)
        for i, b in enumerate(boxes):
            if bs[i] in olive_sids:
                h, w = b[2] - b[0] + 1, b[3] - b[1] + 1; r = 0.35 * max(h, w)
                om |= (YY - (b[0] + b[2]) / 2) ** 2 + (XX - (b[1] + b[3]) / 2) ** 2 <= r * r
        o = np.median(rgb[om].reshape(-1, 3).astype(float), axis=0) if om.any() else None
        P[f] = dict(discs=dl, g=g, o=o, n_olive_px=int(om.sum()), n_mask_px=int(M.sum()), n_discs=len(dl))
    for s in SESS:
        rat = [P[f]['o'] / P[f]['g'] for f in FRAMES if sess_of(f) == s and P[f]['o'] is not None]
        mr = np.mean(rat, axis=0)
        for f in FRAMES:
            if sess_of(f) == s:
                P[f]['o_from_session'] = P[f]['o'] is None
                if P[f]['o'] is None:
                    P[f]['o'] = mr * P[f]['g']
                P[f]['q'] = P[f]['o'] / P[f]['g']
    os.makedirs(TMP, exist_ok=True)
    pickle.dump(dict(P=P, olive_sids=olive_sids), open(f'{TMP}/prep.pkl', 'wb'))
    return P


def transform(rgb, P, f, kind):
    if kind == 'baseline':
        return rgb
    q = P[f]['q']
    if kind == 'half':
        q = q ** 0.5
    rec = np.clip(rgb.astype(float) * q[None, None, :], 0, 255)
    if kind == 'all':
        return np.round(rec).astype(np.uint8)
    Ms = ndimage.gaussian_filter(disc_mask(P[f]['discs']).astype(float), 1.0)[..., None]
    return np.round(Ms * rgb + (1 - Ms) * rec).clip(0, 255).astype(np.uint8)


_OP = None


def _operator():
    global _OP
    if _OP is None:
        # loaded by path (the operator's own convention: putting operators/final on sys.path would let its
        # operator.py shadow the standard-library module 'operator')
        if os.path.isdir(f'{LAB}/tools/library'):
            sys.path.append(f'{LAB}/tools/library')
        spec = importlib.util.spec_from_file_location('lab_final_operator', f'{LAB}/operators/final/operator.py')
        m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); _OP = m
    return _OP


def _job(args):
    kind, f = args
    out = f'{TMP}/{kind}/{f}.npz'
    if os.path.exists(out):
        return f, kind, None
    P = pickle.load(open(f'{TMP}/prep.pkl', 'rb'))['P']
    rgb, lw, boxes, cls, meta = load_frame(f)
    img = transform(rgb, P, f, kind)
    op = _operator()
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
            if i % 50 == 0:
                print(i, len(jobs), f, k, dt, '%.0fs' % (time.time() - t0), flush=True)
    print('run done %.0f s' % (time.time() - t0))


# ---------------------------------------------------------------- report
def load_out(kind, f):
    d = np.load(f'{TMP}/{kind}/{f}.npz')
    m = d['mines'].reshape(-1, 3); th = float(d['threshold'])
    return m, th, float(d['time'])


def best_in_box(m, b, tol=2):
    if not len(m):
        return np.nan
    ins = (m[:, 0] >= b[0] - tol) & (m[:, 0] <= b[2] + tol) & (m[:, 1] >= b[1] - tol) & (m[:, 1] <= b[3] + tol)
    return float(m[ins, 2].max()) if ins.any() else np.nan


def ring_diff(tau, cy, cx, size):
    r1, r2a, r2b = 0.4 * size, 0.8 * size, 1.3 * size
    R = int(np.ceil(r2b)) + 1
    y0, y1 = max(0, int(cy) - R), min(H, int(cy) + R + 1); x0, x1 = max(0, int(cx) - R), min(W, int(cx) + R + 1)
    yy, xx = YY[y0:y1, x0:x1], XX[y0:y1, x0:x1]; d2 = (yy - cy) ** 2 + (xx - cx) ** 2
    t = tau[y0:y1, x0:x1]
    dk = d2 <= r1 * r1; an = (d2 >= r2a * r2a) & (d2 <= r2b * r2b)
    if dk.sum() == 0 or an.sum() == 0:
        return np.nan
    return t[dk].mean() - t[an].mean()


def thermal_contrast(lw, b, size, M, rng):
    tau = lw.astype(float).sum(2)
    cy, cx = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
    best = 0.0
    for dy in range(-6, 7):
        for dx in range(-6, 7):
            v = ring_diff(tau, cy + dy, cx + dx, size)
            if np.isfinite(v) and abs(v) > abs(best):
                best = v
    # null: 500 random places whose outer disc (1.3 size) does not overlap M
    Rr = 1.3 * size
    Md = ndimage.distance_transform_edt(~M)
    ok = np.argwhere(Md > Rr)
    vals = []
    if len(ok):
        idx = rng.choice(len(ok), size=min(500, len(ok)), replace=len(ok) < 500)
        for y, x in ok[idx]:
            v = ring_diff(tau, float(y), float(x), size)
            if np.isfinite(v):
                vals.append(v)
    sd = np.std(vals) if len(vals) > 10 else np.nan
    return abs(best) / sd if sd > 0 else np.nan


def q3(a):
    a = np.asarray([x for x in a if np.isfinite(x)])
    if not len(a):
        return 'n=0'
    p = np.percentile(a, [25, 50, 75])
    return 'n=%d: %.2f / %.2f / %.2f' % (len(a), *p)


def panels(P, L, fl, out):
    from PIL import Image, ImageDraw
    rows = []
    for f in fl:
        rgb, lw, boxes, cls, meta = load_frame(f)
        ims = []
        for img in (rgb, transform(rgb, P, f, 'ground')):
            im = Image.fromarray(img); d = ImageDraw.Draw(im)
            for i, b in enumerate(boxes):
                col = (0, 255, 255) if cls[i].startswith('at') else (255, 255, 0)
                d.rectangle([b[1] - 1, b[0] - 1, b[3] + 1, b[2] + 1], outline=col)
            d.text((5, 5), f'{f} {sess_of(f)}', fill=(255, 255, 255))
            ims.append(im)
        R = Image.new('RGB', (2 * W + 6, H), (255, 255, 255)); R.paste(ims[0], (0, 0)); R.paste(ims[1], (W + 6, 0))
        rows.append(R)
    big = Image.new('RGB', (2 * W + 6, len(rows) * (H + 6)), (255, 255, 255))
    for i, R in enumerate(rows):
        big.paste(R, (0, i * (H + 6)))
    big.save(out)


def report():
    T0 = time.time()
    L = load_layout()
    PP = pickle.load(open(f'{TMP}/prep.pkl', 'rb')); P = PP['P']; olive_sids = PP['olive_sids']
    sites = L['sites']
    lines = ['# P3 ground recolouring: the ground takes the olive bodies\' colour (thermal untouched)', '',
             'Script: `reviews/P3_ground.py` (prep / run / report). Outputs cached in `/tmp/P3ground/<set>/`.', '']
    # gains
    lines += ['## Gains q = o/g (session medians, R/G/B)', '', '| session | frames | with olive box | median g | median o | median q |', '|---|---|---|---|---|---|']
    for s in SESS:
        fs = [f for f in FRAMES if sess_of(f) == s]
        g = np.median([P[f]['g'] for f in fs], 0); o = np.median([P[f]['o'] for f in fs], 0); q = np.median([P[f]['q'] for f in fs], 0)
        nob = sum(not P[f]['o_from_session'] for f in fs)
        lines.append(f'| {s} | {len(fs)} | {nob} | ' + ' '.join('%.0f' % v for v in g) + ' | ' + ' '.join('%.0f' % v for v in o) + ' | ' + ' '.join('%.3f' % v for v in q) + ' |')
    lines.append('')
    # match everything
    R = {}  # (kind,f) -> dict
    for k in SETS:
        for f in FRAMES:
            rgb_, lw_, boxes, cls, meta = None, None, None, None, None
            t = np.load(f'{LAB}/data/{f}/frame_target.npz', allow_pickle=True)
            boxes = np.asarray(t['boxes']).reshape(-1, 4); cls = [str(c) for c in t['classes']]
            m, th, dt = load_out(k, f)
            a = m[m[:, 2] >= th] if len(m) else m
            found, used = match(boxes, a)
            R[k, f] = dict(m=m, a=a, found=found >= 0, n_false=int((used < 0).sum()), n_ans=len(a), cls=cls, boxes=boxes, time=dt)
    # baseline vs organiser
    org = [0, 0, 0]; bas = [0, 0, 0]; nd = 0
    for f in FRAMES:
        o = np.load(f'{LAB}/organiser_runs/round_3/outputs/{f}.npz'); m = o['mines'].reshape(-1, 3); th = float(o['threshold'])
        a = m[m[:, 2] >= th] if len(m) else m
        r = R['baseline', f]; fo, uo = match(r['boxes'], a)
        ap = np.array([c.startswith('ap') for c in r['cls']], bool)
        org[0] += int(((fo < 0) & ap).sum()); org[1] += int(((fo < 0) & ~ap).sum()); org[2] += int((uo < 0).sum())
        bas[0] += int((~r['found'] & ap).sum()); bas[1] += int((~r['found'] & ~ap).sum()); bas[2] += r['n_false']
        if len(a) != len(r['a']) or (len(a) and not np.allclose(a, r['a'])):
            nd += 1
    lines += ['## Baseline reproduction', '', f'organiser outputs re-matched: AP missed {org[0]} / AT missed {org[1]} / no box {org[2]};'
              f' our baseline run: {bas[0]} / {bas[1]} / {bas[2]}; frames whose answers differ from the organiser\'s: {nd}.', '']
    # a
    lines += ['## a. Errors per set (AP missed / AT missed / answers on no box; frames with no answer)', '',
              '| set | morning | noon | afternoon | pooled | no-answer frames |', '|---|---|---|---|---|---|']
    for k in SETS:
        cells = []; tot = [0, 0, 0, 0]
        for s in SESS + ['pooled']:
            e = [0, 0, 0]
            for f in FRAMES:
                if s != 'pooled' and sess_of(f) != s:
                    continue
                r = R[k, f]; ap = np.array([c.startswith('ap') for c in r['cls']], bool)
                e[0] += int((~r['found'] & ap).sum()); e[1] += int((~r['found'] & ~ap).sum()); e[2] += r['n_false']
            cells.append('%d / %d / %d' % tuple(e))
        n0 = sum(R[k, f]['n_ans'] == 0 for f in FRAMES)
        na = sum(R[k, f]['n_ans'] for f in FRAMES)
        lines.append(f'| {k} | ' + ' | '.join(cells) + f' | {n0} (answers {na}) |')
    nb = sum(len(R['baseline', f]['boxes']) for f in FRAMES)
    nap = sum(sum(c.startswith('ap') for c in R['baseline', f]['cls']) for f in FRAMES)
    lines += ['', f'Totals: {nap} AP boxes, {nb - nap} AT boxes.', '']
    # b per site
    per = {}
    for f in FRAMES:
        bs = L['frames'][f]['box_sites']
        for i, sid in enumerate(bs):
            sid = int(sid)
            d = per.setdefault(sid, dict(n=0, **{k: 0 for k in SETS}))
            d['n'] += 1
            for k in SETS:
                d[k] += int(R[k, f]['found'][i])
    lines += ['## b. Boxes found per physical site', '', '| site | class | rel_size | olive ref | n boxes | baseline | all | half | ground |', '|---|---|---|---|---|---|---|---|---|']
    order = sorted(per, key=lambda s: (s < 0, s))
    for sid in order:
        d = per[sid]
        if sid < 0:
            lab, cl, rs, ol = '(no site, -1)', '-', '-', ''
        else:
            v = sites[sid]; lab, cl, rs, ol = v['label'], v['cls'], '%.2f' % v['rel_size'], 'yes' if sid in olive_sids else ''
        lines.append(f'| {lab} | {cl} | {rs} | {ol} | {d["n"]} | ' + ' | '.join(str(d[k]) for k in SETS) + ' |')
    lines += ['', 'Totals per session (found / n boxes):', '', '| session | group | n boxes | baseline | all | half | ground |', '|---|---|---|---|---|---|---|']
    for s in SESS + ['pooled']:
        for gname in ('olive reference', 'other AT', 'other AP'):
            n = 0; c = {k: 0 for k in SETS}
            for sid, d in per.items():
                if sid < 0 or (s != 'pooled' and sites[sid]['sess'] != s):
                    continue
                isol = sid in olive_sids; cl = sites[sid]['cls']
                g = 'olive reference' if isol else ('other AT' if cl.startswith('at') else ('other AP' if cl.startswith('ap') else None))
                if g != gname:
                    continue
                n += d['n']
                for k in SETS:
                    c[k] += d[k]
            lines.append(f'| {s} | {gname} | {n} | ' + ' | '.join('%d (%.0f%%)' % (c[k], 100 * c[k] / max(n, 1)) for k in SETS) + ' |')
    lines.append('')
    # c, d
    rng = np.random.default_rng(0)
    cont = {s: {'kept': [], 'lost': []} for s in SESS}
    score = {s: {'baseline': [], 'ground': []} for s in SESS}
    nnone = {s: {'baseline': 0, 'ground': 0} for s in SESS}
    nol = {s: 0 for s in SESS}
    for f in FRAMES:
        bs = L['frames'][f]['box_sites']; s = sess_of(f)
        idx = [i for i, sid in enumerate(bs) if int(sid) in olive_sids]
        if not idx:
            continue
        rb, rg = R['baseline', f], R['ground', f]
        lw = None; M = None
        for i in idx:
            b = rb['boxes'][i]; nol[s] += 1
            for k, r in (('baseline', rb), ('ground', rg)):
                v = best_in_box(r['m'], b)
                if np.isfinite(v):
                    score[s][k].append(v)
                else:
                    nnone[s][k] += 1
            if rb['found'][i]:
                if lw is None:
                    lw = np.load(f'{LAB}/data/{f}/lwir.npy'); M = disc_mask(P[f]['discs'])
                size = float(L['frames'][f]['size'][i])
                cval = thermal_contrast(lw, b, size, M, rng)
                cont[s]['lost' if not rg['found'][i] else 'kept'].append(cval)
    lines += ['## c. Thermal contrast of olive-reference boxes found in baseline: kept vs lost in "ground"', '',
              'contrast = |disc(0.4 size) - annulus(0.8..1.3 size)| of tau = sum of lwir channels, at the best integer offset within 6 px,'
              ' / sd of the same difference at 500 random places whose 1.3-size disc does not overlap M (size = the layout\'s box size,'
              ' sqrt of box height x width). Quartiles Q1 / median / Q3.', '',
              '| session | kept | lost | lost with contrast >= 3 | lost with contrast >= 2 |', '|---|---|---|---|---|']
    allk, alll = [], []
    for s in SESS:
        lo = np.array(cont[s]['lost']); allk += cont[s]['kept']; alll += cont[s]['lost']
        lines.append(f'| {s} | {q3(cont[s]["kept"])} | {q3(lo)} | {int((lo >= 3).sum())} | {int((lo >= 2).sum())} |')
    lo = np.array(alll)
    lines.append(f'| pooled | {q3(allk)} | {q3(lo)} | {int((lo >= 3).sum())} | {int((lo >= 2).sum())} |')
    lines += ['', '## d. Best in-box object score (log-odds; all objects returned, box enlarged by 2 px) for olive-reference boxes', '',
              '| session | olive boxes | median baseline | median ground | boxes with no object baseline / ground |', '|---|---|---|---|---|']
    for s in SESS:
        lines.append(f'| {s} | {nol[s]} | %.2f | %.2f | {nnone[s]["baseline"]} / {nnone[s]["ground"]} |' % (
            np.median(score[s]['baseline']) if score[s]['baseline'] else np.nan, np.median(score[s]['ground']) if score[s]['ground'] else np.nan))
    lines.append('')
    # e
    lines += ['## e. Run time and deviations', '']
    for k in SETS:
        ts = [R[k, f]['time'] for f in FRAMES]
        lines.append(f'- {k}: operator time per frame median %.2f s, max %.2f s, total %.0f s (4 processes in parallel).' % (np.median(ts), np.max(ts), np.sum(ts)))
    lines.append(f'- report stage {time.time() - T0:.0f} s.')
    lines += ['- The operator is imported by file path with importlib (not by putting `operators/final` on sys.path): its file is called'
              ' `operator.py` and would shadow the standard-library `operator` module; the operator itself loads `model.py` by path.'
              ' `tools/library` is appended to sys.path (the model does not use it).',
              '- Probable sites 190/191 also appear in `L[\'sites\']` (kind probable_unboxed, rel_size nan); each is used once, radius 0.6*0.35*scale.',
              '- Mask discs for sites are only added in registered frames; frames that are not registered get box discs only.',
              '- Olive colour o uses the union of the 0.35*max(h,w) discs of all olive-site boxes of the frame (one median).',
              '- "Best in-box object" uses all objects the operator returns (also below threshold); boxes with none are counted separately.',
              '- Contrast null places must lie at distance > 1.3*size from M (so the whole annulus avoids M); seed 0.', '']
    open(f'{LAB}/reviews/P3_results_ground.md', 'w').write('\n'.join(lines))
    panels(P, L, ['f0020', 'f0057', 'f0106', 'f0118', 'f0175', 'f0202'], f'{LAB}/reviews/P3_ground_examples.png')
    print('\n'.join(lines))


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if cmd in ('prep', 'all'):
        prep()
    if cmd in ('run', 'all'):
        run(sys.argv[2:] if cmd == 'run' and len(sys.argv) > 2 else SETS)
    if cmd in ('report', 'all'):
        report()
