"""Reviewer M round 3, tasks 3-6 on the 217 dev frames (spacing law). Needs /tmp/revM3/spacing/dev.pkl
(m3_spacing_lib.run() pickled; reproduces the organiser triple 90/61/142). python3 reviews/m3_spacing_dev.py"""
import sys, os, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, m3_spacing_lib as S, m3_lib
M = S.M; LP = M.PARAMS['spacing']; SH = (512, 640); H, W = SH
R = pickle.load(open(S.OUTD + '/dev.pkl', 'rb')); F = m3_lib.FIDS
LAB = {f: S.labels(f, R[f]['y'], R[f]['x']) for f in F}
def lname(v): return {2: 'box', 1: 'nobox', 0: 'non'}.get(int(v), 'oth')
def mix(L, e, P1): return L + np.log(P1 * np.exp(np.clip(e, -50, 50)) + 1 - P1)
out = []

# ---------------- task 3
def pcls(p):
    if p is None: return 'none'
    return '<0.1' if p < 0.1 else ('0.1-0.5' if p < 0.5 else ('0.5-0.9' if p <= 0.9 else '>0.9'))
CL = ['none', '<0.1', '0.1-0.5', '0.5-0.9', '>0.9']
out += ['## Task 3: dev frames (`reviews/m3_spacing_dev.py`)', '', '| session | frames | no main group | P1<0.1 | 0.1-0.5 | 0.5-0.9 | >0.9 | median n anchors | median group | median cv | median d0 | mean P1 (with group) |', '|' + '---|' * 12]
for s in m3_lib.SE + ['all']:
    fs = [f for f in F if s == 'all' or m3_lib.session(f) == s]; c = [pcls(R[f]['P1']) for f in fs]; g = [f for f in fs if R[f]['P1'] is not None]
    out.append('| %s | %d | %s | %.0f | %.0f | %.3f | %.1f | %.3f |' % (s, len(fs), ' | '.join(str(c.count(k)) for k in CL), np.median([R[f]['n_anch'] for f in fs]),
               np.median([R[f]['mg'] for f in g]), np.median([R[f]['cv'] for f in g]), np.median([R[f]['d0'] for f in g]), np.mean([R[f]['P1'] for f in g])))
out += ['', 'Effect of the law (final vs sensors-only), by P1 class: admitted (L<0 -> final>=0) and removed (L>=0 -> final<0), by label box/nobox/non/other', '',
        '| P1 class | frames | admitted box | admitted nobox | admitted non | admitted other | removed box | removed nobox | removed non | removed other |', '|' + '---|' * 10]
tot = {}
for k in CL:
    fs = [f for f in F if pcls(R[f]['P1']) == k]; a = np.zeros(4, int); r = np.zeros(4, int)
    for f in fs:
        D = R[f]; lb = LAB[f]
        for i in np.nonzero((D['L'] < 0) & (D['Ln'] >= 0))[0]: a[['box', 'nobox', 'non', 'oth'].index(lname(lb[i]))] += 1
        for i in np.nonzero((D['L'] >= 0) & (D['Ln'] < 0))[0]: r[['box', 'nobox', 'non', 'oth'].index(lname(lb[i]))] += 1
    out.append('| %s | %d | %s | %s |' % (k, len(fs), ' | '.join(map(str, a)), ' | '.join(map(str, r))))
# per-frame list
pf = ['| frame | session | n anchors | group | cv | P1 | d0 | passes | stopped | P1 final |', '|' + '---|' * 10]

# ---------------- task 4
def ln_f(rho, law, c):
    w = law['w'][c]; return np.log((1 - w) * M._lognorm(rho, law['m'], law['s']) + w * M._lognorm(rho, law['m2'], law['s2']))
