"""C2: the answers on the mine-free composites, split with the session layouts (work/r2/layout): on a physical mine
that had no box in that frame (it is still in the composite), on the place of a covered box (artefact of the cover or
remnant), on no site, or in a frame the layout does not register.
  python3 work/r2/pipe/minefree_split.py NAME [NAME ...]   (reads work/r2/runs/NAME/minefree.npz)"""
import sys, numpy as np
sys.path.insert(0, 'work/r2/layout'); import layout_tools as lt
def sess(f): n = int(f[1:]); return 'morning' if n <= 75 else ('noon' if n <= 158 else 'afternoon')
for name in sys.argv[1:]:
    d = np.load('work/r2/runs/%s/minefree.npz' % name, allow_pickle=True); c = {}; fr = set()
    for f in d.files:
        if f.endswith('_thr'): continue
        a = d[f]; a = a[a[:, 2] >= float(d[f + '_thr'])]
        if len(a) == 0: continue
        fr.add(f)
        if not lt.registered(f): lab = ['unregistered'] * len(a)
        else:
            cl = lt.classify_points(f, a[:, :2]); lab = ['no site' if s < 0 else ('covered box' if b else 'unboxed mine') for s, b in zip(cl['site'], cl['boxed'])]
        for l in lab: c[(sess(f), l)] = c.get((sess(f), l), 0) + 1
    print('%s: %d answers in %d frames' % (name, sum(c.values()), len(fr)))
    for s in ('morning', 'noon', 'afternoon'):
        print('   %-9s ' % s + '  '.join('%s %d' % (l, c.get((s, l), 0)) for l in ('unboxed mine', 'covered box', 'no site', 'unregistered')))
