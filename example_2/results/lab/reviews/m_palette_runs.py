"""Reviewer M, palette step 4: operator runs on the 217 frames (3 workers).
  a  baseline                         b  lwir -> grey round(255 t) (t = arc-length on the session's re-fitted curve)
  c  baseline + P['line_t']=True      d  b + c
Saves /tmp/revM/pred_<name>.npz (frame id -> objects rows [y,x,log-odds,extent]).
usage: PYTHONDONTWRITEBYTECODE=1 python3 reviews/m_palette_runs.py [names]"""
import os
for k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[k] = '1'
import sys, glob, time, numpy as np
from multiprocessing import Pool
sys.path.insert(0, 'reviews'); import m_palette_fit as pf
VAR = dict(a=('base', False, False), b=('tgrey', True, False), c=('linet', False, True), d=('tgrey_linet', True, True))
_C = None
def work(job):
    global _C
    if _C is None: _C = {k: np.load('/tmp/revM/curve_%s.npy' % k) for k in 'MNF'}
    v, fid = job; name, grey, lt = VAR[v]
    d = 'data/%s/' % fid; rgb = np.load(d + 'rgb.npy'); lw = np.load(d + 'lwir.npy')
    if grey:
        t = pf.t_image(lw, _C[pf.session_of(int(fid[1:]))])
        lw = np.repeat(np.round(255 * t).astype(np.uint8)[..., None], 3, 2)
    P = dict(pf.fm.PARAMS)
    if lt: P['line_t'] = True
    t0 = time.time(); ob = pf.fm.detect(rgb, lw, P, use_thermal=True, use_context=True)
    return v, fid, ob, time.time() - t0
if __name__ == '__main__':
    vs = sys.argv[1:] or list('abcd')
    fids = sorted(os.path.basename(p) for p in glob.glob('data/f*'))
    jobs = [(v, f) for v in vs for f in fids]
    res = {v: {} for v in vs}; t0 = time.time()
    with Pool(3) as p:
        for n, (v, f, ob, dt) in enumerate(p.imap_unordered(work, jobs, chunksize=2)):
            res[v][f] = ob
            if n % 50 == 0: print(n, len(jobs), '%.0f s' % (time.time() - t0), flush=True)
            if len(res[v]) == len(fids): np.savez('/tmp/revM/pred_%s.npz' % VAR[v][0], **res[v]); print('saved', VAR[v][0], flush=True)
