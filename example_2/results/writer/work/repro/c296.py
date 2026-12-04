"""count of the delivered configuration with unit_c = 2.96 instead of 3.48, nothing else re-estimated (to check RESPONSE_3 1, row 4.8)"""
import os, sys, pickle; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, 'code')); import lab
cfg = pickle.load(open(os.path.join(lab.OUT, 'cache', 'cfg_repro_fin2.pkl'), 'rb'))
for c in (3.48, 2.96):
    r = lab.run('fin2', dict(cfg, unit_c=c)); print('unit_c', c, lab.triple(lab.errors(r)), flush=True)
