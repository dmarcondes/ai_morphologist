"""Reviewer M, supplement to m_whiten.py (statistics only, no operator runs): noise share of the whitened channels
with the diagonal second difference at lag 2 (insensitive-to-lag-1 check, since JPEG 4:2:0 chroma is upsampled 2x),
and vertical 8x8 blockiness (rows 7|8, ...). Output /tmp/revM/whiten_extra.npz.  usage: python3 reviews/m_whiten_extra.py"""
import os
for k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[k] = '1'
import sys, glob, numpy as np
sys.path.insert(0, 'reviews'); from m_whiten import pca, blockiness
def ns_lag(y, L):
    d = y[:-L, :-L] - y[L:, :-L] - y[:-L, L:] + y[L:, L:]
    return (1.4826 * np.median(np.abs(d - np.median(d))) / 2.0) ** 2 / y.var()
fids = sorted(os.path.basename(p) for p in glob.glob('data/f*')); out = dict(ns1=[], ns2=[], blv=[])
for f in fids:
    rgb = np.load('data/%s/rgb.npy' % f); mu, ev, U = pca(rgb); Y = (rgb.astype(np.float64) - mu) @ (U / np.sqrt(ev))
    out['ns1'].append([ns_lag(Y[..., k], 1) for k in range(3)]); out['ns2'].append([ns_lag(Y[..., k], 2) for k in range(3)])
    out['blv'].append([blockiness(Y[..., k].T) for k in range(3)])
np.savez('/tmp/revM/whiten_extra.npz', fids=np.array(fids), **{k: np.array(v) for k, v in out.items()})
for k, v in out.items():
    v = np.array(v); print(k, ' | '.join('k=%d %.3f/%.3f/%.3f' % (c + 1, *np.percentile(v[:, c], [25, 50, 75])) for c in range(3)))
