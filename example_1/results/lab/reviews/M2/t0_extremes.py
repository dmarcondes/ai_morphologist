# Reviewer M2 (T0 task). t0_extremes.py base tag : the 12 objects (S >= ln 7 in either run) with the largest |S(T0') - S(4)|, with the
# body sharpness S_G of the object (if any; it does not depend on T0).
# Then |dS| by band of score. Read-only on the lab (cache gr_x1); stdout only.
import sys, os, pickle, importlib.util, numpy as np
LAB = '/lab'; os.chdir(LAB)
base, tag = sys.argv[1:3]; OP = lambda t: f'/tmp/M2/t0/op_{t}'
sys.path.insert(0, OP(base))
from detect import C
from body import B
def lp(t):
    spec = importlib.util.spec_from_file_location(f'p_{t.replace(".", "_")}', f'{OP(t)}/particles.py'); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
P0, P1 = lp(base), lp(tag); LN7 = np.log(7.0); rows = []
for i in range(1, 39):
    w = 'w%02d' % i; G = pickle.load(open(f'work/r2/gr_x1/{w}.pkl', 'rb'))
    for im, (gr, geo) in G.items():
        r = {}
        for nm, P in (('a', P0), ('b', P1)):
            o, S, ib = P.objects(gr, geo); s, fits = P.score(gr)
            r[nm] = ({(round(y, 1), round(x, 1), b >= 0): (sc, b) for y, x, b, sc in zip(o[:, 0], o[:, 1], ib, S)}, fits)
        for k in set(r['a'][0]) & set(r['b'][0]):
            sa, ba = r['a'][0][k]; sb, bb = r['b'][0][k]
            if max(sa, sb) >= LN7: rows.append((abs(sb-sa), sb-sa, w, im, k, sa, sb, ba, r['a'][1], r['b'][1], geo))
rows.sort(key=lambda t: -t[0])
for _, d, w, im, k, sa, sb, ib, fa, fb, geo in rows[:12]:
    sg = geo['bodies'][ib, B['S']] if ib >= 0 else np.nan
    print(f'{w} {im:10s} ({k[0]:.0f},{k[1]:.0f}) body={k[2]} S(4) {sa:6.2f} S({P1.T0}) {sb:6.2f} dS {d:+.2f} S_G of the body {sg:6.2f}')
for lo, hi in ((np.log(7), 4), (4, 6), (6, 10), (10, 99)):
    d = np.array([t[1] for t in rows if lo <= max(t[5], t[6]) < hi])
    if len(d): print(f'objects with max(S(4), S(T0\')) in [{lo:.2f}, {hi}): n {len(d):4d} | median dS {np.median(d):+.3f} | 5/95 % {np.quantile(d, .05):+.3f} {np.quantile(d, .95):+.3f} | max |dS| {np.abs(d).max():.2f}')
