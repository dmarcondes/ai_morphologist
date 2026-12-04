"""Part 2 runner: every variant of the visible statistic on frames chunk::nchunks. Thermal stack computed once per frame.
Output /tmp/revM2/ringlr/runs/<id>.pkl = {variant: (out rows y,x,L ; sensor rows y,x,L_sensor)}"""
import os
for k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[k] = '1'
import sys, pickle, time, importlib.util, numpy as np
LAB = '/lab'; OUT = '/tmp/revM2/ringlr'
sp = importlib.util.spec_from_file_location('m2', LAB + '/reviews/m2_ringlr_model.py'); M = importlib.util.module_from_spec(sp); sp.loader.exec_module(M)

def session(fi): return 0 if fi <= 75 else (1 if fi <= 158 else 2)
VARIANTS = [('REF', 'ref', None), ('L0', 'L0', None), ('H1', 'H1', 'pooled'), ('H1E', 'H1E', 'pooled'), ('H12E', 'H12E', 'pooled'),
            ('H1E_x', 'H1E', 'excl')]

def main(chunk, nch, only=None, step=1):
    os.makedirs(f'{OUT}/runs', exist_ok=True)
    for i in list(range(1, 218, step))[chunk::nch]:
        f = 'f%04d' % i; dst = f'{OUT}/runs/{f}.pkl'
        res = pickle.load(open(dst, 'rb')) if os.path.exists(dst) else {}
        todo = [v for v in VARIANTS if (not only or v[0] in only) and v[0] not in res]
        if not todo: continue
        rgb = np.load(f'{LAB}/data/{f}/rgb.npy'); lw = np.load(f'{LAB}/data/{f}/lwir.npy'); t0 = time.time()
        Th = M.thermal_stat(rgb, lw, M.PARAMS)
        for name, form, tab in todo:
            P = dict(M.PARAMS); P['vis_form'] = form; P['_Th'] = Th
            if tab == 'pooled': P['vis_table'] = f'{OUT}/vis_pooled.npz'
            elif tab == 'excl': P['vis_table'] = f'{OUT}/vis_excl{session(i)}.npz'
            out, info = M.detect(rgb, lw, P, return_all=True)
            res[name] = (out.astype(np.float64), np.column_stack([info['ob'][:, 0], info['ob'][:, 1], info['L_sensor']]))
        pickle.dump(res, open(dst + '.tmp', 'wb')); os.replace(dst + '.tmp', dst)
        print(f, '%.1fs' % (time.time() - t0), flush=True)

if __name__ == '__main__':
    main(int(sys.argv[1]), int(sys.argv[2]), sys.argv[3].split(',') if len(sys.argv) > 3 else None, int(sys.argv[4]) if len(sys.argv) > 4 else 1)
