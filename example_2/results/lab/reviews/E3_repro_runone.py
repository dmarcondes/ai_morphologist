"""E3 item 7 (one fresh process): load operators/final/operator.py by path (its directory is NOT put on sys.path),
run run(unit) on one frame with unit = {"id": "unit", "images": {...}, "meta": ...}; meta is the true frame.json or a
poisoned dict subclass (empty, every accessor raises and is recorded). Writes /tmp/revE3/repro/det/<frame>_<tag>.npz
and prints a JSON line with time, peak memory and the accesses recorded on unit and meta.
usage: python3 -B -I E3_repro_runone.py FRAME true|poison TAG"""
import os, sys, json, time, resource, importlib.util
t_start = time.time()
import numpy as np
LAB = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
f, mode, tag = sys.argv[1], sys.argv[2], sys.argv[3]
ACC = []


class Poison(dict):
    def _no(self, *a, **k):
        ACC.append('meta'); raise RuntimeError('meta accessed')
    __getitem__ = get = keys = items = values = __iter__ = __contains__ = __len__ = copy = pop = setdefault = __eq__ = _no


class Watch(dict):
    def __getitem__(self, k):
        ACC.append('unit[%r]' % k); return dict.__getitem__(self, k)

    def get(self, k, d=None):
        ACC.append('unit.get(%r)' % k); return dict.get(self, k, d)


d = os.path.join(LAB, 'data', f)
rgb = np.load(os.path.join(d, 'rgb.npy')); lwir = np.load(os.path.join(d, 'lwir.npy'))
meta = json.load(open(os.path.join(d, 'frame.json'))) if mode == 'true' else Poison()
unit = Watch(id='unit', images={'rgb': rgb, 'lwir': lwir}, meta=meta)
t0 = time.time()
sp = importlib.util.spec_from_file_location('e3_final_operator', os.path.join(LAB, 'operators', 'final', 'operator.py'))
op = importlib.util.module_from_spec(sp); sp.loader.exec_module(op)
t1 = time.time()
out = op.run(unit)
t2 = time.time()
mines = np.asarray(out['mines']); thr = out['threshold']
os.makedirs('/tmp/revE3/repro/det', exist_ok=True)
np.savez('/tmp/revE3/repro/det/%s_%s.npz' % (f, tag), mines=mines, threshold=thr)
print(json.dumps(dict(frame=f, mode=mode, tag=tag, import_s=round(t1 - t0, 2), run_s=round(t2 - t1, 2), process_s=round(t2 - t_start, 2),
                      peak_rss_mb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1), rows=int(len(mines)),
                      answers=int((mines[:, 2] >= thr).sum()) if len(mines) else 0, accesses=ACC,
                      sys_path_has_operator_dir=any(os.path.abspath(p) == os.path.join(LAB, 'operators', 'final') for p in sys.path),
                      threads_env={k: os.environ.get(k) for k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'NUMBA_NUM_THREADS']})))
