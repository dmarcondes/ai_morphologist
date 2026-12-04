"""Round-3 instrument runner (implants, partial cover, camera rendering), on the sets of instruments.py.

usage: python3 work/r3/tests/run_instruments.py OPDIR NAME SET [SET ...] [--nproc N] [--every K]
       python3 work/r3/tests/run_instruments.py OPDIR NAME --tables          (rebuild the tables only)
  SET may be a set name or a family: implants, implants_th, implants_vis, cover, cam.
  --every K: frames f0001, f0001+K, ... (K = 3 -> 73 frames).

Outputs (lab root relative):
  work/r3/runs/NAME/<set>.npz          one array per frame id (rows y, x, score; all rows) + '<fid>_thr' (r2 format)
  work/r3/runs/NAME/<set>_frames.tsv   per frame: counts, seconds, fitted context, implants found
  work/r3/runs/NAME/<set>_info.pkl     per frame info (implants, s, fitted parameters)
  work/r3/tables/instr_NAME_{implants,cover,cam}.{tsv,md}   rebuilt from every run present after each set completes

Running the operator: if OPDIR/model.py has detect(rgb, lwir, P, return_all=True) it is loaded BY PATH (importlib;
OPDIR is never put on sys.path) and called once per frame; the answer rows are built exactly as
operators/final/operator.py run() builds them (rows[:, :3], finite rows, first 5000; threshold PARAMS['threshold'];
an exception -> no answer), and info['par'] gives the fitted context (q_V = q[:,0].max(), q_Th = q[:,1].max(), a, lam).
Otherwise OPDIR/operator.py run(unit) is called and no context is recorded. The equivalence is checked by the
imp_th_0 / dev rows against the r2 runs (check_baseline.py).

Scoring (work/lib/evalmines.py): real boxes as usual (answer above threshold inside the box +-2 px, one-to-one,
best score first; FA = answers on no box). Implants: the same matching with each implant appended as an extra square
box [y-r, x-r, y+r, x+r] (so +-2 px tolerance = within r + 2 px in each coordinate); an implant is found if an
answer is assigned to it; 'fa_ext' = answers on neither a box nor an implant.
"""
import os
for _k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[_k] = '1'
import sys, time, json, argparse, importlib.util, datetime, pickle
import numpy as np
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
def _load(path, name):
    if name in sys.modules: return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); sys.modules[name] = m; spec.loader.exec_module(m); return m
I = _load(os.path.join(HERE, 'instruments.py'), 'r3_instruments')
EV = _load(os.path.join(ROOT, 'work', 'lib', 'evalmines.py'), 'r3_evalmines')
SES = ['morning', 'noon', 'afternoon']
RUNS = os.path.join(ROOT, 'work', 'r3', 'runs'); TABLES = os.path.join(ROOT, 'work', 'r3', 'tables')

ALL_SETS = ['dev'] + I.SETS
FAM = dict(I.FAMILIES); FAM['dev'] = 'implants'
GROUPS = {'implants': [s for s in ALL_SETS if FAM[s] == 'implants'],
          'implants_th': ['imp_th_0'] + [s for s in I.SETS if s.startswith('imp_th_') and s != 'imp_th_0'],
          'implants_vis': ['dev'] + [s for s in I.SETS if s.startswith('imp_vis_')],
          'cover': ['dev'] + [s for s in I.SETS if s.startswith('cover_')],
          'cam': [s for s in I.SETS if s.startswith('cam_')]}

# ----------------------------------------------------------------------------------------------- worker
_opdir = None; _mod = None; _kind = None
def _init(opdir):
    global _opdir; _opdir = opdir

def _get_op():
    global _mod, _kind
    if _mod is None:
        mp = os.path.join(_opdir, 'model.py')
        if os.path.exists(mp):
            m = _load(mp, 'r3_model_under_test')
            if hasattr(m, 'detect') and hasattr(m, 'PARAMS'): _mod, _kind = m, 'model'
        if _mod is None:
            _mod, _kind = _load(os.path.join(_opdir, 'operator.py'), 'r3_operator_under_test'), 'run'
    return _mod, _kind

