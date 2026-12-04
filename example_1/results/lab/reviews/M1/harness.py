# Reviewer M, round 1. harness.py <operator_dir> <out.json> [--detect] [--procs N]
# Runs a (possibly modified) copy of the lab's operator on the 38 women and counts the four error kinds as PROBLEM.md does.
# Without --detect the grain tables come from /tmp/reviewM/cache (built by cache_grains.py with the DELIVERED detect.py), so only
# what is downstream of detect.grains (particles, groups, time, views, decision) is taken from <operator_dir>.
# With --detect the grains are recomputed with <operator_dir>/detect.py (slow).
# Region centroids are the (cy, cx) of operator.answer (the lab checked that the drawn disc has the same centroid to 0.07 px).
# Output json: counts, per-woman details, and every recent group with its scores.
import sys, os, json, pickle, importlib.util, argparse
import numpy as np
from multiprocessing import Pool
from scipy import ndimage as ndi
LAB = '/lab'; CACHE = '/tmp/reviewM/cache'
IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']; WOMEN = [f'w{i:02d}' for i in range(1, 39)]
ap = argparse.ArgumentParser(); ap.add_argument('opdir'); ap.add_argument('out'); ap.add_argument('--detect', action='store_true')
ap.add_argument('--procs', type=int, default=4); A = ap.parse_args()


def load_op():
    sys.path.insert(0, A.opdir)
    spec = importlib.util.spec_from_file_location('op_under_test', os.path.join(A.opdir, 'operator.py'))
    op = importlib.util.module_from_spec(spec); spec.loader.exec_module(op); return op


def one(w):
    op = load_op(); res = {}; px = {}; vr = {}; key = {}
    for im in IM:
        c = pickle.load(open(f'{CACHE}/{w}_{im}.pkl', 'rb')); px[im] = c['px']; vr[im] = op._view_round(im, c['meta']); key[vr[im]] = im
        if A.detect:
            a = np.load(f'{LAB}/data/{w}/{im}.npy'); res[im] = op.analyse(a, px[im])
        else:
            op.grains = lambda a, px=0.07, _c=c: (_c['o'], _c['geo'])
            res[im] = op.analyse(None, px[im])
    ans = {}; calc = {}
    for rnd in ('prior', 'recent'):
        ans.update(op.answer(res, px, vr, key, rnd)); calc.update(op.answer(res, px, vr, key, rnd, time=False))
    out = {}
    for im in IM:
        S = res[im]['S']; alive = res[im]['alive']
        out[im] = dict(regs=[(g['cy'], g['cx'], g['final'], g['score'], g['k'], g['s'], g['r']) for g in ans.get(im, [])],
                       groups=[(g['cy'], g['cx'], g['score'], g['k'], g['s'], g['r']) for g in res[im]['regions']],
                       n_mc=int((alive & (S >= op.MC_THRESHOLD)).sum()) if len(S) else 0, n_part=int(alive.sum()) if len(S) else 0)
    return w, out


def targets(w, im):
    tg = np.load(f'{LAB}/data/{w}/{im}_target.npz'); px = json.load(open(f'{LAB}/data/{w}/{im}.json'))['pixel_size_mm']
    lab, n = ndi.label(tg['region_mask'])
    return n, [ndi.distance_transform_edt(lab != k)*px for k in range(1, n+1)]


def evaluate(R):
    miss = false = ntar = 0; wmiss = []; wfalse = []; det = []
    for w in WOMEN:
        has_t = has_a = False
        for im in IM[:2]:
            n, dts = targets(w, im); ntar += n; has_t |= n > 0
            ans = R[w][im]['regs']; has_a |= len(ans) > 0; cand = {}
            for ai, r in enumerate(ans):
                if n == 0: continue
                d = [dt[int(round(r[0])), int(round(r[1]))] for dt in dts]; k = int(np.argmin(d))
                if d[k] <= 2.0: cand.setdefault(k, []).append((r[2], ai))
            used = {max(l)[1] for l in cand.values()}
            miss += n-len(cand); false += len(ans)-len(used)
            if n-len(cand): det.append(f'{w}:{im[:3]}:MISS{n-len(cand)}')
            if len(ans)-len(used): det.append(f'{w}:{im[:3]}:FALSE{len(ans)-len(used)}')
        if has_t and not has_a: wmiss.append(w)
        if has_a and not has_t: wfalse.append(w)
    return dict(targets=ntar, regions_missed=miss, regions_false=false, women_missed=wmiss, women_false=wfalse, details=det,
                prior_regions=sum(len(R[w][im]['regs']) for w in WOMEN for im in IM[2:]),
                mc_answers=sum(R[w][im]['n_mc'] for w in WOMEN for im in IM))


if __name__ == '__main__':
    with Pool(A.procs) as p: R = dict(p.map(one, WOMEN, chunksize=1))
    e = evaluate(R)
    json.dump(dict(summary=e, women=R), open(A.out, 'w'))
    print(os.path.basename(A.opdir.rstrip('/')), '| missed', e['regions_missed'], '| false', e['regions_false'], '| women missed', len(e['women_missed']), e['women_missed'],
          '| false women', len(e['women_false']), e['women_false'], '| regions on priors', e['prior_regions'], '| mc answers (S>=thr, before member rule)', e['mc_answers'])
    print('   ', ' '.join(e['details']))
