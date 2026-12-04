"""Rank of the lab's fine-detail statistic U1 (work/r2/k13d/<w>.pkl, discs = y, x, U, nipple distance, paint, in target) at every
region the final operator answers on the recent images: best disc centred in the answered region (dilated 1.5 mm), rank among the
image's discs, z = (U - median)/(1.4826 MAD).  Kind: T = centroid in/within 2 mm of a target region, F = false."""
import pickle, json, numpy as np, scipy.ndimage as ndi
O = 'organiser_runs/round_2/outputs'
for i in range(1, 39):
    w = f'w{i:02d}'; K = pickle.load(open(f'work/r2/k13d/{w}.pkl', 'rb'))
    for im in ('CC_recent', 'MLO_recent'):
        o = np.load(f'{O}/{w}/{im}.npz'); t = np.load(f'data/{w}/{im}_target.npz'); px = json.load(open(f'data/{w}/{im}.json'))['pixel_size_mm']
        D = K[im]['discs']; U = D[:, 2]; med = np.median(U); mad = 1.4826*np.median(np.abs(U-med))
        rl = o['region_labels']; rm = t['region_mask']
        dt = ndi.distance_transform_edt(~rm)*px if rm.any() else None
        for k, s in enumerate(o['region_scores']):
            if s < float(o['region_threshold']): continue
            R = rl == k+1; cy, cx = ndi.center_of_mass(R); Rd = ndi.binary_dilation(R, iterations=int(1.5/px))
            ins = Rd[D[:, 0].astype(int), D[:, 1].astype(int)]
            kind = 'T' if (dt is not None and dt[int(cy), int(cx)] <= 2.0) else 'F'
            if not ins.any(): print(f'{w} {im:10s} ({cy:4.0f},{cx:4.0f}) {kind} score {s:5.2f} | no disc'); continue
            u = U[ins].max(); print(f'{w} {im:10s} ({cy:4.0f},{cx:4.0f}) {kind} score {s:5.2f} | U1 {u:.3f} z {(u-med)/mad:5.1f} rank {int((U > u).sum())+1:3d} of {len(U)}')
