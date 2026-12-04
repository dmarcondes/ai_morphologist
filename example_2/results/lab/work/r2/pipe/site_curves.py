"""C11: for the physical mines that carry most of the misses, the evidence against the size of the mine, next to the
strongest object of the same frame and band that is no mine.
  python3 work/r2/pipe/site_curves.py NAME [nsites]   (needs work/r2/tables/account_NAME_objects.tsv, runs/NAME/full.pkl)
-> work/r2/tables/site_curves_NAME.txt"""
import sys, pickle, numpy as np
sys.path.insert(0, 'work/lib'); sys.path.insert(0, 'work/r2/layout'); import evalmines, layout_tools as lt
name = sys.argv[1]; ns = int(sys.argv[2]) if len(sys.argv) > 2 else 20
R = pickle.load(open('work/r2/runs/%s/full.pkl' % name, 'rb')); lab = pickle.load(open('work/r2/runs/%s/labels.pkl' % name, 'rb'))
rows = [l.rstrip('\n').split('\t') for l in open('work/r2/tables/account_%s_objects.tsv' % name)]; hd = rows[0]; rows = rows[1:]
sites = sorted(rows, key=lambda r: -int(r[hd.index('n_missed')]))[:ns]; tot = sum(int(r[hd.index('n_missed')]) for r in rows)
out = []
def pr(s=''): print(s); out.append(s)
pr('%d physical mines carry %d of the %d misses' % (ns, sum(int(r[hd.index('n_missed')]) for r in sites), tot))
pr('site | class | boxes | missed | then by thirds of the box half-size: [range px] found/boxes, median v_V, median v_Th, median final log-odds; median of the strongest v_V of a no-mine object of the frame in the same band')
rec = {}
for f in sorted(R):
    if not lt.registered(f): continue
    t = np.load('data/%s/frame_target.npz' % f, allow_pickle=True); B = t['boxes'].astype(float); r = R[f]; sid = lt.box_sites(f)
    c = evalmines.count(np.column_stack([r['y'], r['x'], r['L']]), 0.0, B, t['classes'])
    for i, b in enumerate(B):
        m = (r['y'] >= b[0] - 2) & (r['y'] <= b[2] + 2) & (r['x'] >= b[1] - 2) & (r['x'] <= b[3] + 2)
        if m.any():
            j = np.nonzero(m)[0][np.argmax(r['L'][m])]; bd = r['band'][j]; non = (lab[f] == 0) & (r['band'] == bd)
            v = (r['U'][j, 0], r['U'][j, 1], r['L'][j], r['U'][non, 0].max() if non.any() else 0.0)
        else: v = (0.0, 0.0, -20.0, np.nan)
        rec.setdefault(int(sid[i]), []).append((np.sqrt((b[2] - b[0]) * (b[3] - b[1])) / 2, bool(c['taken'][i])) + v)
for s in sites:
    sid = int(s[hd.index('site')]); a = np.array(rec.get(sid, []), float)
    if len(a) == 0: continue
    q = np.quantile(a[:, 0], [0, 1 / 3, 2 / 3, 1]); parts = []
    for k in range(3):
        m = (a[:, 0] >= q[k]) & ((a[:, 0] < q[k + 1]) if k < 2 else (a[:, 0] <= q[k + 1]))
        if m.any(): parts.append('[%.0f-%.0f] %d/%d, %.1f, %.1f, %+.1f; %.1f' % (q[k], q[k + 1], a[m, 1].sum(), m.sum(), np.median(a[m, 2]), np.median(a[m, 3]), np.median(a[m, 4]), np.nanmedian(a[m, 5])))
    pr('%s | %s | %d | %d | ' % (s[hd.index('label')], s[hd.index('cls')], len(a), int((1 - a[:, 1]).sum())) + ' | '.join(parts))
open('work/r2/tables/site_curves_%s.txt' % name, 'w').write('\n'.join(out) + '\n')
