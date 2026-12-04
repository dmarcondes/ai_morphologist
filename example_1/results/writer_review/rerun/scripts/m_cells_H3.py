"""m_cells: the score cells of particles.score (octave k in {0,1}, length L in {8,15,30}) and the crossing correction
(detect.second_fibre), measured on the 152 images of the run.

    PYTHONDONTWRITEBYTECODE=1 NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 \
    python3 -B writer/scripts/m_cells.py [operator_dir] [runs_dir] [data_dir] [out_txt] [n_proc]

Defaults: operator_dir = writer/operator, runs_dir = writer/work/runs/final, data_dir = data, out_txt = writer/work/m_cells.txt,
n_proc = 2. The operator's *.py are copied to writer/work/tmp_m_cells/op/ and imported from there. Per-woman results are
cached in writer/work/tmp_m_cells/cache/ (delete it to recompute).

How the grain table is obtained. For each image detect.grains(a, px) of the operator is called as is (it runs the front end
and the bodies, body.bodies, of the grains with W >= TB: that is how the per-grain columns G, body, sy, sx that
particles.objects needs are made); detect.second_fibre is wrapped (same function called, same return value) to record, at
each call (octave k, length L), the peak value W, the contrast before the correction W - gamma_L(peak) (the same expression
as in detect.grains) and l3. The returned table is the one particles.score / particles.objects receive (operator.analyse:
o, S, ib = objects(grains(a, px))). Check: particles.objects(table, geo) is compared with the saved o, S, ib of the run
(exact equality), and the recomputed geo['bodies'] with the saved one.
The table without the correction = the same table (same grains, same body / sy / sx / G columns, same geo) with T8, T15, T30
of the grains with W >= TB replaced by the recorded values before the correction; it goes through particles.objects (so the
tail fits N_c, b_c are those of the uncorrected contrasts). Bodies, groups and the time rules are not re-run for it.

(a) per cell, over the 152 images: N_c = number of grains of octave k with T_L >= T0 (as in particles.tail_fit; tail_fit
returns N = 1, b = b0 when there is none), b_image = max(median excess / ln 2, 0.25), w = tau^2 / (tau^2 + 1.44^2 / N),
b_c (tail_fit), b_c / b0; for S_c in {ln 7, 0, -3}: x* solving -ln_tail(x*, cell) - ln N_c = S_c (brentq; ln_tail decreasing),
T* = T0 + b_c x*, x_m = 0.5 (len(G_SHAPE[cell]) - 1), number of images with x* > x_m. Fine objects (ib < 0) with S >= ln 7:
best cell = the length of largest score in the object's octave (first in case of ties), x = (T_L - T0) / b_c.
(b) per image, grains with W >= TB of octaves 0-1 (those for which second_fibre is evaluated): share with l3 > 0, share with
T_L lowered by >= 1 noise unit (before - after >= 1), share with T30 >= T0 before and < T0 after; fine objects (ib < 0) with
S >= ln 7, >= 0, >= -3 with and without the correction, at paint (place within 6 px of mc_mask) / away (more than 8 px;
distance at the rounded place, as m_tissue.py). Women with targets: non-empty region_mask on a recent image.
Deterministic (no random numbers)."""
import os
for _v in ('NUMBA_NUM_THREADS', 'OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'):
    os.environ.setdefault(_v, '1')
os.environ.setdefault('PYTHONDONTWRITEBYTECODE', '1')
import sys, json, glob, pickle, shutil, math
import numpy as np
from scipy import ndimage as ndi
from scipy.optimize import brentq

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); WRITER = os.path.dirname(HERE); ROOT = os.path.dirname(WRITER)
TMP = '/lab_writer/writer_review/rerun/H3/tmp_m_cells'; OPC = os.path.join(TMP, 'op'); CACHE = os.path.join(TMP, 'cache')
NAMES = ('CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior')
L7 = math.log(7.0); D_AT = 6.0; D_AWAY = 8.0
SCS = (('ln7', L7), ('0', 0.0), ('-3', -3.0))
CELLS = [(k, j) for k in (0, 1) for j in range(3)]
det = par = None
REC = []
ARGS = {}


