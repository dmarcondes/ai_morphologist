"""Referee M2, recolour decomposition: tables from /tmp/revM2/recolour/<variant>.pkl -> stdout (markdown)."""
import os, pickle, numpy as np
OUT = '/tmp/revM2/recolour'
SESS = ['morning', 'noon', 'afternoon']
def sess(f): n = int(f[1:]); return 'morning' if n <= 75 else ('noon' if n <= 158 else 'afternoon')
NAMES = dict(dev='unmodified', A='A: lab transform (round + clip, uint8)', B='B: float64, no round, no clip',
             C='C: rounded, not clipped', D='D: clipped, not rounded', Eperm='E1: permutation only (round+clip)',
             Econ='E2: contrast x0.9 about mean only (round+clip)', Eshift='E3: mean shift only (round+clip)',
             F='F: identity + U[-0.5,0.5] noise, rounded (seeded)')
R = {v: pickle.load(open('%s/%s.pkl' % (OUT, v), 'rb')) for v in NAMES if os.path.exists('%s/%s.pkl' % (OUT, v))}
base = R['dev']; fids = sorted(R['A']) if 'A' in R else sorted(base)
R = {v: {f: r[f] for f in fids} for v, r in R.items()}; base = R['dev']
print('Frames: %d (%s ... %s)\n' % (len(fids), fids[0], fids[-1]))
def tri(res, fs=None):
    return np.sum([res[f]['counts'] for f in (fs or sorted(res))], 0)
print('## Triples (AP missed / AT missed / false answers), 217 frames\n')
print('| variant | overall | total | change vs unmodified | morning | noon | afternoon | frames with answers changed |')
print('|---|---|---|---|---|---|---|---|')
t0 = tri(base)
for v, res in R.items():
    t = tri(res); by = [tri(res, [f for f in fids if sess(f) == s]) for s in SESS]
    ch = sum(1 for f in fids if not (len(res[f]['out'][res[f]['out'][:, 2] >= 0]) == len(base[f]['out'][base[f]['out'][:, 2] >= 0]) and
                                     np.allclose(np.sort(res[f]['out'][res[f]['out'][:, 2] >= 0][:, :2], 0), np.sort(base[f]['out'][base[f]['out'][:, 2] >= 0][:, :2], 0), atol=1.0)))
    print('| %s | %d / %d / %d | %d | %+d / %+d / %+d (%+d) | %s | %d |' % (NAMES[v], *t, t.sum(), *(t - t0), (t - t0).sum(),
          ' | '.join('%d / %d / %d' % tuple(b) for b in by), ch))

import csv
LAB = {r['fid']: (int(r['ap_miss']), int(r['at_miss']), int(r['fa'])) for r in csv.DictReader(open('/lab/work/r2/runs/final_r2/vis_green_frames.tsv'), delimiter='\t')}
LABDEV = {r['fid']: (int(r['ap_miss']), int(r['at_miss']), int(r['fa'])) for r in csv.DictReader(open('/lab/work/r2/runs/final_r2/dev_frames.tsv'), delimiter='\t')}
if 'A' in R: print('\nA vs the lab per-frame vis_green results on these frames: identical triples on %d of %d frames; lab triple on the subset %s; lab dev on the subset %s' % (sum(tuple(R['A'][f]['counts']) == LAB[f] for f in fids), len(fids), tuple(np.sum([LAB[f] for f in fids], 0)), tuple(np.sum([LABDEV[f] for f in fids], 0))))
for v in ['A', 'D']:
    if v not in R: continue
    res = R[v]
    cl = np.array([res[f]['clip']['lo'] + res[f]['clip']['hi'] for f in fids])        # share clipped per channel
    clany = cl.max(1)
    dFA = np.array([res[f]['counts'][2] - base[f]['counts'][2] for f in fids])
    dM = np.array([res[f]['counts'][0] + res[f]['counts'][1] - base[f]['counts'][0] - base[f]['counts'][1] for f in fids])
    print('\n## %s: share of pixels clipped (per channel, R\'/G\'/B\' of the transformed image) and the change per frame\n' % NAMES[v])
    print('Mean clipped share per channel over frames: R %.4f  G %.4f  B %.4f; low side (<0) / high side (>255) G: %.4f / %.4f, B: %.4f / %.4f, R: %.4f / %.4f' % (
        *cl.mean(0), np.mean([res[f]['clip']['lo'][1] for f in fids]), np.mean([res[f]['clip']['hi'][1] for f in fids]),
        np.mean([res[f]['clip']['lo'][2] for f in fids]), np.mean([res[f]['clip']['hi'][2] for f in fids]),
        np.mean([res[f]['clip']['lo'][0] for f in fids]), np.mean([res[f]['clip']['hi'][0] for f in fids])))
    q = np.quantile(clany, [1 / 3, 2 / 3]); terc = np.digitize(clany, q)
    print('\nTerciles of the max-over-channels clipped share:\n')
    print('| tercile | clipped share range | frames | mean share R/G/B | sum dFA | sum d(misses) | frames FA up / down |')
    print('|---|---|---|---|---|---|---|')
    for k in range(3):
        m = terc == k
        print('| %d | %.4f - %.4f | %d | %.4f / %.4f / %.4f | %+d | %+d | %d / %d |' % (k + 1, clany[m].min(), clany[m].max(), m.sum(), *cl[m].mean(0),
              dFA[m].sum(), dM[m].sum(), (dFA[m] > 0).sum(), (dFA[m] < 0).sum()))
    print('\nBy session:\n')
    print('| session | frames | mean max-clipped share | median | sum dFA | sum d(misses) | corr(share, dFA) |')
    print('|---|---|---|---|---|---|---|')
    for s in SESS:
        m = np.array([sess(f) == s for f in fids])
        print('| %s | %d | %.4f | %.4f | %+d | %+d | %.2f |' % (s, m.sum(), clany[m].mean(), np.median(clany[m]), dFA[m].sum(), dM[m].sum(),
              np.corrcoef(clany[m], dFA[m])[0, 1] if clany[m].std() > 0 else np.nan))
    from scipy.stats import spearmanr
    print('\nSpearman(clipped share, dFA) over all frames: %.2f; (clipped share, d misses): %.2f; frames with zero clipping: %d (sum dFA %+d)' % (
        spearmanr(clany, dFA)[0], spearmanr(clany, dM)[0], (clany == 0).sum(), dFA[clany == 0].sum()))

# per-frame: which variants change frames; and correlation of dFA across variants with A
print('\n## Per-frame agreement of the changes with A\n')
dA = np.array([R['A'][f]['counts'][2] - base[f]['counts'][2] for f in fids])
print('| variant | sum dFA | corr of per-frame dFA with A | sum |dFA| |')
print('|---|---|---|---|')
for v, res in R.items():
    if v == 'dev': continue
    d = np.array([res[f]['counts'][2] - base[f]['counts'][2] for f in fids])
    print('| %s | %+d | %.2f | %d |' % (v, d.sum(), np.corrcoef(d, dA)[0, 1] if d.std() > 0 else np.nan, np.abs(d).sum()))
order = np.argsort(-dA, kind='stable')[:12]
print('\nTop frames by dFA under A:', ', '.join('%s %+d' % (fids[i], dA[i]) for i in order))
