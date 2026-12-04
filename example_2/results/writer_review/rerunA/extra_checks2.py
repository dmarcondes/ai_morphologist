"""Extra checks (not a writer script): mean number of candidates per frame (len T) in run_w2; frames in which the best
sensor object of the WRITER run lies on a box (s26 prints this only for the lab run)."""
import sys, os, pickle
import numpy as np
sys.path.insert(0, 'writer/scripts/lib'); from common import FRAMES, targets, box_dist
nT = []; on = 0
for f in FRAMES:
    d = pickle.load(open('writer/work/run_w2/%s.pkl' % f, 'rb')); nT.append(len(d['T'])); b, c = targets(f)
    i = int(np.argmax(d['L_sensor'])); on += box_dist(b, d['mines'][i, 0], d['mines'][i, 1]).min() <= 2
print('candidates per frame run_w2: mean %.0f median %.0f min %d max %d' % (np.mean(nT), np.median(nT), min(nT), max(nT)))
print('frames in which the best sensor object of the writer run lies on a box: %d of %d' % (on, len(FRAMES)))
