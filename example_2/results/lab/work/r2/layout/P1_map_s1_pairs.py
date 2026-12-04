# Derived from reviews/P1_map_s1_pairs.py by referee P (copied unchanged except: output dir /lab/work/r2/layout/out -> work/r2/layout/out; Pool(4) -> Pool(4)).
"""Stage 1a: register every pair of frames (all 217, within and across sessions) from box centres alone.
Output /lab/work/r2/layout/out/pairs.pkl : dict (i,j) -> ransac result mapping frame i centres -> frame j px."""
import numpy as np, pickle, itertools, time
from multiprocessing import Pool
from P1_map_lib import load_frames, ransac_sim
OUT = '/lab/work/r2/layout/out'
F = load_frames()
K = sorted(F)


def job(p):
    i, j = p
    A, B = F[i], F[j]
    if len(A['z']) < 3 or len(B['z']) < 3:
        return p, None
    s0 = B['medAT'] / A['medAT']
    lo, hi = (1 / 1.5, 1.5) if (A['hasAT'] and B['hasAT']) else (1 / 2.2, 2.2)
    r = ransac_sim(A['z'], B['z'], 0.35 * B['medAT'], s0 * lo, s0 * hi, min_pair=0.5 * A['medAT'])
    if r['T'] is None:
        return p, None
    return p, dict(T=r['T'], n=r['n'], second=r['second'], m=r['m'], res=r['res'], tol=0.35 * B['medAT'])


if __name__ == '__main__':
    t0 = time.time()
    pairs = [(i, j) for i, j in itertools.combinations(K, 2)]
    with Pool(4) as pool:
        R = dict(pool.map(job, pairs, chunksize=50))
    pickle.dump(R, open(f'{OUT}/pairs.pkl', 'wb'))
    print('pairs', len(R), 'time', round(time.time() - t0, 1))
    for sa in ['morning', 'noon', 'afternoon']:
        for sb in ['morning', 'noon', 'afternoon']:
            v = [R[(i, j)] for i, j in pairs if F[i]['sess'] == sa and F[j]['sess'] == sb and R[(i, j)] is not None]
            if not v:
                continue
            n = np.array([x['n'] for x in v]); m = np.array([x['n'] - x['second'] for x in v])
            print(sa, sb, 'pairs', len(v), 'n>=5&margin>=2:', ((n >= 5) & (m >= 2)).sum(), 'n>=6&margin>=3:', ((n >= 6) & (m >= 3)).sum())
