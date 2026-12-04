"""Reviewer E2 sensitivity helper: run ONE woman through ONE operator copy, in this fresh process.

Usage: python3 -P -B E2_sens_one.py VARIANT WOMAN
  operator copy : /tmp/reviewE2/sens/VARIANT/op   (made by E2_sens_setup.py; spec.json next to it)
  outputs       : /tmp/reviewE2/sens/VARIANT/outputs/WOMAN/<image>.npz  (mc, region_labels, region_scores, mc_threshold, region_threshold)
  log           : /tmp/reviewE2/sens/VARIANT/logs/WOMAN.json (time, cpu, peak memory, crash)
The unit is built as tools/README.md says: id "unit", images {name: array}, meta {name: json}; no target file is read.
The operator is loaded from its file under a unique module name (not 'operator', which is the stdlib module)."""
import os, sys
for k in ('OMP_NUM_THREADS', 'NUMBA_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[k] = '1'
import json, time, resource, traceback, importlib.util
V, W = sys.argv[1], sys.argv[2]
ROOT = '/tmp/reviewE2/sens'; LAB = '/lab'
OPDIR = f'{ROOT}/{V}/op'; OUT = f'{ROOT}/{V}/outputs/{W}'; LOGD = f'{ROOT}/{V}/logs'
os.makedirs(OUT, exist_ok=True); os.makedirs(LOGD, exist_ok=True)
sys.path.insert(0, OPDIR); sys.path.insert(1, f'{LAB}/tools/library')
import io
class Tee(io.TextIOBase):                      # the operator reports caught exceptions on stderr ("operator: ..."): keep them
    def __init__(self, s): self.s = s; self.buf = []
    def write(self, x): self.buf.append(x); return self.s.write(x)
    def flush(self): self.s.flush()
sys.stderr = Tee(sys.stderr)
import numpy as np
spec = json.load(open(f'{ROOT}/{V}/spec.json'))
log = dict(variant=V, woman=W, crash=None)
t0 = time.time(); c0 = time.process_time()
try:
    sp = importlib.util.spec_from_file_location(f'opfinal_{V.replace(".", "_").replace("-", "m")}', f'{OPDIR}/operator.py')
    op = importlib.util.module_from_spec(sp); sp.loader.exec_module(op)
    mods = {m: sys.modules[m] for m in ('detect', 'body', 'particles', 'groups', 'temporal', 'views', 'morpho')}
    mods['operator'] = op
    for m in mods.values():
        assert os.path.realpath(m.__file__).startswith(os.path.realpath(OPDIR) + '/'), m.__file__
    if spec.get('module') and not spec.get('name'):                 # code edit (FIELD_EDGE): the loaded module's file carries it
        src = open(mods[spec['module']].__file__).read()
        assert src.count("mode='constant', constant_values=False") == 1 and "mode='edge'" not in src
        log['constant'] = 'code edit in ' + spec['module']
    if spec.get('name'):
        got = getattr(mods[spec['module']], spec['name'])
        exp = eval(spec['value'], {'np': np})
        assert got == exp and type(got) == type(exp), (spec, got)
        log['constant'] = f"{spec['module']}.{spec['name']} = {got!r}"
    log['cache_flags'] = dict(body=mods['body'].CACHE, morpho=mods['morpho'].CACHE)
    names = sorted(f[:-4] for f in os.listdir(f'{LAB}/data/{W}') if f.endswith('.npy'))
    assert names == ['CC_prior', 'CC_recent', 'MLO_prior', 'MLO_recent'], names
    unit = dict(id='unit', images={n: np.load(f'{LAB}/data/{W}/{n}.npy') for n in names},
                meta={n: json.load(open(f'{LAB}/data/{W}/{n}.json')) for n in names})
    res = op.run(unit)
    for n in names:
        r = res[n]
        np.savez_compressed(f'{OUT}/{n}.npz', mc=np.asarray(r['mc']), region_labels=np.asarray(r['region_labels']),
                            region_scores=np.asarray(r['region_scores']), mc_threshold=np.asarray(r['mc_threshold']),
                            region_threshold=np.asarray(r['region_threshold']))
except Exception:
    log['crash'] = traceback.format_exc()
log['time_s'] = round(time.time()-t0, 1); log['cpu_s'] = round(time.process_time()-c0, 1)
log['peak_memory_mb'] = int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024)
err = ''.join(sys.stderr.buf)
log['operator_errors'] = [l for l in err.splitlines() if l.startswith('operator:')]
log['stderr_tail'] = err[-4000:]
json.dump(log, open(f'{LOGD}/{W}.json', 'w'), indent=1)
print(json.dumps({k: v for k, v in log.items() if k != 'crash'}), 'CRASH' if log['crash'] else 'ok')
