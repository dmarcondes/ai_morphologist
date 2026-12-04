"""Referee E's question (reply, note 3): does the level-set candidate generator of round 2 (work/r2/stats/thermal_ls.py:
compact connected components of the thermal level sets, no ring assumed) place a candidate on M152 (f0215, box 1) and on
the boxes that touch the frame border and are missed by the final operator? For comparison: the same for border boxes
that are found. A chain counts if its centroid lies in the box (+-2 px) and its persistence is at least 1 nat.
  python3 work/r3/final/levelset_check.py RUN -> work/r3/tables/levelset_check_RUN.txt"""
import sys, os, numpy as np, multiprocessing as mp
ROOT = '/lab'; sys.path.insert(0, ROOT + '/work/r3'); import lab
sys.path.insert(0, ROOT + '/work/lib'); import evalmines
LS = lab.load_module(ROOT + '/work/r2/stats/thermal_ls.py', 'thermal_ls_check'); M = lab.model(ROOT + '/operators/final/model.py')
name = sys.argv[1]; R = lab.load(name); T = lab.targets()
def job(f):
    B, cl = T[f]; r = R[f]; c = evalmines.count(np.column_stack([r['y'], r['x'], r['L']]), 0.0, B, cl)
    brd = np.array([min(b[0], b[1], 511 - b[2], 639 - b[3]) <= 1 for b in B]); want = brd | np.array([(f == 'f0215') and i == 1 for i in range(len(B))])
    if not want.any(): return []
    tau = M.thermal_scalar(np.load(ROOT + '/data/%s/lwir.npy' % f)); rows = []
    ch = {'hot': LS.chains(tau, M.PARAMS), 'cold': LS.chains(-tau, M.PARAMS)}
    for i in np.nonzero(want)[0]:
        b = B[i]; best = {}
        for side, per_band in ch.items():
            p = 0.0
            for arr in per_band:
                arr = np.asarray(arr, float).reshape(-1, 6)
                if len(arr) == 0: continue
                m = (arr[:, 0] >= b[0] - 2) & (arr[:, 0] <= b[2] + 2) & (arr[:, 1] >= b[1] - 2) & (arr[:, 1] <= b[3] + 2)
                if m.any(): p = max(p, float(arr[m, 2].max()))
            best[side] = p
        rows.append((f, int(i), cl[i], bool(brd[i]), bool(c['taken'][i]), best['hot'], best['cold']))
    return rows
if __name__ == '__main__':
    with mp.get_context('fork').Pool(4) as p: rows = [r for rs in p.map(job, lab.FIDS, chunksize=4) for r in rs]
    out = []
    def summ(nm, sel):
        s = [r for r in rows if sel(r)]; n = len(s); h = sum(max(r[5], r[6]) >= 1 for r in s); h3 = sum(max(r[5], r[6]) >= 3 for r in s)
        out.append('%-44s %3d boxes; with a level-set chain of persistence >= 1 nat: %d (%.2f); >= 3 nats: %d (%.2f)' % (nm, n, h, h / max(n, 1), h3, h3 / max(n, 1)))
    summ('border boxes missed by the final operator', lambda r: r[3] and not r[4]); summ('border boxes found', lambda r: r[3] and r[4])
    summ('border boxes missed, AT', lambda r: r[3] and not r[4] and r[2].startswith('at')); summ('border boxes missed, AP', lambda r: r[3] and not r[4] and r[2].startswith('ap'))
    for r in rows:
        if r[0] == 'f0215' and r[1] == 1: out.append('M152 (f0215 box 1, %s; found by the final operator: %s): persistence of the best chain in the box: hot side %.2f nats, cold side %.2f nats' % (r[2], r[4], r[5], r[6]))
    out.append('missed border boxes, one per line: frame box class hot cold'); out += ['  %s %d %s %.2f %.2f' % (r[0], r[1], r[2], r[5], r[6]) for r in rows if r[3] and not r[4]]
    print('\n'.join(out[:6])); open(ROOT + '/work/r3/tables/levelset_check_%s.txt' % name, 'w').write('\n'.join(out) + '\n')
