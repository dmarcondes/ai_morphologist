"""E2 green: mechanism check. For a frame and points (dark specks), the colour step centre (3x3 mean) -> ring
(r = 3..5 px mean) in RGB of the image fed to detect, and its length in the operator's whitened coordinates
(model.whiten of that image), for orig, B (float affine), C (clip only). Also the whitening's colour std along its
principal axes (sqrt eigenvalues of the colour covariance) and the cosine of the step with the first (luminance) axis.
python3 -I reviews/E2_green_mech.py FID y,x;y,x;...  (lab root)"""
import os, sys, importlib.util
import numpy as np
ROOT = os.getcwd()
def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m; spec.loader.exec_module(m); return m
rn = _load('e2g_run', os.path.join(ROOT, 'reviews/E2_green_run.py')); M = rn.model
fid = sys.argv[1]; pts = [tuple(int(v) for v in s.split(',')) for s in sys.argv[2].split(';')]
rgb = np.load(os.path.join(ROOT, 'data', fid, 'rgb.npy'))
yy, xx = np.mgrid[-5:6, -5:6]; rr = np.hypot(yy, xx); cen = rr <= 1.5; ring = (rr >= 3) & (rr <= 5)
for v in ['orig', 'B', 'C']:
    im = rn.variant(v, rgb).astype(np.float64); X = im.reshape(-1, 3)
    C = np.cov(X[::9].T) + 1e-6 * np.eye(3); ev, U = np.linalg.eigh(C); W = U / np.sqrt(ev)
    s = []
    for (y, x) in pts:
        p = im[y - 5:y + 6, x - 5:x + 6]; d = p[ring].mean(0) - p[cen].mean(0)
        q = im[y - 2:y + 3, x - 2:x + 3]; k = np.unravel_index(np.argmin(q.sum(-1)), q.shape[:2]); px = q[k]
        med = np.median(im[y - 5:y + 6, x - 5:x + 6].reshape(-1, 3), 0); dv = (px - med) @ U
        s.append('   darkest px within 2 px %s, 11x11 median %s, n px darker than 60 (sum/3) in 5x5: %d; whitened deviation |lum|=%.1f |chroma|=%.1f' % (
            px.round().astype(int), med.round().astype(int), int((q.sum(-1) / 3 < 60).sum()), abs(dv[-1] / np.sqrt(ev[-1])), np.linalg.norm(dv[:2] / np.sqrt(ev[:2]))))
        s.append('(%d,%d) centre %s step %s |step|=%.1f whitened=%.2f cos(lum)=%.2f' % (
            y, x, np.round(p[cen].mean(0)).astype(int), np.round(d).astype(int), np.linalg.norm(d), np.linalg.norm(d @ W),
            abs(d @ U[:, -1]) / max(np.linalg.norm(d), 1e-9)))
    print(v, 'colour std on axes', np.round(np.sqrt(ev[::-1]), 1), '\n   ' + '\n   '.join(s), flush=True)
