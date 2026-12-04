"""Reviewer S1 part B: tables from /tmp/S1/B_raw.pkl (made by S1_B_compute.py) -> stdout (markdown pieces),
/tmp/S1/B_targets.tsv, /tmp/S1/B_shadow_examples.png. Angles: image coords, atan2(dy,dx), 0=right, 90=down."""
import sys, pickle, numpy as np
from collections import defaultdict
from skimage.color import deltaE_cie76
D = '/lab'
sys.path.insert(0, f'{D}/reviews'); import S1_B_compute as C
import S1_view as V

d = pickle.load(open('/tmp/S1/B_raw.pkl', 'rb')); F = d['frames']; T = d['targets']; FA = d['fas']
FB = {f['fid']: f for f in F}
SES = ('morning', 'noon', 'afternoon'); CLS = ('ap_plastic', 'ap_metal', 'at_plastic', 'at_metal')
ETA_LEVEL = 0.65
rng = np.random.default_rng(0)
def q(a, p): a = np.asarray(a, float); a = a[np.isfinite(a)]; return np.percentile(a, p) if a.size else np.nan
def med(a): return q(a, 50)
def rec(ts): return '%d | %d | %.2f' % (len(ts), sum(t['found'] for t in ts), np.mean([t['found'] for t in ts])) if ts else '0 | - | -'
def wrap(a): return (np.asarray(a) + 180) % 360 - 180
def P(*a): print(*a)

# ------------------------------------------------------------------ B1
P('## B1 illumination phases\n')
P('Otsu separability eta (median [q25, q75]); reference: a single Gaussian gives eta = 2/pi = 0.637, a uniform 0.75.\n')
P('| session | frames | eta_b | eta_L | min eta_b | max eta_b |'); P('|---|---|---|---|---|---|')
for s in SES:
    e = [f['eta_b'] for f in F if f['ses'] == s]; l = [f['eta_L'] for f in F if f['ses'] == s]
    P('| %s | %d | %.3f [%.3f, %.3f] | %.3f [%.3f, %.3f] | %.3f | %.3f |' % (s, len(e), med(e), q(e, 25), q(e, 75), med(l), q(l, 25), q(l, 75), min(e), max(e)))
lab_fr = {f['fid'] for f in F if f['eta_b'] > ETA_LEVEL}
P('\nLevel eta_b > %.2f: frames labelled = %d (%s).' % (ETA_LEVEL, len(lab_fr), ', '.join('%s %d' % (s, sum(FB[x]['ses'] == s for x in lab_fr)) for s in SES)))
for t in T:
    t['phase'] = ('shadow' if t['shadow_ann'] > 0.6 else 'sunlit' if t['shadow_ann'] < 0.4 else 'mixed') if t['fid'] in lab_fr else ''
MT = [t for t in T if t['ses'] == 'morning' and t['phase']]
P('\nMorning targets by class and phase of the annulus rho in [1,2]r: n | found | recall\n')
P('| class | shadow n | found | recall | mixed n | found | recall | sunlit n | found | recall | all n | found | recall |'); P('|---' * 13 + '|')
for c in CLS + ('all',):
    ts = [t for t in MT if c == 'all' or t['cls'] == c]
    P('| %s | %s |' % (c, ' | '.join(rec([t for t in ts if t['phase'] == ph]) for ph in ('shadow', 'mixed', 'sunlit')) + ' | ' + rec(ts)))
fs = [FB[x]['shadow_share'] for x in lab_fr]
P('\nFrame-wide shadow share (labelled morning frames): median %.3f [q25 %.3f, q75 %.3f]. Targets: mean annulus shadow share %.3f, '
  'share of targets "in shadow" %.3f, "mixed" %.3f, "sunlit" %.3f.' % (med(fs), q(fs, 25), q(fs, 75), np.mean([t['shadow_ann'] for t in MT]),
  np.mean([t['phase'] == 'shadow' for t in MT]), np.mean([t['phase'] == 'mixed' for t in MT]), np.mean([t['phase'] == 'sunlit' for t in MT])))
