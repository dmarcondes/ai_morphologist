# mcstats.py : the calcification answer of the final operator (work/final_out) against the paint -> stdout (work/mcstats.txt).
# A stroke of paint (8-connected component of mc_mask) is found when an answer lies within 4 px of it.
# (1) strokes found by stroke size (equivalent diameter, mm) at the thresholds ln 12, 0 and -3 on the particle score;
# (2) answers in paint / outside paint at these thresholds, on the images with paint and on the women without any paint;
# (3) strokes found, recent images, inside and outside the target regions.
import pickle, json, numpy as np
from scipy import ndimage as ndi
IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']; W = [f'w{i:02d}' for i in range(1, 39)]
R = {w: pickle.load(open(f'work/final_out/{w}.pkl', 'rb')) for w in W}
THS = (float(np.log(12)), 0.0, -3.0); BINS = (0, 0.2, 0.3, 0.5, 1.0, 99)
found = {t: [] for t in THS}; size = []; inreg = []; rec = []
cnt = {t: dict(inp=0, outp=0, clean=[], per=[]) for t in THS}
CLEAN = [w for w in W if all(np.load(f'data/{w}/{im}_target.npz')['mc_mask'].sum() == 0 for im in IM)]
for w in W:
    for im in IM:
        tg = np.load(f'data/{w}/{im}_target.npz'); px = json.load(open(f'data/{w}/{im}.json'))['pixel_size_mm']
        sl, n = ndi.label(tg['mc_mask'] > 0, structure=np.ones((3, 3))); mc = R[w][im]['mc']
        if n:
            ar = ndi.sum(np.ones(sl.shape), sl, range(1, n+1)); size += list(2*np.sqrt(ar/np.pi)*px)
            inreg += list(ndi.maximum(tg['region_mask'] > 0, sl, range(1, n+1)) > 0); rec += [('recent' in im)]*n
            d, idx = ndi.distance_transform_edt(sl == 0, return_indices=True); near = np.where(d <= 4, sl[idx[0], idx[1]], 0)
        for t in THS:
            m = mc[mc[:, 2] >= t]; cnt[t]['per'].append(len(m))
            if w in CLEAN: cnt[t]['clean'].append(len(m))
            if n:
                st = near[np.clip(np.round(m[:, 0]).astype(int), 0, sl.shape[0]-1), np.clip(np.round(m[:, 1]).astype(int), 0, sl.shape[1]-1)]
                f = np.zeros(n+1, bool); f[st] = True; found[t] += list(f[1:]); cnt[t]['inp'] += int((st > 0).sum()); cnt[t]['outp'] += int((st == 0).sum())
size = np.array(size); inreg = np.array(inreg); rec = np.array(rec)
print('strokes:', len(size), '| women without paint:', CLEAN)
for t in THS:
    f = np.array(found[t]); c = cnt[t]
    print(f'threshold {t:5.2f}: strokes found {f.sum()} ({f.mean():.3f}) | by diameter (mm) ' +
          ' '.join(f'[{a},{b}): {f[(size >= a) & (size < b)].sum()}/{((size >= a) & (size < b)).sum()}' for a, b in zip(BINS[:-1], BINS[1:])))
    print(f'    answers on images with paint: in paint {c["inp"]}, outside {c["outp"]} | per image: median {np.median(c["per"]):.0f} mean {np.mean(c["per"]):.1f}'
          f' | women without paint: mean {np.mean(c["clean"]):.1f} median {np.median(c["clean"]):.0f} max {max(c["clean"])} per image')
    print(f'    recent images: strokes inside target regions found {f[rec & inreg].sum()}/{(rec & inreg).sum()} | outside {f[rec & ~inreg].sum()}/{(rec & ~inreg).sum()}'
          f' | prior images {f[~rec].sum()}/{(~rec).sum()}')
