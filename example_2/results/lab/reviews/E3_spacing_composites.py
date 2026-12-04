"""E3 spacing, task 6 (own version): the delivered model (operators/final/model.py by path, PARAMS as delivered) on the
lab's composite candidate tables fin2_minefree (every box covered) and fin2_fewmine (1-3 boxes kept), errors by my
evaluator against the sets' own boxes; also with PARAMS['mines'] = Gamma(6.16, 0.534) (everything else delivered).
  python3 reviews/E3_spacing_composites.py -> prints"""
import os, sys, importlib.util
import numpy as np
L_ = importlib.util.spec_from_file_location('e3lib', '/lab/reviews/E3_spacing_lib.py'); E3 = importlib.util.module_from_spec(L_); L_.loader.exec_module(E3)
M = E3.model(); SH = (512, 640); PE = M.PARAMS; PG = dict(M.PARAMS, mines=(6.16, 0.534))
def job(a):
    cn, f, tag = a; C = E3._CC[cn]; out, info = M.infer(C['T'][f], C['names'], SH, PE if tag == 'exp' else PG, return_all=True); return (cn, f, tag), (out, info['L_sensor'], info['p_pattern'])
def high_lab(f):   # work/r3/r3_composites.py atsize (non-inclusive sides) < 13
    B, cl = E3.targets(f); at = np.array([c.startswith('at') for c in cl]); s = np.sqrt((B[:, 2] - B[:, 0]) * (B[:, 3] - B[:, 1])); return (float(np.median(s[at])) if at.any() else float(np.median(s) / 0.5)) < 13
if __name__ == '__main__':
    E3._CC = {c: E3.cache(c) for c in ('fin2_minefree', 'fin2_fewmine')}
    jobs = [(c, f, t) for c in E3._CC for f in sorted(E3._CC[c]['T']) for t in ('exp', 'gam')]
    with E3.pool(3) as p: R = dict(p.map(job, jobs, chunksize=6))
    HI = {f: high_lab(f) for f in E3.FIDS}; print('frames above about 25 m by r3_composites.py definition: %d' % sum(HI.values()))
    for tag in ('exp', 'gam'):
        C = E3._CC['fin2_minefree']; fids = sorted(C['T'])
        for key, nm in ((1, 'sensors only'), (0, 'final')):
            E = {f: E3.count(np.column_stack([R[('fin2_minefree', f, tag)][0][:, :2], R[('fin2_minefree', f, tag)][0][:, 2] if key == 0 else R[('fin2_minefree', f, tag)][1]]), 0.0, *C['boxes'][f]) for f in fids}
            fa = np.array([E[f][2] for f in fids]); ses = np.array([E3.session(f) for f in fids]); hi = np.array([HI[f] for f in fids])
            print('mine-free, prior %s, %-12s: %d answers in %d of %d frames (%.2f per frame) | morning %.2f noon %.2f afternoon %.2f (per frame) | above 25 m %.2f, below %.2f | boxes in the set: %d' % (
                tag, nm, fa.sum(), (fa > 0).sum(), len(fids), fa.mean(), *[fa[ses == s].mean() for s in E3.SE], fa[hi].mean(), fa[~hi].mean(), sum(len(C['boxes'][f][0]) for f in fids)))
        npat = sum(R[('fin2_minefree', f, tag)][2] is not None for f in fids); print('   frames with a main group (spacing law on): %d' % npat)
        C = E3._CC['fin2_fewmine']; fids = sorted(C['T']); rec = {}; tot = np.zeros(3, int); none = 0
        for f in fids:
            out = R[('fin2_fewmine', f, tag)][0]; B, cl = C['boxes'][f]; e = E3.count(out, 0.0, B, cl); tot += e; k = len(B)
            rec.setdefault(k, [0, 0]); rec[k][0] += k - e[0] - e[1]; rec[k][1] += k; none += int((out[:, 2] >= 0).sum() == 0)
        nap = sum(int(sum(c.startswith('ap') for c in C['boxes'][f][1])) for f in fids); nat = sum(len(C['boxes'][f][1]) for f in fids) - nap
        print('few-mine, prior %s: %d frames (%d AP, %d AT boxes): %d / %d / %d | recall %s | frames without an answer %d' % (tag, len(fids), nap, nat, *tot, ', '.join('%d: %.2f' % (k, v[0] / v[1]) for k, v in sorted(rec.items())), none))
