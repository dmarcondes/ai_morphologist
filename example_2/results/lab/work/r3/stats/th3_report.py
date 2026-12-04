"""R7 EVALUATION (uses the boxes): per-session triples with paired block-bootstrap sd against ref3, morning AT misses,
fitted q of the thermal states per session, share of cross readings exactly 0 inside boxes, per-site rows.
  python3 work/r3/stats/th3_report.py RUN [RUN ...] -> work/r3/tables/th3_report.txt"""
import os, sys, numpy as np
sys.path.insert(0, 'work/r3'); import lab, labels
runs = sys.argv[1:]; ref = lab.load('ref3'); ER = lab.errors(ref); out = []
SITES = [215, 110, 106, 112, 314] + [100, 101, 102, 103, 104, 105, 107, 108, 109, 111]
def zero_share(res, nth):
    """inside boxes (+-6 px, M's m2_facts.py), registered frames: share of candidates whose cross reading is exactly 0
    (V peaks: every thermal state 0; thermal peaks: V 0), bands 0 and 1"""
    lt = labels.layout('r3'); T = lab.targets(); acc = {}
    for f in lab.FIDS:
        if not lt.registered(f): continue
        c = res[f]['cand']; B = T[f][0]; inb = np.zeros(len(c['y']), bool)
        for b in B: inb |= (c['y'] >= b[0] - 6) & (c['y'] <= b[2] + 6) & (c['x'] >= b[1] - 6) & (c['x'] <= b[3] + 6)
        U = c['U']; zt = (U[:, 1:] == 0).all(1); zv = U[:, 0] == 0
        for bd in (0, 1):
            m = inb & (c['band'] == bd)
            for typ, z in (('V', zt), ('T', zv)):
                mm = m & ((c['stat'] == 0) if typ == 'V' else (c['stat'] > 0)); a = acc.setdefault((typ, bd), [0, 0]); a[0] += int(z[mm].sum()); a[1] += int(mm.sum())
    return acc
def line_zero(name, res):
    a = zero_share(res, None)
    return '  %-10s visible peaks, thermal reading 0: band 0 %.2f (n=%d), band 1 %.2f (n=%d) | thermal peaks, visible reading 0: band 0 %.2f (n=%d), band 1 %.2f (n=%d)' % (
        name, a[('V', 0)][0] / max(a[('V', 0)][1], 1), a[('V', 0)][1], a[('V', 1)][0] / max(a[('V', 1)][1], 1), a[('V', 1)][1],
        a[('T', 0)][0] / max(a[('T', 0)][1], 1), a[('T', 0)][1], a[('T', 1)][0] / max(a[('T', 1)][1], 1), a[('T', 1)][1])
out.append('A. share of candidates inside boxes (+-6 px) whose reading of the other sensor is exactly 0 (level-2 evidence v = 0)')
out.append(line_zero('ref3', ref))
R = {}
for rn in runs:
    R[rn] = lab.load(rn); out.append(line_zero(rn, R[rn]))
out.append('B. triples (AP missed / AT missed / answers on no box) per session, paired block bootstrap of RUN - ref3 (sd)')
for rn in ['ref3'] + runs:
    E = lab.errors(R.get(rn, ref)); out.append('  %-10s all %s | %s' % (rn, lab.triple(E), lab.by_session(E)))
    if rn == 'ref3': continue
    for s in range(3):
        m = lab.SIDX == s; A = ER.copy(); Bm = E.copy(); A[~m] = 0; Bm[~m] = 0; b = lab.boot(A, Bm)
        out.append('      %-9s difference sum %+d +- %.1f ; AP %+d +- %.1f ; AT %+d +- %.1f ; no box %+d +- %.1f' % (lab.SE[s], b['D'][0], b['sd'][0], b['D'][1], b['sd'][1], b['D'][2], b['sd'][2], b['D'][3], b['sd'][3]))
out.append('C. fitted q of each thermal state (candidate mixture), median over the frames of the session, per band 0..3')
for rn in runs:
    r = R[rn]; G = r[lab.FIDS[0]]['par']['q'].shape[1]
    for g in range(1, G):
        out.append('  %-10s state %d: ' % (rn, g) + ' | '.join('%s %s' % (lab.SE[s], ' '.join('%.3f' % v for v in np.median(np.array([r[f]['par']['q'][:, g] for f in lab.FIDS if lab.session(f) == lab.SE[s]]), 0))) for s in range(3)))
    if G > 2:
        out.append('  %-10s state 2 (cold) q at the clip 0.02 in band 0..3, share of frames: ' % rn + ' | '.join('%s %s' % (lab.SE[s], ' '.join('%.2f' % v for v in (np.array([r[f]['par']['q'][:, 2] for f in lab.FIDS if lab.session(f) == lab.SE[s]]) <= 0.02 + 1e-9).mean(0))) for s in range(3)))
out.append('D. per site (sitecurves tables work/r3/tables/sites_RUN.tsv): missed views / boxed views ; median evidence per state ; median final log-odds')
for rn in ['ref3'] + runs:
    p = 'work/r3/tables/sites_%s.tsv' % rn
    if not os.path.exists(p): out.append('  %s: no site table' % rn); continue
    L = [l.rstrip('\n').split('\t') for l in open(p)]; hd = L[0]; rows = {int(l[0]): l for l in L[1:]}
    out.append('  ' + rn + ': ' + ' ; '.join('%d %s %s %s/%s v=%s L=%s' % (s, rows[s][1], rows[s][2], rows[s][4], rows[s][3], ','.join(rows[s][5:-2]), rows[s][-1]) for s in SITES if s in rows))
    mat = [s for s in rows if rows[s][1].startswith('morning') and rows[s][2].startswith('at')]
    out.append('      morning AT sites: missed views %d of %d boxed; morning AT plastic: %d of %d' % (sum(int(rows[s][4]) for s in mat), sum(int(rows[s][3]) for s in mat),
              sum(int(rows[s][4]) for s in mat if rows[s][2] == 'at_plastic'), sum(int(rows[s][3]) for s in mat if rows[s][2] == 'at_plastic')))
open('work/r3/tables/th3_report.txt', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
