# k5_round.py [grtag=x1] [outdir=work/r2/out_X1d] : K5, the form "smooth round or oval dense body" and the rule "such an object gives no members".
# Form (definition stated, not derived): an object with a body of area >= A0 mm2 (filled extent), elongation major/minor <= 2 (round or oval),
# filling = area / (pi/4 major minor) >= 0.9 (it fills its ellipse: smooth outline), not lucent-centred (column lc of the body table).
#  A. how many bodies have the form, by class (target regions of recent images are NOT design material: shown apart).
#  B. the rule on the single-image groups (NFA < 1) of the recent images that are answers of the run: k, members with the form, and whether the
#     group would keep 3 members without them. (No re-extraction: what is listed is what the rule removes from the answered groups.)
#  C. the bodies of S's must-not-lose list: w18 (new-body rule), and the form of every body >= A0 in the target regions of w01, w08, w09, w28, w34.
import sys, json, pickle, math, numpy as np
sys.path.insert(0, 'work/scripts')
from objlib import *
import groups
import importlib.util as _iu
_sp = _iu.spec_from_file_location('op_r2', 'operators/r2/operator.py'); OP = _iu.module_from_spec(_sp); _sp.loader.exec_module(OP)
sys.path.insert(0, 'work/lab'); import evalreg
tag = sys.argv[1] if len(sys.argv) > 1 else 'x1'; outdir = sys.argv[2] if len(sys.argv) > 2 else 'work/r2/out_X1d'
rowsA = []; rowsB = []; rowsC = []
for A0 in (1.0, 0.5):
    rowsA = []; rowsB = []; rowsC = []
    for w in WOMEN:
        L = load(tag, w); out = pickle.load(open(f'{outdir}/{w}.pkl', 'rb'))
        for im in IM:
            d = L[im]; o, S, ib, T, geo, px = d['o'], d['S'], d['ib'], d['T'], d['geo'], d['px']; hb = ib >= 0
            form = np.zeros(len(o), bool); el = np.zeros(len(o)); fil = np.zeros(len(o))
            if hb.any():
                t = T[ib[hb]]; el[hb] = t[:, B['major']]/np.maximum(t[:, B['minor']], 1e-9); fil[hb] = t[:, B['Aef']]/np.maximum(np.pi/4*t[:, B['major']]*t[:, B['minor']], 1e-9)
                form[hb] = (d['A'][hb] >= A0) & (el[hb] <= 2.0) & (fil[hb] >= 0.9) & (t[:, B['lc']] == 0)
            for i in np.nonzero(hb & (d['A'] >= A0) & (S >= -3))[0]:
                rowsA.append((im.endswith('recent'), d['paint'][i], bool(d['inreg'][i]), form[i]))
                if im.endswith('recent') and d['inreg'][i] and w in ('w01', 'w08', 'w09', 'w18', 'w28', 'w34'):
                    rowsC.append('   %s %-10s (%4d,%4d) area %5.2f mm2 S %5.1f elongation %.1f filling %.2f lucent %d -> form %s' % (w, im, o[i, 0], o[i, 1], d['A'][i], S[i], el[i], fil[i], T[ib[i], B['lc']], 'YES' if form[i] else 'no'))
            if not im.endswith('recent'): continue
            Z = geo['d'] >= OP.D_ZONE; q = geo['q']; off = np.array(geo['off'], float)
            g = (S >= OP.S_GROUP) & (o[:, C['dskin']] >= OP.D_ZONE); P = (o[g][:, :2]-off+0.5)*px; Sg = S[g]; fg = form[g]
            nt, dist = evalreg.targets(w, im); ans = out[im]['regs']
            for r in groups.regions(P, Sg, Z, q, local=True, mu_max=OP.MU_MAX):
                c = r['cen']; mem = (Sg >= r['s']) & (np.hypot(*(P-c).T) <= r['r']+1e-9); cy, cx = c[0]/px-0.5+off[0], c[1]/px-0.5+off[1]
                isans = any(math.hypot(a[0]-cy, a[1]-cx)*px <= 2.0 for a in ans); intg = any(D[(cy, cx)] <= 2.0 for D in dist)
                rowsB.append((w, im, cy, cx, -r['lp'], r['k'], int(mem.sum()), int((mem & fg).sum()), isans, intg))
    X = np.array(rowsA, float)
    print('=== A0 = %g mm2 ===' % A0)
    print('A. bodies of area >= A0 (S >= -3): n | with the form (share)')
    for nm, s in (('recent, in target regions (not design)', (X[:, 0] == 1) & (X[:, 2] == 1)), ('recent, painted, outside target regions', (X[:, 0] == 1) & (X[:, 2] == 0) & (X[:, 1] == 1)),
                  ('recent, not painted', (X[:, 0] == 1) & (X[:, 2] == 0) & (X[:, 1] <= 0)), ('prior, painted', (X[:, 0] == 0) & (X[:, 1] == 1)), ('prior, not painted', (X[:, 0] == 0) & (X[:, 1] <= 0))):
        print('   %-42s %4d | %3d (%.2f)' % (nm, s.sum(), X[s, 3].sum(), X[s, 3].mean() if s.any() else 0))
    an = [r for r in rowsB if r[8]]
    print('B. single-image groups of the recent images that are answers of %s: %d (in a target region %d, not %d); members counted %s' % (outdir, len(an), sum(r[9] for r in an), sum(1 for r in an if not r[9]), 'equal k in all' if all(r[5] == r[6] for r in an) else 'k differs in %d' % sum(1 for r in an if r[5] != r[6])))
    print('   groups holding a member with the form: in target regions %d, not %d; groups left with fewer than 3 members without them: in target regions %d, not %d' % (
        sum(1 for r in an if r[9] and r[7]), sum(1 for r in an if not r[9] and r[7]), sum(1 for r in an if r[9] and r[6]-r[7] < 3), sum(1 for r in an if not r[9] and r[6]-r[7] < 3)))
    for r in an:
        if r[7]: print('   %s %-10s (%4d,%4d) score %5.2f k %2d with the form %d %s %s' % (r[0], r[1], r[2], r[3], r[4], r[5], r[7], 'TARGET' if r[9] else 'not target', '-> fewer than 3 left' if r[6]-r[7] < 3 else ''))
    print('C. bodies >= A0 inside the target regions of the must-not-lose women (w18: the body answered by the new-body rule):')
    for l in rowsC: print(l)
