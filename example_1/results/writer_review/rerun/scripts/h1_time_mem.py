"""H1 item 10: wall time and peak memory per woman from organiser_run/logs/*.json (time_s, peak_memory_mb) and from
<runs_dir>/*/internals.pkl (time, maxrss_mb). Prints min, median, max (and which woman) for each.
usage: python3 -B h1_time_mem.py <organiser_logs_dir> <runs_dir>"""
import sys, os, glob, json, pickle
import numpy as np


def summ(name, d):
    ws = sorted(d); v = np.array([d[w] for w in ws], float)
    i0, i1 = int(np.argmin(v)), int(np.argmax(v))
    print(f'  {name}: n={len(v)} min {v.min():.1f} ({ws[i0]}), median {np.median(v):.1f}, max {v.max():.1f} ({ws[i1]}), mean {v.mean():.1f}')


logs, runs = sys.argv[1], sys.argv[2]
t, m = {}, {}
for f in sorted(glob.glob(os.path.join(logs, 'w*.json'))):
    z = json.load(open(f)); w = os.path.basename(f)[:-5]; t[w] = z['time_s']; m[w] = z['peak_memory_mb']
print('organiser_run logs:', logs)
summ('wall time s (time_s)', t); summ('peak memory MB (peak_memory_mb)', m)
t2, m2 = {}, {}
for f in sorted(glob.glob(os.path.join(runs, 'w*', 'internals.pkl'))):
    z = pickle.load(open(f, 'rb')); w = os.path.basename(os.path.dirname(f)); t2[w] = z['time']; m2[w] = z['maxrss_mb']
print('internals:', runs)
summ('time s (time)', t2); summ('maxrss MB (maxrss_mb)', m2)
print('per woman: woman org_time_s org_peak_mb int_time_s int_maxrss_mb')
for w in sorted(set(t) | set(t2)):
    print(f'  {w} {t.get(w, float("nan")):7.1f} {m.get(w, float("nan")):7.0f} {t2.get(w, float("nan")):7.1f} {m2.get(w, float("nan")):7.0f}')
