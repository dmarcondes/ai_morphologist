"""P2_scale_check.py: independent re-computation of F1 (P1_radial.sym_map, direct), F3 and F5 by direct pixel masks at a few points of f0001."""
import sys, numpy as np
sys.path.insert(0, 'reviews'); sys.path.insert(0, 'operators/final')
from scipy import ndimage as ndi
from model import whiten, thermal_scalar
import importlib.util
spec = importlib.util.spec_from_file_location('P1r', 'reviews/P1_radial.py'); P1 = importlib.util.module_from_spec(spec)
sys.modules['P1_panel'] = type(sys)('P1_panel'); sys.modules['P1_panel'].match = None; sys.modules['P1_panel'].L = '.'
spec.loader.exec_module(P1)
import P2_scale_fields as SF
fid = sys.argv[1] if len(sys.argv) > 1 else 'f0001'
rgb = np.load(f'data/{fid}/rgb.npy'); lw = np.load(f'data/{fid}/lwir.npy')
sm = ndi.gaussian_filter(rgb.astype(float), (0.7, 0.7, 0))
R = 20
S_p1 = P1.sym_map(sm, R)
T = SF.FF(60); FI = [T.fft(sm[..., c]) for c in range(3)]
# own dome via same cumulative code path is in SF.frame; recompute at R by brute force at points
rng = np.random.default_rng(0); pts = rng.integers([40, 40], [470, 600], (8, 2))
yy, xx = np.mgrid[-R:R + 1, -R:R + 1]; rho = np.hypot(yy, xx); disc = rho <= R + 0.5; rings = np.round(rho)
for (y, x) in pts:
    w = sm[y - R:y + R + 1, x - R:x + R + 1]; e = 0; t = 0
    for c in range(3):
        I = w[..., c]; m = I[disc].mean(); N = disc.sum()
        e += sum((I[disc & (np.abs(rho - r) <= 0.5) & (rho > r - 0.5)]).size * I[(rho > r - 0.5) & (rho <= r + 0.5)].mean() ** 2 for r in range(R + 1)) - N * m * m
        t += (I[disc] ** 2).sum() - N * m * m
    print('F1', y, x, 'P1 sym_map', round(float(S_p1[y, x]), 5), 'brute', round(max(e, 0) / (t + 3 * N * 4), 5))
# ---- own implementation (copy of P2_scale_fields with a dump hook) vs brute force ----
import os, subprocess
os.environ['DUMP'] = '20.0'
sys.path.insert(0, '/tmp/p2/scale'); import sf_copy
sf_copy.frame(fid); Dm = np.load('/tmp/p2/scale/dump.npz')
Y = whiten(rgb).astype(float); tau = thermal_scalar(lw).astype(float)
gy = np.stack([ndi.gaussian_filter(Y[..., c], 1.0, order=(1, 0)) for c in range(3)], -1)
gx = np.stack([ndi.gaussian_filter(Y[..., c], 1.0, order=(0, 1)) for c in range(3)], -1)
s = 20 / np.sqrt(2); LoG = np.stack([ndi.gaussian_laplace(Y[..., c], s) * s * s for c in range(3)], -1)
yy2, xx2 = np.mgrid[-40:41, -40:41]; d2 = np.hypot(yy2, xx2)
dk = d2 <= 20; ak = (d2 > 26) & (d2 <= 40); rk = np.abs(d2 - 20) <= 1
for (y, x) in pts:
    if not (40 <= y < 472 and 40 <= x < 600): continue
    wY = Y[y - 40:y + 41, x - 40:x + 41]; wt = tau[y - 40:y + 41, x - 40:x + 41]
    f3 = np.linalg.norm(wY[dk].mean(0) - wY[ak].mean(0)); f5 = abs(wt[dk].mean() - wt[ak].mean())
    uy = yy2[rk] / d2[rk]; ux = xx2[rk] / d2[rk]
    g = gy[y - 40:y + 41, x - 40:x + 41][rk] * uy[:, None] + gx[y - 40:y + 41, x - 40:x + 41][rk] * ux[:, None]
    f4 = np.linalg.norm(g.mean(0)); f2 = np.linalg.norm(LoG[y, x])
    print(f'{y},{x} F1 {Dm["F1"][y,x]:.5f} vs {S_p1[y,x]:.5f} | F2 {Dm["F2"][y,x]:.4f} vs {f2:.4f} | F3 {Dm["F3"][y,x]:.4f} vs {f3:.4f} | F4 {Dm["F4"][y,x]:.4f} vs {f4:.4f} | F5 {Dm["F5"][y,x]:.3f} vs {f5:.3f}')
