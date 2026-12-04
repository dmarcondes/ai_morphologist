"""E2 green: at given points, what in the visible statistic changes between variants?
python3 -I reviews/E2_green_point.py FID y,x;y,x;...  (lab root)
For orig, B, C, D, A: V (max over radii within 2 px of the point, and its radius), and the raw ring means of the
first-order (edge) and second-order (line) votes alone at that radius; plus the local w_edge / w_line at the point."""
import os, sys, importlib.util
for k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[k] = '1'
import numpy as np
ROOT = os.getcwd()
def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m; spec.loader.exec_module(m); return m
rn = _load('e2g_run', os.path.join(ROOT, 'reviews/E2_green_run.py')); M = rn.model; P = M.PARAMS
fid = sys.argv[1]; pts = [tuple(int(v) for v in s.split(',')) for s in sys.argv[2].split(';')]
rgb = np.load(os.path.join(ROOT, 'data', fid, 'rgb.npy')); lw = np.load(os.path.join(ROOT, 'data', fid, 'lwir.npy'))
radii = P['radii']; q0, q1 = P['q_tail']
for v in ['orig', 'B', 'C', 'D', 'A']:
    im = rn.variant(v, rgb); ch = M.colour_coordinates(im, P)
    e1, e2 = M.orientation_field(ch, P['sigma_v'], P['w_cap']); l1, l2 = M.line_field(ch, P['sigma_v'], P['w_cap'])
    cv = M.Conv(im.shape[:2], int(2.5 * radii.max()) + 4)
    FE = (cv.fft(e1), cv.fft(e2)); FL = (cv.fft(l1), cv.fft(l2)); FV = (cv.fft(e1 + l1), cv.fft(e2 + l2))
    out = []
    for (y, x) in pts:
        sl = (slice(max(y - 2, 0), y + 3), slice(max(x - 2, 0), x + 3)); best = (-1, 0, 0, 0)
        for ri, r in enumerate(radii[:9]):
            A = M.ring_alignment(cv, FV[0], FV[1], r, P['ring_hw']); Vt = M.tail_logp(A, q0, q1)
            val = Vt[sl].max()
            if val > best[0]:
                AE = M.ring_alignment(cv, FE[0], FE[1], r, P['ring_hw']); AL = M.ring_alignment(cv, FL[0], FL[1], r, P['ring_hw'])
                best = (val, r, AE[sl].max(), AL[sl].max())
        out.append('(%d,%d) V=%.2f r=%.1f edge=%.2f line=%.2f w_e=%.2f w_l=%.2f' % (y, x, best[0], best[1], best[2], best[3], np.hypot(e1, e2)[y, x], np.hypot(l1, l2)[y, x]))
    print(v, ' | '.join(out), flush=True)
