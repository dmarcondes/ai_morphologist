"""Reviewer E2 sensitivity: make a FRESH copy of operators/final per variant with exactly one defining line edited, verify it.

Usage: python3 -P -B E2_sens_setup.py            (all variants)   |  ... VARIANT [VARIANT ...]
For each variant: copy -> /tmp/reviewE2/sens/<variant>/op ; replace the defining line (the old text must occur exactly once
in the file; the diff must be exactly that one line); write spec.json; snapshot every module-level constant and every
function default of the 8 modules in a fresh process and compare with the base copy: the only differences allowed are the
edited constant (and names derived from it at import, listed). READONLY=True makes the copy read-only as the sandbox mounts
it (numba cache off: every process recompiles, ~50 s CPU); READONLY=False (used after the first 18 base women, for speed on
the oversubscribed machine) leaves it writable so body/morpho njit(cache=CACHE) cache their compiled code in the copy."""
import os, sys, json, shutil, subprocess, difflib
ROOT = '/tmp/reviewE2/sens'; SRC = '/lab/operators/final'; ME = os.path.abspath(__file__)
# variant: (module, name, old text, new text, new value expression, derived names allowed to change)
VARIANTS = {
    'base': None,
    # FIELD_EDGE (asked by Reviewer E): a code edit, not a constant: the border of the analysed window counts as breast edge
    'FIELD_EDGE': ('detect', None, "np.pad(mm, 1, mode='edge')", "np.pad(mm, 1, mode='constant', constant_values=False)", None, []),
    'W_SE_4': ('detect', 'W_SE', 'W_SE = 5 ', 'W_SE = 4 ', '4', []),
    'W_SE_6': ('detect', 'W_SE', 'W_SE = 5 ', 'W_SE = 6 ', '6', []),
    'G0_2.5': ('body', 'G0', 'G0 = 3.0 ', 'G0 = 2.5 ', '2.5', ['body.tail.__defaults__']),
    'G0_3.5': ('body', 'G0', 'G0 = 3.0 ', 'G0 = 3.5 ', '3.5', ['body.tail.__defaults__']),
    'T0_3.5': ('particles', 'T0', 'T0 = 4.0\n', 'T0 = 3.5\n', '3.5', ['particles.tail_fit.__defaults__']),
    'T0_4.5': ('particles', 'T0', 'T0 = 4.0\n', 'T0 = 4.5\n', '4.5', ['particles.tail_fit.__defaults__']),
    'RLOC_15': ('groups', 'RLOC', 'RLOC = 20.0 ', 'RLOC = 15.0 ', '15.0', []),
    'Q_NEW_3of65': ('temporal', 'Q_NEW', 'Q_NEW = 1.5/65 ', 'Q_NEW = 3/65 ', '3/65', []),
    'H1_1.0': ('detect', 'H1', 'H1 = 1.5 ', 'H1 = 1.0 ', '1.0', []),
    'H1_2.0': ('detect', 'H1', 'H1 = 1.5 ', 'H1 = 2.0 ', '2.0', []),
    'RING_345': ('detect', '_RING', '_RING = (4.0, 5.0, 6.0)', '_RING = (3.0, 4.0, 5.0)', '(3.0, 4.0, 5.0)', ['detect._DY', 'detect._DX']),
    'RING_567': ('detect', '_RING', '_RING = (4.0, 5.0, 6.0)', '_RING = (5.0, 6.0, 7.0)', '(5.0, 6.0, 7.0)', ['detect._DY', 'detect._DX']),
    'LEVELS_2': ('temporal', 'LEVELS', 'LEVELS = (float(np.log(7.0)), 0.0, -1.5)', 'LEVELS = (float(np.log(7.0)), 0.0)',
                 '(float(np.log(7.0)), 0.0)', []),
    'MARGIN_1.5': ('detect', 'MARGIN_MM', 'MARGIN_MM = 2.0 ', 'MARGIN_MM = 1.5 ', '1.5', []),
    'MARGIN_3.0': ('detect', 'MARGIN_MM', 'MARGIN_MM = 2.0 ', 'MARGIN_MM = 3.0 ', '3.0', []),
}
ORDER = list(VARIANTS)
READONLY = False

