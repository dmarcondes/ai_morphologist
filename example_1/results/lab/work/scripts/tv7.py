# tv7.py [tag=KsigD] [thr=0.30103] : two views. (a) nipple distance of the target regions in CC and in MLO (women with one target per view):
# how well is the distance to the nipple conserved? (b) for each recent region of the final pipeline: is there a region (score >= 0) in
# the other view whose nipple distance differs by at most tol? counts for target regions and false regions, tol in (10, 15, 20) mm.
import sys, pickle, numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, 'work/lab')
from evalreg import targets; from geom import nipple
tag = sys.argv[1] if len(sys.argv) > 1 else 'KsigD'; thr = float(sys.argv[2]) if len(sys.argv) > 2 else np.log10(2)
R = pickle.load(open(f'work/grp7_{tag}.pkl', 'rb')); W = [f'w{i:02d}' for i in range(1, 39)]
F = {}
for w in W:
    for im in ('CC_recent', 'MLO_recent'):
        z = np.load(f'work/gr7/{w}_{im}.npz'); nip, side = nipple(z['d'] > 0, float(z['q'])); F[(w, im)] = (nip, float(z['px']), z['off'].astype(float))


def nd(w, im, cy, cx):
    nip, px, off = F[(w, im)]
    return float(np.hypot(*((np.array([cy, cx])-off+0.5)*px-nip)))


d = []
for w in W:
    T = {}
    for v in ('CC', 'MLO'):
        rm = np.load(f'data/{w}/{v}_recent_target.npz')['region_mask']; lab, n = ndi.label(rm)
        T[v] = [nd(w, v+'_recent', *c) for c in ndi.center_of_mass(rm, lab, range(1, n+1))]
    if len(T['CC']) == 1 and len(T['MLO']) == 1:
        d.append(T['CC'][0]-T['MLO'][0]); print(' ', w, f'target nipple distance CC {T["CC"][0]:5.1f} MLO {T["MLO"][0]:5.1f} diff {d[-1]:6.1f}')
d = np.array(d)
print(f'(a) {len(d)} women with one target in each view: nipple-distance difference CC - MLO: median {np.median(d):.1f} mm, median |diff| {np.median(np.abs(d)):.1f},'
      f' rms {np.sqrt((d**2).mean()):.1f}, max |diff| {np.abs(d).max():.1f}; within 10 mm: {(np.abs(d) <= 10).sum()}, 15 mm: {(np.abs(d) <= 15).sum()}, 20 mm: {(np.abs(d) <= 20).sum()}')
for tol in (10, 15, 20):
    cnt = {True: [0, 0], False: [0, 0]}
    for w in W:
        for v, u in (('CC', 'MLO'), ('MLO', 'CC')):
            n, dts = targets(w, v+'_recent')
            oth = [nd(w, u+'_recent', q[0], q[1]) for q in R[(w, u+'_recent')] if q[2] >= 0]
            for r in R[(w, v+'_recent')]:
                if r[2] < thr: continue
                ist = any(dts[j][int(round(r[0])), int(round(r[1]))] <= 2 for j in range(n))
                x = nd(w, v+'_recent', r[0], r[1]); has = any(abs(x-y) <= tol for y in oth)
                cnt[ist][0] += 1; cnt[ist][1] += has
    print(f'(b) tol {tol} mm: target regions with a counterpart in the other view {cnt[True][1]} of {cnt[True][0]} | false regions {cnt[False][1]} of {cnt[False][0]}')
