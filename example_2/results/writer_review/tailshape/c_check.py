"""(1) candidates() of writer/operator vs stored T of run_w2 (3 frames, up to row order); fin2 cache vs run_lab_final T (all frames)
(2) infer() on stored T with unit_c = c, ratio sum sigmoid(Lc) / sum sigmoid(L_sensor) over the 217 frames.
usage: python3 -B c_check.py tables | sweep c1 c2 ...  (2 worker processes). Writes only to writer_review/tailshape/out/."""
import os, sys
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[v] = '1'
import numpy as np, pickle
R = '/lab_writer'; HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(R, 'writer', 'scripts', 'lib')); from common import FRAMES, load, load_model
RUN = os.path.join(R, 'writer', 'work', 'run_w2'); OPD = os.path.join(R, 'writer', 'operator')
sg = lambda x: 1 / (1 + np.exp(-np.clip(x, -50, 50)))
def srt(T): return T[np.lexsort(T.T[::-1])]
def one(job):
    f, c = job; M = load_model(OPD); d = pickle.load(open(os.path.join(RUN, f + '.pkl'), 'rb'))
    shape = np.load(os.path.join(R, 'data', f, 'rgb.npy'), mmap_mode='r').shape[:2]
    P = dict(M.PARAMS, unit_c=c); out, D = M.infer(d['T'], d['names'], shape, P, return_all=True)
    same = None
    if abs(c - 2.83) < 1e-12: same = (out.shape == d['mines'].shape and np.array_equal(out, d['mines']), float(np.abs(out - d['mines']).max()) if out.shape == d['mines'].shape and out.size else 0.0)
    return f, c, sg(D['Lc']).sum(), sg(D['L_sensor']).sum(), same
if __name__ == '__main__':
    from multiprocessing import Pool
    if sys.argv[1] == 'tables':
        M = load_model(OPD)
        for f in FRAMES[:3]:
            u = load(f); T, names = M.candidates(u['rgb'], u['lwir'], M.PARAMS); S = pickle.load(open(os.path.join(RUN, f + '.pkl'), 'rb'))['T']
            print(f, 'candidates() rows', len(T), 'stored rows', len(S), 'equal up to row order:', T.shape == S.shape and np.array_equal(srt(T), srt(S)), names)
        C = pickle.load(open(os.path.join(R, 'lab', 'work', 'r3', 'cache', 'fin2.pkl'), 'rb')); ne = 0; mx = 0.0
        for f in FRAMES:
            A = C['T'][f]; B = pickle.load(open(os.path.join(R, 'writer', 'work', 'run_lab_final', f + '.pkl'), 'rb'))['T']
            if A.shape != B.shape: ne += 1; print('shape differs', f, A.shape, B.shape); continue
            dd = np.abs(srt(A) - srt(B)).max(); mx = max(mx, dd); ne += dd > 0
        print('fin2 vs run_lab_final: frames differing', ne, 'of', len(FRAMES), 'max abs diff', mx)
    else:
        cs = [float(a) for a in sys.argv[2:]]; lines = []
        with Pool(2) as p: Rr = p.map(one, [(f, c) for c in cs for f in FRAMES], chunksize=4)
        for c in cs:
            rr = [r for r in Rr if r[1] == c]; num = sum(r[2] for r in rr); den = sum(r[3] for r in rr)
            s = 'c_in %.3f | frames %d | sum sg(Lc) %.2f | sum sg(L_sensor) %.2f | ratio %.4f' % (c, len(rr), num, den, num / den)
            if rr[0][4] is not None: s += ' | infer reproduces stored mines exactly in %d/%d frames, max abs diff %.3g' % (sum(r[4][0] for r in rr), len(rr), max(r[4][1] for r in rr))
            print(s); lines.append(s)
        open(os.path.join(HERE, 'out', 'csweep_%s.txt' % '_'.join(sys.argv[2:])), 'w').write('\n'.join(lines) + '\n')
