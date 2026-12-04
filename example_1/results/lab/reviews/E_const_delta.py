# E_const_delta.py (evidence referee): robustness of the size-class shift delta = ln OR_MH / slope (report 2.7, octpaint.py).
# Independent re-implementation. Particles: alive, raw S >= -3 (work/gr7_SA_Ksig.pkl = particles(o,'res','sig') before evidence(),
# checked by E_const_provenance.py), d_skin >= 6 mm; in paint = taxicab distance to mc_mask <= dil px (binary_dilation with the
# default cross, iterations=dil, is exactly this). Writes /tmp/reviewE/constants/delta_table.npz and prints the results.
import sys, pickle, numpy as np
from scipy import ndimage as ndi
LAB = '/lab'; OUT = '/tmp/reviewE/constants'
IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']; W = [f'w{i:02d}' for i in range(1, 39)]
DSKIN = 8   # column of d_skin in the grain table (detect.COLS)
import os
if not os.path.exists(f'{OUT}/delta_table.npz'):
    SA = pickle.load(open(f'{LAB}/work/gr7_SA_Ksig.pkl', 'rb'))
    rows = []
    for iw, w in enumerate(W):
        for ii, im in enumerate(IM):
            o = np.load(f'{LAB}/work/gr7/{w}_{im}.npz')['o']; S, al = SA[(w, im)]
            g = al & (S >= -3) & (o[:, DSKIN] >= 6.0); o = o[g]; S = S[g]
            mk = np.load(f'{LAB}/data/{w}/{im}_target.npz')['mc_mask'] > 0
            y = np.clip(np.round(o[:, 0]).astype(int), 0, mk.shape[0]-1); x = np.clip(np.round(o[:, 1]).astype(int), 0, mk.shape[1]-1)
            if mk.any(): dist = ndi.distance_transform_cdt(~mk, metric='taxicab')[y, x]
            else: dist = np.full(len(o), 10**6)
            rows.append(np.c_[np.full(len(o), iw), np.full(len(o), ii), S, o[:, 2], dist, np.full(len(o), mk.any())])
    T = np.concatenate(rows); np.savez(f'{OUT}/delta_table.npz', T=T)
T = np.load(f'{OUT}/delta_table.npz')['T']
WI, II, S, OCT, DIST, HASP = T.T; CO = OCT >= 2

B0 = [-3, -1.5, 0, 1.5, 2.48, 4, 6, 9, 99]


def counts(sel, dil, B):
    inp = DIST <= dil; b = np.digitize(S, B)-1; c = np.zeros((2, len(B)-1, 2))
    np.add.at(c, (CO[sel].astype(int), b[sel], inp[sel].astype(int)), 1); return c


def delta_mh(c, B, cut):
    nb = int(np.searchsorted(B, cut))   # bands entirely below cut (B[nb] == cut)
    a = c[0, :nb, 1]; b = c[0, :nb, 0]; cc = c[1, :nb, 1]; d = c[1, :nb, 0]; n = a+b+cc+d
    OR = (a*d/n).sum()/max((b*cc/n).sum(), 1e-9)
    x = np.array([(B[j]+B[j+1])/2 for j in range(nb)]); am = np.maximum(a, 0.5); y = np.log(am/b); wt = 1/(1/am+1/b)
    xm = (wt*x).sum()/wt.sum(); ym = (wt*y).sum()/wt.sum(); sl = (wt*(x-xm)*(y-ym)).sum()/(wt*(x-xm)**2).sum()
    return OR, sl, np.log(OR)/sl


import statsmodels.api as sm


def delta_logit(sel, dil, cut, inter=False, fine_slope=False):
    s = sel & (S < cut); yv = (DIST[s] <= dil).astype(float); X = np.c_[np.ones(s.sum()), S[s], CO[s].astype(float)]
    if inter: X = np.c_[X, S[s]*CO[s]]
    r = sm.GLM(yv, X, family=sm.families.Binomial()).fit()
    if fine_slope:   # slope from the fine class only, coarse offset at the fine slope: the analogue of MH (OR) + WLS (fine slope)
        f = s & ~CO; rf = sm.GLM((DIST[f] <= dil).astype(float), np.c_[np.ones(f.sum()), S[f]], family=sm.families.Binomial()).fit()
        return r.params, -r.params[2]/rf.params[1]
    return r.params, (-r.params[2]/r.params[1] if not inter else np.nan)


