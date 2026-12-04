# time8.py [smin=6] : how well does the nipple-relative frame carry a point of the recent image to the prior image of the same view?
# Stable calcium is the probe: for every strong recent particle (alive, S >= smin, in the zone) the distance to the nearest strong prior
# particle in nipple-relative coordinates (same woman, same view), against the control (prior of the next woman, same view).
# Prints the cumulative counts of nearest-neighbour distances for true pairs and control; the excess is stable calcium, and its
# distance distribution is the registration error of the frame.
import sys, pickle, numpy as np
sys.path.insert(0, 'work/lab'); sys.path.insert(0, 'operators/final')
from geom import nipple; from detect import C
from scipy.spatial import cKDTree
smin = float(sys.argv[1]) if len(sys.argv) > 1 else 6.0
SA = pickle.load(open('work/gr7_SA_KsigD.pkl', 'rb'))
W = [f'w{i:02d}' for i in range(1, 39)]


def load(w, im):
    z = np.load(f'work/gr7/{w}_{im}.npz'); o = z['o']; px = float(z['px']); off = z['off'].astype(float); q = float(z['q'])
    S, al = SA[(w, im)]; g = al & (S >= smin) & (o[:, C['dskin']] >= 6)
    nip, side = nipple(z['d'] > 0, q)
    return ((o[g][:, :2]-off+0.5)*px-nip)*np.array([1, side])


def nn(a, b):
    if len(a) == 0 or len(b) == 0: return np.full(len(a), np.inf)
    return cKDTree(b).query(a)[0]


dt = []; dc = []
for v in ('CC', 'MLO'):
    rec = [load(w, v+'_recent') for w in W]; pri = [load(w, v+'_prior') for w in W]
    for i in range(len(W)):
        dt.append(nn(rec[i], pri[i])); dc.append(nn(rec[i], pri[(i+1) % len(W)]))
dt = np.concatenate(dt); dc = np.concatenate(dc)
print(f'strong recent particles (S >= {smin}): {len(dt)}')
print('distance (mm)   true pairs   control   excess')
edges = (1, 2, 3, 4, 5, 7.5, 10, 15, 20, 30)
for e in edges: print(f'<= {e:5.1f}       {(dt <= e).sum():6d}    {(dc <= e).sum():6d}   {(dt <= e).sum()-(dc <= e).sum():6d}')
ex = np.array([(dt <= e).sum()-(dc <= e).sum() for e in edges]); tot = ex.max()
print('excess plateau', tot, '| fraction of the plateau reached by distance:', ' '.join(f'{e:g}:{x/tot:.2f}' for e, x in zip(edges, ex)))
