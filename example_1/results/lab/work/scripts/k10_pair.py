# k10_pair.py grtag w view y,x [y,x ...] [prior] [mm=16] : the place (y, x) of the recent image (or of the prior image, with the word
# 'prior') and the same place in the other exam under the registration of work/r2/k10_reg_<tag>.pkl (NFA <= 1; otherwise the nipple frames as
# they are). Left: the exam of the place; right: the other exam. Objects: answers (S >= ln 7) circles, green = an object (S >= -3) of the
# other exam within RES, red = none; lesser objects (S >= -3) yellow dots. Paint cyan, target regions magenta.
# -> work/r2/fig/k10_pair_<w>_<view>_<y>_<x>.png
import sys, math, pickle, numpy as np
sys.path.insert(0, 'work/scripts')
from objlib import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
tag, w, v = sys.argv[1:4]; places = [tuple(int(t) for t in a.split(',')) for a in sys.argv[4:] if ',' in a]
rev = 'prior' in sys.argv[4:]; mm = [float(a[3:]) for a in sys.argv[4:] if a.startswith('mm=')]; mm = mm[0] if mm else 16.0
REG = pickle.load(open(f'work/r2/k10_reg_{tag}.pkl', 'rb'))[(w, v)]; ok = REG['nfa'] <= 1.0
L = load(tag, w); R = L[v+'_recent']; Q = L[v+'_prior']
Pq = temporal.carry(Q['P'], REG) if ok else Q['P']                       # prior objects in the recent frame


def to_px(P, d):
    """nipple-frame mm of image d -> pixels of image d."""
    geo = d['geo']; nip, side = temporal.nipple(geo['d'] > 0, geo['q'])
    return (P*np.array([1.0, side])+nip)/d['px']+np.array(geo['off'], float)-0.5


def near(Pa, ra, Pb, rb, Sb):
    if len(Pb) == 0: return np.zeros(len(Pa), bool)
    Dm = np.hypot(Pa[:, None, 0]-Pb[None, :, 0], Pa[:, None, 1]-Pb[None, :, 1])-np.maximum(ra[:, None], rb[None, :])
    return ((Dm <= temporal.RES) & (Sb[None, :] >= -3)).any(1)


mr = near(R['P'], R['rad'], Pq, Q['rad'], Q['S']); mq = near(Pq, Q['rad'], R['P'], R['rad'], R['S'])
img = {k: np.load(f'data/{w}/{v}_{k}.npy') for k in ('recent', 'prior')}; tg = {k: np.load(f'data/{w}/{v}_{k}_target.npz') for k in ('recent', 'prior')}
for (y, x) in places:
    src, dst = (Q, R) if rev else (R, Q)
    p = temporal.points(src['geo'], src['px'], np.array([[y, x]], float))
    if ok: p = temporal.carry(p, REG) if rev else temporal._rot(p-REG['t'], -REG['alpha'])
    c2 = to_px(p, dst)[0]
    fig, ax = plt.subplots(1, 2, figsize=(14, 7))
    for a, (k, d, cy, cx, mt) in zip(ax, (('prior', Q, y, x, mq), ('recent', R, c2[0], c2[1], mr)) if rev else (('recent', R, y, x, mr), ('prior', Q, c2[0], c2[1], mq))):
        h = int(mm/2/d['px']); cy = int(round(cy)); cx = int(round(cx)); I = img[k]
        y0, y1, x0, x1 = max(cy-h, 0), min(cy+h, I.shape[0]), max(cx-h, 0), min(cx+h, I.shape[1])
        if y1 <= y0 or x1 <= x0: a.set_title(f'{k}: place outside the image'); continue
        c = I[y0:y1, x0:x1].astype(float); lo, hi = np.percentile(c, [1, 99.9]); a.imshow(c, cmap='gray', vmin=lo, vmax=hi, extent=(x0, x1, y1, y0))
        if tg[k]['mc_mask'][y0:y1, x0:x1].any(): a.contour(np.arange(x0, x1)+0.5, np.arange(y0, y1)+0.5, tg[k]['mc_mask'][y0:y1, x0:x1] > 0, [0.5], colors='c', linewidths=0.5)
        if tg[k]['region_mask'][y0:y1, x0:x1].any(): a.contour(np.arange(x0, x1)+0.5, np.arange(y0, y1)+0.5, tg[k]['region_mask'][y0:y1, x0:x1] > 0, [0.5], colors='m', linewidths=0.8)
        o = d['c']; s = (o[:, 0] >= y0) & (o[:, 0] < y1) & (o[:, 1] >= x0) & (o[:, 1] < x1) & (d['S'] >= -3)
        for i in np.nonzero(s)[0]:
            if d['S'][i] >= math.log(7):
                a.add_patch(plt.Circle((o[i, 1]+0.5, o[i, 0]+0.5), 9, fill=False, color='lime' if mt[i] else 'r', lw=0.8))
                a.text(o[i, 1]+11, o[i, 0], '%.0f%s' % (d['S'][i], ' %.1f' % d['A'][i] if d['A'][i] > 0 else ''), color='lime' if mt[i] else 'r', fontsize=6)
            else: a.plot(o[i, 1]+0.5, o[i, 0]+0.5, '.', color='y', ms=2)
        a.set_xlim(x0, x1); a.set_ylim(y1, y0); a.set_title(f'{w} {v}_{k} ({cy},{cx})  registration NFA {REG["nfa"]:.1e} alpha {math.degrees(REG["alpha"]):.0f}', fontsize=9)
    plt.tight_layout(); fn = f'work/r2/fig/k10_pair_{w}_{v}_{y}_{x}{"_prior" if rev else ""}.png'; plt.savefig(fn, dpi=70); plt.close(); print(fn)
