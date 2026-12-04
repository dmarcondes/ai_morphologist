"""How many objects owe their score to the branch x <= 0 of particles.ln_tail (length contrast below T0 in the scoring cell)?
From the saved internals of a full run.    python3 below_t0.py <run_dir>"""
import sys, os, glob, pickle
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'operator'))
from detect import C
from particles import T0
run = sys.argv[1]; n_obj = n_grp = n_low = n_low_grp = n_low_mem = 0; n_mem = 0; rows = []
for f in sorted(glob.glob(os.path.join(run, 'w*', 'internals.pkl'))):
    z = pickle.load(open(f, 'rb')); w = os.path.basename(os.path.dirname(f))
    for n in ('CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior'):
        if n not in z: continue
        o, S, ib = z[n]['o'], z[n]['S'], z[n]['ib']
        if len(o) == 0: continue
        T = o[:, [C['T8'], C['T15'], C['T30']]]; nobody = ib < 0
        low = nobody & (T.max(1) < T0)                 # no body and no length contrast reaches T0: the score is from the branch x <= 0
        n_obj += len(o); n_low += int(low.sum()); g = S >= -3
        n_grp += int(g.sum()); n_low_grp += int((low & g).sum())
        for r in z[n]['regions']:
            n_mem += len(r['mem']); k = int(low[r['mem']].sum()); n_low_mem += k
            if k: rows.append((w, n, round(r['cy']), round(r['cx']), round(r['score'], 2), len(r['mem']), k))
print('objects', n_obj, 'of which scored below T0 (no body, max T_L < T0):', n_low)
print('objects with S >= -3 (enter the group tests)', n_grp, 'of which scored below T0:', n_low_grp)
print('members of single-image groups', n_mem, 'of which scored below T0:', n_low_mem)
for r in rows: print(' group', *r)
