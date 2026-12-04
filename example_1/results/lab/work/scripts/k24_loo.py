# k24_loo.py [grtag=x1] : K24 (ii) and K22 for the two estimated tables of the front end, B_PRIOR (b0, tau per cell; estimator of k21_front.py C)
# and G_SHAPE (pooled tail shape per cell; estimator of k21_shape.py), both fitted on the 76 prior images.
#  A. check: the estimators here reproduce work/r2/k6_prior_b_<tag>.json and work/r2/k21_G_<tag>.json on all 38 women.
#  B. leave one woman out: tables estimated without her two priors -> work/r2/k6_prior_b_loo/<w>.json, work/r2/k21_G_loo/<w>.json
#     (written into a copy of the operator by r2_tables.py loo/<w>; run on her by k24_loo.sh). Range of each entry over the 38 fits.
#  C. bootstrap over women (1000 resamples of the 38 women, their two priors together): 90 % intervals of b0, tau and of ln G at x = 5, 10
#     (for ln G the scale b of each image is kept at its full-sample value).
import sys, os, json, pickle, numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, 'work/scripts')
from objlib import *
tag = sys.argv[1] if len(sys.argv) > 1 else 'x1'; TL = particles.TL; T0 = particles.T0; STEP = 0.5; NMIN = 20
CELLS = [(k, j) for k in range(4) for j in range(3)]; FINE = [(k, j) for k in range(2) for j in range(3)]
NB = {}; EX = {}                     # (w, im, cell) -> (N, raw b) ; (w, im, cell) -> tissue excesses T - T0
for w in WOMEN:
    G = pickle.load(open(f'work/r2/gr_{tag}/{w}.pkl', 'rb'))
    for im in IM[2:]:
        gr, geo = G[im]; mm = np.load(f'data/{w}/{im}_target.npz')['mc_mask'] > 0
        yy = np.clip(np.round(gr[:, 0]).astype(int), 0, mm.shape[0]-1); xx = np.clip(np.round(gr[:, 1]).astype(int), 0, mm.shape[1]-1)
        tissue = ~(ndi.binary_dilation(mm, iterations=8)[yy, xx] if mm.any() else np.zeros(len(gr), bool)) & (gr[:, C['body']] == 0)
        for (k, j) in CELLS:
            ok = gr[:, C['oct']] == k; v = gr[ok, C[TL[j]]]; e = v[v >= T0]-T0
            NB[(w, im, (k, j))] = (len(e), max(np.median(e)/np.log(2), 0.25) if len(e) else np.nan)
            if k < 2: EX[(w, im, (k, j))] = (v[tissue[ok] & (v >= T0)]-T0).astype(np.float64)


def prior_of(women):
    P = {}
    for c in CELLS:
        v = np.array([NB[(w, im, c)] for w in women for im in IM[2:]], float); s = v[:, 0] >= 30
        if s.sum() < 10: continue
        lb = np.log(v[s, 1]); sd = 1.4826*np.median(np.abs(lb-np.median(lb))); samp = np.sqrt(np.mean(1.44**2/v[s, 0]))
        P[c] = (float(np.exp(np.median(lb))), float(np.sqrt(max(sd*sd-samp*samp, 0.0))))
    return P


def shrunk(w, im, c, P):
    N, b = NB[(w, im, c)]; b0, tau = P[c]
    if N == 0: return b0
    wt = tau*tau/(tau*tau+1.44**2/N); return float(np.exp(wt*np.log(b)+(1-wt)*np.log(b0)))


def shape_of(women, P):
    out = {}
    for c in FINE:
        x = np.sort(np.concatenate([EX[(w, im, c)]/shrunk(w, im, c, P) for w in women for im in IM[2:]])); n = len(x)
        xmax = STEP*np.floor(x[-NMIN]/STEP); grid = np.arange(0, xmax+STEP/2, STEP)
        out[c] = [round(float(v), 4) for v in np.log((n-np.searchsorted(x, grid, side='left'))/n)]
    return out


def lnG(g, x):                       # ln G at x from a table (continued with the slope over its last two units, as particles.ln_tail)
    i = x/STEP
    if i <= len(g)-1: return float(np.interp(i, np.arange(len(g)), g))
    return g[-1]+(g[-1]-g[-5])/2*(x-STEP*(len(g)-1))


P = prior_of(WOMEN); S = shape_of(WOMEN, P)
P0 = json.load(open(f'work/r2/k6_prior_b_{tag}.json')); S0 = json.load(open(f'work/r2/k21_G_{tag}.json'))
dp = max(abs(P[c][i]-P0['%d,%d' % c][i]) for c in P for i in (0, 1)); ds = max(abs(a-b) for c in S for a, b in zip(S[c], S0['%d,%d' % c]))
print(f'A. check against the tables of the operator (cache {tag}): max |d b0, tau| = {dp:.2e}; max |d ln G| = {ds:.2e}; table lengths equal: {all(len(S[c]) == len(S0["%d,%d" % c]) for c in S)}')
os.makedirs('work/r2/k6_prior_b_loo', exist_ok=True); os.makedirs('work/r2/k21_G_loo', exist_ok=True)
LP = {}; LS = {}
for w in WOMEN:
    rest = [v for v in WOMEN if v != w]; LP[w] = prior_of(rest); LS[w] = shape_of(rest, LP[w])
    full = {c: LP[w].get(c, P[c]) for c in P}
    json.dump({'%d,%d' % c: full[c] for c in full}, open(f'work/r2/k6_prior_b_loo/{w}.json', 'w')); json.dump({'%d,%d' % c: LS[w][c] for c in LS[w]}, open(f'work/r2/k21_G_loo/{w}.json', 'w'))
rng = np.random.default_rng(0); BP = []; BS = []
bfix = {(w, im, c): shrunk(w, im, c, P) for w in WOMEN for im in IM[2:] for c in FINE}
for r in range(1000):
    ws = [WOMEN[i] for i in rng.integers(0, 38, 38)]; BP.append(prior_of(ws)); row = {}
    for c in FINE:
        x = np.concatenate([EX[(w, im, c)]/bfix[(w, im, c)] for w in ws for im in IM[2:]]); row[c] = [np.log(max((x >= v).mean(), 1e-12)) for v in (5.0, 10.0)]
    BS.append(row)
print('\nB/C. per cell (octave, length): value | range over the 38 leave-one-woman-out fits | 90 % bootstrap interval over women')
for c in FINE:
    print('  (%d, %s)' % (c[0], TL[c[1]]))
    for i, nm in ((0, 'b0 '), (1, 'tau')):
        lo = [LP[w][c][i] for w in WOMEN]; bo = np.quantile([b[c][i] for b in BP], (.05, .95))
        print('     %s %.3f | %.3f - %.3f | %.3f - %.3f' % (nm, P[c][i], min(lo), max(lo), *bo))
    for i, x in enumerate((5.0, 10.0)):
        lo = [lnG(LS[w][c], x) for w in WOMEN]; bo = np.quantile([b[c][i] for b in BS], (.05, .95))
        print('     ln G(%2d) %.2f | %.2f - %.2f | %.2f - %.2f   (exponential: %.0f)' % (x, lnG(S[c], x), min(lo), max(lo), *bo, -x))
