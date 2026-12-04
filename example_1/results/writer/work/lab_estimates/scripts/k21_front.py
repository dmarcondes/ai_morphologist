# k21_front.py [grtag=b3] : K6 / K21, the tail of the grain contrasts T_L per cell (octave, length), measured on the grain tables.
#  A. cells with fewer than 30 grains above T0 (the switch of round 1), by octave. B. plateau of b against T0 (exponential tail <=> b constant;
#  then S does not depend on T0). C. spread of b between images per cell on the priors: tau (sampling part 1.44^2/N removed) -> shrinkage weights.
#  D. pooled SHAPE of the tail, normalised excess x = (T - T0)/b, on tissue grains (images without paint; priors away from paint):
#  survival against exp(-x). E. calibration of the object score on images without paint: objects with S >= s per image against 7 exp(-s).
#  -> stdout; work/r2/k6_prior_b.json : per cell (octave, length) the median b over the priors and tau (for particles.B_PRIOR).
import sys, json, pickle, numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, '/lab_writer/writer/work/lab_estimates/scripts')
from objlib import *
tag = sys.argv[1] if len(sys.argv) > 1 else 'b3'
TL = particles.TL; T0S = (3.0, 3.5, 4.0, 4.5, 5.0, 6.0)
rows = []      # (w, im, oct, L index, T0 index, N, b)
exc = {(k, j): [] for k in range(4) for j in range(3)}; excp = {(k, j): [] for k in range(4) for j in range(3)}
cal = []       # per image without paint: object scores
calp = []
for w in WOMEN:
    G = pickle.load(open(f'/lab_writer/lab/work/r2/gr_{tag}/{w}.pkl', 'rb'))
    for im in IM:
        gr, geo = G[im]; mm = np.load(f'/lab_writer/data/{w}/{im}_target.npz')['mc_mask'] > 0; has = mm.any()
        yy = np.clip(np.round(gr[:, 0]).astype(int), 0, mm.shape[0]-1); xx = np.clip(np.round(gr[:, 1]).astype(int), 0, mm.shape[1]-1)
        near = ndi.binary_dilation(mm, iterations=8)[yy, xx] if has else np.zeros(len(gr), bool)
        for k in range(4):
            ok = gr[:, C['oct']] == k
            for j, L in enumerate(TL):
                v = gr[ok, C[L]]
                for t, t0 in enumerate(T0S):
                    e = v[v >= t0]-t0; rows.append((int(w[1:]), IM.index(im), k, j, t, len(e), np.median(e)/np.log(2) if len(e) else np.nan))
                e = v[v >= 4.0]-4.0
                if len(e) >= 30:
                    b = max(np.median(e)/np.log(2), 0.25); x = (v[(v >= 4.0) & ~near[ok]]-4.0)/b
                    if not has: exc[(k, j)].append(x)
                    elif 'prior' in im: excp[(k, j)].append(x)
        o, S, ib = particles.objects(gr, geo)
        if not has: cal.append(S)
        else:
            yy = np.clip(np.round(o[:, 0]).astype(int), 0, mm.shape[0]-1); xx = np.clip(np.round(o[:, 1]).astype(int), 0, mm.shape[1]-1)
            calp.append((im, S[~ndi.binary_dilation(mm, iterations=8)[yy, xx]]))
T = np.array(rows, float); W_, IMI, K, J, TI, N, Bv = T.T
pri = IMI >= 2; t4 = TI == 2
print('A. image-cells (152 images x 3 lengths per octave) with fewer than 30 grains above T0 = 4 (the switch of round 1 took b from the finer octave there)')
for k in range(4):
    s = t4 & (K == k); print('  octave %d: %3d of %d cells; N above T0: median %5.0f, q05 %4.0f, min %3.0f' % (k, (N[s] < 30).sum(), s.sum(), np.median(N[s]), np.quantile(N[s], .05), N[s].min()))
