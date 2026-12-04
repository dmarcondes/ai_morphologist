"""The missed boxes of a run in disjoint groups, in this order: slips of the targets; boxes touching the border; frames from
above about 25 m (AT box below 13 px); the named sites; the remaining boxes by half-size.  Round 2 next to it.
  python3 work/r3/final/error_groups.py RUN -> work/r3/tables/error_groups_RUN.txt"""
import sys, numpy as np
ROOT = '/lab'; sys.path.insert(0, ROOT + '/work/r3'); import lab, labels
sys.path.insert(0, ROOT + '/work/lib'); import evalmines
name = sys.argv[1]; R = lab.load(name); R2 = lab.load('final_r2', True); T = lab.targets(); lt = labels.layout('r3')
def at_size(f):
    B, cl = T[f]; at = np.array([c.startswith('at') for c in cl]); s = np.sqrt((B[:, 2] - B[:, 0] + 1) * (B[:, 3] - B[:, 1] + 1))
    if lt.registered(f): return float(lt.frame_at_size(f))
    return float(np.median(s[at])) if at.any() else float(np.median(s) / 0.45)
HIGH = {f: at_size(f) < 13 for f in lab.FIDS}
NAMED = {110: 'morning:10 (AT metal dome)', 215: 'noon:15 (AP metal, cold disc)', 201: 'noon:1 (AP plastic)', 112: 'morning:12 (AP plastic)', 106: 'morning:6 (AT plastic)'}
def groups(res):
    G = {}; tot = {}
    for f in lab.FIDS:
        B, cl = T[f]; r = res[f]; tk = evalmines.count(np.column_stack([r['y'], r['x'], r['L']]), 0.0, B, cl)['taken']
        reg = lt.registered(f); bs = np.asarray(lt.box_sites(f)) if reg else -np.ones(len(B), int); fl = lt.box_flags(f) if reg else [''] * len(B)
        for i in range(len(B)):
            hs = np.sqrt((B[i, 2] - B[i, 0] + 1) * (B[i, 3] - B[i, 1] + 1)) / 2; brd = min(B[i, 0], B[i, 1], 511 - B[i, 2], 639 - B[i, 3]) <= 1
            if fl[i] == 'slip': g = '1 slips of the targets (box on no mine)'
            elif brd: g = '2 boxes touching the frame border'
            elif HIGH[f]: g = '3 frames from above about 25 m (AT box below 13 px)'
            elif int(bs[i]) in NAMED: g = '4 ' + NAMED[int(bs[i])]
            else: g = '5 other boxes, half-size %s, %s' % ('below 4 px' if hs < 4 else ('4-6 px' if hs < 6 else 'above 6 px'), 'AP' if cl[i].startswith('ap') else 'AT')
            tot[g] = tot.get(g, 0) + 1; G[g] = G.get(g, 0) + (not tk[i])
    return G, tot
G, tot = groups(R); G2, _ = groups(R2); out = ['frames from above about 25 m: %d' % sum(HIGH.values()), 'group | boxes | missed (round 3) | missed (round 2)']
for g in sorted(tot): out.append('%-58s | %4d | %3d | %3d' % (g[2:], tot[g], G[g], G2[g]))
out.append('%-58s | %4d | %3d | %3d' % ('all', sum(tot.values()), sum(G.values()), sum(G2.values())))
print('\n'.join(out)); open(ROOT + '/work/r3/tables/error_groups_%s.txt' % name, 'w').write('\n'.join(out) + '\n')
