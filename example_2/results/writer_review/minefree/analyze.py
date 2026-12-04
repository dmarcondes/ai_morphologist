"""Tables of steps 2-4 from out/<SET>_<V>/<fid>.npz.  python3 -B analyze.py > out/tables.txt"""
import os, sys, json, numpy as np
R = '/lab_writer'; HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(R, 'writer/scripts/lib')); import common, labels
THR = 0.0; SES = ('morning', 'noon', 'afternoon')
def res(st, v, f):
    z = np.load(os.path.join(HERE, 'out', '%s_%s' % (st, v), f + '.npz')); m = z['mines'].reshape(-1, z['mines'].shape[1] if z['mines'].size else 3)
    assert float(z['threshold']) == THR; return m
def comp(st, f): return np.load(os.path.join(HERE, 'composites', st, f + '.npz'))
def have(st, v): return os.path.isdir(os.path.join(HERE, 'out', '%s_%s' % (st, v)))

print('== STEP 2: mine-free composites (answers = rows with score >= 0)')
F = sorted(x[:-4] for x in os.listdir(os.path.join(HERE, 'composites', 'minefree')))
tod = {f: json.loads(str(comp('minefree', f)['meta']))['time_of_day'] for f in F}
print('frames: %d (%s)' % (len(F), ', '.join('%s %d' % (s, sum(tod[f] == s for f in F)) for s in SES)))
hdr = '%-3s %7s %7s %6s | %-34s | %-30s | %-33s | %s' % ('V', 'answers', 'frames', '/frame', 'per frame by session (answers)', 'frames with 0 / 1 / 2-5 / 6+', 'split: orig box / unboxed site / neither', 'best score: median, share >= 0')
print(hdr)
for v in ('V0', 'V1', 'V2', 'V3', 'V4'):
    if not have('minefree', v): continue
    n = {}; best = []; sp = np.zeros(3, int); bys = {s: 0 for s in SES}
    for f in F:
        m = res('minefree', v, f); a = m[m[:, 2] >= THR] if len(m) else m; n[f] = len(a); bys[tod[f]] += len(a)
        best.append(m[:, 2].max() if len(m) else -np.inf)
        if len(a):
            B0 = comp('minefree', f)['boxes0']
            for y, x in a[:, :2]:
                if len(B0) and common.box_dist(B0, y, x).min() <= 2: sp[0] += 1
                elif labels.label(f, np.zeros((0, 4)), y, x)[0] == 2: sp[1] += 1
                else: sp[2] += 1
    c = np.array(list(n.values())); best = np.array(best)
    print('%-3s %7d %7d %6.2f | %-34s | %-30s | %-33s | %.2f, %.3f' % (v, c.sum(), (c > 0).sum(), c.mean(),
          ' '.join('%s %.2f (%d)' % (s[:4], bys[s] / sum(tod[f] == s for f in F), bys[s]) for s in SES),
          '%d / %d / %d / %d' % ((c == 0).sum(), (c == 1).sum(), ((c >= 2) & (c <= 5)).sum(), (c >= 6).sum()),
          '%d / %d / %d' % tuple(sp), np.median(best), (best >= THR).mean()))
    if v == 'V0': V0n = n
    print('     frames with answers: ' + ' '.join('%s:%d' % (f, k) for f, k in sorted(n.items()) if k))

print('\n== STEP 3: composites with 1-3 boxes kept: AP not found | AT not found | answer points that found no kept box (lab final: 32 / 31 / 99)')
G = sorted(x[:-4] for x in os.listdir(os.path.join(HERE, 'composites', 'fewmine')))
nap = sum(sum(c.startswith('ap') for c in comp('fewmine', f)['classes']) for f in G); nb = sum(len(comp('fewmine', f)['boxes']) for f in G)
print('frames %d, kept boxes %d (AP %d, AT %d)' % (len(G), nb, nap, nb - nap))
for v in ('V0', 'V1', 'V2'):
    if not have('fewmine', v): continue
    E = np.zeros(3, int); na = 0; z0 = 0
    for f in G:
        z = comp('fewmine', f); m = res('fewmine', v, f); E += common.errors(z['boxes'], z['classes'], m, THR); k = int((m[:, 2] >= THR).sum()) if len(m) else 0; na += k; z0 += k == 0
    print('%-3s %d | %d | %d    (answers %d; frames without an answer %d)' % (v, *E, na, z0))

print('\n== STEP 4: original frames with at most 3 boxes: per frame boxes (AP/AT), answers, errors AP|AT|no box')
O = [f for f in common.FRAMES if len(common.targets(f)[0]) <= 3]
print('%-6s %-9s %-8s ' % ('frame', 'session', 'boxes') + ' '.join('%-18s' % ('%s ans  AP|AT|fa' % v) for v in ('V0', 'V1', 'V2')))
tot = {v: np.zeros(4, int) for v in ('V0', 'V1', 'V2')}
for f in O:
    B, cl = common.targets(f); ap = sum(c.startswith('ap') for c in cl); s = '%-6s %-9s %d (%d/%d)  ' % (f, common.load(f)['meta']['time_of_day'], len(B), ap, len(B) - ap)
    for v in ('V0', 'V1', 'V2'):
        if not have('orig', v): continue
        m = res('orig', v, f); e = common.errors(B, cl, m, THR); k = int((m[:, 2] >= THR).sum()) if len(m) else 0; tot[v] += [k, *e]
        s += '%-18s ' % ('%3d    %d|%d|%d' % (k, *e))
    print(s)
print('total  %-19s ' % ('%d frames' % len(O)) + ' '.join('%-18s' % ('%3d    %d|%d|%d' % tuple(tot[v])) for v in ('V0', 'V1', 'V2')))
# cross-check against the writer's earlier full-dev runs (read-only) where they exist
for v, d in (('V0', 'ev_lab'), ('V1', 'ev_writer')):
    p = os.path.join(R, 'writer/work', d)
    if not (os.path.isdir(p) and have('orig', v)): continue
    diff = [f for f in O if not np.array_equal(np.load(os.path.join(p, f + '.npz'))['mines'], res('orig', v, f))]
    print('cross-check %s vs writer/work/%s (same frames): outputs differ in %d of %d frames' % (v, d, len(diff), len(O)))