for t in T:
    t['rim_pct_phase'] = t['rim_pct_sh'] if t['shadow_ann'] >= 0.5 else t['rim_pct_su']
P('\nRim contrast of morning targets (ring rho in [0.8,1.2]r, mean |grad L| at sigma=1), median percentile; n in brackets.\n')
P('| phase | found? | n | (i) vs whole frame | (ii) vs same phase | (iii) log(L+8) vs frame |'); P('|---|---|---|---|---|---|')
for ph in ('shadow', 'mixed', 'sunlit'):
    for fl in (True, False):
        ts = [t for t in MT if t['phase'] == ph and t['found'] == fl]
        P('| %s | %s | %d | %.1f | %.1f | %.1f |' % (ph, 'found' if fl else 'missed', len(ts), med([t['rim_pct_all'] for t in ts]),
          med([t['rim_pct_phase'] for t in ts]), med([t['rim_pct_log'] for t in ts])))

# ------------------------------------------------------------------ B2
P('\n## B2 cast shadow\n')
def unit(a): return np.exp(1j * np.radians(a))
byf = defaultdict(list)
for t in T:
    if np.isfinite(t['sh_ang']): byf[t['fid']].append(t)
cons = {}
for fid, ts in byf.items():
    z = unit([t['sh_ang'] for t in ts]); w = np.array([t['sh_amp'] for t in ts])
    cons[fid] = dict(n=len(ts), R=abs(z.mean()), Rw=abs((w * z).sum()) / w.sum(), ang=np.degrees(np.angle(z.sum())) % 360,
                     angw=np.degrees(np.angle((w * z).sum())) % 360, w=w)
P('Usable targets (annulus >=70%% inside): %d of %d. Shadow amplitude / robust std(L), median by session: %s.' % (
  sum(np.isfinite(t['sh_ang']) for t in T), len(T), ', '.join('%s %.2f' % (s, med([t['sh_amp'] for t in T if t['ses'] == s])) for s in SES)))
P('\nFrames with >=4 usable targets: resultant length of unit shadow directions (random = same n / same weights, uniform directions, 4000 draws per frame).\n')
P('| session | frames | med Rbar | med Rbar random | share Rbar>0.7 | random | med Rbar_w | random | share Rbar_w>0.7 | random | consensus dir (circ. mean of frame dirs, R across frames) |')
P('|---|---|---|---|---|---|---|---|---|---|---|')
for s in SES:
    fr = [(fid, c) for fid, c in cons.items() if c['n'] >= 4 and FB[fid]['ses'] == s]
    R = np.array([c['R'] for _, c in fr]); Rw = np.array([c['Rw'] for _, c in fr]); rR, rRw = [], []
    for _, c in fr:
        z = unit(rng.uniform(0, 360, (4000, c['n'])))
        rR.append(abs(z.mean(1))); rRw.append(abs((z * c['w']).sum(1)) / c['w'].sum())
    rR = np.array(rR); rRw = np.array(rRw); za = unit([c['ang'] for _, c in fr])
    P('| %s | %d | %.2f | %.2f | %.2f | %.2f | %.2f | %.2f | %.2f | %.2f | %.0f deg (R=%.2f) |' % (s, len(fr), np.median(R), np.median(rR), (R > 0.7).mean(),
      (rR > 0.7).mean(), np.median(Rw), np.median(rRw), (Rw > 0.7).mean(), (rRw > 0.7).mean(), np.degrees(np.angle(za.sum())) % 360, abs(za.mean())))
# leave-one-out consensus
for t in T:
    t['loo_dev'] = np.nan; t['loo_R'] = np.nan
    if not np.isfinite(t['sh_ang']): continue
    o = [u for u in byf[t['fid']] if u is not t]
    if len(o) >= 3:
        z = unit([u['sh_ang'] for u in o]); t['loo_R'] = abs(z.mean())
        t['loo_dev'] = abs(wrap(t['sh_ang'] - np.degrees(np.angle(z.sum()))))
