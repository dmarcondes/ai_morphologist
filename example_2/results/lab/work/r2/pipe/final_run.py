"""Run a self-contained operator model (MODEL.py with detect(rgb, lwir, P, return_all=True)) on the dev frames and
keep everything the tables need.   python3 work/r2/pipe/final_run.py MODEL.py NAME [nproc]
-> work/r2/runs/NAME/dev.npz (rows y, x, score per frame; threshold 0), work/r2/runs/NAME/full.pkl
   full.pkl: {fid: dict(y, x, L, L_sensor, r, band, U (founder's evidences), par, d0, seconds)}"""
import os, sys, time, pickle, importlib.util
for k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[k] = '1'
import numpy as np, multiprocessing as mp
path, name = sys.argv[1], sys.argv[2]; nproc = int(sys.argv[3]) if len(sys.argv) > 3 else 4
def load():
    sp = importlib.util.spec_from_file_location('final_model_run', path); m = importlib.util.module_from_spec(sp); sys.modules[sp.name] = m; sp.loader.exec_module(m); return m
M = None
def job(f):
    global M
    if M is None: M = load()
    rgb = np.load('data/%s/rgb.npy' % f); lw = np.load('data/%s/lwir.npy' % f); t = time.time()
    out, info = M.detect(rgb, lw, M.PARAMS, True); dt = time.time() - t; T = info['T']; fo = info['founder']
    return f, dict(y=out[:, 0], x=out[:, 1], L=out[:, 2], L_sensor=info['L_sensor'], r=T[fo, 2], band=T[fo, 4].astype(int), stat=T[fo, 3].astype(int),
                   U=info['U'][fo], par=info['par'], d0=info['d0'], seconds=dt, extra={k: v for k, v in info.items() if k in ('scale', 'shift')})
if __name__ == '__main__':
    fids = sorted(os.listdir('data'))
    with mp.get_context('fork').Pool(nproc) as p: res = dict(p.map(job, fids, chunksize=2))
    os.makedirs('work/r2/runs/' + name, exist_ok=True)
    np.savez('work/r2/runs/%s/dev.npz' % name, **{f: np.column_stack([r['y'], r['x'], r['L']]) for f, r in res.items()}, **{f + '_thr': np.array(0.0) for f in res})
    pickle.dump(res, open('work/r2/runs/%s/full.pkl' % name, 'wb'))
    sys.path.insert(0, 'work/r2/pipe'); import run3
    txt, pred, lab = run3.evaluate(res); print(txt); open('work/r2/runs/%s/report.txt' % name, 'w').write(txt + '\n')
    pickle.dump(lab, open('work/r2/runs/%s/labels.pkl' % name, 'wb'))
    print('seconds per frame: median %.1f max %.1f' % (np.median([r['seconds'] for r in res.values()]), max(r['seconds'] for r in res.values())))
