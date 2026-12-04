"""Common helpers for the P2 thermal measurements (read-only use of the lab). Outputs under /tmp/p2/thermal/."""
import os, sys, json, importlib.util
for k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'NUMBA_NUM_THREADS']: os.environ.setdefault(k, '1')
import numpy as np
ROOT = '/lab'
OUT = '/tmp/p2/thermal'
sys.dont_write_bytecode = True

def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); sys.modules[name] = m; spec.loader.exec_module(m); return m

_OP = None
def op():
    global _OP
    if _OP is None: _OP = _load(ROOT + '/operators/final/operator.py', 'p2t_final_operator')
    return _OP
_TS = None
def ts():
    global _TS
    if _TS is None: _TS = _load(ROOT + '/work/r2/tests/testsets.py', 'p2t_testsets')
    return _TS
_MD = None
def model():
    return op().model

def load(fid):
    d = f'{ROOT}/data/{fid}'
    t = np.load(d + '/frame_target.npz', allow_pickle=True)
    return (np.load(d + '/rgb.npy'), np.load(d + '/lwir.npy'), np.asarray(t['boxes'], int).reshape(-1, 4),
            np.array([str(c) for c in t['classes']]), json.load(open(d + '/frame.json')))

def run_op(rgb, lwir, meta):
    r = op().run({'id': 'unit', 'images': {'rgb': rgb, 'lwir': lwir}, 'meta': meta})
    return np.asarray(r['mines'], float).reshape(-1, 3), float(r['threshold'])

def match(boxes, pts, tol=2):
    """copy of reviews/P2_panel.py match (greedy by score)"""
    order = np.argsort(-pts[:, 2]) if len(pts) else []
    tfound = -np.ones(len(boxes), int); pused = -np.ones(len(pts), int)
    for i in order:
        y, x = pts[i, :2]
        for j, b in enumerate(boxes):
            if tfound[j] < 0 and b[0]-tol <= y <= b[2]+tol and b[1]-tol <= x <= b[3]+tol:
                tfound[j] = i; pused[i] = j; break
    return tfound, pused

def session(fid):
    i = int(fid[1:]); return 'morning' if i <= 75 else ('noon' if i <= 158 else 'afternoon')

def fids(): return ['f%04d' % i for i in range(1, 218)]
