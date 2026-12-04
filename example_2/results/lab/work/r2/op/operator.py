"""Development operator of round 2: runs work/r2/pipe/m3.py with the configuration named by the environment variable
R2_CFG (a JSON file: {"P": {...}, "prior": "path.pkl" or null, "stats": "path.py:function" or null, "stages": 1,
"level2": true, "post": "path.py:function" or null}). Not the final operator."""
import os, sys, json, pickle, importlib.util
import numpy as np
_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m; spec.loader.exec_module(m); return m
m3 = _load(os.path.join(_ROOT, 'work', 'r2', 'pipe', 'm3.py'), 'r2_m3')
def _fn(spec):
    if not spec: return None
    path, fn = spec.split(':'); return getattr(_load(os.path.join(_ROOT, path), 'r2ext_' + os.path.basename(path)[:-3]), fn)
_C = json.load(open(os.path.join(_ROOT, os.environ.get('R2_CFG', 'work/r2/cfg/c1.json'))))
CFG = dict(P=dict(_C.get('P') or {}), prior=pickle.load(open(os.path.join(_ROOT, _C['prior']), 'rb')) if _C.get('prior') else None,
           stats_fn=_fn(_C.get('stats')), stages=_C.get('stages', 1), level2=_C.get('level2', True), post=_fn(_C.get('post')))
def run(unit):
    rows, _ = m3.detect(np.asarray(unit['images']['rgb']), np.asarray(unit['images']['lwir']), CFG)
    rows = rows[np.isfinite(rows).all(1)]
    return {'mines': rows[np.argsort(-rows[:, 2])][:5000].astype(float), 'threshold': 0.0}
