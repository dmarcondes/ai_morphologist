"""S1-A: tables, figure and TSV from /tmp/S1/A_out.pkl. usage: python reviews/S1_A_summary.py > /tmp/S1/A_tables.txt"""
import pickle, numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
frames, rows = pickle.load(open('/tmp/S1/A_out.pkl', 'rb'))
CL = ['ap_plastic', 'ap_metal', 'at_plastic', 'at_metal']; SE = ['morning', 'noon', 'afternoon']
BN = ['0-.5', '.5-.9', '.9-1.3', '1.3-2', '2-3']
rng = np.random.default_rng(1)
def sz(r): return 'r<6' if r < 6 else ('6-12' if r < 12 else '>=12')
SZ = ['r<6', '6-12', '>=12']

# TSV
with open('/tmp/S1/A_targets.tsv', 'w') as f:
    f.write('frame\tbox\tclass\tsession\tr\tfound\t' + '\t'.join('prof_' + b for b in BN) +
            '\tp_Kdisc\tp_Kring\tp_Kbig\tflat_pct\tdip_ang\tdip_pct\n')
    for w in rows:
        pr = w['prof'] if w['prof'] is not None else [np.nan] * 5
        f.write('f%04d\t%d\t%s\t%s\t%.2f\t%d\t' % (w['frame'], w['box'], w['cls'], w['ses'], w['r'], w['found']) +
                '\t'.join('%.3f' % v for v in pr) + '\t' +
                '\t'.join('%+.5f' % (w['s_' + k] * w['p_' + k]) for k in ('Kd', 'Kr', 'Kb')) +
                '\t%.4f\t%.1f\t%.4f\n' % (w['sd_pct'], w['dip_ang'], w['dip_pct']))

print('N targets', len(rows), 'frames', len(frames), 'missed', sum(not w['found'] for w in rows))
print('\n## A0 Spearman(tau, lab thermal_scalar), discordant-pair share')
for fr in frames:
    if 'spear' in fr: print(' f%04d %s rho=%.4f discord=%.4f' % (fr['fid'], fr['ses'], fr['spear'], fr['discord']))

print('\n## A1 display stats by session: median [min,max]')
keys = ['sat_lo', 'sat_hi', 'pile_lo', 'pile_hi', 'flat', 'flat_span', 'tmin', 'tmax']
print('| session | n | ' + ' | '.join(keys) + ' |')
for s in SE:
    F = [fr for fr in frames if fr['ses'] == s]
    print('| %s | %d | ' % (s, len(F)) + ' | '.join('%.3f [%.3f,%.3f]' % (np.median(v), np.min(v), np.max(v))
                                                    for v in [np.array([fr[k] for fr in F]) for k in keys]) + ' |')
# mean histogram shape (over span) per session
for s in SE:
    H = np.mean([fr['hist'] for fr in frames if fr['ses'] == s], 0)
    print(' mean hist over [tmin,tmax], 8 groups of 8 bins:', s, np.round(H.reshape(8, 8).sum(1), 3).tolist())

def q(v):
    v = np.array(v, float); v = v[~np.isnan(v)]
    return '%+.2f [%+.2f,%+.2f]' % tuple(np.percentile(v, [50, 25, 75])) if len(v) else '-'

print('\n## A2 profile (z units, minus [3,4)r) median [q1,q3]')
print('| class | session | n | ' + ' | '.join(BN) + ' |')
fig, ax = plt.subplots(4, 3, figsize=(12, 13), sharex=True)
xc = np.array([.25, .7, 1.1, 1.65, 2.5])
for a, c in enumerate(CL):
    for b, s in enumerate(SE):
        P = np.array([w['prof'] for w in rows if w['cls'] == c and w['ses'] == s and w['prof'] is not None])
        if len(P) == 0: print('| %s | %s | 0 |' % (c, s)); continue
        print('| %s | %s | %d | ' % (c, s, len(P)) + ' | '.join(q(P[:, k]) for k in range(5)) + ' |')
        A = ax[a, b]; m = np.median(P, 0); lo, hi = np.percentile(P, [25, 75], 0)
        A.fill_between(xc, lo, hi, alpha=.3); A.plot(xc, m, 'o-'); A.axhline(0, c='k', lw=.5)
        for e in [.5, .9, 1.3, 2, 3]: A.axvline(e, c='grey', lw=.3)
        A.set_title('%s %s n=%d' % (c, s, len(P)), fontsize=9)
        if b == 0: A.set_ylabel('z - z[3r,4r)')
for A in ax[-1]: A.set_xlabel('rho / r')
fig.tight_layout(); fig.savefig('/tmp/S1/A_profiles.png', dpi=80)
print('| class | size | n | ' + ' | '.join(BN) + ' |')
for c in CL:
    for g in SZ:
        P = np.array([w['prof'] for w in rows if w['cls'] == c and sz(w['r']) == g and w['prof'] is not None])
        if len(P): print('| %s | %s | %d | ' % (c, g, len(P)) + ' | '.join(q(P[:, k]) for k in range(5)) + ' |')
for g in SZ:
    P = np.array([w['prof'] for w in rows if sz(w['r']) == g and w['prof'] is not None])
    print('| all | %s | %d | ' % (g, len(P)) + ' | '.join(q(P[:, k]) for k in range(5)) + ' |')
