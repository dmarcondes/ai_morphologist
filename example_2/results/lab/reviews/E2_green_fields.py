"""E2 green: compare intermediate fields of model.statistics() between orig and a variant on a few frames.
python3 -I reviews/E2_green_fields.py VARIANT fid1,fid2,...  (lab root). Prints max |diff| / relative diffs of:
whitened channels (gauge-free: their Gram matrix over pixels and the structure-tensor trace), the w fields of
orientation_field / line_field, V and Th; and the share of pixels where w changes by > 0.01."""
import os, sys, importlib.util
for k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[k] = '1'
import numpy as np
from scipy import ndimage as ndi
ROOT = os.getcwd()
def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m; spec.loader.exec_module(m); return m
rn = _load('e2g_run', os.path.join(ROOT, 'reviews/E2_green_run.py')); M = rn.model; P = M.PARAMS
def fields(rgb):
    ch = M.colour_coordinates(rgb, P); e1, e2 = M.orientation_field(ch, P['sigma_v'], P['w_cap'])
    l1, l2 = M.line_field(ch, P['sigma_v'], P['w_cap'])
    Jtr = sum(ndi.gaussian_filter(c, 1.0, order=(1, 0)) ** 2 + ndi.gaussian_filter(c, 1.0, order=(0, 1)) ** 2 for c in ch)
    st = M.statistics(rgb, np.load(LW))
    return dict(ch=np.stack(ch, -1), Jtr=Jtr, we=np.hypot(e1, e2), wl=np.hypot(l1, l2), V=st['V'], Th=st['Th'])
v = sys.argv[1]
for fid in sys.argv[2].split(','):
    LW = os.path.join(ROOT, 'data', fid, 'lwir.npy'); rgb = np.load(os.path.join(ROOT, 'data', fid, 'rgb.npy'))
    a = fields(rgb); b = fields(rn.variant(v, rgb))
    G = lambda X: (X.reshape(-1, 3).astype(np.float64).T @ X.reshape(-1, 3)) / X.size * 3
    print(fid, v, 'Gram(ch) orig %s var %s' % (np.round(np.diag(G(a['ch'])), 4), np.round(np.diag(G(b['ch'])), 4)),
          '| Jtr rel %.2g' % (np.abs(a['Jtr'] - b['Jtr']).max() / a['Jtr'].max()),
          '| w_edge max %.3g share>0.01 %.4f' % (np.abs(a['we'] - b['we']).max(), (np.abs(a['we'] - b['we']) > 0.01).mean()),
          '| w_line max %.3g share>0.01 %.4f' % (np.abs(a['wl'] - b['wl']).max(), (np.abs(a['wl'] - b['wl']) > 0.01).mean()),
          '| V max %.3g mean %.3g | Th max %.3g' % (np.abs(a['V'] - b['V']).max(), np.abs(a['V'] - b['V']).mean(), np.abs(a['Th'] - b['Th']).max()), flush=True)
