# k9_dbg.py w : the registered rule on woman w (cache b3), per group: its members (place in the recent frame mm, score, area, old under
# occupancy / one-to-one) and the prior traces (S >= -3) within 4 mm of a member (carried place, score, area). Debug print, no file.
import sys, json, pickle, numpy as np, importlib.util
from scipy import ndimage as ndi
w = sys.argv[1]; sys.path.insert(0, 'operators/r2')
spec = importlib.util.spec_from_file_location('r2_operator', 'operators/r2/operator.py'); op = importlib.util.module_from_spec(spec); spec.loader.exec_module(op)
temporal = sys.modules['temporal']
IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']
unit = dict(id='unit', images={im: np.load(f'data/{w}/{im}.npy') for im in IM}, meta={im: json.load(open(f'data/{w}/{im}.json')) for im in IM})
G = pickle.load(open(f'work/r2/gr_b3/{w}.pkl', 'rb'))
def cached(a, px=0.07):
    for im in IM:
        if a is unit['images'][im]: return G[im]
op.grains = cached
orig = temporal.Pair.group
def group(self, c, r, s):
    g = orig(self, c, r, s); R, Q = self.R, self.Q
    dR = np.hypot(R['P'][:, 0]-c[0], R['P'][:, 1]-c[1]) <= r; mem = np.nonzero(dR & (R['S'] >= s) & self.inR)[0]
    tq = np.nonzero(Q['S'] >= temporal.S_TRACE)[0]
    print('GROUP c (%.1f, %.1f) r %.1f s %.2f' % (c[0], c[1], r, s), {k: (round(v, 3) if isinstance(v, float) else v) for k, v in g.items()})
    occ = temporal.occupied(R['P'][mem], R['rad'][mem], self.Pq[tq], Q['rad'][tq]); mt = temporal.matched(R['P'][mem], R['rad'][mem], self.Pq[tq], Q['rad'][tq])
    for a, i in enumerate(mem): print('   member P (%6.1f, %6.1f) px (%4d,%4d) S %5.1f A %5.2f occupied %d matched %d' % (*R['P'][i], *R['c'][i], R['S'][i], R['A'][i], occ[a], mt[a]))
    D = np.hypot(self.Pq[tq][:, None, 0]-R['P'][mem][None, :, 0], self.Pq[tq][:, None, 1]-R['P'][mem][None, :, 1])-np.maximum(Q['rad'][tq][:, None], R['rad'][mem][None, :])
    for b in np.nonzero((D <= 4).any(1))[0]:
        j = tq[b]; print('   prior trace P (%6.1f, %6.1f) px (%4d,%4d) S %5.1f A %5.2f | min gap %.1f mm to member %d' % (*self.Pq[j], *Q['c'][j], Q['S'][j], Q['A'][j], D[b].min(), D[b].argmin()))
    return g
temporal.Pair.group = group
op.run(unit)
