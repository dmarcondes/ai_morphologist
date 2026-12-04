"""Referee M2, recolour decomposition: run operators/final on the 217 frames with the visible image transformed.
usage: python3 m2_recolour_run.py VARIANT [VARIANT ...]   (3 worker processes, OMP_NUM_THREADS=1)
writes /tmp/revM2/recolour/<VARIANT>.pkl = {fid: dict(out, L_sensor, par, d0, nT, n_anchor, clip, counts)}"""
import os, sys
for k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[k] = '1'
import pickle, importlib.util, time, numpy as np
from multiprocessing import Pool
ROOT = '/lab'; OUT = '/tmp/revM2/recolour'
def _load(path, name):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sys.modules[name] = m; sp.loader.exec_module(m); return m
M = _load(ROOT + '/operators/final/model.py', 'rc_model')
EV = _load(ROOT + '/work/lib/evalmines.py', 'rc_eval')
TS = _load(ROOT + '/work/r2/tests/testsets.py', 'rc_testsets')
GAIN = np.array([0.75, 1.05, 0.6]); PERM = [2, 0, 1]      # new R <- B, new G <- R, new B <- G  (testsets.vis_green)

def affine(x):
    """float64 vis_green map before rounding/clipping (identical formula to testsets.visible)"""
    mu = x.reshape(-1, 3).mean(0); d = x - mu
    return np.stack([0.75 * mu[0] + 0.9 * d[..., 2], 1.05 * mu[1] + 0.9 * d[..., 0], 0.6 * mu[2] + 0.9 * d[..., 1]], -1)

def rc(y): return np.clip(np.round(y), 0, 255).astype(np.uint8)

def transform(v, rgb, fid):
    x = rgb.astype(np.float64)
    if v == 'dev': return rgb, None
    if v == 'A': return TS.visible('vis_green', rgb), affine(x)
    if v == 'B': return affine(x), affine(x)
    if v == 'C': return np.round(affine(x)), affine(x)
    if v == 'D': return np.clip(affine(x), 0, 255), affine(x)
    mu = x.reshape(-1, 3).mean(0); d = x - mu
    if v == 'Eperm': y = x[..., PERM]
    elif v == 'Econ': y = mu + 0.9 * d
    elif v == 'Eshift': y = GAIN * mu + d
    elif v == 'F':
        rng = np.random.default_rng(400000 + int(fid[1:])); y = x + rng.uniform(-0.5, 0.5, x.shape)
    else: raise KeyError(v)
    return rc(y), y

def one(args):
    v, fid = args
    rgb, lw, boxes, classes, _ = TS.load(fid)
    im, pre = transform(v, rgb, fid)
    clip = None if pre is None else dict(lo=(pre < -0.5).mean((0, 1)), hi=(pre >= 255.5).mean((0, 1)),
                                         lo_raw=(pre < 0).mean((0, 1)), hi_raw=(pre > 255).mean((0, 1)))
    t0 = time.time(); out, info = M.detect(im, lw, return_all=True); dt = time.time() - t0
    c = EV.count(out, 0.0, boxes, classes)
    X = np.asarray(im, np.float64).reshape(-1, 3)[::9]
    return fid, dict(out=out, L_sensor=info['L_sensor'], par=info['par'], d0=info['d0'], nT=len(info['T']),
                     n_anchor=int((info['L_sensor'] >= 0).sum()), clip=clip, cov_ev=np.linalg.eigvalsh(np.cov(X.T)),
                     counts=(c['ap_miss'], c['at_miss'], c['fa']), assign=c['assign'], sec=dt)

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); fids = TS.all_fids()
    if len(sys.argv) > 2 and sys.argv[1] == '--frames': fids = sys.argv[2].split(','); vs = sys.argv[3:]
    else: vs = sys.argv[1:]
    with Pool(3) as pool:
        for v in vs:
            t0 = time.time(); res = dict(pool.map(one, [(v, f) for f in fids], chunksize=1))
            tot = np.sum([r['counts'] for r in res.values()], 0)
            pickle.dump(res, open('%s/%s.pkl' % (OUT, v), 'wb'))
            print(v, 'triple %d / %d / %d' % tuple(tot), '%.0f s' % (time.time() - t0), flush=True)
