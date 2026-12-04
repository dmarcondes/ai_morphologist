"""Reviewer M3, footprint study: tables of items 1-4 from /tmp/revM3/foot/frames.pkl (written by m3_foot_run.py).
  python3 reviews/m3_foot_analyse.py  -> /tmp/revM3/foot/result.md, noon15.tsv"""
import os, sys, pickle, csv
for k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[k] = '1'
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m3_lib as L
sys.path.insert(0, L.ROOT + '/work/r3'); import labels
M = L.M; P = M.PARAMS; R = P['radii']; KS = P['tail_shape']['Th']; OUT = '/tmp/revM3/foot'
D = pickle.load(open(OUT + '/frames.pkl', 'rb')); lt = labels.layout('r3')
bandof = lambda i: 0 if i < 3 else (1 if i < 6 else (2 if i < 9 else 3))
CL = ['<4', '4-6', '6-9', '9-14', '>14']
def hcls(h): return 0 if h < 4 else (1 if h < 6 else (2 if h < 9 else (3 if h < 14 else 4)))
ERR = [r for r in csv.DictReader(open('/tmp/revM3/errors.tsv'), delimiter='\t') if r['kind'] == 'miss']
def bkey(f, b): return (f, int(b[0]), int(b[1]), int(b[2]), int(b[3]))
MISS = {(r['frame'], int(r['box_y0']), int(r['box_x0']), int(r['box_y1']), int(r['box_x1'])): r for r in ERR}
S29 = {k for k, r in MISS.items() if r['U_visible'] and r['U_thermal'] and float(r['U_visible']) >= 7 and float(r['U_thermal']) == 0}
out = ['# Footprints of the thermal and visible statistics (Reviewer M3)', '',
       'scripts: `reviews/m3_foot_run.py` (fields, readings, variant tables -> /tmp/revM3/foot/frames.pkl), `reviews/m3_foot_analyse.py` (this file).',
       'Delivered candidate tables rebuilt in the pool: identical to /tmp/revM3/cand.pkl in %d of 217 frames.' % sum(v['same'] for v in D.values()), '']

def laws(T):
    return [M.fit_law(T[(T[:, 4] == b) & (T[:, 3] == 1), 6], P, KS[b]) if ((T[:, 4] == b) & (T[:, 3] == 1)).sum() >= 5 else None for b in range(4)]

# ---------------- collect rows: boxes and controls
box = []; ctl = []
for f in L.FIDS:
    d = D[f]; T = d['T0']; B, cl = L.targets(f); se = L.session(f); lw = laws(T)
    u1 = np.zeros(len(T))
    for inb, u in M._level1(T, ['V', 'Th'], P): u1[inb] = u[:, 1]
    bs = lt.box_sites(f) if lt.registered(f) else -np.ones(len(B), int)
    vis = np.nonzero(T[:, 3] == 0)[0]; yv = T[vis, 0]; xv = T[vis, 1]
    def readings(i):
        b = int(T[i, 4]); ne = float(M.apply_law(lw[b + 1], np.array([d['nxt'][i]]))[0]) if b < 3 else np.nan
        ae = float(M.apply_law(lw[int(d['anyb'][i])], np.array([d['anyv'][i]]))[0])
        no = float(M.apply_law(lw[b], np.array([d['nxt'][i]]))[0]) if b < 3 else np.nan
        return dict(band=b, op=float(T[i, 6]), op_ev=float(u1[i]), nxt=float(d['nxt'][i]), nxt_ev=ne, nxt_own=no, any_ev=ae)
    bi = labels.box_index(yv, xv, B)
    for j, b in enumerate(B):
        bx = d['boxes'][j]; h = ((b[2] - b[0]) + (b[3] - b[1])) / 4; k = bkey(f, b)
        row = dict(f=f, j=j, se=se, cls=cl[j], h=h, hc=hcls(h), rv=bx['rv'], rt=bx['rt'], tmax=bx['tmax'], sign=bx['sign'],
                   site=lt.site_label(int(bs[j])) if bs[j] >= 0 else '', miss=k in MISS, s29=k in S29, key=k, cand=None)
        inbox = vis[(yv >= b[0] - 2) & (yv <= b[2] + 2) & (xv >= b[1] - 2) & (xv <= b[3] + 2)]
        if len(inbox):
            i = inbox[np.argmax(T[inbox, 5])]; row['cand'] = readings(i)
        box.append(row)
    outside = vis[bi < 0]; outside = outside[np.argsort(-T[outside, 5])][:400]
    for i in outside:
        ctl.append(dict(f=f, se=se, rv=int(d['rv'][i]), rt=int(d['rt3'][i]), cand=readings(i)))
