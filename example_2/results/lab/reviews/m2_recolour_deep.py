"""Referee M2, recolour: one level down on the frames with the largest increase of false answers under A.
usage: python3 m2_recolour_deep.py N   (N frames, default 6) -> /tmp/revM2/recolour/deep.pkl and markdown on stdout"""
import os, sys
for k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[k] = '1'
import pickle, numpy as np
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m2_recolour_run as RR
M, EV, TS = RR.M, RR.EV, RR.TS; P = M.PARAMS; OUT = RR.OUT

def noise_share(im):
    """whitened channels (ascending eigenvalue): var(second difference along rows)/6 / var(channel)"""
    Y = M.whiten(im).astype(np.float64)
    return np.array([np.var(np.diff(Y[..., c], 2, axis=1)) / 6 / np.var(Y[..., c]) for c in range(3)])

def L_fixed(U, band, par):
    """sensor log-odds of the candidates under FIXED mixture parameters (same formulas as model.em)"""
    nb = len(P['bands']); a, q, pi = par['a'], par['q'], par['pi']; um = np.zeros((nb, U.shape[1]))
    for b in range(nb):
        if (band == b).any(): um[b] = -np.log(np.maximum((U[band == b] > 0).mean(0), 1e-6))
    E = np.maximum(U - um[band], 0.0); qq = q[band]
    shown = np.where(U > 0, qq * a * np.exp(np.clip((1 - a) * E + um[band], -60, 60)), 0.0)
    pr = pi[band]; return np.log(shown + (1 - qq)).sum(1) + np.log(pr / (1 - pr))

def finish(T, Lc, shape, use_spacing=True):
    ob, _ = M.objects(T[:, :3], Lc, P['link'], T[:, 3])
    if use_spacing: L, d0 = M.spacing(ob[:, 0], ob[:, 1], ob[:, 2], shape, P['layout'])
    else: L, d0 = ob[:, 2].copy(), None
    return np.column_stack([ob[:, 0], ob[:, 1], L]), ob[:, 2], d0

def one(fid):
    rgb, lw, boxes, classes, _ = TS.load(fid); r = {}
    for v in ['dev', 'A']:
        im = rgb if v == 'dev' else TS.visible('vis_green', rgb)
        out, info = M.detect(im, lw, return_all=True)
        X = im.reshape(-1, 3).astype(np.float64)[::9]
        r[v] = dict(out=out, info=info, cov_ev=np.linalg.eigvalsh(np.cov(X.T) + 1e-6 * np.eye(3)), noise=noise_share(im))
    # counterfactual: evidences of run X, mixture parameters of run Y (fixed), with / without the spacing law
    cf = {}
    for xu in ['dev', 'A']:
        T = r[xu]['info']['T']; U = r[xu]['info']['U']; band = T[:, 4].astype(int)
        for yp in ['dev', 'A']:
            Lc = r[xu]['info']['Lc'] if xu == yp else L_fixed(U, band, r[yp]['info']['par'])
            for sp in [False, True]:
                out, Ls, d0 = finish(T, Lc, rgb.shape[:2], sp); c = EV.count(out, 0.0, boxes, classes)
                cf[(xu, yp, sp)] = (c['ap_miss'], c['at_miss'], c['fa'])
    y = RR.affine(rgb.astype(np.float64)); clipm = ((y < -0.5) | (y >= 255.5)).any(2)
    from scipy import ndimage as ndi
    r['dist_clip'] = ndi.distance_transform_edt(~clipm) if clipm.any() else np.full(clipm.shape, np.inf)
    r['n_clip'] = int(clipm.sum())
    # clip error expressed in the whitened coordinates of the float map (B): per whitened channel, at clipped pixels
    X = y.reshape(-1, 3); mu = X[::9].mean(0); C = np.cov(X[::9].T) + 1e-6 * np.eye(3); ev, U = np.linalg.eigh(C); Wm = U / np.sqrt(ev)
    e = ((np.clip(np.round(y), 0, 255) - y).reshape(-1, 3) @ Wm)[clipm.ravel()]
    r['clip_err_white'] = np.abs(e).max(0) if len(e) else np.zeros(3); r['clip_err_white_med'] = np.median(np.abs(e), 0) if len(e) else np.zeros(3)
    r['cf'] = cf; r['boxes'] = boxes; r['classes'] = classes
    return fid, r

