"""Assumption 'one offset vector per frame': the operator's offset against the offset the boxes give.
For each frame with >= 3 boxes: t_box = the integer shift (|t| <= smax_ref) maximising the sum over boxes of the thermal statistic
(maximum over all radii) read at the box centre + t; per box, its own best shift. Compared with the operator's t (run of s04).
usage: s08_registration.py <operator dir> <run dir> <out csv>   (smax_ref = 16)"""
import os, sys
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[v] = '1'
import numpy as np, pickle, csv
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'lib')); from common import *
from multiprocessing import Pool
from scipy import ndimage as ndi
opdir, run, out = sys.argv[1], sys.argv[2], sys.argv[3]; SM = 16

def one(f):
    M = load_model(opdir); u = load(f); b = u['boxes']
    if len(b) < 3: return None
    fields = M.statistics(u['rgb'], u['lwir'], M.PARAMS); Th = fields['Th'].max(0); H, W = Th.shape
    Thp = np.pad(Th, SM, mode='constant'); cy = np.clip(np.round((b[:, 0] + b[:, 2]) / 2).astype(int), 0, H - 1); cx = np.clip(np.round((b[:, 1] + b[:, 3]) / 2).astype(int), 0, W - 1)
    S = np.arange(-SM, SM + 1); dy, dx = np.meshgrid(S, S, indexing='ij'); d = np.hypot(dy, dx)
    Eb = np.stack([Thp[y:y + 2 * SM + 1, x:x + 2 * SM + 1] for y, x in zip(cy, cx)])       # box x dy x dx
    # smooth each box's map a little (3x3) so that its own best shift is not a single-pixel accident
    E = Eb.sum(0); E = np.where(d <= SM, E, -np.inf); ia, ib = np.unravel_index(np.argmax(E), E.shape); tb = (int(S[ia]), int(S[ib]))
    own = []
    for e in Eb:
        e = np.where(d <= SM, ndi.uniform_filter(e, 3), -np.inf); a_, b_ = np.unravel_index(np.argmax(e), e.shape); own.append((S[a_], S[b_], e.max()))
    own = np.array(own); strong = own[:, 2] >= 6.0                                          # boxes with a thermal response
    d_ = pickle.load(open(os.path.join(run, f + '.pkl'), 'rb')); to = d_['t']
    size = np.sqrt((b[:, 2] - b[:, 0] + 1) * (b[:, 3] - b[:, 1] + 1)); at = np.array([c.startswith('at') for c in u['classes']])
    resid = np.hypot(own[strong, 0] - tb[0], own[strong, 1] - tb[1]) if strong.any() else np.array([np.nan])
    return dict(frame=f, tod=u['meta']['time_of_day'], n=len(b), at_size=float(np.median(size[at])) if at.any() else np.nan, top_y=to[0], top_x=to[1], tbox_y=tb[0], tbox_x=tb[1],
                err=float(np.hypot(to[0] - tb[0], to[1] - tb[1])), norm_box=float(np.hypot(*tb)), n_strong=int(strong.sum()), resid_med=float(np.nanmedian(resid)),
                E0=float(Eb[:, SM, SM].sum() / len(b)), Eop=float(Eb[:, SM + to[0], SM + to[1]].sum() / len(b)), Ebox=float(E.max() / len(b)))

if __name__ == '__main__':
    with Pool(10) as p: R = [r for r in p.map(one, FRAMES, chunksize=1) if r]
    w = csv.DictWriter(open(out, 'w'), fieldnames=list(R[0])); w.writeheader(); w.writerows(R)
    e = np.array([r['err'] for r in R]); nb = np.array([r['norm_box'] for r in R]); tod = np.array([r['tod'] for r in R]); sz = np.array([r['at_size'] for r in R])
    print('frames with >= 3 boxes:', len(R))
    print('offset given by the boxes |t_box|: median %.1f, 90%% %.1f, max %.1f; frames with |t_box| > 10: %d' % (np.median(nb), np.percentile(nb, 90), nb.max(), (nb > 10).sum()))
    for s in ('morning', 'noon', 'afternoon'): print('  %-9s median |t_box| %.1f  median error of the operator %.1f  within 2 px %d of %d' % (s, np.median(nb[tod == s]), np.median(e[tod == s]), (e[tod == s] <= 2).sum(), (tod == s).sum()))
    print('operator against boxes: median error %.2f px; within 2 px in %d frames (%.0f%%); error with no registration (|t_box|) median %.2f' % (np.median(e), (e <= 2).sum(), 100 * (e <= 2).mean(), np.median(nb)))
    print('mean thermal statistic at the box centres: no shift %.2f, operator shift %.2f, box shift %.2f' % (np.mean([r['E0'] for r in R]), np.mean([r['Eop'] for r in R]), np.mean([r['Ebox'] for r in R])))
    print('per-box residual around the frame vector (boxes with thermal response >= 6): median over frames %.2f px' % np.nanmedian([r['resid_med'] for r in R]))
    ok = np.isfinite(sz); print('rank correlation of |t_box| with the AT box size (height proxy): %.2f' % (np.corrcoef(np.argsort(np.argsort(nb[ok])), np.argsort(np.argsort(sz[ok])))[0, 1]))
    for lo, hi in ((0, 13), (13, 20), (20, 32), (32, 99)):
        m = ok & (sz >= lo) & (sz < hi); print('  AT size %2d-%2d px: frames %3d  median |t_box| %.1f  max %.1f  operator error median %.1f' % (lo, hi, m.sum(), np.median(nb[m]) if m.any() else np.nan, nb[m].max() if m.any() else np.nan, np.median(e[m]) if m.any() else np.nan))
