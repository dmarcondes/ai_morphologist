# k9_measure.py [grtag=b2] : K8/K9, measurement before any rule. The objects (answers, S >= ln 7) of the recent and of the prior image of the
# same view, in the nipple frame. Pairs (recent i, prior j) of the same woman against pairs with the prior of each other woman (chance).
#  1. distance d of the pair: N_same(<= d) and N_other(<= d) (mean over the 37 other women); matched component by difference (mixture estimator)
#  2. polar parts: |difference of nipple distance| and tangential displacement (rotation about the nipple)
#  3. per image pair: common displacement (rotation about the nipple, then shift) that matches most objects within RES mm, against the same
#     search on the priors of the other women; residuals of the matched pairs after the common displacement
#  4. area of matched bodies, recent / prior (forward) : spread of ln ratio
# -> stdout; work/r2/k9_pairs_<tag>.pkl (per woman and view: alpha, shift, matches, chance matches, matched index pairs)
import sys, math, pickle, numpy as np
sys.path.insert(0, 'work/scripts')
from objlib import *
tag = sys.argv[1] if len(sys.argv) > 1 else 'b2'; THR = math.log(7); DMAX = 30.0; RES = 2.0
O = {}
for w in WOMEN:
    L = load(tag, w, target=False)
    for im in IM:
        d = L[im]; a = d['S'] >= THR
        O[(w, im)] = dict(P=d['P'][a], A=d['A'][a], S=d['S'][a], yx=d['o'][a][:, :2], nb=d['nb'][a])


def dist(Pa, Pb): return np.hypot(Pa[:, None, 0]-Pb[None, :, 0], Pa[:, None, 1]-Pb[None, :, 1])


def polar(P): return np.hypot(P[:, 0], P[:, 1]), np.arctan2(P[:, 0], P[:, 1])


def collect(sel):
    """pairs of the same woman and of other women: arrays of (d, |dr|, |dt|) for pairs with d <= DMAX."""
    same = []; other = []
    for v in ('CC', 'MLO'):
        for w in WOMEN:
            R = O[(w, v+'_recent')]; ra = sel(R)
            if not ra.any(): continue
            Pr = R['P'][ra]; rr, tr = polar(Pr)
            for u in WOMEN:
                Q = O[(u, v+'_prior')]; qa = sel(Q)
                if not qa.any(): continue
                Pq = Q['P'][qa]; rq, tq = polar(Pq); D = dist(Pr, Pq); i, j = np.nonzero(D <= DMAX)
                dr = np.abs(rr[i]-rq[j]); dth = np.angle(np.exp(1j*(tr[i]-tq[j]))); dt = np.abs(dth)*0.5*(rr[i]+rq[j])
                (same if u == w else other).append(np.c_[D[i, j], dr, dt])
    return np.concatenate(same), np.concatenate(other)


def report(name, sel):
    s, o = collect(sel); k = len(WOMEN)-1
    print(f'\n{name}: pairs within {DMAX:.0f} mm: same woman {len(s)}, other women {len(o)/k:.1f} (mean over {k})')
    print('  d mm | same <= d | chance <= d | matched (difference) | share of the matched component')
    tot = len(s)-len(o)/k
    for d in (1, 2, 3, 4, 5, 7.5, 10, 15, 20, 30):
        a = (s[:, 0] <= d).sum(); b = (o[:, 0] <= d).sum()/k
        print('  %4.1f | %5d | %7.1f | %7.1f | %.2f' % (d, a, b, a-b, (a-b)/max(tot, 1)))
    for c, nm in ((1, '|difference of nipple distance|'), (2, 'tangential displacement')):
        print('  '+nm+': matched component <= x mm: ' + ', '.join('%g: %.2f' % (x, ((s[:, c] <= x).sum()-(o[:, c] <= x).sum()/k)/max(tot, 1)) for x in (1, 2, 3, 5, 7.5, 10, 15)))


report('all answers', lambda R: np.ones(len(R['A']), bool))
report('bodies of 0.3 mm2 or more', lambda R: R['A'] >= 0.3)
report('bodies of 1 mm2 or more', lambda R: R['A'] >= 1.0)


