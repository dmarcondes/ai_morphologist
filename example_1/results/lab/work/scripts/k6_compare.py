# k6_compare.py A B [--list N] : compare the answers of run A (work/r2/out_A) with run B (work/r2/out_B).
# (i) answer regions (score >= region_threshold), matched if centres within 2 mm (greedy nearest);
# (ii) calcification answers (mc rows with score >= mc_threshold), matched if within 2 px (greedy nearest), also by recent/prior;
# (iii) time per woman and max maxrss_gb. --list N: list up to N unmatched calcification answers (sorted by row y).
import sys, os, json, pickle, numpy as np
args = [a for a in sys.argv[1:] if not a.startswith('--')]
A, B = args[:2]
NLIST = int(sys.argv[sys.argv.index('--list')+1]) if '--list' in sys.argv else 0
if NLIST: args = [a for a in args if a != str(NLIST)]
IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']
WS = ['w%02d' % i for i in range(1, 39)]

def load(tag):
    d = {}
    for w in WS:
        p = f'work/r2/out_{tag}/{w}.pkl'
        d[w] = pickle.load(open(p, 'rb')) if os.path.exists(p) else None
    return d

def greedy(pa, pb, r):
    """greedy nearest matching of point sets pa (n,2), pb (m,2) within radius r -> list of (i, j, dist)"""
    if len(pa) == 0 or len(pb) == 0: return []
    D = np.sqrt(((pa[:, None, :] - pb[None, :, :])**2).sum(-1))
    ii, jj = np.nonzero(D <= r)
    order = np.argsort(D[ii, jj], kind='stable')
    ua, ub, out = set(), set(), []
    for k in order:
        i, j = ii[k], jj[k]
        if i in ua or j in ub: continue
        ua.add(i); ub.add(j); out.append((i, j, D[i, j]))
    return out

RA, RB = load(A), load(B)
missing = [(t, w) for t, R in ((A, RA), (B, RB)) for w in WS if R[w] is None]
both = [w for w in WS if RA[w] is not None and RB[w] is not None]
print(f'# k6_compare {A} vs {B}: {len(both)} women with both runs' + (f'; missing: {missing}' if missing else ''))

# (i) regions
print(f'\n## (i) answer regions (score >= region_threshold), matched within 2 mm')
print(f'{"woman":5s} {"image":10s} {"nA":>3s} {"nB":>3s} {"match":>5s} {"onlyA":>5s} {"onlyB":>5s} {"max|dscore|":>11s}')
tot = np.zeros(5, int); gmax = 0.0; unm = []
for w in both:
    for im in IM:
        a, b = RA[w][im], RB[w][im]
        px = json.load(open(f'data/{w}/{im}.json'))['pixel_size_mm']
        ra = [r for r in a['regs'] if r[2] >= a['region_threshold']]
        rb = [r for r in b['regs'] if r[2] >= b['region_threshold']]
        pa = np.array([[r[0], r[1]] for r in ra], float).reshape(-1, 2); pb = np.array([[r[0], r[1]] for r in rb], float).reshape(-1, 2)
        m = greedy(pa, pb, 2.0/px)
        ma = {i for i, _, _ in m}; mb = {j for _, j, _ in m}
        dmax = max([abs(ra[i][2]-rb[j][2]) for i, j, _ in m], default=0.0); gmax = max(gmax, dmax)
        oa = [r for i, r in enumerate(ra) if i not in ma]; ob = [r for j, r in enumerate(rb) if j not in mb]
        unm += [(A, w, im, r) for r in oa] + [(B, w, im, r) for r in ob]
        row = np.array([len(ra), len(rb), len(m), len(oa), len(ob)]); tot += row
        print(f'{w:5s} {im:10s} {row[0]:3d} {row[1]:3d} {row[2]:5d} {row[3]:5d} {row[4]:5d} {dmax:11.4g}')
print(f'{"TOTAL":16s} {tot[0]:3d} {tot[1]:3d} {tot[2]:5d} {tot[3]:5d} {tot[4]:5d} {gmax:11.4g}')
print(f'unmatched regions ({len(unm)}):')
for t, w, im, r in unm: print(f'  only in {t}: {w} {im} y={r[0]:.1f} x={r[1]:.1f} score={r[2]:.4g}')

# (ii) calcification answers
print(f'\n## (ii) calcification answers (mc score >= mc_threshold), matched within 2 px (greedy nearest)')
st = {k: dict(nA=0, nB=0, m=0, oA=0, oB=0, d=[]) for k in ('all', 'recent', 'prior')}
lst = []
for w in both:
    for im in IM:
        a, b = RA[w][im], RB[w][im]
        ma_ = np.asarray(a['mc'], float).reshape(-1, 3); mb_ = np.asarray(b['mc'], float).reshape(-1, 3)
        ma_ = ma_[ma_[:, 2] >= a['mc_threshold']]; mb_ = mb_[mb_[:, 2] >= b['mc_threshold']]
        m = greedy(ma_[:, :2], mb_[:, :2], 2.0)
        ia = {i for i, _, _ in m}; ib = {j for _, j, _ in m}
        d = [abs(ma_[i, 2]-mb_[j, 2]) for i, j, _ in m]
        for k in ('all', im.split('_')[1]):
            s = st[k]; s['nA'] += len(ma_); s['nB'] += len(mb_); s['m'] += len(m)
            s['oA'] += len(ma_)-len(ia); s['oB'] += len(mb_)-len(ib); s['d'] += d
        lst += [(A, w, im, *ma_[i]) for i in range(len(ma_)) if i not in ia] + [(B, w, im, *mb_[j]) for j in range(len(mb_)) if j not in ib]
print(f'{"split":7s} {"nA":>6s} {"nB":>6s} {"match":>6s} {"onlyA":>6s} {"onlyB":>6s} {"med|dscore|":>11s} {"max|dscore|":>11s}')
for k, s in st.items():
    d = np.array(s['d'])
    print(f'{k:7s} {s["nA"]:6d} {s["nB"]:6d} {s["m"]:6d} {s["oA"]:6d} {s["oB"]:6d} {np.median(d) if len(d) else 0:11.4g} {d.max() if len(d) else 0:11.4g}')
if NLIST:
    lst.sort(key=lambda t: t[3])
    print(f'unmatched calcification answers: {len(lst)}; first {min(NLIST, len(lst))} by row y (y = rows from the top of the full image):')
    for t, w, im, y, x, s in lst[:NLIST]: print(f'  only in {t}: {w} {im} y={y:.0f} x={x:.0f} score={s:.4g}')

# (iii) time and memory
print(f'\n## (iii) time per woman and memory')
for t, R in ((A, RA), (B, RB)):
    tm = np.array([R[w]['time'] for w in WS if R[w] is not None]); rs = [R[w]['maxrss_gb'] for w in WS if R[w] is not None]
    print(f'{t:16s} n={len(tm):2d} time median {np.median(tm):.1f} s, max {tm.max():.1f} s; max maxrss {max(rs):.3f} GB')
