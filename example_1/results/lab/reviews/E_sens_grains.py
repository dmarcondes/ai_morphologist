"""Reviewer E, sensitivity study, step 1: grain cache.
Computes (o, geo) = detect.grains(a, px) for every image with a COPY of operators/final (in /tmp/reviewE/sens/op)
and saves /tmp/reviewE/sens/grains/<w>_<image>.npz (o, off, q, d, area, px).
Usage: python E_sens_grains.py SHARD NSHARDS [H0=..] [W_SE=..] [OUT=dir]"""
import os, sys, json, glob, time
os.environ.setdefault('OMP_NUM_THREADS', '1'); os.environ.setdefault('NUMBA_NUM_THREADS', '1')
OPDIR = '/tmp/reviewE/sens/op'
sys.path.insert(0, OPDIR)
import numpy as np
import detect

LAB = '/lab'
shard, nsh = int(sys.argv[1]), int(sys.argv[2])
out = '/tmp/reviewE/sens/grains'
for a in sys.argv[3:]:
    k, v = a.split('=')
    if k == 'OUT': out = v
    elif k == 'H0': detect.H0 = float(v)
    elif k == 'W_SE': detect.W_SE = int(v)
assert os.path.abspath(detect.__file__).startswith(OPDIR)
os.makedirs(out, exist_ok=True)
imgs = sorted(glob.glob(f'{LAB}/data/w*/*.npy'))
for i, f in enumerate(imgs):
    if i % nsh != shard: continue
    w = f.split('/')[-2]; im = os.path.basename(f)[:-4]
    dst = f'{out}/{w}_{im}.npz'
    if os.path.exists(dst): continue
    px = float(json.load(open(f[:-4]+'.json'))['pixel_size_mm'])
    t = time.time(); a = np.load(f)
    o, geo = detect.grains(a, px=px)
    np.savez(dst+'.tmp.npz', o=o, off=np.array(geo['off']), q=geo['q'], d=geo['d'], area=geo['area'], px=px)
    os.replace(dst+'.tmp.npz', dst)
    print(w, im, len(o), f'{time.time()-t:.1f}s', flush=True)