print('   (in round 2 only octaves 0-1 give scores: the coarse objects are bodies)')
print('\nB. plateau: median over images of b(T0)/b(4), cells with N >= 30 at both thresholds (exponential tail: 1 everywhere)')
print('  cell (octave, length) | T0 = ' + ' | '.join('%.1f' % t for t in T0S))
for k in range(2):
    for j in range(3):
        out = []
        for t in range(len(T0S)):
            a = (K == k) & (J == j) & (TI == t); b = (K == k) & (J == j) & t4
            ok = (N[a] >= 30) & (N[b] >= 30); out.append('%.3f (n %d)' % (np.median(Bv[a][ok]/Bv[b][ok]), ok.sum()))
        print('  (%d, %s) | ' % (k, TL[j]) + ' | '.join(out))
print('\nC. b per cell over the 76 prior images (N >= 30): median, spread of ln b (1.4826 MAD), sampling part sqrt(mean 1.44^2/N), tau; weight of the image\'s own b at N = 10, 30, 100, 300')
prior = {}
for k in range(4):
    for j in range(3):
        s = t4 & pri & (K == k) & (J == j) & (N >= 30)
        if s.sum() < 10: print('  (%d, %s): %d images only' % (k, TL[j], s.sum())); continue
        lb = np.log(Bv[s]); sd = 1.4826*np.median(np.abs(lb-np.median(lb))); samp = np.sqrt(np.mean(1.44**2/N[s])); tau = np.sqrt(max(sd*sd-samp*samp, 0.0))
        prior[f'{k},{j}'] = (float(np.exp(np.median(lb))), float(tau))
        print('  (%d, %s): b median %.3f | sd ln b %.3f | sampling %.3f | tau %.3f | weights %s (n %d)' % (k, TL[j], np.exp(np.median(lb)), sd, samp, tau, ' '.join('%.2f' % (tau*tau/(tau*tau+1.44**2/n)) for n in (10, 30, 100, 300)), s.sum()))
json.dump(prior, open(f'/lab_writer/writer/work/lab_estimates/k6_prior_b_{tag}.json', 'w'))
print('  is the model "ln b of an image ~ Normal(ln b0, tau^2 + 1.44^2/N)" right? standardised residuals z of ALL 152 images, cells of octaves 0-1:')
for grp, nm in ((pri, 'priors'), (~pri, 'recent')):
    z = []
    for k in range(2):
        for j in range(3):
            s = t4 & grp & (K == k) & (J == j); b0, tau = prior[f'{k},{j}']; z.append((np.log(Bv[s])-np.log(b0))/np.sqrt(tau*tau+1.44**2/N[s]))
    z = np.concatenate(z); print('    %s: n %d | sd %.2f | share |z| > 2: %.3f (normal 0.046) | > 3: %.3f (0.003) | > 4: %.3f | max |z| %.1f' % (nm, len(z), z.std(), (np.abs(z) > 2).mean(), (np.abs(z) > 3).mean(), (np.abs(z) > 4).mean(), np.abs(z).max()))
print('\nD. pooled shape of the tail on tissue grains: share of the grains above T0 with normalised excess x >= value, against exp(-x)')
xs = (1, 2, 3, 4, 5, 6, 8, 10)
print('  cell | n | ' + ' | '.join('x>=%d' % x for x in xs) + '   (first line: the images without any paint; second: priors, grains >= 8 px from paint)')
print('  exponential | - | ' + ' | '.join('%.4f' % np.exp(-x) for x in xs))
for k in range(2):
    for j in range(3):
        for d in (exc, excp):
            x = np.concatenate(d[(k, j)]) if d[(k, j)] else np.zeros(0)
            print('  (%d, %s) | %6d | ' % (k, TL[j], len(x)) + ' | '.join('%.4f' % (x >= v).mean() for v in xs))
print('\nE. calibration of the object score (S = max over the 7 families of -ln NFA): objects with S >= s per image, against the bound 7 exp(-s)')
print('  s | bound | %d images without paint | priors with paint, objects >= 8 px from paint (%d images) | recent likewise' % (len(cal), sum(1 for im, _ in calp if 'prior' in im)))
for s in (-3, -1.5, 0, 1, np.log(7), 3, 4, 6, 8):
    a = np.mean([(c >= s).sum() for c in cal]); b = np.mean([(c >= s).sum() for im, c in calp if 'prior' in im]); r = np.mean([(c >= s).sum() for im, c in calp if 'recent' in im])
    print('  %5.2f | %7.2f | %6.2f | %6.2f | %6.2f' % (s, 7*np.exp(-s), a, b, r))
