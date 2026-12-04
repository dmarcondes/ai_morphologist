# k9_frame.py tag : the groups dismissed by the two frame rules of round 1 (temporal.stable, temporal.old) in run tag, with whether their centre
# lies in a target region, and whether the pair of exams registers (NFA_reg <= 1). -> stdout
import sys, pickle, numpy as np
tag = sys.argv[1]; n = {}
for i in range(1, 39):
    w = 'w%02d' % i; r = pickle.load(open(f'work/r2/out_{tag}/{w}.pkl', 'rb'))
    for im, L in r.get('dismissed', {}).items():
        reg = r['log'].get(im, {}).get('reg'); rm = np.load(f'data/{w}/{im}_target.npz')['region_mask']
        for rule, y, x, sc in L:
            t = bool(rm[int(np.clip(y, 0, rm.shape[0]-1)), int(np.clip(x, 0, rm.shape[1]-1))] > 0)
            ok = reg is not None and reg[0] <= 1.0
            n[(rule, t, ok)] = n.get((rule, t, ok), 0)+1
            print('%s %-10s (%4d,%4d) score %5.2f dismissed by %-6s %s | registration NFA %s' % (w, im, y, x, sc, rule, 'TARGET' if t else '      ', 'none' if reg is None else '%.1e' % reg[0]))
for k in sorted(n): print('rule %s, in a target region %d, registered %d: %d' % (*k, n[k]))
