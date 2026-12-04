"""The delivered operator on the recent exam alone, for the women of the sealed test whose images were given
(writer/test/cases: the women on whom the operator made an error), with its internal tables saved.

    python3 test_recent.py all [-j N]            every woman of test/cases, one fresh single-threaded process each
    python3 test_recent.py one <woman>           one woman (what `all` starts)
    python3 test_recent.py train <woman> ...     the same on training women (control against the replay without the prior exam)

The prior images of the test were not given, so this is not the run that was scored: it is the operator without the
rules of time (two images, one exam). It is used to see what the operator has at each error: the objects, the groups of
each image, the pairs, and the answer without the prior exam. The answer that was scored is in test/writer/outputs.
Output: work/test/recent/<woman>/<image>.npz and internals.pkl (as scripts/run_one.py), log.txt."""
import sys, os, json, time, pickle, subprocess, glob
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); WRITER = os.path.dirname(HERE); ROOT = os.path.dirname(WRITER)
OPDIR = os.path.join(WRITER, 'operator'); CASES = os.path.join(WRITER, 'test', 'cases')
sys.path.insert(0, HERE)
from run_one import load_operator                       # noqa: E402

RECENT = ('CC_recent', 'MLO_recent')


def load_unit(d):
    images = {}; meta = {}
    for n in RECENT:
        images[n] = np.load(os.path.join(d, n+'.npy')); meta[n] = json.load(open(os.path.join(d, n+'.json')))
    return dict(id='unit', images=images, meta=meta)


def one(w, src, out):
    os.makedirs(os.path.join(out, w), exist_ok=True)
    op = load_operator(OPDIR); unit = load_unit(os.path.join(src, w))
    keep = {}; names = list(unit['images']); orig = op.analyse; it = iter(names)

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
        internals[n] = dict(o=r['o'], S=r['S'], ib=r['ib'], alive=r['alive'], regions=r['regions'], geo=dict(r['geo']),
                            pl={k: v for k, v in (r['pl'] or {}).items() if k != 'geo'})
    for k in ('LOG', 'INFO', 'DISMISSED'):
        internals[k] = dict(getattr(op, k, {}))
    pickle.dump(internals, open(os.path.join(out, w, 'internals.pkl'), 'wb'))
    cj = os.path.join(out, 'columns.json')
    if not os.path.exists(cj):
        json.dump(dict(COLS=list(sys.modules['detect'].COLS), MB=list(sys.modules['body'].MB)), open(cj, 'w'))
    print(w, f'{dt:.1f}s', {n: (int((r["mc"][:, 2] >= r["mc_threshold"]).sum()) if len(r['mc']) else 0, len(r['region_scores'])) for n, r in res.items()})


def start(mode, women, out, j):
    from concurrent.futures import ThreadPoolExecutor
    env = dict(os.environ, OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1', NUMBA_NUM_THREADS='1', PYTHONDONTWRITEBYTECODE='1')

    def go(w):
        os.makedirs(os.path.join(out, w), exist_ok=True)
        with open(os.path.join(out, w, 'log.txt'), 'w') as f:
            return w, subprocess.run([sys.executable, '-B', os.path.abspath(__file__), mode, w], stdout=f, stderr=subprocess.STDOUT, env=env).returncode
    with ThreadPoolExecutor(j) as ex:
        for w, rc in ex.map(go, women):
            if rc: print('FAILED', w, rc, flush=True)
    print('done', len(women), 'women ->', out)


if __name__ == '__main__':
    a = sys.argv[1:]; j = 6
    if '-j' in a:
        i = a.index('-j'); j = int(a[i+1]); del a[i:i+2]
    if a[0] == 'all':
        start('one', sorted(os.path.basename(d) for d in glob.glob(os.path.join(CASES, 'tst*'))), os.path.join(WRITER, 'work', 'test', 'recent'), j)
    elif a[0] == 'one':
        one(a[1], CASES, os.path.join(WRITER, 'work', 'test', 'recent'))
    elif a[0] == 'train':
        if len(a) == 2:
            one(a[1], os.path.join(ROOT, 'data'), os.path.join(WRITER, 'work', 'test', 'recent_train'))
        else:
            start('train', a[1:], os.path.join(WRITER, 'work', 'test', 'recent_train'), j)
