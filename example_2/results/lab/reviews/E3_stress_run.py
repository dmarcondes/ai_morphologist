"""E3 stress: run the delivered operator (operators/final/operator.py, loaded BY PATH, run(unit)) on transformed
dev frames built with COPIES of the lab's transform code in /tmp/revE3/stress/lab/ (work/r2/tests/testsets.py,
work/r3/tests/instruments.py, work/r2/layout/layout_tools.py; only their data paths patched).

usage: python3 -B reviews/E3_stress_run.py OUTDIR SET[:EVERY] [SET[:EVERY] ...] [--nproc 3]
  SET: r2 set name (therm_q16, vis_jpeg, vis_green, dev, ...) or r3 instrument set (cam_20_0, imp_th_0, imp_th_at_+8 ...)
Writes OUTDIR/<set>.pkl = {fid: dict(mines, thr, seconds, info)} after each set, and OUTDIR/run.log.
"""
import os
for _k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[_k] = '1'
import sys
sys.dont_write_bytecode = True
import time, pickle, importlib.util, argparse
import numpy as np
from multiprocessing import Pool

LAB = '/lab'
COPY = '/tmp/revE3/stress/lab'
OPPATH = os.path.join(LAB, 'operators', 'final', 'operator.py')

def _load(path, name):
    if name in sys.modules: return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); sys.modules[name] = m; spec.loader.exec_module(m); return m

T = _load(os.path.join(COPY, 'r2tests', 'testsets.py'), 'r2_testsets')     # same module name instruments.py uses
I = _load(os.path.join(COPY, 'r3tests', 'instruments.py'), 'r3_instruments')
_OP = None

def make(setname, fid):
    if setname in T.SETS or setname in T.VIS_SETS:
        return T.make(setname, fid)
    return I.make(setname, fid)

def work(job):
    global _OP
    setname, fid = job
    if _OP is None: _OP = _load(OPPATH, 'e3_final_operator')
    t0 = time.time()
    rgb, lw, boxes, classes, info = make(setname, fid)
    tm = time.time() - t0
    info.pop('cover', None)
    if rgb is None:
        return setname, fid, None
    meta = dict(info.get('meta') or T.load(fid)[4])
    t0 = time.time()
    try:
        out = _OP.run({'id': 'unit', 'images': {'rgb': rgb, 'lwir': lw}, 'meta': meta})
        mines = np.asarray(out['mines'], float).reshape(-1, 3); thr = float(out['threshold']); err = None
    except Exception as e:
        mines = np.zeros((0, 3)); thr = np.inf; err = repr(e)
    info.pop('meta', None)
    return setname, fid, dict(mines=mines, thr=thr, seconds=time.time() - t0, make_seconds=tm, error=err, info=info)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('outdir'); ap.add_argument('sets', nargs='+')
    ap.add_argument('--nproc', type=int, default=3); a = ap.parse_args()
    os.makedirs(a.outdir, exist_ok=True)
    plan = []
    for s in a.sets:
        name, _, ev = s.partition(':'); ev = int(ev or 1)
        plan.append((name, T.all_fids()[::ev]))
    jobs = [(s, f) for s, fr in plan for f in fr]
    need = {s: len(fr) for s, fr in plan}; res = {s: {} for s, _ in plan}; got = {s: 0 for s, _ in plan}
    log = open(os.path.join(a.outdir, 'run.log'), 'a'); t0 = time.time()
    log.write('start %s sets=%s nproc=%d\n' % (time.strftime('%F %T'), a.sets, a.nproc)); log.flush()
    with Pool(a.nproc) as p:
        for s, fid, r in p.imap(work, jobs, chunksize=1):
            got[s] += 1
            if r is not None: res[s][fid] = r
            if r is not None and r['error']: log.write('ERROR %s %s %s\n' % (s, fid, r['error'])); log.flush()
            if got[s] == need[s]:
                pickle.dump(res[s], open(os.path.join(a.outdir, s + '.pkl'), 'wb'))
                sec = [v['seconds'] for v in res[s].values()]
                log.write('%-20s frames %d (of %d) median %.1f s max %.1f s [%.0f s elapsed]\n' % (
                    s, len(res[s]), need[s], np.median(sec), np.max(sec), time.time() - t0)); log.flush()
                res[s] = None
    log.write('end %s wall %.0f s\n' % (time.strftime('%F %T'), time.time() - t0)); log.close()

if __name__ == '__main__':
    main()
