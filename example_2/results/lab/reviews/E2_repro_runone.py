"""E2: run operators/final/operator.py on one frame in this (fresh) process, as the organiser does, and compare with
organiser_runs/round_2/outputs/<fid>.npz.   Launched by reviews/E2_repro_determinism.sh:
  OMP_NUM_THREADS=1 ... python3 -I -B reviews/E2_repro_runone.py LAB_ROOT FID  -> one line of JSON on stdout
unit = {'id': 'unit', 'images': {'rgb', 'lwir'}, 'meta': data/<fid>/frame.json}. Nothing is written in the lab."""
import os, sys, json, time, resource, importlib.util
root, fid = sys.argv[1], sys.argv[2]
import numpy as np
rgb = np.load(os.path.join(root, 'data', fid, 'rgb.npy')); lw = np.load(os.path.join(root, 'data', fid, 'lwir.npy'))
meta = json.load(open(os.path.join(root, 'data', fid, 'frame.json')))
unit = {'id': 'unit', 'images': {'rgb': rgb, 'lwir': lw}, 'meta': meta}
t0 = time.time(); c0 = time.process_time()
sp = importlib.util.spec_from_file_location('op_final', os.path.join(root, 'operators/final/operator.py'))
op = importlib.util.module_from_spec(sp); sp.loader.exec_module(op)
out = op.run(unit)
dt = time.time() - t0; cpu = time.process_time() - c0
rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0  # MB (Linux: kB)
o = np.load(os.path.join(root, 'organiser_runs/round_2/outputs', fid + '.npz'))
m = np.asarray(out['mines']); om = o['mines']
ident = bool(m.shape == om.shape and m.dtype == om.dtype and np.array_equal(m, om) and m.tobytes() == om.tobytes())
print(json.dumps(dict(fid=fid, tod=meta['time_of_day'], n=int(len(m)), identical=ident,
                      thr_identical=float(out['threshold']) == float(o['threshold']), time_s=round(dt, 2), cpu_s=round(cpu, 2),
                      peak_rss_mb=round(rss, 1), dtype=str(m.dtype), org_dtype=str(om.dtype))))
