# k1_stat.py w [grtag=k14] : the body (sharpest ring of the chain at octave 0) of every grain with W >= TB of the four images of woman w
# -> work/r2/k1_stat/<w>.npz, one table per image; columns COLS. Paint status from the targets (design: used only on priors, on women without
# targets and outside target regions; the column inreg marks strokes inside a target region).
import sys, os, pickle, time, numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, 'work/scripts')
from k1_lib import *
COLS = ['y', 'x', 'oct', 'W', 'S', 'sy', 'sx', 'tpk', 'G', 'j', 'A', 'Af', 'L', 'h', 'tlo', 'thi', 'ext', 'cy', 'cx', 'key', 'stroke', 'sdia', 'inreg', 'sat', 'n', 'ja', 'jb']
w = sys.argv[1]; grtag = sys.argv[2] if len(sys.argv) > 2 else 'k14'
G = pickle.load(open(f'work/r2/gr_{grtag}/{w}.pkl', 'rb')); out = {}; t0 = time.time()
AMAX = 4000; C = detect.C
for im in IM:
    P = prep(w, im); J = P['J']; oy0, ox0 = P['off']; o = G[im][0]; o = o[o[:, C['W']] >= detect.TB]
    sl, dia, inreg, cen = strokes(w, im); sl = sl[oy0:oy0+J.shape[0], ox0:ox0+J.shape[1]]
    sat = P['S'] >= detect.L_SAT
    ch = Chain(J.shape, amax=6000); rows = []
    for g in o:
        f = int(2**g[C['oct']]); y = int(round(g[0]))-oy0; x = int(round(g[1]))-ox0
        ya, yb, xa, xb = max(y-f, 0), min(y+f+1, J.shape[0]), max(x-f, 0), min(x+f+1, J.shape[1])
        i = np.argmax(J[ya:yb, xa:xb]); sy = ya+i//(xb-xa); sx = xa+i % (xb-xa)
        n, m = ch.run(J, sy, sx)
        j, ja, jb, gs, h = body.sharpest(ch.ra, ch.rt, ch.rg, m, AMAX)
        if j < 0: continue
        A = int(ch.ra[j]+ch.ra[j+1])//2; ys = ch.oy[:A]; xs = ch.ox[:A]
        ya, yb, xa, xb = ys.min(), ys.max()+1, xs.min(), xs.max()+1
        b = np.zeros((yb-ya+2, xb-xa+2), bool); b[ys-ya+1, xs-xa+1] = True; Af = int(ndi.binary_fill_holes(b).sum())
        s = sl[ys, xs]; s = s[s > 0]; st = int(np.bincount(s).argmax()) if len(s) else 0
        rows.append([g[0], g[1], g[C['oct']], g[C['W']], 0, sy+oy0, sx+ox0, J[sy, sx], gs, j, A, Af, ch.ol[A-1], h, ch.rt[jb+1], ch.rt[ja], max(yb-ya, xb-xa),
                     ys.mean()+oy0, xs.mean()+ox0, float(ys.min()*J.shape[1]+xs[ys.argmin()])*1.0+A*1e-5, st, dia[st-1] if st else 0, inreg[st-1] if st else 0,
                     sat[ys, xs].mean(), n, ja, jb])
    out[im] = np.array(rows)
os.makedirs('work/r2/k1_stat', exist_ok=True); np.savez_compressed(f'work/r2/k1_stat/{w}.npz', **out)
print(w, {im: len(out[im]) for im in IM}, '%.0f s' % (time.time()-t0), flush=True)
