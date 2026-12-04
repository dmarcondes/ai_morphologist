"""Evidence for the probabilistic assumptions, from a run of s04 (intermediates of every training frame).
(1) level-1 evidence of background peaks in their own list; (2) level-2 evidence of background candidates; (3) the two sensors
on background candidates; (4) the evidences of mines; (5) objects: reliability of the final posterior, pooled and by band of the
founder, against boxes and against the lab's layout; (6) answer points on no box split by the layout.
'Background' = more than 6 px from every box and on no unboxed site of the lab's layout.
usage: s21_evidence.py <operator dir> <run dir> ; writes <run dir>/evidence.txt"""
import numpy as np, pickle, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'lib')); from common import *; from labels import label, on_probable, registered
M = load_model(sys.argv[1]); P = M.PARAMS; run = sys.argv[2]; nb = len(P['bands']); L = []
NC = []; own = {(k, b): [] for k in range(2) for b in range(nb)}; lv2 = {0: [], 1: []}; both = []; mine_ev = []; OBJ = []; FP = []
for f in FRAMES:
    d = pickle.load(open(os.path.join(run, f + '.pkl'), 'rb')); T = d['T']; U = d['U']; b, c = targets(f); NC.append(len(T))
    far = np.array([box_dist(b, y, x).min() > 6 for y, x in T[:, :2]]) if len(b) else np.ones(len(T), bool)
    lab = label(f, b, T[:, 0], T[:, 1]); bg = far & (lab == 0)
    for inb, u in M._level1(T, d['names'], P):
        idx = np.nonzero(inb)[0]; bnd = int(T[idx[0], 4]) if len(idx) else 0
        for k in range(2):
            sel = (T[idx, 3] == k) & bg[idx]; own[(k, bnd)].append(u[sel, k])
    for g in range(2): lv2[g].append(U[bg, g])
    both.append(U[bg])
    # mines: for each box, the candidate of largest log-odds within tolerance
    for j in range(len(b)):
        inb = box_dist(b[j:j + 1].repeat(len(T), 0), T[:, 0], T[:, 1]) <= 2
        if inb.any():
            i = np.nonzero(inb)[0][np.argmax(d['Lc'][inb])]; hs = 0.25 * ((b[j, 2] - b[j, 0] + 1) + (b[j, 3] - b[j, 1] + 1)); mine_ev.append((U[i, 0], U[i, 1], hs, int(T[i, 4])))
    m = d['mines']; lo = label(f, b, m[:, 0], m[:, 1]); band = np.searchsorted([3.5, 7.0, 13.5], d['r'])
    OBJ.append(np.column_stack([m[:, 2], d['L_sensor'], lo, band]))
    ans = m[m[:, 2] >= 0]; found, used, _ = match(b, ans); la = label(f, b, ans[:, 0], ans[:, 1]); fp = ans[~used]; FP.append(np.column_stack([la[~used], d['L_sensor'][m[:, 2] >= 0][~used] >= 0, [on_probable(f, p[0], p[1]) for p in fp], np.full(len(fp), not registered(f))]))
L.append('candidates per frame: mean %.0f' % np.mean(NC))
L.append('(1) level 1: background peaks in their own list; share with u > t divided by exp(-t)')
L.append('    statistic band      n     t=2    t=4    t=6')
for k in range(2):
    for bnd in range(nb):
        u = np.concatenate(own[(k, bnd)]); L.append('    %-9s %d  %7d   %.2f   %.2f   %.2f' % (('V', 'Th')[k], bnd, len(u), (u > 2).mean() / np.exp(-2), (u > 4).mean() / np.exp(-4), (u > 6).mean() / np.exp(-6)))
L.append('(2) level 2: background candidates; share with v > t divided by exp(-t)   [t = 2, 4, 6, 8]')
for g in range(2):
    v = np.concatenate(lv2[g]); L.append('    %-8s n %d  share of zeros %.2f   %s' % (('visible', 'thermal')[g], len(v), (v == 0).mean(), '  '.join('%.2f' % ((v > t).mean() / np.exp(-t)) for t in (2, 4, 6, 8))))
