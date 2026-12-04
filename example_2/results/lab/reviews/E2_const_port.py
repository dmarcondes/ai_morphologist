"""E2_const: run operators/final/model.py (PARAMS as delivered, rounded constants) on the dev frames and compare its
candidate table T, evidences U, candidate log-odds Lc and object log-odds with the pipeline runs whose outputs the
constants were estimated from (cache o3, runs c8_A and c10_P), and keep the candidate-level numbers needed for the
'3.4 candidates per mine' ratio. Writes only /tmp/revE2/const/port.pkl and port.txt.
python3 -B reviews/E2_const_port.py [every] [nproc]"""
import os, sys, pickle, importlib.util
for k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[k] = '1'
sys.dont_write_bytecode = True
import numpy as np, multiprocessing as mp
every = int(sys.argv[1]) if len(sys.argv) > 1 else 1; nproc = int(sys.argv[2]) if len(sys.argv) > 2 else 3
sp = importlib.util.spec_from_file_location('E2_final_model', 'operators/final/model.py'); M = importlib.util.module_from_spec(sp); sp.loader.exec_module(M)
def job(f):
    rgb = np.load('data/%s/rgb.npy' % f); lw = np.load('data/%s/lwir.npy' % f)
    out, info = M.detect(rgb, lw, M.PARAMS, True)
    return f, dict(T=info['T'].astype(np.float32), U=info['U'], Lc=info['Lc'], par=info['par'], ob=info['ob'], Ls=info['L_sensor'], out=out)
if __name__ == '__main__':
    fids = sorted(os.listdir('data'))[::every]
    with mp.get_context('fork').Pool(nproc) as p: R = dict(p.map(job, fids, chunksize=1))
    pickle.dump(R, open('/tmp/revE2/const/port.pkl', 'wb'))
    C = pickle.load(open('work/r2/cache/o3.pkl', 'rb'))['objs']
    A = pickle.load(open('work/r2/runs/c8_A/fit.pkl', 'rb'))['res']; B = pickle.load(open('work/r2/runs/c10_P/fit.pkl', 'rb'))['res']
    F = pickle.load(open('work/r2/runs/final_r2/full.pkl', 'rb'))
    dT = dUA = dUB = dLc = dLs = dLf = 0.0; nsh = 0; nside = 0; nside_ob = 0
    for f, r in R.items():
        pk = C[f]['pk']
        if pk.shape != r['T'].shape: nsh += 1; continue
        dT = max(dT, float(np.abs(pk - r['T']).max()))
        dUA = max(dUA, float(np.abs(A[f]['cand']['U'] - r['U']).max())); dUB = max(dUB, float(np.abs(B[f]['cand']['U'] - r['U']).max()))
        dLc = max(dLc, float(np.abs(B[f]['cand']['L'] - r['Lc']).max())); nside += int(((B[f]['cand']['L'] >= 0) != (r['Lc'] >= 0)).sum())
        o = np.argsort(-B[f]['L']); Lb = B[f]['L'][o]
        if len(Lb) == len(r['Ls']): dLs = max(dLs, float(np.abs(np.sort(Lb)[::-1] - np.sort(r['Ls'])[::-1]).max()))
        else: nside_ob += 1
        dLf = max(dLf, float(np.abs(np.sort(F[f]['L']) - np.sort(r['out'][:, 2])).max()) if len(F[f]['L']) == len(r['out']) else np.inf)
    txt = ['frames %d; candidate tables of different shape from cache o3: %d' % (len(R), nsh),
           'max |T_final - T_o3| = %.3g (float32 cast)' % dT,
           'max |U_final - U_c8_A| = %.3g ; max |U_final - U_c10_P| = %.3g' % (dUA, dUB),
           'max |Lc_final - Lc_c10_P| = %.3g ; candidates on different sides of 0: %d' % (dLc, nside),
           'sensor-only object log-odds: max |diff| (sorted) %.3g ; frames with different object count %d' % (dLs, nside_ob),
           'final answers vs work/r2/runs/final_r2/full.pkl: max |dL| (sorted) %.3g' % dLf]
    open('/tmp/revE2/const/port.txt', 'w').write('\n'.join(txt) + '\n'); print('\n'.join(txt))