P('\nShare of targets whose shadow direction is within 45 deg of the consensus of the OTHER usable targets of the frame (>=3 others); '
  'random = 0.25. "strong" = frames whose others have Rbar>=0.7. n in brackets.\n')
P('| class | session | all frames | strong-consensus frames | med amplitude |'); P('|---|---|---|---|---|')
for c in CLS:
    for s in SES:
        ts = [t for t in T if t['cls'] == c and t['ses'] == s and np.isfinite(t['loo_dev'])]
        st = [t for t in ts if t['loo_R'] >= 0.7]
        P('| %s | %s | %.2f (%d) | %s | %.2f |' % (c, s, np.mean([t['loo_dev'] <= 45 for t in ts]) if ts else np.nan, len(ts),
          '%.2f (%d)' % (np.mean([t['loo_dev'] <= 45 for t in st]), len(st)) if st else '- (0)', med([t['sh_amp'] for t in ts])))
P('\nAngle (hot direction - shadow direction), wrapped, targets with r>=6 and both defined; bins of 45 deg centred on 0, 45, ..., 180 (=opposite). '
  'Last column: share within 45 deg of opposite (|diff|>=135; random 0.25).\n')
cent = np.arange(-180, 180, 45)
P('| session | n | ' + ' | '.join('%+d' % c for c in [0, 45, 90, 135, 180, -135, -90, -45]) + ' | opp. share |'); P('|---' * 11 + '|')
for s in SES:
    ts = [t for t in T if t['ses'] == s and t['r'] >= 6 and np.isfinite(t['sh_ang']) and np.isfinite(t['hot_ang'])]
    dv = wrap(np.array([t['hot_ang'] - t['sh_ang'] for t in ts])); b = np.round(dv / 45).astype(int) % 8  # 0->0,1->45,...,4->180,5->-135
    h = np.bincount(b, minlength=8)
    P('| %s | %d | ' % (s, len(ts)) + ' | '.join(str(x) for x in h) + ' | %.2f |' % (np.abs(dv) >= 135).mean())
# also: frame-level hot vs shadow consensus? keep target level only.
P('\nOperator false alarms (score >= threshold, matching no box). Shadow at r in {4,7,11} (largest amplitude kept); deviation from the frame consensus '
  'of its boxed targets (unit vectors, all usable boxed targets; Rbar of that consensus shown).\n')
P('| frame | y | x | score | r | shadow dir | dev (deg) | amplitude | frame Rbar (n) |'); P('|---|---|---|---|---|---|---|---|---|')
devs = []
for a in FA:
    c = cons.get(a['fid'])
    dv = abs(wrap(a['sh_ang'] - c['ang'])) if (c and np.isfinite(a['sh_ang'])) else np.nan; devs.append(dv)
    P('| %s | %d | %d | %.2f | %d | %.0f | %.0f | %.2f | %s |' % (a['fid'], a['y'], a['x'], a['score'], a['r'], a['sh_ang'], dv, a['sh_amp'],
      '%.2f (%d)' % (c['R'], c['n']) if c else '-'))
amp_t = [t['sh_amp'] for t in T if np.isfinite(t['sh_amp'])]
P('\nFA summary: median |dev| %.0f deg, share within 45 deg %.2f (n=%d); median FA amplitude %.2f vs boxed targets %.2f.' % (
  med(devs), np.mean(np.array(devs)[np.isfinite(devs)] <= 45), np.isfinite(devs).sum(), med([a['sh_amp'] for a in FA]), med(amp_t)))

# ------------------------------------------------------------------ B3
P('\n## B3 body colour\n')
def group(t):
    Lb, ab, bb = t['lab_body']; Lg, ag, bg = t['lab_grd']; dL = Lb - Lg; Cb = np.hypot(ab, bb)
    if bb >= 25 and bb - bg >= 12: return 'yellow'
    if bb <= -8 and bb - bg <= -8: return 'blue/cyan'
    if ab - ag <= -4 and ab <= -3: return 'green/olive'
    if ab - ag >= 3 and ab >= 2.5 and dL >= 10: return 'pink/peach'
    if dL >= 12 and Cb < 12: return 'white/pale'
    if dL <= -12: return 'dark/black'
    return 'sand/tan/grey'
