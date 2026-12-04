"""E1 repro: run the delivered operator once in this (fresh) process. usage: python -I E1_repro_runone.py <mode> <out.npz>
mode: fNNNN (real frame) | zeros | noise | grey:fNNNN (lwir -> channel mean) | lw128:fNNNN (lwir all 128)."""
import sys, os, json, time, resource, traceback, importlib.util
import numpy as np
LAB = '/lab'
mode, out = sys.argv[1], sys.argv[2]
def frame(i):
    d = f'{LAB}/data/{i}'
    return np.load(f'{d}/rgb.npy'), np.load(f'{d}/lwir.npy'), json.load(open(f'{d}/frame.json'))
meta0 = {'rows': 512, 'cols': 640, 'month': 'January', 'time_of_day': 'noon'}
if mode == 'zeros':
    rgb = np.zeros((512, 640, 3), np.uint8); lwir = rgb.copy(); meta = meta0
elif mode == 'noise':
    g = np.random.default_rng(12345); rgb = g.integers(0, 256, (512, 640, 3), dtype=np.uint8); lwir = g.integers(0, 256, (512, 640, 3), dtype=np.uint8); meta = meta0
elif mode.startswith('grey:'):
    rgb, lwir, meta = frame(mode[5:]); m = np.round(lwir.astype(float).mean(2)).astype(np.uint8); lwir = np.repeat(m[:, :, None], 3, 2)
elif mode.startswith('lw128:'):
    rgb, lwir, meta = frame(mode[6:]); lwir = np.full_like(lwir, 128)
else:
    rgb, lwir, meta = frame(mode)
unit = {'id': 'unit', 'images': {'rgb': rgb, 'lwir': lwir}, 'meta': meta}
t0 = time.perf_counter()
spec = importlib.util.spec_from_file_location('final_operator_under_test', f'{LAB}/operators/final/operator.py')
op = importlib.util.module_from_spec(spec); spec.loader.exec_module(op)
t1 = time.perf_counter(); err = None
try:
    r = op.run(unit); mines = np.asarray(r['mines'], float).reshape(-1, 3); thr = float(r['threshold'])
except Exception:
    err = traceback.format_exc(); mines = np.zeros((0, 3)); thr = np.nan
t2 = time.perf_counter()
rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
np.savez(out, mines=mines, threshold=thr)
print(json.dumps(dict(mode=mode, import_s=round(t1 - t0, 2), run_s=round(t2 - t1, 2), peak_mb=round(rss), n_rows=len(mines),
                      n_ans=int((mines[:, 2] >= thr).sum()) if np.isfinite(thr) else None, threshold=thr,
                      max_score=float(mines[:, 2].max()) if len(mines) else None, error=err)))