# 3. common displacement per image pair
def register(Pr, Pq, res=RES):
    """rotation alpha about the nipple (grid of 1 degree, |alpha| <= 20) and shift t (|t| <= 15 mm) under which the largest number of recent
    objects have a prior object within res (one-to-one, greedy by distance). Returns m, alpha, t, pairs (i, j, residual)."""
    best = (0, 0.0, np.zeros(2), [])
    if len(Pr) == 0 or len(Pq) == 0: return best
    from scipy import ndimage as ndi
    for al in np.deg2rad(np.arange(-20, 21, 1.0)):
        c, s = math.cos(al), math.sin(al); Q = np.c_[c*Pq[:, 0]+s*Pq[:, 1], -s*Pq[:, 0]+c*Pq[:, 1]]      # prior rotated by alpha in (y, depth)
        dy = Pr[:, None, 0]-Q[None, :, 0]; dx = Pr[:, None, 1]-Q[None, :, 1]; ok = (np.abs(dy) < 15) & (np.abs(dx) < 15)
        if not ok.any(): continue
        H = np.zeros((30, 30)); np.add.at(H, (np.floor(dy[ok]+15).astype(int), np.floor(dx[ok]+15).astype(int)), 1)   # votes of the pairs, 1 mm bins
        H = ndi.uniform_filter(H, 3, mode='constant')*9; k = np.unravel_index(np.argmax(H), H.shape)
        t = np.array([k[0]-14.5, k[1]-14.5]); m = int((np.hypot(dy-t[0], dx-t[1]) <= res).any(1).sum())
        if m > best[0] or (m == best[0] and m > 0 and abs(al) < abs(best[1])-1e-9): best = (m, al, t, None)
    m, al, t, _ = best
    if m == 0: return best
    c, s = math.cos(al), math.sin(al); Q = np.c_[c*Pq[:, 0]+s*Pq[:, 1], -s*Pq[:, 0]+c*Pq[:, 1]]
    D = np.hypot(Pr[:, None, 0]-Q[None, :, 0]-t[0], Pr[:, None, 1]-Q[None, :, 1]-t[1])
    # refine the shift on the matched pairs (median), then pair one-to-one by increasing residual
    i, j = np.nonzero(D <= res); t = t+np.median(np.c_[Pr[i, 0]-Q[j, 0]-t[0], Pr[i, 1]-Q[j, 1]-t[1]], 0)
    D = np.hypot(Pr[:, None, 0]-Q[None, :, 0]-t[0], Pr[:, None, 1]-Q[None, :, 1]-t[1])
    pr = []; ui = set(); uj = set()
    for f in np.argsort(D, axis=None):
        i, j = divmod(int(f), D.shape[1])
        if D[i, j] > res: break
        if i in ui or j in uj: continue
        ui.add(i); uj.add(j); pr.append((i, j, float(D[i, j])))
    return len(pr), al, t, pr


print(f'\ncommon displacement per image pair (rotation about the nipple + shift; matched = within {RES} mm one-to-one)')
print('  woman view | recent, prior answers | matched m | alpha deg | shift (y, depth) mm | chance m over other women: median, max | rank')
OUT = {}; res_all = []; ratio = []
for v in ('CC', 'MLO'):
    for w in WOMEN:
        R = O[(w, v+'_recent')]; Q = O[(w, v+'_prior')]
        m, al, t, pr = register(R['P'], Q['P'])
        ch = [register(R['P'], O[(u, v+'_prior')]['P'])[0] for u in WOMEN if u != w]
        OUT[(w, v)] = dict(m=m, alpha=al, t=t, pairs=pr, chance=ch)
        print('  %s %-3s | %3d, %3d | %3d | %5.1f | (%5.1f, %5.1f) | %d, %d | %d' % (w, v, len(R['P']), len(Q['P']), m, math.degrees(al), t[0], t[1], np.median(ch), max(ch), sum(c >= m for c in ch)), flush=True)
        if m > max(ch):
            for i, j, d in pr:
                res_all.append(d)
                if R['A'][i] > 0 and Q['A'][j] > 0: ratio.append((R['A'][i], Q['A'][j], int(w[1:]), v == 'MLO', R['yx'][i][0], R['yx'][i][1], Q['yx'][j][0], Q['yx'][j][1]))
pickle.dump(OUT, open(f'work/r2/k9_pairs_{tag}.pkl', 'wb'))
sig = [k for k in OUT if OUT[k]['m'] > max(OUT[k]['chance'])]
print('image pairs registered beyond every other woman: %d of %d' % (len(sig), len(OUT)))
res_all = np.array(res_all)
if len(res_all): print('residual of matched pairs in those: n %d, median %.2f, q75 %.2f, q90 %.2f, q95 %.2f mm' % (len(res_all), *np.quantile(res_all, [.5, .75, .9, .95])))
ratio = np.array(ratio)
if len(ratio):
    lr = np.log(ratio[:, 0]/ratio[:, 1])
    print('matched bodies (both with a body): n %d; ln(area recent / area prior): median %.3f, MAD*1.4826 %.3f, q05 %.2f, q25 %.2f, q75 %.2f, q95 %.2f' % (len(lr), np.median(lr), 1.4826*np.median(np.abs(lr-np.median(lr))), *np.quantile(lr, [.05, .25, .75, .95])))
    for lo, hi in ((0, 0.3), (0.3, 1), (1, 3), (3, 99)):
        s = (ratio[:, 1] >= lo) & (ratio[:, 1] < hi)
        if s.sum() > 2: print('   prior area %.1f-%.1f mm2: n %d, median %.3f, MAD*1.4826 %.3f, |ln ratio| q90 %.2f' % (lo, hi, s.sum(), np.median(lr[s]), 1.4826*np.median(np.abs(lr[s]-np.median(lr[s]))), np.quantile(np.abs(lr[s]), .9)))
    np.save(f'work/r2/k9_ratio_{tag}.npy', ratio)
