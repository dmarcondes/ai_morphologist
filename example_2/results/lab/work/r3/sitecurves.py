"""evidence of the physical mines, per site (repaired layout): python3 work/r3/sitecurves.py RUN [site ...]
-> work/r3/tables/sites_RUN.tsv: per site: class, boxed views, missed views (final log-odds < 0), median evidence of
each state at the best object of the box, median sensor log-odds and final log-odds. With site ids as arguments,
prints those rows (e.g. 110 = morning:10, 215 = noon:15, 106, 112)."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import lab, labels
def table(res, which='r3'):
    lt = labels.layout(which); T = lab.targets(); rec = {}
    for f in lab.FIDS:
        if not lt.registered(f): continue
        r = res[f]; B, cl = T[f]; c = lab.evalmines.count(np.column_stack([r['y'], r['x'], r['L']]), 0.0, B, cl); sid = lt.box_sites(f)
        for i, b in enumerate(B):
            m = (r['y'] >= b[0] - 2) & (r['y'] <= b[2] + 2) & (r['x'] >= b[1] - 2) & (r['x'] <= b[3] + 2)
            if m.any(): j = np.nonzero(m)[0][np.argmax(r['L'][m])]; v = list(r['U'][j]) + [r['L_sensor'][j], r['L'][j]]
            else: v = [0.0] * r['U'].shape[1] + [-20.0, -20.0]
            rec.setdefault(int(sid[i]), []).append([np.sqrt((b[2] - b[0]) * (b[3] - b[1])) / 2, float(c['taken'][i])] + v + [cl[i]])
    rows = []
    for s, a in rec.items():
        A = np.array([x[:-1] for x in a], float); cls = max(set(x[-1] for x in a), key=[x[-1] for x in a].count)
        rows.append([s, lt.site_label(s) if s >= 0 else 'no site', cls, len(A), int((1 - A[:, 1]).sum())] + [float(np.median(A[:, k])) for k in range(2, A.shape[1])])
    return sorted(rows, key=lambda r: -r[4])
if __name__ == '__main__':
    run = sys.argv[1]; rows = table(lab.load(run)); G = len(rows[0]) - 7
    hd = ['site', 'label', 'class', 'boxed', 'missed'] + ['med_v_state%d' % g for g in range(G)] + ['med_L_sensor', 'med_L_final']
    open(os.path.join(lab.ROOT, 'work', 'r3', 'tables', 'sites_%s.tsv' % run), 'w').write('\t'.join(hd) + '\n' + '\n'.join('\t'.join(('%.2f' % v) if isinstance(v, float) else str(v) for v in r) for r in rows) + '\n')
    want = set(int(a) for a in sys.argv[2:]); print('\t'.join(hd))
    for r in rows:
        if (want and r[0] in want) or (not want and r[4] >= 5): print('\t'.join(('%.2f' % v) if isinstance(v, float) else str(v) for v in r))
