# Reviewer M: where does temporal.nipple put the nipple on each of the 152 images? flags estimates at the top/bottom border of the grid
import sys, pickle, numpy as np
sys.path.insert(0, '/tmp/reviewM/op')
from temporal import nipple
IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']
rows = []
for i in range(1, 39):
    w = f'w{i:02d}'; r = {}
    for im in IM:
        c = pickle.load(open(f'/tmp/reviewM/cache/{w}_{im}.pkl', 'rb')); geo = c['geo']; M = geo['d'] > 0; q = geo['q']
        nip, side = nipple(M, q)
        H = M.shape[0]*q; Wd = M.shape[1]*q
        ys, xs = np.nonzero(M); cy = (ys.mean()+0.5)*q; depth = (xs.max()-xs.min()+1)*q; height = (ys.max()-ys.min()+1)*q
        r[im] = (nip[0], nip[1], H, Wd, cy, depth, height, side)
    rows.append((w, r))
print('woman image | nipple y,x (mm) | grid H,W (mm) | nipple y - mask centroid y | mask depth, height | flag')
for w, r in rows:
    for im in IM:
        ny, nx, H, Wd, cy, depth, height, side = r[im]
        flag = ''
        if ny < 5 or ny > H-5: flag = 'NIPPLE AT TOP/BOTTOM BORDER'
        print(f'{w} {im:10s} | {ny:6.1f} {nx:6.1f} | {H:6.1f} {Wd:6.1f} | {ny-cy:7.1f} | {depth:6.1f} {height:6.1f} | {flag}')
print()
print('recent vs prior, same view: difference of (nipple y - mask centroid y) and of depth, mm')
for w, r in rows:
    for v in ('CC', 'MLO'):
        a = r[v+'_recent']; b = r[v+'_prior']
        d1 = (a[0]-a[4])-(b[0]-b[4]); d2 = a[5]-b[5]
        print(f'{w} {v:3s} d(nip-centroid) {d1:7.1f}  d(depth) {d2:7.1f} {"<<<" if abs(d1) > 30 or abs(d2) > 30 else ""}')