GR = ('yellow', 'blue/cyan', 'green/olive', 'pink/peach', 'white/pale', 'dark/black', 'sand/tan/grey')
CT = [t for t in T if t['r'] >= 4]
for t in T:
    t['dLab'] = t['lab_body'] - t['lab_grd']; t['dL'] = t['dLab'][0]; t['dC'] = np.hypot(*t['dLab'][1:]); t['dE'] = np.linalg.norm(t['dLab'])
    t['group'] = group(t) if t['r'] >= 4 else ''
P('Rules (body = median RGB on rho<=0.6r, ground = median RGB on rho in [1.5,3]r, CIELAB; applied in this order): yellow b*>=25 and db>=12; '
  'blue/cyan b*<=-8 and db<=-8; green/olive da<=-4 and a*<=-3; pink/peach da>=3 and a*>=2.5 and dL>=10; white/pale dL>=12 and body chroma<12; dark/black dL<=-12; '
  'else sand/tan/grey. Targets with r>=4: %d of %d.\n' % (len(CT), len(T)))
P('| group | class | n | recall | med dL | med dC | med dE |'); P('|---|---|---|---|---|---|---|')
for g in GR:
    for c in CLS + ('all',):
        ts = [t for t in CT if t['group'] == g and (c == 'all' or t['cls'] == c)]
        if ts: P('| %s | %s | %d | %.2f | %.1f | %.1f | %.1f |' % (g, c, len(ts), np.mean([t['found'] for t in ts]), med([t['dL'] for t in ts]),
                 med([t['dC'] for t in ts]), med([t['dE'] for t in ts])))
VEG = 0.08; NMIN = 200
gf = {f['fid']: f['green'][VEG][1] for f in F if f['green'][VEG][0] >= NMIN}
P('\nGreen vegetation: ExG=(2G-R-B)/(R+G+B) > %.2f AND G >= R+6 AND G >= B+6 AND R+G+B >= 120, outside target neighbourhoods; frame usable if >= %d px. '
  'Usable frames: %d (%s); pixel counts median %d, max %d. Median green-pixel Lab over usable frames: %s.\n' % (
  VEG, NMIN, len(gf), ', '.join('%s %d' % (s, sum(FB[x]['ses'] == s for x in gf)) for s in SES),
  med([FB[x]['green'][VEG][0] for x in gf]), max(FB[x]['green'][VEG][0] for x in gf), np.round(np.median([v for v in gf.values()], 0), 1)))
for t in CT:
    t['dE_veg'] = float(np.linalg.norm(t['lab_body'] - gf[t['fid']])) if t['fid'] in gf else np.nan
P('| group | n targets in such frames | med dE to ground | med dE to green veg | share dE_veg < dE_ground/2 | share dE_veg < dE_ground |'); P('|---|---|---|---|---|---|')
for g in GR + ('all',):
    ts = [t for t in CT if (g == 'all' or t['group'] == g) and np.isfinite(t['dE_veg'])]
    if ts: P('| %s | %d | %.1f | %.1f | %.2f | %.2f |' % (g, len(ts), med([t['dE'] for t in ts]), med([t['dE_veg'] for t in ts]),
             np.mean([t['dE_veg'] < t['dE'] / 2 for t in ts]), np.mean([t['dE_veg'] < t['dE'] for t in ts])))

