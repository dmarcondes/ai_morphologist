"""Reviewer M: is the weakest whitened colour channel mostly JPEG noise?  Measures per-channel noise share and 8x8
blockiness of the whitened channels, and reruns the final operator with `whiten` replaced by variants.
Read-only on the lab; outputs in /tmp/revM/.   usage: python3 reviews/m_whiten.py [--nproc 3]"""
import os
for k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[k] = '1'
import sys, json, glob, time, pickle, importlib.util, numpy as np
from multiprocessing import Pool
sys.path.insert(0, 'work/lib'); import evalmines

OUT = '/tmp/revM'; CACHE = OUT + '/whiten_cache'
VARIANTS = ['base', 'pc12', 'pc1', 'pc3', 'pc2', 'diag', 'raw', 'noiseaware']
CLASSES = ['at_plastic', 'at_metal', 'ap_plastic', 'ap_metal']; SESS = ['morning', 'noon', 'afternoon']

def load():
    spec = importlib.util.spec_from_file_location('final_model_m', 'operators/final/model.py')
    m = importlib.util.module_from_spec(spec); sys.modules['final_model_m'] = m; spec.loader.exec_module(m); return m

def pca(rgb):
    """exactly the lab's whiten(): mu, C from every 9th pixel; returns mu, eigenvalues (DEScending), U (columns matched)"""
    X = rgb.reshape(-1, 3).astype(np.float64); mu = X[::9].mean(0); C = np.cov(X[::9].T) + 1e-6 * np.eye(3)
    ev, U = np.linalg.eigh(C); o = np.argsort(-ev)
    return mu, ev[o], U[:, o]

def noise_sigma(y):
    d = y[:-1, :-1] - y[1:, :-1] - y[:-1, 1:] + y[1:, 1:]
    return 1.4826 * np.median(np.abs(d - np.median(d))) / 2.0

def blockiness(y):
    d2 = np.diff(y, axis=1) ** 2; j = np.arange(d2.shape[1])          # d2[:, j] = (Y[:, j+1]-Y[:, j])^2
    b = (j % 8) == 7                                                   # boundaries 7|8, 15|16, ...
    return d2[:, b].mean() / d2[:, ~b].mean()

def channel_stats(rgb):
    mu, ev, U = pca(rgb)
    Y = (rgb.astype(np.float64) - mu) @ (U / np.sqrt(ev))              # k = 0,1,2 : decreasing eigenvalue
    ns = []; bl = []; var = []
    for k in range(3):
        y = Y[..., k]; v = y.var(); var.append(v); ns.append(noise_sigma(y) ** 2 / v); bl.append(blockiness(y))
    # same indicators on raw R,G,B for reference
    X = rgb.astype(np.float64); nsr = [noise_sigma(X[..., c]) ** 2 / X[..., c].var() for c in range(3)]
    blr = [blockiness(X[..., c]) for c in range(3)]
    return dict(share=ev / ev.sum(), ns=np.array(ns), bl=np.array(bl), var=np.array(var), ns_rgb=np.array(nsr), bl_rgb=np.array(blr))

def make_whiten(name, st):
    """replacement for model.whiten; always returns HxWx3 float32 (missing channels = zeros: zero gradient/Hessian,
    so the structure-tensor sums in orientation_field/line_field are exactly the sums over the kept channels)"""
    def w(rgb):
        X = rgb.astype(np.float64)
        if name == 'raw': return X.astype(np.float32)
        if name == 'diag':
            Z = X.reshape(-1, 3)[::9]; return ((X - Z.mean(0)) / Z.std(0, ddof=1)).astype(np.float32)
        mu, ev, U = pca(rgb); Y = (X - mu) @ (U / np.sqrt(ev))
        if name == 'noiseaware': return (Y * np.sqrt(np.maximum(1 - st['ns'], 0))).astype(np.float32)
        keep = dict(pc12=[0, 1], pc1=[0], pc2=[1], pc3=[2])[name]
        out = np.zeros_like(Y); out[..., :len(keep)] = Y[..., keep]; return out.astype(np.float32)
    return w

_m = None
def work(fid):
    global _m
    if _m is None: _m = load()
    fn = '%s/%s.pkl' % (CACHE, fid)
    if os.path.exists(fn): return fid
    d = 'data/%s/' % fid; rgb = np.load(d + 'rgb.npy'); lw = np.load(d + 'lwir.npy')
    st = channel_stats(rgb); res = dict(stats=st, pred={}, t={})
    orig = _m.whiten
    for v in VARIANTS:
        _m.whiten = orig if v == 'base' else make_whiten(v, st)
        t0 = time.time(); ob = _m.detect(rgb, lw, _m.PARAMS); res['t'][v] = time.time() - t0; res['pred'][v] = ob
    _m.whiten = orig
    pickle.dump(res, open(fn + '.tmp', 'wb')); os.replace(fn + '.tmp', fn); return fid

def q(a): return '%.3f / %.3f / %.3f' % tuple(np.percentile(a, [25, 50, 75]))

