"""The two starts of the candidate mixture on every dev frame (final operator, cached tables), the fitted values, and the
price of silence in each sensor.  python3 work/r3/final/modes.py -> work/r3/tables/modes_final_r3.txt"""
import sys, numpy as np, multiprocessing as mp
ROOT = '/lab'; sys.path.insert(0, ROOT + '/work/r3'); import lab
M = lab.model(ROOT + '/operators/final/model.py'); C = lab.load_cache('fin2')
def job(f):
    T = M.order_table(C['T'][f], C['names']); U, _ = M.evidences(T, C['names']); band = T[:, 4].astype(int)
    L1, p1 = M.em(U, band); L2, p2 = M.em(U, band, M.PARAMS, (0.9, 0.5, 1e-3)); r1 = 1 / (1 + np.exp(-L1)); r2 = 1 / (1 + np.exp(-L2))
    ob, dec, own = M.objects(T[:, :3], L1 if p1['J'] + 1e-6 >= p2['J'] else L2, M.PARAMS['link'], T[:, 3]); Lo, op = M.object_posterior(ob[:, 2])
    return f, np.abs(r1 - r2).max(), int(((L1 >= 0) != (L2 >= 0)).sum()), p1, p2, op
if __name__ == '__main__':
    with mp.get_context('fork').Pool(5) as p: R = p.map(job, lab.FIDS, chunksize=4)
    out = []; d = np.array([r[1] for r in R]); sw = np.array([r[2] for r in R]); kept = [(r[3] if r[3]['J'] + 1e-6 >= r[4]['J'] else r[4]) for r in R]
    out.append('largest difference of a candidate posterior between the two starts: below 0.001 in %d frames, below 0.01 in %d, below 0.1 in %d of %d; maximum %.3f' % ((d < 1e-3).sum(), (d < 1e-2).sum(), (d < 0.1).sum(), len(d), d.max()))
    out.append('frames in which a candidate is on different sides of 1/2 between the starts: %d (candidates: %d); second start kept (larger objective) in %d frames' % ((sw > 0).sum(), sw.sum(), sum(r[4]['J'] > r[3]['J'] + 1e-6 for r in R)))
    for nm, i in (('first', 3), ('second', 4)):
        it = np.array([r[i]['iters'] for r in R]); out.append('iterations, %s start: median %d, maximum %d' % (nm, np.median(it), it.max()))
    a = np.array([k['a'] for k in kept]); q = np.array([k['q'] for k in kept]); lam = np.array([k['lam'] for k in kept])
    out.append('fitted a_V: median %.3f, range %.3f-%.3f; a_Th: median %.3f, range %.3f-%.3f; frames with a at its clip 1: %d' % (np.median(a[:, 0]), a[:, 0].min(), a[:, 0].max(), np.median(a[:, 1]), a[:, 1].min(), a[:, 1].max(), (a >= 0.999).any(1).sum()))
    qv = q[:, 0, 0]; out.append('fitted q_V: median %.3f, 5%%-95%% %.3f-%.3f, at the clip 0.999 in %d frames; price of visible silence ln(1 - q_V): median %.2f nats (5%%-95%%: %.2f .. %.2f)' % (np.median(qv), *np.percentile(qv, [5, 95]), (qv >= 0.9989).sum(), np.median(np.log(1 - qv)), *np.percentile(np.log(1 - qv), [5, 95])))
    for b in range(4): out.append('fitted q_Th band %d: median %.2f; price of thermal silence: median %.2f nats' % (b, np.median(q[:, b, 1]), np.median(np.log(1 - q[:, b, 1]))))
    out.append('expected number of mines of the candidate fit (lambda / c): median %.1f, 5%%-95%% %.1f-%.1f; frames below 0.5: %d (%s)' % (np.median(lam) / M.PARAMS['unit_c'], *(np.percentile(lam, [5, 95]) / M.PARAMS['unit_c']), (lam / M.PARAMS['unit_c'] < 0.5).sum(), ' '.join(r[0] for r, l in zip(R, lam) if l / M.PARAMS['unit_c'] < 0.5)))
    oa = np.array([r[5].get('a', np.nan) for r in R]); oq = np.array([r[5].get('q', np.nan) for r in R]); mu = np.array([r[5].get('mu', np.nan) for r in R]); oi = np.array([r[5].get('iters', 0) for r in R])
    out.append('object mixture: a median %.3f (range %.3f-%.3f); q median %.3f (range %.3f-%.3f); price of an object that does not show ln(1 - q): median %.2f nats; expected number of mines mu: median %.1f, 5%%-95%% %.1f-%.1f; iterations median %d, maximum %d' % (
        np.nanmedian(oa), np.nanmin(oa), np.nanmax(oa), np.nanmedian(oq), np.nanmin(oq), np.nanmax(oq), np.nanmedian(np.log(1 - oq)), np.nanmedian(mu), *np.nanpercentile(mu, [5, 95]), np.median(oi), oi.max()))
    print('\n'.join(out)); open(ROOT + '/work/r3/tables/modes_final_r3.txt', 'w').write('\n'.join(out) + '\n')
