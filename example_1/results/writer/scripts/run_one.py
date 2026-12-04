"""Run an operator directory on one woman in a fresh process, as the organiser does (four images and their metadata only,
no target file), and save its answer and its internal tables.

    python3 run_one.py <operator_dir> <woman> <out_dir>

Writes <out_dir>/<woman>/<image>.npz (mc, region_labels, region_scores, mc_threshold, region_threshold) and
<out_dir>/<woman>/internals.pkl: per image the object table o, the scores S, the body rows ib, the single-image groups
(regions), the small geometry dict (without images), and the operator's LOG / INFO / DISMISSED dictionaries; plus the time
and the peak memory of the process. <out_dir>/columns.json holds the column names of the object and body tables."""
import sys, os, json, time, pickle, importlib.util
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def load_unit(w):
    d = os.path.join(ROOT, 'data', w); images = {}; meta = {}
    for n in ('CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior'):
        f = os.path.join(d, n+'.npy')
        if os.path.exists(f):
            images[n] = np.load(f); meta[n] = json.load(open(os.path.join(d, n+'.json')))
    return dict(id='unit', images=images, meta=meta)


def load_operator(opdir):
    spec = importlib.util.spec_from_file_location('op_under_test', os.path.join(opdir, 'operator.py'))
    op = importlib.util.module_from_spec(spec); spec.loader.exec_module(op)
    return op


def main():
    opdir, w, out = sys.argv[1], sys.argv[2], sys.argv[3]
    os.makedirs(os.path.join(out, w), exist_ok=True)
    op = load_operator(os.path.abspath(opdir))
    unit = load_unit(w)
    keep = {}; names = list(unit['images'])
    orig = op.analyse; it = iter(names)

    def analyse(a, px, *args, **kw):
        r = orig(a, px, *args, **kw); keep[next(it)] = r
        return r
    op.analyse = analyse
    t0 = time.time(); res = op.run(unit); dt = time.time()-t0
    for n, r in res.items():
        np.savez_compressed(os.path.join(out, w, n+'.npz'), mc=r['mc'], region_labels=r['region_labels'].astype(np.int16),
                            region_scores=r['region_scores'], mc_threshold=r['mc_threshold'], region_threshold=r['region_threshold'])
    internals = dict(time=dt, px={n: unit['meta'][n]['pixel_size_mm'] for n in names}, shape={n: unit['images'][n].shape for n in names})
    for n, r in keep.items():
        if r is None: continue
        geo = {k: v for k, v in r['geo'].items()}
        internals[n] = dict(o=r['o'], S=r['S'], ib=r['ib'], regions=r['regions'], geo=geo,
                            pl={k: v for k, v in (r['pl'] or {}).items() if k != 'geo'})
    for k in ('LOG', 'INFO', 'DISMISSED'):
        internals[k] = dict(getattr(op, k, {}))
    import resource
    internals['maxrss_mb'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024.0      # peak memory of this process (MB)
    pickle.dump(internals, open(os.path.join(out, w, 'internals.pkl'), 'wb'))
    cj = os.path.join(out, 'columns.json')                    # the names of the columns of o and of geo['bodies'] in this run
    if not os.path.exists(cj):
        json.dump(dict(COLS=list(sys.modules['detect'].COLS), MB=list(sys.modules['body'].MB)), open(cj, 'w'))
    print(w, f'{dt:.1f}s', {n: (int((r["mc"][:, 2] >= r["mc_threshold"]).sum()) if len(r['mc']) else 0, len(r['region_scores'])) for n, r in res.items()})


if __name__ == '__main__':
    main()
