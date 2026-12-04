"""Check that the writer's error count (lib/common.py) reproduces the organiser's errors_by_frame.csv for each round."""
import numpy as np, csv, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'lib')); from common import *
for rd in ('round_1', 'round_2', 'round_3'):
    base = os.path.join(ROOT, 'lab', 'organiser_runs', rd); rows = {r['frame']: r for r in csv.DictReader(open(os.path.join(base, 'errors_by_frame.csv')))}
    tot = np.zeros(3, int); bad = []
    for f in FRAMES:
        o = np.load(os.path.join(base, 'outputs', f + '.npz')); b, c = targets(f); e = errors(b, c, o['mines'], float(o['threshold']))
        tot += e; r = rows[f]
        if e != (int(r['ap_missed']), int(r['at_missed']), int(r['false_mines'])): bad.append((f, e, r['ap_missed'], r['at_missed'], r['false_mines']))
    print(rd, 'AP missed, AT missed, false:', tot, 'frames that differ from the organiser:', bad)
