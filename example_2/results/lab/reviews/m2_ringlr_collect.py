"""Part 1 (collection): per-pixel (w exact, psi) on the rings of found mines, missed mines and background rings.
Output: /tmp/revM2/ringlr/pix_<chunk>.npz. Usage: python m2_ringlr_collect.py <chunk> <nchunks>"""
import os
for k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[k] = '1'
import sys, pickle, importlib.util, numpy as np
from scipy import ndimage as ndi
LAB = '/lab'
def load(name, path):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
M = load('model', LAB + '/operators/final/model.py'); EV = load('ev', LAB + '/work/lib/evalmines.py')
P = M.PARAMS; RADII = P['radii']; HW = P['ring_hw']

def w_exact(tr):
    a = tr.ravel(); N = a.size; k = np.empty(N, np.float64); k[np.argsort(a, kind='stable')] = np.arange(1, N + 1)
    return (-np.log((N - k + 1) / N)).reshape(tr.shape).astype(np.float32)

def fields(rgb):
    """[(cos2theta, sin2theta, w_exact)] for order 1 (orientation_field) and order 2 (line_field), as model.py"""
    ch = M.colour_coordinates(rgb, P); s = P['sigma_v']
    Jxx = Jyy = Jxy = 0; Sxx = Syy = Sxy = 0
    for c in ch:
        gy = ndi.gaussian_filter(c, s, order=(1, 0)); gx = ndi.gaussian_filter(c, s, order=(0, 1))
        Jxx = Jxx + gx * gx; Jyy = Jyy + gy * gy; Jxy = Jxy + gx * gy
        hxx = ndi.gaussian_filter(c, s, order=(0, 2)); hyy = ndi.gaussian_filter(c, s, order=(2, 0)); hxy = ndi.gaussian_filter(c, s, order=(1, 1))
        Sxx = Sxx + hxx * hxx + hxy * hxy; Syy = Syy + hyy * hyy + hxy * hxy; Sxy = Sxy + hxy * (hxx + hyy)
    out = []
    for a, b, c in ((Jxx, Jyy, Jxy), (Sxx, Syy, Sxy)):
        nrm = np.sqrt((a - b) ** 2 + 4 * c ** 2) + 1e-12
        out.append(((a - b) / nrm, 2 * c / nrm, w_exact(a + b)))
    return out

OFF = {}
def offsets(r):
    if r not in OFF:
        R = int(np.ceil(r + HW)) + 1; yy, xx = np.mgrid[-R:R + 1, -R:R + 1]; m = np.abs(np.hypot(yy, xx) - r) <= HW
        OFF[r] = (yy[m], xx[m])
    return OFF[r]

def ring_pix(F, cy, cx, r, H, W):
    dy, dx = offsets(r); y = cy + dy; x = cx + dx; ok = (y >= 0) & (y < H) & (x >= 0) & (x < W)
    dy, dx, y, x = dy[ok], dx[ok], y[ok], x[ok]; phi = np.arctan2(dy, dx)
    res = []
    for c2, s2, w in F:
        c = c2[y, x]; s = s2[y, x]
        cp = c * np.cos(2 * phi) + s * np.sin(2 * phi); sp_ = s * np.cos(2 * phi) - c * np.sin(2 * phi)
        res.append((w[y, x], np.mod(np.arctan2(sp_, cp), 2 * np.pi)))
    return res

def main_boxes(chunk, nch):
    """every target box, found or missed: ring from the box (centre, operator radius nearest 0.9 x half-size)"""
    ids = ['f%04d' % i for i in range(1, 218)][chunk::nch]; cols = {k: [] for k in ('w', 'psi', 'order', 'frame', 'r', 'ring', 'found')}; nr = 0
    preds, _ = pickle.load(open('/tmp/revM2/base_full.pkl', 'rb'))
    for f in ids:
        fi = int(f[1:]); rgb = np.load(f'{LAB}/data/{f}/rgb.npy'); t = np.load(f'{LAB}/data/{f}/frame_target.npz', allow_pickle=True)
        boxes = np.asarray(t['boxes'], float).reshape(-1, 4); H, W = rgb.shape[:2]; F = fields(rgb)
        taken = EV.count(np.asarray(preds[f], float).reshape(-1, 3), 0.0, boxes, t['classes'])['taken']
        for j, (y0, x0, y1, x1) in enumerate(boxes):
            hs = 0.5 * np.sqrt((y1 - y0 + 1) * (x1 - x0 + 1)); r = float(RADII[np.argmin(np.abs(RADII - 0.9 * hs))])
            for o, (w, psi) in enumerate(ring_pix(F, int(round((y0 + y1) / 2)), int(round((x0 + x1) / 2)), r, H, W)):
                n = len(w); cols['w'].append(w); cols['psi'].append(psi.astype(np.float32)); cols['order'].append(np.full(n, o, np.int8))
                cols['frame'].append(np.full(n, fi, np.int16)); cols['r'].append(np.full(n, r, np.float32)); cols['ring'].append(np.full(n, nr, np.int32))
                cols['found'].append(np.full(n, bool(taken[j])))
            nr += 1
        print(f, flush=True)
    np.savez_compressed(f'/tmp/revM2/ringlr/pixbox_{chunk}.npz', **{k: np.concatenate(v) for k, v in cols.items()})

