# E_tiny_masked.py (reviewer E): tiny strokes, max of t7loc / zloc within r of the stroke EXCLUDING pixels within 3 px of other paint
# (removes the contribution of neighbouring painted calcifications). Controls are already >5 px from paint, so unchanged.
import sys, json, numpy as np, pandas as pd
from multiprocessing import Pool
from scipy import ndimage as ndi
sys.path.insert(0, '/lab/reviews')
from E_tiny_stats import feats, D, PAD, RADII
OUT = '/tmp/reviewE/tiny'
S = pd.read_csv(f'{OUT}/strokes.csv'); S = S[S.diam < 0.2]


def one(key):
    w, im = key; g = S[(S.w == w) & (S.im == im)]
    t = np.load(f'{D}/{w}/{im}_target.npz')['mc_mask'] > 0; a = np.load(f'{D}/{w}/{im}.npy').astype(np.float32)
    mm = ndi.uniform_filter(a, 15) > 100
    sl, n = ndi.label(t, structure=np.ones((3, 3))); objs = ndi.find_objects(sl); out = []
    for _, s in g.iterrows():
        sy, sx = objs[s.lab-1]; y0, y1, x0, x1 = sy.start-PAD, sy.stop+PAD, sx.start-PAD, sx.stop+PAD
        st = sl[y0:y1, x0:x1] == s.lab; ds = ndi.distance_transform_edt(~st)
        oth = t[y0:y1, x0:x1] & ~st; do = ndi.distance_transform_edt(~oth) if oth.any() else np.full(st.shape, 99.)
        F = feats(a, mm, y0, y1, x0, x1, [0, 1e5], [1, 1])
        rec = dict(w=w, im=im, lab=s.lab)
        for st_ in ('t7loc', 'zloc'):
            for r in RADII:
                sel = (ds <= r) & (do > 3); rec[f'{st_}_m{r}'] = float(F[st_][sel].max()) if sel.any() else np.nan
        out.append(rec)
    return out


if __name__ == '__main__':
    keys = list(S.groupby(['w', 'im']).groups.keys()); R = []
    with Pool(2) as p:
        for o in p.imap(one, keys): R += o
    pd.DataFrame(R).to_csv(f'{OUT}/tiny_masked.csv', index=False); print(len(R))
