"""Reviewer M r3, JPEG task 1: the 8-px lattice in the first-order orientation field (whiten + structure tensor at
sigma_v as operators/final/model.py orientation_field; w = -ln(1 - rank01(tr) + 1e-6) UNCAPPED; theta = gradient
orientation, 0 deg = gradient along x (vertical edge), 90 deg = gradient along y (horizontal edge)).
Frames FIDS[::7][:30], as given and after work/r2/tests/testsets.py visible('vis_jpeg'). -> /tmp/revM3/jpeg/field.pkl"""
import os, sys, pickle
for k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[k] = '1'
import numpy as np, importlib.util
from scipy import ndimage as ndi
ROOT = '/lab'; OUT = '/tmp/revM3/jpeg'
def load(path, name):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sys.modules[name] = m; sp.loader.exec_module(m); return m
M = load(ROOT + '/operators/final/model.py', 'm3jf_model'); TS = load(ROOT + '/work/r2/tests/testsets.py', 'm3jf_ts')
FR = ['f%04d' % i for i in range(1, 218)][::7][:30]
WB = [(0, 1), (1, 2), (2, 4), (4, 99)]
def field(rgb):
    Y = M.whiten(rgb); Jxx = Jyy = Jxy = 0; s = M.PARAMS['sigma_v']
    for c in range(3):
        gy = ndi.gaussian_filter(Y[..., c], s, order=(1, 0)); gx = ndi.gaussian_filter(Y[..., c], s, order=(0, 1))
        Jxx = Jxx + gx * gx; Jyy = Jyy + gy * gy; Jxy = Jxy + gx * gy
    tr = Jxx + Jyy; w = -np.log(1 - M.rank01(tr) + 1e-6); th = 0.5 * np.degrees(np.arctan2(2 * Jxy, Jxx - Jyy))   # (-90, 90]
    return th, w
def acc(th, w, A):
    H, W = th.shape; b = np.floor((th + 90 + 5.625) / 11.25).astype(int) % 16     # bin 0 centred at -90 (=90), bin 8 at 0
    py = (np.arange(H) % 8)[:, None] * np.ones((1, W), int); px = np.ones((H, 1), int) * (np.arange(W) % 8)[None]
    p16y = (np.arange(H) % 16)[:, None] * np.ones((1, W), int); p16x = np.ones((H, 1), int) * (np.arange(W) % 16)[None]
    ax0 = np.abs(th) < 11; ax90 = np.abs(th) > 79
    for i, (lo, hi) in enumerate(WB):
        m = (w >= lo) & (w < hi); A['hist'][i] += np.bincount(b[m], minlength=16)
    for key, m in (('all', np.ones_like(w, bool)), ('w<2', w < 2), ('w>=4', w >= 4)):
        ph = (py * 8 + px)[m]
        A['n'][key] += np.bincount(ph, minlength=64); A['sw'][key] += np.bincount(ph, weights=w[m], minlength=64)
        A['a0'][key] += np.bincount(ph, weights=ax0[m].astype(float), minlength=64); A['a90'][key] += np.bincount(ph, weights=ax90[m].astype(float), minlength=64)
        ph16 = (p16y * 16 + p16x)[m]; A['n16'][key] += np.bincount(ph16, minlength=256); A['sw16'][key] += np.bincount(ph16, weights=w[m], minlength=256)
def newA():
    K = ['all', 'w<2', 'w>=4']
    return dict(hist=np.zeros((4, 16)), n={k: np.zeros(64) for k in K}, sw={k: np.zeros(64) for k in K}, a0={k: np.zeros(64) for k in K},
                a90={k: np.zeros(64) for k in K}, n16={k: np.zeros(256) for k in K}, sw16={k: np.zeros(256) for k in K})
if __name__ == '__main__':
    R = {'given': newA(), 'jpeg': newA()}
    for f in FR:
        rgb = np.load(ROOT + '/data/%s/rgb.npy' % f)
        for nm, im in (('given', rgb), ('jpeg', TS.visible('vis_jpeg', rgb))):
            th, w = field(im); acc(th, w, R[nm])
        print(f, flush=True)
    R['frames'] = FR; pickle.dump(R, open(OUT + '/field.pkl', 'wb'))
