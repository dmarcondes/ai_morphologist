"""E1 repro: diagnose the constant-lwir case (f0019 with lwir=128): thermal band-law tail fits."""
import importlib.util, numpy as np
LAB = '/lab'
spec = importlib.util.spec_from_file_location('m_under_test', f'{LAB}/operators/final/model.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
rgb = np.load(f'{LAB}/data/f0019/rgb.npy'); lw = np.full((512, 640, 3), 128, np.uint8)
V, Th = m.statistics(rgb, lw, m.PARAMS)
print('Th range', float(Th.min()), float(Th.max()), 'std', float(Th.std()))
L = m.BandLaw(Th, m.PARAMS)
for j, (v, fit) in enumerate(L.law): print('band', j, 'n', len(v), 'v[:3]', np.round(v[:3], 8), 'fit', fit)