if __name__ == '__main__':
    nproc = int(sys.argv[sys.argv.index('--nproc') + 1]) if '--nproc' in sys.argv else 3
    os.makedirs(CACHE, exist_ok=True)
    fids = sorted(os.path.basename(p) for p in glob.glob('data/f*'))
    with Pool(min(nproc, 3)) as p:
        for i, f in enumerate(p.imap_unordered(work, fids)): print(i, f, flush=True)
    R = {f: pickle.load(open('%s/%s.pkl' % (CACHE, f), 'rb')) for f in fids}
    tod = {f: json.load(open('data/%s/frame.json' % f))['time_of_day'] for f in fids}
    T = {f: np.load('data/%s/frame_target.npz' % f, allow_pickle=True) for f in fids}
    L = []
    L.append('# Reviewer M: whitening of the visible image (script reviews/m_whiten.py)\n')
    # ---- item 1
    L.append('## 1. Colour covariance and noise of the whitened channels\n')
    L.append('Eigen-decomposition exactly as in model.whiten (mean/cov from every 9th pixel, +1e-6 I); channels k=1..3 by '
             'decreasing eigenvalue. Noise share = (1.4826*MAD(diag 2nd difference)/2)^2 / var(Y_k) (var over the full '
             'frame; it is 1 to within subsampling, observed range %.4f..%.4f). Blockiness = mean (Y[:,j+1]-Y[:,j])^2 over '
             'j%%8==7 / same over other j (1 = no block structure). Cells: quartiles Q1 / median / Q3 over frames.\n'
             % (min(R[f]['stats']['var'].min() for f in fids), max(R[f]['stats']['var'].max() for f in fids)))
    L.append('| session (n) | quantity | k=1 | k=2 | k=3 |\n|---|---|---|---|---|')
    for s in SESS + ['all']:
        fs = [f for f in fids if s == 'all' or tod[f] == s]
        for key, lab in [('share', 'eigenvalue share of trace'), ('ns', 'noise share'), ('bl', 'blockiness'),
                         ('ns_rgb', 'noise share raw R,G,B (ref.)'), ('bl_rgb', 'blockiness raw R,G,B (ref.)')]:
            A = np.array([R[f]['stats'][key] for f in fs])
            L.append('| %s (%d) | %s | %s |' % (s, len(fs), lab, ' | '.join(q(A[:, k]) for k in range(3))))
    L.append('\n(for the raw-RGB reference rows, columns are R, G, B, not k=1..3)\n')
    np.savez(OUT + '/whiten_stats.npz', fids=np.array(fids), **{k: np.array([R[f]['stats'][k] for f in fids]) for k in R[fids[0]]['stats']})
    # ---- item 2
    L.append('## 2. Operator runs with whiten replaced\n')
    L.append('Variants: base = lab whiten; pc12 = whitened k=1,2, third channel set to 0; pc1 = k=1 only (others 0); '
             'pc3 = k=3 only; pc2 = k=2 only; diag = (X-mean_c)/sd_c per R,G,B (stats on every 9th pixel); raw = RGB as '
             'float32, no centring/scaling; noiseaware = Y_k*sqrt(max(1-noise_share_k,0)). Zero channels have zero '
             'derivatives, so statistics() (which loops over range(3)) sums exactly over the kept channels. Note: the '
             'gradient/line weights are rank-transformed per frame (rank01), so a global scale of the image is irrelevant; '
             'only relative channel weighting and rotation matter. Nothing else changed (PARAMS, thermal, context as in final).\n')
    st = {}; tab = []
    for v in VARIANTS:
        tot = dict(ap_miss=0, at_miss=0, fa=0); by = {s: dict(ap_miss=0, at_miss=0, fa=0) for s in SESS}
        rec = {(c, s): [0, 0] for c in CLASSES for s in SESS}; taken = {}
        for f in fids:
            ob = R[f]['pred'][v]; c = evalmines.count(ob[:, :3], 0.0, T[f]['boxes'], T[f]['classes'])
            for k in tot: tot[k] += c[k]; by[tod[f]][k] += c[k]
            for cl, tk in zip(T[f]['classes'], c['taken']): rec[(str(cl), tod[f])][0] += tk; rec[(str(cl), tod[f])][1] += 1
            taken[f] = c['taken']
        st[v] = dict(tot=tot, by=by, rec=rec, taken=taken)
        np.savez(OUT + '/pred_whiten_%s.npz' % v, **{f: R[f]['pred'][v] for f in fids})
    L.append('| variant | AP miss | AT miss | FA | total | morning (AP/AT/FA) | noon | afternoon | found->missed | missed->found | max s/frame |')
    L.append('|---|---|---|---|---|---|---|---|---|---|---|')
    for v in VARIANTS:
        t = st[v]['tot']; b = st[v]['by']
        fm = sum(int((st['base']['taken'][f] & ~st[v]['taken'][f]).sum()) for f in fids)
        mf = sum(int((~st['base']['taken'][f] & st[v]['taken'][f]).sum()) for f in fids)
        L.append('| %s | %d | %d | %d | %d | %s | %s | %s | %d | %d | %.1f |' % (v, t['ap_miss'], t['at_miss'], t['fa'], sum(t.values()),
                 *['%d/%d/%d' % (b[s]['ap_miss'], b[s]['at_miss'], b[s]['fa']) for s in SESS], fm, mf, max(R[f]['t'][v] for f in fids)))
    L.append('\nRecall by class x session (found/total):\n')
    L.append('| variant | ' + ' | '.join('%s %s' % (c, s[:4]) for c in CLASSES for s in SESS) + ' |')
    L.append('|---|' + '---|' * (len(CLASSES) * len(SESS)))
    for v in VARIANTS:
        L.append('| %s | ' % v + ' | '.join('%.3f (%d/%d)' % (st[v]['rec'][(c, s)][0] / max(st[v]['rec'][(c, s)][1], 1), *st[v]['rec'][(c, s)])
                                       for c in CLASSES for s in SESS) + ' |')
    open(OUT + '/whiten_tables.md', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
