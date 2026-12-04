"""Reviewer M, round 3: evaluation of the variants of reviews/m3_cand_run.py (reads /tmp/revM3/cand/<V>.pkl).
  python3 reviews/m3_cand_eval.py V0 V1 ...  -> /tmp/revM3/cand/eval.txt
triples (threshold 0) sensors-only and final by session; paired difference of the final summed count from V0
(m3_lib.boot); misses at 138 answers on no box (work/r3/lab.py matched) and its paired difference (lab.boot_matched);
object reliability (labels r3, 'mine' = code > 0, code -1 left out)."""
import os, sys, pickle
for k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[k] = '1'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, m3_lib as ML
sys.path.insert(0, ML.ROOT + '/work/r3'); import lab, labels
OUT = '/tmp/revM3/cand'
BINS = [(0.2, 0.4), (0.4, 0.6), (0.6, 0.8), (0.8, 0.95)]
def preds(res, key): return {f: np.column_stack([r['y'], r['x'], r[key]]) for f, r in res.items()}
def reliab(res, key):
    T = lab.targets(); A = []
    for f in lab.FIDS:
        r = res[f]; lo, _, _ = labels.point_labels(f, r['y'], r['x'], T[f][0], 'r3'); A.append(np.column_stack([r[key], lo]))
    A = np.concatenate(A); A = A[A[:, 1] >= 0]; p = 1 / (1 + np.exp(-np.clip(A[:, 0], -50, 50))); mine = A[:, 1] > 0; out = []
    for lo_, hi in BINS:
        m = (p >= lo_) & (p < hi); out.append('%.2f->%.2f (%d)' % (p[m].mean(), mine[m].mean(), m.sum()) if m.any() else '-')
    return ' | '.join(out)
if __name__ == '__main__':
    R = {v: pickle.load(open('%s/%s.pkl' % (OUT, v), 'rb')) for v in sys.argv[1:]}; base = R['V0']; s = []
    for v, res in R.items():
        Es = lab.errors(res, 'L_sensor'); Ef = lab.errors(res, 'L')
        d, sd = ML.boot(preds(base, 'L'), preds(res, 'L'))
        Em, thr = lab.matched(res, 138, 'L'); mm = Em[:, 0].sum() + Em[:, 1].sum()
        bm = lab.boot_matched(base, res, 138) if v != 'V0' else dict(D=0.0, sd=0.0)
        s += ['== %s' % v,
              '  sensors-only: %s (%d)  [%s]' % (lab.triple(Es), Es.sum(), lab.by_session(Es)),
              '  final:        %s (%d)  [%s]' % (lab.triple(Ef), Ef.sum(), lab.by_session(Ef)),
              '  final summed count - V0: %+d +- %.1f' % (d, sd),
              '  misses at 138 (final): %d (AP %d, AT %d; no box %d; threshold %.3f); - V0 (grid-interpolated, bootstrap): %+.1f +- %.1f' % (mm, Em[:, 0].sum(), Em[:, 1].sum(), Em[:, 2].sum(), thr, bm['D'], bm['sd']),
              '  reliability sensors-only [0.2,0.4) | [0.4,0.6) | [0.6,0.8) | [0.8,0.95): ' + reliab(res, 'L_sensor'),
              '  reliability final        [0.2,0.4) | [0.4,0.6) | [0.6,0.8) | [0.8,0.95): ' + reliab(res, 'L')]
        print('\n'.join(s[-7:]), flush=True)
    open(OUT + '/eval.txt', 'w').write('\n'.join(s) + '\n')