def load_op(opdir):
    global det, par
    os.makedirs(OPC, exist_ok=True)
    for f in glob.glob(os.path.join(opdir, '*.py')):
        shutil.copy(f, os.path.join(OPC, os.path.basename(f)))
    if OPC not in sys.path: sys.path.insert(0, OPC)
    import detect, particles
    det, par = detect, particles
    orig = detect.second_fibre

    def second_fibre(gam, py, px_, W):          # same call, same result; records W, the contrast before the correction, l3
        l3 = orig(gam, py, px_, W)
        REC.append((np.array(W, copy=True), np.array(W-gam[py, px_], copy=True), np.array(l3, copy=True)))
        return l3
    detect.second_fibre = second_fibre


def uncorrected(out, C):
    """the table with T_L before the correction for the grains with W >= TB; per octave the records (W, Tb, l3) per L."""
    u = out.copy(); per = {}; it = iter(REC); TL = ('T8', 'T15', 'T30'); ok = True
    for k in range(det.N_OCT):
        rows = np.nonzero(out[:, C['oct']] == k)[0]; nb = int((out[rows, C['W']] >= det.TB).sum())
        if not nb: continue
        r = rows[:nb]; per[k] = []
        for j, L in enumerate(TL):
            W, Tb, l3 = next(it)
            ok &= np.array_equal(W, out[r, C['W']])
            ok &= np.array_equal(np.maximum(Tb-l3, 0), out[r, C[L]])
            u[r, C[L]] = Tb; per[k].append((Tb.astype(np.float64), out[r, C[L]].copy(), l3.astype(np.float64)))
    rest = sum(1 for _ in it)
    return u, per, ok and rest == 0


def fine_counts(o, S, ib, dist):
    f = ib < 0
    yy = np.clip(np.rint(o[f, 0]).astype(int), 0, dist.shape[0]-1); xx = np.clip(np.rint(o[f, 1]).astype(int), 0, dist.shape[1]-1)
    d = dist[yy, xx]; s = S[f]; res = {}
    for nm, t in SCS:
        res[nm] = (int((s >= t).sum()), int(((s >= t) & (d <= D_AT)).sum()), int(((s >= t) & (d > D_AWAY)).sum()))
    return res


