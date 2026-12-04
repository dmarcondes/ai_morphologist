"""Reviewer S, round 3, reply. What is a scale term between the two images worth in the count?
M (REVIEW_M_3 §2) measured, per session, the slope of a box's best thermal shift on its position (px per 100 px):
morning dy/y +0.44, dx/x -0.24; noon -0.98, -1.61; afternoon -0.63, +0.26. My own slopes (reviews/S3_warp.py) agree in
sign in four cells of six (all three along y, both at noon). Here the thermal image of every frame is resampled about the frame centre by the session's
slopes (shift convention of the lab: the thermal feature of an object at p is read at p + t, t = a + s (p - c); so the
corrected image is lw'(p) = lw(c + (1 + s)(p - c)), bilinear), with the sign as measured ('plus'), with the opposite
sign as a control ('minus'), and the delivered operator is run unchanged (its own registration then finds the vector).
usage: python3 reviews/S3r_similarity.py [nproc]   -> /tmp/S3/sim/*.npz, table printed"""
import sys, os, json, numpy as np
from scipy import ndimage as ndi
D = '/lab'; OUT = '/tmp/S3/sim'
sys.path.insert(0, D + '/reviews')
from S3_view import match
SL = {'morning': (0.0044, -0.0024), 'noon': (-0.0098, -0.0161), 'afternoon': (-0.0063, 0.0026)}
def session(fid):
    k = int(fid[1:]); return 'morning' if k <= 75 else ('noon' if k <= 158 else 'afternoon')
def warp(lw, sy, sx):
    yy, xx = np.mgrid[0:512, 0:640].astype(np.float32)
    cy, cx = 255.5 + (1 + sy) * (yy - 255.5), 319.5 + (1 + sx) * (xx - 319.5)
    return np.stack([ndi.map_coordinates(lw[..., k].astype(np.float32), [cy, cx], order=1, mode='nearest') for k in range(3)], -1).round().clip(0, 255).astype(np.uint8)
_op = None
def job(a):
    global _op
    fid, cond = a; fn = f'{OUT}/{fid}_{cond}.npz'
    if os.path.exists(fn): return fn
    if _op is None:
        import importlib.util
        spec = importlib.util.spec_from_file_location('s3sim_operator', D + '/operators/final/operator.py')
        _op = importlib.util.module_from_spec(spec); spec.loader.exec_module(_op)
    rgb = np.load(f'{D}/data/{fid}/rgb.npy'); lw = np.load(f'{D}/data/{fid}/lwir.npy'); meta = json.load(open(f'{D}/data/{fid}/frame.json'))
    sy, sx = SL[session(fid)]; sg = {'plus': 1, 'minus': -1, 'zero': 0}[cond]
    res = _op.run({'id': 'unit', 'images': {'rgb': rgb, 'lwir': warp(lw, sg * sy, sg * sx)}, 'meta': meta})
    np.savez(fn + '.tmp.npz', mines=np.asarray(res['mines'], float).reshape(-1, 3), threshold=float(res['threshold'])); os.replace(fn + '.tmp.npz', fn); return fn
if __name__ == '__main__':
    from multiprocessing import Pool
    F = ['f%04d' % i for i in range(1, 218)]; jobs = [(f, c) for c in ('zero', 'plus', 'minus') for f in F]
    with Pool(int(sys.argv[1]) if len(sys.argv) > 1 else 6) as p: list(p.imap_unordered(job, jobs, chunksize=2))
    tot = {}
    for c in ('organiser', 'zero', 'plus', 'minus'):
        for f in F:
            t = np.load(f'{D}/data/{f}/frame_target.npz', allow_pickle=True); B = t['boxes']; ap = np.array([str(x).startswith('ap') for x in t['classes']])
            z = np.load(f'{D}/organiser_runs/round_3/outputs/{f}.npz') if c == 'organiser' else np.load(f'{OUT}/{f}_{c}.npz')
            fd, m, u = match(B, z['mines'].reshape(-1, 3), float(z['threshold']))
            v = np.array([(~fd & ap).sum(), (~fd & ~ap).sum(), (~u).sum()])
            for k in (session(f), 'all'): tot[(c, k)] = tot.get((c, k), 0) + v
    for c in ('organiser', 'zero', 'plus', 'minus'):
        print(f'{c:10s}', ' | '.join(f'{k}: ' + ' / '.join(map(str, tot[(c, k)])) for k in ('all', 'morning', 'noon', 'afternoon')))