def run_one(rgb, lw, meta):
    m, kind = _get_op(); par = None
    if kind == 'model':
        try:
            r = m.detect(rgb, lw, m.PARAMS, return_all=True)
            if isinstance(r, tuple):
                out, D = r; p = D['par']
                par = dict(qV=float(np.max(p['q'][:, 0])), qTh=float(np.max(p['q'][:, 1])), aV=float(p['a'][0]),
                           aTh=float(p['a'][1]), lam=float(p['lam']), mode=int(p.get('mode', 0)))
            else: out = r
            mines = np.asarray(out[:, :3], float); mines = mines[np.isfinite(mines).all(1)][:5000]
        except Exception as e:
            mines = np.zeros((0, 3)); par = dict(error=repr(e))
        return mines.reshape(-1, 3), float(m.PARAMS['threshold']), par
    out = m.run({'id': 'unit', 'images': {'rgb': rgb, 'lwir': lw}, 'meta': dict(meta)})
    return np.asarray(out['mines'], float).reshape(-1, 3), float(out['threshold']), None

def work(job):
    setname, fid = job
    t0 = time.time()
    if setname == 'dev':
        rgb, lw, boxes, classes, meta = I.T.load(fid)
        info = dict(set='dev', fid=fid, session=I.T.session_of(fid), meta=meta)
        bx = I.T.load(fid)[2]; R = I.radii(fid); pl = I.placements(fid, bx)
        info['implants_all'] = {'%s_%s' % (sz, p): [(float(y), float(x), float(R[sz])) for y, x in pl[p]]
                                for sz in I.SIZES for p in ('random', 'slot')}
    else:
        rgb, lw, boxes, classes, info = I.make(setname, fid)
    tmake = time.time() - t0
    if rgb is None:
        return setname, fid, None, None, None, None, None, info
    t0 = time.time()
    try:
        mines, thr, par = run_one(rgb, lw, info['meta']); err = None
    except Exception as e:
        mines, thr, par, err = np.zeros((0, 3)), np.inf, None, repr(e)
    info['seconds'] = time.time() - t0; info['make_seconds'] = tmake; info['error'] = err; info['par'] = par
    return setname, fid, mines, thr, boxes, classes, info['seconds'], info

# ----------------------------------------------------------------------------------------------- scoring
def score_implants(m, thr, boxes, implants):
    """-> (found bool per implant, n answers on neither box nor implant)"""
    m = np.asarray(m, float).reshape(-1, 3); m = m[m[:, 2] >= thr]
    if not implants: return np.zeros(0, bool), None
    sq = np.array([[y - r, x - r, y + r, x + r] for y, x, r in implants], float)
    ext = np.vstack([np.asarray(boxes, float).reshape(-1, 4), sq])
    a, taken = EV.match(m, ext)
    return taken[len(boxes):], int((a < 0).sum())

def load_run(name, s):
    p = os.path.join(RUNS, name, s + '.npz'); q = os.path.join(RUNS, name, s + '_info.pkl')
    if not (os.path.exists(p) and os.path.exists(q)): return None
    z = np.load(p); info = pickle.load(open(q, 'rb'))
    return {f: (z[f], float(z[f + '_thr']), info[f]) for f in info if f in z.files}, info

def gt(fid):
    _, _, b, c, _ = I.T.load(fid); return b, c

# ----------------------------------------------------------------------------------------------- tables
def _med(v):
    v = [x for x in v if x is not None and np.isfinite(x)]
    return float(np.median(v)) if v else np.nan

def half_contrast(pts):
    """pts: list of (|c|, share) incl. (0, share0); first crossing of 0.5, linear in log2|c| (linear in c from 0)"""
    pts = sorted(pts)
    if not pts: return 'n/a'
    if pts[0][1] >= 0.5: return '<=%g' % pts[0][0]
    for (c0, s0), (c1, s1) in zip(pts[:-1], pts[1:]):
        if s0 < 0.5 <= s1:
            f = (0.5 - s0) / (s1 - s0)
            if c0 <= 0: return '%.1f' % (c0 + f * (c1 - c0))
            return '%.1f' % (2 ** (np.log2(c0) + f * (np.log2(c1) - np.log2(c0))))
    return '>%g' % pts[-1][0]

