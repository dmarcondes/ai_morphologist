"""E_strokes.py (reviewer E): recall of paint strokes by size, found = an answered calcification (organiser outputs, score >= mc_threshold)
inside the stroke dilated by 4 px. Lists strokes >= 1.5 mm not found. Output /tmp/reviewE/strokes.txt"""
import json, numpy as np
from scipy import ndimage as ndi
L = '/lab'; IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']
B = [0, .2, .3, .5, 1, 1.5, 2, 99]; tot = np.zeros(len(B)-1, int); fnd = np.zeros(len(B)-1, int); big = []
for i in range(1, 39):
    w = f'w{i:02d}'
    for im in IM:
        t = np.load(f'{L}/data/{w}/{im}_target.npz'); pm = t['mc_mask']
        if not pm.any(): continue
        px = json.load(open(f'{L}/data/{w}/{im}.json'))['pixel_size_mm']
        o = np.load(f'{L}/organiser_runs/round_1/outputs/{w}/{im}.npz'); mc = o['mc']; ans = mc[mc[:, 2] >= o['mc_threshold']]
        allp = mc
        lab, n = ndi.label(pm, structure=np.ones((3, 3)))
        A = np.zeros(pm.shape, bool); A[ans[:, 0].astype(int), ans[:, 1].astype(int)] = True
        Aall = np.zeros(pm.shape, np.float32) - 99; 
        for y, x, s in allp: Aall[int(y), int(x)] = max(Aall[int(y), int(x)], s)
        for k, sl in enumerate(ndi.find_objects(lab), 1):
            y0, y1, x0, x1 = max(sl[0].start-5, 0), sl[0].stop+5, max(sl[1].start-5, 0), sl[1].stop+5
            m = ndi.binary_dilation(lab[y0:y1, x0:x1] == k, iterations=4); area = (lab[sl] == k).sum()
            d = 2*np.sqrt(area/np.pi)*px; b = np.searchsorted(B, d, side='right')-1
            f = A[y0:y1, x0:x1][m].any(); tot[b] += 1; fnd[b] += f
            if d >= 1.5 and not f:
                best = Aall[y0:y1, x0:x1][m].max(); big.append((w, im, int(np.mean(np.nonzero(lab[sl] == k)[0])+sl[0].start), int(np.mean(np.nonzero(lab[sl] == k)[1])+sl[1].start), round(d, 2), best, bool(t['region_mask'][sl][lab[sl] == k].any())))
with open('/tmp/reviewE/strokes.txt', 'w') as f:
    for j in range(len(B)-1): print(f'[{B[j]},{B[j+1]}) mm: strokes {tot[j]} found {fnd[j]} ({fnd[j]/max(tot[j],1):.2f})', file=f)
    print(f'strokes >= 1.5 mm not found: {len(big)}  (w, image, y, x, diam mm, best mc score within stroke+4px (-99 none), in target region)', file=f)
    for r in big: print(r, file=f)
print(open('/tmp/reviewE/strokes.txt').read())
