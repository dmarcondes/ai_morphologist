# k1_ringw.py : the sharpness measured over 1, 2, 3, 4 adjacent rings (thicker rings: less noise, a blurred peak). For a few images: the null
# (tail above its own q90 over all chains: N, b, gmin) and the bodies on paint (strokes >= 0.3 mm, best chain per stroke): S_G = (G-g0)/b - ln N.
import sys, pickle, numpy as np
sys.path.insert(0, 'work/scripts')
from k1_lib import *
C = detect.C
def gstar(ch, m, w, amax):
    ra, rt, rl = ch.ra, ch.rt, ch.rl; best = 0.0
    for j in range(m-w):
        if ra[j+w] > amax: break
        g = (rt[j]-rt[j+w])*body.CROFTON*0.5*(rl[j]+rl[j+w])/(ra[j+w]-ra[j])
        if g > best: best = g
    return best
tot = {w: [] for w in (1, 2, 3, 4)}
for wn, im in [('w38', 'CC_recent'), ('w38', 'CC_prior'), ('w18', 'MLO_prior'), ('w23', 'MLO_recent'), ('w04', 'CC_prior'), ('w13', 'MLO_prior'), ('w27', 'MLO_prior'), ('w15', 'CC_prior')]:
    gr, geo = pickle.load(open(f'work/r2/gr_b1/{wn}.pkl', 'rb'))[im]; P = prep(wn, im); J = P['J']; oy, ox = P['off']; px = P['px']
    s = gr[:, C['W']] >= detect.TB; key = np.unique(np.c_[gr[s, C['sy']]-oy, gr[s, C['sx']]-ox].astype(int), axis=0)
    ch = Chain(J.shape); amax = int(np.pi*(2.5/px)**2); G = np.zeros((len(key), 4))
    for i, (y, x) in enumerate(key):
        n, m = ch.run(J, y, x)
        for w in (1, 2, 3, 4): G[i, w-1] = gstar(ch, m, w, amax)
    sl, dia, inreg, cen = strokes(wn, im); st = sl[np.clip(key[:, 0]+oy, 0, sl.shape[0]-1), np.clip(key[:, 1]+ox, 0, sl.shape[1]-1)]
    print(wn, im, 'chains', len(key), 'strokes >= 0.3 mm', int((dia >= 0.3).sum()))
    for w in (1, 2, 3, 4):
        g = G[:, w-1]; g0 = np.quantile(g, 0.9); e = g[g >= g0]-g0; N = len(e); b = max(np.median(e)/np.log(2), 0.05); gmin = g0+b*np.log(N)
        SG = (g-g0)/b-np.log(N); on = []
        for k in np.nonzero(dia >= 0.3)[0]:
            m_ = st == k+1; on.append(SG[m_].max() if m_.any() else -99)
        on = np.array(on); tot[w].append(on)
        print('   rings %d: g0 %.2f b %.2f gmin %.2f | chains with S_G >= 0: %d (on paint %d, away %d) | strokes >= 0.3 mm with a body: %d of %d; S_G of strokes q25 %.1f q50 %.1f q75 %.1f' % (
            w, g0, b, gmin, (SG >= 0).sum(), ((SG >= 0) & (st > 0)).sum(), ((SG >= 0) & (st == 0)).sum(), (on >= 0).sum(), len(on), *(np.quantile(on[on > -99], [.25, .5, .75]) if (on > -99).any() else (0, 0, 0))))
for w in (1, 2, 3, 4):
    on = np.concatenate(tot[w]); print('all: rings %d strokes with a body %d of %d' % (w, (on >= 0).sum(), len(on)))