print('boxes', len(box), 'controls', len(ctl))

# ---------------- item 1
def t1(rows, groups, title):
    o = ['| %s | n | median r_v px | median r_t px | r_t band higher | same | lower |' % title, '|---|---|---|---|---|---|---|']
    for name, sel in groups:
        rr = [r for r in rows if sel(r)]
        if not rr: continue
        bv = np.array([bandof(r['rv']) for r in rr]); bt = np.array([bandof(r['rt']) for r in rr])
        o.append('| %s | %d | %.1f | %.1f | %.2f | %.2f | %.2f |' % (name, len(rr), np.median([R[r['rv']] for r in rr]), np.median([R[r['rt']] for r in rr]),
                 (bt > bv).mean(), (bt == bv).mean(), (bt < bv).mean()))
    return o
SE = L.SE
g_cls = [(c, lambda r, i=i: r['hc'] == i) for i, c in enumerate(CL)]
g_cs = [('%s %s' % (s[:4], c), lambda r, i=i, s=s: r['hc'] == i and r['se'] == s) for s in SE for i, c in enumerate(CL)]
out += ['## 1. Footprints', '', 'Boxes: r_v = radius of max V in the box (+-2 px); r_t = radius of max registered Th in the box (+-2 px). Bands by radius index (0-2, 3-5, 6-8, 9-12).', '']
out += t1(box, [('all', lambda r: True)] + g_cls + g_cs, 'half-size class') + ['']
out += ['Missed boxes only:', ''] + t1([r for r in box if r['miss']], g_cls, 'half-size class') + ['']
out += ['Controls: 400 strongest visible peaks per frame outside every box (+-2 px); r_v = peak radius; r_t = radius of max Th within 3 px (square).', '']
g_vb = [('visible band %d' % b, lambda r, b=b: bandof(r['rv']) == b) for b in range(4)]
out += t1(ctl, [('all', lambda r: True)] + g_vb + [('%s' % s, lambda r, s=s: r['se'] == s) for s in SE], 'control') + ['']
out += ['Boxes by visible band of r_v (same grouping as controls):', ''] + t1(box, g_vb, 'boxes') + ['']

# ---------------- item 2
def t2(rows, groups, title):
    o = ['| %s | n with vis. cand | op reading ev = 0 | op0 & next ev>=2 | >=4 | >=6 | op0 & any ev>=4 | op0 & next under own-band law >=4 | median gain next (all) | median gain next (op0) | median gain any (all) |',
         '|---|---|---|---|---|---|---|---|---|---|---|']
    res = {}
    for name, sel in groups:
        rr = [r['cand'] for r in rows if sel(r) and r['cand'] is not None]
        if not rr: continue
        op = np.array([c['op_ev'] for c in rr]); ne = np.nan_to_num(np.array([c['nxt_ev'] for c in rr]), nan=0.0); ae = np.array([c['any_ev'] for c in rr]); no = np.nan_to_num(np.array([c['nxt_own'] for c in rr]), nan=0.0)
        z = op == 0; gn = np.maximum(ne - op, 0); ga = np.maximum(ae - op, 0)
        res[name] = ((z & (ne >= 4)).mean(), (z & (no >= 4)).mean())
        o.append('| %s | %d | %.2f | %.3f | %.3f | %.3f | %.3f | %.3f | %.2f | %.2f | %.2f |' % (name, len(rr), z.mean(), (z & (ne >= 2)).mean(), (z & (ne >= 4)).mean(), (z & (ne >= 6)).mean(),
                 (z & (ae >= 4)).mean(), (z & (no >= 4)).mean(), np.median(gn), np.median(gn[z]) if z.any() else np.nan, np.median(ga)))
    return o, res
