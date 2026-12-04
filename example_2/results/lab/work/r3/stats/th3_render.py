"""R7 thermal renderings: candidate tables of every third dev frame (f0001, f0004, ...) re-rendered by the round-2
harness (work/r2/tests/testsets.py make(SET, fid): therm_arclen = grey 255 t, therm_gauss = grey of the Gaussian
quantile of the rank of t), then inference with the configuration fixed on dev (work/r3/cache/cfg_RUN.pkl; nothing
re-estimated on the rendering).
  python3 work/r3/stats/th3_render.py build SET VARIANT      VARIANT: base | reg | wc -> work/r3/cache/rnd_SET_VARIANT.pkl
  python3 work/r3/stats/th3_render.py eval                   -> work/r3/tables/th3_render.txt"""
import os
for k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[k] = '1'
import sys, pickle, numpy as np, multiprocessing as mp
sys.path.insert(0, 'work/r3'); import lab
TS = lab.load_module('work/r2/tests/testsets.py', 'r2_testsets'); T3 = lab.load_module('work/r3/stats/thermal3.py', 'th3')
FIDS = lab.FIDS[::3]; FN = dict(base=lambda r, l, P: lab.model().candidates(r, l, P), reg=T3.cand_reg, wc=T3.cand_wc)
RUN = dict(base='ref3', reg='th_reg', wc='th_wc', wc_alt='th_wc_alt')
CACHE = dict(base='base', reg='reg', wc='wc', wc_alt='wc')
def job(a):
    s, v, f = a; rgb, lw, _, _, _ = TS.make(s, f); T, names = FN[v](rgb, lw, lab.params()); return f, T, names
if __name__ == '__main__':
    if sys.argv[1] == 'build':
        s, v = sys.argv[2:4]
        with mp.get_context('fork').Pool(3) as p: R = p.map(job, [(s, v, f) for f in FIDS], chunksize=2)
        pickle.dump(dict(T={f: T for f, T, _ in R}, names=R[0][2], over={}, model=None), open('work/r3/cache/rnd_%s_%s.pkl' % (s, v), 'wb')); print('built', s, v)
    else:
        out = ['every third dev frame (%d frames: %s); configuration of the dev run (cfg_RUN.pkl), fixed; AP missed / AT missed / answers on no box [morning | noon | afternoon]' % (len(FIDS), 'f0001, f0004, ..., f0217')]
        idx = np.array([lab.FIDS.index(f) for f in FIDS]); RES = {}
        for v in ['base', 'reg', 'wc', 'wc_alt']:
            cfg = pickle.load(open('work/r3/cache/cfg_%s.pkl' % RUN[v], 'rb')); dev = lab.load(RUN[v]); Ed = lab.errors(dev)[idx]
            row = ['%-5s (%s)  dev %s [%s]' % (v, RUN[v], lab.triple(Ed), ' | '.join('%d/%d/%d' % tuple(Ed[lab.SIDX[idx] == s].sum(0)) for s in range(3)))]
            for s in ['therm_arclen', 'therm_gauss']:
                p = 'work/r3/cache/rnd_%s_%s.pkl' % (s, CACHE[v])
                if not os.path.exists(p): row.append('%s NOT BUILT' % s); continue
                res = lab.run(pickle.load(open(p, 'rb')), cfg, 3, fids=FIDS)
                E = lab.errors(res)[idx]; RES[(v, s)] = E
                row.append('%s %s [%s]' % (s, lab.triple(E), ' | '.join('%d/%d/%d' % tuple(E[lab.SIDX[idx] == q].sum(0)) for q in range(3))))
            out.append(' ; '.join(row))
        out.append('paired block bootstrap (lab.boot, frames outside the subset count 0) of VARIANT - base on the same rendering: sum, AT (all), AT morning')
        for v in ['reg', 'wc', 'wc_alt']:
            for s in ['therm_arclen', 'therm_gauss']:
                if (v, s) not in RES or ('base', s) not in RES: continue
                A = np.zeros((len(lab.FIDS), 3), int); B = A.copy(); A[idx] = RES[('base', s)]; B[idx] = RES[(v, s)]; b = lab.boot(A, B)
                Am = A.copy(); Bm = B.copy(); Am[lab.SIDX != 0] = 0; Bm[lab.SIDX != 0] = 0; bm = lab.boot(Am, Bm)
                out.append('  %-6s %-12s sum %+d +- %.1f ; AT %+d +- %.1f ; morning AT %+d +- %.1f' % (v, s, b['D'][0], b['sd'][0], b['D'][2], b['sd'][2], bm['D'][2], bm['sd'][2]))
        open('work/r3/tables/th3_render.txt', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
