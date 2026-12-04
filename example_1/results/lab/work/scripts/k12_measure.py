# k12_measure.py [grtag=x1] [opdir=work/r2/op_F] [run=X1d] : K12, likeness of the two groups of a view pair (entry in work/STATE.md 2026-11-22 00:33).
import sys, json, pickle, math, numpy as np
from scipy import ndimage as ndi
GRTAG = sys.argv[1] if len(sys.argv) > 1 else 'x1'; OPDIR = sys.argv[2] if len(sys.argv) > 2 else 'work/r2/op_F'; RUN = sys.argv[3] if len(sys.argv) > 3 else 'X1d'
import importlib.util
sys.path.insert(0, OPDIR); _sp = importlib.util.spec_from_file_location('r2_operator', f'{OPDIR}/operator.py'); op = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(op)
import views
IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']; WOMEN = ['w%02d' % i for i in range(1, 39)]
GR = {}                               # (w, im) -> list of groups dict(k, rd, A, x (nipple distance), band geometry, tgt, paint, cy, cx, score)
for w in WOMEN:
    G = pickle.load(open(f'work/r2/gr_{GRTAG}/{w}.pkl', 'rb'))
    for im in IM:
        px = json.load(open(f'data/{w}/{im}.json'))['pixel_size_mm']; op.grains = lambda a, px=0.07: G[im]
        a = np.load(f'data/{w}/{im}.npy'); r = op.analyse(a, px); tg = np.load(f'data/{w}/{im}_target.npz'); mm = tg['mc_mask'] > 0; reg = tg['region_mask'] > 0
        geo = views.geometry(r['geo'], px, op.D_ZONE) if r['pl'] is not None else None; L = []
        dreg = ndi.distance_transform_edt(~reg)*px if reg.any() else None
        for g in r['regions']:
            cy, cx = g['cy'], g['cx']; rad = max(g['r'], 2.0)/px; y0, y1 = int(max(cy-rad, 0)), int(cy+rad)+1; x0, x1 = int(max(cx-rad, 0)), int(cx+rad)+1
            yy, xx = np.ogrid[y0:min(y1, a.shape[0]), x0:min(x1, a.shape[1])]; npnt = int((mm[y0:y1, x0:x1] & ((yy-cy)**2+(xx-cx)**2 <= rad*rad)).sum())
            L.append(dict(k=g['k'], rd=max(g['rd'], 0.1), A=float(r['pl']['A'][g['mem']].sum()), x=views.nipple_distance(geo, cy, cx), cy=cy, cx=cx, score=g['score'],
                          tgt=bool(dreg is not None and dreg[int(min(max(cy, 0), a.shape[0]-1)), int(min(max(cx, 0), a.shape[1]-1))] <= 2.0), paint=npnt > 0))
        GR[(w, im)] = (L, geo)


def stats(a, b): return (abs(math.log(a['k']/b['k'])), abs(math.log(a['rd']/b['rd'])), abs(math.log((a['A']+0.1)/(b['A']+0.1))))


def inband(a, ga, b, gb): return abs(a['x']-b['x']) <= views.TOL_V


SAME = {'design': [], 'target': [], 'paint_recent': [], 'offpaint': []}; CH = {'prior': [], 'recent': []}
for rnd in ('recent', 'prior'):
    for w in WOMEN:
        A, ga = GR[(w, 'CC_'+rnd)]; B, gb = GR[(w, 'MLO_'+rnd)]
        for a in A:
            for b in B:
                if not inband(a, ga, b, gb): continue
                s = stats(a, b)
                if a['tgt'] and b['tgt']: SAME['target'].append(s)
                elif a['paint'] and b['paint'] and not a['tgt'] and not b['tgt']: SAME['design' if rnd == 'prior' else 'paint_recent'].append(s)
                elif not a['paint'] and not b['paint']: SAME['offpaint'].append(s)
            for v in WOMEN:
                if v == w: continue
                for b in GR[(v, 'MLO_'+rnd)][0]:
                    if inband(a, ga, b, None): CH[rnd].append(stats(a, b))
print(f'groups (NFA <= 1) per image: {np.mean([len(v[0]) for v in GR.values()]):.2f}; cache {GRTAG}')
D = np.array(SAME['design']).reshape(-1, 3); C = np.array(CH['prior']+CH['recent']).reshape(-1, 3)
print('pairs in the band: design-same (priors, both on paint) %d | recent both on paint outside targets %d | both in target regions %d | both off paint %d | chance (other woman) %d'
      % (len(D), len(SAME['paint_recent']), len(SAME['target']), len(SAME['offpaint']), len(C)))
for j, nm in enumerate(('dk = |ln k_A/k_B|', 'dr = |ln reach_A/reach_B|', 'da = |ln area_A/area_B|')):
    print(' ', nm)
    for key in ('design', 'paint_recent', 'target', 'offpaint'):
        X = np.array(SAME[key]).reshape(-1, 3)
        if len(X): print('    %-13s n %3d  quartiles %.2f %.2f %.2f  q90 %.2f' % (key, len(X), *np.quantile(X[:, j], (.25, .5, .75, .9))))
    print('    %-13s n %3d  quartiles %.2f %.2f %.2f  q90 %.2f' % ('chance', len(C), *np.quantile(C[:, j], (.25, .5, .75, .9))))
    if len(D):
        q = np.quantile(D[:, j], .9); print('    share of chance pairs within the 0.9 quantile of design-same (%.2f): %.2f   [rule: adopted if <= 0.5]' % (q, (C[:, j] <= q).mean()))
        T = np.array(SAME['target']).reshape(-1, 3)
        if len(T): print('    (reported only) share of target pairs within it: %.2f' % (T[:, j] <= q).mean())
print('the answered regions of the final run, their group and their partner in the band (best pair score):')
R = {w: pickle.load(open(f'work/r2/out_{RUN}/{w}.pkl', 'rb')) for w in WOMEN}
for w in WOMEN:
    for v, u in (('CC', 'MLO'), ('MLO', 'CC')):
        A, ga = GR[(w, v+'_recent')]; B, gb = GR[(w, u+'_recent')]
        for (cy, cx, sc) in R[w][v+'_recent']['regs']:
            a = min(A, key=lambda t: math.hypot(t['cy']-cy, t['cx']-cx)) if A else None
            if a is None or math.hypot(a['cy']-cy, a['cx']-cx) > 30: continue
            alone = a['score']-math.log10(2/op.E_SINGLE)
            if sc <= alone+1e-6: continue
            P = [b for b in B if inband(a, ga, b, gb)]
            if not P: continue
            b = max(P, key=lambda t: t['score']); s = stats(a, b)
            print('  %s %s (%.0f,%.0f) final %.2f alone %.2f %s | k %d reach %.1f mm bodies %.2f mm2 <-> %s (%.0f,%.0f) k %d reach %.1f bodies %.2f %s | dk %.2f dr %.2f da %.2f'
                  % (w, v, cy, cx, sc, alone, 'TARGET' if a['tgt'] else 'not target', a['k'], a['rd'], a['A'], u, b['cy'], b['cx'], b['k'], b['rd'], b['A'], 'TARGET' if b['tgt'] else 'not target', *s))
