# Reviewer M, round 2. tr_run.py [procs<=3] : the final operator (a verbatim copy of operators/final in /tmp/M2/opf, so that numba's
# cache is not written in the lab) run downstream of the lab's front-end cache work/r2/gr_x1/<w>.pkl (as work/scripts/r2_run.py does
# for the frozen run X1d). Per woman it keeps, for the time study: per image the places (temporal.places + S + geo), the object rows,
# the groups of operator.analyse (with members, r, s), per recent image the registration and every call of Pair.unchanged (c, r, s
# and its result) in the order of operator.LOG. -> /tmp/M2/run/<w>.pkl.  Nothing is written in the lab.
import sys, os, json, pickle, importlib.util
import numpy as np
from multiprocessing import Pool
LAB = '/lab'; OP = '/tmp/M2/opf'; OUT = '/tmp/M2/run'
IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']; WOMEN = [f'w{i:02d}' for i in range(1, 39)]


def one(w):
    sys.path.insert(0, OP)
    spec = importlib.util.spec_from_file_location('op_m2', os.path.join(OP, 'operator.py'))
    op = importlib.util.module_from_spec(spec); spec.loader.exec_module(op)
    import temporal
    G = pickle.load(open(f'{LAB}/work/r2/gr_x1/{w}.pkl', 'rb'))
    res = {}; px = {}; vr = {}; key = {}
    for im in IM:
        meta = json.load(open(f'{LAB}/data/{w}/{im}.json')); px[im] = float(meta['pixel_size_mm'])
        vr[im] = op._view_round(im, meta); key[vr[im]] = im
        op.grains = lambda a, px=0.07, _g=G[im]: _g
        res[im] = op.analyse(None, px[im])
    calls = []; orig = temporal.Pair.unchanged

    def rec(self, c, r, s):
        un, t = orig(self, c, r, s)
        calls.append(dict(R=id(self.R), c=np.array(c, float), r=float(r), s=float(s), un=bool(un), t=dict(t)))
        return un, t
    temporal.Pair.unchanged = rec
    op.LOG.clear()
    ans = op.answer(res, px, vr, key, 'recent')
    temporal.Pair.unchanged = orig
    idm = {id(res[im]['pl']): im for im in IM if res[im]['pl'] is not None}
    for c in calls: c['im'] = idm[c.pop('R')]
    out = dict(px=px, log={k: v for k, v in op.LOG.items()}, calls=calls, img={},
               ans={im: [(g['cy'], g['cx'], g['final']) for g in ans.get(im, [])] for im in IM[:2]})
    for im in IM:
        r = res[im]; pl = r['pl']
        out['img'][im] = dict(pl=None if pl is None else {k: pl[k] for k in ('c', 'P', 'rad', 'A', 'lc', 'S')}, geo=r['geo'], o=r['o'], ib=r['ib'],
                              regions=[{k: g[k] for k in ('cy', 'cx', 'score', 'r', 's', 'k', 'mem')} for g in r['regions']])
    pickle.dump(out, open(f'{OUT}/{w}.pkl', 'wb'))
    return w, len(calls)


if __name__ == '__main__':
    n = min(int(sys.argv[1]) if len(sys.argv) > 1 else 3, 3)
    with Pool(n) as p:
        for w, k in p.imap_unordered(one, WOMEN): print(w, k, flush=True)
