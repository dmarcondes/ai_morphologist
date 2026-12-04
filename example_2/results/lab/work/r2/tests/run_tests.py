"""Round-2 test harness runner: evaluates an operator directory on the transformed frame sets of testsets.py.

usage: python3 work/r2/tests/run_tests.py OPDIR NAME [set ...] [--nproc N]      (default: all sets, 4 processes)

Outputs (paths relative to the lab root):
  work/r2/runs/NAME/<set>.npz           one array per frame id (rows y, x, score; all rows returned) + '<fid>_thr'
  work/r2/runs/NAME/<set>_frames.tsv    per frame: counts, time, transform info
  work/r2/tables/tests_NAME.tsv         one row per set appended (header written when the file is new)
  work/r2/tables/tests_NAME.md          readable table (rebuilt from the tsv: last row per set)
  work/r2/tables/tests_NAME_details.md  fewmine recall by k; minefree answers per frame and list (sections replaced)
The operator's operator.py is loaded with importlib by path; its directory is never put on sys.path.
"""
import os
for _k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[_k] = '1'
import sys, time, json, argparse, importlib.util, datetime
import numpy as np
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, HERE); import testsets as T
_spec = importlib.util.spec_from_file_location('r2_evalmines', os.path.join(ROOT, 'work', 'lib', 'evalmines.py'))
evalmines = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(evalmines)
SES = ['morning', 'noon', 'afternoon']

_op = None; _opdir = None
def _init(opdir):
    global _opdir; _opdir = opdir

def _load_op():
    spec = importlib.util.spec_from_file_location('r2_operator_under_test', os.path.join(_opdir, 'operator.py'))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

def work(job):
    global _op
    setname, fid = job
    if _op is None: _op = _load_op()
    rgb, lw, boxes, classes, info = T.make(setname, fid)
    info.pop('cover', None)
    if rgb is None:
        return setname, fid, None, None, None, None, None, info
    unit = {'id': 'unit', 'images': {'rgb': rgb, 'lwir': lw}, 'meta': dict(info['meta'])}
    t0 = time.time()
    try:
        out = _op.run(unit); err = None
        mines = np.asarray(out['mines'], float).reshape(-1, 3); thr = float(out['threshold'])
    except Exception as e:
        mines = np.zeros((0, 3)); thr = np.inf; err = repr(e)
    dt = time.time() - t0
    info['error'] = err
    return setname, fid, mines, thr, boxes, classes, dt, info


def summarise(setname, res):
    """res: list of (fid, mines, thr, boxes, classes, dt, info) of the non-skipped frames"""
    z = lambda: dict(ap_miss=0, at_miss=0, fa=0, n_ap=0, n_at=0)
    tot = z(); by = {s: z() for s in SES}; zero = 0; tmax = 0.0; per = []; kstat = {}
    for fid, m, thr, boxes, classes, dt, info in res:
        c = evalmines.count(m, thr, boxes, classes)
        for k in tot: tot[k] += c[k]; by[info['session']][k] += c[k]
        n_ans = len(c['kept']); zero += n_ans == 0; tmax = max(tmax, dt)
        per.append((fid, info, c, n_ans, thr, dt))
        if setname == 'fewmine':
            ks = kstat.setdefault(info['k'], dict(frames=0, boxes=0, found=0, n_ap=0, ap_found=0, n_at=0, at_found=0, fa=0))
            ap = np.array([str(x).startswith('ap') for x in classes], bool)
            ks['frames'] += 1; ks['boxes'] += len(boxes); ks['found'] += int(c['taken'].sum()); ks['fa'] += c['fa']
            ks['n_ap'] += int(ap.sum()); ks['ap_found'] += int((c['taken'] & ap).sum())
            ks['n_at'] += int((~ap).sum()); ks['at_found'] += int((c['taken'] & ~ap).sum())
    row = dict(set=setname, frames=len(res), n_ap=tot['n_ap'], n_at=tot['n_at'], ap_miss=tot['ap_miss'],
               at_miss=tot['at_miss'], fa=tot['fa'])
    for s in SES:
        row['%s_ap_miss' % s] = by[s]['ap_miss']; row['%s_at_miss' % s] = by[s]['at_miss']; row['%s_fa' % s] = by[s]['fa']
    row['zero_answer_frames'] = zero; row['max_s_per_frame'] = round(tmax, 2)
    return row, per, kstat


