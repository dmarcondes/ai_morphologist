"""Accuracy of the final operator's own registration (operators/final/model.py: registration) against the box-based
offset t* computed on the delivered Th (work/r3/stats/th3_shift_eval.py, cache th3_shift_oracle.pkl; frames with >= 3
boxes). Evaluation only.  python3 work/r3/final/registration_eval.py -> work/r3/tables/registration_final_r3.txt"""
import os, sys, pickle, numpy as np, multiprocessing as mp
for k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[k] = '1'
ROOT = '/lab'; sys.path.insert(0, ROOT + '/work/r3'); import lab
M = lab.model(ROOT + '/operators/final/model.py')
def job(f):
    d = ROOT + '/data/' + f; fields = M.statistics(np.load(d + '/rgb.npy'), np.load(d + '/lwir.npy')); return f, M.registration(fields)
if __name__ == '__main__':
    with mp.get_context('fork').Pool(4) as p: S = dict(p.map(job, lab.FIDS, chunksize=4))
    O = pickle.load(open(ROOT + '/work/r3/cache/th3_shift_oracle.pkl', 'rb')); out = ['session | frames (>= 3 boxes) | |t*| median (IQR) = error without registration | estimate within 2 px of t* | |t - t*| median | estimated t = 0']
    for s in ['morning', 'noon', 'afternoon', 'all']:
        ids = [f for f in lab.FIDS if O.get(f) is not None and (s == 'all' or lab.session(f) == s)]; ts = np.array([O[f] for f in ids], float); te = np.array([S[f] for f in ids], float)
        err = np.hypot(*(te - ts).T); e0 = np.hypot(*ts.T)
        out.append('%-9s | %d | %.1f (%.1f-%.1f) | %d (%.0f%%) | %.1f | %d' % (s, len(ids), np.median(e0), *np.percentile(e0, [25, 75]), (err <= 2).sum(), 100 * (err <= 2).mean(), np.median(err), (np.abs(te).sum(1) == 0).sum()))
    v = np.array([S[f] for f in lab.FIDS], float); out.append('all 217 frames: t = 0 in %d; |t| median %.1f, maximum %.1f' % ((np.abs(v).sum(1) == 0).sum(), np.median(np.hypot(*v.T)), np.hypot(*v.T).max()))
    print('\n'.join(out)); open(ROOT + '/work/r3/tables/registration_final_r3.txt', 'w').write('\n'.join(out) + '\n'); pickle.dump(S, open(ROOT + '/work/r3/cache/registration_final_r3.pkl', 'wb'))
