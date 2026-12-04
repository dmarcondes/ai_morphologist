"""the self-contained operator against the development pipeline (m3 + layout), same constants at full precision:
python3 work/r2/pipe/check_port.py MODEL.py [every]"""
import os, sys, pickle, importlib.util, numpy as np
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']: os.environ[k]='1'
def load(path, name):
    sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sys.modules[name] = m; sp.loader.exec_module(m); return m
M = load(sys.argv[1], 'final_model'); m3 = load('work/r2/pipe/m3.py', 'm3'); lay = load('work/r2/pipe/layout.py', 'layout')
every = int(sys.argv[2]) if len(sys.argv) > 2 else 18
prior = pickle.load(open('work/r2/cache/prior_c8_A.pkl', 'rb')); LH = pickle.load(open('work/r2/cache/layout_c10_P.pkl', 'rb'))
P = dict(M.PARAMS); P['prior_a'] = prior['a']; P['prior_q'] = prior['q']; P['layout'] = dict(P['layout'], **LH)
cfg = dict(P=dict(norm_shown=True, tie_v=True, pred_r=True, map_obj=True, mines_rate=0.399 / 3.4, layout=LH, layout_grow=True), prior=prior, stages=1, level2=True, post=lay.post)
fids = sorted(os.listdir('data'))[::every]; mx = 0; nun = 0; n = 0
for f in fids:
    rgb = np.load('data/%s/rgb.npy' % f); lw = np.load('data/%s/lwir.npy' % f)
    A = M.detect(rgb, lw, P); B, _ = m3.detect(rgb, lw, cfg); B = B[B[:, 2] >= -5]
    for r in B:
        d = np.hypot(A[:, 0] - r[0], A[:, 1] - r[1]); j = np.argmin(d); n += 1
        if d[j] > 0.5: nun += 1
        else: mx = max(mx, abs(A[j, 2] - r[2]))
print('%d frames, %d objects with log-odds >= -5 in the pipeline: %d without a counterpart, max |difference of log-odds| %.2e' % (len(fids), n, nun, mx))
