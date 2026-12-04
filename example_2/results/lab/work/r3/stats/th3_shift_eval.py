"""R7 (a) EVALUATION ONLY (uses the boxes): accuracy of the ungated two-pass shift against the box-based t* of the
referee (reviews/S1_D_run.py logic as in work/r2/stats/th2_shift_oracle.py: best_shift over the boxes, radii within a
factor 1.6 of the box half-size, frames with >= 3 boxes, |t| <= 10 px). Two truths: (i) t* of round 2, on the
one-sided thermal group field (work/r2/cache/th2_shift_oracle.pkl), (ii) t* recomputed here on the delivered Th
field (cache work/r3/cache/th3_shift_oracle.pkl).
  python3 work/r3/stats/th3_shift_eval.py SHIFTLOG [SHIFTLOG ...] -> work/r3/tables/th3_shift_accuracy.txt"""
import os
for k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[k] = '1'
import sys, pickle, hashlib, numpy as np, multiprocessing as mp
sys.path.insert(0, 'work/r3'); import lab
SM = 10
def key_of(f): return hashlib.md5(np.ascontiguousarray(np.load('data/%s/rgb.npy' % f)[::7, ::7]).tobytes()).hexdigest()[:12]
def oracle_th(f):
    M = lab.model(); P = lab.params(); R = P['radii']; d = 'data/%s/' % f
    B = np.load(d + 'frame_target.npz')['boxes'].astype(float).reshape(-1, 4)
    if len(B) < 3: return f, None
    G = M.statistics(np.load(d + 'rgb.npy'), np.load(d + 'lwir.npy'), P)['Th']
    cy = np.round((B[:, 0] + B[:, 2]) / 2).astype(int); cx = np.round((B[:, 1] + B[:, 3]) / 2).astype(int)
    hs = 0.5 * np.sqrt((B[:, 2] - B[:, 0] + 1) * (B[:, 3] - B[:, 1] + 1)); S = np.arange(-SM, SM + 1); E = np.zeros((2 * SM + 1,) * 2)
    for y, x, h in zip(cy, cx, hs):
        rs = np.nonzero((R >= h / 1.6) & (R <= h * 1.6))[0]
        if len(rs) == 0: rs = np.array([np.argmin(np.abs(np.log(R / h)))])
        E += np.pad(G[rs].max(0), SM, mode='constant')[y:y + 2 * SM + 1, x:x + 2 * SM + 1]
    dd = np.hypot(*np.meshgrid(S, S, indexing='ij')); E = np.where(dd <= SM, E, -np.inf)
    o = np.lexsort((dd.ravel(), -E.ravel()))[0]; a, b = np.unravel_index(o, E.shape); return f, (int(S[a]), int(S[b]))
if __name__ == '__main__':
    kc = 'work/r3/cache/th3_keys.pkl'
    if os.path.exists(kc): K = pickle.load(open(kc, 'rb'))
    else: K = {key_of(f): f for f in lab.FIDS}; pickle.dump(K, open(kc, 'wb'))
    oc = 'work/r3/cache/th3_shift_oracle.pkl'
    if os.path.exists(oc): O3 = pickle.load(open(oc, 'rb'))
    else:
        with mp.get_context('fork').Pool(3) as p: O3 = dict(p.map(oracle_th, lab.FIDS, chunksize=4))
        pickle.dump(O3, open(oc, 'wb'))
    O2r = pickle.load(open('work/r2/cache/th2_shift_oracle.pkl', 'rb')); O2 = {'f%04d' % i: v for i, v in O2r.items()}
    lines = []
    for lg in sys.argv[1:]:
        S = {}
        for l in open(lg):
            p = l.split(); S[K[p[0]]] = (int(p[1]), int(p[2]), int(p[3]), float(p[4]))
        lines.append('shift log %s: %d frames; fewer than 3 answered visible objects (t = 0): %d; t = 0 estimated: %d' % (lg, len(S), sum(v[2] < 3 for v in S.values()), sum(v[:2] == (0, 0) for v in S.values())))
        for tn, O in [('t* round 2 (one-sided field, th2_shift_oracle.pkl)', O2), ('t* on the delivered Th', O3)]:
            lines.append('  truth: ' + tn)
            lines.append('    session    frames(>=3 boxes) | |t*| median (IQR) | estimate within 2 px of t*: n (share) | |t_hat - t*| median (zero shift: |t*| median) | among frames with >= 3 answered: within 2 px')
            for s in ['morning', 'noon', 'afternoon', 'all']:
                ids = [f for f in lab.FIDS if f in S and O.get(f) is not None and (s == 'all' or lab.session(f) == s)]
                ts = np.array([O[f] for f in ids], float); te = np.array([S[f][:2] for f in ids], float); na = np.array([S[f][2] >= 3 for f in ids])
                err = np.hypot(*(te - ts).T); e0 = np.hypot(*ts.T)
                lines.append('    %-9s %3d | %.1f (%.1f-%.1f) | %d (%.2f) | %.1f (%.1f) | %d/%d' % (s, len(ids), np.median(e0), *np.percentile(e0, [25, 75]), (err <= 2).sum(), (err <= 2).mean(), np.median(err), np.median(e0), (err[na] <= 2).sum(), na.sum()))
        ag = [f for f in lab.FIDS if f in S and O2.get(f) is not None and O3.get(f) is not None]
        lines.append('  agreement of the two truths: within 2 px in %d of %d frames' % (sum(np.hypot(O2[f][0] - O3[f][0], O2[f][1] - O3[f][1]) <= 2 for f in ag), len(ag)))
        for s in ['morning', 'noon', 'afternoon']:
            v = np.array([S[f][:2] for f in lab.FIDS if f in S and lab.session(f) == s], float); lines.append('  %s: estimated (dy, dx) median (%.1f, %.1f), |t| median %.1f' % (s, *np.median(v, 0), np.median(np.hypot(*v.T))))
    open('work/r3/tables/th3_shift_accuracy.txt', 'w').write('\n'.join(lines) + '\n'); print('\n'.join(lines))
