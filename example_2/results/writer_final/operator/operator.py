"""Final operator (the lab's round-3 operator as corrected by the writer; writer/CHANGES.md lists the three changes).
run(unit) -> {'mines': (n, 3) rows [y, x, score], 'threshold': float}.
score = posterior log-odds that an object is a mine, with the number of mines of the frame integrated out;
threshold 0 = probability 1/2. All steps are in model.py (same directory), which depends only on numpy and scipy.
unit['meta'] is not used. If the model raises on a frame the answer is empty: no mine is claimed without evidence
(inputs tried: writer/scripts/s18_degenerate.py)."""
import os, sys, importlib.util
import numpy as np

def _load(name):
    # helper modules are loaded by path; the operator directory is not put on sys.path
    # (a file called operator.py there would shadow the standard library module of that name)
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), name + '.py')
    spec = importlib.util.spec_from_file_location('mines_final_' + name, path)
    m = importlib.util.module_from_spec(spec); sys.modules['mines_final_' + name] = m; spec.loader.exec_module(m)
    return m

model = _load('model')

def run(unit):
    rgb = np.asarray(unit['images']['rgb']); lwir = np.asarray(unit['images']['lwir'])
    try:
        ob = model.detect(rgb, lwir)
        mines = ob[:, :3].astype(float)
        mines = mines[np.isfinite(mines).all(1)][:5000]
    except Exception:
        mines = np.zeros((0, 3))
    return {'mines': mines.reshape(-1, 3), 'threshold': float(model.PARAMS['threshold'])}
