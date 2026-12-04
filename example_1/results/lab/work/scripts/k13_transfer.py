# k13_transfer.py : K13, the transfer by fine detail and the statistic on one view (entry in work/STATE.md, 2026-11-22 "01:16"; nothing here is in
# the operator). Input: work/r2/k13d/<w>.pkl (k13_detail2.py), answers of the operator work/r2/out_X1d/<w>.pkl.
# z = (U1 - median)/(1.4826 MAD) over the independent discs of the image. Null tail G: pooled z of the discs of the 76 prior images that hold no paint.
# Transfer: for an answered region A of one view, the band |nipple distance - x_A| <= 20 mm of the other view of the same exam; if the band holds no
# answered region, its top disc is answered when NFA = n_band G(z_top) <= 0.5.
import pickle, numpy as np
WOMEN = ['w%02d' % i for i in range(1, 39)]; TOL, EPS = 20.0, 0.5
D = {w: pickle.load(open(f'work/r2/k13d/{w}.pkl', 'rb')) for w in WOMEN}; O = {w: pickle.load(open(f'work/r2/out_X1d/{w}.pkl', 'rb')) for w in WOMEN}
Zs = {}
for w in WOMEN:
    for im, v in D[w].items():
        u = v['discs'][:, 2]; med = np.median(u); Zs[(w, im)] = (u-med)/(1.4826*np.median(np.abs(u-med)))
null = np.sort(np.concatenate([Zs[(w, im)][D[w][im]['discs'][:, 4] == 0] for w in WOMEN for im in ('CC_prior', 'MLO_prior')])); N = len(null)
G = lambda z: (N-np.searchsorted(null, z, side='left')+1)/(N+1)
hasT = {w: any(D[w][im]['discs'][:, 5].any() for im in ('CC_recent', 'MLO_recent')) for w in WOMEN}
import os
hasT = {w: any((np.load(f'data/{w}/{im}_target.npz')['region_mask'] > 0).any() for im in ('CC_recent', 'MLO_recent')) for w in WOMEN}
print(f'null: {N} discs holding no paint on the 76 prior images; quantiles of z: 0.9 {np.quantile(null, .9):.2f}, 0.99 {np.quantile(null, .99):.2f}, 0.999 {np.quantile(null, .999):.2f}, max {null[-1]:.2f}')
print(f'women with target regions: {sum(hasT.values())}; without: {38-sum(hasT.values())}')


def dnip(v, y, x): return float(np.hypot((y-v['off'][0]+0.5)*v['px']-v['nip'][0], (x-v['off'][1]+0.5)*v['px']-v['nip'][1]))


print('\nA. one view: the top disc of an image, NFA1 = n_image G(z_top); and the best disc of each target region')
rows = {'prior': [], 'recent, woman without targets': [], 'recent, woman with targets': []}
for w in WOMEN:
    for im, v in D[w].items():
        z = Zs[(w, im)]; i = z.argmax(); d = v['discs'][i]
        k = 'prior' if 'prior' in im else ('recent, woman with targets' if hasT[w] else 'recent, woman without targets')
        rows[k].append((len(z)*G(z[i]), z[i], w, im, int(d[0]), int(d[1]), int(d[4]), int(d[5])))
for k, r in rows.items():
    nf = np.array([q[0] for q in r]); pa = np.array([q[6] for q in r]); tr = np.array([q[7] for q in r])
    print(f'  {k}: {len(r)} images; top disc with NFA1 <= 0.5: {(nf <= .5).sum()} (holding paint {((nf <= .5) & (pa > 0)).sum()}, in a target region {((nf <= .5) & (tr > 0)).sum()}); <= 0.05: {(nf <= .05).sum()} (paint {((nf <= .05) & (pa > 0)).sum()}, target region {((nf <= .05) & (tr > 0)).sum()})')
    for q in sorted(r)[:60]:
        if q[0] <= 0.5: print('      %s %-10s (%4d,%4d) z %.1f NFA1 %.3g %s%s' % (q[2], q[3], q[4], q[5], q[1], q[0], 'paint ' if q[6] else '', 'TARGET' if q[7] else ''))
print('\nB. the transfer between the views of one exam')
for ex, lab in (('prior', 'priors (every transfer off a target region; design material)'), ('recent', 'recent exams')):
    tot = {True: [0, 0, 0], False: [0, 0, 0]}
    for w in WOMEN:
        for a, b in ((f'CC_{ex}', f'MLO_{ex}'), (f'MLO_{ex}', f'CC_{ex}')):
            va, vb = D[w][a], D[w][b]; zb = Zs[(w, b)]; db = vb['discs']; ansb = [dnip(vb, q[0], q[1]) for q in O[w][b]['regs']]; done = []
            for q in O[w][a]['regs']:
                xa = dnip(va, q[0], q[1])
                if any(abs(t-xa) <= TOL for t in ansb): continue
                inb = np.abs(db[:, 3]-xa) <= TOL
                if not inb.any(): continue
                i = np.nonzero(inb)[0][zb[inb].argmax()]; nfa = inb.sum()*G(zb[i]); tot[hasT[w]][0] += 1
                if nfa <= EPS and i not in done:
                    done.append(i); tot[hasT[w]][1] += 1; tot[hasT[w]][2] += int(db[i, 5] > 0)
                print('   %s %-10s answer (%4d,%4d) at %5.1f mm -> %-10s band %3d discs, top (%4d,%4d) z %5.1f NFA %.3g %s %s%s' % (
                    w, a, q[0], q[1], xa, b, inb.sum(), db[i, 0], db[i, 1], zb[i], nfa, 'TRANSFER' if nfa <= EPS else '-', 'paint ' if db[i, 4] else '', 'TARGET' if db[i, 5] else ''))
    print(f'  {lab}: women with targets: {tot[True][0]} answers with an empty band on the other view, {tot[True][1]} transfers, {tot[True][2]} in a target region | women without: {tot[False][0]}, {tot[False][1]}, {tot[False][2]}')