COLS = ['set', 'frames', 'n_ap', 'n_at', 'ap_miss', 'at_miss', 'fa'] + \
       ['%s_%s' % (s, k) for s in SES for k in ('ap_miss', 'at_miss', 'fa')] + ['zero_answer_frames', 'max_s_per_frame']


def write_md(name, opdir, tsv, mdpath):
    rows = {}
    lines = [l.rstrip('\n').split('\t') for l in open(tsv)]
    hdr = lines[0]
    for l in lines[1:]:
        if l and l[0] != hdr[0]: rows[l[hdr.index('set')]] = dict(zip(hdr, l))
    order = [s for s in T.SETS if s in rows] + [s for s in rows if s not in T.SETS]
    out = ['# Round-2 tests: run `%s` (operator `%s`)' % (name, opdir), '',
           'Last row per set of `%s`. Counts: AP/AT boxes, missed boxes, answers on no box (FA) at the operator\'s threshold.' % os.path.relpath(tsv, ROOT),
           'Per session: AP missed / AT missed / FA. "0-ans" = frames with no answer above threshold; "max s" = max operator seconds per frame.', '',
           '| set | frames | AP | AT | AP missed | AT missed | FA | morning | noon | afternoon | 0-ans frames | max s |',
           '|---|---|---|---|---|---|---|---|---|---|---|---|']
    for s in order:
        r = rows[s]
        out.append('| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |' % (
            s, r['frames'], r['n_ap'], r['n_at'], r['ap_miss'], r['at_miss'], r['fa'],
            *['%s / %s / %s' % (r['%s_ap_miss' % q], r['%s_at_miss' % q], r['%s_fa' % q]) for q in SES],
            r['zero_answer_frames'], r['max_s_per_frame']))
    open(mdpath, 'w').write('\n'.join(out) + '\n')


def details_sections(setname, per, kstat, skipped):
    L = ['## %s' % setname, '']
    if skipped:
        L += ['Skipped frames: ' + ', '.join('%s (%s)' % (f, r) for f, r in skipped), '']
    if setname == 'fewmine':
        L += ['Recall of the kept boxes by k (number of kept boxes per frame):', '',
              '| k | frames | boxes | found | recall | AP found/total | AT found/total | FA | FA/frame |', '|---|---|---|---|---|---|---|---|---|']
        for k in sorted(kstat):
            s = kstat[k]
            L.append('| %d | %d | %d | %d | %.3f | %d/%d | %d/%d | %d | %.2f |' % (k, s['frames'], s['boxes'], s['found'], s['found'] / max(s['boxes'], 1),
                     s['ap_found'], s['n_ap'], s['at_found'], s['n_at'], s['fa'], s['fa'] / max(s['frames'], 1)))
        n_small = sum(info.get('n_small', 0) for _, info, _, _, _, _ in per)
        L += ['', 'Covered boxes: %d in %d frames; %d of them with the reduced enlargement (half-size + 6 px).' % (
            sum(info['n_covered'] for _, info, _, _, _, _ in per), len(per), n_small), '']
    if setname == 'minefree':
        na = np.array([p[3] for p in per])
        hist = np.bincount(na) if len(na) else np.zeros(1, int)
        L += ['Answers above threshold per frame (all are false alarms): total %d over %d frames, mean %.2f, max %d.' % (na.sum(), len(na), na.mean(), na.max()), '',
              'Histogram (answers: frames): ' + ', '.join('%d: %d' % (i, h) for i, h in enumerate(hist) if h), '']
        for s in SES:
            ns = [p[3] for p in per if p[1]['session'] == s]
            L.append('- %s: %d answers on %d frames (%d frames with any answer)' % (s, sum(ns), len(ns), sum(1 for x in ns if x)))
        L += ['', '| frame | session | y | x | score |', '|---|---|---|---|---|']
        for fid, info, c, n, thr, dt in per:
            for y, x, sc in c['kept'][np.argsort(-c['kept'][:, 2])]:
                L.append('| %s | %s | %d | %d | %.3g |' % (fid, info['session'], y, x, sc))
        L.append('')
    return L


