"""R5 stress sets of the visible image: make(setname, fid) -> (rgb, lwir, boxes, classes, info), like work/r2/tests/testsets.py.
The vis_green map in floating point is copied from work/r2/tests/testsets.py visible('vis_green') (identical formula to
referee M's reviews/m2_recolour_run.py `affine`, whose decomposition B/C/D/A this mirrors):
  green_float  the map in float64, no rounding, no clipping (values may leave [0, 255])
  green_round  rounded, not clipped (float64 holding integers, values may leave [0, 255])
  green_clip   clipped to [0, 255], not rounded (float64)
  green_both   rounded and clipped, uint8 (= r2 vis_green)
  jpeg40       = r2 vis_jpeg (JPEG quality 40), uint8
  lowc         = r2 vis_lowc (contrast halved about the mean, rounded), uint8
  dev          the frames as given
lwir, boxes and classes are those of the frame. info['rails'] = share of pixels with a channel exactly at 0 or 255 of
the array returned; info['out'] = share of pixels with a channel outside [0, 255]."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'work', 'r3')); import lab
TS = lab.load_module(os.path.join(ROOT, 'work', 'r2', 'tests', 'testsets.py'), 'r5_r2_testsets')
SETS = ['dev', 'green_float', 'green_round', 'green_clip', 'green_both', 'jpeg40', 'lowc']

def green_affine(rgb):
    x = rgb.astype(np.float64); mu = x.reshape(-1, 3).mean(0); d = x - mu
    return np.stack([0.75 * mu[0] + 0.9 * d[..., 2], 1.05 * mu[1] + 0.9 * d[..., 0], 0.6 * mu[2] + 0.9 * d[..., 1]], -1)

def make(setname, fid):
    rgb, lw, boxes, classes, meta = TS.load(fid)
    info = dict(set=setname, fid=fid, session=TS.session_of(fid))
    if setname == 'dev': y = rgb
    elif setname == 'green_float': y = green_affine(rgb)
    elif setname == 'green_round': y = np.round(green_affine(rgb))
    elif setname == 'green_clip': y = np.clip(green_affine(rgb), 0, 255)
    elif setname == 'green_both': y = TS.visible('vis_green', rgb)
    elif setname == 'jpeg40': y = TS.visible('vis_jpeg', rgb)
    elif setname == 'lowc': y = TS.visible('vis_lowc', rgb)
    else: raise KeyError(setname)
    if setname == 'green_both': assert np.array_equal(y, np.clip(np.round(green_affine(rgb)), 0, 255).astype(np.uint8))
    info['rails'] = float(((y == 0) | (y == 255)).any(2).mean()); info['out'] = float(((y < 0) | (y > 255)).any(2).mean())
    return y, lw, boxes, classes, info
