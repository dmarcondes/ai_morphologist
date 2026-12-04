"""E1_offset step 1: run the final operator's code path on each frame (sequentially) and save the band fields M_b,
band laws, candidates, evidences, log-odds, fitted a, pi.  Reproduces model.detect() step by step so that the
BandLaw objects are available.  Output: /tmp/revE_offset/frames/<fid>.npz"""
import os, sys, glob, time, importlib.util, numpy as np
for k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ.setdefault(k, '2')
LAB = '/lab'
spec = importlib.util.spec_from_file_location('revE_final_model', LAB + '/operators/final/model.py')
m = importlib.util.module_from_spec(spec); sys.modules['revE_final_model'] = m; spec.loader.exec_module(m)
P = m.PARAMS; OUT = '/tmp/revE_offset/frames/'

def run(fid):
    d = LAB + '/data/%s/' % fid; rgb = np.load(d + 'rgb.npy'); lw = np.load(d + 'lwir.npy')
    # --- identical to model.detect(rgb, lw, return_all=True)
    V, Th = m.statistics(rgb, lw, P)
    Th, shift = m.register(V, Th, P)
    laws = {'V': m.BandLaw(V, P), 'Th': m.BandLaw(Th, P)}
    del V, Th
    c = np.concatenate([p for L in laws.values() for p in L.pk]); c = c[np.lexsort((c[:, 1], c[:, 0]))]
    band = np.digitize(c[:, 2], [P['radii'][a] for a, _ in P['bands']]) - 1
    U = np.column_stack([L.evidence(c, band) for L in laws.values()])
    lo, a, pi = m.mixture(U, band, P); lo2 = lo.copy(); ob = m.objects(c, lo, P)
    uS, ok = m.context_evidence(c, ob, rgb.shape[:2], P); aS = np.nan
    if ok:
        rho = 1 / (1 + np.exp(-np.clip(lo, -50, 50))); pn = P['prior_n']
        aS = min((rho.sum() + pn) / ((rho * uS).sum() + pn / P['a0']), 1.0)
        lo = lo + np.log(aS) + (1 - aS) * uS
        ob = m.objects(c, lo, P)
    U = np.column_stack([U, uS])
    sv = dict(cand=c, band=band, U=U, lo=lo, lo2=lo2, a=a, pi=pi, aS=aS, ctx_ok=ok, ob=ob,
              MV=np.stack(laws['V'].M).astype(np.float32), MT=np.stack(laws['Th'].M).astype(np.float32))
    for nm, L in laws.items():
        for j, (v, fit) in enumerate(L.law):
            sv['v_%s_%d' % (nm, j)] = v; sv['fit_%s_%d' % (nm, j)] = np.array(fit if fit is not None else [np.nan, np.nan])
    np.savez(OUT + fid + '.npz', **sv)

if __name__ == '__main__':
    fids = sys.argv[1:] or sorted(os.path.basename(p) for p in glob.glob(LAB + '/data/f*'))
    for fid in fids:
        if os.path.exists(OUT + fid + '.npz'): continue
        t = time.time(); run(fid); print(fid, '%.1fs' % (time.time() - t), flush=True)