if __name__ == '__main__':
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    base = pickle.load(open(OUT + '/dev.pkl', 'rb')); A = pickle.load(open(OUT + '/A.pkl', 'rb')); fids = sorted(A)
    dFA = np.array([A[f]['counts'][2] - base[f]['counts'][2] for f in fids]); top = [fids[i] for i in np.argsort(-dFA, kind='stable')[:N]]
    with Pool(3) as pool: R = dict(pool.map(one, top, chunksize=1))
    pickle.dump(R, open(OUT + '/deep.pkl', 'wb'))
    print('## Frames with the largest increase in false answers under A\n')
    print('| frame | run | triple | cov eigenvalues (grey^2) | noise share in whitened ch. (weak..strong) | candidates | a (V, Th) | q_V | q_Th (bands) | pi (bands) | lam | anchors | d0 |')
    print('|---|---|---|---|---|---|---|---|---|---|---|---|---|')
    for f in top:
        for v in ['dev', 'A']:
            x = R[f][v]; info = x['info']; p = info['par']; c = EV.count(x['out'], 0.0, R[f]['boxes'], R[f]['classes'])
            print('| %s | %s | %d / %d / %d | %s | %s | %d | %.3f, %.3f | %.2f | %s | %s | %.1f | %d | %s |' % (
                f, v, c['ap_miss'], c['at_miss'], c['fa'], ', '.join('%.1f' % e for e in x['cov_ev']), ', '.join('%.3f' % e for e in x['noise']),
                len(info['T']), p['a'][0], p['a'][1], p['q'][0, 0], ', '.join('%.2f' % e for e in p['q'][:, 1]),
                ', '.join('%.4f' % e for e in p['pi']), p['lam'], int((info['L_sensor'] >= 0).sum()),
                'None' if info['d0'] is None else '%.1f' % info['d0']))
    print('\n## New false answers under A (no false answer of the unmodified run within 4 px)\n')
    print('| frame | FA dev | FA A | new FA | of which L_sensor < 0 (spacing law) | L_sensor >= 0 | median L_sensor of the new FA | dev log-odds at same place (nearest object <= 4 px; L_sensor) |')
    print('|---|---|---|---|---|---|---|---|')
    tot = np.zeros(3, int)
    for f in top:
        res = {}
        for v in ['dev', 'A']:
            x = R[f][v]; out = x['out']; c = EV.count(out, 0.0, R[f]['boxes'], R[f]['classes']); k = len(c['kept'])
            fa = np.nonzero(c['assign'] < 0)[0]; res[v] = (out, x['info']['L_sensor'], fa)
        od, Ld, fad = res['dev']; oa, La, faa = res['A']
        new = [i for i in faa if not len(fad) or np.hypot(od[fad, 0] - oa[i, 0], od[fad, 1] - oa[i, 1]).min() > 4]
        neg = sum(La[i] < 0 for i in new); tot += [len(new), neg, len(new) - neg]
        devL = []
        for i in new:
            d = np.hypot(od[:, 0] - oa[i, 0], od[:, 1] - oa[i, 1]); j = np.argmin(d)
            devL.append('%.1f' % Ld[j] if d[j] <= 4 else 'none')
        print('| %s | %d | %d | %d | %d | %d | %s | %s |' % (f, len(fad), len(faa), len(new), neg, len(new) - neg,
              '%.2f' % np.median(La[new]) if new else '-', ', '.join(devL)))
    print('| total | | | %d | %d | %d | | |' % tuple(tot))
    print('\n## Distance of answers to the nearest clipped pixel of the lab map (px)\n')
    print('| frame | clipped pixels | clip error in whitened units, median / max (weak..strong channel) | new FA of A: distances | FA of dev kept in A: distances | all answers of A: median distance |')
    print('|---|---|---|---|---|---|')
    for f in top:
        Dm = R[f]['dist_clip']; outs = {}
        for v in ['dev', 'A']:
            out = R[f][v]['out']; c = EV.count(out, 0.0, R[f]['boxes'], R[f]['classes']); outs[v] = (out, np.nonzero(c['assign'] < 0)[0], len(c['kept']))
        (od, fad, _), (oa, faa, ka) = outs['dev'], outs['A']
        new = [i for i in faa if not len(fad) or np.hypot(od[fad, 0] - oa[i, 0], od[fad, 1] - oa[i, 1]).min() > 4]
        old = [i for i in faa if i not in new]
        dd = lambda o, ii: ', '.join('%.0f' % Dm[int(round(o[i, 0])), int(round(o[i, 1]))] for i in ii)
        print('| %s | %d | %s / %s | %s | %s | %.0f |' % (f, R[f]['n_clip'], ', '.join('%.1f' % v for v in R[f]['clip_err_white_med']), ', '.join('%.1f' % v for v in R[f]['clip_err_white']),
              dd(oa, new), dd(oa, old), np.median([Dm[int(round(oa[i, 0])), int(round(oa[i, 1]))] for i in range(ka)]) if ka else np.nan))
    print('\n## Counterfactual: evidences U of one run, mixture parameters of the other (fixed), spacing law on/off (summed over the frames)\n')
    print('| evidences from | parameters from | sensors only | with spacing law |')
    print('|---|---|---|---|')
    for xu in ['dev', 'A']:
        for yp in ['dev', 'A']:
            s0 = np.sum([R[f]['cf'][(xu, yp, False)] for f in top], 0); s1 = np.sum([R[f]['cf'][(xu, yp, True)] for f in top], 0)
            print('| %s | %s | %d / %d / %d | %d / %d / %d |' % (xu, yp, *s0, *s1))
