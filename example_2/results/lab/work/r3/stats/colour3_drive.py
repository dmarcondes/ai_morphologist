"""R5 driver: python3 work/r3/stats/colour3_drive.py SET [VARIANTS=D,A1,A2,B1,B2,B3] [THIRD=A2,B3]
Builds the candidate tables of every variant on the frames of SET (work/r3/tests/vis_sets.py; 3 processes, Th computed
once per frame), runs the inference with the prior configuration of the reference run (work/r3/cache/cfg_ref3.pkl,
lab.run(cache_dict, cfg)) and appends one row per variant to work/r3/tables/colour3_runs.tsv.
Variants listed in THIRD are computed on every third frame only (FIDS[::3]); their row says so, and the other
variants get an extra row restricted to the same frames for a like-for-like comparison.
SET = dev: the caches are kept as work/r3/cache/c3dev_<V>.pkl and the runs saved as work/r3/runs/c3_<V>; stress caches
are not written to disk."""
import os, sys, time, pickle
for _k in ['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS']: os.environ[_k] = '1'
import numpy as np, multiprocessing as mp
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..')); import lab
C3 = lab.load_module(os.path.join(HERE, 'colour3.py'), 'r5_colour3')
VS = lab.load_module(os.path.join(lab.ROOT, 'work', 'r3', 'tests', 'vis_sets.py'), 'r5_vis_sets')
TSV = os.path.join(lab.ROOT, 'work', 'r3', 'tables', 'colour3_runs.tsv')
HD = ['set', 'variant', 'frames', 'AP_missed', 'AT_missed', 'no_box', 'sensors_AP', 'sensors_AT', 'sensors_no_box',
      'morning', 'noon', 'afternoon', 'build_s_per_frame', 'note']
G = {}
def job(f):
    t = time.time(); rgb, lw, boxes, classes, info = VS.make(G['set'], f)
    vs = [v for v in G['vars'] if v not in G['third'] or f in G['f3']]
    out = C3.cand_all(rgb, lw, G['P'], vs)
    return f, out, np.asarray(boxes, float).reshape(-1, 4), np.array([str(c) for c in classes]), info, time.time() - t
def row(setname, v, res, C, fids, secs, note):
    _, E = lab.errors_set({f: res[f] for f in fids}, C); _, Es = lab.errors_set({f: res[f] for f in fids}, C, 'L_sensor')
    si = np.array([lab.SE.index(lab.session(f)) for f in fids])
    ses = ['%d/%d/%d' % tuple(E[si == s].sum(0)) for s in range(3)]
    return [setname, v, str(len(fids))] + [str(int(x)) for x in E.sum(0)] + [str(int(x)) for x in Es.sum(0)] + ses + ['%.1f' % secs, note]
if __name__ == '__main__':
    setname = sys.argv[1]; vars_ = sys.argv[2].split(',') if len(sys.argv) > 2 else C3.VARIANTS
    third = set(sys.argv[3].split(',')) if len(sys.argv) > 3 and sys.argv[3] else set()
    cfg = pickle.load(open(os.path.join(lab.ROOT, 'work', 'r3', 'cache', 'cfg_ref3.pkl'), 'rb'))
    G.update(set=setname, vars=vars_, third=third, f3=set(lab.FIDS[::3]), P=lab.params())
    t0 = time.time()
    with mp.get_context('fork').Pool(3) as p: R = p.map(job, lab.FIDS, chunksize=1)
    tb = time.time() - t0; print('%s: built in %.0f s' % (setname, tb), flush=True)
    rows = []
    for v in vars_:
        fids = [r[0] for r in R if v in r[1]]
        C = dict(T={r[0]: r[1][v][0] for r in R if v in r[1]}, names=R[0][1]['D'][1] if 'D' in R[0][1] else next(r[1][v][1] for r in R if v in r[1]),
                 boxes={r[0]: (r[2], r[3]) for r in R}, info={r[0]: dict(r[4], **r[1][v][2]) for r in R if v in r[1]}, set=setname, variant=v)
        if setname == 'dev': pickle.dump(C, open(os.path.join(lab.ROOT, 'work', 'r3', 'cache', 'c3dev_%s.pkl' % v), 'wb'))
        res = lab.run(C, cfg, nproc=3, fids=fids)
        if setname == 'dev' and len(fids) == len(lab.FIDS): lab.save(res, 'c3_%s' % v)
        Ef = np.zeros((len(lab.FIDS), 3), int); fl, Ev = lab.errors_set(res, C)   # per-frame errors (217 rows, 0 where not computed)
        for f, e in zip(fl, Ev): Ef[lab.FIDS.index(f)] = e
        os.makedirs(os.path.join(lab.ROOT, 'work', 'r3', 'tables', 'colour3_perframe'), exist_ok=True)
        np.save(os.path.join(lab.ROOT, 'work', 'r3', 'tables', 'colour3_perframe', '%s_%s.npy' % (setname, v)), Ef)
        note = 'every third frame (FIDS[::3])' if v in third else 'all frames'
        if setname == 'dev' and v == 'D':
            B = lab.load_cache('base'); same = all(np.array_equal(B['T'][f], C['T'][f]) for f in lab.FIDS); note += '; candidate tables identical to cache base: %s' % same
        rows.append(row(setname, v, res, C, fids, tb / len(R), note))
        if third and v not in third: rows.append(row(setname, v, res, C, sorted(set(lab.FIDS[::3])), tb / len(R), 'restricted to FIDS[::3] for comparison'))
        print('\t'.join(rows[-1]), flush=True)
    if setname != 'dev':
        sh = np.array([r[4]['rails'] for r in R]); so = np.array([r[4]['out'] for r in R])
        print('%s: mean share of pixels with a channel at 0/255 %.4f, outside [0,255] %.4f' % (setname, sh.mean(), so.mean()))
        rows.append([setname, 'rails', str(len(R)), '%.5f' % sh.mean(), '%.5f' % so.mean()] + [''] * 8 + ['mean share of pixels at the rails (col 4) / outside [0,255] (col 5) in the array received'])
    new = not os.path.exists(TSV)
    with open(TSV, 'a') as fh:
        if new: fh.write('\t'.join(HD) + '\n')
        fh.write(''.join('\t'.join(r) + '\n' for r in rows))
