import sys, os, pickle, csv, numpy as np
sys.dont_write_bytecode = True
R = '/lab_writer'
sys.path.insert(0, R + '/writer/scripts/lib')
from common import *
n = []; nobj = []; t = []
for f in FRAMES:
    d = pickle.load(open(R + '/writer/work/run_w2/' + f + '.pkl', 'rb')); n.append(len(d['T'])); nobj.append(len(d['mines'])); t.append(np.hypot(*d['t']))
t = np.array(t)
print('candidates per frame: mean %.0f median %.0f min %d max %d; objects per frame mean %.0f' % (np.mean(n), np.median(n), min(n), max(n), np.mean(nobj)))
print('operator offset |t|: median %.1f; frames with |t| >= 9.5: %d; == 0: %d' % (np.median(t), (t >= 9.5).sum(), (t == 0).sum()))
# sessions / boxes
import json
tod = [json.load(open(R + '/data/%s/frame.json' % f))['time_of_day'] for f in FRAMES]
from collections import Counter
print(Counter(tod))
nb = np.array([len(targets(f)[0]) for f in FRAMES]); print('boxes per frame min %d max %d; frames with <=3: %d' % (nb.min(), nb.max(), (nb <= 3).sum()))