def _fmt(x, d=3):
    return 'nan' if x is None or (isinstance(x, float) and not np.isfinite(x)) else ('%.*f' % (d, x) if isinstance(x, float) else str(x))

def write(name, fam, hdr, rows, md):
    os.makedirs(TABLES, exist_ok=True)
    base = os.path.join(TABLES, 'instr_%s_%s' % (name, fam))
    with open(base + '.tsv', 'w') as fh:
        fh.write('\t'.join(hdr) + '\n')
        for r in rows: fh.write('\t'.join(_fmt(r.get(h)) for h in hdr) + '\n')
    open(base + '.md', 'w').write('\n'.join(md) + '\n')

def table_implants(name):
    th0 = load_run(name, 'imp_th_0'); dev = load_run(name, 'dev')
    rows = []; md = ['# Implants: run `%s` (%s)' % (name, datetime.date.today()), '',
                     'Instrument: work/r3/tests/instruments.py (doc string). Found = an answer above threshold assigned to the implant '
                     '(implants appended to the boxes as squares of half-side r, +-2 px, one-to-one, best score first). '
                     'c = 0: thermal rows from set imp_th_0 (therm_arclen grey, nothing added), visible rows from set dev (frame unchanged), '
                     'scored against the same implant places. q_V = fitted probability that a mine shows in the visible image '
                     '(median over frames of q[:,0].max()); q_Th = q[:,1].max(). Real boxes: AP missed / AT missed / FA (usual scoring, implants ignored); '
                     'FA_ext = answers on neither a box nor an implant.', '']
    hdr = ['sensor', 'size', 'place', 'c', 'session', 'frames', 'placed', 'found', 'share', 'qV_med', 'qTh_med',
           'ap_miss', 'at_miss', 'fa', 'fa_ext', 'n_ap', 'n_at', 's_med', 'amp_med', 'r_med']
    halves = []
    for sensor in ('th', 'vis'):
        for size in I.SIZES:
            for place in ('random', 'slot'):
                cs = [0] + (I.C_TH if sensor == 'th' else I.C_VIS); fam_rows = []
                for c in cs:
                    if c == 0:
                        base = th0 if sensor == 'th' else dev
                        if base is None: continue
                        R, _ = base; key = '%s_%s' % (size, place)
                        get_imp = lambda inf: inf.get('implants_all', {}).get(key, [])
                    else:
                        s = 'imp_%s_%s_%s%s' % (sensor, size, I._cs(c), '_slot' if place == 'slot' else '')
                        L = load_run(name, s)
                        if L is None: continue
                        R, _ = L; get_imp = lambda inf: inf.get('implants', [])
                    for sess in ['all'] + SES:
                        acc = dict(frames=0, placed=0, found=0, ap_miss=0, at_miss=0, fa=0, fa_ext=0, n_ap=0, n_at=0)
                        qv = []; qt = []; ss = []; amps = []; rr = []
                        for fid, (m, thr, inf) in sorted(R.items()):
                            if sess != 'all' and inf['session'] != sess: continue
                            imp = get_imp(inf)
                            if not imp: continue
                            b, cl = gt(fid); cnt = EV.count(m, thr, b, cl); f, fe = score_implants(m, thr, b, imp)
                            acc['frames'] += 1; acc['placed'] += len(imp); acc['found'] += int(f.sum())
                            for k in ('ap_miss', 'at_miss', 'fa', 'n_ap', 'n_at'): acc[k] += cnt[k]
                            acc['fa_ext'] += fe
                            p = inf.get('par') or {}
                            qv.append(p.get('qV', np.nan)); qt.append(p.get('qTh', np.nan))
                            ss.append(inf.get('s', np.nan)); amps.append(inf.get('amp', np.nan)); rr.append(imp[0][2])
                        if not acc['frames']: continue
                        row = dict(sensor=sensor, size=size, place=place, c=c, session=sess, **acc,
                                   share=acc['found'] / acc['placed'], qV_med=_med(qv), qTh_med=_med(qt),
                                   s_med=_med(ss), amp_med=_med(amps), r_med=_med(rr))
                        rows.append(row); fam_rows.append(row)
                if not fam_rows: continue
                md += ['## %s, %s size, %s placement' % ({'th': 'thermal', 'vis': 'visible'}[sensor], size.upper(), place), '',
                       '| c | frames | placed | share found (all) | morning | noon | afternoon | q_V med | q_Th med | real AP/AT missed, FA | FA_ext |',
                       '|---|---|---|---|---|---|---|---|---|---|---|']
                for c in cs:
                    rs = {r['session']: r for r in fam_rows if r['c'] == c}
                    if 'all' not in rs: continue
                    a = rs['all']
                    md.append('| %+d | %d | %d | %.2f (%d) | %s | %s | %s | %.4f | %.3f | %d / %d / %d | %d |' % (
                        c, a['frames'], a['placed'], a['share'], a['found'],
                        *['%.2f (%d/%d)' % (rs[q]['share'], rs[q]['found'], rs[q]['placed']) if q in rs else '-' for q in SES],
                        a['qV_med'], a['qTh_med'], a['ap_miss'], a['at_miss'], a['fa'], a['fa_ext']))
                for sign, lab in ((1, 'warm'), (-1, 'cold')):
                    for sess in ['all'] + SES:
                        pts = [(abs(r['c']), r['share']) for r in fam_rows if r['session'] == sess and (r['c'] == 0 or np.sign(r['c']) == sign)]
                        if sum(1 for p in pts if p[0] > 0) == 0: continue
                        halves.append((sensor, size, place, lab, sess, half_contrast(pts)))
                hv = [h for h in halves if h[:3] == (sensor, size, place)]
                md += ['', 'Half-detection contrast (c at share 0.5, interpolated linearly in log2|c|, from 0 to the first c linearly): ' +
                       '; '.join('%s %s %s' % (h[3], h[4], h[5]) for h in hv), '']
    write(name, 'implants', hdr, rows, md)
    with open(os.path.join(TABLES, 'instr_%s_implants_half.tsv' % name), 'w') as fh:
        fh.write('sensor\tsize\tplace\tsign\tsession\thalf_c\n')
        for h in halves: fh.write('\t'.join(h) + '\n')

