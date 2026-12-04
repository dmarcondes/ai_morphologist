"""Reviewer S, round 3: analysis of the forced-offset runs of reviews/S3_reg_run.py (/tmp/S3/reg/out/{A,H,B,C}).
python3 reviews/S3_reg_analyse.py -> reviews/S3_reg_frames.tsv, /tmp/S3/reg/analysis.txt (numbers pasted into S3_reg_results.md)"""
import sys, pickle, numpy as np
from collections import defaultdict
from scipy.stats import spearmanr
D = '/lab'; OUT = '/tmp/S3/reg/out'
sys.path.insert(0, D + '/reviews'); sys.path.insert(0, D + '/work/r3/layout')
from S3_view import match
import layout_tools as lt
FIDS = ['f%04d' % i for i in range(1, 218)]; SE = ['morning', 'noon', 'afternoon']
def sess(f): n = int(f[1:]); return 'morning' if n <= 75 else ('noon' if n <= 158 else 'afternoon')
O = pickle.load(open(D + '/work/r3/cache/th3_shift_oracle.pkl', 'rb'))
REG = pickle.load(open(D + '/work/r3/cache/registration_final_r3.pkl', 'rb'))
TG = {}
for f in FIDS:
    t = np.load(f'{D}/data/{f}/frame_target.npz', allow_pickle=True); TG[f] = (t['boxes'].reshape(-1, 4), np.array([str(c) for c in t['classes']]))
def evalf(cfg, f):
    z = np.load(f'{OUT}/{cfg}/{f}.npz'); B, C = TG[f]; found, m, used = match(B, z['mines'].reshape(-1, 3), float(z['threshold']))
    ap = np.char.startswith(C, 'ap')
    return dict(found=found, tri=np.array([(~found & ap).sum(), (~found & ~ap).sum(), (~used).sum()]), t=tuple(int(v) for v in z['t_used']), z=z)
R = {c: {f: evalf(c, f) for f in FIDS} for c in 'AHBC'}
L = []; P = lambda *a: L.append(' '.join(str(x) for x in a))
def tri(c, ids): return sum((R[c][f]['tri'] for f in ids), np.zeros(3, int))
def fmt(t): return '%d / %d / %d' % tuple(t)
# ---- checks
P('== checks')
P('A vs organiser outputs (all 217, rows to 1e-6):', sum(np.load(f'{D}/organiser_runs/round_3/outputs/{f}.npz')['mines'].shape == R['A'][f]['z']['mines'].shape and
      np.allclose(np.load(f'{D}/organiser_runs/round_3/outputs/{f}.npz')['mines'], R['A'][f]['z']['mines'], atol=1e-6, rtol=0) for f in FIDS), '/ 217 identical')
P('H (forced t = t_hat) vs A: identical rows in', sum(np.array_equal(R['H'][f]['z']['mines'], R['A'][f]['z']['mines']) for f in FIDS), '/ 217')
P('t_hat vs work/r3/cache/registration_final_r3.pkl: equal in', sum(R['A'][f]['t'] == tuple(REG[f]) for f in FIDS), '/ 217')
rc = {f: tuple(int(v) for v in R['A'][f]['z']['tstar_recomp']) for f in FIDS}
P('t* recomputed on the copy\'s Th vs th3_shift_oracle.pkl: equal in', sum((rc[f] == (99, 99) and O.get(f) is None) or (O.get(f) is not None and rc[f] == tuple(O[f])) for f in FIDS), '/ 217;',
  'frames with t*:', sum(O.get(f) is not None for f in FIDS))
P('B: t used == t* in', sum(R['B'][f]['t'] == tuple(O[f]) for f in FIDS if O.get(f) is not None), 'frames; unforced (no t*):', [f for f in FIDS if O.get(f) is None])
# ---- triples
P('\n== triples (AP missed / AT missed / answers on no box)')
for nm, ids in [('all', FIDS)] + [(s, [f for f in FIDS if sess(f) == s]) for s in SE]:
    P('%-9s A %s | B %s | C %s | H %s' % (nm, fmt(tri('A', ids)), fmt(tri('B', ids)), fmt(tri('C', ids)), fmt(tri('H', ids))))
# ---- B vs A box changes
P('\n== boxes changed B vs A (fid, box, class, half-size px, site)')
agg = defaultdict(lambda: [0, 0]); rows = {'gained': [], 'lost': []}
for f in FIDS:
    a = R['A'][f]['found']; b = R['B'][f]['found']; B, C = TG[f]; sites = lt.box_sites(f)
    for i in np.nonzero(a != b)[0]:
        hs = 0.5 * np.sqrt((B[i, 2] - B[i, 0] + 1) * (B[i, 3] - B[i, 1] + 1)); lab = lt.site_label(int(sites[i])) or '(none)'
        k = 'gained' if b[i] else 'lost'; rows[k].append((f, i, C[i], hs, lab)); agg[lab][0 if b[i] else 1] += 1
for k in ['gained', 'lost']:
    P('%s in B (missed in A, found in B)' % k if k == 'gained' else 'lost in B (found in A, missed in B)', len(rows[k]))
    for r in rows[k]: P('   %s %3d %-11s %5.1f %s' % r)