out += ['## 2. What the operator reads against what is there', '',
        'Per box: the visible peak in the box (+-2 px) with the largest own reading, band b. op = level-1 evidence of the operator\'s thermal reading (band b, h_b);',
        'next = max Th of band b+1 within 4 px (square 9x9) as evidence under the law of the frame\'s thermal peaks of band b+1 (band 3: 0) [also under the law of band b, as the variant of item 4 scores it]; any = max Th over all radii within 4 px under the law of its band.',
        'Shares are of all boxes (resp. controls) in the row; gain = max(0, ev - op).', '']
o, rb = t2(box, [('all', lambda r: True)] + g_cls + g_cs + [('missed boxes', lambda r: r['miss'])], 'boxes'); out += o + ['']
o, rc = t2(ctl, [('all', lambda r: True)] + [('vis band %d' % b, lambda r, b=b: r['cand']['band'] == b) for b in range(4)] + [(s, lambda r, s=s: r['se'] == s) for s in SE], 'controls'); out += o + ['']
ob, rbb = t2(box, [('band %d' % b, lambda r, b=b: r['cand'] is not None and r['cand']['band'] == b) for b in range(4)], 'boxes by band of their visible cand'); out += ob + ['']
for q, nm in ((0, 'next band law'), (1, 'own band law')):
    out += ['Ratio mine/control of the share (op ev = 0 and next ev >= 4, %s): all %.3f/%.4f = %.2f; by band of the visible candidate: %s' % (nm, rb['all'][q], rc['all'][q],
        rb['all'][q] / max(rc['all'][q], 1e-9), ', '.join('band %d %.3f/%.4f' % (b, rbb['band %d' % b][q], rc['vis band %d' % b][q]) for b in range(4))), '']
out += ['Boxes with no visible candidate in the box: %d' % sum(r['cand'] is None for r in box), '']

# ---------------- item 4: variants
base = L.run_all()
def run_tables(key):
    return {f: M.infer(D[f][key].copy(), ['V', 'Th'], (512, 640), P) for f in L.FIDS}
def found_set(preds, thr=0.0):
    s = set(); fa = {}
    for f in L.FIDS:
        B, cl = L.targets(f); c = L.ev.count(preds[f], thr, B, cl)
        for j in np.nonzero(c['taken'])[0]: s.add(bkey(f, B[j]))
        fa[f] = c['kept'][c['assign'] < 0]
    return s, fa
def thr_for(preds, target=142):
    sc = np.unique(np.concatenate([p[:, 2] for p in preds.values()])); lo, hi = 0, len(sc) - 1
    fa = lambda t: L.score(preds, t)[0][2]
    while lo < hi:                                # smallest threshold index with fa <= target
        mid = (lo + hi) // 2
        if fa(sc[mid]) <= target: hi = mid
        else: lo = mid + 1
    t = sc[lo]; return t, L.score(preds, t)
fb, fab = found_set(base)
out += ['## 4. Variants of the candidate readings (infer unchanged)', '',
        '4: visible peak of band b<3 reads Th = max(band b in h_b, band b+1 in h_{b+1}); thermal peak of band b>0 reads V = max(band b in h_b, band b-1 in h_{b-1}). 4b: only the visible half.', '']
out += ['| run | AP missed / AT missed / no box (sum) by session | paired diff of sum +- boot sd | at 142 no-box answers: thr, AP/AT/FA | noon:15 missed (of 27) | of 29 (U_vis>=7, U_th=0): found | no-box answers added (not within 3 px of a delivered one) | of which code 1 or 3 |',
        '|---|---|---|---|---|---|---|---|']
n15 = [r for r in box if r['site'] == 'noon:15']
def fa_labels(fa):
    c = 0; n = 0
    for f, a in fa.items():
        if len(a): B, _ = L.targets(f); lab, _, _ = labels.point_labels(f, a[:, 0], a[:, 1], B, 'r3'); c += int(np.isin(lab, [1, 3]).sum()); n += len(a)
    return n, c