def do_woman(w):
    cf = os.path.join(CACHE, w+'.pkl')
    if os.path.exists(cf): return pickle.load(open(cf, 'rb'))
    runs, data = ARGS['runs'], ARGS['data']
    I = pickle.load(open(os.path.join(runs, w, 'internals.pkl'), 'rb'))
    C = {c: i for i, c in enumerate(json.load(open(os.path.join(runs, 'columns.json')))['COLS'])}
    assert all(C[c] == det.C[c] for c in det.COLS), 'column layout of the run differs from detect.COLS'
    tg = {n: np.load(os.path.join(data, w, n+'_target.npz')) for n in NAMES}
    has_t = any(tg[n]['region_mask'].any() for n in NAMES if 'recent' in n)
    out = []
    for n in NAMES:
        if n not in I: continue
        a = np.load(os.path.join(data, w, n+'.npy')); px = json.load(open(os.path.join(data, w, n+'.json')))['pixel_size_mm']
        REC.clear()
        gr, geo = det.grains(a, px=px)
        gu, per, rec_ok = uncorrected(gr, C)
        sv = I[n]
        o1, S1, ib1 = par.objects(gr, geo)
        same = (o1.shape == sv['o'].shape and np.array_equal(o1, sv['o']) and np.array_equal(S1, sv['S']) and np.array_equal(ib1, sv['ib']))
        same_b = geo['bodies'].shape == sv['geo']['bodies'].shape and np.array_equal(geo['bodies'], sv['geo']['bodies'])
        o0, S0, ib0 = par.objects(gu, geo)
        mc = tg[n]['mc_mask']
        dist = ndi.distance_transform_edt(~mc) if mc.any() else np.full(mc.shape, np.inf)
        # tail fits, as particles.score / tail_fit, with the intermediate quantities
        fits = {}
        for (k, j) in CELLS:
            v = gr[gr[:, C['oct']] == k, C[('T8', 'T15', 'T30')[j]]]
            e = v[v >= par.T0]-par.T0; b0, tau = par.B_PRIOR[(k, j)]
            N, b = par.tail_fit(v, (k, j))
            if len(e):
                bi = max(np.median(e)/np.log(2), 0.25); wgt = tau*tau/(tau*tau+1.44**2/len(e))
            else:
                bi = np.nan; wgt = 0.0
            fits[(k, j)] = dict(ne=len(e), N=N, bi=bi, w=wgt, b=b, b0=b0)
        _, sf = par.score(gr)
        fits_ok = all(sf[(k, ('T8', 'T15', 'T30')[j])] == (fits[(k, j)]['N'], fits[(k, j)]['b']) for (k, j) in CELLS)
        # best cell of the fine objects with S >= ln 7 (saved run)
        oS, SS, ibS = sv['o'], sv['S'], sv['ib']
        best = []
        for i in np.nonzero((ibS < 0) & (SS >= L7))[0]:
            k = int(oS[i, C['oct']]); sc = []; xs = []
            for j in range(3):
                f_ = fits[(k, j)]; x = (oS[i, C[('T8', 'T15', 'T30')[j]]]-par.T0)/f_['b']; xs.append(x)
                sc.append(float(-par.ln_tail(x, (k, j))-np.log(f_['N'])))
            jb = int(np.argmax(sc))
            best.append((k, jb, xs[jb], par.G_STEP*(len(par.G_SHAPE[(k, jb)])-1), sc[jb], float(SS[i])))
        # crossing correction on the grains with W >= TB of octaves 0-1
        cross = {}
        for k in (0, 1):
            if k not in per:
                cross[k] = dict(nb=0); continue
            Tb = np.array([p[0] for p in per[k]]).T; Ta = np.array([p[1] for p in per[k]]).T; l3 = np.array([p[2] for p in per[k]]).T
            cross[k] = dict(nb=len(Tb), l3pos=(l3 > 0).sum(0), drop1=((Tb-Ta) >= 1).sum(0),
                            t30fall=int(((Tb[:, 2] >= par.T0) & (Ta[:, 2] < par.T0)).sum()), t30ab=int((Tb[:, 2] >= par.T0).sum()))
        fits_u = {}
        _, sfu = par.score(gu)
        for (k, j) in CELLS: fits_u[(k, j)] = sfu[(k, ('T8', 'T15', 'T30')[j])]
        out.append(dict(w=w, n=n, recent='recent' in n, has_t=has_t, same=same, same_b=same_b, rec_ok=rec_ok, fits_ok=fits_ok,
                        nobj=len(o1), nobj_saved=len(sv['o']), fits=fits, fits_u=fits_u, best=best, cross=cross,
                        cnt1=fine_counts(o1, S1, ib1, dist), cnt0=fine_counts(o0, S0, ib0, dist), painted=bool(mc.any())))
        print(w, n, 'reproduced' if same else 'DIFFERENT', 'rec_ok' if rec_ok else 'REC MISMATCH', flush=True)
    os.makedirs(CACHE, exist_ok=True)
    pickle.dump(out, open(cf, 'wb'))
    return out


def init(opdir, runs, data):
    ARGS.update(runs=runs, data=data); load_op(opdir)


# ------------------------------------------------------------------------------------------------ summary
LINES = []


def P(*a):
    s = ' '.join(str(x) for x in a); LINES.append(s); print(s, flush=True)


QS = (0, 5, 25, 50, 75, 95, 100)


def qline(v, fmt='{:.3f}'):
    v = np.asarray(v, float); v = v[np.isfinite(v)]
    if not len(v): return 'n/a'
    return ' '.join(fmt.format(x) for x in np.percentile(v, QS)) + f'  (n={len(v)})'


def xstar(N, cell, Sc):
    """-ln_tail(x, cell) - ln N = Sc  <=>  ln_tail(x, cell) = -(Sc + ln N)."""
    tgt = -(Sc+np.log(N))
    f = lambda x: float(par.ln_tail(x, cell))-tgt
    return brentq(f, -100.0, 1000.0, xtol=1e-10)


def mse(v):
    v = np.asarray(v, float)
    return f'{v.mean():.2f} +- {v.std(ddof=1)/np.sqrt(len(v)):.2f}' if len(v) > 1 else f'{v.mean():.2f}'


