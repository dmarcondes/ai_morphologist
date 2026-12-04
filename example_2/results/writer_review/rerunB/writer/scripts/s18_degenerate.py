"""run(unit) of the writer's operator on degenerate inputs: must return a valid answer (possibly empty) and never raise."""
import os, sys, json, importlib.util
import numpy as np
root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); op = os.path.join(root, 'writer/operator')
spec = importlib.util.spec_from_file_location('writer_operator', os.path.join(op, 'operator.py')); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
rng = np.random.default_rng(0); rgb = np.load(f'{root}/data/f0100/rgb.npy'); lw = np.load(f'{root}/data/f0100/lwir.npy'); meta = dict(rows=512, cols=640, month='May', time_of_day='noon')
grey = np.repeat(lw.astype(float).mean(2).astype(np.uint8)[..., None], 3, 2)
cases = dict(black=(np.zeros_like(rgb), np.zeros_like(lw)), white=(np.full_like(rgb, 255), np.full_like(lw, 255)), noise=(rng.integers(0, 256, rgb.shape, dtype=np.uint8), rng.integers(0, 256, lw.shape, dtype=np.uint8)),
             rgb_constant=(np.full_like(rgb, 100), lw), lwir_constant=(rgb, np.full_like(lw, 100)), lwir_grey=(rgb, grey), lwir_two_levels=(rgb, (lw > 128).astype(np.uint8) * 255),
             rgb_saturated=(np.where(rgb > 100, 255, 0).astype(np.uint8), lw), real=(rgb, lw))
for k, (a, b) in cases.items():
    out = m.run(dict(id='unit', images=dict(rgb=a, lwir=b), meta=meta)); mm = out['mines']
    print('%-16s rows %4d  answers %3d  finite %s  shape ok %s' % (k, len(mm), (mm[:, 2] >= out['threshold']).sum() if len(mm) else 0, bool(np.isfinite(mm).all()), mm.ndim == 2 and mm.shape[1] == 3))