nb_, cb_ = fa_labels(fab)
found = {'delivered': fb}
for name, key in (('delivered', None), ('4', 'T4'), ('4b', 'T4b')):
    pr = base if key is None else run_tables(key); fs, fa = (fb, fab) if key is None else found_set(pr)
    tot, by = L.score(pr); dd = L.boot(base, pr) if key else (0, 0.0); t, (t142, _) = thr_for(pr)
    m15 = sum(1 for r in n15 if r['key'] not in fs); f29 = len(S29 & fs); found[name] = fs
    add = 0; addc = 0
    for f in L.FIDS:
        a = fa[f]; b0 = fab[f]
        if len(a) == 0: continue
        new = np.array([len(b0) == 0 or np.hypot(b0[:, 0] - y, b0[:, 1] - x).min() > 3 for y, x in a[:, :2]])
        if new.any():
            B, _ = L.targets(f); lab, _, _ = labels.point_labels(f, a[new, 0], a[new, 1], B, 'r3'); add += int(new.sum()); addc += int(np.isin(lab, [1, 3]).sum())
    nall, call = fa_labels(fa)
    out.append('| %s | %s | %+d +- %.1f | %.3f: %d/%d/%d | %d | %d | %d (all no-box: %d, code 1/3 %d) | %d |' % (name, L.fmt(tot, by), dd[0], dd[1], t, *t142, m15, f29, add, nall, call, addc))
    print(out[-1])
out += ['', 'Delivered: no-box answers %d, code 1/3 %d.' % (nb_, cb_), '']

# ---------------- item 3
cols = ['frame', 'box', 'half_size', 'missed', 'found_4', 'found_4b', 'r_v', 'r_t', 'Th_max_box', 'vis_band', 'op_reading', 'op_ev', 'next_ev', 'next_ev_ownlaw', 'any_ev', 'contrast', 'sign']
with open(OUT + '/noon15.tsv', 'w') as fh:
    fh.write('\t'.join(cols) + '\n')
    for r in n15:
        c = r['cand'] or dict(band=-1, op=np.nan, op_ev=np.nan, nxt_ev=np.nan, nxt_own=np.nan, any_ev=np.nan)
        fh.write('\t'.join(map(str, [r['f'], '%d,%d,%d,%d' % r['key'][1:], '%.2f' % r['h'], int(r['miss']), int(r['key'] in found['4']), int(r['key'] in found['4b']),
                 R[r['rv']], R[r['rt']], '%.2f' % r['tmax'], c['band'], '%.2f' % c['op'], '%.2f' % c['op_ev'], '%.2f' % c['nxt_ev'], '%.2f' % c['nxt_own'], '%.2f' % c['any_ev'], '%.1f' % r['sign'],
                 'cold' if r['sign'] < 0 else 'warm'])) + '\n')
out += ['## 3. noon:15', '', 'One row per view: `/tmp/revM3/foot/noon15.tsv` (%d views, %d missed). sign = disc - annulus mean of thermal_scalar at the r_t maximum, radius r_t, in thermal coordinates (position + shift).' % (len(n15), sum(r['miss'] for r in n15)), '']
def s15(rr, nm):
    c = [r['cand'] for r in rr if r['cand']]
    return '| %s | %d | %.1f | %.1f | %.1f | %d | %d | %d | %d | %d cold / %d warm |' % (nm, len(rr), np.median([r['h'] for r in rr]), np.median([R[r['rv']] for r in rr]), np.median([R[r['rt']] for r in rr]),
            sum(x['op_ev'] == 0 for x in c), sum(np.nan_to_num(x['nxt_ev']) >= 4 for x in c), sum(np.nan_to_num(x['nxt_own']) >= 4 for x in c), sum(x['any_ev'] >= 4 for x in c), sum(r['sign'] < 0 for r in rr), sum(r['sign'] >= 0 for r in rr))
out += ['| views | n | med half-size | med r_v | med r_t | op ev = 0 | next ev >= 4 | next ev (own-band law) >= 4 | any ev >= 4 | sign |', '|---|---|---|---|---|---|---|---|---|---|',
        s15(n15, 'all'), s15([r for r in n15 if r['miss']], 'missed'), s15([r for r in n15 if not r['miss']], 'found'), '']
open(OUT + '/result.md', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
