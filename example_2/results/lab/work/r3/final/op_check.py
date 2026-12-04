"""Run an operator directory as the harness of PROBLEM.md would: one process, a few frames, plus degenerate inputs.
python3 work/r2/pipe/op_check.py OPDIR   (prints time per frame, peak memory, outputs on degenerate inputs)"""
import os, sys, time, resource, importlib.util, json, numpy as np
_ms = importlib.util.spec_from_file_location('model_under_check', os.path.join(os.path.abspath(sys.argv[1]), 'model.py')); _mm = importlib.util.module_from_spec(_ms); _ms.loader.exec_module(_mm)
opdir = os.path.abspath(sys.argv[1]); sp = importlib.util.spec_from_file_location('op_under_check', os.path.join(opdir, 'operator.py'))
op = importlib.util.module_from_spec(sp); sp.loader.exec_module(op)
def unit(rgb, lw, meta=None): return {'images': {'rgb': rgb, 'lwir': lw}, 'metadata': meta or {'month': 'January', 'time_of_day': 'noon'}}
ts = []
for f in ['f0005', 'f0040', 'f0100', 'f0150', 'f0165', 'f0195', 'f0210']:
    rgb = np.load('data/%s/rgb.npy' % f); lw = np.load('data/%s/lwir.npy' % f); t = time.time(); r = op.run(unit(rgb, lw)); ts.append(time.time() - t)
    m = r['mines']; assert m.ndim == 2 and m.shape[1] == 3 and np.isfinite(m).all(); print(f, 'answers %d of %d rows, %.1f s' % ((m[:, 2] >= r['threshold']).sum(), len(m), ts[-1]))
print('time per frame: median %.1f s, max %.1f s; peak memory %.2f GB' % (np.median(ts), max(ts), resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6))
rgb = np.load('data/f0100/rgb.npy'); lw = np.load('data/f0100/lwir.npy'); rng = np.random.default_rng(0)
cases = {'constant visible': (np.full_like(rgb, 128), lw), 'constant thermal': (rgb, np.full_like(lw, 90)), 'both constant': (np.full_like(rgb, 0), np.full_like(lw, 0)),
         'noise in both': (rng.integers(0, 256, rgb.shape, dtype=np.uint8), rng.integers(0, 256, lw.shape, dtype=np.uint8)), 'saturated visible': (np.full_like(rgb, 255), lw),
         'grey thermal': (rgb, np.repeat(lw.mean(2, keepdims=True).astype(np.uint8), 3, 2)), 'thermal as float': (rgb, lw.astype(np.float32))}
for nm, (a, b) in cases.items():
    r = op.run(unit(a, b)); m = r['mines']; print('%-18s rows %d, answers %d, max score %s' % (nm, len(m), (m[:, 2] >= r['threshold']).sum() if len(m) else 0, ('%.1f' % m[:, 2].max()) if len(m) else '-'))
for nm, (a, b) in cases.items():      # the same inputs through model.detect directly: does any raise (operator.run would answer nothing)?
    try: _mm.detect(a, b); print('%-18s no exception' % nm)
    except Exception as e: print('%-18s EXCEPTION %r' % (nm, e))