def update_details(path, name, sections):
    """sections: {setname: lines}; replaces existing sections of the same set"""
    cur = {}; order = []
    if os.path.exists(path):
        txt = open(path).read().split('\n## ')
        for blk in txt[1:]:
            s = blk.split('\n', 1)[0].strip(); cur[s] = ('## ' + blk).rstrip('\n').split('\n'); order.append(s)
    for s, L in sections.items():
        if s not in cur: order.append(s)
        cur[s] = L
    out = ['# Round-2 tests, details: run `%s`' % name, '']
    for s in order: out += cur[s] + ['']
    open(path, 'w').write('\n'.join(out))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('opdir'); ap.add_argument('name'); ap.add_argument('sets', nargs='*'); ap.add_argument('--nproc', type=int, default=4)
    a = ap.parse_args()
    opdir = os.path.abspath(a.opdir); sets = a.sets or list(T.SETS)
    for s in sets:
        if s not in T.SETS + T.VIS_SETS: sys.exit('unknown set %s; known: %s' % (s, ' '.join(T.SETS + T.VIS_SETS)))
    os.chdir(ROOT)
    rdir = os.path.join(ROOT, 'work', 'r2', 'runs', a.name); tdir = os.path.join(ROOT, 'work', 'r2', 'tables')
    os.makedirs(rdir, exist_ok=True); os.makedirs(tdir, exist_ok=True)
    tsv = os.path.join(tdir, 'tests_%s.tsv' % a.name)
    jobs = [(s, f) for s in sets for f in T.frames(s)]
    res = {s: [] for s in sets}; skipped = {s: [] for s in sets}; t0 = time.time(); done = {s: 0 for s in sets}
    with Pool(a.nproc, initializer=_init, initargs=(opdir,)) as p:
        for n, (s, fid, m, thr, boxes, classes, dt, info) in enumerate(p.imap(work, jobs, chunksize=1)):
            done[s] += 1
            if m is None: skipped[s].append((fid, info['skipped']))
            else: res[s].append((fid, m, thr, boxes, classes, dt, info))
            if info.get('error'): print('ERROR', s, fid, info['error'], flush=True)
            if done[s] < len(T.frames(s)): continue
            # set complete: save and tabulate
            R = sorted(res[s], key=lambda r: r[0])
            np.savez(os.path.join(rdir, s + '.npz'), **{r[0]: r[1] for r in R}, **{r[0] + '_thr': np.array(r[2]) for r in R})
            row, per, kstat = summarise(s, R)
            with open(os.path.join(rdir, s + '_frames.tsv'), 'w') as fh:
                fh.write('fid\tsession\tthr\tn_rows\tn_answers\tap_miss\tat_miss\tfa\tn_ap\tn_at\tseconds\tinfo\n')
                for (fid2, info2, c, na, thr2, dt2), r in zip(per, R):
                    extra = {k: v for k, v in info2.items() if k in ('k', 'kept', 'n_kept', 'n_covered', 'n_small', 'n_sat', 't_cut', 'error')}
                    fh.write('%s\t%s\t%g\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%.2f\t%s\n' % (fid2, info2['session'], thr2, len(r[1]), na, c['ap_miss'], c['at_miss'], c['fa'], c['n_ap'], c['n_at'], dt2, json.dumps(extra)))
            new = not os.path.exists(tsv)
            with open(tsv, 'a') as fh:
                if new: fh.write('\t'.join(COLS + ['skipped', 'operator', 'date']) + '\n')
                fh.write('\t'.join(str(row[c]) for c in COLS) + '\t%d\t%s\t%s\n' % (len(skipped[s]), os.path.relpath(opdir, ROOT), datetime.datetime.now().isoformat(timespec='seconds')))
            write_md(a.name, os.path.relpath(opdir, ROOT), tsv, os.path.join(tdir, 'tests_%s.md' % a.name))
            if s in ('fewmine', 'minefree'):
                update_details(os.path.join(tdir, 'tests_%s_details.md' % a.name), a.name, {s: details_sections(s, per, kstat, skipped[s])})
            print('%-16s frames %3d  AP %d/%d  AT %d/%d  FA %d  zero-answer frames %d  max %.1fs   [%.0f s elapsed]' % (
                s, row['frames'], row['ap_miss'], row['n_ap'], row['at_miss'], row['n_at'], row['fa'], row['zero_answer_frames'], row['max_s_per_frame'], time.time() - t0), flush=True)
            res[s] = []


if __name__ == '__main__':
    main()
