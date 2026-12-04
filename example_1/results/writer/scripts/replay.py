"""Replay the back end of an operator directory (groups, time rules, two views, drawing) from the per-image tables saved by
run_one.py, without recomputing the front end (field, anamorphosis, grains, bodies, object scores).

    python3 replay.py <operator_dir> <internals_dir> <out_dir> [--regroup] [women ...]

<internals_dir>/<woman>/internals.pkl must come from a run of an operator with the SAME front end (detect, morpho, body,
particles). With --regroup the single-image groups are recomputed by the operator's own groups.regions from the saved
objects (as operator.analyse does); without it the saved groups are used. Writes <out_dir>/<woman>/<image>.npz and
<out_dir>/<woman>/back.pkl (LOG, INFO, DISMISSED of the operator). Used to measure the effect of a change of the back end
in seconds; every final number of the report is from a full run (run_all.py)."""
import sys, os, glob, json, pickle, importlib.util
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
NAMES = ('CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior')


def load_operator(opdir):
    for m in ('detect', 'morpho', 'body', 'particles', 'groups', 'temporal', 'views'): sys.modules.pop(m, None)
    sys.path[:] = [p for p in sys.path if not os.path.exists(os.path.join(p, 'detect.py'))]      # one operator directory at a time
    spec = importlib.util.spec_from_file_location('op_under_test', os.path.join(opdir, 'operator.py'))
    op = importlib.util.module_from_spec(spec); spec.loader.exec_module(op)
    return op


def regroup(op, r, px):
    from detect import C
    import groups
    o, S, geo = r['o'], r['S'], r['geo']
    Z = geo['d'] >= op.D_ZONE; q = geo['q']; off = np.array(geo['off'], float)
    g = (S >= op.S_GROUP) & (o[:, C['dskin']] >= op.D_ZONE); gi = np.nonzero(g)[0]
    P = (o[g][:, :2]-off+0.5)*px
    rg = groups.regions(P, S[g], Z, q, local=True, mu_max=op.MU_MAX)
    return [dict(cy=float(t['cen'][0]/px-0.5+off[0]), cx=float(t['cen'][1]/px-0.5+off[1]), score=-t['lp'], r=t['r'], s=t['s'],
                 k=t['k'], mu=t['mu'], mem=gi[t['mem']], cal=gi[t['cal']], mu1=t['mu1'],
                 rd=float(np.hypot(*(P[t['mem']]-t['cen']).T).max())) for t in rg]


def replay(op, z, w, out, regr=False):
    names = [n for n in NAMES if n in z]
    meta = {n: json.load(open(os.path.join(ROOT, 'data', w, n+'.json'))) for n in names}
    images = {n: np.broadcast_to(np.uint8(0), tuple(z['shape'][n])) for n in names}
    it = iter(names)

    def analyse(a, px, *args, **kw):
        n = next(it); r = z[n]; geo = r['geo']
        if len(r['o']) == 0: return dict(o=r['o'], S=np.zeros(0), alive=np.zeros(0, bool), regions=[], geo=geo, ib=np.zeros(0, np.int64), pl=None)
        pl = dict(r['pl']); pl['geo'] = geo
        regs = regroup(op, r, px) if regr else [dict(g) for g in r['regions']]
        return dict(o=r['o'], S=r['S'], alive=np.ones(len(r['o']), bool), regions=regs, geo=geo, ib=r['ib'], pl=pl)
    op.analyse = analyse
    for k in ('LOG', 'INFO', 'DISMISSED'): getattr(op, k).clear()
    res = op.run(dict(id='unit', images=images, meta=meta))
    os.makedirs(os.path.join(out, w), exist_ok=True)
    for n, r in res.items():
        np.savez_compressed(os.path.join(out, w, n+'.npz'), mc=r['mc'], region_labels=r['region_labels'].astype(np.int16),
                            region_scores=r['region_scores'], mc_threshold=r['mc_threshold'], region_threshold=r['region_threshold'])
    pickle.dump({k: dict(getattr(op, k)) for k in ('LOG', 'INFO', 'DISMISSED')}, open(os.path.join(out, w, 'back.pkl'), 'wb'))


def main():
    a = sys.argv[1:]; regr = '--regroup' in a
    a = [x for x in a if x != '--regroup']
    opdir, src, out = os.path.abspath(a[0]), os.path.abspath(a[1]), os.path.abspath(a[2])
    women = a[3:] or sorted(os.path.basename(d) for d in glob.glob(os.path.join(src, 'w*')))
    op = load_operator(opdir)
    for w in women:
        z = pickle.load(open(os.path.join(src, w, 'internals.pkl'), 'rb'))
        replay(op, z, w, out, regr)
    print('replayed', len(women), 'women ->', out)


if __name__ == '__main__':
    main()
