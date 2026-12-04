"""Run the final model file on the dev frames (images -> answers, the whole operator) and keep what the tables need,
in the format of work/r3/lab.py.   python3 work/r3/final/final_run.py MODEL.py NAME [nproc]
-> work/r3/runs/NAME/{full.pkl, dev.npz}; prints the triple, by session, and the comparison with round 2."""
import os, sys, time, pickle
for k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[k] = '1'
import numpy as np, multiprocessing as mp
ROOT = '/lab'; sys.path.insert(0, ROOT + '/work/r3'); import lab
path, name = os.path.abspath(sys.argv[1]), sys.argv[2]; nproc = int(sys.argv[3]) if len(sys.argv) > 3 else 6
def job(f):
    M = lab.model(path); d = ROOT + '/data/' + f; rgb = np.load(d + '/rgb.npy'); lw = np.load(d + '/lwir.npy'); t = time.time()
    out, info = M.detect(rgb, lw, M.PARAMS, True); dt = time.time() - t; T = info['T']; dec = info['decider']
    return f, dict(y=out[:, 0], x=out[:, 1], L=out[:, 2], L_sensor=info['L_sensor'], r=info['r'], band=T[dec, 4].astype(int), stat=T[dec, 3].astype(int), U=info['U'][dec],
                   par=info['par'], khat=None, spacing=dict(applied=info['d0'] is not None, d0=info['d0'], p_pattern=info.get('p_pattern')), obj=info['obj'], seconds=dt,
                   cand=dict(L=info['Lc'], U=info['U'], owner_rank=np.argsort(info['order'])[info['owner']], y=T[:, 0], x=T[:, 1], r=T[:, 2], stat=T[:, 3].astype(int), band=T[:, 4].astype(int), own=None))
if __name__ == '__main__':
    with mp.get_context('fork').Pool(nproc) as p: res = dict(p.map(job, lab.FIDS, chunksize=2))
    lab.save(res, name); E = lab.errors(res); Es = lab.errors(res, 'L_sensor'); out = []
    out.append('%s: sensors only %s (%d) [%s]' % (name, lab.triple(Es), Es.sum(), lab.by_session(Es)))
    out.append('%s: final %s (%d) [%s]; frames with a main group of anchors %d, of which P(pattern) > 1/2 in %d' % (name, lab.triple(E), E.sum(), lab.by_session(E), sum(r['spacing']['applied'] for r in res.values()), sum((r['spacing'].get('p_pattern') or 0) > 0.5 for r in res.values())))
    s = np.array([r['seconds'] for r in res.values()]); out.append('seconds per frame (with %d processes): median %.1f, max %.1f' % (nproc, np.median(s), s.max()))
    print('\n'.join(out)); open(ROOT + '/work/r3/tables/final_run_%s.txt' % name, 'w').write('\n'.join(out) + '\n')
