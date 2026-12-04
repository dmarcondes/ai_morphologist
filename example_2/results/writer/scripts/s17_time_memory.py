"""Time and peak memory of writer/operator/operator.py run(unit) on one frame in a fresh process with one thread, as the
organiser runs it (unit id 'unit', no targets). usage: s17_time_memory.py <operator dir> <frame>"""
import os, sys, time, resource, json
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[v] = '1'
import numpy as np, importlib.util
op, f = sys.argv[1], sys.argv[2]; root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
spec = importlib.util.spec_from_file_location('writer_operator', os.path.join(op, 'operator.py')); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
unit = dict(id='unit', images=dict(rgb=np.load(f'{root}/data/{f}/rgb.npy'), lwir=np.load(f'{root}/data/{f}/lwir.npy')), meta=json.load(open(f'{root}/data/{f}/frame.json')))
t0 = time.time(); out = m.run(unit); dt = time.time() - t0
print('%s: %.1f s, peak memory %.0f MB, rows %d, answers %d, threshold %s, shape ok %s' % (f, dt, resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, len(out['mines']), (out['mines'][:, 2] >= out['threshold']).sum(), out['threshold'], out['mines'].ndim == 2 and out['mines'].shape[1] == 3))
