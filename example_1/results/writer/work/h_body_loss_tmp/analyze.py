import os, sys, json, pickle
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ['NUMBA_CACHE_DIR'] = os.path.join(HERE, 'numba_cache'); sys.dont_write_bytecode = True
ROOT = '/lab_writer'
sys.path.insert(0, ROOT+'/writer/work/variants/lab')
import numpy as np
from scipy import ndimage as ndi
import detect, body, particles
C = detect.C; B = body.B
np.set_printoptions(linewidth=200, precision=3, suppress=True)
w, n, Y, X = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]); R = 20
d = pickle.load(open(f'{HERE}/{w}_{n}.pkl', 'rb')); out, geo, I, octs = d['out'], d['geo'], d['I'], d['octs']
px = json.load(open(f'{ROOT}/data/{w}/{n}.json'))['pixel_size_mm']
t = np.load(f'{ROOT}/data/{w}/{n}_target.npz'); mk = t['mc_mask']
r0, r1, c0, c1 = I['field']; y0, y1, x0, x1 = I['crop']; oy, ox = I['off']
print('field', I['field'], 'crop', I['crop'], 'off', I['off'], 'fshape', I['fshape'])
print('dist to field border (px):', Y-r0, r1-1-Y, X-c0, c1-1-X, ' to array border:', Y, 4096-1-Y, X, a_w := mk.shape[1]-1-X)
print('dist to crop (pyramid) border px:', Y-oy, (r0+y1)-1-Y, X-ox, (c0+x1)-1-X)
lab, _ = ndi.label(mk); l = lab[int(round(Y)), int(round(X))]
yy, xx = np.nonzero(lab == l); print('paint comp area px', len(yy), 'mm2', len(yy)*px*px, 'bbox', yy.min(), yy.max(), xx.min(), xx.max())
yc, xc = int(round(Y))-oy, int(round(X))-ox
print('mask at place', I['mask'][int(round(Y))-r0, int(round(X))-c0] if 0 <= int(round(Y))-r0 < I['fshape'][0] else None)
for k, ok in enumerate(octs):
    f = 2**k; ky, kx = int(round((yc+0.5)/f-0.5)), int(round((xc+0.5)/f-0.5)); rr = int(np.ceil(R/f))
    H, Wd = ok['Wt'].shape
    if not (0 <= ky < H and 0 <= kx < Wd): print('oct', k, 'place outside', ky, kx, H, Wd); continue
    sl = (slice(max(ky-rr, 0), ky+rr+1), slice(max(kx-rr, 0), kx+rr+1))
    print(f'oct {k}: place ({ky},{kx}) shape {H}x{Wd}; band {ok["band"][ky, kx]}, dsk {ok["dsk"][ky, kx]:.2f} mm, mm {ok["mm"][ky,kx]};'
          f' Wraw max {ok["W_raw"][sl].max():.2f}, Wt max (non-BIG) {np.where(ok["Wt"][sl] < 1e3, ok["Wt"][sl], 0).max():.2f}, band frac {ok["band"][sl].mean():.2f}')
    ga = ok['g_all']; dd = np.hypot(ga[:, 0]-ky, ga[:, 1]-kx)*f
    for r in ga[dd <= R]: print('   dyn-max', r, 'in band', ok['band'][int(r[0]), int(r[1])], 'dist', np.hypot(r[0]-ky, r[1]-kx)*f)
dd = np.hypot(out[:, 0]-Y, out[:, 1]-X); sel = np.nonzero(dd <= R)[0]
N, b, gmin = geo['gfit']; print('gfit N b gmin', N, b, gmin)
for i in sel:
    r = out[i]; SG = (r[C['G']]-body.G0)/b-np.log(N) if r[C['W']] >= 4 else np.nan
    print(f' grain {i}: y{r[0]} x{r[1]} oct{int(r[2])} W {r[3]:.2f} dyn {r[4]:.2f} T {r[5]:.2f} {r[6]:.2f} {r[7]:.2f} dskin {r[8]:.2f} G {r[C["G"]]:.2f} SG {SG:.2f} body {int(r[C["body"]])} seed {r[C["sy"]]:.0f},{r[C["sx"]]:.0f}')
T = geo['bodies']
for j, r in enumerate(T):
    if r[B['ey0']]-R <= Y <= r[B['ey1']]+R and r[B['ex0']]-R <= X <= r[B['ex1']]+R:
        print(' body', j, {k: round(float(r[B[k]]), 2) for k in ('id', 'sy', 'sx', 'G', 'S', 'h', 'A', 'Af', 'main', 'Ae', 'Aef', 'tbase', 'ey0', 'ey1', 'ex0', 'ex1')})
o, S, ib = particles.objects(out, geo)
do = np.hypot(o[:, 0]-Y, o[:, 1]-X)
for i in np.argsort(do)[:3]: print(' object', round(do[i], 1), o[i, :4], 'S', round(S[i], 2), 'ib', ib[i])
