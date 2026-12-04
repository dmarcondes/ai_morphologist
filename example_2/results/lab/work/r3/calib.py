"""R2 gate: reliability of the posterior at candidate level and at object level, per session, and the margins.
  python3 work/r3/calib.py RUN [r2|r3]   (RUN saved with candidates kept) -> work/r3/tables/calib_RUN.txt
'mine' = in a box, on a site of the layout without a box in the frame, or beside a boxed site; frames the layout does
not register are left out. After reviews/m2_candrel.py of referee M (two-level table)."""
import sys, os, pickle, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import lab, labels
def tables(res, which='r3', out=None):
    T = lab.targets(); S = []
    def pr(s):
        print(s)
        if out is not None: out.append(s)
    rows = {'cand': [], 'obj_sensor': [], 'obj_final': []}; marg = []
    for f in lab.FIDS:
        r = res[f]; s = lab.SE.index(lab.session(f)); B = T[f][0]
        lo, _, _ = labels.point_labels(f, r['y'], r['x'], B, which)
        rows['obj_sensor'].append(np.column_stack([r['L_sensor'], lo, np.full(len(lo), s)])); rows['obj_final'].append(np.column_stack([r['L'], lo, np.full(len(lo), s)]))
        c = r.get('cand')
        if c is not None:
            lc, _, _ = labels.point_labels(f, c['y'], c['x'], B, which); rows['cand'].append(np.column_stack([c['L'], lc, np.full(len(lc), s)]))
            marg.append(np.column_stack([c['U'], c['band'], c['stat'], lc]))
    bins = [(0.05, 0.2), (0.2, 0.4), (0.4, 0.6), (0.6, 0.8), (0.8, 0.95), (0.95, 0.99), (0.99, 1.01)]
    for key, nm in (('cand', 'candidates (posterior of the candidate mixture)'), ('obj_sensor', 'objects, sensors only'), ('obj_final', 'objects, final')):
        if not rows[key]: continue
        A = np.concatenate(rows[key]); A = A[A[:, 1] >= 0]; p = 1 / (1 + np.exp(-np.clip(A[:, 0], -50, 50))); mine = A[:, 1] > 0
        pr('%s: bin | n | mean posterior -> share on a mine (boxed) | per session morning / noon / afternoon' % nm)
        for lo_, hi in bins:
            m = (p >= lo_) & (p < hi)
            if m.sum() == 0: continue
            ses = ' / '.join('%.2f->%.2f (%d)' % (p[m & (A[:, 2] == s)].mean(), mine[m & (A[:, 2] == s)].mean(), (m & (A[:, 2] == s)).sum()) if (m & (A[:, 2] == s)).any() else '-' for s in range(3))
            pr('   [%.2f,%.2f) | %5d | %.2f -> %.2f (%.2f) | %s' % (lo_, hi, m.sum(), p[m].mean(), mine[m].mean(), (A[m, 1] == 2).mean(), ses))
    if marg:
        Mg = np.concatenate(marg); G = Mg.shape[1] - 3; non = Mg[:, -1] == 0
        pr('margins on non-mine candidates: observed share with v > t over exp(-t); state, band: t = 2, 4, 6, 8 | share with v = 0')
        for g in range(G):
            for b in list(range(4)) + [-1]:
                m = non & ((Mg[:, G] == b) if b >= 0 else True); v = Mg[m, g]
                pr('   state %d band %s (n=%d): ' % (g, b if b >= 0 else 'all', m.sum()) + '  '.join('%.2f' % ((v > t).mean() / np.exp(-t)) for t in (2, 4, 6, 8)) + ' | %.2f' % (v == 0).mean())
        pr('own peaks only (state g at peaks of statistic g; valid for single-statistic states):')
        for g in range(min(G, 2)):
            for b in range(4):
                m = non & (Mg[:, G] == b) & (Mg[:, G + 1] == g); v = Mg[m, g]
                pr('   state %d band %d (n=%d): ' % (g, b, m.sum()) + '  '.join('%.2f' % ((v > t).mean() / np.exp(-t)) for t in (2, 4, 6, 8)))
if __name__ == '__main__':
    run = sys.argv[1]; which = sys.argv[2] if len(sys.argv) > 2 else 'r3'; out = []
    tables(lab.load(run), which, out); open(os.path.join(lab.ROOT, 'work', 'r3', 'tables', 'calib_%s.txt' % run), 'w').write('\n'.join(out) + '\n')
