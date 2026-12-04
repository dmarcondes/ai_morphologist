"""C2: the answers on no box of the composite sets (fewmine, minefree), split with the session layouts: on a physical
mine that never had a box in that frame (it is still in the composite), on the place of a box that was covered
(remnant or artefact of the cover), on no site, or in a frame the layout does not register.
  python3 work/r2/pipe/composites_split.py NAME [NAME ...]   (reads work/r2/runs/NAME/{fewmine,minefree}.npz)"""
import sys, numpy as np
sys.path.insert(0, 'work/r2/layout'); sys.path.insert(0, 'work/r2/tests'); sys.path.insert(0, 'work/lib')
import layout_tools as lt, testsets as T, evalmines
def sess(f): n = int(f[1:]); return 'morning' if n <= 75 else ('noon' if n <= 158 else 'afternoon')
for name in sys.argv[1:]:
    for st in ('fewmine', 'minefree'):
        try: d = np.load('work/r2/runs/%s/%s.npz' % (name, st), allow_pickle=True)
        except Exception: continue
        c = {}; fr = 0; miss = np.zeros(2, int); nb = np.zeros(2, int); byk = {}
        for f in d.files:
            if f.endswith('_thr'): continue
            a = d[f]; thr = float(d[f + '_thr'])
            if st == 'fewmine':
                _, _, B, cl, info = T.make('fewmine', f)
                if B is None: continue
                r = evalmines.count(a, thr, B, cl); fa = r['kept'][r['assign'] < 0]; miss += [r['ap_miss'], r['at_miss']]
                isap = np.array([str(x).startswith('ap') for x in cl]); nb += [isap.sum(), (~isap).sum()]
                k = len(B); byk.setdefault(k, [0, 0]); byk[k][0] += int(r['taken'].sum()); byk[k][1] += k
            else: fa = a[a[:, 2] >= thr]
            if len(fa) == 0: continue
            fr += 1
            if not lt.registered(f): lab = ['unregistered'] * len(fa)
            else:
                q = lt.classify_points(f, fa[:, :2]); lab = ['no site' if s < 0 else ('covered box' if b else 'unboxed mine') for s, b in zip(q['site'], q['boxed'])]
            for l in lab: c[(sess(f), l)] = c.get((sess(f), l), 0) + 1
        tot = {l: sum(v for (s, l2), v in c.items() if l2 == l) for l in ('unboxed mine', 'covered box', 'no site', 'unregistered')}
        head = '%s / %s: ' % (name, st) + ('missed %d of %d AP, %d of %d AT; recall by boxes kept: %s; ' % (miss[0], nb[0], miss[1], nb[1], ', '.join('%d: %.2f' % (k, v[0] / v[1]) for k, v in sorted(byk.items()))) if st == 'fewmine' else '')
        print(head + '%d answers on no box in %d frames: on a physical mine without box %d, on a covered box %d, on no site %d, unregistered %d' % (sum(tot.values()), fr, tot['unboxed mine'], tot['covered box'], tot['no site'], tot['unregistered']))
        print('     per session (unboxed mine / covered box / no site / unregistered): ' + '  '.join('%s %d/%d/%d/%d' % (s, c.get((s, 'unboxed mine'), 0), c.get((s, 'covered box'), 0), c.get((s, 'no site'), 0), c.get((s, 'unregistered'), 0)) for s in ('morning', 'noon', 'afternoon')))
