"""Referee M2: recompute AP missed / AT missed / on no box along the threshold from the organiser's outputs."""
import sys, glob, os
import numpy as np
LAB = '/lab'
sys.path.insert(0, LAB + '/work/lib')
from evalmines import count
thrs = [3, 2, 1.5, 1, 0.5, 0, -0.5, -1]
tot = {t: [0, 0, 0] for t in thrs}
files = sorted(glob.glob(LAB + '/organiser_runs/round_2/outputs/*.npz'))
nap = nat = 0
for f in files:
    fid = os.path.basename(f)[:-4]
    o = np.load(f, allow_pickle=True)
    mines = np.asarray(o['mines'], float).reshape(-1, 3)
    t = np.load(f'{LAB}/data/{fid}/frame_target.npz', allow_pickle=True)
    for thr in thrs:
        c = count(mines, thr, t['boxes'], t['classes'])
        tot[thr][0] += c['ap_miss']; tot[thr][1] += c['at_miss']; tot[thr][2] += c['fa']
    nap += c['n_ap']; nat += c['n_at']
print('frames', len(files), 'n_ap', nap, 'n_at', nat)
for thr in thrs:
    a, b, c = tot[thr]
    print(f'{thr:+5}  {a} / {b} / {c}  sum {a+b+c}')
