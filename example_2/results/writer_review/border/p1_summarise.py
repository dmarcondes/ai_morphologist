"""Tables of Part 1 from p1_counts.npz; writes p1_tables.md in this directory."""
import os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); D = np.load(os.path.join(HERE, 'p1_counts.npz'))
cnt, sA, sA2, exc, hth, mag, HB, THR, radii = (D[k] for k in ('cnt', 'sA', 'sA2', 'exc', 'hth', 'mag', 'HB', 'THR', 'radii'))
NF = cnt.shape[0]; FORMS = ['arc', 'reflect']; ZN = ['Z0 db<=1', 'Z1 (1,r/2]', 'Z2 (r/2,r]', 'Z3 (r,2r]', 'INT db>=2r+2']
TL = ['ln10+1', 'ln10+2', 'ln10+3', 'ln10+4', 'ln10+6']; QS = [0.99, 0.999, 0.9999]
rng = np.random.default_rng(7); BS = rng.integers(0, NF, size=(1000, NF))
def sd(q, fi, ki, zi, idx=slice(None)):
    n = cnt[idx, fi, ki, zi].sum(); m = sA[idx, q, fi, ki, zi].sum() / n; return np.sqrt(sA2[idx, q, fi, ki, zi].sum() / n - m * m)
# Th: thresholds from the pooled INT histogram; per-frame exceedance counts above them
THth = np.zeros((2, len(radii), len(QS))); EXth = np.zeros((NF, 2, len(radii), 5, len(QS)))
for fi in range(2):
    for ki in range(len(radii)):
        h = hth[:, fi, ki, 4].sum(0); c = np.cumsum(h) / h.sum()
        for qi, q in enumerate(QS):
            j = int(np.searchsorted(c, q)); THth[fi, ki, qi] = HB[j + 1]
            EXth[:, fi, ki, :, qi] = hth[:, fi, ki, :, j + 1:].sum(-1)
def table(name, E, tl, qa, extra=None):
    """E: per-frame exceedance counts (frames, form, k, zone, threshold)"""
    L = ['\n### %s\n' % name, '| form | r | zone | n bg px | %s' % ('sd(A)/sd_INT | ' if qa is not None else '') + ' | '.join('share>%s' % t for t in tl) + ' | ' + ' | '.join('ratio>%s' % t for t in tl) + ' |']
    L.append('|' + '---|' * (4 + (qa is not None) + 2 * len(tl)))
    for fi, fn in enumerate(FORMS):
        for ki, r in enumerate(radii):
            sh = E[:, fi, ki].sum(0) / cnt[:, fi, ki].sum(0)[:, None]
            for zi in range(5):
                n = cnt[:, fi, ki, zi].sum()
                if n == 0: L.append('| %s | %.2f | %s | 0 |%s' % (fn, r, ZN[zi], ' |' * (len(tl) * 2 + (qa is not None)))); continue
                s = '| %s | %.2f | %s | %d | ' % (fn, r, ZN[zi], n)
                if qa is not None: s += '%.3f | ' % (sd(qa, fi, ki, zi) / sd(qa, fi, ki, 4))
                s += ' | '.join('%.2e' % v for v in sh[zi]) + ' | ' + ' | '.join('%.2f' % (sh[zi, t] / sh[4, t]) if sh[4, t] > 0 else 'n/a' for t in range(len(tl))) + ' |'
                L.append(s)
    return L
def boot(E, ti_list, tl):
    L = ['\n| form | r | zone | ' + ' | '.join('ratio>%s (bootstrap se)' % tl[t] for t in ti_list) + ' |', '|---|---|---|' + '---|' * len(ti_list)]
    for fi, fn in enumerate(FORMS):
        for ki, r in enumerate(radii):
            for zi in (0, 1):
                if cnt[:, fi, ki, zi].sum() == 0: continue
                cells = []
                for t in ti_list:
                    def rat(idx):
                        a = E[idx, fi, ki, zi, t].sum(-1) / cnt[idx, fi, ki, zi].sum(-1); b = E[idx, fi, ki, 4, t].sum(-1) / cnt[idx, fi, ki, 4].sum(-1); return a / b
                    pt = rat(np.arange(NF)); bs = rat(BS); cells.append('%.2f (%.2f)' % (pt, bs.std()))
                L.append('| %s | %.2f | %s | %s |' % (fn, r, ZN[zi], ' | '.join(cells)))
    return L
L = ['Background pixels: more than 30 px outside every box. Pooled over %d frames (FRAMES[::3]). share = fraction of the zone\'s background pixels above the threshold; ratio = share / share in INT. sd(A) pooled over frames (around the pooled mean).' % NF]
L += table('V = tail_logp(A_vis) (visible rim statistic)', exc[:, 0], TL, 0)
L += ['\nBootstrap over frames (1000 resamples of the 73 frames), V:'] + boot(exc[:, 0], [1, 3], TL)
L += table('tail_logp(A_th) (thermal rim term)', exc[:, 1], TL, 1)
L += ['\nBootstrap over frames, tail_logp(A_th):'] + boot(exc[:, 1], [1, 3], TL)
L += ['\n### Th = tail_logp(contrast) + tail_logp(A_th) (full thermal statistic, unshifted)\n', 'Thresholds = pooled INT quantiles (bin 0.01): ' + '; '.join('%s r=%.2f: %s' % (fn, r, ', '.join('%.2f' % v for v in THth[fi, ki])) for fi, fn in enumerate(FORMS) for ki, r in enumerate(radii))]
L += table('Th', EXth, ['q%.4g' % q for q in QS], None)[1:]
L += ['\nBootstrap over frames, Th (thresholds held fixed):'] + boot(EXth, [1, 2], ['q%.4g' % q for q in QS])
L += ['\n### Weight-field magnitude at the centre pixel (mean over background pixels of the zone, relative to INT; independent of the border form)\n', '| r | zone | hypot(e1+l1, e2+l2) / INT | hypot(t1, t2) / INT |', '|---|---|---|---|']
for ki, r in enumerate(radii):
    for zi in range(5):
        n = cnt[:, 0, ki, zi].sum()
        if n == 0: continue
        mv = mag[:, 0, ki, zi].sum() / n / (mag[:, 0, ki, 4].sum() / cnt[:, 0, ki, 4].sum()); mt = mag[:, 1, ki, zi].sum() / n / (mag[:, 1, ki, 4].sum() / cnt[:, 0, ki, 4].sum())
        L.append('| %.2f | %s | %.3f | %.3f |' % (r, ZN[zi], mv, mt))
open(os.path.join(HERE, 'p1_tables.md'), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
