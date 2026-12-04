"""E2: dynamic check that the operator uses neither unit['meta'] nor unit['id'] and opens no file in data/.
Images are loaded first; then an audit hook records every file open; the operator is run with (a) the true unit,
(b) id='f0005' and wrong meta (noon, May), (c) a unit whose 'meta'/'id' raise on access.
OMP_NUM_THREADS=1 python3 -I -B reviews/E2_repro_noleak.py LAB_ROOT FID"""
import os, sys, json, importlib.util
root, fid = sys.argv[1], sys.argv[2]
import numpy as np
rgb = np.load(os.path.join(root, 'data', fid, 'rgb.npy')); lw = np.load(os.path.join(root, 'data', fid, 'lwir.npy'))
meta = json.load(open(os.path.join(root, 'data', fid, 'frame.json')))
opened = []
sys.addaudithook(lambda ev, a: opened.append(str(a[0])) if ev == 'open' else None)
sp = importlib.util.spec_from_file_location('op_final', os.path.join(root, 'operators/final/operator.py'))
op = importlib.util.module_from_spec(sp); sp.loader.exec_module(op)

class Trap(dict):
    def __getitem__(self, k):
        if k in ('meta', 'id'): raise RuntimeError('accessed ' + k)
        return dict.__getitem__(self, k)
    def get(self, k, d=None):
        if k in ('meta', 'id'): raise RuntimeError('accessed ' + k)
        return dict.get(self, k, d)

a = op.run({'id': 'unit', 'images': {'rgb': rgb, 'lwir': lw}, 'meta': meta})['mines']
b = op.run({'id': 'f0005', 'images': {'rgb': rgb, 'lwir': lw}, 'meta': dict(meta, month='May', time_of_day='noon')})['mines']
c = op.run(Trap(id='unit', images={'rgb': rgb, 'lwir': lw}, meta=meta))['mines']
o = np.load(os.path.join(root, 'organiser_runs/round_2/outputs', fid + '.npz'))['mines']
data_opens = [p for p in opened if os.path.join(root, 'data') in os.path.abspath(p) if not p.endswith('.npz') or True]
print(json.dumps(dict(fid=fid, a_eq_org=bool(np.array_equal(a, o)), b_eq_a=bool(np.array_equal(a, b)), trap_eq_a=bool(np.array_equal(a, c)),
                      n_opens_after_images_loaded=len(opened), opens_in_data=[p for p in opened if '/data/' in os.path.abspath(p)],
                      opens_outside_python_install=sorted(set(p for p in opened if not p.startswith(sys.prefix) and 'site-packages' not in p and 'python3' not in p))[:20])))
