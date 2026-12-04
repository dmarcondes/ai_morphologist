"""E2 spacing: run the delivered operator's detect(..., return_all=True) with the delivered PARAMS on the dev frames
and on the lab's composites (fewmine, minefree), regenerated with work/r2/tests/testsets.py make() (deterministic,
seeded by frame number). Per frame, saves to /tmp/revE2/spacing/raw/<set>/<fid>.npz:
  out (rows y, x, final log-odds; sorted by final), L_sensor (aligned with out), d0 (nan if the law did not apply),
  boxes, classes, kept (fewmine kept indices into the original boxes), mixture: lam (MAP Poisson mean of mine
  candidates, = (R + shape - 1)/(1 + rate) >= 3.93), Rsum (sum of candidate posteriors, from Lc), a, mode, n_cand.
Resumable (frames already saved are skipped).
  python3 reviews/E2_spacing_run.py SET [SET ...] [--nproc 3]
"""
import os
for _k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[_k] = '1'
import sys, time, importlib.util
import numpy as np
from multiprocessing import Pool

LAB = '/lab'
OUT = '/tmp/revE2/spacing/raw'
sys.path.insert(0, os.path.join(LAB, 'work/r2/tests'))
import testsets as T

_m = None
def model():
    global _m
    if _m is None:
        spec = importlib.util.spec_from_file_location('E2sp_model', os.path.join(LAB, 'operators/final/model.py'))
        _m = importlib.util.module_from_spec(spec); spec.loader.exec_module(_m)
    return _m


def work(job):
    st, fid = job
    path = os.path.join(OUT, st, fid + '.npz')
    if os.path.exists(path): return st, fid, 'cached', 0.0
    rgb, lw, boxes, classes, info = T.make(st, fid)
    if rgb is None:
        np.savez(path, skipped=True); return st, fid, 'skipped', 0.0
    M = model(); t0 = time.time()
    r = M.detect(rgb, lw, M.PARAMS, return_all=True)
    dt = time.time() - t0
    if isinstance(r, tuple):
        out, aux = r; Ls = np.asarray(aux['L_sensor'], float); d0 = np.nan if aux['d0'] is None else float(aux['d0'])
        par = aux['par']; lam = float(par['lam']); mode = int(par.get('mode', 0)); a_ = np.asarray(par['a'], float)
        Rsum = float((1 / (1 + np.exp(-np.clip(aux['Lc'], -60, 60)))).sum())   # expected number of mine candidates
    else:
        out = np.zeros((0, 3)); Ls = np.zeros(0); d0 = np.nan; lam = np.nan; mode = -1; a_ = np.zeros(2); Rsum = np.nan
    np.savez(path + '.tmp.npz', out=np.asarray(out, float), L_sensor=Ls, d0=d0, boxes=np.asarray(boxes, int).reshape(-1, 4),
             classes=np.array([str(c) for c in classes]), kept=np.array(info.get('kept', []), int), seconds=dt,
             lam=lam, mode=mode, a=a_, Rsum=Rsum, n_cand=len(aux['Lc']) if isinstance(r, tuple) else 0)
    os.replace(path + '.tmp.npz', path)
    return st, fid, 'ok', dt


if __name__ == '__main__':
    a = sys.argv[1:]; nproc = 3
    if '--nproc' in a: i = a.index('--nproc'); nproc = int(a[i + 1]); del a[i:i + 2]
    jobs = []
    for st in a:
        os.makedirs(os.path.join(OUT, st), exist_ok=True)
        jobs += [(st, f) for f in T.frames(st)]
    t0 = time.time(); n = 0
    with Pool(min(nproc, 3)) as p:
        for st, fid, s, dt in p.imap_unordered(work, jobs):
            n += 1
            if n % 50 == 0: print('%d/%d %.0fs' % (n, len(jobs), time.time() - t0), flush=True)
    print('done', len(jobs), '%.0fs' % (time.time() - t0))