def main(chunk, nch):
    preds, infos = pickle.load(open('/tmp/revM2/base_full.pkl', 'rb'))
    ids = ['f%04d' % i for i in range(1, 218)][chunk::nch]
    rng = np.random.default_rng(1000 + chunk)
    cols = {k: [] for k in ('w', 'psi', 'order', 'set', 'frame', 'r', 'ring')}; nring = 0
    def add(res, st, fi, r):
        nonlocal nring
        for o, (w, psi) in enumerate(res):
            n = len(w); cols['w'].append(w); cols['psi'].append(psi.astype(np.float32)); cols['order'].append(np.full(n, o, np.int8))
            cols['set'].append(np.full(n, st, np.int8)); cols['frame'].append(np.full(n, fi, np.int16)); cols['r'].append(np.full(n, r, np.float32))
            cols['ring'].append(np.full(n, nring, np.int32))
        nring += 1
    for f in ids:
        fi = int(f[1:]); rgb = np.load(f'{LAB}/data/{f}/rgb.npy'); t = np.load(f'{LAB}/data/{f}/frame_target.npz', allow_pickle=True)
        boxes = np.asarray(t['boxes'], float).reshape(-1, 4); H, W = rgb.shape[:2]
        pr = np.asarray(preds[f], float).reshape(-1, 3); info = infos[f]
        assert np.allclose(pr[:, :2], info['ob'][:, :2])
        c = EV.count(pr, 0.0, boxes, t['classes']); kept_idx = np.nonzero(pr[:, 2] >= 0)[0]
        F = fields(rgb); rs_found = []
        for i, j in enumerate(c['assign']):
            if j < 0: continue
            k = kept_idx[i]; r = float(info['T'][info['founder'][k], 2]); cy, cx = int(round(pr[k, 0])), int(round(pr[k, 1]))
            add(ring_pix(F, cy, cx, r, H, W), 0, fi, r); rs_found.append(r)
        for j in np.nonzero(~c['taken'])[0]:
            y0, x0, y1, x1 = boxes[j]; hs = 0.5 * np.sqrt((y1 - y0 + 1) * (x1 - x0 + 1))
            r = float(RADII[np.argmin(np.abs(RADII - 0.9 * hs))])
            add(ring_pix(F, int(round((y0 + y1) / 2)), int(round((x0 + x1) / 2)), r, H, W), 1, fi, r)
        # background: 3 rings per found ring, same radius, random centres >= 1.5 box sizes from every box
        bs = np.maximum(boxes[:, 2] - boxes[:, 0], boxes[:, 3] - boxes[:, 1]) + 1
        for r in rs_found:
            got = 0
            for _ in range(2000):
                if got == 3: break
                m = int(np.ceil(r)) + 1; y = rng.integers(m, H - m); x = rng.integers(m, W - m)
                dy = np.maximum(np.maximum(boxes[:, 0] - y, y - boxes[:, 2]), 0); dx = np.maximum(np.maximum(boxes[:, 1] - x, x - boxes[:, 3]), 0)
                if (np.hypot(dy, dx) < 1.5 * bs).any(): continue
                add(ring_pix(F, y, x, r, H, W), 2, fi, r); got += 1
        print(f, len(rs_found), int((~c['taken']).sum()), flush=True)
    np.savez_compressed(f'/tmp/revM2/ringlr/pix_{chunk}.npz', **{k: np.concatenate(v) for k, v in cols.items()})

if __name__ == '__main__':
    if len(sys.argv) > 3 and sys.argv[3] == 'boxes': main_boxes(int(sys.argv[1]), int(sys.argv[2]))
    else: main(int(sys.argv[1]), int(sys.argv[2]))
