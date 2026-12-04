import os, sys, json, pickle
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ['NUMBA_CACHE_DIR'] = os.path.join(HERE, 'numba_cache'); sys.dont_write_bytecode = True
ROOT = '/lab_writer'
sys.path.insert(0, ROOT+'/writer/work/variants/lab')
import numpy as np
from scipy import ndimage as ndi
import detect, body, particles
C = detect.C; B = body.B
np.set_printoptions(linewidth=220, precision=2, suppress=True)
w, n, Y, X = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]); R = 20
d = pickle.load(open(f'{HERE}/{w}_{n}.pkl', 'rb')); out, geo, I = d['out'], d['geo'], d['I']
px = json.load(open(f'{ROOT}/data/{w}/{n}.json'))['pixel_size_mm']
mk = np.load(f'{ROOT}/data/{w}/{n}_target.npz')['mc_mask']
oy, ox = I['off']; J = I['J0']; Sg = I['S0']; g, sgi, Phi = I['an0']
S, fits = particles.score(out)
dd = np.hypot(out[:, 0]-Y, out[:, 1]-X); sel = np.nonzero((dd <= R) & (out[:, C['W']] >= 4))[0]
for i in sel:
    r = out[i]; k = int(r[2])
    print(f'grain {i} oct {k} W {r[3]:.2f} dyn {r[4]:.2f} S {S[i]:.2f} cells', [(round(fits[(k, L)][0]), round(fits[(k, L)][1], 3)) for L in particles.TL])
# chain of the seeds
amax_b, amax_c = I['amax_body'], I['amax_chain']
H, Wd = J.shape
lab, _ = ndi.label(mk); l = lab[int(round(Y)), int(round(X))]; P = (lab == l)[oy:oy+H, ox:ox+Wd]
print('paint area', P.sum())
seeds = sorted({(int(out[i, C['sy']])-oy, int(out[i, C['sx']])-ox) for i in sel})
for (sy, sx) in seeds:
    stamp = np.zeros((H, Wd), np.int32)
    oyy = np.empty(amax_c, np.int32); oxx = np.empty(amax_c, np.int32); ov = np.empty(amax_c, np.float32); ol = np.empty(amax_c, np.int32)
    hv = np.empty(8*amax_c+64, np.float32); hi = np.empty(8*amax_c+64, np.int64)
    m = body.chain(J, sy, sx, amax_c, stamp, 1, oyy, oxx, ov, ol, hv, hi)
    ra = np.empty(600, np.int64); rt = np.empty(600, np.float32); rl = np.empty(600, np.int64); rg = np.empty(600, np.float32)
    mr = body.rings(ov, ol, m, ra, rt, rl, rg)
    j, ja, jb, gs, h = body.sharpest(ra, rt, rg, mr, amax_b)
    inP = P[oyy[:m], oxx[:m]]
    print(f'seed ({sy+oy},{sx+ox}) J {J[sy,sx]:.1f} grey {Sg[sy,sx]:.0f} in paint {P[sy,sx]}; chain n {m}; G* {gs:.2f} ring {j} area {ra[j]}-{ra[j+1]} edge rings {ja}-{jb} h {h:.2f} e=h/G {h/max(gs,1e-6):.2f}')
    for q in range(min(mr-1, 60)):
        A = ra[q]; fr = inP[:A].mean()
        print(f'   ring {q} A {A} t {rt[q]:.2f} L {rl[q]} G {rg[q]:.2f} frac_in_paint {fr:.2f} paint_covered {inP[:A].sum()/P.sum():.2f}')
        if A > 2.5*P.sum(): break
# grey profile: paint vs ring around
dil = ndi.binary_dilation(P, iterations=6) & ~ndi.binary_dilation(P, iterations=3)
print('grey inside paint median', np.median(Sg[P]), 'max', Sg[P].max(), ' ring 3-6 px outside median', np.median(Sg[dil]))
print('J inside median', np.median(J[P]), 'max', J[P].max(), ' outside', np.median(J[dil]))
print('sigma(g) at in/out medians', np.interp(np.median(Sg[P]), g, sgi), np.interp(np.median(Sg[dil]), g, sgi))
gy, gx = np.gradient(J.astype(np.float64)); gm = np.hypot(gy, gx)
bd = P & ~ndi.binary_erosion(P)
print('|grad J| on paint boundary: median', np.median(gm[bd]), 'max', gm[bd].max(), ' in 1-px dilated boundary', np.median(gm[ndi.binary_dilation(P) & ~P]))
