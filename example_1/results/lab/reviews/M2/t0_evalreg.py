# Reviewer M2 (T0 task): copy of work/lab/evalreg.py; only change: the target cache is never written into the lab.
"""Evaluation as in PROBLEM.md. answers: dict[(w,im)] -> list of (cy, cx, score) of answer regions (already thresholded)."""
import numpy as np, os, json
from scipy import ndimage as ndi
_T = {}; _C = None; _CACHE = 'work/r2/targets_cache.pkl'   # M2: read only (exists); never rewritten here
_CACHE_W = '/tmp/M2/t0/targets_cache.pkl'
class _Dist:
    """distance (mm) from a pixel to a target region (0 inside): the same values as the distance transform, computed at the point asked."""
    def __init__(self, yx, px): self.yx = yx; self.px = px
    def __getitem__(self, p): return float(np.sqrt(((self.yx-np.array(p, np.float64))**2).sum(1).min()))*self.px
def targets(w, im):
    """(number of target regions, per region a distance map dt[y, x] in mm). The regions' pixels are cached in work/r2/targets_cache.pkl."""
    global _C, _CACHE
    if (w, im) not in _T:
        if _C is None:
            import pickle
            if not os.path.exists(_CACHE):
                _CACHE = _CACHE_W                # M2: would be written to scratch, not into the lab
                C = {}
                for i in range(1, 39):
                    for m in ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']:
                        tg = np.load(f'data/w{i:02d}/{m}_target.npz'); px = json.load(open(f'data/w{i:02d}/{m}.json'))['pixel_size_mm']
                        lab, n = ndi.label(tg['region_mask'])
                        C[(f'w{i:02d}', m)] = (px, [np.argwhere(lab == k).astype(np.int32) for k in range(1, n+1)])
                pickle.dump(C, open(_CACHE, 'wb'))
            _C = pickle.load(open(_CACHE, 'rb'))
        px, L = _C[(w, im)]
        _T[(w, im)] = (len(L), [_Dist(yx.astype(np.float64), px) for yx in L])
    return _T[(w, im)]
def evaluate(answers, women, verbose=False):
    miss = 0; false = 0; ntar = 0; wmiss = []; wfalse = []; details = []
    for w in women:
        has_t = False; has_a = False
        for im in ['CC_recent', 'MLO_recent']:
            n, dts = targets(w, im); ntar += n; has_t |= n > 0
            ans = answers.get((w, im), []); has_a |= len(ans) > 0
            # each answer -> nearest target (by distance of centroid), valid if within 2 mm
            cand = {}
            for ai, (cy, cx, sc) in enumerate(ans):
                if n == 0: continue
                d = [dt[int(round(cy)), int(round(cx))] for dt in dts]
                k = int(np.argmin(d))
                if d[k] <= 2.0: cand.setdefault(k, []).append((sc, ai))
            found = set(); used = set()
            for k, lst in cand.items():
                lst.sort(reverse=True); found.add(k); used.add(lst[0][1])
            miss += n-len(found); false += len(ans)-len(used)
            if n-len(found): details.append((w, im, 'MISS', n-len(found)))
            if len(ans)-len(used): details.append((w, im, 'FALSE', len(ans)-len(used)))
        if has_t and not has_a: wmiss.append(w)
        if has_a and not has_t: wfalse.append(w)
    return dict(n_targets=ntar, regions_missed=miss, regions_false=false, women_missed=wmiss, women_false=wfalse, details=details)
