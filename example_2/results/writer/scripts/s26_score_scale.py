"""The scale of the score across frames: the best score of each frame under the lab's operator (number of mines at its
posterior mode) and under the writer's (integrated), from two runs of s04. usage: s26_score_scale.py <lab run> <writer run>"""
import numpy as np, pickle, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'lib')); from common import *
A, B = sys.argv[1:3]; rows = []
for f in FRAMES:
    a = pickle.load(open(os.path.join(A, f + '.pkl'), 'rb')); b = pickle.load(open(os.path.join(B, f + '.pkl'), 'rb')); bx, c = targets(f)
    ia = int(np.argmax(a['L_sensor'])); ib = int(np.argmax(b['L_sensor']))
    onbox = box_dist(bx, a['mines'][ia, 0], a['mines'][ia, 1]).min() <= 2
    rows.append((f, len(bx), a['L_sensor'][ia], b['L_sensor'][ib], onbox, (a['mines'][:, 2] >= 0).sum(), (b['mines'][:, 2] >= 0).sum(), a['obj'].get('mu', np.nan), b['obj'].get('mu', np.nan)))
la = np.array([r[2] for r in rows]); lb = np.array([r[3] for r in rows])
print('best sensor log-odds of a frame: lab min %.1f, 5%% %.1f, median %.1f | writer min %.1f, 5%% %.1f, median %.1f' % (la.min(), np.percentile(la, 5), np.median(la), lb.min(), np.percentile(lb, 5), np.median(lb)))
print('frames whose best object is below 0: lab %d, writer %d; frames in which the best object of the lab run lies on a box: %d of %d' % ((la < 0).sum(), (lb < 0).sum(), sum(r[4] for r in rows), len(rows)))
print('frames with the lowest best score under the lab operator:')
for r in sorted(rows, key=lambda r: r[2])[:8]: print('  %s boxes %2d  best score lab %6.2f  writer %6.2f  best on a box: %s  answers lab %d writer %d  fitted mines lab %.2f' % (r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7]))