B = np.concatenate(both); L.append('(3) the two sensors on background candidates (n = %d)' % len(B))
for t in (1, 2, 3, 4):
    pv, pt, pj = (B[:, 0] > t).mean(), (B[:, 1] > t).mean(), ((B[:, 0] > t) & (B[:, 1] > t)).mean(); L.append('    t = %d: P(v_V > t) %.4f  P(v_Th > t) %.4f  joint %.5f  product %.5f  ratio %.2f' % (t, pv, pt, pj, pv * pt, pj / (pv * pt)))
pos = (B[:, 0] > 0) & (B[:, 1] > 0); rk = lambda a: np.argsort(np.argsort(a)); L.append('    rank correlation where both are positive (n = %d): %.3f' % (pos.sum(), np.corrcoef(rk(B[pos, 0]), rk(B[pos, 1]))[0, 1]))
E = np.array(mine_ev); L.append('(4) boxes with a candidate: %d; evidence of the candidate of largest log-odds in the box' % len(E))
L.append('    half-size     n    visible: zero  median  cv(positive)    thermal: zero  median  cv(positive)')
for lo_, hi_ in ((0, 4), (4, 6), (6, 9), (9, 14), (14, 99)):
    s = (E[:, 2] >= lo_) & (E[:, 2] < hi_); row = '    %2d-%2d px  %5d' % (lo_, hi_, s.sum())
    for g in range(2):
        v = E[s, g]; p = v[v > 0]; row += '        %.2f   %5.1f    %.2f       ' % ((v == 0).mean(), np.median(v), p.std() / p.mean() if len(p) > 2 else np.nan)
    L.append(row)
O = np.concatenate(OBJ); post = 1 / (1 + np.exp(-O[:, 0])); L.append('(5) objects of all frames: %d. Reliability of the final posterior: mean stated -> share on a boxed mine / share on a mine (box or unboxed site of the layout)  (n)' % len(O))
bins = [(0.05, 0.2), (0.2, 0.4), (0.4, 0.6), (0.6, 0.8), (0.8, 0.95), (0.95, 0.99), (0.99, 1.01)]
def rel(sel):
    out = []
    for lo_, hi_ in bins:
        s = sel & (post >= lo_) & (post < hi_)
        out.append('%.2f->%.2f/%.2f (%d)' % (post[s].mean(), (O[s, 2] == 1).mean(), (O[s, 2] >= 1).mean(), s.sum()) if s.sum() >= 5 else '-')
    return '  '.join(out)
L.append('    bins: ' + '  '.join('%.2f-%.2f' % b_ for b_ in bins)); L.append('    all        ' + rel(np.ones(len(O), bool)))
for bnd in range(4): L.append('    band %d     ' % bnd + rel(O[:, 3] == bnd))
F = np.concatenate(FP); L.append('(6) answer points that found no mine: %d; on an unboxed site of the layout %d; on no site %d (frames without layout count here)' % (len(F), (F[:, 0] == 2).sum(), (F[:, 0] == 0).sum()))
L.append('    of which objects the sensors answer: %d (on unboxed site %d); admitted by the spacing law: %d (on unboxed site %d)' % ((F[:, 1] == 1).sum(), ((F[:, 1] == 1) & (F[:, 0] == 2)).sum(), (F[:, 1] == 0).sum(), ((F[:, 1] == 0) & (F[:, 0] == 2)).sum()))
L.append('    of the points on a site, on one of the two probable sites added by the lab from an earlier operator: %d; of the points on no site, in frames without layout: %d' % (((F[:, 0] == 2) & (F[:, 2] == 1)).sum(), ((F[:, 0] == 0) & (F[:, 3] == 1)).sum()))
open(os.path.join(run, 'evidence.txt'), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