SNAP = r'''
import sys, os, json, types, importlib.util
OPDIR = sys.argv[1]; sys.path.insert(0, OPDIR)
import numpy as np
sp = importlib.util.spec_from_file_location('opfinal_snap', OPDIR + '/operator.py'); op = importlib.util.module_from_spec(sp); sp.loader.exec_module(op)
mods = {m: sys.modules[m] for m in ('detect', 'body', 'particles', 'groups', 'temporal', 'views', 'morpho')}; mods['operator'] = op
def ser(v):
    if isinstance(v, np.ndarray): return 'ndarray' + repr(v.tolist())
    if isinstance(v, dict): return '{' + ', '.join(repr(k) + ': ' + ser(x) for k, x in v.items()) + '}'
    if isinstance(v, (tuple, list)): return type(v).__name__ + '(' + ', '.join(ser(x) for x in v) + ')'
    return type(v).__name__ + ':' + repr(v)
out = {}
for mn, m in mods.items():
    assert os.path.realpath(m.__file__).startswith(os.path.realpath(OPDIR) + '/'), m.__file__
    for k, v in vars(m).items():
        if k.startswith('__') or isinstance(v, types.ModuleType): continue
        if callable(v) and hasattr(v, '__module__') and getattr(v, '__module__', None) in (mn, op.__name__):
            fn = getattr(v, 'py_func', v)
            d = getattr(fn, '__defaults__', None)
            if d is not None: out[mn + '.' + k + '.__defaults__'] = ser(d)
            continue
        if isinstance(v, (int, float, str, bool, tuple, list, dict, np.ndarray, np.generic)) or v is None:
            out[mn + '.' + k] = ser(v)
print(json.dumps(out))
'''


def snapshot(opdir):
    r = subprocess.run([sys.executable, '-P', '-B', '-c', SNAP, opdir], capture_output=True, text=True, cwd='/tmp',
                       env=dict(os.environ, OMP_NUM_THREADS='1', NUMBA_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1'))
    if r.returncode: raise SystemExit(r.stderr)
    return json.loads(r.stdout)


def make(v):
    d = f'{ROOT}/{v}'; op = f'{d}/op'
    if os.path.exists(op):
        subprocess.run(['chmod', '-R', 'u+w', op]); shutil.rmtree(op)
    os.makedirs(d, exist_ok=True); shutil.copytree(SRC, op)
    spec = VARIANTS[v]; rep = dict(variant=v)
    if spec:
        mod, name, old, new, val, derived = spec
        f = f'{op}/{mod}.py'; txt = open(f).read()
        assert txt.count(old) == 1, (v, old, txt.count(old))
        new_txt = txt.replace(old, new); open(f, 'w').write(new_txt)
        diff = [l for l in difflib.unified_diff(txt.splitlines(), new_txt.splitlines(), lineterm='', n=0) if l[:1] in '+-' and l[:3] not in ('+++', '---')]
        assert len(diff) == 2, diff
        rep.update(module=mod, name=name, value=val, derived=derived, diff=diff)
    for fn in os.listdir(SRC):
        if spec is None or fn != f'{spec[0]}.py':
            assert open(f'{SRC}/{fn}', 'rb').read() == open(f'{op}/{fn}', 'rb').read(), fn
    if READONLY: subprocess.run(['chmod', '-R', 'a-w', op], check=True)
    snap = snapshot(op); json.dump(snap, open(f'{d}/constants.json', 'w'), indent=0)
    if v != 'base':
        base = json.load(open(f'{ROOT}/base/constants.json'))
        changed = sorted(k for k in set(base) | set(snap) if base.get(k) != snap.get(k))
        if spec[1] is None: assert changed == [], (v, changed)        # code edit: no constant may change
        else:
            key = f'{spec[0]}.{spec[1]}'
            assert key in changed, (v, changed)
            assert set(changed) <= {key, *spec[5]}, (v, changed)
        rep['constants_changed'] = {k: [base.get(k), snap.get(k)] for k in changed}
    else:
        assert snap['body.CACHE'] == snap['morpho.CACHE'] == f'bool:{not READONLY}'
    rep['n_constants_compared'] = len(snap)
    json.dump(dict(module=spec[0] if spec else None, name=spec[1] if spec else None, value=spec[4] if spec else None),
              open(f'{d}/spec.json', 'w'))
    json.dump(rep, open(f'{d}/setup.json', 'w'), indent=1)
    print(json.dumps(rep))


if __name__ == '__main__':
    todo = sys.argv[1:] or ORDER
    if 'base' not in todo and not os.path.exists(f'{ROOT}/base/constants.json'): todo = ['base'] + todo
    for v in todo: make(v)
