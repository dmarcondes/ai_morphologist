"""Run operators/final/model.py with return_all on all 217 frames; store out + info in /tmp/revM3/info.pkl (4 procs)."""
import os
os.environ['OMP_NUM_THREADS'] = '1'
import sys, pickle, importlib.util, numpy as np
from multiprocessing import Pool
LAB = '/lab'

def load():
    sp = importlib.util.spec_from_file_location('m3_final_model', LAB + '/operators/final/model.py')
    m = importlib.util.module_from_spec(sp); sys.modules[sp.name] = m; sp.loader.exec_module(m); return m

M = None
def one(f):
    global M
    if M is None: M = load()
    rgb = np.load(f'{LAB}/data/{f}/rgb.npy'); lw = np.load(f'{LAB}/data/{f}/lwir.npy')
    out, info = M.detect(rgb, lw, M.PARAMS, True)
    keep = {k: info[k] for k in ('T', 'U', 'Lc', 'owner', 'decider', 'pos', 'L_sensor', 'r', 'd0', 'p_pattern', 'order', 'obj')}
    par = info['par']
    keep['par_a'] = np.asarray(par.get('a')); keep['par_q'] = np.asarray(par.get('q'))
    keep['par_keys'] = list(par.keys())
    return f, out, keep

if __name__ == '__main__':
    fids = sorted(d for d in os.listdir(LAB + '/data') if d.startswith('f'))
    with Pool(4) as p:
        res = p.map(one, fids, chunksize=1)
    os.makedirs('/tmp/revM3', exist_ok=True)
    pickle.dump({f: (o, k) for f, o, k in res}, open('/tmp/revM3/info.pkl', 'wb'))
    print('done', len(res))
