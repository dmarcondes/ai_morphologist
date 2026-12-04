"""Per set of the harness (work/r2/tests) and of the instruments: the final operator against that of round 2 on the same
transformed frames, paired block bootstrap (blocks of ten consecutive frames of the set within a session) of the
difference of the equal-cost count and of its three parts; and each set against the dev row of the same operator.
  python3 work/r3/final/harness_pairs.py -> work/r3/tables/harness_pairs_final_r3.txt"""
import os, sys, csv, numpy as np
ROOT = '/lab'
def load(run, st):
    for base in ('work/r2/runs', 'work/r3/runs'):
        p = os.path.join(ROOT, base, run, st + '_frames.tsv')
        if os.path.exists(p): return {r['fid']: r for r in csv.DictReader(open(p), delimiter='\t')}
    return None
def boot(D, ses, B=2000):
    rng = np.random.default_rng(20261128); tot = np.zeros((B, D.shape[1]))
    for s in sorted(set(ses)):
        idx = np.nonzero(np.array(ses) == s)[0]; bl = [idx[j:j + 10] for j in range(0, len(idx), 10)]; bs = np.array([D[b].sum(0) for b in bl]); tot += bs[rng.integers(0, len(bl), (B, len(bl)))].sum(1)
    return D.sum(0), tot.std(0)
SETS = ['dev', 'fewmine', 'minefree', 'therm_arclen', 'therm_rank', 'therm_gauss', 'therm_arclen_inv', 'therm_const', 'therm_sat30', 'therm_q16', 'vis_green', 'vis_lowc', 'vis_gamma', 'vis_blur', 'vis_jpeg', 'vis_log',
        'cam_20_0', 'cam_20_50', 'cam_40_0', 'cam_40_50', 'cam_0_100', 'cover_25', 'cover_50', 'cover_75', 'cover_100']
out = ['set | frames | final (round 3) AP / AT / no box | round 2 | round 3 minus round 2: sum +- sd ; AP ; AT ; no box | round 3: set minus dev on the same frames: sum +- sd ; AT']
dev3 = load('final_r3', 'dev')
for st in SETS:
    a = load('final_r3', st); b = load('final_r2', st)
    if a is None: continue
    fids = sorted(a); ses = [a[f]['session'] for f in fids]; v = lambda r: np.array([[int(r[f]['ap_miss']), int(r[f]['at_miss']), int(r[f]['fa'])] for f in fids], float)
    A = v(a); line = '%-16s | %3d | %d / %d / %d' % ((st, len(fids)) + tuple(A.sum(0).astype(int)))
    if b is not None and len(set(fids) & set(b)) >= 50:
        if not set(fids) <= set(b):
            fids = sorted(set(fids) & set(b)); ses = [a[f]['session'] for f in fids]; A = v(a); line += ' [on the %d common frames: %d / %d / %d]' % ((len(fids),) + tuple(A.sum(0).astype(int)))
        Bm = v(b); D = A - Bm; D = np.column_stack([D.sum(1), D]); d, sd = boot(D, ses)
        line += ' | %d / %d / %d | %+d +- %.1f ; %+d +- %.1f ; %+d +- %.1f ; %+d +- %.1f' % (tuple(Bm.sum(0).astype(int)) + (d[0], sd[0], d[1], sd[1], d[2], sd[2], d[3], sd[3]))
    else: line += ' | - | -'
    if st not in ('dev', 'fewmine', 'minefree') and not st.startswith('cover') and set(fids) <= set(dev3):
        Dv = np.array([[int(dev3[f]['ap_miss']), int(dev3[f]['at_miss']), int(dev3[f]['fa'])] for f in fids], float); D = A - Dv; D = np.column_stack([D.sum(1), D]); d, sd = boot(D, ses)
        line += ' | %+d +- %.1f ; %+d +- %.1f' % (d[0], sd[0], d[2], sd[2])
    out.append(line)
print('\n'.join(out)); open(ROOT + '/work/r3/tables/harness_pairs_final_r3.txt', 'w').write('\n'.join(out) + '\n')