# ------------------------------------------------------------------ checks, TSV, figure
P('\n## checks (patch values)\n')
for (fid, k) in (('f0019', 0), ('f0030', 2), ('f0169', 1)):
    t = [u for u in T if u['fid'] == fid and u['k'] == k][0]
    rgb = np.load(f'{D}/data/{fid}/rgb.npy').astype(np.float32); L = rgb.mean(2)
    yy, xx, dy, dx, ins = C.window(t['cy'], t['cx'], 1.8 * t['r'] + 1); rho = np.hypot(dy, dx) / t['r']
    m = (rho >= 1) & (rho <= 1.8) & ins; ph = (np.degrees(np.arctan2(dy[m], dx[m])) + 360) % 360; v = L[yy[m], xx[m]]
    quad = [v[((ph - a + 45) % 360) < 90].mean() for a in (0, 90, 180, 270)]
    P('%s k=%d %s r=%.1f c=(%.0f,%.0f): annulus mean L right/down/left/up = %s -> shadow dir %.0f deg amp %.2f; body RGB %s ground RGB %s -> %s dL %.1f dC %.1f; '
      'shadow share %.2f phase %s; rim pct %.0f/%.0f/%.0f' % (fid, k, t['cls'], t['r'], t['cy'], t['cx'], np.round(quad, 1), t['sh_ang'], t['sh_amp'],
      t['rgb_body'], t['rgb_grd'], t['group'], t['dL'], t['dC'], t['shadow_ann'], t['phase'], t['rim_pct_all'], t['rim_pct_phase'], t['rim_pct_log']))
cols = ['fid', 'k', 'ses', 'cls', 'cy', 'cx', 'r', 'found', 'phase', 'shadow_ann', 'rim_pct_all', 'rim_pct_phase', 'rim_pct_log', 'sh_ang', 'sh_amp',
        'loo_dev', 'loo_R', 'hot_ang', 'hot_amp', 'group', 'dL', 'dC', 'dE', 'dE_veg']
with open('/tmp/S1/B_targets.tsv', 'w') as fo:
    fo.write('\t'.join(cols) + '\tlab_body\tlab_ground\n')
    for t in T:
        fo.write('\t'.join(('%.3f' % t.get(c, np.nan)) if isinstance(t.get(c, np.nan), (float, np.floating)) else str(t.get(c, '')) for c in cols)
                 + '\t' + ','.join('%.1f' % x for x in t['lab_body']) + '\t' + ','.join('%.1f' % x for x in t['lab_grd']) + '\n')
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
cand = [t for t in T if t['ses'] == 'morning' and np.isfinite(t['loo_dev']) and t['r'] >= 5 and t['loo_R'] >= 0.5]
cand.sort(key=lambda t: -t['sh_amp']); pick, seen = [], set()
for t in cand[::max(1, len(cand) // 40)]:
    if t['fid'] not in seen and len(pick) < 8: pick.append(t); seen.add(t['fid'])
fig, axs = plt.subplots(2, 4, figsize=(16, 8.6))
for ax, t in zip(axs.ravel(), pick):
    rgb = np.load(f'{D}/data/{t["fid"]}/rgb.npy'); h = int(3 * t['r']); cy, cx = int(t['cy']), int(t['cx'])
    y0, x0 = max(0, cy - h), max(0, cx - h); cr = rgb[y0:cy + h + 1, x0:cx + h + 1]
    ax.imshow(np.kron(cr, np.ones((4, 4, 1), np.uint8)), interpolation='nearest')
    py, px = (t['cy'] - y0) * 4 + 2, (t['cx'] - x0) * 4 + 2; Lr = 4 * 2 * t['r']
    o = [u for u in byf[t['fid']] if u is not t]; ca = np.degrees(np.angle(unit([u['sh_ang'] for u in o]).sum()))
    for a, col in ((t['sh_ang'], 'red'), (ca, 'cyan')):
        ax.annotate('', xy=(px + Lr * np.cos(np.radians(a)), py + Lr * np.sin(np.radians(a))), xytext=(px, py),
                    arrowprops=dict(color=col, width=2, headwidth=9))
    ax.set_title('%s %s r=%.0f %s\nshadow %.0f (amp %.1f), others %.0f' % (t['fid'], t['cls'], t['r'], 'found' if t['found'] else 'MISSED',
                 t['sh_ang'], t['sh_amp'], ca % 360), fontsize=9); ax.axis('off')
fig.suptitle('red: target shadow direction (dark side); cyan: consensus of the other targets of the frame (image coords, 0=right, 90=down)')
fig.tight_layout(); fig.savefig('/tmp/S1/B_shadow_examples.png', dpi=80)
