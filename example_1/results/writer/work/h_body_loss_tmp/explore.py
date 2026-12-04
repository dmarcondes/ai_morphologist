import os, sys, json, pickle
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ['NUMBA_CACHE_DIR'] = os.path.join(HERE, 'numba_cache'); sys.dont_write_bytecode = True
ROOT = '/lab_writer'
OPD = ROOT+'/writer/work/variants/lab'
sys.path.insert(0, OPD); sys.path.insert(0, HERE)
import numpy as np
import detect, morpho, body, particles
from front import front
C = detect.C

case = sys.argv[1:5]; w, n, Y, X = case[0], case[1], float(case[2]), float(case[3])
a = np.load(f'{ROOT}/data/{w}/{n}.npy'); px = json.load(open(f'{ROOT}/data/{w}/{n}.json'))['pixel_size_mm']
out, geo, I = front(a, px, detect, morpho, body)
o, S, ib = particles.objects(out, geo)
z = pickle.load(open(f'{ROOT}/writer/work/runs/lab/{w}/internals.pkl', 'rb'))[n]
print('objects equal saved:', o.shape == z['o'].shape and np.allclose(o, z['o'], equal_nan=True), np.allclose(S, z['S']))
pickle.dump(dict(out=out, geo=geo, I={k: v for k, v in I.items() if k not in ('oct',)}, octs=I['oct']), open(f'{HERE}/{w}_{n}.pkl', 'wb'))
print('done')