def bg_class(D, c):
    """model's background density of rho (class c) for the final anchor set of the frame (copy of the nested bg_density)"""
    A = D['A_used']; d0 = D['d0']; g = LP['grid']; gy, gx = np.mgrid[g // 2:H:g, g // 2:W:g]; gy = gy.ravel(); gx = gx.ravel()
    dg = np.hypot(gy[:, None] - D['y'][A][None], gx[:, None] - D['x'][A][None]); d1 = dg.min(1)
    edges = np.arange(0, max(dg.max() / d0, 4.0) + 2 * LP['bin'], LP['bin'])
    gb = np.searchsorted(np.array([0.5, 1.0]), np.minimum(np.minimum(gy, H - 1 - gy), np.minimum(gx, W - 1 - gx)) / d0, side='right')
    sel = gb == c
    if sel.sum() < 50: sel = np.ones(len(gb), bool)
    h, _ = np.histogram(d1[sel] / d0, bins=edges); h = np.convolve(h.astype(float), [0.25, 0.5, 0.25], mode='same')
    return (h + 0.5) / (h.sum() + 0.5 * len(h)) / LP['bin']
rhos = np.round(np.arange(0.2, 2.5001, 0.05), 2)
G = [f for f in F if R[f]['P1'] is not None]
B2 = np.median(np.array([bg_class(R[f], 2)[np.clip((rhos / LP['bin']).astype(int), 0, None)] for f in G]), 0)
out += ['', '## Task 4(a): e_ans - e_miss = ln f_ans(rho) - ln f_miss(rho) by border class c0/c1/c2; and after the P1 mixture, '
        'ln(P1 e^e_ans + 1 - P1) - ln(P1 e^e_miss + 1 - P1) with e = ln f - ln b (floor -30), b = per-rho median over the 189 frames of the class-2 '
        'background density (final anchors), c2 weights', '',
        '| rho | b | d c0 | d c1 | d c2 | mix P1=0.5 | P1=0.9 | P1=0.99 |', '|' + '---|' * 8]
for j, rho in enumerate(rhos):
    d = [ln_f(rho, LP['ans'], c) - ln_f(rho, LP['miss'], c) for c in range(3)]
    ea = max(ln_f(rho, LP['ans'], 2) - np.log(B2[j]), -30); em = max(ln_f(rho, LP['miss'], 2) - np.log(B2[j]), -30)
    mx = [np.log(p * np.exp(ea) + 1 - p) - np.log(p * np.exp(em) + 1 - p) for p in (0.5, 0.9, 0.99)]
    out.append('| %.2f | %.3f | %.2f | %.2f | %.2f | %.2f | %.2f | %.2f |' % (rho, B2[j], *d, *mx))
# 4(b)
K = ['box', 'nobox', 'non', 'oth']; c_adm = dict.fromkeys(K, 0); c_rem = dict.fromkeys(K, 0); n_win = {'ans': dict.fromkeys(K, 0), 'miss': dict.fromkeys(K, 0)}
pairs = {}; maxdev = 0.0
for f in G:
    D = R[f]; A = D['A_used']; n = len(D['L']); sen = D['sensor']
    ea = M._spacing_evidence(D['y'], D['x'], A, D['d0'], SH, LP, np.ones(n, bool)); em = M._spacing_evidence(D['y'], D['x'], A, D['d0'], SH, LP, np.zeros(n, bool))
    La = mix(D['L'], ea, D['P1']); Lm = mix(D['L'], em, D['P1']); Lf = np.where(sen, La, Lm); Lo = np.where(sen, Lm, La)
    maxdev = max(maxdev, float(np.abs(Lf - D['Ln']).max()))
    do = np.hypot(D['y'][:, None] - D['y'][A][None], D['x'][:, None] - D['x'][A][None])
    for j, a in enumerate(A): do[a, j] = np.inf
    rho = do.min(1) / D['d0']; lb = LAB[f]; win = np.nonzero(np.abs(D['L']) <= 2)[0]
    for i in win:
        k = lname(lb[i]); n_win['ans' if sen[i] else 'miss'][k] += 1
        if not sen[i] and Lf[i] >= 0 and Lo[i] < 0: c_adm[k] += 1
        if sen[i] and Lf[i] < 0 and Lo[i] >= 0: c_rem[k] += 1
    for i in win:
        for j in win:
            if D['L'][i] < D['L'][j] and sen[i] != sen[j] and abs(rho[i] - rho[j]) <= 0.3 and Lf[i] > Lf[j] and La[i] <= La[j] and Lm[i] <= Lm[j]:
                key = '%s(%s)>%s(%s)' % (lname(lb[i]), 'ans' if sen[i] else 'miss', lname(lb[j]), 'ans' if sen[j] else 'miss'); pairs[key] = pairs.get(key, 0) + 1
out += ['', '## Task 4(b): objects with |L_sensor| <= 2 in the 189 frames with a main group; final anchors/d0/P1, one evaluation under the other law '
        '(max |recomputed - operator final| = %.2g)' % maxdev, '',
        'objects in window: answered ' + ', '.join('%s %d' % (k, v) for k, v in n_win['ans'].items()) + '; unanswered ' + ', '.join('%s %d' % (k, v) for k, v in n_win['miss'].items()), '',
        '| count | box | nobox | non | other |', '|---|---|---|---|---|',
        '| unanswered, admitted under miss, not under ans | %s |' % ' | '.join(str(c_adm[k]) for k in K),
        '| answered, removed under ans, kept under miss | %s |' % ' | '.join(str(c_rem[k]) for k in K), '',
        'Pairs (same frame, different status, |rho_i - rho_j| <= 0.3, L_i < L_j, final_i > final_j, and not reversed when both take the ans law nor when both take the miss law): total %d' % sum(pairs.values()), '',
        '| weaker(status) > stronger(status) | pairs |', '|---|---|'] + ['| %s | %d |' % kv for kv in sorted(pairs.items(), key=lambda t: -t[1])]

# ---------------- task 5
base = S.preds_of(R)
P5 = m3_lib.params(spacing=dict(miss=dict(LP['miss'], w=(0.0, 0.0, 0.0))))
p5 = m3_lib.run_all(P5)
def ans_set(p): a = p[p[:, 2] >= 0]; return a[np.lexsort((a[:, 1], a[:, 0]))][:, :2]
ch = sum(1 for f in F if ans_set(base[f]).shape != ans_set(p5[f]).shape or np.abs(ans_set(base[f]) - ans_set(p5[f])).max(initial=0) > 1e-6)
chL = sum(1 for f in F if np.abs(np.sort(base[f][:, 2]) - np.sort(p5[f][:, 2])).max(initial=0) > 1e-9)
t0 = m3_lib.score(base); t5 = m3_lib.score(p5); dB = m3_lib.boot(base, p5)
out += ['', '## Task 5: miss law second-component weights set to (0, 0, 0)', '', 'baseline: ' + m3_lib.fmt(*t0), 'w_miss = 0: ' + m3_lib.fmt(*t5),
        'frames whose answer set changes: %d; frames whose any log-odds changes: %d; paired bootstrap of equal-cost count: %+d +- %.1f' % (ch, chL, *dB)]

# ---------------- task 6
pas = np.array([R[f]['passes'] for f in G]); nst = sum(1 for f in G if not R[f]['stopped'])
dP = []; cross = []
for f in G:
    D = R[f]; A = D['A_final']
    if len(A) >= 2:
        pts = np.column_stack([D['y'][A], D['x'][A]]); nn = M._nn(pts); cv = float(nn.std() / max(nn.mean(), 1e-9))
        p1f = M.pattern_probability(len(A), cv, 2.0 * float(np.median(D['r'][A])), SH, LP['pattern'])
    else: p1f = np.nan
    D['P1f'] = p1f; D['nAf'] = len(A); dP.append(p1f - D['P1'])
    if (D['P1'] - 0.5) * (p1f - 0.5) < 0: cross.append('%s %s: %.3f -> %.3f (n %d -> %d)' % (f, m3_lib.session(f), D['P1'], p1f, D['mg'], len(A)))
dP = np.array(dP)
out += ['', '## Task 6: growth (189 frames with a main group)', '',
        'passes (evaluations of the evidence) until the anchor set stops changing: ' + ', '.join('%d: %d' % (k, (pas == k).sum()) for k in range(1, 7)) + '; reaching 6 without stopping: %d' % nst,
        'P1 final - P1 initial (P1 recomputed on the final anchor set as on the main group): mean %+.3f, quantiles 5/25/50/75/95%% = %s; |dP|>0.1: %d; |dP|>0.3: %d' %
        (np.nanmean(dP), ' / '.join('%+.3f' % v for v in np.nanpercentile(dP, [5, 25, 50, 75, 95])), (np.abs(dP) > 0.1).sum(), (np.abs(dP) > 0.3).sum()),
        'frames crossing 1/2: %d (up %d, down %d)' % (len(cross), sum(1 for f in G if R[f]['P1'] < 0.5 <= R[f]['P1f']), sum(1 for f in G if R[f]['P1f'] < 0.5 <= R[f]['P1'])), ''] + ['- ' + c for c in cross]
for f in F:
    D = R[f]
    if D['P1'] is None: pf.append('| %s | %s | %d | - | - | - | - | - | - | - |' % (f, m3_lib.session(f), D['n_anch']))
    else: pf.append('| %s | %s | %d | %d | %.3f | %.3f | %.1f | %d | %s | %.3f |' % (f, m3_lib.session(f), D['n_anch'], D['mg'], D['cv'], D['P1'], D['d0'], D['passes'], D['stopped'], D['P1f']))
open(S.OUTD + '/t3456.md', 'w').write('\n'.join(out) + '\n'); open(S.OUTD + '/per_frame.md', 'w').write('## Task 3 per frame\n\n' + '\n'.join(pf) + '\n')
print('\n'.join(out))
