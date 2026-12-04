# Reviewer M2, Part A. partA_compare.py ref_dir run_dir [run_dir2]: answer regions (score >= region_threshold) of two runs of
# r2_run_M2.py, matched per image by centroid within 2 mm; prints the regions that appear (+), disappear (-) or change score (~),
# with the image, centroid (row, col px), score, and whether the centroid is within 2 mm of a target region (evalreg.targets,
# read from work/r2/targets_cache.pkl; the evaluator's criterion). With run_dir2: also checks that run_dir and run_dir2 are
# identical (every region with its score, and the calcification lists).
import sys, os, json, pickle, numpy as np
os.chdir('/lab'); sys.path.insert(0, 'work/lab')
from evalreg import targets
IM = ['CC_recent', 'MLO_recent', 'CC_prior', 'MLO_prior']; WOMEN = [f'w{i:02d}' for i in range(1, 39)]
def load(d): return {w: pickle.load(open(f'{d}/{w}.pkl', 'rb')) for w in WOMEN}
def ans(R, w, im): o = R[w][im]; return [r for r in o['regs'] if r[2] >= o['region_threshold']]
def intarget(w, im, cy, cx):
    n, dts = targets(w, im)
    return n > 0 and min(dt[int(round(cy)), int(round(cx))] for dt in dts) <= 2.0
A = load(sys.argv[1]); B = load(sys.argv[2])
rows = []
for w in WOMEN:
    for im in IM:
        px = json.load(open(f'data/{w}/{im}.json'))['pixel_size_mm']; a = ans(A, w, im); b = ans(B, w, im); used = set()
        for ra in a:
            d = [np.hypot(ra[0]-rb[0], ra[1]-rb[1])*px if k not in used else np.inf for k, rb in enumerate(b)]
            k = int(np.argmin(d)) if d else -1
            if k >= 0 and d[k] <= 2.0:
                used.add(k)
                if abs(b[k][2]-ra[2]) > 1e-9: rows.append(('~', w, im, b[k][0], b[k][1], ra[2], b[k][2]))
            else: rows.append(('-', w, im, ra[0], ra[1], ra[2], None))
        for k, rb in enumerate(b):
            if k not in used: rows.append(('+', w, im, rb[0], rb[1], None, rb[2]))
print(f'# {sys.argv[2]} vs {sys.argv[1]}: {len(rows)} differences (- disappears, + appears, ~ score changes; scores ref -> run)')
for s, w, im, cy, cx, sa, sb in rows:
    f = lambda v: '   -  ' if v is None else f'{v:6.2f}'
    print(f'{s} {w} {im:10s} ({cy:6.0f},{cx:6.0f})  {f(sa)} -> {f(sb)}  {"IN TARGET" if intarget(w, im, cy, cx) else "not in target"}')
if len(sys.argv) > 3:
    C = load(sys.argv[3]); same = True
    for w in WOMEN:
        for im in IM:
            same &= B[w][im]['regs'] == C[w][im]['regs'] and np.array_equal(np.asarray(B[w][im]['mc']), np.asarray(C[w][im]['mc']))
    print(f'# {sys.argv[2]} and {sys.argv[3]} identical (all regions incl. scores, calcification lists): {same}')
