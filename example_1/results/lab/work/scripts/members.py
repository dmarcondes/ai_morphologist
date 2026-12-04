# members.py : the member rule (groups.members) measured against the paint -> stdout (work/members.txt).
# Promoted = particles answered as calcifications only as members of a significant group (score >= ln 12 in work/final_out,
# below ln 12 in work/final_out_pair = the same operator without the member rule; same particles, same order).
# Prints: number of significant groups, sum of mu (expected background particles among the answered members, model),
# promoted particles within 4 px of paint / not, split by: recent groups inside a target region, recent groups outside, prior groups.
import pickle, json, numpy as np
from scipy import ndimage as ndi
W = [f'w{i:02d}' for i in range(1, 39)]; IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']; LN = float(np.log(12))
tot = {c: dict(groups=0, mu=0.0, members=0, prom=0, inp=0, outp=0, nopaint_img=0) for c in ('recent, in target region', 'recent, outside', 'prior')}
base = dict(inp=0, outp=0)
for w in W:
    A = pickle.load(open(f'work/final_out/{w}.pkl', 'rb')); B = pickle.load(open(f'work/final_out_pair/{w}.pkl', 'rb'))
    for im in IM:
        tg = np.load(f'data/{w}/{im}_target.npz'); px = json.load(open(f'data/{w}/{im}.json'))['pixel_size_mm']
        a = A[im]['mc']; b = B[im]['mc']; assert len(a) == len(b)
        near = ndi.distance_transform_edt(tg['mc_mask'] == 0) <= 4; has = bool((tg['mc_mask'] > 0).any())
        iy = np.clip(np.round(a[:, 0]).astype(int), 0, near.shape[0]-1); ix = np.clip(np.round(a[:, 1]).astype(int), 0, near.shape[1]-1)
        inp = near[iy, ix]; prom = (a[:, 2] >= LN) & (b[:, 2] < LN); ind = b[:, 2] >= LN
        if has: base['inp'] += int((ind & inp).sum()); base['outp'] += int((ind & ~inp).sum())
        dreg = ndi.distance_transform_edt(tg['region_mask'] == 0)*px if (tg['region_mask'] > 0).any() else None
        for g in A['groups'][im]:
            cy, cx, final, k, mu, s, r, nmem, mu1, nprom = g
            if nmem == 0: continue
            c = 'prior' if 'prior' in im else ('recent, in target region' if dreg is not None and dreg[int(round(cy)), int(round(cx))] <= 2 else 'recent, outside')
            m = prom & (np.hypot(a[:, 0]-cy, a[:, 1]-cx)*px <= 2*r+0.1)       # the disc is centred on a member, within r of the centroid
            t = tot[c]; t['groups'] += 1; t['mu'] += mu1; t['members'] += int(nmem); t['prom'] += int(m.sum())
            if has: t['inp'] += int((m & inp).sum()); t['outp'] += int((m & ~inp).sum())
            else: t['nopaint_img'] += int(m.sum())
print('individually significant answers (S >= ln 12) on images with paint: in paint %d, outside %d (fraction in paint %.2f)' % (base['inp'], base['outp'], base['inp']/(base['inp']+base['outp'])))
for c, t in tot.items():
    print(f'{c:26s}: groups with answered members {t["groups"]:3d} | members {t["members"]:4d} | sum of mu (expected background among them) {t["mu"]:5.1f}'
          f' | promoted {t["prom"]:3d}: in paint {t["inp"]}, outside {t["outp"]}, on images without paint {t["nopaint_img"]}')
