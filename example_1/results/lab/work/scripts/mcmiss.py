# mcmiss.py : why visible strokes of paint (equivalent diameter >= 0.3 mm) are not answered at the calcification threshold ln 12
# -> stdout (work/mcmiss.txt). Uses the cached grain tables (work/gr7/) and the particle scores/states of the adopted pipeline
# (work/gr7_SA_KsigD.pkl). A stroke is found by a grain lying within 4 px of it. Classes, in this order:
#   answered      : an alive particle with S >= ln 12
#   weak          : an alive particle, best S in [-4, ln 12)   (split: fine/coarse octave; W of that particle; raw S before the size prior)
#   represented   : grains with raw S >= ln 12, none alive (merged / unresolved / absorbed: the object is answered elsewhere, > 4 px away)
#   faint         : grains, none alive, raw S < ln 12
#   no grain      : no regional maximum of W with W >= 1.5 and dynamics >= 2.5 within 4 px
import sys, json, pickle, numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, 'operators/final')
from detect import C
from particles import score
W = [f'w{i:02d}' for i in range(1, 39)]; IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']; LN = float(np.log(12))
SA = pickle.load(open('work/gr7_SA_KsigD.pkl', 'rb'))
cls = []; diam = []; info = []; bs = []
for w in W:
    for im in IM:
        t = np.load(f'data/{w}/{im}_target.npz')['mc_mask'] > 0
        if not t.any(): continue
        px = json.load(open(f'data/{w}/{im}.json'))['pixel_size_mm']; o = np.load(f'work/gr7/{w}_{im}.npz')['o']; S, al = SA[(w, im)]
        raw, fits = score(o); bs.append([fits[(k, L)][1] for k in range(4) for L in ('T8', 'T15', 'T30')])
        sl, n = ndi.label(t, structure=np.ones((3, 3))); ar = ndi.sum(np.ones(sl.shape), sl, range(1, n+1)); dm = 2*np.sqrt(ar/np.pi)*px
        d, idx = ndi.distance_transform_edt(sl == 0, return_indices=True); near = np.where(d <= 4, sl[idx[0], idx[1]], 0)
        gs = near[np.clip(np.round(o[:, 0]).astype(int), 0, sl.shape[0]-1), np.clip(np.round(o[:, 1]).astype(int), 0, sl.shape[1]-1)]
        for i in np.nonzero(dm >= 0.3)[0]:
            g = np.nonzero(gs == i+1)[0]; diam.append(dm[i])
            if len(g) == 0: cls.append('no grain'); info.append((np.nan,)*4); continue
            a = g[al[g] & (S[g] >= -4)]
            if len(a) and S[a].max() >= LN: cls.append('answered'); info.append((np.nan,)*4); continue
            if len(a):
                j = a[np.argmax(S[a])]; cls.append('weak'); info.append((S[j], raw[j], o[j, C['oct']], o[j, C['W']])); continue
            j = g[np.argmax(raw[g])]; cls.append('represented' if raw[j] >= LN else 'faint'); info.append((S[j], raw[j], o[j, C['oct']], o[j, C['W']]))
cls = np.array(cls); diam = np.array(diam); info = np.array(info); bs = np.array(bs)
print('strokes of equivalent diameter >= 0.3 mm:', len(cls))
for c in ('answered', 'weak', 'represented', 'faint', 'no grain'):
    s = cls == c; print(f'  {c:12s} {s.sum():4d} | diameter [0.3,0.5): {(s & (diam < 0.5)).sum()}  [0.5,1): {(s & (diam >= 0.5) & (diam < 1)).sum()}  >=1: {(s & (diam >= 1)).sum()}')
s = cls == 'weak'; x = info[s]
print('weak: best alive particle | octave counts', {int(k): int((x[:, 2] == k).sum()) for k in range(4)},
      '| raw S >= ln 12 (lost by the size prior alone):', int((x[:, 1] >= LN).sum()),
      '| S quartiles', np.round(np.percentile(x[:, 0], [25, 50, 75]), 2), '| W quartiles', np.round(np.percentile(x[:, 3], [25, 50, 75]), 1))
for k in (0, 1):
    y = x[x[:, 2] == k]; print(f'   octave {k}: n {len(y)} S quartiles', np.round(np.percentile(y[:, 0], [25, 50, 75]), 2), 'W quartiles', np.round(np.percentile(y[:, 3], [25, 50, 75]), 1))
print('tail scale b per cell (octave x length), images with paint: median', np.round(np.median(bs, 0), 2), '| 90 %', np.round(np.percentile(bs, 90, 0), 2))