def _box_table(name, sets, fam, title, note, label):
    rows = []
    for s in sets:
        L = load_run(name, s)
        if L is None: continue
        R, _ = L
        for sess in ['all'] + SES:
            acc = dict(frames=0, n_ap=0, n_at=0, ap_miss=0, at_miss=0, fa=0, zero=0); qv = []; sec = []
            for fid, (m, thr, inf) in sorted(R.items()):
                if sess != 'all' and inf['session'] != sess: continue
                b, cl = gt(fid); c = EV.count(m, thr, b, cl)
                acc['frames'] += 1
                for k in ('n_ap', 'n_at', 'ap_miss', 'at_miss', 'fa'): acc[k] += c[k]
                acc['zero'] += len(c['kept']) == 0
                qv.append((inf.get('par') or {}).get('qV', np.nan)); sec.append(inf.get('seconds', np.nan))
            if not acc['frames']: continue
            rows.append(dict(set=s, label=label(s), session=sess, **acc,
                             ap_recall=1 - acc['ap_miss'] / max(acc['n_ap'], 1), at_recall=1 - acc['at_miss'] / max(acc['n_at'], 1),
                             qV_med=_med(qv), sec_med=_med(sec)))
    return rows

def table_cover(name):
    lab = lambda s: '0' if s == 'dev' else s.split('_')[1]
    rows = _box_table(name, GROUPS['cover'], 'cover', '', '', lab)
    hdr = ['set', 'label', 'session', 'frames', 'n_ap', 'n_at', 'ap_miss', 'at_miss', 'fa', 'zero', 'ap_recall', 'at_recall', 'qV_med', 'sec_med']
    md = ['# Partial cover of the visible image: run `%s` (%s)' % (name, datetime.date.today()), '',
          'Sets cover_<p> (instruments.py): p%% of the pixels of every box replaced, in the visible image only, by straight strips 2-3 px wide '
          'at random orientations filled with texture of the same frame from outside all boxes; p = 0 is set dev (same frames). '
          'Recall = found / boxes at the operator threshold; FA = answers on no box. q_V med = median fitted visible show-probability.', '',
          '| p % | frames | AP recall (all) | AT recall (all) | FA | morning AP / AT / FA | noon AP / AT / FA | afternoon AP / AT / FA | q_V med |',
          '|---|---|---|---|---|---|---|---|---|']
    for s in GROUPS['cover']:
        rs = {r['session']: r for r in rows if r['set'] == s}
        if 'all' not in rs: continue
        a = rs['all']
        md.append('| %s | %d | %.3f (%d/%d) | %.3f (%d/%d) | %d | %s | %s | %s | %.4f |' % (
            lab(s), a['frames'], a['ap_recall'], a['n_ap'] - a['ap_miss'], a['n_ap'], a['at_recall'], a['n_at'] - a['at_miss'], a['n_at'], a['fa'],
            *['%.2f / %.2f / %d' % (rs[q]['ap_recall'], rs[q]['at_recall'], rs[q]['fa']) if q in rs else '-' for q in SES], a['qV_med']))
    write(name, 'cover', hdr, rows, md)

