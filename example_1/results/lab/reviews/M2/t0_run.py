# Reviewer M2 (T0 task): copy of work/scripts/r2_run.py; only change: output to /tmp/M2/t0/out_<tag>/<w>.pkl instead of work/r2/out_<tag>.
# r2_run.py tag grtag w [opdir=operators/r2] [module.NAME=value ...] : the operator of opdir on woman w with the grain tables read from
# work/r2/gr_<grtag>/<w>.pkl (written by r2_grains.py; grtag '-' = compute them) -> work/r2/out_<tag>/<w>.pkl in the format of final_run.py.
# trim=16: K6, the images without their first 16 rows. module.NAME=value sets a constant of a module of the operator (e.g. groups.RLOC=15, operator.E_SINGLE=0.9) for sensitivity runs.
import sys, os, json, time, pickle, resource, importlib, numpy as np
from scipy import ndimage as ndi
tag, grtag, w = sys.argv[1:4]
opdir = 'operators/r2'; sets = []; trim = 0
for v in sys.argv[4:]:
    if v.startswith('opdir='): opdir = v[6:]
    elif v.startswith('trim='): trim = int(v[5:])      # K6: the images without their first `trim` rows (answers reported in the full image's rows)
    else: sets.append(v)
sys.path.insert(0, opdir)
import importlib.util, importlib.abc, importlib.machinery, re
PATCH = {}                              # module -> [(NAME, value text)]: the constant's defining line is rewritten in the source before the
for kv in sets:                         # module is compiled, exactly as if the file had been edited (defaults bound at definition included)
    k, v = kv.split('=', 1); mod, name = k.split('.'); PATCH.setdefault(mod, []).append((name, v))
class _L(importlib.machinery.SourceFileLoader):
    def get_code(self, fullname):
        src = open(self.path).read()
        for name, v in PATCH.get(os.path.basename(self.path)[:-3], []):
            src, n = re.subn(rf'(?m)^{name}\s*=[^\n]*$', f'{name} = {v}', src, count=1)
            if n != 1: raise KeyError(f'{name} not defined at top level of {self.path}')
        return compile(src, self.path, 'exec')
class _F(importlib.abc.MetaPathFinder):
    def find_spec(self, name, path, target=None):
        f = f'{opdir}/{name}.py'
        return importlib.util.spec_from_file_location(name, f, loader=_L(name, f)) if (name in PATCH and os.path.exists(f)) else None
sys.meta_path.insert(0, _F())
spec = importlib.util.spec_from_file_location('r2_operator', f'{opdir}/operator.py', loader=_L('r2_operator', f'{opdir}/operator.py'))
op = importlib.util.module_from_spec(spec); spec.loader.exec_module(op)
for mod, L in PATCH.items():            # check: the constant has the value asked for in the module the operator uses
    M = op if mod == 'operator' else sys.modules[mod]
    for name, v in L: assert getattr(M, name) == eval(v), (mod, name, getattr(M, name), v)
IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']
unit = dict(id='unit', images={im: np.load(f'data/{w}/{im}.npy')[trim:] for im in IM}, meta={im: json.load(open(f'data/{w}/{im}.json')) for im in IM})
for im in IM:
    if 'rows' in unit['meta'][im]: unit['meta'][im]['rows'] -= trim
if grtag != '-':
    G = pickle.load(open(f'work/r2/gr_{grtag}/{w}.pkl', 'rb')); byid = {id(unit['images'][im]): im for im in IM}
    def cached(a, px=0.07):
        for im in IM:
            if a is unit['images'][im] or (a.shape == unit['images'][im].shape and np.shares_memory(a, unit['images'][im])): return G[im]
        raise KeyError('image not in cache')
    op.grains = cached
t0 = time.time(); out = op.run(unit); dt = time.time()-t0
res = {}
for im in IM:
    o = out[im]; lab = o['region_labels']; n = int(lab.max())
    cen = ndi.center_of_mass(lab > 0, lab, range(1, n+1)) if n else []
    mc = np.asarray(o['mc'], float).reshape(-1, 3).copy(); mc[:, 0] += trim
    res[im] = dict(regs=[(c[0]+trim, c[1], float(o['region_scores'][k])) for k, c in enumerate(cen)], mc=mc, mc_threshold=o['mc_threshold'], region_threshold=o['region_threshold'])
res['groups'] = dict(op.INFO); res['time'] = dt; res['maxrss_gb'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6
res['log'] = dict(getattr(op, 'LOG', {}))
res['dismissed'] = dict(getattr(op, 'DISMISSED', {}))
os.makedirs(f'/tmp/M2/t0/out_{tag}', exist_ok=True)
pickle.dump(res, open(f'/tmp/M2/t0/out_{tag}/{w}.pkl', 'wb'))
print(tag, w, 'time %.0f s' % dt, 'regions', {im: len(res[im]['regs']) for im in IM}, flush=True)
