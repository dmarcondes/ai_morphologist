"""Reviewer S, round 3: cost of the residual misregistration of the final operator.
Runs a copy of operators/final (in /tmp/S3/reg/op, with the hook of reviews/S3_reg_hook.diff: model.FORCE_T forces the
thermal offset (dy, dx), model.LAST_T records the offset used) on all 217 frames in-process, in configurations
  A  unforced (also logs t_hat and recomputes the box-based t* on the delivered Th field)
  H  t forced to t_hat of A           (check of the sign convention / of the hook: must reproduce A exactly)
  B  t forced to the box-based t* (work/r3/cache/th3_shift_oracle.pkl; frames with < 3 boxes: unforced)
  C  t forced to (0, 0)
usage: python3 reviews/S3_reg_run.py verify | A | H | B | C      outputs -> /tmp/S3/reg/out/<cfg>/<fid>.npz
       (setup: cp -r operators/final /tmp/S3/reg/op and apply reviews/S3_reg_hook.diff)"""
import os
for k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[k] = '1'
import sys, json, pickle, importlib.util, numpy as np, multiprocessing as mp
D = '/lab'; OP = '/tmp/S3/reg/op'; OUT = '/tmp/S3/reg/out'
FIDS = ['f%04d' % i for i in range(1, 218)]; SM = 10
_op = None
def op():
    global _op
    if _op is None:
        sp = importlib.util.spec_from_file_location('s3reg_operator', OP + '/operator.py'); _op = importlib.util.module_from_spec(sp); sp.loader.exec_module(_op)
    return _op
def unit(f):
    d = f'{D}/data/{f}/'; js = json.load(open(d + 'frame.json'))
    return {'id': 'unit', 'images': {'rgb': np.load(d + 'rgb.npy'), 'lwir': np.load(d + 'lwir.npy')}, 'meta': js}
def oracle(M, rgb, lwir, B):
    """box-based t* exactly as work/r3/stats/th3_shift_eval.py:oracle_th, on the delivered Th field"""
    if len(B) < 3: return None
    R = M.PARAMS['radii']; G = M.statistics(rgb, lwir)['Th']
    cy = np.round((B[:, 0] + B[:, 2]) / 2).astype(int); cx = np.round((B[:, 1] + B[:, 3]) / 2).astype(int)
    hs = 0.5 * np.sqrt((B[:, 2] - B[:, 0] + 1) * (B[:, 3] - B[:, 1] + 1)); S = np.arange(-SM, SM + 1); E = np.zeros((2 * SM + 1,) * 2)
    for y, x, h in zip(cy, cx, hs):
        rs = np.nonzero((R >= h / 1.6) & (R <= h * 1.6))[0]
        if len(rs) == 0: rs = np.array([np.argmin(np.abs(np.log(R / h)))])
        E += np.pad(G[rs].max(0), SM, mode='constant')[y:y + 2 * SM + 1, x:x + 2 * SM + 1]
    dd = np.hypot(*np.meshgrid(S, S, indexing='ij')); E = np.where(dd <= SM, E, -np.inf)
    o = np.lexsort((dd.ravel(), -E.ravel()))[0]; a, b = np.unravel_index(o, E.shape); return (int(S[a]), int(S[b]))
def job(args):
    cfg, f, force = args; o = op(); u = unit(f); o.model.FORCE_T = force; o.model.LAST_T = None
    r = o.run(u); used = o.model.LAST_T; o.model.FORCE_T = None
    extra = {}
    if cfg == 'A':
        B = np.load(f'{D}/data/{f}/frame_target.npz')['boxes'].astype(float).reshape(-1, 4)
        ts = oracle(o.model, u['images']['rgb'], u['images']['lwir'], B); extra['tstar_recomp'] = np.array(ts if ts else (99, 99))
    os.makedirs(f'{OUT}/{cfg}', exist_ok=True)
    np.savez(f'{OUT}/{cfg}/{f}.npz', mines=r['mines'], threshold=r['threshold'], t_used=np.array(used if used is not None else (99, 99)),
             forced=np.array(force is not None), **extra)
    return f, used
def forces(cfg):
    if cfg in ('A', 'verify'): return {f: None for f in FIDS}
    if cfg == 'C': return {f: (0, 0) for f in FIDS}
    if cfg == 'H': return {f: tuple(int(v) for v in np.load(f'{OUT}/A/{f}.npz')['t_used']) for f in FIDS}
    if cfg == 'B':
        O = pickle.load(open(D + '/work/r3/cache/th3_shift_oracle.pkl', 'rb')); return {f: (tuple(O[f]) if O.get(f) is not None else None) for f in FIDS}
if __name__ == '__main__':
    cfg = sys.argv[1]; F = forces(cfg)
    if cfg == 'verify':      # 10 frames, unforced copy vs organiser outputs
        ids = FIDS[::22]
        for f in ids:
            o = op(); r = o.run(unit(f)); ref = np.load(f'{D}/organiser_runs/round_3/outputs/{f}.npz')['mines'].reshape(-1, 3)
            same = r['mines'].shape == ref.shape and np.abs(r['mines'] - ref).max(initial=0) <= 1e-6
            print(f, r['mines'].shape, ref.shape, 'max|diff| %.2e' % (np.abs(r['mines'] - ref).max(initial=0) if r['mines'].shape == ref.shape else np.nan), 'OK' if same else 'DIFFERENT', flush=True)
        sys.exit()
    with mp.get_context('fork').Pool(6) as p:
        for i, (f, t) in enumerate(p.imap_unordered(job, [(cfg, f, F[f]) for f in FIDS], chunksize=1)):
            if i % 20 == 0: print(cfg, i, f, t, flush=True)
