"""E2 green: run operators/final/model.py detect() on dev frames for variants of the visible image (thermal unchanged).
python3 -I reviews/E2_green_run.py SHARD NSHARD [variants]   (from the lab root) -> /tmp/revE2/green/out/<variant>/<fid>.npy
Variants: orig (uint8 as stored), E (orig as float64), A (vis_green as the lab builds it, testsets.visible),
B (same affine map, float64, no round/clip), C (clipped, not rounded), D (rounded, not clipped).
Also writes /tmp/revE2/green/out/clipstats/<fid>.json for variant A (share clipped, distinct levels per channel)."""
import os, sys, json, importlib.util
for k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[k] = '1'
import numpy as np
ROOT = os.getcwd(); OUT = '/tmp/revE2/green/out'
def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m; spec.loader.exec_module(m); return m
model = _load('e2g_model', os.path.join(ROOT, 'operators/final/model.py'))
ts = _load('e2g_ts', os.path.join(ROOT, 'work/r2/tests/testsets.py'))

def green_float(rgb):   # copy of testsets.visible('vis_green') before np.clip(np.round(.))
    x = rgb.astype(np.float64); mu = x.reshape(-1, 3).mean(0); d = x - mu
    return np.stack([0.75 * mu[0] + 0.9 * d[..., 2], 1.05 * mu[1] + 0.9 * d[..., 0], 0.6 * mu[2] + 0.9 * d[..., 1]], -1)

def variant(v, rgb):
    if v == 'orig': return rgb
    if v == 'E': return rgb.astype(np.float64)
    if v == 'A': return ts.visible('vis_green', rgb)
    y = green_float(rgb)
    if v == 'B': return y
    if v == 'C': return np.clip(y, 0, 255)
    if v == 'D': return np.round(y)
    raise KeyError(v)

def run(rgb, lw):   # as operators/final/operator.py run()
    try:
        ob = model.detect(rgb, lw); m = ob[:, :3].astype(float); m = m[np.isfinite(m).all(1)][:5000]
    except Exception as e:
        print('EXC', e, flush=True); m = np.zeros((0, 3))
    return m.reshape(-1, 3)

if __name__ == '__main__':
    sh, nsh = int(sys.argv[1]), int(sys.argv[2])
    vs = sys.argv[3].split(',') if len(sys.argv) > 3 else ['orig', 'A', 'B', 'E', 'C', 'D']
    fids = ts.all_fids()[sh::nsh]
    for v in vs + ['clipstats']: os.makedirs(os.path.join(OUT, v), exist_ok=True)
    for fid in fids:
        rgb = np.load(os.path.join(ROOT, 'data', fid, 'rgb.npy')); lw = np.load(os.path.join(ROOT, 'data', fid, 'lwir.npy'))
        cs = os.path.join(OUT, 'clipstats', fid + '.json')
        if not os.path.exists(cs):
            y = green_float(rgb); a = ts.visible('vis_green', rgb)
            assert np.array_equal(a, np.clip(np.round(y), 0, 255).astype(np.uint8))
            lo = y < -0.5; hi = y >= 255.5      # pixels whose rounded value is changed by the clip
            json.dump(dict(fid=fid, any_clip=float((lo | hi).any(-1).mean()), lo=lo.mean((0, 1)).tolist(), hi=hi.mean((0, 1)).tolist(),
                           lev_orig=[int(len(np.unique(rgb[..., c]))) for c in range(3)],
                           lev_A=[int(len(np.unique(a[..., c]))) for c in range(3)],
                           mean_orig=rgb.reshape(-1, 3).mean(0).tolist(), std_orig=rgb.reshape(-1, 3).std(0).tolist(),
                           ymin=y.reshape(-1, 3).min(0).tolist(), ymax=y.reshape(-1, 3).max(0).tolist()), open(cs, 'w'))
        for v in vs:
            p = os.path.join(OUT, v, fid + '.npy')
            if os.path.exists(p): continue
            np.save(p, run(variant(v, rgb), lw))
        print(fid, flush=True)