ALL = np.ones(len(S), bool); P122 = HASP > 0
print('particles', len(S), '| fine', (~CO).sum(), 'coarse', CO.sum(), '| on the 122 painted images', P122.sum())
c = counts(ALL, 4, B0)
print('table check (dil 4, all 152 images): fine in/all per band', [f'{int(c[0, j, 1])}/{int(c[0, j].sum())}' for j in range(8)])
print('                                       coarse in/all     ', [f'{int(c[1, j, 1])}/{int(c[1, j].sum())}' for j in range(8)])
print('base (dil 4, S<6, report bands, all 152 images): OR %.2f slope %.3f delta %.2f' % delta_mh(c, B0, 6))
print('same on the 122 painted images only (as the report text says): OR %.2f slope %.3f delta %.2f' % delta_mh(counts(P122, 4, B0), B0, 6))
print('\n(1) S cutoff (report bands; bands below the cutoff)')
for cut in (1.5, 4, 6, 9, 99):
    print(f'   S < {cut:4}: OR %.2f slope %.3f delta %.2f' % delta_mh(c, B0, cut))
print('(2) band edges (dil 4, S < 6)')
for nm, B in (('report', B0), ('step 1.5 from -3', [-3, -1.5, 0, 1.5, 3, 4.5, 6, 9, 99]), ('step 1', list(np.arange(-3, 6.01, 1))+[9, 99]),
              ('step 3', [-3, 0, 3, 6, 9, 99]), ('shifted 0.75', [-3, -2.25, -0.75, 0.75, 2.25, 3.75, 6, 9, 99]),
              ('ln12 edge at 2.48 only', [-3, 0, 2.48, 6, 9, 99])):
    print(f'   {nm:24s}: OR %.2f slope %.3f delta %.2f' % delta_mh(counts(ALL, 4, B), B, 6))
print('(3) paint dilation (report bands, S < 6)')
for dil in (0, 2, 4, 6, 8):
    print(f'   {dil} px: OR %.2f slope %.3f delta %.2f' % delta_mh(counts(ALL, dil, B0), B0, 6))
print('(4) logistic regression in_paint ~ 1 + S + coarse on particles with S < cut (all particles, fine and coarse; common slope)')
for dil in (2, 4, 6):
    for cut in (4, 6, 9):
        p, d = delta_logit(ALL, dil, cut); pf, df = delta_logit(ALL, dil, cut, fine_slope=True); pi_, _ = delta_logit(ALL, dil, cut, inter=True)
        print(f'   dil {dil} S<{cut}: beta_S {p[1]:.3f} beta_coarse {p[2]:.3f} -> delta {d:.2f} | fine-only slope -> delta {df:.2f}'
              f' | with interaction: slope fine {pi_[1]:.3f}, coarse {pi_[1]+pi_[3]:.3f}')
p, d = delta_logit(ALL, 4, 99); print(f'   dil 4, all S: delta {d:.2f}')
# bootstrap over women
rng = np.random.default_rng(1); NB = 2000
cw = np.zeros((38, 2, 8, 2))
inp = DIST <= 4; b = np.digitize(S, B0)-1
np.add.at(cw, (WI.astype(int), CO.astype(int), b, inp.astype(int)), 1)
bs = []; bl = []
idx_w = [np.nonzero(WI == i)[0] for i in range(38)]
for r in range(NB):
    ws = rng.integers(0, 38, 38); bs.append(delta_mh(cw[ws].sum(0), B0, 6)[2])
    if r < 400:
        ii = np.concatenate([idx_w[i] for i in ws]); s = ii[S[ii] < 6]
        yv = (DIST[s] <= 4).astype(float); X = np.c_[np.ones(len(s)), S[s], CO[s].astype(float)]
        try: pp = sm.GLM(yv, X, family=sm.families.Binomial()).fit().params; bl.append(-pp[2]/pp[1])
        except Exception: pass
bs = np.array(bs); bl = np.array(bl)
print('\n(5) bootstrap over women (resample 38 women with replacement), dil 4, S < 6, report bands:')
print(f'   MH+WLS: {NB} replicates, median {np.median(bs):.2f}, 90 %% interval [{np.percentile(bs, 5):.2f}, {np.percentile(bs, 95):.2f}], '
      f'sd {bs.std():.2f}, non-finite {np.sum(~np.isfinite(bs))}')
print(f'   logistic (common slope): {len(bl)} replicates, median {np.median(bl):.2f}, 90 %% interval [{np.percentile(bl, 5):.2f}, {np.percentile(bl, 95):.2f}]')
# coarse particles in paint with S<6, per woman
cp = cw[:, 1, :6, 1].sum(1); print('   coarse in-paint particles with S<6 per woman (non-zero):', {W[i]: int(cp[i]) for i in np.nonzero(cp)[0]})