def table_cam(name):
    lab = lambda s: s
    rows = _box_table(name, GROUPS['cam'], 'cam', '', '', lab)
    # reference rows: the r2 runs of the same name (same operator), if present
    for s in ('dev', 'therm_arclen'):
        p = os.path.join(ROOT, 'work', 'r2', 'runs', name, s + '.npz')
        if not os.path.exists(p): continue
        z = np.load(p)
        for sess in ['all'] + SES:
            acc = dict(frames=0, n_ap=0, n_at=0, ap_miss=0, at_miss=0, fa=0, zero=0)
            for f in sorted(k for k in z.files if not k.endswith('_thr')):
                if sess != 'all' and I.T.session_of(f) != sess: continue
                b, cl = gt(f); c = EV.count(z[f], float(z[f + '_thr']), b, cl); acc['frames'] += 1
                for k in ('n_ap', 'n_at', 'ap_miss', 'at_miss', 'fa'): acc[k] += c[k]
                acc['zero'] += len(c['kept']) == 0
            rows.append(dict(set='r2:' + s, label='r2:' + s, session=sess, **acc, ap_recall=1 - acc['ap_miss'] / max(acc['n_ap'], 1),
                             at_recall=1 - acc['at_miss'] / max(acc['n_at'], 1), qV_med=np.nan, sec_med=np.nan))
    hdr = ['set', 'session', 'frames', 'n_ap', 'n_at', 'ap_miss', 'at_miss', 'fa', 'zero', 'ap_recall', 'at_recall', 'qV_med', 'sec_med']
    md = ['# Camera rendering of the thermal image: run `%s` (%s)' % (name, datetime.date.today()), '',
          'Sets cam_<area>_<lin%%> (instruments.py): t (r2 arc length) + warm bare-soil blob of area%% of the frame (median raised to the '
          'frame\'s q90 of t), plateau equalisation (4096 bins, plateau 4 x mean count) blended with lin x linear map, unsharp detail filter '
          '0.5 x (img - G3px), 8-bit grey. cam_0_100 = linear map + detail filter only (control). Reference rows r2:* are the r2 runs '
          'work/r2/runs/%s (dev = colour palette, therm_arclen = grey arc length without detail filter). Cells: AP missed / AT missed / FA.' % name, '',
          '| set | frames | all | morning | noon | afternoon | 0-answer frames | q_V med |', '|---|---|---|---|---|---|---|---|']
    for s in GROUPS['cam'] + ['r2:dev', 'r2:therm_arclen']:
        rs = {r['session']: r for r in rows if r['set'] == s}
        if 'all' not in rs: continue
        md.append('| %s | %d | %s | %s | %s | %s | %d | %s |' % (s, rs['all']['frames'],
                  *['%d / %d / %d' % (rs[q]['ap_miss'], rs[q]['at_miss'], rs[q]['fa']) for q in ['all'] + SES], rs['all']['zero'], _fmt(rs['all']['qV_med'], 4)))
    write(name, 'cam', hdr, rows, md)