P('by site: site  gained  lost')
for s in sorted(agg, key=lambda s: (-sum(agg[s]), s)): P('   %-14s %d %d' % (s, *agg[s]))
dn = [(f, R['B'][f]['tri'][2] - R['A'][f]['tri'][2]) for f in FIDS]
P('answers on no box B - A: total %+d; frames up %d, down %d; per session %s' % (sum(d for _, d in dn), sum(d > 0 for _, d in dn), sum(d < 0 for _, d in dn),
  ', '.join('%s %+d' % (s, sum(d for f, d in dn if sess(f) == s)) for s in SE)))
P('   largest changes:', sorted(dn, key=lambda x: -abs(x[1]))[:8])
# ---- split by |t_hat - t*|
P('\n== split by |t_hat - t*| (frames with t*)')
err = {f: float(np.hypot(R['A'][f]['t'][0] - O[f][0], R['A'][f]['t'][1] - O[f][1])) for f in FIDS if O.get(f) is not None}
for nm, ids in [('|t_hat-t*| <= 2', [f for f in err if err[f] <= 2]), ('|t_hat-t*| > 2', [f for f in err if err[f] > 2])]:
    P('%-16s n=%3d  A %s | B %s | C %s' % (nm, len(ids), fmt(tri('A', ids)), fmt(tri('B', ids)), fmt(tri('C', ids))))
    for s in SE:
        ii = [f for f in ids if sess(f) == s]; P('   %-9s n=%3d  A %s | B %s | C %s' % (s, len(ii), fmt(tri('A', ii)), fmt(tri('B', ii)), fmt(tri('C', ii))))
# ---- distributions
P('\n== offsets')
th = {f: np.array(R['A'][f]['t'], float) for f in FIDS}; ts = {f: np.array(O[f], float) for f in FIDS if O.get(f) is not None}
AT = {f: lt.frame_at_size(f) for f in FIDS}
for s in SE + ['all']:
    ii = [f for f in FIDS if s == 'all' or sess(f) == s]; jj = [f for f in ii if f in ts]
    T1 = np.array([ts[f] for f in jj]); T0 = np.array([th[f] for f in ii]); T0j = np.array([th[f] for f in jj])
    q = lambda v: '%.1f [%.1f, %.1f]' % (np.median(v), *np.percentile(v, [25, 75]))
    P('%-9s t*: n=%d median|t*| %.1f; dy %s, dx %s | t_hat (all %d frames): median|t| %.1f; dy %s, dx %s | t_hat on t* frames median|t| %.1f; |t_hat-t*| median %.1f, <=2 px %d/%d' % (
        s, len(jj), np.median(np.hypot(*T1.T)), q(T1[:, 0]), q(T1[:, 1]), len(ii), np.median(np.hypot(*T0.T)), q(T0[:, 0]), q(T0[:, 1]),
        np.median(np.hypot(*T0j.T)), np.median([err[f] for f in jj]), sum(err[f] <= 2 for f in jj), len(jj)))
    a = np.array([AT[f] for f in jj])
    sp = lambda v: '%+.2f (p=%.3g)' % tuple(spearmanr(v, a))
    P('          Spearman with AT size (t*): |t*| %s, dy %s, dx %s; (t_hat, same frames): |t| %s, dy %s, dx %s; AT size median %.1f px' % (
        sp(np.hypot(*T1.T)), sp(T1[:, 0]), sp(T1[:, 1]), sp(np.hypot(*T0j.T)), sp(T0j[:, 0]), sp(T0j[:, 1]), np.median(a)))
P('\n== consecutive frames: median |t(i+1) - t(i)| (pairs within session, both defined)')
for s in SE:
    ii = [f for f in FIDS if sess(f) == s]; pr = list(zip(ii[:-1], ii[1:]))
    d1 = [np.hypot(*(ts[a] - ts[b])) for a, b in pr if a in ts and b in ts]; d0 = [np.hypot(*(th[a] - th[b])) for a, b in pr]
    P('%-9s t*: %.2f (n=%d pairs; share <= 1 px %.2f, <= 2 px %.2f) | t_hat: %.2f (n=%d; <= 2 px %.2f)' % (s, np.median(d1), len(d1), np.mean(np.array(d1) <= 1), np.mean(np.array(d1) <= 2), np.median(d0), len(d0), np.mean(np.array(d0) <= 2)))
# ---- per-frame table
with open(D + '/reviews/S3_reg_frames.tsv', 'w') as fo:
    fo.write('\t'.join(['fid', 'session', 'n_box', 'n_ap', 'n_at', 'at_size', 'that_dy', 'that_dx', 'tstar_dy', 'tstar_dx', 'err_that_tstar',
                        'A_ap_miss', 'A_at_miss', 'A_nobox', 'B_ap_miss', 'B_at_miss', 'B_nobox', 'C_ap_miss', 'C_at_miss', 'C_nobox', 'H_equals_A']) + '\n')
    for f in FIDS:
        B, C = TG[f]; ap = np.char.startswith(C, 'ap'); t1 = O.get(f)
        fo.write('\t'.join(map(str, [f, sess(f), len(B), ap.sum(), (~ap).sum(), '%.1f' % AT[f], *R['A'][f]['t'], *(t1 if t1 is not None else ('', '')),
                 '%.2f' % err[f] if f in err else '', *R['A'][f]['tri'], *R['B'][f]['tri'], *R['C'][f]['tri'], int(np.array_equal(R['H'][f]['z']['mines'], R['A'][f]['z']['mines']))])) + '\n')
open('/tmp/S3/reg/analysis.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