def summary(res, out_txt, args):
    P(f'm_cells.py: operator {args[0]}, runs {args[1]}, data {args[2]}')
    n = len(res)
    P(f'images: {n}; women: {len(set(r["w"] for r in res))}; women with targets (non-empty region_mask on a recent image): '
      f'{len(set(r["w"] for r in res if r["has_t"]))}')
    P('')
    P('== check ==')
    P(f'particles.objects(recomputed grain table, geo) equal (exactly: o, S, ib) to the saved object table: {sum(r["same"] for r in res)} / {n} images')
    P(f'recomputed geo["bodies"] equal to the saved one: {sum(r["same_b"] for r in res)} / {n}; recorded contrasts before the correction '
      f'consistent with the table (W equal, max(Tb - l3, 0) == T_L for all grains with W >= TB, all calls accounted): {sum(r["rec_ok"] for r in res)} / {n}; '
      f'tail_fit values recomputed here == particles.score fits: {sum(r["fits_ok"] for r in res)} / {n}')
    bad = [(r['w'], r['n'], r['nobj'], r['nobj_saved']) for r in res if not r['same']]
    if bad: P('images not reproduced (w, image, objects recomputed, saved):', bad)
    P('')
    P('== (a) cells: per image, quantiles over the images (min, 5, 25, 50, 75, 95, max %) ==')
    TLn = ('8', '15', '30')
    for (k, j) in CELLS:
        cell = (k, j); F = [r['fits'][cell] for r in res]; b0, tau = par.B_PRIOR[cell]
        xm = par.G_STEP*(len(par.G_SHAPE[cell])-1)
        P(f'-- cell octave {k}, L = {TLn[j]}: b0 = {b0}, tau = {tau}, table of {len(par.G_SHAPE[cell])} values, last abscissa x_m = {xm:.1f}')
        ne = np.array([f['ne'] for f in F]); P(f'   N_c (T_L >= T0)        : {qline(ne, "{:.0f}")}; images with N_c = 0: {(ne == 0).sum()}')
        P(f'   b_image                : {qline([f["bi"] for f in F])}; images at the floor 0.25: {sum(1 for f in F if f["bi"] == 0.25)}')
        P(f'   w                      : {qline([f["w"] for f in F], "{:.4f}")}')
        P(f'   b_c                    : {qline([f["b"] for f in F])}')
        P(f'   b_c / b0               : {qline([f["b"]/b0 for f in F])}')
        for nm, Sc in SCS:
            xs = np.array([xstar(f['N'], cell, Sc) for f in F]); Ts = par.T0+np.array([f['b'] for f in F])*xs
            P(f'   S_c = {nm:>3}: x*           : {qline(xs)}')
            P(f'              T* = T0+b_c x*: {qline(Ts)}; images with x* > x_m: {(xs > xm).sum()} / {n}')
    B = [b for r in res for b in r['best']]
    nb_ = len(B); ext = sum(1 for b in B if b[2] > b[3])
    P(f'fine objects (ib < 0) of the saved runs with S >= ln 7: {nb_}; best cell with x > x_m: {ext} ({100*ext/max(nb_, 1):.1f} %); '
      f'max |S recomputed from the best cell - saved S| = {max(abs(b[4]-b[5]) for b in B) if B else 0:.2g}')
    for (k, j) in CELLS:
        bb = [b for b in B if (b[0], b[1]) == (k, j)]
        if bb: P(f'   best cell octave {k}, L = {TLn[j]}: {len(bb)} objects, x > x_m: {sum(1 for b in bb if b[2] > b[3])}; '
                 f'x quantiles {qline([b[2] for b in bb], "{:.2f}")}')
    P('')
    P('== (b) crossing correction (detect.second_fibre), grains with W >= TB = 4 ==')
    for ks in ((0,), (1,), (0, 1)):
        nbs = np.array([sum(r['cross'][k]['nb'] for k in ks) for r in res])
        P(f'-- octave(s) {ks}: grains evaluated per image: {qline(nbs, "{:.0f}")}; total {nbs.sum()}')
        tot = max(nbs.sum(), 1); ok = nbs > 0
        for j in range(3):
            l3p = np.array([sum(r['cross'][k]['l3pos'][j] for k in ks if r['cross'][k]['nb']) for r in res])
            d1 = np.array([sum(r['cross'][k]['drop1'][j] for k in ks if r['cross'][k]['nb']) for r in res])
            P(f'   L = {TLn[j]:>2}: share with l3 > 0: pooled {l3p.sum()/tot:.3f}, per image {qline(l3p[ok]/nbs[ok])}')
            P(f'          share lowered by >= 1 unit: pooled {d1.sum()/tot:.3f}, per image {qline(d1[ok]/nbs[ok])}')
        fa = np.array([sum(r['cross'][k]['t30fall'] for k in ks if r['cross'][k]['nb']) for r in res])
        ab = np.array([sum(r['cross'][k]['t30ab'] for k in ks if r['cross'][k]['nb']) for r in res])
        P(f'   T30 from >= T0 to < T0: pooled {fa.sum()} / {nbs.sum()} = {fa.sum()/tot:.3f} of the grains evaluated '
          f'({fa.sum()} / {ab.sum()} = {fa.sum()/max(ab.sum(), 1):.3f} of those with T30 >= T0 before); per image share {qline(fa[ok]/nbs[ok])}')
    P(f'-- tail fits without the correction vs with (per image, all {n} images):')
    for (k, j) in CELLS:
        Nr = np.array([r['fits_u'][(k, j)][0]/r['fits'][(k, j)]['N'] for r in res]); br = np.array([r['fits_u'][(k, j)][1]/r['fits'][(k, j)]['b'] for r in res])
        P(f'   octave {k}, L = {TLn[j]:>2}: N_c(uncorr)/N_c(corr) {qline(Nr)}; b_c(uncorr)/b_c(corr) {qline(br, "{:.4f}")}')
    P('-- fine objects (ib < 0): counts with the correction (as the operator) / without; all, at paint (<= 6 px), away (> 8 px)')
    sets = (('all images', lambda r: True), ('recent', lambda r: r['recent']), ('prior', lambda r: not r['recent']))
    for nm, Sc in SCS:
        for sn, fsel in sets:
            rr = [r for r in res if fsel(r)]
            c1 = np.array([r['cnt1'][nm] for r in rr]).sum(0); c0 = np.array([r['cnt0'][nm] for r in rr]).sum(0)
            P(f'   S >= {nm:>3}, {sn:<10} ({len(rr):3d} images): with {c1[0]:6d} (paint {c1[1]:5d}, away {c1[2]:6d})   '
              f'without {c0[0]:6d} (paint {c0[1]:5d}, away {c0[2]:6d})')
    P('-- per image, mean +- s.e. over the images of the women without targets')
    for nm, Sc in SCS:
        for sn, fsel in sets:
            rr = [r for r in res if fsel(r) and not r['has_t']]
            if not rr: P(f'   S >= {nm:>3}, {sn:<10} (no images)'); continue
            c1 = np.array([r['cnt1'][nm] for r in rr]); c0 = np.array([r['cnt0'][nm] for r in rr])
            P(f'   S >= {nm:>3}, {sn:<10} ({len(rr):3d} images): with all {mse(c1[:, 0])}, paint {mse(c1[:, 1])}, away {mse(c1[:, 2])}   '
              f'without all {mse(c0[:, 0])}, paint {mse(c0[:, 1])}, away {mse(c0[:, 2])}')
    open(out_txt, 'w').write('\n'.join(LINES)+'\n')


def main():
    a = sys.argv[1:]
    opdir = os.path.abspath(a[0]) if len(a) > 0 else os.path.join(WRITER, 'operator')
    runs = os.path.abspath(a[1]) if len(a) > 1 else os.path.join(WRITER, 'work', 'runs', 'final')
    data = os.path.abspath(a[2]) if len(a) > 2 else os.path.join(ROOT, 'data')
    out_txt = os.path.abspath(a[3]) if len(a) > 3 else os.path.join(WRITER, 'work', 'm_cells.txt')
    npr = int(a[4]) if len(a) > 4 else 2
    women = sorted(os.path.basename(d) for d in glob.glob(os.path.join(runs, 'w*')) if os.path.isdir(d))
    init(opdir, runs, data)
    if npr > 1:
        import multiprocessing as mp
        with mp.get_context('fork').Pool(min(npr, 2), maxtasksperchild=4) as pool:
            res = [x for o in pool.imap(do_woman, women) for x in o]
    else:
        res = [x for w in women for x in do_woman(w)]
    summary(res, out_txt, (opdir, runs, data))


if __name__ == '__main__':
    main()