def tables(name, fams):
    for f in fams:
        {'implants': table_implants, 'cover': table_cover, 'cam': table_cam}[f](name)

# ----------------------------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('opdir'); ap.add_argument('name'); ap.add_argument('sets', nargs='*')
    ap.add_argument('--nproc', type=int, default=4); ap.add_argument('--every', type=int, default=1)
    ap.add_argument('--tables', action='store_true')
    a = ap.parse_args()
    opdir = os.path.abspath(a.opdir); os.chdir(ROOT)
    if a.tables:
        tables(a.name, ['implants', 'cover', 'cam']); return
    sets = []
    for s in a.sets:
        L = GROUPS.get(s, [s])
        for x in L:
            if x not in ALL_SETS: sys.exit('unknown set %s; known: %s' % (x, ' '.join(ALL_SETS)))
            if x not in sets: sets.append(x)
    rdir = os.path.join(RUNS, a.name); os.makedirs(rdir, exist_ok=True)
    fr = {s: I.frames(s)[::a.every] for s in sets}
    jobs = [(s, f) for s in sets for f in fr[s]]
    res = {s: [] for s in sets}; skipped = {s: [] for s in sets}; done = {s: 0 for s in sets}; t0 = time.time()
    log = open(os.path.join(rdir, 'run.log'), 'a')
    log.write('%s start %s sets=%s every=%d nproc=%d opdir=%s\n' % (datetime.datetime.now().isoformat(timespec='seconds'), a.name, ' '.join(sets), a.every, a.nproc, opdir)); log.flush()
    with Pool(a.nproc, initializer=_init, initargs=(opdir,)) as p:
        for s, fid, m, thr, boxes, classes, dt, info in p.imap(work, jobs, chunksize=1):
            done[s] += 1; info.pop('meta', None)
            if m is None: skipped[s].append((fid, info))
            else: res[s].append((fid, m, thr, boxes, classes, dt, info))
            if info.get('error'): print('ERROR', s, fid, info['error'], flush=True)
            if done[s] < len(fr[s]): continue
            R = sorted(res[s], key=lambda r: r[0])
            np.savez(os.path.join(rdir, s + '.npz'), **{r[0]: r[1] for r in R}, **{r[0] + '_thr': np.array(r[2]) for r in R})
            pickle.dump({r[0]: r[6] for r in R}, open(os.path.join(rdir, s + '_info.pkl'), 'wb'))
            with open(os.path.join(rdir, s + '_frames.tsv'), 'w') as fh:
                fh.write('fid\tsession\tthr\tn_rows\tn_answers\tap_miss\tat_miss\tfa\tn_ap\tn_at\timplants\tfound\tfa_ext\tqV\tqTh\tseconds\n')
                for fid2, m2, thr2, b2, c2, dt2, inf in R:
                    c = EV.count(m2, thr2, b2, c2); imp = inf.get('implants', [])
                    f, fe = score_implants(m2, thr2, b2, imp); par = inf.get('par') or {}
                    fh.write('%s\t%s\t%g\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%s\t%s\t%s\t%.2f\n' % (fid2, inf['session'], thr2, len(m2), len(c['kept']),
                             c['ap_miss'], c['at_miss'], c['fa'], c['n_ap'], c['n_at'], len(imp), int(f.sum()), fe, par.get('qV'), par.get('qTh'), dt2))
                for fid2, inf in skipped[s]: fh.write('%s\t%s\tskipped: %s\n' % (fid2, inf['session'], inf.get('skipped')))
            tables(a.name, [FAM[s]])
            sec = [r[5] for r in R]
            msg = '%-22s frames %3d skipped %d  median %.1f s/frame  [%.0f s elapsed]' % (s, len(R), len(skipped[s]), np.median(sec) if sec else 0, time.time() - t0)
            print(msg, flush=True); log.write(msg + '\n'); log.flush()
            res[s] = []
    log.write('%s end, wall %.0f s\n' % (datetime.datetime.now().isoformat(timespec='seconds'), time.time() - t0)); log.close()

if __name__ == '__main__':
    main()
