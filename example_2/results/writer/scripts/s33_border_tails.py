"""The law of the visible statistic V near the border of the frame against the interior, for three border forms of the ring:
'reflect' (the lab's), 'arc' (sum over the arc inside / sqrt(N N_in), one law for the frame) and 'arc+zone' (the same with the
law read in border zones; the writer's operator). After the reviewer's measurement (writer_review/border/p1_pixel_tails.py):
every third frame; background = more than 30 px from every box; zones by the distance db of the centre to the border:
Z0 db <= 1; Z1 1 < db <= r/2; Z2 r/2 < db <= r; INT db >= 2r + 2. Printed: the share of the zone's background pixels with
V above ln 10 + 2 and ln 10 + 4, divided by the same share in INT (1 = same tail).
usage: s33_border_tails.py <operator dir> ; writes writer/work/border_tails.txt"""
import os, sys
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[v] = '1'
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'lib')); from common import *
from multiprocessing import Pool
opdir = sys.argv[1]; KS = [0, 2, 5, 8, 11]; FORMS = dict(reflect=dict(ring_border='reflect'), arc=dict(ring_border='arc', border_law=False), arc_zone=dict(ring_border='arc', border_law=True)); TH = [np.log(10) + 2, np.log(10) + 4]

def one(f):
    M = load_model(opdir); u = load(f); H, W = u['rgb'].shape[:2]; yy, xx = np.mgrid[0:H, 0:W]; db = np.minimum(np.minimum(yy, H - 1 - yy), np.minimum(xx, W - 1 - xx)); bg = np.ones((H, W), bool)
    for b in u['boxes'].astype(int): bg[max(b[0] - 30, 0):b[2] + 31, max(b[1] - 30, 0):b[3] + 31] = False
    out = {}
    for name, ov in FORMS.items():
        P = dict(M.PARAMS, **ov); V = M.statistics(u['rgb'], u['lwir'], P)['V']
        for k in KS:
            r = P['radii'][k]; zones = dict(Z0=db <= 1, Z1=(db > 1) & (db <= r / 2), Z2=(db > r / 2) & (db <= r), INT=db >= 2 * r + 2)
            for zn, m in zones.items():
                m = m & bg; out[(name, k, zn)] = np.array([m.sum()] + [(V[k][m] > t).sum() for t in TH])
    return out

if __name__ == '__main__':
    with Pool(10) as p: R = p.map(one, FRAMES[::3], chunksize=1)
    tot = {key: sum(r[key] for r in R) for key in R[0]}; radii = load_model(opdir).PARAMS['radii']; L = ['frames %d; operator %s' % (len(R), opdir)]
    for name in FORMS:
        L.append('form %s: ratio to the interior of the share of background pixels with V > ln10+2 / V > ln10+4' % name); L.append('   radius      Z0 (db<=1)        Z1 (1<db<=r/2)     Z2 (r/2<db<=r)')
        for k in KS:
            row = '   %5.1f  ' % radii[k]; i = tot[(name, k, 'INT')]
            for zn in ('Z0', 'Z1', 'Z2'):
                z = tot[(name, k, zn)]; row += '   %s / %s    ' % tuple('%.2f' % ((z[j] / z[0]) / (i[j] / i[0])) if z[0] > 500 and i[j] > 0 else '  - ' for j in (1, 2))
            L.append(row)
    open(os.path.join(ROOT, 'writer/work/border_tails.txt'), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