print(' skipped (ref annulus <60%% in frame): %d' % sum(w['prof'] is None for w in rows))

def a3(sel, pre='p_', spre='s_'):
    n = len(sel)
    if n == 0: return '0 |' + ' - |' * 9
    out = [str(n)]
    sig = {}
    for k in ('Kd', 'Kr', 'Kb'):
        p = np.array([w[pre + k] for w in sel]); s = np.array([w[spre + k] for w in sel]); sig[k] = p < .01
        out += ['%.0f/%.0f' % (100 * np.mean(sig[k] & (s > 0)), 100 * np.mean(sig[k] & (s < 0)))]
    out += ['%.0f' % (100 * np.mean(sig['Kd'] | sig['Kr'] | sig['Kb'])), '%.0f' % (100 * np.mean((sig['Kr'] | sig['Kb']) & ~sig['Kd']))]
    return ' | '.join(out) + ' |'

for title, filt in (('all targets', lambda w: True), ('MISSED by operator', lambda w: not w['found'])):
    print('\n## A3 %s: %% with p<0.01, hot/cold' % title)
    print('| class | session | n | Kdisc h/c | Kring h/c | Kbig h/c | any | ring-or-big not disc |')
    for c in CL:
        for s in SE:
            print('| %s | %s | ' % (c, s) + a3([w for w in rows if w['cls'] == c and w['ses'] == s and filt(w)]))
    sel = [w for w in rows if filt(w)]
    print('| all | all | ' + a3(sel))
    print('| NULL random pos | all | ' + a3(sel, 'pn_', 'sn_'))
    for g in SZ: print('| all | %s | ' % g + a3([w for w in sel if sz(w['r']) == g]))

print('\n## A4 flatness percentile: % below 5th / 1st pct')
def a4(sel):
    p = np.array([w['sd_pct'] for w in sel]); return '%d | %.0f | %.0f | %.2f |' % (len(p), 100 * np.mean(p < .05), 100 * np.mean(p < .01), np.median(p)) if len(p) else '0 | - | - | - |'
print('| class | session | n | <5% | <1% | median pct |')
for c in CL:
    for s in SE: print('| %s | %s | ' % (c, s) + a4([w for w in rows if w['cls'] == c and w['ses'] == s]))
for g in SZ: print('| all | %s | ' % g + a4([w for w in rows if sz(w['r']) == g]))
print('| all | all | ' + a4(rows))

print('\n## A5 dipole coherence per frame (targets above frame 90th pct amplitude, n>=4)')
def rbar(ang): a = np.radians(ang); return np.hypot(np.cos(a).mean(), np.sin(a).mean()), np.degrees(np.arctan2(np.sin(a).mean(), np.cos(a).mean())) % 360
res = {s: [] for s in SE}
dist_strong = {s: [] for s in SE}
for fr in frames:
    sel = [w for w in rows if w['frame'] == fr['fid'] and w['dip_pct'] > .9]
    dist_strong[fr['ses']].append(len(sel))
    if len(sel) < 4: continue
    R, mu = rbar([w['dip_ang'] for w in sel]); n = len(sel)
    sim = np.array([rbar(rng.uniform(0, 360, n))[0] for _ in range(2000)])
    # random-position null: n draws from this frame's high-amplitude random positions (pooled radii)
    pool = np.concatenate([ang[amp > np.percentile(amp, 90)] for amp, ang in fr['dip_null'].values()])
    simp = np.array([rbar(rng.choice(pool, n))[0] for _ in range(500)])
    res[fr['ses']].append((fr['fid'], n, R, mu, (sim >= R).mean(), np.median(sim), (sim > .7).mean(), np.median(simp), (simp > .7).mean()))
print('| session | frames with n>=4 | median n | median Rbar | share Rbar>0.7 | uniform-null median Rbar | uniform-null share>0.7 | randpos-null median | randpos-null share>0.7 | frames with p_unif<0.05 |')
for s in SE:
    X = np.array([x[1:] for x in res[s]])
    if len(X) == 0: print('| %s | 0 |' % s); continue
    print('| %s | %d | %.0f | %.2f | %.2f | %.2f | %.2f | %.2f | %.2f | %d |' % (s, len(X), np.median(X[:, 0]), np.median(X[:, 1]), np.mean(X[:, 1] > .7),
          np.median(X[:, 4]), np.mean(X[:, 5]), np.median(X[:, 6]), np.mean(X[:, 7]), np.sum(X[:, 3] < .05)))
    print('  mean directions (deg, 0=right, 90=up) of frames with Rbar>0.7:', [round(x[3]) for x in res[s] if x[2] > .7])
    print('  targets above 90th pct per frame: mean %.1f; share of targets above 90th pct: %.2f' % (
        np.mean(dist_strong[s]), np.mean([w['dip_pct'] > .9 for w in rows if w['ses'] == s])))
# pooled per session: direction of all strong targets
for s in SE:
    a = [w['dip_ang'] for w in rows if w['ses'] == s and w['dip_pct'] > .9]
    R, mu = rbar(a); print('  pooled strong-dipole targets %s: n=%d Rbar=%.2f mean dir %.0f' % (s, len(a), R, mu))
